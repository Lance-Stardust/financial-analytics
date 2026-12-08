# Listed Company Financial Analytics · Microsoft

A Chinese-language dashboard for exploring Microsoft's consolidated financial statements, comparing annual performance, and tracing metrics to original disclosures. It covers FY2017 through FY2026, with FY2016 as the baseline for opening balances and year-over-year comparisons. The project was individually initiated, with generative AI assistance in research, development, analysis, and documentation. It is designed for business-school instruction and a faculty interview demonstration.

[中文说明](README.md) · [Financial analysis in Chinese](docs/analysis.html) · [PDF](docs/analysis.pdf) · [Markdown](docs/analysis.md) · [Project showcase](docs/showcase.md) · [Classroom exercise](docs/teaching.md) · [Acceptance record](docs/acceptance.md)

![Running overview dashboard](docs/images/dashboard.png)

## Case selection

| Candidate | Assessment |
| --- | --- |
| Microsoft | Investor relations and SEC filings provide a long reporting history with a June 30 year-end. Software, cloud services, and rising infrastructure investment make it possible to study growth, profit, cash generation, and reinvestment in one case. [Microsoft annual reports](https://www.microsoft.com/en-us/investor/annual-reports) |
| Apple | The SEC provides long-running structured financial data. Apple’s 52- or 53-week fiscal years require additional context when comparing period lengths and turnover rates. [Apple SEC filings](https://www.sec.gov/edgar/browse/?CIK=320193) |
| Alphabet | Official annual reports and structured SEC data are available. With a calendar year-end, the most recent full-year report available as of December 8, 2026 covered FY2025. [Alphabet FY2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) |

## Run locally

In the project directory containing `index.html`, run the following command with Python 3.10 or later.

```bash
python -m http.server 3000 --bind 127.0.0.1
```

The bundled data supports offline use once the local server is running. Select a fiscal year and date range, explore trends, filter and sort statement lines, and export CSV. Serving the site over local HTTP lets the browser load the bundled JSON reliably. [Open the local dashboard](http://127.0.0.1:3000/)

## Features

| Area | What users can do |
| --- | --- |
| Overview | Compare key figures and time series, choose a fiscal year, and toggle chart series |
| Financial statements | Search, sort, inspect, and export income, balance sheet, cash flow, and segment revenue data |
| Performance analysis | Explore profitability, solvency, operating efficiency, growth, cash generation, and capital spending |
| Structure and DuPont | Compare common-size statements and examine the contribution of net margin, asset turnover, and the equity multiplier to ROE |
| Research and methodology | Read conclusions and risks, review metric formulas and limitations, and inspect official source references |

![Running financial statements view](docs/images/statements.png)

## Sources and financial conventions

Microsoft's fiscal year ends on June 30. Income and cash flow records represent full-year flows and balance sheet records represent year-end positions. Financial amounts in the derived data are in USD millions. Ratio data uses decimal form in the underlying files, and chart and table scales are labeled in the interface.

Metrics using average assets, receivables, inventory, or equity use adjacent year-end balances. An unavailable or invalid input produces N/A, and year-over-year growth requires a positive base. Free cash flow is operating cash flow less cash additions to property and equipment. Total liabilities and borrowing measures are reported separately. Year-over-year segment growth uses comparable FY2024–FY2026 segment disclosures from the FY2026 report. Original source locations document the FY2017 comparative values and other reporting details. [Data processing and verification notes in Chinese](docs/DATA.md)

The application provides source information alongside the metric methodology. [Microsoft FY2026 Annual Report](https://www.microsoft.com/investor/reports/ar26/index.html) · [Microsoft annual report archive](https://www.microsoft.com/en-us/investor/annual-reports) · [SEC EDGAR Microsoft Company Facts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000789019.json)

## Data workflow

Python's standard library handles acquisition, normalization, calculation, and reconciliation. HTML, CSS, and JavaScript deliver the application from static files. [Architecture and data processing diagrams](docs/showcase.md)

```bash
python scripts/build_dashboard.py
python -m unittest discover -s tests -v
```

These commands rebuild and check derived data from the bundled normalized facts. To rebuild from primary disclosures, run the acquisition script before rebuilding the dashboard. The default run retrieves missing source files and normalizes them. Use `--offline` to verify the SHA-256 hashes and rebuild from an intact `data/raw/` cache, or `--refresh` to download all sources again.

```bash
python scripts/acquire.py
python scripts/build_dashboard.py
```

| Path | Contents |
| --- | --- |
| [index.html](index.html) | Static application entry point |
| [scripts/](scripts/) | Data acquisition, normalization, metric calculation and validation |
| [public/data/normalized.csv](public/data/normalized.csv) | Normalized annual facts and source fields |
| [public/data/sources.json](public/data/sources.json) | Source registry |
| [public/data/data_dictionary.csv](public/data/data_dictionary.csv) | Normalized financial field dictionary |
| [public/data/quality.json](public/data/quality.json) · [public/data/metric_quality.json](public/data/metric_quality.json) | Source and metric quality records |
| [public/data/metrics.csv](public/data/metrics.csv) · [public/data/metric_catalog.json](public/data/metric_catalog.json) | Long-form calculated metrics and a bilingual dictionary |
| [public/data/dashboard.json](public/data/dashboard.json) | Dashboard bundle with metric dictionary and quality checks |
| [tests/](tests/) | Financial logic and browser checks |
| [docs/](docs/) | Financial report, screenshots, acceptance record, and teaching materials |

## Rebuild the report

The project includes the report in Markdown, HTML, and PDF with its charts. To regenerate the charts, install the optional Matplotlib and fontTools packages and pass a local CJK font file with `--font`. For HTML and PDF, make Pandoc available on PATH and prepare Playwright and Chromium as described in the browser verification section.

```bash
python -m pip install matplotlib fonttools
python scripts/plot_report.py --font "/path/to/NotoSansCJK-Regular.ttc"
python scripts/render_report.py
```

## Validation and deployment

The delivered snapshot contains 479 normalized records. All 99 source reconciliation checks passed. The metric build had 93 passing checks and marked seven as unavailable because comparable segment data begins in FY2024. All 13 Python tests passed, covering report samples, periods, units, denominator edge cases, and independently calculated metrics. The browser checks exercise the application over local HTTP. [Full results and known data differences](docs/acceptance.md)

To repeat the browser checks, start the local server and run the following commands in another terminal. Playwright and Chromium are needed only for browser verification. Skip the browser download if system Chromium is available.

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser_check.py --url http://127.0.0.1:3000/
```

To deploy on GitHub Pages later, upload the project files to a repository, keep `.nojekyll`, open **Settings → Pages**, choose **Deploy from a branch**, and select the project branch and its root directory. The built data is bundled with the static application. Before deployment, use the local HTTP server to check the screenshots and resource paths. Access is subject to the repository and Pages settings.

## Limitations and extensions

The analysis covers Microsoft annual consolidated disclosures. Interpret segment trends in light of reporting changes, and use management discussion and notes when evaluating business drivers. The project is intended for financial analysis and teaching. Peer comparisons, quarterly views, and market data can be added as separate dimensions. The acquisition script stores original web documents and SEC downloads in `data/raw/`. The cache is available in the build workspace and ignored by Git. The delivery archive contains the normalized facts and source references. Its bundled data runs offline, and rebuilding from original disclosures requires a new download.
