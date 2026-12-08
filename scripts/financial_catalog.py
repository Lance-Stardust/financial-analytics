"""Metric definitions shared by the web app, exported data and tests."""

USD = "usd_millions"
PCT = "percent"
X = "multiple"
DAY = "days"

RAW = {
    "revenue": ("营业收入", "Revenue", "income"),
    "cost_of_revenue": ("营业成本", "Cost of revenue", "income"),
    "gross_profit": ("毛利润", "Gross profit", "income"),
    "research_and_development": ("研发费用", "Research and development", "income"),
    "sales_and_marketing": ("销售与营销费用", "Sales and marketing", "income"),
    "general_and_administrative": ("一般及行政费用", "General and administrative", "income"),
    "restructuring_expense": ("减值及重组费用", "Impairment and restructuring", "income"),
    "operating_income": ("营业利润", "Operating income", "income"),
    "other_income": ("其他收益（费用）净额", "Other income (expense), net", "income"),
    "pretax_income": ("税前利润", "Income before income taxes", "income"),
    "income_tax": ("所得税费用", "Income tax expense", "income"),
    "net_income": ("净利润", "Net income", "income"),
    "interest_expense": ("利息费用", "Interest expense", "income"),
    "assets": ("总资产", "Total assets", "balance"),
    "current_assets": ("流动资产", "Current assets", "balance"),
    "cash_and_equivalents": ("现金及现金等价物", "Cash and cash equivalents", "balance"),
    "short_term_investments": ("短期投资", "Short-term investments", "balance"),
    "receivables": ("应收账款净额", "Accounts receivable, net", "balance"),
    "inventory": ("存货", "Inventories", "balance"),
    "property_plant_equipment": ("物业、厂房及设备净额", "Property and equipment, net", "balance"),
    "goodwill": ("商誉", "Goodwill", "balance"),
    "intangible_assets": ("无形资产净额", "Intangible assets, net", "balance"),
    "accounts_payable": ("应付账款", "Accounts payable", "balance"),
    "liabilities": ("总负债", "Total liabilities", "balance"),
    "current_liabilities": ("流动负债", "Current liabilities", "balance"),
    "short_term_debt": ("短期债务", "Short-term debt", "balance"),
    "current_long_term_debt": ("一年内到期长期债务", "Current portion of long-term debt", "balance"),
    "long_term_debt": ("长期债务", "Long-term debt", "balance"),
    "finance_lease_liability": ("融资租赁负债", "Finance lease liabilities", "balance"),
    "equity": ("股东权益", "Stockholders’ equity", "balance"),
    "operating_cash_flow": ("经营活动现金流", "Operating cash flow", "cash"),
    "investing_cash_flow": ("投资活动现金流", "Investing cash flow", "cash"),
    "financing_cash_flow": ("筹资活动现金流", "Financing cash flow", "cash"),
    "capital_expenditure": ("资本性支出", "Cash additions to property and equipment", "cash"),
    "depreciation_and_amortization": ("折旧与摊销等", "Depreciation, amortization, and other", "cash"),
    "fx_effect": ("汇率变动影响", "Effect of exchange rate changes", "cash"),
    "net_cash_change": ("现金净变动", "Net change in cash and cash equivalents", "cash"),
    "cash_beginning": ("期初现金及现金等价物", "Cash and cash equivalents, beginning", "cash"),
    "cash_ending": ("期末现金及现金等价物", "Cash and cash equivalents, ending", "cash"),
    "cash_acquisitions": ("收购等投资现金支出", "Acquisitions and other investments", "cash"),
    "cash_dividends": ("支付现金股利", "Cash dividends paid", "cash"),
    "stock_repurchases": ("股份回购现金支出", "Cash paid for stock repurchases", "cash"),
    "stock_based_compensation": ("股权激励费用", "Stock-based compensation expense", "cash"),
    "segment_productivity_revenue": ("生产力与商务流程收入", "Productivity and Business Processes revenue", "segments"),
    "segment_intelligent_cloud_revenue": ("智能云收入", "Intelligent Cloud revenue", "segments"),
    "segment_personal_computing_revenue": ("更多个人计算收入", "More Personal Computing revenue", "segments"),
    "segment_productivity_operating_income": ("生产力与商务流程营业利润", "Productivity and Business Processes operating income", "segments"),
    "segment_intelligent_cloud_operating_income": ("智能云营业利润", "Intelligent Cloud operating income", "segments"),
    "segment_personal_computing_operating_income": ("更多个人计算营业利润", "More Personal Computing operating income", "segments"),
    "geography_us_revenue": ("美国地区收入", "United States revenue", "segments"),
    "geography_other_revenue": ("其他国家和地区收入", "Other countries revenue", "segments"),
}

