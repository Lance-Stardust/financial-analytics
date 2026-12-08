window.FINANCIAL_INSIGHTS = {
  asOf: '2026-12-08',
  years: [2025, 2026],
  summary: 'FY2026 营收增长 17.79%，智能云贡献约 63% 的增量。经营现金流增长 34.35%，现金资本开支增长 79.62%，自由现金流下降 6.46%。',
  items: [
    {
      category: '盈利能力',
      title: '费用率回落，营业利润率继续上升',
      finding: '毛利率由 68.82% 降至 67.94%，营业费用率由 23.20% 降至 21.16%，营业利润率升至 46.78%。',
      disclosure: '管理层将毛利率下降归因于 AI 基础设施投入及 AI 产品使用增长，云端效率提升部分抵消了成本压力。',
      interpretation: '营收增长快于整体营业费用，抵消了本期毛利率下降。净利润增长 31.34%。公司剔除 OpenAI 投资净损益后的增幅为 22.13%。',
      uncertainty: '公开资料难以量化 AI 训练、推理及产品组合各自对公司毛利率的影响。',
      sources: [
        { label: 'FY2026 经营讨论', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#discussion-analysis' },
        { label: 'FY2026 附注 3｜其他净收益', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#other-income' }
      ]
    },
    {
      category: '成长能力',
      title: '智能云贡献约 63% 的收入增量',
      finding: 'FY2026 合并营收增加 501.15 亿美元，智能云贡献 315.26 亿美元，生产力与业务流程贡献 191.86 亿美元，更多个人计算收入减少 5.97 亿美元。',
      disclosure: '管理层披露 Azure 及其他云服务营收增长 41%，Microsoft 365 商用云营收增长 17%，Xbox 营收下降 7%。',
      interpretation: '收入增长主要来自两个企业服务分部。智能云营业利润率由 41.96% 降至 41.35%，收入增长快于营业利润增长。',
      uncertainty: '分部构成于 FY2025 起变化，按 FY2026 附注所列现行口径比较 FY2024 至 FY2026。',
      sources: [
        { label: 'FY2026 附注 18｜分部和地区', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#segment-information-geo-data' },
        { label: 'FY2026 经营讨论', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#discussion-analysis' }
      ]
    },
    {
      category: '现金流',
      title: '经营现金大增，自由现金流仍下滑',
      finding: '经营现金流从 1,361.62 亿美元增至 1,829.35 亿美元，现金资本开支由 645.51 亿美元增至 1,159.48 亿美元，自由现金流下降 6.46%。',
      disclosure: '管理层表示，收到更多客户现金及现金所得税减少推动经营现金流增长，供应商付款增加有所抵消。',
      interpretation: '经营现金流为净利润的 1.37 倍，现金资本开支占用经营现金流的比例升至 63.38%。现金资本开支的增长超过经营现金流增量。',
      uncertainty: '现金口径未纳入通过融资租赁取得的非现金资产，公开报表也未单列新增数据中心的回收期。',
      sources: [
        { label: 'FY2026 现金流量表', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#cash-flows-statements' },
        { label: 'FY2026 经营讨论', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#discussion-analysis' },
        { label: 'FY2026 附注 13｜租赁', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#leases' }
      ]
    },
    {
      category: '偿债能力',
      title: '负债率下行，需同时看融资租赁',
      finding: '资产负债率降至 41.67%，流动比率降至 1.23 倍，速动比率降至 0.93 倍，表内借款余额降至 402.94 亿美元。',
      disclosure: '融资租赁负债增至 665.94 亿美元。附注另披露 3,291 亿美元主要与数据中心有关的尚未开始额外租赁，部分受合同条件约束。',
      interpretation: '权益增长快于负债，整体负债率下降。流动性及租赁因素可结合可用资金和未来合同现金支出复核。',
      uncertainty: '未来租赁现金流受合同条件与实际起租时间影响，尚未开始租赁与已确认账面负债分别披露。',
      sources: [
        { label: 'FY2026 资产负债表', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#balance-sheets' },
        { label: 'FY2026 附注 13｜租赁', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#leases' }
      ]
    },
    {
      category: '营运能力',
      title: '固定资产扩张快于收入增长',
      finding: 'FY2026 总资产增长 22.52%，营收增长 17.79%。净物业和设备约占总资产 41.28%，总资产周转率从 0.50 降至 0.48 倍。',
      disclosure: '公司在经营讨论中披露持续投入 AI 基础设施，并扩充数据中心与服务器容量。',
      interpretation: '资产积累速度高于同期收入扩张。可跟踪新增资产投入使用后，资产周转率与云业务利润率如何联动。',
      uncertainty: '应收账款周转使用全部营收作为赊销收入的代理，受不同产品合同与开票时点影响。',
      sources: [
        { label: 'FY2026 资产负债表', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#balance-sheets' },
        { label: 'FY2026 经营讨论', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#discussion-analysis' }
      ]
    },
    {
      category: '综合分析',
      title: '净利率推动杜邦 ROE 上升',
      finding: 'ROE 由 33.28% 升至 34.04%。净利率从 36.15% 升至 40.31%，资产周转率与权益乘数下降。',
      disclosure: '公司报告 OpenAI 投资净损益的税后影响从 FY2025 的 −36.20 亿美元变为 FY2026 的 +49.63 亿美元。',
      interpretation: '净利率改善抵消资产周转及权益乘数下行。按公司调整净利润复算的教学 ROE 从 34.46% 降至 32.78%，体现口径对结论的影响。',
      uncertainty: '两点均值可用于年度比较，年度间资产收购和投产节奏还需更细期间的数据。',
      sources: [
        { label: 'FY2026 经营讨论｜调整净利润', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#discussion-analysis' },
        { label: 'FY2025 资产负债表', url: 'https://www.microsoft.com/investor/reports/ar25/index.html#balance-sheets' },
        { label: 'FY2026 资产负债表', url: 'https://www.microsoft.com/investor/reports/ar26/index.html#balance-sheets' }
      ]
    }
  ]
};
