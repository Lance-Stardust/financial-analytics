# 商科实训案例 · 微软利润增长与自由现金流

**适用课程**　财务报表分析、商务数据分析、大数据管理与应用、Python 商科实训

**教学安排**　约 80 分钟，适合完成三大财务报表基础学习的学生，两至三人一组

**案例任务**　从微软 FY2024 和 FY2025 合并披露出发，解释经营现金增加时自由现金流为何下降，并将同一验证方法应用到系统最新财年。

## 学习目标

1. 识别年报三表的关键科目、财年与列示金额单位，区分期间金额与期末余额。
2. 复算营收同比、销售净利率、现金含量、自由现金流和 ROE，并核对指标能否从三表追溯。
3. 使用交互图表与导出数据发现变化，区分简单的数量分解与需要公开披露支持的业务解释。
4. 借助 Python 核算与可视化，借助生成式 AI 拟定披露核查问题并逐项核验。

## 材料

[系统运行说明](../README.md) · [项目指标 CSV](../public/data/metrics.csv) · [标准化财务数据](../public/data/normalized.csv) · [来源记录](../public/data/sources.json) · [微软 FY2025 年度报告](https://www.microsoft.com/investor/reports/ar25/index.html)

原始数据以 6 月 30 日财年结束日定位。练习采用百万美元。浏览器显示若采用亿美元，需换算为同一单位再复算。

## 实训流程

| 时长 | 任务 | 小组提交 |
| --- | --- | --- |
| 10 分钟 | 在「财务概览」选择 FY2025 和包含 FY2024 的时间范围，预测利润增长对现金指标可能产生的影响。 | 一条待验证判断 |
| 15 分钟 | 在「三大财务报表」定位营收、净利润、总资产、股东权益、经营现金流和现金购置固定资产。核对年报 FY2025、FY2024 的对应列，导出相关报表数据。 | 两个财年的原始数字、单位和来源标题或链接 |
| 20 分钟 | 复算营收同比、净利率、经营活动现金流与净利润的比率、自由现金流。比较经营现金流和资本支出的增量，解释哪项变化推动了自由现金流下降。 | 公式、结果与一张对照图 |
| 15 分钟 | 在「杜邦与结构分析」核对 FY2025 的三项因子。先用两期余额复算平均资产和平均权益，再比较杜邦三因子乘积和直接计算的 ROE。 | 两种算法与舍入差说明 |
| 20 分钟 | 阅读 FY2025 年报 MD&A 对云与 AI 基础设施的披露，查阅固定资产与租赁附注。用 AI 拟定核查问题，学生回查年报并注明证据类型。将相同框架应用到系统最新财年并汇报。 | 一页证据表与两段小结 |

### Python 可视化练习

学生从「三大财务报表」核对源数据，再在项目根目录运行以下代码。脚本从指标 CSV 读取经营活动现金流与现金资本支出，独立复算自由现金流并绘制对照图。绘图使用可选依赖 Matplotlib，读取与复算只需标准 Python。

```python
import csv
from pathlib import Path

from matplotlib import pyplot as plt

years = [2024, 2025]
keys = {"operating_cash_flow", "capex"}
with Path("public/data/metrics.csv").open(encoding="utf-8-sig", newline="") as source:
    values = {
        (int(row["year"]), row["key"]): float(row["value"])
        for row in csv.DictReader(source)
        if int(row["year"]) in years and row["key"] in keys
    }

operating_cash_flow = [values[year, "operating_cash_flow"] for year in years]
cash_capex = [values[year, "capex"] for year in years]
free_cash_flow = [cash - capex for cash, capex in zip(operating_cash_flow, cash_capex)]
assert operating_cash_flow == [118_548, 136_162]
assert cash_capex == [44_477, 64_551]
assert free_cash_flow == [74_071, 71_611]

positions = range(len(years))
fig, ax = plt.subplots(figsize=(7, 4))
for offset, label, values in [
    (-0.26, "Operating cash flow", operating_cash_flow),
    (0, "Cash capital expenditure", cash_capex),
    (0.26, "Free cash flow", free_cash_flow),
]:
    ax.bar([position + offset for position in positions], values, width=0.24, label=label)

ax.set_xticks(list(positions), [f"FY{year}" for year in years])
ax.set_ylabel("USD million")
ax.legend()
fig.tight_layout()
plt.show()
```

如练习使用其他财年，调整查询年份，并用课堂核验的同口径数据更新三个断言。

### 讨论题与参考分析

1. **营业收入增长是否伴随净利率明显改善？** FY2025 营收由 245,122 增至 281,724，增长约 14.93%。净利润由 88,136 增至 101,832，增长约 15.54%。净利率从约 35.96% 升至 36.15%，约增加 0.19 个百分点。可继续查看毛利率与经营费用率解释利润构成。[FY2025 年报利润表](https://www.microsoft.com/investor/reports/ar25/index.html#income-statements)
2. **现金流是否支持利润增长？** FY2025 经营活动现金流增加 17,614，经营现金流与净利润的比值约为 1.34，FY2024 约为 1.35。两个年度的经营活动现金流均高于当期净利润。比值还受非现金调整及营运资本变动影响，可从间接法现金流量表选取一个调整项补充说明。[FY2025 年报现金流量表](https://www.microsoft.com/investor/reports/ar25/index.html#cash-flows-statements)
3. **为什么自由现金流下降？** 现金购置固定资产增加 20,074，大于经营活动现金流增量 17,614，两者之差导致同口径自由现金流减少 2,460，约下降 3.32%。管理层披露云和 AI 基础设施投资会增加成本，并持续评估扩建数据中心及服务器容量。现金购置支出包含的各项目分配应以正式披露为依据，无法用三表推算单项 AI 资本支出。[FY2025 年报现金流量表](https://www.microsoft.com/investor/reports/ar25/index.html#cash-flows-statements) · [FY2025 年报 MD&A](https://www.microsoft.com/investor/reports/ar25/index.html#discussion-analysis)
4. **如何复核 FY2025 ROE？** FY2024、FY2025 期末资产分别为 512,163 和 619,003，权益为 268,477 和 343,479。平均资产为 565,583，平均权益为 305,978。销售净利率约 36.15%，资产周转率约 0.4981 次，权益乘数约 1.8484 倍。用未舍入中间值相乘得 ROE 约 33.28%，和净利润除以平均权益的结果相同。[FY2025 年报资产负债表](https://www.microsoft.com/investor/reports/ar25/index.html#balance-sheets) · [FY2025 年报利润表](https://www.microsoft.com/investor/reports/ar25/index.html#income-statements)

### 教师参考 · 最新财年复核

按 FY2026 年报同口径比较，经营活动现金流比 FY2025 增加 46,773 百万美元，现金资本支出增加 51,397 百万美元。自由现金流从 71,611 降至 66,987 百万美元，下降约 6.46%。可追问学生两个年度是否观察到相同的现金流机制，以及哪些正式披露能支持进一步的业务判断。[FY2026 年报现金流量表](https://www.microsoft.com/investor/reports/ar26/index.html#cash-flows-statements)

### AI 辅助任务

把一条带来源的财报事实、自由现金流定义及原始科目名称交给 AI，要求它提出三条可通过年报检验的问题，并对每条列出可能用到的报表或附注。小组记录一条经查证的结论及一条证据不足的解释，再核对数值、因果关系和英文科目名。学生活动允许使用无 AI 模式，直接依年报目录完成同样的复核。

### 参考评分

| 项目 | 权重 |
| --- | --- |
| 财务数字、财年、单位和来源可核验 | 30% |
| 公式、平均余额、增量分解及结果正确 | 30% |
| 图表表达和分析逻辑清楚 | 20% |
| 分辨事实、管理层披露、分析判断和待核查线索 | 20% |