AVERAGE_NOTE = "采用本财年期末与相邻上一财年期末余额的算术平均。缺失期初余额时显示 N/A。"
YOY_NOTE = "上一财年基数必须为正数，且财年必须相邻。否则显示 N/A。"
SEGMENT_NOTE = "仅比较同一分部呈报口径下的相邻财年。合并口径调整处显示 N/A。"
DEBT_NOTE = "按报表列示债务本金口径汇总。未计入作为独立科目列报的租赁负债。"
MARGIN_NOTE = "以本财年营业收入为分母。跨公司比较时应审阅收入和费用确认口径。"
TURNOVER_NOTE = "采用 365 天的固定财年惯例。该指标由年度合并报表估算。"
RAW_NOTES = {
    "interest_expense": "取其他收益（费用）附注所列利息费用，按正值记录，并保留公司在同一行列示的融资租赁利息。",
    "short_term_debt": "与一年内到期的长期债务分列。部分年报可按披露精度由流动负债明细与小计勾稽验证为零，详见年度来源记录。",
    "receivables": "使用流动应收账款净额。FY2016 辅助期初值按会计政策附注披露的追溯调整口径，调整依据见年度来源记录。",
    "capital_expenditure": "取现金流量表购买不动产及设备的现金流出并转换为正额。非现金融资租赁资本投入未计入。",
    "depreciation_and_amortization": "包含现金流量表在同一行列报的其他调整，分析时需按披露口径解释。",
    "cash_acquisitions": "使用现金流量表中的合并行，可能包含无形和其他资产购买，以及当期披露的处置款净额。",
    "geography_us_revenue": "按客户所在地归属。对应 FY2026 年报提供的同口径比较数据。",
    "geography_other_revenue": "按客户所在地归属。对应 FY2026 年报提供的同口径比较数据。",
}

