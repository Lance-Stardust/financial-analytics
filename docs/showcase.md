# 项目展示与高校教师面试提纲

[项目说明](../README.md) · [财务分析报告](analysis.md) · [教学实践案例](teaching.md) · [验收记录](acceptance.md)

## 代表性运行截图

![微软财务概览的实际应用界面](images/dashboard.png)

![微软财务报表的查询界面](images/statements.png)

## 简历项目描述

**上市公司财务分析与可视化系统｜个人实践项目**

以微软公开年报为样本，借助生成式AI与Python建立财报采集、科目标准化与勾稽校验流程，构建中文财务分析平台，支持三表查询、趋势比较、杜邦分析、来源追溯和数据导出，并基于真实财务数据编写分析报告与高校商科实训材料。

**Listed Company Financial Analytics Dashboard | Individual Project**

Built a Chinese-language financial analytics dashboard using Microsoft’s public filings, Python, and generative AI assistance. Developed a workflow for data acquisition, financial statement normalization, and reconciliation. The dashboard supports statement queries, trend comparisons, DuPont analysis, source tracing, and CSV exports. Produced a financial analysis report and a practical business-school teaching case.

## 技术架构

```mermaid
flowchart LR
  SEC["SEC EDGAR Company Facts"] --> ETL["Python 采集与标准化"]
  IR["微软官方年报与附注"] --> ETL
  ETL --> FACTS["年度标准化事实与来源记录"]
  FACTS --> CORE["Python 指标计算与勾稽检查"]
  CORE --> BUNDLE["仪表盘 JSON 与指标 CSV"]
  BUNDLE --> UI["HTML、CSS、JavaScript 静态应用"]
  FACTS --> TRACE["科目来源与报告定位"]
  TRACE --> UI
  BUNDLE --> DOC["财务分析报告与教学案例"]
```

浏览器读取随项目提供的数据快照。运行本地静态服务后，年度筛选、图表及导出可离线演示。来源链接需要网络访问。财务指标在 Python 中统一计算，分析报告和展示采用同一批财务口径。

## 数据处理流程

```mermaid
flowchart TD
  A["保存原始报表、SEC 数据和来源信息"] --> B["匹配财年、起讫日、单位和财务科目"]
  B --> C["筛选完整年度或期末值，消解重复披露"]
  C --> D["保留原始定位与标准化金额"]
  D --> E["计算同比、现金流指标、平均余额比率和杜邦因子，缺项标记 N/A"]
  D --> F["复核三表勾稽、金额尺度和数据来源"]
  E --> G["校验分母、跨期计算和杜邦等式"]
  F --> H["生成标准化 CSV、指标 CSV、Web 数据及核查记录"]
  G --> H
```

## 核心演示功能

| 实际操作 | 可说明的能力 |
| --- | --- |
| 在「财务概览」更改财年和时间范围 | 从单期经营规模切换到多期趋势，观察营业收入、利润和现金指标 |
| 在「三大财务报表」切换报表、查找科目并导出 | 将分析图表落回财务事实，获取可独立复核的数据 |
| 在「现金流分析」比较经营现金流、资本支出和自由现金流 | 解释利润、可用现金和投资强度之间的关系 |
| 在「杜邦与结构分析」展开 ROE 的三个因子 | 解释利润率、周转速度和杠杆水平的共同作用 |
| 在「结论与风险」及「数据与方法」查看解释与来源 | 区分报表事实、管理层披露和分析判断，回访原始年报 |

## 面试介绍提纲（约 4 分钟）

| 时间 | 讲述和现场操作 |
| --- | --- |
| 0:00–0:35 | 介绍项目来自商科课程实践需求，以微软软件和云业务为案例。展示主界面的年度区间与关键指标。说明项目由个人发起，生成式 AI 参与开发与分析，主要收入、利润及现金数据来自正式披露。 |
| 0:35–1:20 | 切到「三大财务报表」，搜索并展示经营活动现金净额或净利润。说明年度流量与期末余额的区别，展示来源定位和表格导出。 |
| 1:20–2:15 | 选择 FY2025 并查看现金流趋势。对比 FY2024，经营活动现金流由 1,185.48 亿美元增至 1,361.62 亿美元，自由现金流由 740.71 亿降至 716.11 亿美元。说明现金购置固定资产的增量超过经营现金流增量，继续查阅年报对基础设施投资的披露。 |
| 2:15–3:05 | 打开「杜邦与结构分析」，解释两期期末资产、权益如何成为平均余额，再按销售净利率、总资产周转率和权益乘数分解 ROE。展示同一公式如何在数据构建中重复核查。 |
| 3:05–4:00 | 概述静态网页与 Python 数据构建的分工，说明勾稽校验、缺失处理和财年标注。介绍课堂任务，学生复算一个指标、回溯原始披露，并写出证据支持的判断及其边界。 |

上述面试数字为现金流量表事实和同口径计算结果。管理层文字可在年报的 MD&A 中核对。[微软 FY2025 年报现金流量表](https://www.microsoft.com/investor/reports/ar25/index.html#cash-flows-statements) · [微软 FY2025 年报 MD&A](https://www.microsoft.com/investor/reports/ar25/index.html#discussion-analysis)
