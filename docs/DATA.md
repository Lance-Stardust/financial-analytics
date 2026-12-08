# 数据来源与治理

项目覆盖 Microsoft Corporation（Nasdaq: MSFT，SEC CIK 0000789019）的 FY2017–FY2026。微软财年于 6 月 30 日结束，FY2026 指 2025 年 7 月 1 日至 2026 年 6 月 30 日，10-K 于 2026 年 7 月 29 日提交。FY2016 是计算同比和期初平均余额的辅助基期。项目保存合并口径的报表科目、有关附注及 FY2024–FY2026 的同口径分部数据。

## 获取与重建

Python 3.10+ 标准库即可运行。从项目根目录执行下列命令，随后重新生成指标和展示数据。

```bash
python3 scripts/acquire.py
```

首次运行会下载公司年报 HTML、SEC Companyfacts 与 SEC 申报索引。缓存保存在 `data/raw/`，其中 `manifest.json` 记录获取日期、地址和 SHA-256。后续运行会读取并核对缓存。`--offline` 只读取完整、哈希一致的本地缓存。`--refresh` 重新获取上游资料。可通过 `SEC_USER_AGENT` 提供符合 SEC 访问政策的组织名称和联系方式。报表期间边界在脚本中显式配置。增加财年时，需同步核实年报结构、申报索引历史分页、标准科目与可比期间，并运行校验。浏览界面和计算指标可直接使用随项目提供的结构化数据。

