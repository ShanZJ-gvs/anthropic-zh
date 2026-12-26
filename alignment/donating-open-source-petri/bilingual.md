# 捐赠我们的开源对齐工具

> Donating our open-source alignment tool

Anthropic Alignment · 2026-05-07 · [英文原文](https://www.anthropic.com/research/donating-open-source-petri) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

2025 年 10 月，我们发布了 [Petri](https://www.anthropic.com/research/petri-open-source-auditing)，一套可应用于任何大语言模型的开源对齐测试工具箱。Petri 是作为我们 Anthropic Fellows 计划的一部分开发的，可用于快速、便捷地测试 AI 模型是否存在令人担忧的倾向，例如欺骗、谄媚，以及配合有害请求。这是我们努力开发对整个 AI 开发社区开放且有用的对齐工具的一部分。

> In October 2025, we launched [Petri](https://www.anthropic.com/research/petri-open-source-auditing), an open-source toolbox of alignment tests that can be applied to any large language model. Petri, which was developed as part of our Anthropic Fellows program, can be used to rapidly and easily test AI models for concerning tendencies like deception, sycophancy, and cooperation with harmful requests. It’s part of our efforts to develop alignment tools that are open and useful for the whole AI development community.

自 Claude Sonnet 4.5 起，Petri 一直是我们对每一个 Claude 模型进行对齐评估的一部分。它比较新模型在一系列与对齐相关的场景中的表现，这些场景由一个单独的「审计者」模型模拟。随后，另一个「评判」模型会对由此产生的交互记录中的未对齐行为进行评分。

> Petri has been part of our alignment assessment for every Claude model since Claude Sonnet 4.5. It compares how the new model behaves across a range of alignment-relevant scenarios that are simulated by a separate “auditor” model. A further “judge” model then scores the resulting transcripts for misaligned behaviors.

我们很高兴看到外部机构使用 Petri：例如，英国人工智能安全研究所（AI Security Institute，AISI）将其作为[重要组成部分](https://arxiv.org/abs/2604.00788)，用于评测模型破坏 AI 研究的倾向。

> We’ve been pleased to see Petri being used by external organizations: for example, the UK’s AI Security Institute (AISI) made it a [major part](https://arxiv.org/abs/2604.00788) of how they evaluate models for their propensity to sabotage AI research.

我们现在正在将 Petri 更新到第三个版本。以下是一些最大的变化：

> We’re now updating Petri to its third version. Here are some of the biggest changes:

- *适应性。* Petri 3.0 包含重大架构变更，使用户能够将其适配到更多用途，尤其是将审计者模型与目标模型拆分为可分别调整的独立组件；<br>*Adaptability.* Petri 3.0 involves major architectural changes that allow users to adapt it to more uses, in particular by splitting the auditor model and the target model into separate components that can be tweaked separately;

- *真实性。* 尽管对齐研究者会尽量让测试看起来真实，模型仍常常能从设置中的各种人为痕迹推断出自己其实处于测试之中。而如果模型意识到自己正在被评测，研究者就无法再看到模型*通常*如何表现。Petri 的一个附加组件——我们称之为「Dish」——例如通过使用模型真实的系统 Prompt，以及真实模型部署中会用到的真实「scaffold」（包裹在模型外围、帮助其实现目标的软件）来运行测试，使设置变得真实得多；<br>*Realism.* Despite the fact that alignment researchers try to make tests appear realistic, a model can often deduce from various artificialities in the setup that it’s actually part of a test. And if the model is aware it’s being evaluated, the researcher is no longer able to see how the model behaves *in general*. An add-on to Petri, which we’re calling “Dish,” makes the setup far more realistic, for example by running the tests using the model’s real system prompt and the real “scaffold” (the software that wraps around the model to help it meet its goals) that would be used in genuine model deployments;

- *深度*。我们现已将 Petri 与我们的另一款开源对齐工具 [Bloom](https://www.anthropic.com/research/bloom) 集成；与 Petri 更广泛的做法相比，Bloom 能够对特定选定行为进行深入得多的评估。<br>*Depth*. We’ve now integrated Petri with our other open-source alignment tool, [Bloom](https://www.anthropic.com/research/bloom), which can perform much more in-depth assessments of specific chosen behaviors (in comparison to Petri’s wider-ranging approach).

我们也在为 Petri 安排新的归宿。我们已将其开发工作移交给 [Meridian Labs](https://meridianlabs.ai/)，这是一家 AI 评测非营利组织。此举——类似于我们[捐赠](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation) Model Context Protocol（MCP）给 Linux Foundation——将有助于确保 Petri 独立于任何 AI 实验室，使其结果被业界及其他各方视为中立且可信。

> We’re also giving Petri a new home. We have handed over its development to [Meridian Labs](https://meridianlabs.ai/), an AI evaluation nonprofit. This move—similar to when we [donated](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation) the Model Context Protocol (MCP) to the Linux Foundation—will help ensure that Petri remains independent of any AI lab, so that its results will be seen as neutral and credible by those across the industry and beyond.

作为 Meridian Labs 的一部分，Petri 加入 [Inspect](https://inspect.aisi.org.uk/) 和 [Scout](https://meridianlabs-ai.github.io/inspect_scout/) 等其他工具，构建一套对实验室、独立研究者和政府同样开放的技术栈，而此时可靠的 AI 模型行为测试比以往任何时候都更重要。

> As part of Meridian Labs, Petri joins other tools like [Inspect](https://inspect.aisi.org.uk/) and [Scout](https://meridianlabs-ai.github.io/inspect_scout/), building a technology stack that is open to labs, independent researchers, and governments alike, at a time when reliable tests of AI model behavior matter more than ever.

你可以在 [Meridian Labs 博客](https://meridianlabs.ai/blog/posts/introducing-petri-3/) 上阅读更多关于 Petri 3.0 的内容。

> You can read more about Petri 3.0 on [the Meridian Labs blog](https://meridianlabs.ai/blog/posts/introducing-petri-3/).

安装和使用 Petri 的说明可在 [Petri 网站](https://meridianlabs-ai.github.io/inspect_petri/) 上找到。

> Instructions to install and use Petri can be found on the [Petri website](https://meridianlabs-ai.github.io/inspect_petri/).
