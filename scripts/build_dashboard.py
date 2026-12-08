"""Build the financial analytics bundle from annual, source-linked disclosures."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

from financial_catalog import DERIVED, USD, build_catalog

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "public" / "data"
MILLION = 1_000_000
BASELINE_YEAR = 2016
COMPANY = {
    "name": "微软",
    "name_en": "Microsoft Corporation",
    "ticker": "MSFT",
    "exchange": "NASDAQ",
    "industry": "软件、云服务及设备",
    "currency": "USD",
    "fiscal_year_end": "06-30",
    "description": "微软提供企业和个人生产力软件、云平台、操作系统、设备和游戏服务。财年于每年 6 月 30 日结束。",
}

SEGMENT_FIELDS = {
    "segment_productivity_growth": "segment_productivity_revenue",
    "segment_cloud_growth": "segment_intelligent_cloud_revenue",
    "segment_personal_growth": "segment_personal_computing_revenue",
}


def positive_ratio(numerator, denominator):
    if numerator is None or denominator is None or denominator <= 0:
        return None
    return numerator / denominator


def sum_present(*values):
    if any(value is None for value in values):
        return None
    return sum(values)


def annual_average(ending, beginning):
    combined = sum_present(ending, beginning)
    return None if combined is None else combined / 2


def growth(current, prior):
    ratio = positive_ratio(current, prior)
    return None if ratio is None else ratio - 1


def compound_growth(current, prior, year_count):
    if current is None or current <= 0:
        return None
    ratio = positive_ratio(current, prior)
    return None if ratio is None else ratio ** (1 / year_count) - 1


def operating_metrics(raw_by_year, comparability):
    result = {}
    for year, raw in sorted(raw_by_year.items()):
        prior = raw_by_year.get(year - 1, {})
        value = raw.get
        out = dict(raw)
        average_assets = annual_average(value("assets"), prior.get("assets"))
        average_equity = annual_average(value("equity"), prior.get("equity"))
        average_inventory = annual_average(value("inventory"), prior.get("inventory"))
        average_receivables = annual_average(value("receivables"), prior.get("receivables"))
        average_payables = annual_average(value("accounts_payable"), prior.get("accounts_payable"))
        revenue = value("revenue")
        income = value("net_income")
        cost = value("cost_of_revenue")
        assets = value("assets")
        cash_flow = value("operating_cash_flow")
        capex = value("capital_expenditure")
        operating_income = value("operating_income")
        quick_assets = sum_present(
            value("cash_and_equivalents"), value("short_term_investments"), value("receivables")
        )
        debt = sum_present(
            value("short_term_debt"), value("current_long_term_debt"), value("long_term_debt")
        )
        free_cash_flow = None if capex is None or cash_flow is None else cash_flow - capex
        inventory_turnover = positive_ratio(cost, average_inventory)
        receivable_turnover = positive_ratio(revenue, average_receivables)
        days_inventory = positive_ratio(365, inventory_turnover)
        days_receivable = positive_ratio(365, receivable_turnover)
        payable_to_cost = positive_ratio(average_payables, cost)
        days_payable = None if payable_to_cost is None else 365 * payable_to_cost
        days_before_paying = sum_present(days_inventory, days_receivable)
        net_margin = positive_ratio(income, revenue)
        asset_turnover = positive_ratio(revenue, average_assets)
        equity_multiplier = positive_ratio(average_assets, average_equity)
        dupont_factors = (net_margin, asset_turnover, equity_multiplier)
        out.update({
            "capex": capex,
            "free_cash_flow": free_cash_flow,
            "gross_margin": positive_ratio(value("gross_profit"), revenue),
            "operating_margin": positive_ratio(operating_income, revenue),
            "net_margin": net_margin,
            "roa": positive_ratio(income, average_assets),
            "roe": positive_ratio(income, average_equity),
            "current_ratio": positive_ratio(value("current_assets"), value("current_liabilities")),
            "quick_ratio": positive_ratio(quick_assets, value("current_liabilities")),
            "debt_ratio": positive_ratio(value("liabilities"), assets),
            "interest_bearing_debt": debt,
            "interest_coverage": positive_ratio(operating_income, value("interest_expense")),
            "debt_to_equity": positive_ratio(debt, value("equity")),
            "asset_turnover": asset_turnover,
            "inventory_turnover": inventory_turnover,
            "receivable_turnover": receivable_turnover,
            "days_inventory": days_inventory,
            "days_receivable": days_receivable,
            "days_payable": days_payable,
            "cash_conversion_cycle": (
                None if days_before_paying is None or days_payable is None
                else days_before_paying - days_payable
            ),
            "revenue_growth": growth(revenue, prior.get("revenue")),
            "net_income_growth": growth(income, prior.get("net_income")),
            "assets_growth": growth(assets, prior.get("assets")),
            "revenue_cagr": compound_growth(revenue, raw_by_year.get(year - 5, {}).get("revenue"), 5),
            "operating_cash_to_net_income": positive_ratio(cash_flow, income),
            "operating_cash_margin": positive_ratio(cash_flow, revenue),
            "free_cash_flow_margin": positive_ratio(free_cash_flow, revenue),
            "equity_multiplier": equity_multiplier,
            "dupont_roe": None if None in dupont_factors else math.prod(dupont_factors),
            "cost_ratio": positive_ratio(cost, revenue),
            "rd_ratio": positive_ratio(value("research_and_development"), revenue),
            "sales_ratio": positive_ratio(value("sales_and_marketing"), revenue),
            "admin_ratio": positive_ratio(value("general_and_administrative"), revenue),
            "current_asset_share": positive_ratio(value("current_assets"), assets),
            "ppe_share": positive_ratio(value("property_plant_equipment"), assets),
            "current_liability_share": positive_ratio(value("current_liabilities"), value("liabilities")),
            "equity_ratio": positive_ratio(value("equity"), assets),
            "investing_cash_margin": positive_ratio(value("investing_cash_flow"), revenue),
            "financing_cash_margin": positive_ratio(value("financing_cash_flow"), revenue),
        })
        for metric, base in SEGMENT_FIELDS.items():
            basis = comparability.get((year, base))
            is_comparable = basis and basis == comparability.get((year - 1, base))
            out[metric] = growth(value(base), prior.get(base)) if is_comparable else None
        result[year] = out
    return result


def read_normalized(path):
    raw_by_year = defaultdict(dict)
    comparability = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        records = []
        seen = set()
        for line, row in enumerate(csv.DictReader(stream), start=2):
            if row["unit"] != "USD":
                raise ValueError(f"Unexpected monetary unit at {path}:{line}: {row['unit']}")
            year, key = int(row["year"]), row["key"]
            if (year, key) in seen:
                raise ValueError(f"Duplicate normalized key at {path}:{line}: {year}, {key}")
            seen.add((year, key))
            amount = int(row["value"]) if row["value"] not in {"", None} else None
            validate_period(row, year, path, line)
            if amount is not None and not row["source_id"]:
                raise ValueError(f"Missing official provenance for {year}, {key}")
            row.update(year=year, value=None if amount is None else amount / MILLION,
                       unit=USD, raw_value=amount, raw_unit="USD")
            records.append(row)
            raw_by_year[year][key] = amount
            comparability[year, key] = row.get("comparison_group")
    return records, raw_by_year, comparability


def validate_period(row, year, path, line):
    """Reject non-June fiscal buckets and quarterly flows when raw dates are available."""
    end = row.get("period_end")
    if end and date.fromisoformat(end) != date(year, 6, 30):
        raise ValueError(f"Nonfiscal end date at {path}:{line}: {end}")
    start = row.get("period_start")
    if start and row["statement"] not in {"balance", "balance_sheet"}:
        # A balance carried inside the cash flow statement can have a point-in-time label.
        if row["key"] not in {"cash_beginning", "cash_ending"} and date.fromisoformat(start) != date(year - 1, 7, 1):
            raise ValueError(f"Nonannual duration at {path}:{line}: {start}")


def check_identities(annual, years):
    checks = []

    def check(year, name, actual, expected, unit="USD", tolerance=MILLION):
        delta = None if actual is None or expected is None else actual - expected
        status = "na" if delta is None else "pass" if abs(delta) <= tolerance else "fail"
        checks.append({"year": year, "check": name, "status": status, "actual": actual,
                       "expected": expected, "delta": delta, "unit": unit, "tolerance": tolerance})

    def difference(total, deduction):
        return None if total is None or deduction is None else total - deduction

    for year in years:
        data = annual[year].get
        balance = sum_present(data("liabilities"), data("equity"))
        check(year, "资产 = 负债 + 权益", data("assets"), balance)
        check(year, "毛利润 = 营业收入 − 营业成本", data("gross_profit"),
              difference(data("revenue"), data("cost_of_revenue")))
        expenses = sum_present(data("research_and_development"), data("sales_and_marketing"),
                               data("general_and_administrative"))
        restructuring = data("restructuring_expense")
        if expenses is not None and restructuring is not None:
            expenses += restructuring
        check(year, "营业利润 = 毛利润 − 已列示经营费用", data("operating_income"),
              difference(data("gross_profit"), expenses))
        check(year, "税前利润 = 营业利润 + 其他损益净额", data("pretax_income"),
              sum_present(data("operating_income"), data("other_income")))
        check(year, "净利润 = 税前利润 − 所得税", data("net_income"),
              difference(data("pretax_income"), data("income_tax")))
        net_cash = sum_present(data("operating_cash_flow"), data("investing_cash_flow"),
                               data("financing_cash_flow"), data("fx_effect"))
        check(year, "现金净变动 = 经营 + 投资 + 筹资现金流 + 汇率影响", data("net_cash_change"), net_cash)
        cash_ending = sum_present(data("cash_beginning"), data("net_cash_change"))
        check(year, "期末现金 = 期初现金 + 现金净变动", data("cash_ending"), cash_ending)
        check(year, "现金流量表期末现金 = 资产负债表现金", data("cash_ending"), data("cash_and_equivalents"))
        segment_revenue = sum_present(*(data(field) for field in SEGMENT_FIELDS.values()))
        check(year, "分部收入合计 = 合并营业收入", data("revenue"), segment_revenue)
        check(year, "三因素杜邦 ROE = 直接计算 ROE", data("dupont_roe"), data("roe"),
              unit="ratio", tolerance=1e-12)
    return checks


def metric_unit(value, unit):
    if value is None:
        return None
    return value / MILLION if unit == USD else round(value, 12)


def null_reason(key, year, annual, comparability):
    if key not in DERIVED:
        return "该财年没有取得适用的官方披露字段。"
    previous = annual.get(year - 1, {})
    if key in SEGMENT_FIELDS:
        source = SEGMENT_FIELDS[key]
        basis = comparability.get((year, source))
        if not basis or basis != comparability.get((year - 1, source)):
            return "相邻两年分部数据缺失或呈报口径没有确认可比。"
    growth_inputs = {"revenue_growth": "revenue", "net_income_growth": "net_income", "assets_growth": "assets"}
    if key in growth_inputs and previous.get(growth_inputs[key]) is None:
        return "相邻上一财年缺少基期金额。"
    if key == "revenue_cagr":
        return "五个财年前缺少可比收入端点，或任一端点不为正数。"
    average_inputs = {
        "roa": ("assets",), "roe": ("equity",), "asset_turnover": ("assets",),
        "inventory_turnover": ("inventory",), "receivable_turnover": ("receivables",),
        "days_inventory": ("inventory",), "days_receivable": ("receivables",),
        "days_payable": ("accounts_payable",), "cash_conversion_cycle": ("inventory", "receivables", "accounts_payable"),
        "equity_multiplier": ("assets", "equity"), "dupont_roe": ("assets", "equity"),
    }
    if key in average_inputs and any(previous.get(field) is None for field in average_inputs[key]):
        return "相邻上一财年缺少计算平均余额所需的期初数据。"
    values = annual[year]
    if any(values.get(source) is None for source in DERIVED[key][5]):
        return "计算依赖的披露金额或上游指标缺失。"
    return "基数、分母或平均余额不满足该指标的计算条件。"


def write_json(path, value):
    with path.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, allow_nan=False, indent=2)
        stream.write("\n")


def build(data_directory):
    rows, raw, comparison = read_normalized(data_directory / "normalized.csv")
    reports = json.loads((data_directory / "sources.json").read_text(encoding="utf-8-sig"))
    sources = reports["sources"] if isinstance(reports, dict) else reports
    source_ids = {source["id"] for source in sources}
    unknown_sources = {row["source_id"] for row in rows if row["value"] is not None} - source_ids
    if unknown_sources:
        raise ValueError(f"Unregistered source IDs: {sorted(unknown_sources)}")
    annual = operating_metrics(raw, comparison)
    years = [year for year, values in annual.items() if year > BASELINE_YEAR and values.get("revenue") is not None]
    if not years:
        raise ValueError("No displayable annual statements")
    actual_fields = {row["key"]: row for row in rows}
    catalog = {key: entry for key, entry in build_catalog(actual_fields).items() if key in actual_fields or key in DERIVED}
    series, missing = {}, {}
    for key, entry in catalog.items():
        series[key] = {year: metric_unit(annual[year].get(key), entry["unit"]) for year in years}
        unavailable = {year: null_reason(key, year, annual, comparison)
                       for year in years if series[key][year] is None}
        if unavailable:
            missing[key] = unavailable
    checks = check_identities(annual, years)
    quality = {"checks": checks, "summary": {
        status: sum(check["status"] == status for check in checks) for status in ("pass", "fail", "na")
    }}
    source_quality_file = data_directory / "quality.json"
    if source_quality_file.exists():
        source_quality = json.loads(source_quality_file.read_text(encoding="utf-8-sig"))
        quality["source_cross_check"] = {
            "counts": source_quality.get("sec_counts", {}),
            "differences": source_quality.get("sec_differences", []),
        }
    write_json(data_directory / "metric_catalog.json", catalog)
    write_json(data_directory / "metric_quality.json", quality)
    write_json(data_directory / "dashboard.json", {
        "schema_version": 1, "company": COMPANY, "years": years, "baseline_year": BASELINE_YEAR,
        "rows": rows, "catalog": catalog, "series": series, "missing": missing, "sources": sources,
        "quality": quality,
    })
    with (data_directory / "metrics.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["year", "key", "name_zh", "name_en", "value", "unit", "category", "na_reason"])
        for year in years:
            for key, entry in catalog.items():
                writer.writerow([year, key, entry["zh"], entry["en"], series[key][year],
                                 entry["unit"], entry["category"], missing.get(key, {}).get(year, "")])
    return quality["summary"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="Directory containing normalized.csv and sources.json")
    options = parser.parse_args()
    summary = build(options.data)
    print(f"财务勾稽复核 {summary['pass']} 项通过，{summary['fail']} 项失败，{summary['na']} 项资料不足。")
    return 1 if summary["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