# Description covers the financial meaning and analysis use, while limitations
# document data availability, accounting interpretation and comparability.
DERIVED = {
    "capex": ("资本性支出", "Capital expenditure", USD, "cash", "购建不动产及设备的现金支出（正值）",
              ("capital_expenditure",), "衡量不动产及设备的现金再投资规模。", "不含通过融资租赁形成的非现金资本投入。"),
    "free_cash_flow": ("自由现金流", "Free cash flow", USD, "cash", "经营活动现金流 − 资本性支出",
                       ("operating_cash_flow", "capital_expenditure"), "估算经营回款满足现金资本投入后的余量。", "项目定义为经营活动现金流减现金购建不动产及设备支出，未扣收购支出及融资租赁本金。"),
    "gross_margin": ("毛利率", "Gross margin", PCT, "profit", "毛利润 ÷ 营业收入",
                     ("gross_profit", "revenue"), "观察产品与服务收入扣除直接成本后的留存比例。", MARGIN_NOTE),
    "operating_margin": ("营业利润率", "Operating margin", PCT, "profit", "营业利润 ÷ 营业收入",
                         ("operating_income", "revenue"), "观察收入扣除经营费用后的盈利水平。", MARGIN_NOTE),
    "net_margin": ("净利率", "Net margin", PCT, "profit", "净利润 ÷ 营业收入",
                   ("net_income", "revenue"), "观察每单位收入最终形成的会计利润。", "同时受非经营收益、所得税等影响。"),
    "roa": ("总资产收益率", "Return on assets", PCT, "profit", "净利润 ÷ 平均总资产",
            ("net_income", "assets"), "衡量资产形成税后利润的效率。", AVERAGE_NOTE),
    "roe": ("净资产收益率", "Return on equity", PCT, "profit", "净利润 ÷ 平均股东权益",
            ("net_income", "equity"), "衡量股东账面资本获得的税后回报。", AVERAGE_NOTE),
    "current_ratio": ("流动比率", "Current ratio", X, "solvency", "流动资产 ÷ 流动负债",
                      ("current_assets", "current_liabilities"), "衡量流动资产的期末短债覆盖水平。", "为期末截面指标，未反映子项目具体到期时间。"),
    "quick_ratio": ("速动比率", "Quick ratio", X, "solvency", "（现金及现金等价物 + 短期投资 + 应收账款净额）÷ 流动负债",
                    ("cash_and_equivalents", "short_term_investments", "receivables", "current_liabilities"), "衡量流动性较高的资产对流动负债的覆盖水平。", "分子只纳入列示的三项，未将存货和其他流动资产列入。"),
    "debt_ratio": ("资产负债率", "Liabilities-to-assets ratio", PCT, "solvency", "总负债 ÷ 总资产",
                   ("liabilities", "assets"), "衡量资产由负债提供资金的比例。", "分子包括非计息负债和其他负债。"),
    "interest_bearing_debt": ("有息债务（报表口径）", "Interest-bearing debt", USD, "solvency", "短期债务 + 一年内到期长期债务 + 长期债务",
                              ("short_term_debt", "current_long_term_debt", "long_term_debt"), "跟踪报表上披露的借款与债务存量。", DEBT_NOTE),
    "interest_coverage": ("利息保障倍数", "Interest coverage", X, "solvency", "营业利润 ÷ 利息费用",
                          ("operating_income", "interest_expense"), "估计主营经营盈利对损益中披露的利息费用覆盖程度。", "本项目采用营业利润作分子。利息费用取附注发生额，含同一行列示的融资租赁利息。倍数未反映本金到期。"),
    "debt_to_equity": ("有息债务权益比", "Interest-bearing debt to equity", X, "solvency", "有息债务 ÷ 股东权益",
                       ("interest_bearing_debt", "equity"), "观察债务筹资相对于账面权益的规模。", DEBT_NOTE),
    "asset_turnover": ("总资产周转率", "Total asset turnover", X, "efficiency", "营业收入 ÷ 平均总资产",
                       ("revenue", "assets"), "衡量平均资产创造收入的效率。", AVERAGE_NOTE),
    "inventory_turnover": ("存货周转率", "Inventory turnover", X, "efficiency", "营业成本 ÷ 平均存货",
                           ("cost_of_revenue", "inventory"), "估算报告期内存货的周转频率。", AVERAGE_NOTE + " 云服务等非存货成本也会纳入合并营业成本。"),
    "receivable_turnover": ("应收账款周转率", "Accounts receivable turnover", X, "efficiency", "营业收入 ÷ 平均应收账款净额",
                            ("revenue", "receivables"), "估算收入转化为回款的速度。", AVERAGE_NOTE + " 总收入用作赊销收入的替代。"),
    "days_inventory": ("存货周转天数", "Days inventory outstanding", DAY, "efficiency", "365 ÷ 存货周转率",
                       ("inventory_turnover",), "估算存货资金占用持续时间。", TURNOVER_NOTE + " 合并成本包含服务业务。"),
    "days_receivable": ("应收账款周转天数", "Days sales outstanding", DAY, "efficiency", "365 ÷ 应收账款周转率",
                        ("receivable_turnover",), "估算销售收入形成应收后至收款的平均时间。", TURNOVER_NOTE + " 总收入用作赊销收入的替代。"),
    "days_payable": ("应付账款周转天数", "Days payable outstanding", DAY, "efficiency", "365 × 平均应付账款 ÷ 营业成本",
                     ("accounts_payable", "cost_of_revenue"), "估算应付账款融资持续时间。", TURNOVER_NOTE + " 合并营业成本用作采购额替代。"),
    "cash_conversion_cycle": ("现金转换周期", "Cash conversion cycle", DAY, "efficiency", "存货周转天数 + 应收账款周转天数 − 应付账款周转天数",
                              ("days_inventory", "days_receivable", "days_payable"), "估算从营运资金投入到回收的时间。", "各组成天数均为合并年度代理值。云服务的预收、递延收入和设备投资可能弱化其解释力。"),
    "revenue_growth": ("营业收入同比", "Revenue growth, year-over-year", PCT, "growth", "本财年营业收入 ÷ 上财年营业收入 − 1",
                       ("revenue",), "衡量公司业务规模年度增长。", YOY_NOTE),
    "net_income_growth": ("净利润同比", "Net income growth, year-over-year", PCT, "growth", "本财年净利润 ÷ 上财年净利润 − 1",
                          ("net_income",), "观察本财年归属利润变动幅度。", YOY_NOTE),
    "assets_growth": ("总资产同比", "Total assets growth, year-over-year", PCT, "growth", "本财年总资产 ÷ 上财年总资产 − 1",
                      ("assets",), "观察资产投入与并购对资产规模的变化。", YOY_NOTE),
    "revenue_cagr": ("营业收入五年复合增速", "Five-year revenue CAGR", PCT, "growth", "（本财年营业收入 ÷ 五个财年前营业收入）^(1/5) − 1",
                     ("revenue",), "观察平滑后的中期收入增长水平。", "要求跨度为五个完整财年且两个端点均为正数。"),
    "segment_productivity_growth": ("生产力与商务流程收入同比", "Productivity and Business Processes revenue growth", PCT, "growth", "本财年分部收入 ÷ 上财年分部收入 − 1",
                                    ("segment_productivity_revenue",), "观察该分部对公司增长的贡献。", SEGMENT_NOTE),
    "segment_cloud_growth": ("智能云收入同比", "Intelligent Cloud revenue growth", PCT, "growth", "本财年分部收入 ÷ 上财年分部收入 − 1",
                             ("segment_intelligent_cloud_revenue",), "观察合并智能云分部增长。", SEGMENT_NOTE),
    "segment_personal_growth": ("更多个人计算收入同比", "More Personal Computing revenue growth", PCT, "growth", "本财年分部收入 ÷ 上财年分部收入 − 1",
                                ("segment_personal_computing_revenue",), "观察设备、游戏、搜索和相关业务组成分部的增长。", SEGMENT_NOTE),
    "operating_cash_to_net_income": ("经营现金流／净利润", "Operating cash flow to net income", X, "cash", "经营活动现金流 ÷ 净利润",
                                    ("operating_cash_flow", "net_income"), "观察税后会计利润得到经营现金流支持的程度。", "净利润小于或等于零时显示 N/A。营运资本和非现金费用会影响两者差异。"),
    "operating_cash_margin": ("经营现金流率", "Operating cash flow margin", PCT, "cash", "经营活动现金流 ÷ 营业收入",
                              ("operating_cash_flow", "revenue"), "衡量每单位收入转化为经营净现金流的程度。", MARGIN_NOTE),
    "free_cash_flow_margin": ("自由现金流率", "Free cash flow margin", PCT, "cash", "自由现金流 ÷ 营业收入",
                              ("free_cash_flow", "revenue"), "观察扣除现金资本支出之后的收入变现程度。", "受项目的现金资本支出口径和支出节奏影响。"),
    "equity_multiplier": ("权益乘数", "Equity multiplier", X, "dupont", "平均总资产 ÷ 平均股东权益",
                          ("assets", "equity"), "杜邦模型的杠杆因子，反映平均资产相对平均权益规模。", AVERAGE_NOTE),
    "dupont_roe": ("杜邦分解 ROE", "Three-factor DuPont ROE", PCT, "dupont", "净利率 × 总资产周转率 × 权益乘数",
                  ("net_margin", "asset_turnover", "equity_multiplier"), "同时观察盈利能力、资产效率和杠杆如何共同形成 ROE。", "三项因子使用同一财年、相同平均余额与合并口径。"),
    "cost_ratio": ("营业成本率", "Cost-of-revenue ratio", PCT, "structure", "营业成本 ÷ 营业收入",
                   ("cost_of_revenue", "revenue"), "观察营业成本占收入的比例。", MARGIN_NOTE),
    "rd_ratio": ("研发费用率", "Research and development expense ratio", PCT, "structure", "研发费用 ÷ 营业收入",
                 ("research_and_development", "revenue"), "观察收入中用于当期研发费用的比例。", MARGIN_NOTE),
    "sales_ratio": ("销售与营销费用率", "Sales and marketing expense ratio", PCT, "structure", "销售与营销费用 ÷ 营业收入",
                    ("sales_and_marketing", "revenue"), "观察营销与销售费用的投入强度。", MARGIN_NOTE),
    "admin_ratio": ("一般及行政费用率", "General and administrative expense ratio", PCT, "structure", "一般及行政费用 ÷ 营业收入",
                    ("general_and_administrative", "revenue"), "观察收入中的一般及行政费用负担。", MARGIN_NOTE),
    "current_asset_share": ("流动资产占比", "Current assets share", PCT, "structure", "流动资产 ÷ 总资产",
                            ("current_assets", "assets"), "观察公司资产的期限结构。", "基于财年期末报表。"),
    "ppe_share": ("物业、厂房及设备占比", "Property and equipment share", PCT, "structure", "物业、厂房及设备净额 ÷ 总资产",
                  ("property_plant_equipment", "assets"), "观察长期有形资产相对总资产的规模。", "基于折旧后账面金额，包括满足会计确认条件的融资租赁使用权资产。"),
    "current_liability_share": ("流动负债占比", "Current liabilities share", PCT, "structure", "流动负债 ÷ 总负债",
                                ("current_liabilities", "liabilities"), "观察公司负债的期限结构。", "基于财年期末报表，含经营性和融资性项目。"),
    "equity_ratio": ("权益资产比", "Equity-to-assets ratio", PCT, "structure", "股东权益 ÷ 总资产",
                     ("equity", "assets"), "观察公司资产由权益提供资金的比例。", "基于财年期末报表账面值。"),
    "investing_cash_margin": ("投资现金流／收入", "Investing cash flow to revenue", PCT, "structure", "投资活动现金流 ÷ 营业收入",
                              ("investing_cash_flow", "revenue"), "衡量投资净现金流相对于经营规模的强度。", "遵循现金流量表有符号净额，期间内购买和处置会互相抵消。"),
    "financing_cash_margin": ("筹资现金流／收入", "Financing cash flow to revenue", PCT, "structure", "筹资活动现金流 ÷ 营业收入",
                              ("financing_cash_flow", "revenue"), "衡量筹资净现金流相对于经营规模的强度。", "遵循有符号净额，负数反映包括股东分配或偿还债务在内的净流出。"),
}


