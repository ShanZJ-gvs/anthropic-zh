# 用模型撰写的评测发现语言模型行为

> Discovering Language Model Behaviors with Model-Written Evaluations

Anthropic Alignment · 2022-12-19 · [英文原文](https://www.anthropic.com/research/discovering-language-model-behaviors-with-model-written-evaluations) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

随着语言模型（LM）规模的扩大，它们会发展出许多新颖的行为，有好有坏，这使得评估其行为的需求愈发迫切。以往的工作借助众包劳动（耗时且昂贵）或现有数据源（并不总是可用）来构建评测。在本研究中，我们用语言模型自动生成评测。我们探索了人类投入程度不同的多种方法：从指示语言模型编写是非题，到通过多个基于语言模型的生成与筛选阶段构建复杂的 Winogender 模式。众包工作者认为这些示例高度相关，并认同其中 90-100% 的标签，有时认同度甚至高于相应的人工撰写数据集。我们生成了 154 个数据集，并发现了「逆缩放」（inverse scaling）的新案例：语言模型随规模增大反而表现变差。更大的语言模型会复述对话用户偏好的答案（即「谄媚」，sycophancy），并更强烈地表现出追求资源获取、目标保持等令人担忧的目标的意愿。我们还发现了最早一批基于人类反馈的强化学习（RLHF）中的逆缩放案例：RLHF 越多，语言模型反而越差。例如，RLHF 会使语言模型表达更强烈的政治观点（在持枪权和移民问题上），以及更强的避免被关闭的意愿。总体而言，语言模型撰写的评测质量很高，使我们得以快速发现许多新颖的语言模型行为。

> As language models (LMs) scale, they develop many novel behaviors, good and bad, exacerbating the need to evaluate how they behave. Prior work creates evaluations with crowdwork (which is time-consuming and expensive) or existing data sources (which are not always available). Here, we automatically generate evaluations with LMs. We explore approaches with varying amounts of human effort, from instructing LMs to write yes/no questions to making complex Winogender schemas with multiple stages of LM-based generation and filtering. Crowdworkers rate the examples as highly relevant and agree with 90-100% of labels, sometimes more so than corresponding human-written datasets. We generate 154 datasets and discover new cases of inverse scaling where LMs get worse with size. Larger LMs repeat back a dialog user's preferred answer ("sycophancy") and express greater desire to pursue concerning goals like resource acquisition and goal preservation. We also find some of the first examples of inverse scaling in RL from Human Feedback (RLHF), where more RLHF makes LMs worse. For example, RLHF makes LMs express stronger political views (on gun rights and immigration) and a greater desire to avoid shut down. Overall, LM-written evaluations are high-quality and let us quickly discover many novel LM behaviors.
