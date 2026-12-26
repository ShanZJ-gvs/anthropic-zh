# AI 辅助如何影响编程技能的形成

> How AI assistance impacts the formation of coding skills

Anthropic Alignment · 2026-01-29 · [英文原文](https://www.anthropic.com/research/AI-assistance-coding-skills) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

研究表明，AI 能帮助人们更快完成工作中的[部分环节](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4945566)。在一项针对 [Claude.ai](http://claude.ai) 数据的观察性[研究](https://www.anthropic.com/research/estimating-productivity-gains)中，我们发现 AI 可将某些任务提速 80%。但这种生产率提升是否伴随着权衡？其他研究表明，当人们使用 AI 辅助时，他们对工作的[投入会减少](https://www.nature.com/articles/s41598-025-98385-2)，完成工作所付出的努力也会[降低](https://www.microsoft.com/en-us/research/wp-content/uploads/2025/01/lee_2025_ai_critical_thinking_survey.pdf)——换言之，他们把思考卸载给了 AI。

> Research shows AI helps people do [parts](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4945566) of their job faster. In an observational [study](https://www.anthropic.com/research/estimating-productivity-gains) of [Claude.ai](http://claude.ai) data, we found AI can speed up some tasks by 80%. But does this increased productivity come with trade-offs? Other research shows that when people use AI assistance, they become [less engaged with their work](https://www.nature.com/articles/s41598-025-98385-2) and [reduce](https://www.microsoft.com/en-us/research/wp-content/uploads/2025/01/lee_2025_ai_critical_thinking_survey.pdf) the effort they put into doing it—in other words, they offload their thinking to AI.

目前尚不清楚，这种认知卸载是否会妨碍人们在工作中提升技能，或者——就编程而言——妨碍他们理解自己正在构建的系统。我们最新的研究是一项以软件开发者为参与者的随机对照试验，考察在工作中使用 AI 的这一潜在弊端。

> It’s unclear whether this cognitive offloading can prevent people from growing their skills on the job, or—in the case of coding—understanding the systems they’re building. Our latest study, a randomized controlled trial with software developers as participants, investigates this potential downside of using AI at work.

这一问题具有广泛影响——包括如何设计有助于学习的 AI 产品、工作场所应如何制定 AI 政策，以及更广泛的社会韧性等。我们聚焦于编程，这是一个 AI 工具已迅速成为标配的领域。在这里，AI 带来了一种潜在张力：随着编程变得更加自动化并加快工作速度，人类仍然需要具备发现错误、引导输出，并最终为部署在高风险环境中的 AI 提供监督的技能。AI 是否能*同时*为技能发展和效率提升提供捷径？还是说，AI 辅助带来的生产率提升会削弱技能发展？

> This question has broad implications—for how to design AI products that facilitate learning, for how workplaces should approach AI policies, and for broader societal resilience, among others. We focused on coding, a field where AI tools have rapidly become standard. Here, AI creates a potential tension: as coding grows more automated and speeds up work, humans will still need the skills to catch errors, guide output, and ultimately provide oversight for AI deployed in high-stakes environments. Does AI provide a shortcut to *both* skill development and increased efficiency? Or do productivity increases from AI assistance undermine skill development?

在一项随机对照试验中，我们考察了：1）软件开发者在有无 AI 辅助的情况下，学会一项新技能（此处为一套 Python 库）的速度；以及 2）使用 AI 是否会降低他们理解自己刚刚写出的代码的可能性。

> In a randomized controlled trial, we examined 1) how quickly software developers picked up a new skill (in this case, a Python library) with and without AI assistance; and 2) whether using AI made them less likely to understand the code they’d just written.

我们发现，使用 AI 辅助会导致掌握程度出现统计学上显著的下降。在一项涵盖他们几分钟前刚用过的概念的测验中，AI 组参与者的得分比手写代码的参与者低 17%，大约相当于近两个字母等级。使用 AI 略微加快了任务完成速度，但未达到统计学显著性阈值。

> We found that using AI assistance led to a statistically significant decrease in mastery. On a quiz that covered concepts they’d used just a few minutes before, participants in the AI group scored 17% lower than those who coded by hand, or the equivalent of nearly two letter grades. Using AI sped up the task slightly, but this didn’t reach the threshold of statistical significance.

重要的是，使用 AI 辅助并不必然导致更低的得分。一个人*如何*使用 AI，会影响他们保留了多少信息。掌握程度更强的参与者，不只是用 AI 辅助来产出代码，还会在过程中建立理解——无论是提出追问、请求解释，还是在独立编程时提出概念性问题。

> Importantly, using AI assistance didn’t guarantee a lower score. *How* someone used AI influenced how much information they retained. The participants who showed stronger mastery used AI assistance not just to produce code but to build comprehension while doing so—whether by asking follow-up questions, requesting explanations, or posing conceptual questions while coding independently.

## 研究设计

> Study design

我们招募了 52 名（多为初级）软件工程师，他们每人每周至少使用 Python 一次，且已持续一年以上。我们还确保他们至少对 AI 编程辅助有一定熟悉程度，并且不熟悉 Trio——我们任务所基于的 Python 库。

> We recruited 52 (mostly junior) software engineers, each of whom had been using Python at least once a week for over a year. We also made sure they were at least somewhat familiar with AI coding assistance, and were unfamiliar with Trio, the Python library on which our tasks were based.

我们将研究分为三个部分：热身；主任务，即使用 Trio 编写两个不同功能（这需要理解与异步编程相关的概念，这项技能通常在职业环境中习得）；以及一次测验。我们告知参与者任务结束后会有测验，但鼓励他们尽可能快地完成。

> We split the study into three parts: a warm-up; the main task consisting of coding two different features using Trio (which requires understanding concepts related to asynchronous programming, a skill often learned in a professional setting); and a quiz. We told participants that a quiz would follow the task, but encouraged them to work as quickly as possible.

我们设计编程任务，以模拟人们如何通过自学教程学习新工具。每位参与者都会获得问题描述、起始代码，以及对解题所需 Trio 概念的简要说明。我们使用了一个在线编程平台，侧边栏中有一个 AI 助手，它可以访问参与者的代码，并且只要被要求，随时都能生成正确代码。<sup>1</sup>

> We designed the coding task to mimic how someone might learn a new tool through a self-guided tutorial. Each participant was given a problem description, starter code, and a brief explanation of the Trio concepts needed to solve it. We used an online coding platform with an AI assistant in the sidebar which had access to participants’ code and could at any time produce the correct code if asked.<sup>1</sup>

![Diagram titled “Study design,” showing a four-stage sequence with arrows between stages, for a treatment group and a control group: a 10-minute warm-up coding task, a 35-minute trio task, a 25-minute post-task quiz, and a 5-minute post-task survey. The treatment group has no AI in any stage except the trio task, where it has AI assistance. The control group has no AI in any stage.](https://assets.claude.com/b009bf674206d736940ade254b112d1cf9fd380e.png)

### 评测设计

> Evaluation design

在评测设计中，我们借鉴了[计算机科学教育研究](https://ieeexplore.ieee.org/document/9962584)，以识别常用于评估编程技能掌握程度的四类问题：

> In our evaluation design, we drew on [research in computer science education](https://ieeexplore.ieee.org/document/9962584) to identify four types of questions commonly used to assess mastery of coding skills:

- **调试**：识别并诊断代码中错误的能力。这项技能对于发现 AI 生成的代码何时不正确、以及理解其为何失败至关重要。<br>**Debugging**: The ability to identify and diagnose errors in code. This skill is crucial for detecting when AI-generated code is incorrect and understanding why it fails.

- **代码阅读**：阅读并理解代码功能的能力。这项技能使人类能够在部署前理解并核验 AI 编写的代码。<br>**Code reading**: The ability to read and comprehend what code does. This skill enables humans to understand and verify AI-written code before deployment.

- **代码编写：** 编写代码或选择正确编写方式的能力。随着 AI 编程工具进一步融入，像记住函数语法这样的底层代码编写，将不如高层系统设计重要。<br>**Code writing:** The ability to write or select the correct approach to writing code. Low-level code writing, like remembering the syntax of functions, will be less important with the further integration of AI coding tools than high-level system design.

- **概念**：理解工具和库背后核心原理的能力。概念理解对于评估 AI 生成的代码是否使用了符合该库预期用法的适当软件设计模式至关重要。<br>**Conceptual**: The ability to understand the core principles behind tools and libraries. Conceptual understanding is critical for assessing whether AI-generated code uses appropriate software design patterns that adhere to how the library is intended to be used.

我们的评估最侧重于调试、代码阅读和概念性问题，因为我们认为这些对于监督日益可能由 AI 生成的代码最为重要。

> Our assessment focused most heavily on debugging, code reading, and conceptual problems, as we considered these the most important for providing oversight of what is increasingly likely to be AI-generated code.

## 结果

> Results

平均而言，AI 组参与者大约快两分钟完成，尽管这一差异并不具有统计学显著性。然而，测验成绩存在显著差异：AI 组测验平均分为 50%，手写代码组为 67%——大约相当于近两个字母等级（Cohen's *d*=0.738，*p*=0.01）。两组之间得分差距最大的是调试类问题，这表明如果 AI 妨碍编程能力发展，理解代码何时不正确以及为何失败的能力，可能是一个尤其值得关注的方面。

> On average, participants in the AI group finished about two minutes faster, although the difference was not statistically significant. There was, however, a significant difference in test scores: the AI group averaged 50% on the quiz, compared to 67% in the hand-coding group—or the equivalent of nearly two letter grades (Cohen's *d*=0.738, *p*=0.01). The largest gap in scores between the two groups was on debugging questions, suggesting that the ability to understand when code is incorrect and why it fails may be a particular area of concern if AI impedes coding development.

![Two-part figure titled “How AI assistance impacts coding speed and skill formation.”  Left, two dot-and-error-bar charts compare the AI and No AI groups. Task time is similar: about 23 minutes with AI versus about 25 without (p = 0.391), with overlapping error bars. Quiz score is lower with AI: about 50% versus about 65% without (p = 0.010, marked significant).  Right, a scatter plot titled “Modes of AI usage” plots skills quiz score (%) against completion time (minutes) for six ways of using AI, split into two groups. High skill development interactions: generation-then-comprehension (24 min, 86%), hybrid code-explanation (24 min, 68%), and conceptual inquiry (22 min, 65%). Low skill development interactions: AI delegation (19.5 min, 39%), progressive AI reliance (22 min, 35%), and iterative AI debugging (31 min, 24%).](https://assets.claude.com/ab5167a53ff0de956bd500b01b30d8aba028d843.png)

### 定性分析：AI 交互模式

> Qualitative analysis: AI interaction modes

我们尤其关注参与者*如何*完成我们设计的任务。在定性分析中，我们人工标注了屏幕录像，以识别参与者花多少时间撰写查询、提出了哪些类型的问题、犯了哪些类型的错误，以及花多少时间实际编程。

> We were particularly interested in understanding *how* participants went about completing the tasks we designed. In our qualitative analysis, we manually annotated screen recordings to identify how much time participants spent composing queries, what types of questions they asked, the types of errors they made, and how much time they spent actively coding.

一个令人意外的结果是，参与者花了大量时间与 AI 助手交互。有几人最多花了 11 分钟（占总分配时间的 30%）撰写多达 15 条查询。这有助于解释为何平均而言，使用 AI 的参与者完成得更快，尽管生产率提升并不具有统计学显著性。我们预期，当 AI 用于重复性或熟悉的任务时，更有可能显著提高生产率。

> One surprising result was how much time participants spent interacting with the AI assistant. Several took up to 11 minutes (30% of the total time allotted) composing up to 15 queries. This helped to explain why, on average, participants using AI finished faster although the productivity improvement was not statistically significant. We expect AI would be more likely to significantly increase productivity when used on repetitive or familiar tasks.

不出所料，无 AI 组的参与者遇到了更多错误。这些错误包括语法错误和 Trio 概念错误，后者直接对应评测中考查的主题。我们的假设是，遇到更多 Trio 错误的参与者（即对照组）很可能通过独立解决这些错误提升了调试技能。

> Unsurprisingly, participants in the No AI group encountered more errors. These included errors in syntax and in Trio concepts, the latter of which mapped directly to topics tested on the evaluation. Our hypothesis is that the participants who encountered more Trio errors (namely, the control group) likely improved their debugging skills through resolving these errors independently.

随后，我们按参与者与 AI 的交互方式对其进行分组，识别出若干导致完成时间和学习结果不同的模式。

> We then grouped participants by how they interacted with AI, identifying distinct patterns that led to different outcomes in completion time and learning.

**低分交互模式**：低分模式通常涉及对 AI 的重度依赖，无论是通过代码生成还是调试。该组的平均测验得分低于 40%。他们表现出更少的独立思考和更多的认知卸载。我们进一步将其分为：

> **Low-scoring interaction patterns**: The low-scoring patterns generally involved a heavy reliance on AI, either through code generation or debugging. The average quiz scores in this group were less than 40%. They showed less independent thinking and more cognitive offloading. We further separated them into:

- **AI 委派**（*n*=4）：该组参与者完全依赖 AI 编写代码并完成任务。他们完成任务最快，过程中几乎没有或完全没有遇到错误。<br>**AI delegation** (*n*=4): Participants in this group wholly relied on AI to write code and complete the task. They completed the task the fastest and encountered few or no errors in the process.

- **渐进式 AI 依赖**（*n*=4）：该组参与者一开始会提出一两个问题，但最终把全部代码编写都交给了 AI 助手。他们测验得分较低，主要是因为没有掌握第二项任务中的任何概念。<br>**Progressive AI reliance** (*n*=4): Participants in this group started by asking one or two questions but eventually delegated all code writing to the AI assistant. They scored poorly on the quiz largely due to not mastering any of the concepts on the second task.

- **迭代式 AI 调试**（*n*=4）：该组参与者依赖 AI 调试或核验其代码。他们提出了更多问题，但依赖助手来解决问题，而不是澄清自己的理解。因此他们得分较低，完成两项任务也更慢。<br>**Iterative AI debugging** (*n*=4): Participants in this group relied on AI to debug or verify their code. They asked more questions, but relied on the assistant to solve problems, rather than to clarify their own understanding. They scored poorly as a result, and were also slower at completing the two tasks.

**高分交互模式：** 我们将高分测验模式视为平均测验得分达到或超过 65% 的行为。这些聚类中的参与者既用 AI 生成代码，也提出概念性问题。

> **High-scoring interaction patterns:** We considered high-scoring quiz patterns to be behaviors where the average quiz score was 65% or higher. Participants in these clusters used AI both for code generation and conceptual queries.

- **先生成后理解**（*n*=2）：该组参与者先生成代码，再手动将代码复制或粘贴到自己的工作中。代码生成后，他们向 AI 助手提出追问以增进理解。这些参与者使用 AI 时并不特别快，但在测验中表现出更高的理解水平。有趣的是，这种方法看起来几乎与 AI 委派组相同，区别仅在于他们用 AI 来检查自己的理解。<br>**Generation-then-comprehension** (*n*=2): Participants in this group first generated code and then manually copied or pasted the code into their work. After their code was generated, they asked the AI assistant follow-up questions to improve understanding. These participants were not particularly fast when using AI, but showed a higher level of understanding on the quiz. Interestingly, this approach looked nearly the same as that of the AI delegation group, except for the fact that they used AI to check their own understanding.

- **混合式代码解释**（*n*=3）：该组参与者撰写混合查询，在请求生成代码的同时要求解释所生成的代码。阅读并理解他们所要求的解释花费了更多时间，但有助于他们的理解。<br>**Hybrid code-explanation** (*n*=3): Participants in this group composed hybrid queries in which they asked for code generation along with explanations of the generated code. Reading and understanding the explanations they asked for took more time, but helped in their comprehension.

- **概念探究**（*n*=7）：该组参与者只提出概念性问题，并依靠由此提升的理解来完成任务。尽管该组遇到了许多错误，他们也独立解决了这些错误。平均而言，这种模式在高分模式中最快，在总体上仅次于 AI 委派，位列第二快。<br>**Conceptual inquiry** (*n*=7): Participants in this group only asked conceptual questions and relied on their improved understanding to complete the task. Although this group encountered many errors, they also independently resolved them. On average, this mode was the fastest among high-scoring patterns and second fastest overall, after AI delegation.

我们的定性分析并未在交互模式与学习结果之间建立因果联系，但它确实指出了与不同学习结果相关的行为。

> Our qualitative analysis does not draw a causal link between interaction patterns and learning outcomes, but it does point to behaviors associated with different learning outcomes.

## 结论

> Conclusion

我们的结果表明，在工作场所大举引入 AI，尤其是在软件工程方面，伴随着权衡。这些发现凸显出，并非所有对 AI 的依赖都一样：我们在追求效率时与 AI 交互的方式，会影响我们学到多少。在时间约束和组织压力下，初级开发者或其他专业人员可能会依赖 AI 尽快完成任务，代价是技能发展——尤其是在出问题时调试问题的能力。

> Our results suggest that incorporating AI aggressively into the workplace, particularly with respect to software engineering, comes with trade-offs. The findings highlight that not all AI-reliance is the same: the way we interact with AI while trying to be efficient affects how much we learn. Given time constraints and organizational pressures, junior developers or other professionals may rely on AI to complete tasks as fast as possible at the cost of skill development—and notably the ability to debug issues when something goes wrong.

尽管这些结果仍属初步，但它们表明，随着公司转向 AI 所写代码相对人类所写代码的比例更高，有一些重要考量。如果初级工程师的技能发展一开始就因使用 AI 而受到抑制，那么生产率收益可能以验证 AI 所写代码所需的技能为代价。管理者应有意识地思考如何大规模部署 AI 工具，并考虑能够确保工程师在工作中持续学习的系统或有意的设计选择——从而使他们能够对自己所构建的系统行使有意义的监督。

> Though preliminary, these results suggest important considerations as companies transition to a greater ratio of AI-written to human-written code. Productivity benefits may come at the cost of skills necessary to validate AI-written code if junior engineers’ skill development has been stunted by using AI in the first place. Managers should think intentionally about how to deploy AI tools at scale, and consider systems or intentional design choices that ensure engineers continue to learn as they work—and are thus able to exercise meaningful oversight over the systems they build.

对于软件工程或任何其他行业的新手工作者，我们的研究可视为一小部分证据，支持借助 AI 工具进行有意识的技能发展的价值。认知努力——甚至痛苦地卡住——很可能对培养掌握程度很重要。这一经验也适用于个人选择如何与 AI 协作，以及使用哪些工具。主要的 LLM 服务也提供旨在促进理解的学习模式（例如 [Claude Code Learning and Explanatory](https://code.claude.com/docs/en/output-styles) 模式或 [ChatGPT Study Mode](https://openai.com/index/chatgpt-study-mode/)）。了解人们在使用 AI 时如何学习，也能帮助指导我们如何设计 AI；AI 辅助应当使人类能够更高效地工作，*并*同时发展新技能。

> For novice workers in software engineering or any other industry, our study can be viewed as a small piece of evidence toward the value of intentional skill development with AI tools. Cognitive effort—and even getting painfully stuck—is likely important for fostering mastery. This is also a lesson that applies to how individuals choose to work with AI, and which tools they use. Major LLM services also provide learning modes (e.g., [Claude Code Learning and Explanatory](https://code.claude.com/docs/en/output-styles) mode or [ChatGPT Study Mode](https://openai.com/index/chatgpt-study-mode/)) designed to foster understanding. Knowing how people learn when using AI can also help guide how we design it; AI assistance should enable humans to work more efficiently *and* develop new skills at the same time.

先前的研究对于 AI 是[帮助](https://arxiv.org/abs/2302.06590)还是[阻碍](https://arxiv.org/abs/2507.09089)编程生产率，得出了不一的结果。我们自己的[研究](https://www.anthropic.com/research/estimating-productivity-gains)发现，AI 可将完成某些工作任务所需的时间减少 80%——这一结果看起来可能与此处呈现的发现相矛盾。但这两项研究提出的问题不同，使用的方法也不同：我们较早的观察性研究测量的是参与者已经具备相关技能的任务上的生产率，而本研究考察的是人们学习新事物时会发生什么。AI 既可能在人们已充分掌握的技能上加快生产率，又可能阻碍新技能的习得，尽管要理解这种关系还需要更多研究。

> Prior studies have found mixed results on whether AI [helps](https://arxiv.org/abs/2302.06590) or [hinders](https://arxiv.org/abs/2507.09089) coding productivity. Our own [research](https://www.anthropic.com/research/estimating-productivity-gains) found that AI can reduce the time it takes to complete some work tasks by 80%—a result that may seem in tension with the findings presented here. But the two studies ask different questions and use different methods: our earlier observational work measured productivity on tasks where participants already had the relevant skills, while this study examines what happens when people are learning something new. It is possible that AI both accelerates productivity on well-developed skills and hinders the acquisition of new ones, though more research is needed to understand this relationship.

本研究只是揭示人机协作如何影响工作者体验的第一步。我们的样本相对较小，评估测量的是编程任务结束后不久的理解程度。即时测验表现能否预测更长期的技能发展，是本研究未能解答的一个重要问题。仍有许多未解问题，我们希望未来研究加以考察，例如 AI 对编程以外任务的影响、随着工程师熟练度提高这一效应是否会随时间消散，以及在学习过程中 AI 辅助是否不同于人类辅助。

> This study is only a first step towards uncovering how human-AI collaboration affects the experience of workers. Our sample was relatively small, and our assessment measured comprehension shortly after the coding task. Whether immediate quiz performance predicts longer-term skill development is an important question this study does not resolve. There remain many unanswered questions we hope future studies will investigate, for example the effects of AI on tasks beyond coding, whether this effect dissipates longitudinally as engineers develop greater fluency, and whether AI assistance differs from human assistance while learning.

归根结底，要在 AI 存在的情况下兼顾技能发展，我们需要对 AI 对工作者的影响持有更开阔的视角。在 AI 增强的工作场所中，生产率收益固然重要，但这些收益所依赖的专业能力的长期发展同样重要。

> Ultimately, to accommodate skill development in the presence of AI, we need a more expansive view of the impacts of AI on workers. In an AI-augmented workplace, productivity gains matter, but so does the long-term development of the expertise those gains depend on.

详情请阅读[完整论文](https://arxiv.org/abs/2601.20245)。

> Read the [full paper](https://arxiv.org/abs/2601.20245) for details.

## 致谢

> Acknowledgments

本项目由 Judy Hanwen Shen 和 Alex Tamkin 主导。Jake Eaton、Stuart Ritchie 和 Sarah Pollack 为本博文提供了编辑支持。

> This project was led by Judy Hanwen Shen and Alex Tamkin. Editorial support for this blog post was provided by Jake Eaton, Stuart Ritchie, and Sarah Pollack.

我们感谢 Ethan Perez、Miranda Zhang 和 Henry Sleight 通过 Anthropic Safety Fellows Program 使本项目得以开展。我们也感谢 Matthew Jörke、Juliette Woodrow、Sarah Wu、Elizabeth Childs、Roshni Sahoo、Nate Rush、Julian Michael 和 Rose Wang 对实验设计提出的反馈。

> We would like to thank Ethan Perez, Miranda Zhang, and Henry Sleight for making this project possible through the Anthropic Safety Fellows Program. We would also like to thank Matthew Jörke, Juliette Woodrow, Sarah Wu, Elizabeth Childs, Roshni Sahoo, Nate Rush, Julian Michael, and Rose Wang for experimental design feedback.

## 脚注

> Footnotes

<sup>1</sup> 重要的是，这一设置不同于 Claude Code 这类 Agent 式编程产品；我们预期，此类程序对技能发展的影响很可能比此处的结果更为显著。

> <sup>1</sup> Importantly, this setup is different from agentic coding products like Claude Code; we expect that the impacts of such programs on skill development are likely to be more pronounced than the results here.
