# AI 辅助如何影响编程技能的形成

Anthropic Alignment · 2026-01-29 · [英文原文](https://www.anthropic.com/research/AI-assistance-coding-skills) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

研究表明，AI 能帮助人们更快完成工作中的[部分环节](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4945566)。在一项针对 [Claude.ai](http://claude.ai) 数据的观察性[研究](https://www.anthropic.com/research/estimating-productivity-gains)中，我们发现 AI 可将某些任务提速 80%。但这种生产率提升是否伴随着权衡？其他研究表明，当人们使用 AI 辅助时，他们对工作的[投入会减少](https://www.nature.com/articles/s41598-025-98385-2)，完成工作所付出的努力也会[降低](https://www.microsoft.com/en-us/research/wp-content/uploads/2025/01/lee_2025_ai_critical_thinking_survey.pdf)——换言之，他们把思考卸载给了 AI。

目前尚不清楚，这种认知卸载是否会妨碍人们在工作中提升技能，或者——就编程而言——妨碍他们理解自己正在构建的系统。我们最新的研究是一项以软件开发者为参与者的随机对照试验，考察在工作中使用 AI 的这一潜在弊端。

这一问题具有广泛影响——包括如何设计有助于学习的 AI 产品、工作场所应如何制定 AI 政策，以及更广泛的社会韧性等。我们聚焦于编程，这是一个 AI 工具已迅速成为标配的领域。在这里，AI 带来了一种潜在张力：随着编程变得更加自动化并加快工作速度，人类仍然需要具备发现错误、引导输出，并最终为部署在高风险环境中的 AI 提供监督的技能。AI 是否能*同时*为技能发展和效率提升提供捷径？还是说，AI 辅助带来的生产率提升会削弱技能发展？

在一项随机对照试验中，我们考察了：1）软件开发者在有无 AI 辅助的情况下，学会一项新技能（此处为一套 Python 库）的速度；以及 2）使用 AI 是否会降低他们理解自己刚刚写出的代码的可能性。

我们发现，使用 AI 辅助会导致掌握程度出现统计学上显著的下降。在一项涵盖他们几分钟前刚用过的概念的测验中，AI 组参与者的得分比手写代码的参与者低 17%，大约相当于近两个字母等级。使用 AI 略微加快了任务完成速度，但未达到统计学显著性阈值。

重要的是，使用 AI 辅助并不必然导致更低的得分。一个人*如何*使用 AI，会影响他们保留了多少信息。掌握程度更强的参与者，不只是用 AI 辅助来产出代码，还会在过程中建立理解——无论是提出追问、请求解释，还是在独立编程时提出概念性问题。

## 研究设计

我们招募了 52 名（多为初级）软件工程师，他们每人每周至少使用 Python 一次，且已持续一年以上。我们还确保他们至少对 AI 编程辅助有一定熟悉程度，并且不熟悉 Trio——我们任务所基于的 Python 库。

我们将研究分为三个部分：热身；主任务，即使用 Trio 编写两个不同功能（这需要理解与异步编程相关的概念，这项技能通常在职业环境中习得）；以及一次测验。我们告知参与者任务结束后会有测验，但鼓励他们尽可能快地完成。

我们设计编程任务，以模拟人们如何通过自学教程学习新工具。每位参与者都会获得问题描述、起始代码，以及对解题所需 Trio 概念的简要说明。我们使用了一个在线编程平台，侧边栏中有一个 AI 助手，它可以访问参与者的代码，并且只要被要求，随时都能生成正确代码。<sup>1</sup>

![Diagram titled “Study design,” showing a four-stage sequence with arrows between stages, for a treatment group and a control group: a 10-minute warm-up coding task, a 35-minute trio task, a 25-minute post-task quiz, and a 5-minute post-task survey. The treatment group has no AI in any stage except the trio task, where it has AI assistance. The control group has no AI in any stage.](https://assets.claude.com/b009bf674206d736940ade254b112d1cf9fd380e.png)

### 评测设计

在评测设计中，我们借鉴了[计算机科学教育研究](https://ieeexplore.ieee.org/document/9962584)，以识别常用于评估编程技能掌握程度的四类问题：

- **调试**：识别并诊断代码中错误的能力。这项技能对于发现 AI 生成的代码何时不正确、以及理解其为何失败至关重要。

- **代码阅读**：阅读并理解代码功能的能力。这项技能使人类能够在部署前理解并核验 AI 编写的代码。

- **代码编写：** 编写代码或选择正确编写方式的能力。随着 AI 编程工具进一步融入，像记住函数语法这样的底层代码编写，将不如高层系统设计重要。

- **概念**：理解工具和库背后核心原理的能力。概念理解对于评估 AI 生成的代码是否使用了符合该库预期用法的适当软件设计模式至关重要。

我们的评估最侧重于调试、代码阅读和概念性问题，因为我们认为这些对于监督日益可能由 AI 生成的代码最为重要。

## 结果

平均而言，AI 组参与者大约快两分钟完成，尽管这一差异并不具有统计学显著性。然而，测验成绩存在显著差异：AI 组测验平均分为 50%，手写代码组为 67%——大约相当于近两个字母等级（Cohen's *d*=0.738，*p*=0.01）。两组之间得分差距最大的是调试类问题，这表明如果 AI 妨碍编程能力发展，理解代码何时不正确以及为何失败的能力，可能是一个尤其值得关注的方面。

![Two-part figure titled “How AI assistance impacts coding speed and skill formation.”  Left, two dot-and-error-bar charts compare the AI and No AI groups. Task time is similar: about 23 minutes with AI versus about 25 without (p = 0.391), with overlapping error bars. Quiz score is lower with AI: about 50% versus about 65% without (p = 0.010, marked significant).  Right, a scatter plot titled “Modes of AI usage” plots skills quiz score (%) against completion time (minutes) for six ways of using AI, split into two groups. High skill development interactions: generation-then-comprehension (24 min, 86%), hybrid code-explanation (24 min, 68%), and conceptual inquiry (22 min, 65%). Low skill development interactions: AI delegation (19.5 min, 39%), progressive AI reliance (22 min, 35%), and iterative AI debugging (31 min, 24%).](https://assets.claude.com/ab5167a53ff0de956bd500b01b30d8aba028d843.png)

### 定性分析：AI 交互模式

我们尤其关注参与者*如何*完成我们设计的任务。在定性分析中，我们人工标注了屏幕录像，以识别参与者花多少时间撰写查询、提出了哪些类型的问题、犯了哪些类型的错误，以及花多少时间实际编程。

一个令人意外的结果是，参与者花了大量时间与 AI 助手交互。有几人最多花了 11 分钟（占总分配时间的 30%）撰写多达 15 条查询。这有助于解释为何平均而言，使用 AI 的参与者完成得更快，尽管生产率提升并不具有统计学显著性。我们预期，当 AI 用于重复性或熟悉的任务时，更有可能显著提高生产率。

不出所料，无 AI 组的参与者遇到了更多错误。这些错误包括语法错误和 Trio 概念错误，后者直接对应评测中考查的主题。我们的假设是，遇到更多 Trio 错误的参与者（即对照组）很可能通过独立解决这些错误提升了调试技能。

随后，我们按参与者与 AI 的交互方式对其进行分组，识别出若干导致完成时间和学习结果不同的模式。

**低分交互模式**：低分模式通常涉及对 AI 的重度依赖，无论是通过代码生成还是调试。该组的平均测验得分低于 40%。他们表现出更少的独立思考和更多的认知卸载。我们进一步将其分为：

- **AI 委派**（*n*=4）：该组参与者完全依赖 AI 编写代码并完成任务。他们完成任务最快，过程中几乎没有或完全没有遇到错误。

- **渐进式 AI 依赖**（*n*=4）：该组参与者一开始会提出一两个问题，但最终把全部代码编写都交给了 AI 助手。他们测验得分较低，主要是因为没有掌握第二项任务中的任何概念。

- **迭代式 AI 调试**（*n*=4）：该组参与者依赖 AI 调试或核验其代码。他们提出了更多问题，但依赖助手来解决问题，而不是澄清自己的理解。因此他们得分较低，完成两项任务也更慢。

**高分交互模式：** 我们将高分测验模式视为平均测验得分达到或超过 65% 的行为。这些聚类中的参与者既用 AI 生成代码，也提出概念性问题。

- **先生成后理解**（*n*=2）：该组参与者先生成代码，再手动将代码复制或粘贴到自己的工作中。代码生成后，他们向 AI 助手提出追问以增进理解。这些参与者使用 AI 时并不特别快，但在测验中表现出更高的理解水平。有趣的是，这种方法看起来几乎与 AI 委派组相同，区别仅在于他们用 AI 来检查自己的理解。

- **混合式代码解释**（*n*=3）：该组参与者撰写混合查询，在请求生成代码的同时要求解释所生成的代码。阅读并理解他们所要求的解释花费了更多时间，但有助于他们的理解。

- **概念探究**（*n*=7）：该组参与者只提出概念性问题，并依靠由此提升的理解来完成任务。尽管该组遇到了许多错误，他们也独立解决了这些错误。平均而言，这种模式在高分模式中最快，在总体上仅次于 AI 委派，位列第二快。

我们的定性分析并未在交互模式与学习结果之间建立因果联系，但它确实指出了与不同学习结果相关的行为。

## 结论

我们的结果表明，在工作场所大举引入 AI，尤其是在软件工程方面，伴随着权衡。这些发现凸显出，并非所有对 AI 的依赖都一样：我们在追求效率时与 AI 交互的方式，会影响我们学到多少。在时间约束和组织压力下，初级开发者或其他专业人员可能会依赖 AI 尽快完成任务，代价是技能发展——尤其是在出问题时调试问题的能力。

尽管这些结果仍属初步，但它们表明，随着公司转向 AI 所写代码相对人类所写代码的比例更高，有一些重要考量。如果初级工程师的技能发展一开始就因使用 AI 而受到抑制，那么生产率收益可能以验证 AI 所写代码所需的技能为代价。管理者应有意识地思考如何大规模部署 AI 工具，并考虑能够确保工程师在工作中持续学习的系统或有意的设计选择——从而使他们能够对自己所构建的系统行使有意义的监督。

对于软件工程或任何其他行业的新手工作者，我们的研究可视为一小部分证据，支持借助 AI 工具进行有意识的技能发展的价值。认知努力——甚至痛苦地卡住——很可能对培养掌握程度很重要。这一经验也适用于个人选择如何与 AI 协作，以及使用哪些工具。主要的 LLM 服务也提供旨在促进理解的学习模式（例如 [Claude Code Learning and Explanatory](https://code.claude.com/docs/en/output-styles) 模式或 [ChatGPT Study Mode](https://openai.com/index/chatgpt-study-mode/)）。了解人们在使用 AI 时如何学习，也能帮助指导我们如何设计 AI；AI 辅助应当使人类能够更高效地工作，*并*同时发展新技能。

先前的研究对于 AI 是[帮助](https://arxiv.org/abs/2302.06590)还是[阻碍](https://arxiv.org/abs/2507.09089)编程生产率，得出了不一的结果。我们自己的[研究](https://www.anthropic.com/research/estimating-productivity-gains)发现，AI 可将完成某些工作任务所需的时间减少 80%——这一结果看起来可能与此处呈现的发现相矛盾。但这两项研究提出的问题不同，使用的方法也不同：我们较早的观察性研究测量的是参与者已经具备相关技能的任务上的生产率，而本研究考察的是人们学习新事物时会发生什么。AI 既可能在人们已充分掌握的技能上加快生产率，又可能阻碍新技能的习得，尽管要理解这种关系还需要更多研究。

本研究只是揭示人机协作如何影响工作者体验的第一步。我们的样本相对较小，评估测量的是编程任务结束后不久的理解程度。即时测验表现能否预测更长期的技能发展，是本研究未能解答的一个重要问题。仍有许多未解问题，我们希望未来研究加以考察，例如 AI 对编程以外任务的影响、随着工程师熟练度提高这一效应是否会随时间消散，以及在学习过程中 AI 辅助是否不同于人类辅助。

归根结底，要在 AI 存在的情况下兼顾技能发展，我们需要对 AI 对工作者的影响持有更开阔的视角。在 AI 增强的工作场所中，生产率收益固然重要，但这些收益所依赖的专业能力的长期发展同样重要。

详情请阅读[完整论文](https://arxiv.org/abs/2601.20245)。

## 致谢

本项目由 Judy Hanwen Shen 和 Alex Tamkin 主导。Jake Eaton、Stuart Ritchie 和 Sarah Pollack 为本博文提供了编辑支持。

我们感谢 Ethan Perez、Miranda Zhang 和 Henry Sleight 通过 Anthropic Safety Fellows Program 使本项目得以开展。我们也感谢 Matthew Jörke、Juliette Woodrow、Sarah Wu、Elizabeth Childs、Roshni Sahoo、Nate Rush、Julian Michael 和 Rose Wang 对实验设计提出的反馈。

## 脚注

<sup>1</sup> 重要的是，这一设置不同于 Claude Code 这类 Agent 式编程产品；我们预期，此类程序对技能发展的影响很可能比此处的结果更为显著。
