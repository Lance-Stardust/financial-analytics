#!/usr/bin/env python3
"""Fetch official Microsoft disclosures, extract audited rows and reconcile to SEC XBRL."""
import argparse
import csv
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen

from source_fields import BALANCE, CASH, INCOME, SEGMENTS, Field

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "public" / "data"
BASELINE_YEAR = 2016
FIRST_YEAR = 2017
LAST_YEAR = 2026
COMPANY_FACTS = "https://data.sec.gov/api/xbrl/companyfacts/CIK0000789019.json"
SEC_SUBMISSIONS = "https://data.sec.gov/submissions/CIK0000789019.json"
SEC_HISTORY = "https://data.sec.gov/submissions/CIK0000789019-submissions-001.json"
ANNUAL = "https://www.microsoft.com/investor/reports/ar{year}/index.html"
SECTIONS = {
    "income": ("INCOME STATEMENTS", "income-statements"),
    "balance": ("BALANCE SHEETS", "balance-sheets"),
    "cash": ("CASH FLOWS STATEMENTS", "cash-flows-statements"),
}
REPORT_SCALE = 1_000_000
NUMBER = re.compile(r"\$?\s*(?:\(-?[\d,]+\)|-?[\d,]+)")


@dataclass(frozen=True)
class ExternalSource:
    id: str
    name: str
    url: str
    report_year: int | None
    filed: str | None
    retrieved_on: str
    source_type: str
    sha256: str
    sec_url: str | None = None
    accession: str | None = None


@dataclass
class Row:
    year: int
    statement: str
    key: str
    value: int
    unit: str
    source_id: str
    source_url: str
    source_location: str
    source_unit: str
    period_start: str
    period_end: str
    comparison_group: str
    notes: str
    source_amount: int
    sec_status: str = "not_mapped"
    sec_tag: str = ""
    sec_value: int | str = ""
    sec_url: str = ""
    sec_accession: str = ""


