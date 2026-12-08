"""Audited statement rows and corresponding SEC XBRL concepts, when available."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    key: str
    name: str
    labels: tuple[str, ...]
    tags: tuple[str, ...] = ()
    sign: int = 1
    notes: str = ""


INCOME = (
    Field("revenue", "营业收入", ("Total revenue",), ("RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenues")),
    Field("cost_of_revenue", "营业成本", ("Total cost of revenue",), ("CostOfRevenue", "CostOfGoodsAndServicesSold")),
    Field("gross_profit", "毛利润", ("Gross margin",), ("GrossProfit",)),
    Field("research_and_development", "研发费用", ("Research and development",), ("ResearchAndDevelopmentExpense",)),
    Field("sales_and_marketing", "销售与营销费用", ("Sales and marketing",), ("SellingAndMarketingExpense",)),
    Field("general_and_administrative", "一般及行政费用", ("General and administrative",), ("GeneralAndAdministrativeExpense",)),
    Field("restructuring_expense", "减值及重组费用", ("Impairment and restructuring", "Impairment, integration, and restructuring", "Restructuring"), notes="单独列报时记录。"),
    Field("operating_income", "营业利润", ("Operating income",), ("OperatingIncomeLoss",)),
    Field("other_income", "其他净收益（费用）", ("Other income (expense), net", "Other income, net"), ("NonoperatingIncomeExpense",)),
    Field("pretax_income", "税前利润", ("Income before income taxes",), ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments")),
    Field("income_tax", "所得税费用", ("Provision for income taxes",), ("IncomeTaxExpenseBenefit",)),
    Field("net_income", "净利润", ("Net income",), ("NetIncomeLoss",)),
    Field("interest_expense", "利息费用", ("Interest expense",), ("InterestExpenseNonoperating", "InterestExpense"), -1, "重列为正额费用，来自其他净收益附注，包含公司在该行列报的融资租赁利息。"),
)

BALANCE = (
    Field("cash_and_equivalents", "现金及现金等价物", ("Cash and cash equivalents",), ("CashAndCashEquivalentsAtCarryingValue",)),
    Field("short_term_investments", "短期投资", ("Short-term investments", "Short-term investments (including securities loaned*"), ("ShortTermInvestments",)),
    Field("receivables", "应收账款净额", ("Accounts receivable, net of allowance for doubtful accounts*",), ("AccountsReceivableNetCurrent",)),
    Field("inventory", "存货", ("Inventories",), ("InventoryNet",)),
    Field("current_assets", "流动资产", ("Total current assets",), ("AssetsCurrent",)),
    Field("property_plant_equipment", "物业、厂房及设备净额", ("Property and equipment, net*",), ("PropertyPlantAndEquipmentNet",)),
    Field("goodwill", "商誉", ("Goodwill",), ("Goodwill",)),
    Field("intangible_assets", "无形资产净额", ("Intangible assets, net",), ("FiniteLivedIntangibleAssetsNet",)),
    Field("assets", "总资产", ("Total assets",), ("Assets",)),
    Field("accounts_payable", "应付账款", ("Accounts payable",), ("AccountsPayableCurrent",), notes="使用合并资产负债表的应付账款科目。"),
    Field("short_term_debt", "短期债务", ("Short-term debt",), ("ShortTermBorrowings", "CommercialPaper"), notes="与长期债务的流动部分分别列报。"),
    Field("current_long_term_debt", "一年内到期的长期债务", ("Current portion of long-term debt",), ("LongTermDebtCurrent",)),
    Field("current_liabilities", "流动负债", ("Total current liabilities",), ("LiabilitiesCurrent",)),
    Field("long_term_debt", "长期债务", ("Long-term debt",), ("LongTermDebtNoncurrent",)),
    Field("liabilities", "总负债", ("Total liabilities",), ("Liabilities",)),
    Field("equity", "股东权益", ("Total stockholders’ equity",), ("StockholdersEquity",)),
    Field("finance_lease_liability", "融资租赁负债", ("Total finance lease liabilities",), ("FinanceLeaseLiability",), notes="来自租赁附注，单独保留。"),
)

CASH = (
    Field("operating_cash_flow", "经营活动现金流净额", ("Net cash from operations",), ("NetCashProvidedByUsedInOperatingActivities",)),
    Field("investing_cash_flow", "投资活动现金流净额", ("Net cash used in investing",), ("NetCashProvidedByUsedInInvestingActivities",)),
    Field("financing_cash_flow", "筹资活动现金流净额", ("Net cash used in financing", "Net cash from (used in) financing"), ("NetCashProvidedByUsedInFinancingActivities",)),
    Field("capital_expenditure", "购建固定资产现金支出", ("Additions to property and equipment",), ("PaymentsToAcquirePropertyPlantAndEquipment",), -1, "现金流量表以流出列示，标准化为正额支出；融资租赁取得设备按非现金交易处理。"),
    Field("depreciation_and_amortization", "折旧、摊销及其他调整", ("Depreciation, amortization, and other",), notes="包含现金流量表同一行的其他调整，不可视为纯折旧及摊销。"),
    Field("stock_based_compensation", "股权激励费用", ("Stock-based compensation expense",), ("ShareBasedCompensation",)),
    Field("cash_acquisitions", "收购及无形／其他资产净支出", ("Acquisition of companies, net of cash acquired*",), sign=-1, notes="现金流量表的合并行，FY2025 起行名明确含处置净额。"),
    Field("cash_dividends", "已付现金股息", ("Common stock cash dividends paid",), ("PaymentsOfDividendsCommonStock",), -1),
    Field("stock_repurchases", "股票回购现金支出", ("Common stock repurchased",), ("PaymentsForRepurchaseOfCommonStock",), -1),
    Field("fx_effect", "汇率变动影响", ("Effect of exchange rates on cash and cash equivalents", "Effect of foreign exchange rates on cash and cash equivalents"), ("EffectOfExchangeRateOnCashAndCashEquivalents", "EffectOfExchangeRateOnCashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsIncludingDisposalGroupAndDiscontinuedOperations")),
    Field("net_cash_change", "现金及现金等价物净变动", ("Net change in cash and cash equivalents",), ("CashAndCashEquivalentsPeriodIncreaseDecrease", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsPeriodIncreaseDecreaseIncludingExchangeRateEffect")),
    Field("cash_beginning", "期初现金及现金等价物", ("Cash and cash equivalents, beginning of period",)),
    Field("cash_ending", "期末现金及现金等价物", ("Cash and cash equivalents, end of period",), ("CashAndCashEquivalentsAtCarryingValue",)),
)

SEGMENTS = {
    "Productivity and Business Processes": ("productivity", "生产力与业务流程"),
    "Intelligent Cloud": ("intelligent_cloud", "智能云"),
    "More Personal Computing": ("personal_computing", "更多个人计算"),
}
