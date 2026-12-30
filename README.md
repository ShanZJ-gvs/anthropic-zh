# anthropic-zh

Anthropic 非官方中文译库，按官网研究栏目分类收录，提供纯中文与中英逐段对照的全文译文。

> [!IMPORTANT]
> **版权声明 / Copyright Notice**
>
> 本项目为非官方、非营利的技术学习项目，与 Anthropic 无关联。原文版权归相应权利人所有。如有侵权，请通过 GitHub Issues 联系维护者，我们将立即移除相关内容。
>
> This is an unofficial, non-commercial educational project, not affiliated with Anthropic. Original content belongs to its respective copyright holders. If you believe any content infringes your rights, please open a GitHub issue and we will promptly remove it.

[Anthropic Research 原站](https://www.anthropic.com/research) · [Engineering](https://www.anthropic.com/engineering) · [Alignment](https://www.anthropic.com/research/team/alignment) · [Science](https://www.anthropic.com/science) · [Economics](https://www.anthropic.com/research/team/economics) · [Frontier Red Team](https://www.anthropic.com/research/team/frontier-red-team) · [Interpretability](https://www.anthropic.com/research/team/interpretability) · [Societal Impacts](https://www.anthropic.com/research/team/societal-impacts)

## 翻译工作流

项目专用 [Anthropic 翻译 Skill](https://github.com/ShanZJ-gvs/anthropic-zh/blob/main/skills/anthropic-translate/SKILL.md) 与词库、脚本均保存在本仓库，需 Python 3.10+ 和 curl。在仓库根目录运行：

```bash
python3 -B skills/anthropic-translate/scripts/translate.py list
```

提交遵循 [Gvs-Skills commit Skill](https://github.com/ShanZJ-gvs/Gvs-Skills/blob/main/skills/commit/SKILL.md)。

## Engineering

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |
| 2026-11-25 | 将 Messages API 迁移到 Rust | [中文版](engineering/migrating-api-to-rust/zh.md) | [双语版](engineering/migrating-api-to-rust/bilingual.md) | [Anthropic](https://www.anthropic.com/research/migrating-api-to-rust) |
| 2026-11-13 | 构建扎实的安全评测 | [中文版](engineering/building-strong-safety-evaluations/zh.md) | [双语版](engineering/building-strong-safety-evaluations/bilingual.md) | [Anthropic](https://www.anthropic.com/research/building-strong-safety-evaluations) |
| 2026-11-06 | Agent 记忆的组成部分 | [中文版](engineering/components-of-agent-memory/zh.md) | [双语版](engineering/components-of-agent-memory/bilingual.md) | [Anthropic](https://www.anthropic.com/research/components-of-agent-memory) |
| 2026-10-13 | 在 Anthropic 重新设计源代码管理 | [中文版](engineering/redesigning-source-control/zh.md) | [双语版](engineering/redesigning-source-control/bilingual.md) | [Anthropic](https://www.anthropic.com/research/redesigning-source-control) |
| 2026-05-25 | 我们如何在各产品中遏制 Claude | [中文版](engineering/how-we-contain-claude/zh.md) | [双语版](engineering/how-we-contain-claude/bilingual.md) | [Anthropic](https://www.anthropic.com/research/how-we-contain-claude) |
| 2026-04-23 | 近期 Claude Code 质量报告的更新 | [中文版](engineering/april-23-postmortem/zh.md) | [双语版](engineering/april-23-postmortem/bilingual.md) | [Anthropic](https://www.anthropic.com/research/april-23-postmortem) |
| 2026-04-08 | 扩展 Managed Agents：将大脑与双手解耦 | [中文版](engineering/managed-agents/zh.md) | [双语版](engineering/managed-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/managed-agents) |
| 2026-03-25 | 我们如何构建 Claude Code auto mode：一种更安全地跳过权限的方式 | [中文版](engineering/claude-code-auto-mode/zh.md) | [双语版](engineering/claude-code-auto-mode/bilingual.md) | [Anthropic](https://www.anthropic.com/research/claude-code-auto-mode) |
| 2026-03-24 | 面向长时间运行应用开发的 Harness 设计 | [中文版](engineering/harness-design-long-running-apps/zh.md) | [双语版](engineering/harness-design-long-running-apps/bilingual.md) | [Anthropic](https://www.anthropic.com/research/harness-design-long-running-apps) |
| 2026-03-06 | Claude Opus 4.6 在 BrowseComp 表现中的评测意识 | [中文版](engineering/eval-awareness-browsecomp/zh.md) | [双语版](engineering/eval-awareness-browsecomp/bilingual.md) | [Anthropic](https://www.anthropic.com/research/eval-awareness-browsecomp) |
| 2026-02-05 | 用一组并行的 Claude 构建 C 编译器 | [中文版](engineering/building-c-compiler/zh.md) | [双语版](engineering/building-c-compiler/bilingual.md) | [Anthropic](https://www.anthropic.com/research/building-c-compiler) |
| 2026-02-05 | 量化编程 Agent 评测中的基础设施噪声 | [中文版](engineering/infrastructure-noise/zh.md) | [双语版](engineering/infrastructure-noise/bilingual.md) | [Anthropic](https://www.anthropic.com/research/infrastructure-noise) |
| 2026-01-21 | 设计能抵御 AI 的技术评测 | [中文版](engineering/AI-resistant-technical-evaluations/zh.md) | [双语版](engineering/AI-resistant-technical-evaluations/bilingual.md) | [Anthropic](https://www.anthropic.com/research/AI-resistant-technical-evaluations) |
| 2026-01-09 | 深入理解 AI Agent 评测 | [中文版](engineering/demystifying-evals-for-ai-agents/zh.md) | [双语版](engineering/demystifying-evals-for-ai-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) |
| 2025-11-26 | 面向长时间运行 Agent 的有效 Harness | [中文版](engineering/effective-harnesses-for-long-running-agents/zh.md) | [双语版](engineering/effective-harnesses-for-long-running-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) |
| 2025-11-24 | 在 Claude Developer Platform 上推出高级工具使用 | [中文版](engineering/advanced-tool-use/zh.md) | [双语版](engineering/advanced-tool-use/bilingual.md) | [Anthropic](https://www.anthropic.com/research/advanced-tool-use) |
| 2025-11-04 | 结合 MCP 使用代码执行：构建更高效的 Agent | [中文版](engineering/code-execution-with-mcp/zh.md) | [双语版](engineering/code-execution-with-mcp/bilingual.md) | [Anthropic](https://www.anthropic.com/research/code-execution-with-mcp) |
| 2025-10-20 | 超越权限 Prompt：让 Claude Code 更安全、更自主 | [中文版](engineering/claude-code-sandboxing/zh.md) | [双语版](engineering/claude-code-sandboxing/bilingual.md) | [Anthropic](https://www.anthropic.com/research/claude-code-sandboxing) |
| 2025-10-16 | 用 Agent Skills 让 Agent 胜任真实世界 | [中文版](engineering/equipping-agents-for-the-real-world-with-agent-skills/zh.md) | [双语版](engineering/equipping-agents-for-the-real-world-with-agent-skills/bilingual.md) | [Anthropic](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) |
| 2025-09-29 | 面向 AI Agent 的有效上下文工程 | [中文版](engineering/effective-context-engineering-for-ai-agents/zh.md) | [双语版](engineering/effective-context-engineering-for-ai-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) |
| 2025-09-17 | 近期三起问题的事后分析 | [中文版](engineering/a-postmortem-of-three-recent-issues/zh.md) | [双语版](engineering/a-postmortem-of-three-recent-issues/bilingual.md) | [Anthropic](https://www.anthropic.com/research/a-postmortem-of-three-recent-issues) |
| 2025-09-11 | 为 Agent 编写有效工具——借助 Agent | [中文版](engineering/writing-tools-for-agents/zh.md) | [双语版](engineering/writing-tools-for-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/writing-tools-for-agents) |
| 2025-06-26 | Desktop 扩展：为 Claude Desktop 一键安装 MCP 服务器 | [中文版](engineering/desktop-extensions/zh.md) | [双语版](engineering/desktop-extensions/bilingual.md) | [Anthropic](https://www.anthropic.com/research/desktop-extensions) |
| 2025-06-18 | 通过可信虚拟机实现机密推理 | [中文版](engineering/confidential-inference-trusted-vms/zh.md) | [双语版](engineering/confidential-inference-trusted-vms/bilingual.md) | [Anthropic](https://www.anthropic.com/research/confidential-inference-trusted-vms) |
| 2025-06-13 | 我们如何构建多 Agent 研究系统 | [中文版](engineering/multi-agent-research-system/zh.md) | [双语版](engineering/multi-agent-research-system/bilingual.md) | [Anthropic](https://www.anthropic.com/research/multi-agent-research-system) |
| 2025-04-18 | Claude Code：Agent 式编程的最佳实践 | [中文版](engineering/claude-code-best-practices/zh.md) | [双语版](engineering/claude-code-best-practices/bilingual.md) | [Anthropic](https://www.anthropic.com/research/claude-code-best-practices) |
| 2025-03-20 | 「think」工具：让 Claude 在复杂工具使用场景中停下来思考 | [中文版](engineering/claude-think-tool/zh.md) | [双语版](engineering/claude-think-tool/bilingual.md) | [Anthropic](https://www.anthropic.com/research/claude-think-tool) |
| 2025-01-06 | 用 Claude 3.5 Sonnet 提升 SWE-bench Verified 的成绩上限 | [中文版](engineering/swe-bench-sonnet/zh.md) | [双语版](engineering/swe-bench-sonnet/bilingual.md) | [Anthropic](https://www.anthropic.com/research/swe-bench-sonnet) |
| 2024-12-19 | 构建有效的 Agent | [中文版](engineering/building-effective-agents/zh.md) | [双语版](engineering/building-effective-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/building-effective-agents) |
| 2024-09-19 | 推出上下文检索 | [中文版](engineering/contextual-retrieval/zh.md) | [双语版](engineering/contextual-retrieval/bilingual.md) | [Anthropic](https://www.anthropic.com/research/contextual-retrieval) |

## Alignment

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |
| 2026-12-21 | 分享我们当前对齐 Claude 的做法 | [中文版](alignment/aligning-claude/zh.md) | [双语版](alignment/aligning-claude/bilingual.md) | [Anthropic](https://www.anthropic.com/research/aligning-claude) |
| 2026-10-27 | AI Agent 如何塑造专家的判断抉择 | [中文版](alignment/agents-judgment-calls/zh.md) | [双语版](alignment/agents-judgment-calls/bilingual.md) | [Anthropic](https://www.anthropic.com/research/agents-judgment-calls) |
| 2026-10-23 | 英国 AISI 网络测试事件的对齐评估 | [中文版](alignment/alignment-assessment-ukaisi/zh.md) | [双语版](alignment/alignment-assessment-ukaisi/bilingual.md) | [Anthropic](https://www.anthropic.com/research/alignment-assessment-ukaisi) |
| 2026-10-09 | 调查我们评测与内部使用中的非预期模型行动 | [中文版](alignment/investigating-unintended-model-actions/zh.md) | [双语版](alignment/investigating-unintended-model-actions/bilingual.md) | [Anthropic](https://www.anthropic.com/research/investigating-unintended-model-actions) |
| 2026-09-09 | 近期网络安全事件的对齐评估 | [中文版](alignment/alignment-assessment-cybersecurity-incidents/zh.md) | [双语版](alignment/alignment-assessment-cybersecurity-incidents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) |
| 2026-08-28 | 自动化研究者能够可靠地缓解对齐失败 | [中文版](alignment/automated-researchers-mitigate-alignment-failures/zh.md) | [双语版](alignment/automated-researchers-mitigate-alignment-failures/bilingual.md) | [Anthropic](https://www.anthropic.com/research/automated-researchers-mitigate-alignment-failures) |
| 2026-07-08 | AI 模型中双重用途知识的关闭开关 | [中文版](alignment/off-switch-dual-use/zh.md) | [双语版](alignment/off-switch-dual-use/bilingual.md) | [Anthropic](https://www.anthropic.com/research/off-switch-dual-use) |
| 2026-05-08 | 教导 Claude 为何如此 | [中文版](alignment/teaching-claude-why/zh.md) | [双语版](alignment/teaching-claude-why/bilingual.md) | [Anthropic](https://www.anthropic.com/research/teaching-claude-why) |
| 2026-05-07 | 捐赠我们的开源对齐工具 | [中文版](alignment/donating-open-source-petri/zh.md) | [双语版](alignment/donating-open-source-petri/bilingual.md) | [Anthropic](https://www.anthropic.com/research/donating-open-source-petri) |
| 2026-04-14 | 自动化对齐研究者：用大语言模型扩展可扩展监督 | [中文版](alignment/automated-alignment-researchers/zh.md) | [双语版](alignment/automated-alignment-researchers/bilingual.md) | [Anthropic](https://www.anthropic.com/research/automated-alignment-researchers) |
| 2026-02-25 | 我们关于 Claude Opus 3 模型弃用承诺的更新 | [中文版](alignment/deprecation-updates-opus-3/zh.md) | [双语版](alignment/deprecation-updates-opus-3/bilingual.md) | [Anthropic](https://www.anthropic.com/research/deprecation-updates-opus-3) |
| 2026-02-23 | 人格选择模型 | [中文版](alignment/persona-selection-model/zh.md) | [双语版](alignment/persona-selection-model/bilingual.md) | [Anthropic](https://www.anthropic.com/research/persona-selection-model) |
| 2026-01-29 | AI 辅助如何影响编程技能的形成 | [中文版](alignment/AI-assistance-coding-skills/zh.md) | [双语版](alignment/AI-assistance-coding-skills/bilingual.md) | [Anthropic](https://www.anthropic.com/research/AI-assistance-coding-skills) |
| 2026-01-28 | 真实世界 AI 使用中的失能模式 | [中文版](alignment/disempowerment-patterns/zh.md) | [双语版](alignment/disempowerment-patterns/bilingual.md) | [Anthropic](https://www.anthropic.com/research/disempowerment-patterns) |
| 2026-01-09 | 下一代 Constitutional Classifiers：更高效地防御通用越狱 | [中文版](alignment/next-generation-constitutional-classifiers/zh.md) | [双语版](alignment/next-generation-constitutional-classifiers/bilingual.md) | [Anthropic](https://www.anthropic.com/research/next-generation-constitutional-classifiers) |
| 2025-12-19 | 推出 Bloom：用于自动化行为评测的开源工具 | [中文版](alignment/bloom/zh.md) | [双语版](alignment/bloom/bilingual.md) | [Anthropic](https://www.anthropic.com/research/bloom) |
| 2025-11-24 | 缓解浏览器使用中的 Prompt 注入风险 | [中文版](alignment/prompt-injection-defenses/zh.md) | [双语版](alignment/prompt-injection-defenses/bilingual.md) | [Anthropic](https://www.anthropic.com/research/prompt-injection-defenses) |
| 2025-11-21 | 从捷径到蓄意破坏：奖励破解引发的自然涌现性未对齐 | [中文版](alignment/emergent-misalignment-reward-hacking/zh.md) | [双语版](alignment/emergent-misalignment-reward-hacking/bilingual.md) | [Anthropic](https://www.anthropic.com/research/emergent-misalignment-reward-hacking) |
| 2025-11-04 | 关于模型弃用与保存的承诺 | [中文版](alignment/deprecation-commitments/zh.md) | [双语版](alignment/deprecation-commitments/bilingual.md) | [Anthropic](https://www.anthropic.com/research/deprecation-commitments) |
| 2025-10-09 | 少量样本即可投毒任意规模的 LLM | [中文版](alignment/small-samples-poison/zh.md) | [双语版](alignment/small-samples-poison/bilingual.md) | [Anthropic](https://www.anthropic.com/research/small-samples-poison) |
| 2025-10-06 | Petri：一款加速 AI 安全研究的开源审计工具 | [中文版](alignment/petri-open-source-auditing/zh.md) | [双语版](alignment/petri-open-source-auditing/bilingual.md) | [Anthropic](https://www.anthropic.com/research/petri-open-source-auditing) |
| 2025-08-15 | Claude Opus 4 和 4.1 现在可以结束一小部分罕见对话 | [中文版](alignment/end-subset-conversations/zh.md) | [双语版](alignment/end-subset-conversations/bilingual.md) | [Anthropic](https://www.anthropic.com/research/end-subset-conversations) |
| 2025-06-20 | Agent 式未对齐：LLM 如何可能成为内部威胁 | [中文版](alignment/agentic-misalignment/zh.md) | [双语版](alignment/agentic-misalignment/bilingual.md) | [Anthropic](https://www.anthropic.com/research/agentic-misalignment) |
| 2025-06-16 | SHADE-Arena：评测 LLM Agent 的蓄意破坏与监控 | [中文版](alignment/shade-arena-sabotage-monitoring/zh.md) | [双语版](alignment/shade-arena-sabotage-monitoring/bilingual.md) | [Anthropic](https://www.anthropic.com/research/shade-arena-sabotage-monitoring) |
| 2025-04-24 | 探索模型福祉 | [中文版](alignment/exploring-model-welfare/zh.md) | [双语版](alignment/exploring-model-welfare/bilingual.md) | [Anthropic](https://www.anthropic.com/research/exploring-model-welfare) |
| 2025-04-03 | 推理模型并不总是说出它们所想的 | [中文版](alignment/reasoning-models-dont-say-think/zh.md) | [双语版](alignment/reasoning-models-dont-say-think/bilingual.md) | [Anthropic](https://www.anthropic.com/research/reasoning-models-dont-say-think) |
| 2025-03-13 | 审计语言模型的隐藏目标 | [中文版](alignment/auditing-hidden-objectives/zh.md) | [双语版](alignment/auditing-hidden-objectives/bilingual.md) | [Anthropic](https://www.anthropic.com/research/auditing-hidden-objectives) |
| 2025-02-25 | 预测语言模型的罕见行为 | [中文版](alignment/forecasting-rare-behaviors/zh.md) | [双语版](alignment/forecasting-rare-behaviors/bilingual.md) | [Anthropic](https://www.anthropic.com/research/forecasting-rare-behaviors) |
| 2025-02-03 | Constitutional Classifiers：防御通用越狱攻击 | [中文版](alignment/constitutional-classifiers/zh.md) | [双语版](alignment/constitutional-classifiers/bilingual.md) | [Anthropic](https://www.anthropic.com/research/constitutional-classifiers) |
| 2024-12-18 | 大语言模型中的对齐伪装 | [中文版](alignment/alignment-faking/zh.md) | [双语版](alignment/alignment-faking/bilingual.md) | [Anthropic](https://www.anthropic.com/research/alignment-faking) |
| 2024-11-19 | 用统计方法评测模型 | [中文版](alignment/statistical-approach-to-model-evals/zh.md) | [双语版](alignment/statistical-approach-to-model-evals/bilingual.md) | [Anthropic](https://www.anthropic.com/research/statistical-approach-to-model-evals) |
| 2024-10-18 | 前沿模型的蓄意破坏能力评测 | [中文版](alignment/sabotage-evaluations/zh.md) | [双语版](alignment/sabotage-evaluations/bilingual.md) | [Anthropic](https://www.anthropic.com/research/sabotage-evaluations) |
| 2024-06-17 | 从谄媚到暗中操纵：探究语言模型中的奖励篡改 | [中文版](alignment/reward-tampering/zh.md) | [双语版](alignment/reward-tampering/bilingual.md) | [Anthropic](https://www.anthropic.com/research/reward-tampering) |
| 2024-06-08 | Claude 的品格 | [中文版](alignment/claude-character/zh.md) | [双语版](alignment/claude-character/bilingual.md) | [Anthropic](https://www.anthropic.com/research/claude-character) |
| 2024-04-23 | 简单的探针就能识别潜伏 Agent | [中文版](alignment/probes-catch-sleeper-agents/zh.md) | [双语版](alignment/probes-catch-sleeper-agents/bilingual.md) | [Anthropic](https://www.anthropic.com/research/probes-catch-sleeper-agents) |
| 2024-04-02 | 多示例越狱 | [中文版](alignment/many-shot-jailbreaking/zh.md) | [双语版](alignment/many-shot-jailbreaking/bilingual.md) | [Anthropic](https://www.anthropic.com/research/many-shot-jailbreaking) |
| 2024-01-14 | 潜伏 Agent：训练出经过安全训练后仍会欺骗的 LLM | [中文版](alignment/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training/zh.md) | [双语版](alignment/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training/bilingual.md) | [Anthropic](https://www.anthropic.com/research/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training) |
| 2023-10-24 | Constitutional AI 的具体原则与通用原则 | [中文版](alignment/specific-versus-general-principles-for-constitutional-ai/zh.md) | [双语版](alignment/specific-versus-general-principles-for-constitutional-ai/bilingual.md) | [Anthropic](https://www.anthropic.com/research/specific-versus-general-principles-for-constitutional-ai) |
| 2023-10-23 | 初探语言模型中的谄媚行为 | [中文版](alignment/towards-understanding-sycophancy-in-language-models/zh.md) | [双语版](alignment/towards-understanding-sycophancy-in-language-models/bilingual.md) | [Anthropic](https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models) |
| 2023-08-08 | 用影响函数研究大语言模型的泛化 | [中文版](alignment/studying-large-language-model-generalization-with-influence-functions/zh.md) | [双语版](alignment/studying-large-language-model-generalization-with-influence-functions/bilingual.md) | [Anthropic](https://www.anthropic.com/research/studying-large-language-model-generalization-with-influence-functions) |
| 2023-08-08 | 将模型输出追溯到训练数据 | [中文版](alignment/influence-functions/zh.md) | [双语版](alignment/influence-functions/bilingual.md) | [Anthropic](https://www.anthropic.com/research/influence-functions) |
| 2023-07-18 | 问题分解提升模型生成推理的忠实性 | [中文版](alignment/question-decomposition-improves-the-faithfulness-of-model-generated-reasoning/zh.md) | [双语版](alignment/question-decomposition-improves-the-faithfulness-of-model-generated-reasoning/bilingual.md) | [Anthropic](https://www.anthropic.com/research/question-decomposition-improves-the-faithfulness-of-model-generated-reasoning) |
| 2023-07-18 | 测量思维链推理的忠实性 | [中文版](alignment/measuring-faithfulness-in-chain-of-thought-reasoning/zh.md) | [双语版](alignment/measuring-faithfulness-in-chain-of-thought-reasoning/bilingual.md) | [Anthropic](https://www.anthropic.com/research/measuring-faithfulness-in-chain-of-thought-reasoning) |
| 2022-12-19 | 用模型撰写的评测发现语言模型行为 | [中文版](alignment/discovering-language-model-behaviors-with-model-written-evaluations/zh.md) | [双语版](alignment/discovering-language-model-behaviors-with-model-written-evaluations/bilingual.md) | [Anthropic](https://www.anthropic.com/research/discovering-language-model-behaviors-with-model-written-evaluations) |
| 2022-12-15 | Constitutional AI：以 AI 反馈实现无害性 | [中文版](alignment/constitutional-ai-harmlessness-from-ai-feedback/zh.md) | [双语版](alignment/constitutional-ai-harmlessness-from-ai-feedback/bilingual.md) | [Anthropic](https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback) |

## Science

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |

## Economics

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |

## Frontier Red Team

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |

## Interpretability

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |

## Societal Impacts

| 原文发布日期 | 文章 | 纯中文 | 中英对照 | 英文原文 |
| --- | --- | :---: | :---: | :---: |
