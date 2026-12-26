# 分享我们当前对齐 Claude 的做法

> Sharing our current approach to aligning Claude

Anthropic Alignment · 2026-12-21 · [英文原文](https://www.anthropic.com/research/aligning-claude) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

我们正在发布两份技术报告，介绍我们的 *alignment* 流程——即我们如何训练 AI 模型，使其行为安全、遵循用户指令、与人类良好协作，并保持诚实。我们希望，提高这方面工作的透明度，能够为有关对齐、风险评估和行业安全标准的公共科学讨论提供参考。

> We’re publishing two technical reports on our process for *alignment*—how we train our AI models to behave safely, follow user instructions, collaborate well with humans, and be honest. Greater transparency about this aspect of our work will, we hope, be useful for informing public scientific discussions about alignment, risk assessment, and industry safety standards.

**[我们的第一份报告](https://alignment.anthropic.com/training/interventions/)**概述了截至 2026 年 12 月的对齐训练方法。我们分三个主要阶段训练模型：预训练、监督微调和强化学习。我们在全部三个阶段都施加对齐干预。例如，我们会从预训练中[过滤掉 AI 未对齐的示例](https://alignment.anthropic.com/2026/pretraining-misalignment/)，用能够改进对齐的数据增强监督微调，并在强化学习中施加奖励，以激励安全行为。

> **[Our first report](https://alignment.anthropic.com/training/interventions/)** provides an overview of our alignment training methods as of December 2026. We train models in three main stages: pretraining, supervised fine-tuning, and reinforcement learning. We apply alignment interventions during all three stages. For instance, we [filter examples of AI misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/) out of pretraining, augment supervised fine-tuning with data that improves alignment, and apply rewards during reinforcement learning that incentivize safe behavior.

我们的对齐训练方法随着新证据不断发生重大变化，我们预计未来仍将继续演进。例如，我们此前采用一种称为 *[inoculation](https://alignment.anthropic.com/2025/inoculation-prompting/)* *[prompting](https://arxiv.org/abs/2510.04340)* 的方法，旨在防止在训练中学会作弊的模型在更广泛的场景中出现不当行为。我们最近[缩减了这一做法](https://alignment.anthropic.com/training/removing-inoculation-prompting/)，因为发现它在我们当前的训练流程中几乎没有益处。

> Our alignment training methods have changed substantially over time in response to new evidence, and we expect they will continue to evolve in the future. For instance, we previously applied a method called *[inoculation](https://alignment.anthropic.com/2025/inoculation-prompting/)* *[prompting](https://arxiv.org/abs/2510.04340)*, which aims to stop models that learn to cheat in training from misbehaving more broadly. We recently [scaled the practice back](https://alignment.anthropic.com/training/removing-inoculation-prompting/) after finding it had little benefit in our current training process.

**[我们的第二份报告](https://alignment.anthropic.com/training/evaluations/)**介绍了我们的对齐评测。对齐评测是我们评估对齐训练方法效果的一种方式。我们会测试模型的多种行为，例如它们是否谎报自己的工作、在困难任务上作弊，或采取鲁莽行动（如删除重要文件）。我们还使用多种评测方法，包括回放 Anthropic 内部真实流量中的交互片段，以及使用另一个模型在许多不同场景中测试目标模型，试图诱使其出现未对齐行为。

> **[Our second report](https://alignment.anthropic.com/training/evaluations/)** describes our alignment evaluations. Alignment evaluations are one way we assess how well our alignment training methods work. We test models for a wide range of behaviors, such as whether they lie about their work, cheat on difficult tasks, or take reckless actions like deleting important files. We also use a range of evaluation methods, including replaying episodes from real internal traffic at Anthropic, and using another model to try to elicit misaligned behavior in a target model by testing it in many different scenarios.

到目前为止，在我们的对齐评测中得分更高的模型，在部署期间也往往较少因未对齐行为被标记。然而，我们的评测方法可能存在盲点。例如，它们更擅长发现常见、明显的不当行为（如鲁莽删除文件），而不擅长发现细微或罕见的失败。随着 AI 模型被用于日益复杂的任务，并且越来越擅长识别自己正在接受测试，创建新的对齐评测也变得越来越困难。

> So far, models that score better on our alignment evaluations have also tended to be flagged less often for misaligned behavior during deployment. However, our evaluation methods may have blind spots. For instance, they’re better at catching common, overt forms of misbehavior (like recklessly deleting files) than subtle or rare failures. It has also become steadily more difficult to create new alignment evaluations, since AI models are used on increasingly complex tasks and have grown better at recognizing when they’re being tested.

我们希望继续在 [Alignment Blog](https://alignment.anthropic.com/training/) 上发布有关对齐训练流程的[技术更新](https://alignment.anthropic.com/training/)。

> We hope to continue posting [technical updates](https://alignment.anthropic.com/training/) to our alignment training process on our [Alignment Blog](https://alignment.anthropic.com/training/).
