# 采购助手接口字段草案

供组员对接时讨论，字段可随模块实现调整。

## 采购需求

| 字段 | 类型 | 示例 |
|---|---|---|
| product | string | Industrial Bearings |
| quantity | integer，至少 1 | 1000 |
| deadline_days | integer，至少 1 | 14 |
| priority | string | Lowest total cost / Fastest delivery |
| quotation_files | 文件列表 | supplier_b.csv |

## 报价提取结果

参考 sample_quotations.csv，每行代表一家供应商对该商品的报价。

| 字段 | 类型 | 示例 |
|---|---|---|
| supplier | string | B |
| product | string | Industrial Bearings |
| unit_price_sgd | number | 10.60 |
| shipping_per_unit_sgd | number | 0.60 |
| lead_days | integer | 12 |
| payment_terms | string | 30 days |

缺失的价钱或交期应提示人工核对，避免将缺失值当作零。

## 决策结果建议

总成本 = (单价 + 单件运费) × 数量。以上示例在 1,000 件、14 天交期和最低成本目标下，推荐 B，成本 S$11,200。没有供应商满足交期时显示提示，由采购人员调整条件。