class ReportParser(HTMLParser):
    """Read non-nested report table cells and their nearest section heading."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.heading = ""
        self.heading_tag = ""
        self.heading_text = []
        self.depth = 0
        self.table = None
        self.tables = []
        self.row = None
        self.cell = None

    @staticmethod
    def clean(parts):
        return " ".join("".join(parts).split())

    def handle_starttag(self, tag, attrs):
        if tag in {"h1", "h2", "h3", "h4", "h5"}:
            self.heading_tag = tag
            self.heading_text = []
        if tag == "table":
            self.depth += 1
            if self.depth == 1:
                self.table = []
                self.tables.append((self.heading, self.table))
        if self.depth != 1:
            return
        if tag == "tr":
            self.row = []
        if tag in {"td", "th"}:
            self.cell = []

    def handle_data(self, data):
        if self.heading_tag:
            self.heading_text.append(data)
        if self.depth == 1 and self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == self.heading_tag:
            self.heading = self.clean(self.heading_text)
            self.heading_tag = ""
        if self.depth == 1 and tag in {"td", "th"} and self.cell is not None and self.row is not None:
            self.row.append(self.clean(self.cell))
            self.cell = None
        if self.depth == 1 and tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        if tag == "table":
            self.depth -= 1


def atomic_write(path, data):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def dump_json(path, value):
    atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def acquire_sources(offline, refresh):
    RAW.mkdir(parents=True, exist_ok=True)
    manifest_path = RAW / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    urls = {
        "companyfacts": ("companyfacts.json", COMPANY_FACTS),
        "submissions": ("submissions.json", SEC_SUBMISSIONS),
        "submissions-history": ("submissions-history.json", SEC_HISTORY),
        **{f"msft-{year}": (f"msft-{year}.html", ANNUAL.format(year=str(year)[-2:]))
           for year in range(BASELINE_YEAR, LAST_YEAR + 1)},
    }
    documents = {}
    for source_id, (filename, url) in urls.items():
        path = RAW / filename
        if refresh or not path.exists():
            if offline:
                raise ValueError(f"Raw file unavailable offline: {path}")
            agent = os.getenv("SEC_USER_AGENT", "Microsoft Financial Analytics educational project/1.0")
            request = Request(url, headers={"User-Agent": agent, "Accept-Encoding": "identity"})
            with urlopen(request, timeout=25) as response:
                data = response.read()
            if filename.endswith(".json"):
                json.loads(data)
            elif not re.search(rb"Microsoft\s+20\d\d\s+Annual Report", data, re.IGNORECASE):
                raise ValueError(f"Unexpected annual report response: {url}")
            atomic_write(path, data)
            manifest[source_id] = {
                "url": url, "retrieved_on": datetime.now(timezone.utc).date().isoformat(),
                "sha256": sha256(data).hexdigest(),
            }
            dump_json(manifest_path, manifest)
        data = path.read_bytes()
        if source_id not in manifest or manifest[source_id]["sha256"] != sha256(data).hexdigest():
            raise ValueError(f"Raw cache manifest missing or hash mismatch: {path} (refresh required)")
        documents[source_id] = data
    return documents, manifest


def filings_from(documents):
    history = json.loads(documents["submissions-history"])
    recent = json.loads(documents["submissions"])["filings"]["recent"]
    filings = {}
    for filings_page in (history, recent):
        for index, form in enumerate(filings_page["form"]):
            date = filings_page["reportDate"][index]
            if form != "10-K" or not date.endswith("-06-30"):
                continue
            year = int(date[:4])
            if not BASELINE_YEAR <= year <= LAST_YEAR:
                continue
            accession = filings_page["accessionNumber"][index]
            document = filings_page["primaryDocument"][index]
            url = f"https://www.sec.gov/Archives/edgar/data/789019/{accession.replace('-', '')}/{document}"
            if year in filings:
                raise ValueError(f"Multiple original 10-Ks found for FY{year}")
            filings[year] = (accession, filings_page["filingDate"][index], url)
    if len(filings) != LAST_YEAR - BASELINE_YEAR + 1:
        raise ValueError("Missing annual filings in official SEC filing indexes")
    return filings


def source_records(manifest, filings):
    sources = {}
    labels = {
        "companyfacts": "SEC EDGAR Companyfacts — Microsoft Corporation",
        "submissions": "SEC EDGAR Submissions — Microsoft Corporation",
        "submissions-history": "SEC EDGAR Historical Submissions — Microsoft Corporation",
    }
    for source_id, metadata in manifest.items():
        if source_id.startswith("msft-"):
            year = int(source_id.split("-")[1])
            accession, filed, url = filings[year]
            source = ExternalSource(source_id, f"Microsoft {year} Annual Report", report_year=year,
                                    filed=filed, source_type="issuer_annual_report", sec_url=url,
                                    accession=accession, **metadata)
        else:
            source = ExternalSource(source_id, labels[source_id], report_year=None, filed=None,
                                    source_type="sec_structured", **metadata)
        sources[source_id] = source
    return sources


def number(text):
    if not NUMBER.fullmatch(text):
        return None
    text = text.replace("$", "").replace(",", "").strip()
    return -int(text[1:-1]) if text.startswith("(") else int(text)


def label_matches(text, labels):
    return any(text.startswith(label[:-1]) if label.endswith("*") else text == label for label in labels)


def year_columns(table):
    for head in table[:4]:
        if not head:
            continue
        if head[0] not in {"Year Ended June 30,", "June 30,"}:
            continue
        columns = {int(text): index for index, text in enumerate(head) if re.fullmatch(r"20\d\d", text)}
        if columns:
            return columns
    return {}


def report_table(tables, heading, year, sentinel):
    matched = [(table, year_columns(table)[year]) for title, table in tables
               if re.search(heading, title, re.IGNORECASE) and year in year_columns(table)
               and any(row and label_matches(row[0], sentinel) for row in table)]
    if len(matched) != 1:
        raise ValueError(f"Expected one source table for {heading} FY{year}: {len(matched)} found")
    return matched[0]


def row_value(table, column, labels, required=True):
    matches = [(row[0], number(row[column])) for row in table if len(row) > column
               and label_matches(row[0], labels) and number(row[column]) is not None]
    if len(matches) == 1:
        return matches[0]
    if not matches and not required:
        return None
    raise ValueError(f"Expected one numeric row {labels}: {matches!r}")


def add_row(rows, sources, year, statement, field, report_year, anchor, section, raw_label, value,
            comparison_group="", notes="", source_unit="USD millions"):
    source_id = f"msft-{report_year}"
    period_start = "" if statement == "balance" else f"{year - 1}-07-01"
    parts = [field.notes, notes]
    if year in (2016, 2017) and report_year == 2018 and statement in SECTIONS:
        parts.append("FY2018 比较列已按新收入和租赁准则追溯调整。")
    rows.append(Row(year, statement, field.key, value * REPORT_SCALE, "USD", source_id,
                    f"{sources[source_id].url}#{anchor}", f"{section} · {raw_label}",
                    source_unit, period_start, f"{year}-06-30", comparison_group,
                    " ".join(part for part in parts if part), value * field.sign))


def extract_primary(rows, tables, sources):
    for year in range(BASELINE_YEAR, LAST_YEAR + 1):
        report_year = max(year, 2018)
        archive = tables[report_year]
        for statement, fields in (("income", INCOME), ("balance", BALANCE), ("cash", CASH)):
            if statement == "balance" and year == BASELINE_YEAR:
                continue
            section, anchor = SECTIONS[statement]
            table, column = report_table(archive, f"^{section}$", year, fields[0].labels)
            for field in fields:
                available = table, column
                this_anchor, this_section = anchor, section
                if field.key == "interest_expense":
                    this_anchor, this_section = "other-income", "Note 3 — Other Income (Expense), Net"
                    available = report_table(archive, r"^NOTE 3\s+.+OTHER INCOME", year, field.labels)
                if field.key == "finance_lease_liability":
                    this_anchor, this_section = "leases", "Leases note"
                    available = report_table(archive, r"^NOTE \d+\s+.+LEASES$", year, field.labels)
                required = field.key not in {"restructuring_expense", "short_term_debt"}
                found = row_value(*available, field.labels, required=required)
                if found:
                    label, value = found
                    add_row(rows, sources, year, statement, field, report_year, this_anchor,
                            this_section, label, value * field.sign)


def extract_baseline(rows, tables, sources):
    year = BASELINE_YEAR
    fields = {field.key: field for field in BALANCE}
    highlights, column = report_table(tables[2018], r"^Financial Highlights$", year, ("Total assets",))
    for key, source_label in (("assets", "Total assets"), ("equity", "Stockholders' equity")):
        label, value = row_value(highlights, column, (source_label,))
        add_row(rows, sources, year, "balance", fields[key], 2018, "financial-highlights", "Financial Highlights", label, value)
    opening, column = report_table(tables[2017], r"^BALANCE SHEETS$", year, ("Total assets",))
    for key in ("inventory", "accounts_payable", "cash_and_equivalents"):
        label, value = row_value(opening, column, fields[key].labels)
        add_row(rows, sources, year, "balance", fields[key], 2017, "balance-sheets", "BALANCE SHEETS", label,
                value, notes="期初周转率／现金核查基期；此科目未被 FY2017 Note 1 所披露的追溯调整影响。")
    candidates = [table for heading, table in tables[2017] if heading.startswith("NOTE 1")
                  and any("June 30, 2016" in row for row in table[:2])
                  and any(row and row[0] == "Accounts receivable, net" for row in table)]
    if len(candidates) != 1:
        raise ValueError("FY2016 receivables adjustment table missing")
    label, value = row_value(candidates[0], 7, ("Accounts receivable, net",))
    add_row(rows, sources, year, "balance", fields["receivables"], 2017, "accounting-policies",
            "Note 1 — Accounting Policies / June 30, 2016 / As Adjusted", label, value,
            notes="采用公司 FY2017 Note 1 所列新收入和租赁准则追溯调整值。")


def fill_proven_short_debt(rows, tables, sources):
    field = next(field for field in BALANCE if field.key == "short_term_debt")
    existing = {row.year for row in rows if row.key == field.key}
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        if year in existing:
            continue
        if year == 2023:
            table, column = report_table(tables[2024], r"^BALANCE SHEETS$", year, field.labels)
            label, value = row_value(table, column, field.labels)
            add_row(rows, sources, year, "balance", field, 2024, "balance-sheets", "BALANCE SHEETS", label, value,
                    notes="FY2024 年报 FY2023 比较列有明确零值。")
            continue
        if year == 2019:
            add_row(rows, sources, year, "balance", field, year, "debt", "Note 11 — Debt",
                    "Short-term debt / no commercial paper issued or outstanding", 0,
                    notes="公司披露当期没有已发行或流通的商业票据，且合并资产负债表未列示其他短期债务。")
            continue
        table, column = report_table(tables[year], r"^BALANCE SHEETS$", year, ("Total current liabilities",))
        collecting = False
        details = []
        for row in table:
            label = row[0] if row else ""
            if label == "Current liabilities:":
                collecting = True
                continue
            if label == "Total current liabilities" and collecting:
                total = number(row[column])
                break
            if collecting and len(row) > column and number(row[column]) is not None:
                details.append(number(row[column]))
        else:
            raise ValueError(f"FY{year} current liability subtotal missing")
        if details and total == sum(details):
            add_row(rows, sources, year, "balance", field, year, "balance-sheets", "BALANCE SHEETS",
                    "Current liabilities / subtotal reconciliation", 0,
                    notes="流动负债所有列示明细与小计完全相符，独立列示的短期债务为零（披露精度下）；不代表其他流动负债的明细均已识别。")


def extract_segments(rows, tables, sources):
    section = "Note 18 — Segment Information and Geographic Data"
    anchor = "segment-information-geo-data"
    group = "fy2026_note18_segments"
    for year in (2024, 2025, 2026):
        archive = tables[2026]
        table, column = report_table(archive, r"^NOTE 18.*SEGMENT INFORMATION", year, tuple(SEGMENTS))
        segment = ""
        for row in table:
            if not row:
                continue
            label = row[0]
            if label in SEGMENTS:
                segment = label
            elif label == "Total":
                break
            elif segment and label in ("Revenue", "Operating income"):
                key, name = SEGMENTS[segment]
                field = Field(f"segment_{key}_{label.lower().replace(' ', '_')}", f"{name}·{label}", (label,))
                add_row(rows, sources, year, "segments", field, 2026, anchor, section,
                        f"{segment} / {label}", number(row[column]), group,
                        "三年均使用 FY2026 附注所列同口径比较数据。")
        geography, column = report_table(archive, r"^NOTE 18.*SEGMENT INFORMATION", year, ("United States (a)",))
        for key, name, label in (("us", "美国收入", "United States (a)"), ("other", "其他地区收入", "Other countries")):
            field = Field(f"geography_{key}_revenue", name, (label,))
            location, value = row_value(geography, column, (label,))
            add_row(rows, sources, year, "segments", field, 2026, anchor, section,
                    f"Geographic revenue / {location}", value, group, "按客户所在地归属。")


def fact_values(facts, tag, accession, period_end, period_start):
    values = {fact["val"] for fact in facts.get(tag, {}).get("units", {}).get("USD", [])
              if fact.get("form") == "10-K" and fact.get("accn") == accession
              and fact.get("end") == period_end and fact.get("start", "") == period_start}
    if len(values) > 1:
        raise ValueError(f"Conflicting XBRL facts: {accession}, {period_end}, {tag}, {values}")
    return next(iter(values), None)


def compare_sec(rows, facts, filings, sources):
    fields = {field.key: field for field in (*INCOME, *BALANCE, *CASH)}
    for row in rows:
        field = fields.get(row.key)
        if not field or not field.tags:
            continue
        report_year = sources[row.source_id].report_year
        accession, _, url = filings[report_year]
        row.sec_accession = accession
        row.sec_url = url
        candidates = []
        expected_start = row.period_start
        if row.key == "cash_ending":
            expected_start = ""
        for tag in field.tags:
            fact = fact_values(facts, tag, accession, row.period_end, expected_start)
            if fact is not None:
                candidates.append((tag, fact))
        if not candidates and row.key == "short_term_investments":
            aggregate_tag = "CashCashEquivalentsAndShortTermInvestments"
            cash_tag = "CashAndCashEquivalentsAtCarryingValue"
            aggregate = fact_values(facts, aggregate_tag, accession, row.period_end, "")
            cash = fact_values(facts, cash_tag, accession, row.period_end, "")
            if aggregate is not None and cash is not None:
                candidates.append((f"{aggregate_tag} − {cash_tag}", aggregate - cash))
        if candidates:
            row.sec_tag, row.sec_value = next((item for item in candidates if item[1] == row.value), candidates[0])
            row.sec_status = "match" if row.sec_value == row.value else "different"
            if row.sec_status == "different":
                if (row.year, row.key, row.value, row.sec_value) != (2016, "receivables", 20_636_000_000, 18_277_000_000):
                    raise ValueError(f"Unexpected difference between issuer report and SEC XBRL: {row}")
                row.notes += " SEC 结构化字段对应原列报额 18,277 百万美元；同一 10-K 的会计政策附注披露追溯调整额 20,636 百万美元。"
        else:
            row.sec_status = "unavailable"


def write_csv(path, fieldnames, rows):
    temporary = path.with_suffix(".csv.tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def validate(rows):
    checks = []
    indexed = {(row.year, row.key): row.value for row in rows}
    if len(indexed) != len(rows):
        raise ValueError("Duplicate normalized year and field")
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        values = {key: value for (period, key), value in indexed.items() if period == year}
        equations = {
            "balance_sheet": (values["assets"], values["liabilities"] + values["equity"]),
            "gross_profit": (values["gross_profit"], values["revenue"] - values["cost_of_revenue"]),
            "operating_income": (values["operating_income"], values["gross_profit"] - values["research_and_development"]
                                 - values["sales_and_marketing"] - values["general_and_administrative"] - values.get("restructuring_expense", 0)),
            "pretax_income": (values["pretax_income"], values["operating_income"] + values["other_income"]),
            "net_income": (values["net_income"], values["pretax_income"] - values["income_tax"]),
            "cash_flows_with_fx": (values["net_cash_change"], values["operating_cash_flow"] + values["investing_cash_flow"]
                                   + values["financing_cash_flow"] + values["fx_effect"]),
            "cash_opening_to_closing": (values["cash_ending"], values["cash_beginning"] + values["net_cash_change"]),
            "cash_across_statements": (values["cash_ending"], values["cash_and_equivalents"]),
            "cash_vs_prior_year": (values["cash_beginning"], indexed[year - 1, "cash_ending"]),
        }
        if year >= 2024:
            for label, key in (("segment_revenue", "revenue"), ("segment_operating_income", "operating_income")):
                equations[label] = values[key], sum(values[f"segment_{segment}_{key}"] for segment, _ in SEGMENTS.values())
            equations["geography_revenue"] = values["revenue"], values["geography_us_revenue"] + values["geography_other_revenue"]
        for check, (reported, recomputed) in equations.items():
            checks.append({"year": year, "check": check, "passed": reported == recomputed,
                           "reported": reported, "recomputed": recomputed, "difference": reported - recomputed})
    failed = [check for check in checks if not check["passed"]]
    if failed:
        raise ValueError(f"Statement reconciliations failed: {failed}")
    return checks


def write_outputs(rows, sources, checks):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "normalized.csv", list(Row.__dataclass_fields__), [asdict(row) for row in rows])
    dump_json(OUTPUT / "sources.json", {"company": {"name": "Microsoft Corporation", "ticker": "MSFT", "exchange": "Nasdaq", "cik": "0000789019", "currency": "USD"},
                                         "first_year": FIRST_YEAR, "last_year": LAST_YEAR, "baseline_year": BASELINE_YEAR,
                                         "sources": [asdict(source) for source in sources.values()]})
    counts = {status: sum(row.sec_status == status for row in rows)
              for status in ("match", "different", "unavailable", "not_mapped")}
    differences = [{"year": row.year, "key": row.key, "report_value": row.value,
                    "sec_value": row.sec_value, "source_url": row.source_url, "sec_url": row.sec_url, "explanation": row.notes}
                   for row in rows if row.sec_status == "different"]
    dump_json(OUTPUT / "quality.json", {"reconciliations": checks, "sec_counts": counts, "sec_differences": differences})
    fields = {field.key: field for field in (*INCOME, *BALANCE, *CASH)}
    dictionary = []
    for (statement, key), row in {(row.statement, row.key): row for row in rows}.items():
        field = fields.get(key)
        supplemental = {f"segment_{prefix}_{metric}": f"{name}{label}"
                        for prefix, name in SEGMENTS.values()
                        for metric, label in (("revenue", "收入"), ("operating_income", "营业利润"))}
        supplemental.update({"geography_us_revenue": "美国收入", "geography_other_revenue": "其他地区收入"})
        dictionary.append({"statement": statement, "key": key, "name_zh": field.name if field else supplemental[key],
                           "official_label": row.source_location.split(" · ", 1)[-1], "value_unit": row.unit,
                           "period_type": "instant" if statement == "balance" else "fiscal_year",
                           "notes": field.notes if field else row.notes})
    write_csv(OUTPUT / "data_dictionary.csv", list(dictionary[0]), dictionary)
    print(f"{len(rows)} normalized rows; {len(checks)} reconciliations passed; SEC comparison {counts}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--refresh", action="store_true", help="Download all official files again")
    mode.add_argument("--offline", action="store_true", help="Build only from the verified local raw cache")
    args = parser.parse_args()
    documents, manifest = acquire_sources(args.offline, args.refresh)
    filings = filings_from(documents)
    sources = source_records(manifest, filings)
    tables = {}
    for year in range(BASELINE_YEAR, LAST_YEAR + 1):
        report = ReportParser()
        report.feed(documents[f"msft-{year}"].decode("utf-8-sig"))
        tables[year] = report.tables
    rows = []
    extract_primary(rows, tables, sources)
    extract_baseline(rows, tables, sources)
    fill_proven_short_debt(rows, tables, sources)
    extract_segments(rows, tables, sources)
    compare_sec(rows, json.loads(documents["companyfacts"])["facts"]["us-gaap"], filings, sources)
    rows.sort(key=lambda row: (row.year, ("income", "balance", "cash", "segments").index(row.statement)))
    checks = validate(rows)
    write_outputs(rows, sources, checks)


if __name__ == "__main__":
    main()