原始年报和 SEC 原始响应由脚本在本地获取，列入 `.gitignore`，也从项目源码 ZIP 中排除。原始文件不随公开发行包再分发；上游获取方式及地址见 [SEC 结构化披露](https://data.sec.gov/api/xbrl/companyfacts/CIK0000789019.json) 和 [微软年度报告索引](https://www.microsoft.com/en-us/Investor/annual-reports.aspx)。

## 数据文件和字段

| 文件 | 内容 |
| --- | --- |
| [`normalized.csv`](../public/data/normalized.csv) | 一行一个财年和科目，共 479 行，包含原值、标准化值、报告定位、期间与 SEC 核对结果 |
| [`sources.json`](../public/data/sources.json) | 官方年报和 SEC 原始文件来源台账，包含获取日期、提交日期、申报号、10-K 地址与 SHA-256 |
| [`data_dictionary.csv`](../public/data/data_dictionary.csv) | 科目代码、中文名称、英文原始标签、单位、期间类型与口径说明 |
| [`quality.json`](../public/data/quality.json) | 勾稽明细，以及 SEC 一致、差异和可核对性统计 |

`source_amount` 保留报告表内百万美元数值及方向，`value` 转换为整数美元。收入、成本、研发、利息费用、现金资本开支、股息、回购等按各自经济含义列报，其中现金支出金额为正，三类活动现金流及汇率影响保留原方向。`period_end` 固定为对应年度 6 月 30 日。流量行另含 `period_start`，通常为上年 7 月 1 日，资产负债表时点行留空。`source_id` 对应来源台账，`source_url` 定位网页章节，`source_location` 保留报告英文科目或计算依据。`comparison_group` 用于禁止跨分部口径误算同比。`notes` 记录调整、替代来源或推导方式。`sec_tag`、`sec_value`、`sec_accession` 和 `sec_url` 保留结构化核查的字段、原值及 10-K 申报地址。

## 比较期间、口径和缺失处理

- FY2018 年报按新收入确认与租赁准则追溯调整 FY2017，并提供 FY2016 的重述损益。FY2017 原报收入为 899.50 亿美元、净利润为 212.04 亿美元、总资产为 2,410.86 亿美元。项目采用重述值 965.71、254.89 和 2,503.12 亿美元，三大报表使用 FY2018 的同次披露可比列。FY2016 的总资产和权益取 FY2018 重述后的财务摘要，应收账款取 FY2017 会计政策附注的调整后金额。存货、应付账款和现金用较早资产负债表的 FY2016 余额，这些科目未列入公司披露的准则调整。其余 FY2016 资产负债科目未为展示填补。相关依据见 [FY2018 会计政策附注](https://www.microsoft.com/investor/reports/ar18/index.html#accounting-policies) 和 [FY2017 会计政策附注](https://www.microsoft.com/investor/reports/ar17/index.html#accounting-policies)。
- FY2018–FY2026 的合并主要数据来自各当年年报。FY2026 对往年少数现金流明细作列报重分类，且公司称资产负债表、利润表和三类现金流小计无变化。项目保留当年列报的补充明细及原行名。`cash_acquisitions` 是收购与无形／其他资产合并行，FY2025 起原行名明确包含处置净额。`depreciation_and_amortization` 还包含公司同列的其他调整。相关披露见 [FY2026 会计政策附注](https://www.microsoft.com/investor/reports/ar26/index.html#accounting-policies) 和 [现金流量表](https://www.microsoft.com/investor/reports/ar26/index.html#cash-flows-statements)。
- 独立列示的短期债务、长期债务的流动部分、非流动长期债务与融资租赁负债分别保留。短期债务优先采用当年资产负债表，FY2023 使用 FY2024 年报明确列示的零，FY2019 使用债务附注中无商业票据的披露。FY2020–FY2022 和 FY2026 无单独短期债务行，全部流动负债明细完全勾稽至小计，在报告的百万美元精度下记独立列示金额为零。此项只说明列示口径，其他流动负债仍可能包含融资相关项目。利息费用取其他收益附注的费用行，涵盖其中已经列报的融资租赁利息。参见 [FY2019 债务附注](https://www.microsoft.com/investor/reports/ar19/index.html#debt)、[FY2026 资产负债表](https://www.microsoft.com/investor/reports/ar26/index.html#balance-sheets) 和 [FY2026 其他净收益附注](https://www.microsoft.com/investor/reports/ar26/index.html#other-income)。
- FY2024–FY2026 分部收入、分部营业利润和地理收入均取 FY2026 年报 Note 18 的同次披露，防止采用调整前分部构成。地理收入按客户所在地归属。分部和地理数据只覆盖这三个可比财年，超出期间显示 N/A。参见 [FY2026 分部与地理附注](https://www.microsoft.com/investor/reports/ar26/index.html#segment-information-geo-data)。
- 现金资本支出使用现金流量表原行 `Additions to property and equipment` 的正值。融资租赁方式取得设备时不会即时计入该现金支出，故自由现金流衡量现金口径。没有可靠的同口径标签或报表行时保留缺失。参见 [FY2026 现金流量表](https://www.microsoft.com/investor/reports/ar26/index.html#cash-flows-statements) 和 [租赁附注](https://www.microsoft.com/investor/reports/ar26/index.html#leases)。

## 数据检查

原始 XBRL 事实按 10-K 申报号、单位 USD、财年起止日或期末时点筛选。相同标签同值的重复事实合并。若同一选取条件得到不同数值，脚本停止。数据行以财年和科目为唯一键。SEC 对照仅采用当行选取的年报版本，季度、九个月累计及不适用的标签均排除。Microsoft 网页版年报与 SEC XBRL 均基于公司的正式披露，此核对主要检验提取、期间和科目映射。

本版 99 项勾稽全部通过，涵盖资产等于负债加权益、利润层级、三类现金流加汇率影响、期初与期末现金滚动、跨表现金、分部及地理合计。SEC 核对结果为 412 行精确一致、1 行已解释差异、5 行缺少适用事实、61 行无可直接匹配的同口径标签。FY2016 应收账款采用公司附注的调整后 206.36 亿美元，SEC 主表结构化事实为调整前 182.77 亿美元，两种金额与 23.59 亿美元调整额均可从同一 10-K 核查。其余缺少适用事实的行是 FY2016 重述总资产及经报表勾稽确认的四个财年短期债务列示额。未发现其他 XBRL 差异，脚本对意外差异停止发布。参见 [FY2017 会计政策附注](https://www.microsoft.com/investor/reports/ar17/index.html#accounting-policies)。
