---
name: insurance-product-intake
description: "把保险产品条款、计划表和费率材料整理成有出处的结构化数据包。用于资料录入、版本变更或审核交接，含医疗险规则。"
---

# 保险产品结构化入库

使用本次授权材料，按产品、版本、合同和计划整理事实、来源及待核项。每包对应一个产品版本，保留原值、单位、适用条件、关键例外和原文定位。

| 当前任务 | 按需读取 |
| --- | --- |
| 版面、分条、编号与释义 | [条款解析](references/medical-clause-parsing.md) |
| 免责、例外和清单 | [免责与清单](references/medical-exclusion-lists.md) |
| 合同角色、选购状态和费率 | [合同与费率](references/medical-rates-contracts.md) |
| 包结构、字段和关联 | [数据包规范](references/data-package.md) |
| 复查常见错误 | [常见问题](references/known-issues-sanitized.md) |
| 审核交接 | [核对模板](assets/review-template.md) |

## 防错与交付

- 分开记录有原文支持的保障或免责、本次资料未提供、已取得但未整理，以及不适用。空白或横杠保留其原始状态。
- 对影响结论的版本、计划或合同歧义标待核对。先完成独立可核对的字段。
- 本次组合、计价单位及适用条件均匹配，或材料给出可核的换算规则时，才计算合计。
- 根据[空包模板](assets/package-template.json)整理资料并留下核对记录。使用 `python scripts/intake_package.py validate --package <package.json>` 校验结构和引用。业务核对与结构校验分别登记。
- 需要向其他应用交接时，可选做字段映射、展示和缺项状态检查。参考[独立对比自检 Skill](skills/medical-insurance-compare-check/SKILL.md)做改稿核对。
