# 医疗险条款结构化工作流

把条款、计划表和费率表整理成有出处的 JSON，供保险产品录入及复核使用。典型问题包括双栏条款阅读顺序错乱、把可选合同写成默认保障，以及误把按千元保额计价的附加险费率加到主险年费。

## 从一份样例开始

[合成资料](assets/sample-source.md)中的主险年交费率是 240 元，已选独立门诊合同按每千元保额收取 4 元。所选保额待补，组合总费率也待核对。样例还登记了医院范围条件，以及一条带例外的免责。各项可以从[成品 JSON](assets/sample-product-sanitized.json)追到证据位置。

在仓库根目录运行下列命令。使用 Python 3.9 或以上版本及标准库。

```sh
python scripts/intake_package.py validate --package assets/sample-product-sanitized.json
python scripts/run_regression.py
```

第一条返回 `status: valid` 及各集合记录数量。第二条运行 5 项结构回归，包含有效包、主附险费率错绑、空白填零、证据指向缺失来源、重复 ID。反例在临时目录生成。[用例集](assets/regression-cases-sanitized.json)另有 5 项业务核对，按原文和预期手工评估。结构检查的通过范围见[数据包规范](references/data-package.md)。

## 工作流

```mermaid
flowchart LR
  A["条款 / 计划表 / 费率表"] --> B["Skill 按任务加载规则"]
  B --> C[数据包与原文定位]
  C --> D[结构与引用校验]
  C --> E[业务复核]
```

- [SKILL.md](SKILL.md)提供操作入口和参考路由。`references/` 按条款解析、免责清单和合同费率分工。
- `assets/` 提供虚构原文、成品数据包、空包模板、[核对模板](assets/review-template.md)和回归场景。
- `scripts/` 提供只读命令行校验与结构回归。
- [医疗险对比表自检](skills/medical-insurance-compare-check/SKILL.md)可独立加载。粘贴对比草稿或摘录，即可核对版本、合同、费率和限制。

### 在 AI Agent 中加载

将带有 `SKILL.md` 的目录及其配套文件一起复制。主入库 Skill 使用仓库内容，独立对比自检使用 `skills/medical-insurance-compare-check/`。复制时省略 Git 元数据。

- Codex 使用项目级 `.agents/skills/` 或用户级 `~/.agents/skills/`。[Codex 加载说明](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
- Claude Code 使用项目级 `.claude/skills/` 或用户级 `~/.claude/skills/`。[Claude Code 加载说明](https://code.claude.com/docs/en/skills#where-skills-live)
- 其他支持 `SKILL.md` 的客户端按其文档选择导入方式或安装目录。

## 录入原则

- 分开记录已确认的保障、免责、依据缺失与不适用。
- 产品版本、合同或计划有歧义时，相关项保留待核对。
- 只有选购范围、单位及条件符合来源给出的计算规则时，才合计费率。

全部示例均为虚构。输出仅用于资料整理与对比核对。具体保障与费率以适用的正式材料为准。

## 协议与使用边界

本项目的 Skill 规则、示例、模板及配套校验脚本采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.en)（署名-非商业性使用-相同方式共享 4.0 国际许可协议）。

- 可以在非商业用途下复制、分享和改编。分享时按许可要求保留署名、许可链接，并标明所做修改。
- 公开分享改编版本须满足相同方式共享条款。
- 打包售卖、付费订阅分发等商业用途超出本许可的授权范围，须另行取得权利人的书面授权。完整条款及适用例外见 [LICENSE](LICENSE)。
