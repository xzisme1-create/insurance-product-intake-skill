# 数据包 0.1

以[空包模板](../assets/package-template.json)的集合为准。包头含 `schema_version`、`package_id`、`product_id`、`version_id`、`supersedes_package_id`、`change_kind` 和 `scope`。局部补录可将不涉及的集合保留为空数组。

| 集合 | 主要关联 |
| --- | --- |
| products、versions | 每包恰好各一项，与包头匹配；版本关联产品 |
| sources、contracts、plans、facts | 各记录关联产品版本，适用范围随记录保存 |
| plan_components、benefits | 计划关联适用合同；责任关联对应组件 |
| evidence | 指向事实或责任，记录来源和定位 |
| rate_tables、rate_rows、plan_rates | 表绑定合同和资料，行归属表，费率绑定连接表和计划组件 |

每条记录有集合内唯一的 `id`。 `source_document_ids` 指向来源记录。 `plans.binding_summary.bound_rate_table_ids` 与实际费率绑定一致。清单用 `facts.value` 记录类型和范围，限制与例外可用事实和责任字段保存。金额用十进制字符串，保留 `raw_amount` 和 `cell_status`。出处定位示例见[成品包](../assets/sample-product-sanitized.json)。

校验器检查结构、引用、合同与费率绑定、空白和横杠金额。原件还原、适用条件及语义需按业务规则逐项核对。
