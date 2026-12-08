# 上市公司财务分析系统 · Microsoft

基于微软正式披露的财务数据，查询三大报表、比较历年指标并追溯原始科目。系统面向高校商科实践教学和教师招聘演示，覆盖截至 6 月 30 日的 FY2017–FY2026，另保留 FY2016 作为期初与同比基期。项目由个人发起，使用生成式 AI 辅助调研、开发、分析及文档编写。

[English README](README.en.md) · [财务分析报告 HTML](docs/analysis.html) · [PDF](docs/analysis.pdf) · [Markdown](docs/analysis.md) · [面试与项目展示](docs/showcase.md) · [教学实践案例](docs/teaching.md) · [验收记录](docs/acceptance.md)

![财务概览实际运行截图](docs/images/dashboard.png)

## 案例选择

| 候选公司 | 评估结果 |
| --- | --- |
| 微软 | 投资者关系网站与 SEC 均有长期正式披露，固定在 6 月 30 日结束的财年便于比较。软件和云业务并行、数据中心投资上升，为收入增长、盈利质量、资本支出及现金流提供了同一案例。 [微软年报存档](https://www.microsoft.com/en-us/investor/annual-reports) |
| 苹果 | SEC 提供长期结构化财务资料，财年采用 52 或 53 周。教学中需要额外解释不同期间长度对年度比较和周转率的影响。 [苹果 SEC 披露](https://www.sec.gov/edgar/browse/?CIK=320193) |
| Alphabet | 有完整的官方年报和 SEC 结构化数据。按日历年结算，截至 2026 年 12 月 8 日可用的完整财年止于 FY2025。 [Alphabet FY2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) |

## 本地运行

解压或克隆项目，在包含 `index.html` 的目录中运行。Python 3.10 或以上无需安装数据处理依赖。

```bash
python -m http.server 3000 --bind 127.0.0.1
```

运行后可在浏览器离线演示。使用年度和时间范围查看各期结果，在报表中搜索科目并导出 CSV。本地 HTTP 服务可确保浏览器正常读取项目附带的 JSON 数据。[打开本地财务分析系统](http://127.0.0.1:3000/)

## 功能

| 模块 | 可以查看与操作 |
| --- | --- |
| 财务概览 | 关键指标、按年切换、历史趋势及图例切换 |
| 三大财务报表 | 利润表、资产负债表、现金流量表、分部收入，按科目搜索并排序、导出选定数据 |
| 财务能力 | 盈利、偿债、营运、成长与现金流指标，比较比率、增长与现金构成 |
| 杜邦与结构 | 比较报表纵向结构，拆解销售净利率、总资产周转率、权益乘数对 ROE 的共同影响 |
| 分析与教学 | 阅读经营分析与风险，查看指标公式、适用范围和正式披露来源 |

![三大报表实际运行截图](docs/images/statements.png)

## 数据与财务口径

- **报告期。** 财年以该财年结束所在的公历年标识。利润表及现金流量表使用完整年度金额，资产负债表使用财年末余额。
- **单位。** 标准化事实表保留原始金额尺度，分析产物金额以百万美元表示，页面按图表和表格标明展示单位。衍生文件的小数比率需乘以 100 才是百分数。
- **可追溯性。** 保存正式报告和 SEC 结构化数据的地址与科目定位，记录数据来源、会计口径及处理差异。分部同比仅在 FY2026 年报一致呈报的 FY2024–FY2026 数据内计算。涉及 FY2017 比较列的科目可从行级来源回溯。 [数据处理与复核说明](docs/DATA.md)
- **平均数与缺失值。** 涉及平均资产、存货、应收账款及权益的指标使用相邻期末余额的平均。缺少所需余额或有效分母时显示 N/A。同比以正数基期为前提。
- **自由现金流。** 项目采用经营活动现金流减现金购置不动产、厂房及设备的口径。该口径不计入非现金购置和融资租赁增添的资产。
- **偿债与营运。** 总负债和有息债务分别展示。解读周转天数与现金转换周期时应考虑微软的软件、服务和硬件混合业务，以及披露科目作为代理变量的局限性。

正式来源可从网页的「数据与方法」逐项回溯。[微软 FY2026 年报](https://www.microsoft.com/investor/reports/ar26/index.html) · [微软年报存档](https://www.microsoft.com/en-us/investor/annual-reports) · [SEC EDGAR Microsoft Company Facts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000789019.json)

## 重新生成数据

数据流程由 Python 标准库实现，前端以 HTML、CSS 和 JavaScript 渲染静态分析数据。浏览器读取已构建的数据文件，财务计算可在构建阶段独立复核。[技术架构与数据流程](docs/showcase.md)

```bash
python scripts/build_dashboard.py
python -m unittest discover -s tests -v
```

以上命令使用已提供的标准化数据重建指标和应用数据。从原始披露重建时，默认补齐缺少的原始文件并运行标准化。拥有 `data/raw/` 及其完整清单时，可用 `--offline` 核验 SHA-256 后重建。需要重新下载全部原始文件时使用 `--refresh`。完成采集后重新构建指标和应用数据。

```bash
python scripts/acquire.py
python scripts/build_dashboard.py
```

| 路径 | 内容 |
| --- | --- |
| [index.html](index.html) | 静态应用入口 |
| [scripts/](scripts/) | 原始披露采集、标准化、指标计算及质量核查 |
| [public/data/normalized.csv](public/data/normalized.csv) | 年度标准化事实和原始来源字段 |
| [public/data/sources.json](public/data/sources.json) | 数据来源记录 |
| [public/data/data_dictionary.csv](public/data/data_dictionary.csv) | 标准化财务科目字典 |
| [public/data/quality.json](public/data/quality.json) · [public/data/metric_quality.json](public/data/metric_quality.json) | 采集及指标核查记录 |
| [public/data/metrics.csv](public/data/metrics.csv) · [public/data/metric_catalog.json](public/data/metric_catalog.json) | 长表指标和中英文指标字典 |
| [public/data/dashboard.json](public/data/dashboard.json) | 前端数据、指标字典及质量检查结果 |
| [tests/](tests/) | 数据逻辑与浏览器检查 |
| [docs/](docs/) | 财务分析报告、实际运行截图、验收、展示与教学材料 |

## 重建报告图表和阅读版

报告的 Markdown、HTML、PDF 与图表随项目提供。要重建图表，安装可选的 Matplotlib 和 fontTools，并用 `--font` 指定本机可用的中文字体文件。要生成 HTML 与 PDF，请在 PATH 上提供 Pandoc，并按浏览器验证步骤准备 Playwright 与 Chromium。

```bash
python -m pip install matplotlib fonttools
python scripts/plot_report.py --font "/path/to/NotoSansCJK-Regular.ttc"
python scripts/render_report.py
```

## 验证与部署

交付的数据快照包含 479 条标准化财务记录。采集阶段 99 项勾稽核查通过，指标阶段 93 项通过、7 项因早期可比分部数据缺失标记为不适用。13 项 Python 测试已通过，其中包括年度报告抽样、财年与单位、异常分母和独立指标复算。浏览器验收使用本地运行的应用。 [完整测试结果和已知数据差异](docs/acceptance.md)

如需复跑浏览器检查，先启动本地服务，再在另一个终端执行以下命令。Playwright 和 Chromium 仅用于浏览器验证。已有系统 Chromium 时可跳过下载浏览器的命令。

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser_check.py --url http://127.0.0.1:3000/
```

如果日后选择发布 GitHub Pages，在另行创建的仓库中上传项目文件并保留 `.nojekyll`，打开 **Settings → Pages**，选 **Deploy from a branch**，再选择项目分支和 `/ (root)`。构建产物随静态资源一起部署，无需在 GitHub 上运行 Python。发布前可用本地 HTTP 服务验证所有静态资源及截图链接。若仓库权限或 Pages 访问范围不同，以该仓库的设置为准。

## 局限和后续扩展

这一版以微软单公司年度合并数据为分析对象。长期比较应考虑分部重分类和会计披露变化，经营解释以各年度管理层讨论与附注为依据。报告中的指标和分析适用于财务教学与披露研究。后续可以在可比口径下接入同行，并将季度数据及市场数据设为独立分析维度。项目交付包含提取后的财务事实及其来源记录。原始网页和 SEC 下载缓存由采集脚本写入 `data/raw/`，在当前云端工作区可用于重建，并由 Git 忽略。解压后可用交付的标准化事实及构建产物运行。重新采集时按来源记录联网获取原始文件。