def build_catalog(extra_fields):
    catalog = {}
    statement_names = {"income": "合并利润表及附注", "balance": "合并资产负债表", "cash": "合并现金流量表", "segments": "分部附注"}
    for key, (zh, en, category) in RAW.items():
        default_note = "财年披露和可比性说明见原始数据来源。"
        if key.startswith("segment_"):
            default_note = "对应 FY2026 年报分部附注提供的同口径比较数据。"
        catalog[key] = {
            "zh": zh, "en": en, "unit": USD, "category": category,
            "formula": "标准化金额（美元）÷ 1,000,000",
            "description": f"用于识别{zh}的财年变化和合并财务结构。",
            "limitations": RAW_NOTES.get(key, default_note),
            "sources": [key], "statement_name": statement_names[category],
        }
    for key, metadata in extra_fields.items():
        if key not in catalog:
            category = metadata["statement"]
            catalog[key] = {
                "zh": metadata.get("label_zh") or metadata.get("label") or key,
                "en": metadata.get("label_en") or metadata.get("label") or key,
                "unit": USD, "category": category,
                "formula": "标准化金额（美元）÷ 1,000,000",
                "description": "追踪公司披露项目的财年变化。",
                "limitations": "如出现缺失，详见原始数据来源。",
                "sources": [key], "statement_name": statement_names.get(category, category),
            }
    for key, (zh, en, unit, category, formula, source_keys, description, limitations) in DERIVED.items():
        catalog[key] = {
            "zh": zh, "en": en, "unit": unit, "category": category,
            "formula": formula, "description": description, "limitations": limitations,
            "sources": list(source_keys),
        }
    return catalog
