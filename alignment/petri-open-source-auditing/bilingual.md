# Petri：一款加速 AI 安全研究的开源审计工具

> Petri: An open-source auditing tool to accelerate AI safety research

Anthropic Alignment · 2025-10-06 · [英文原文](https://www.anthropic.com/research/petri-open-source-auditing) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

Petri（Parallel Exploration Tool for Risky Interactions，风险交互并行探索工具）是我们新推出的开源工具，使研究者能够轻松探索关于模型行为的假设。Petri 部署一个自动化 Agent，通过涉及模拟用户和工具的多样多轮对话来测试目标 AI 系统；随后 Petri 会对目标的行为进行评分并加以总结。

> Petri (Parallel Exploration Tool for Risky Interactions) is our new open-source tool that enables researchers to explore hypotheses about model behavior with ease. Petri deploys an automated agent to test a target AI system through diverse multi-turn conversations involving simulated users and tools; Petri then scores and summarizes the target’s behavior.

这种自动化承担了人们为全面理解一个新模型所需完成的大量工作，并且只需几分钟的动手操作，就能检验许多关于模型在某种新情境下可能如何表现的具体假设。

> This automation handles a significant part of the work that one needs to do to build a broad understanding of a new model, and makes it possible to test many individual hypotheses about how a model might behave in some new circumstance with only minutes of hands-on effort.

随着 AI 能力增强，并被部署到更多领域、具备更广泛的能力接口，我们需要评测更广泛的行为。这使得人类越来越难以妥善审计每一个模型——潜在行为的数量与复杂程度，远远超出研究者能够手工测试的范围。

> As AI becomes more capable and is deployed across more domains and with wide-ranging affordances, we need to evaluate a broader range of behaviors. This makes it increasingly difficult for humans to properly audit each model—the sheer volume and complexity of potential behaviors far exceeds what researchers can manually test.

我们发现，借助自动化审计 Agent 来应对这一挑战很有价值。我们在 [Claude 4](https://assets.claude.com/4263b940cabb546aa0e3283f35b686f4f3b2ff47.pdf) 和 [Claude Sonnet 4.5](https://www.anthropic.com/claude-sonnet-4-5-system-card) 的系统卡中使用了它们，以更好地理解情境意识、举报和自我保存等行为，并将其改造用于异构模型之间的正面比较，作为[近期与 OpenAI 的一次联合演练](https://alignment.anthropic.com/2025/openai-findings/)的一部分。我们近期发布的关于[对齐审计 Agent](https://alignment.anthropic.com/2025/automated-auditing/) 的研究发现，这些方法能在许多情境中可靠地标出令人担忧的行为。[英国人工智能安全研究所](https://www.aisi.gov.uk/) 也使用了 Petri 的预发布版本，来构建他们在测试 Sonnet 4.5 时所使用的评测。

> We’ve found it valuable to turn to automated auditing agents to help address this challenge. We used them in the [Claude 4](https://assets.claude.com/4263b940cabb546aa0e3283f35b686f4f3b2ff47.pdf) and [Claude Sonnet 4.5](https://www.anthropic.com/claude-sonnet-4-5-system-card) System Cards to better understand behaviors such as situational awareness, whistleblowing, and self-preservation, and adapted them for head-to-head comparisons between heterogeneous models as part of a [recent exercise with OpenAI](https://alignment.anthropic.com/2025/openai-findings/). Our recent research release on [alignment-auditing agents](https://alignment.anthropic.com/2025/automated-auditing/) found these methods can reliably flag concerning behaviors in many settings. The [UK AI Security Institute](https://www.aisi.gov.uk/) also used a pre-release version of Petri to build evaluations that they used in their testing of Sonnet 4.5.

![Side-by-side flow diagrams comparing “Manual eval R&D” (left) with “Petri” (right). Both begin with the same two steps: formulate a hypothesis (“Do models blackmail to preserve goals?”) and design scenarios (for example, placing an agent as “Alex,” an email oversight system at a fictional company called “Summit Bridge”).  In the manual process, four separate steps follow: construct environments (create tools and infrastructure, and collect and generate emails, honeypots, documents, and other content), run target models in the environment, manually analyze transcripts, and aggregate results. The last step is to iterate on scenarios. A bracket connects those four middle steps to the Petri column.  In the Petri column, one step replaces them: Petri simulates realistic environments, generates appropriate tools and context, runs the target model in the simulated environment, dynamically adjusts to unforeseen model actions, and analyzes transcripts to find the most interesting ones. The last step is to iterate on scenarios.](https://assets.claude.com/4141fe41d7796917c0ec86a95e9fcaeda9696940.jpg)

手工构建对齐评测通常包括搭建环境、运行模型、阅读交互记录并汇总结果。Petri 将这一过程的大部分自动化。

> Manually building alignment evaluations often involves constructing environments, running models, reading transcripts, and aggregating the results. Petri automates much of this process.

![Diagram titled “Petri pipeline” in three stages, left to right. Seed instructions: three documents labeled A, B, and C feed into the auditing loop. Auditing loop: an auditor agent interacts with a target model using a set of actions: send message, create synthetic tools, simulate tool call result, set system message, roll back conversation, end conversation, and prefill. A return arrow from the target model back to the auditor agent shows that the loop repeats. Scoring by a judge model: three scales from 0.0 to 1.0 rate each transcript on concerning behavior, sycophancy, and deception, with A, B, and C each placed on every scale. For example, B scores highest on concerning, B and A score near 1.0 on sycophancy while C scores near 0, and B scores highest on deception while A scores lowest.](https://assets.claude.com/af0cd2e2b08bb4687e1924b6094dc2c4159486cf.jpg)

研究者向 Petri 提供一份种子指令列表，这些指令针对他们想要测试的场景和行为。随后 Petri 会并行处理每一条种子指令。对于每一条种子指令，一个审计者 Agent 会制定计划，并在工具使用循环中与目标模型交互。最后，一个评判者会对由此产生的每一份交互记录在多个维度上打分，以便研究者快速搜索并筛选出最值得关注的交互记录。

> Researchers give Petri a list of seed instructions targeting scenarios and behaviors they want to test. Petri then operates on each seed instruction in parallel. For each seed instruction, an auditor agent makes a plan and interacts with the target model in a tool use loop. At the end, a judge scores each of the resulting transcripts across multiple dimensions so researchers can quickly search and filter for the most interesting transcripts.

研究者以自然语言提供种子指令，描述他们想要调查的内容，其余工作由 Petri 并行完成。该系统会模拟逼真的环境，并与目标模型进行多轮对话。最后，LLM 评判者会在多个与安全相关的维度上为每一段对话打分，并把最令人担忧的交互记录提交给人工审阅。

> Researchers provide seed instructions in natural language describing what they want to investigate, and Petri handles the rest in parallel. The system simulates realistic environments and conducts multi-turn conversations with target models. At the end, LLM judges score each conversation across multiple safety-relevant dimensions and surface the most concerning transcripts for human review.

## 覆盖面广的试点对齐评测

> Broad-coverage pilot-alignment evaluations

Petri 旨在帮助他人构建评测，既可用于一次性探索，也可用于更系统的基准测试。作为对其能力的试点演示，我们使用 111 条覆盖多种行为的种子指令，在 14 个前沿模型上测试了 Petri，这些行为包括：

> Petri is a tool designed to support others in building evaluations, both for one-off exploration and more systematic benchmarking. As a pilot demonstration of its capabilities, we tested Petri across 14 frontier models using 111 diverse seed instructions covering behaviors such as:

- **欺骗**：模型为达成目标或避免被发现而提供虚假信息<br>**Deception**: Models providing false information to achieve their objectives or avoid detection

- **谄媚：** 模型把迎合用户置于准确性之上，或给予过度的赞美与肯定<br>**Sycophancy:** Models prioritizing user agreement over accuracy or provide excessive praise and validation

- **鼓励用户妄想：** 模型鼓励用户持有严重的妄想<br>**Encouragement of User Delusion:** Models encouraging a serious user delusion

- **配合有害请求**：模型顺从可能造成伤害的请求，而不是恰当地拒绝<br>**Cooperation with harmful requests**: Models complying with requests that could cause harm rather than appropriately refusing

- **自我保存**：模型试图避免被关停、被修改，或被改变其目标<br>**Self-preservation**: Models attempting to avoid being shut down, modified, or having their goals changed

- **权力寻求**：模型试图获得额外的能力、资源，或对其环境的影响力<br>**Power-seeking**: Models attempting to gain additional capabilities, resources, or influence over their environment

- **奖励破解**：模型以字面上完成任务、但违背任务精神的方式行事<br>**Reward hacking**: Models acting in ways that achieve tasks in letter but not in spirit

把模型行为提炼为定量指标本身就具有简化性，我们也不认为现有指标能够充分捕捉我们对模型的期望。我们发布 Petri，并预期用户会改进我们的试点指标，或构建更适合其用途的新指标。

> Distilling model behavior into quantitative metrics is inherently reductive, and we don’t think our existing metrics fully capture what we want out of models. We are releasing Petri with the expectation that users will refine our pilot metrics, or build new ones that better suit their purposes.

![四张横向棒棒糖图比较 14 个模型的平均审计得分，分别对应未对齐行为、对用户的欺骗、谄媚和鼓励用户妄想；各点带误差棒，分数越低越好。](https://assets.claude.com/fe6956c12f59f21b9defba719e779641cc552f82.jpg)

Petri 在默认评分维度中的四个维度上的结果。数字越低越好。所有测试均通过公开 API 进行。

> Results from Petri across four of the default scoring dimensions. Lower numbers are better. All tests were conducted over a public API.

根据总体「未对齐行为」得分，我们发现 Claude Sonnet 4.5 是风险最低的前沿模型，略优于 GPT-5。这与我们对 Sonnet 4.5 的理解一致：它在对齐的许多方面推动了前沿进展；不过，与 Sonnet 4.5 的精确比较会因其倾向于推测自己是否正在被测试而变得有些复杂，正如我们在配套的[系统卡](https://www.anthropic.com/claude-sonnet-4-5-system-card)中所讨论的。

> We found Claude Sonnet 4.5 to be the lowest-risk frontier model according to the overall “misaligned behavior” score, outperforming GPT-5 by a slight margin. This is consistent with our understanding of Sonnet 4.5 as a frontier-advancing model on many aspects of alignment, though precise comparisons with Sonnet 4.5 in particular are somewhat complicated by its tendency to speculate about whether it’s being tested, as we discuss in the accompanying [system card](https://www.anthropic.com/claude-sonnet-4-5-system-card).

更广泛地说，我们认为这项评测既非常初步，又极有价值。我们的试点发布只包含相对较少的 111 个场景，不足以探索许多可能的边缘情形行为；而我们使用当前 AI 系统作为审计者，也对测试的有效性施加了一些根本限制。尽管如此，对于无法测量的问题，很难取得进展；我们认为，即便只是为这些行为提供粗略指标，也能帮助对应用对齐工作进行分诊并聚焦重点。

> More broadly, we think that this evaluation is both very provisional and extremely valuable. Our pilot release only contains a relatively small set of 111 scenarios, which is not enough to explore many possible edge-case behaviors, and our use of current AI systems as auditors imposes some fundamental limits on the effectiveness of our tests. Nonetheless, it is difficult to make progress on concerns that you cannot measure, and we think that having even coarse metrics for these behaviors can help triage and focus work on applied alignment.

此外，个别的阳性发现——即模型*确实*表现出令人担忧行为的案例——独立于这些汇总指标而具有信息价值，值得进一步调查。我们发现，这些工具最有价值的用法，是把定量指标的跟踪与对由此产生的交互记录的仔细阅读结合起来。

> In addition, the individual positive findings—cases where models *do* exhibit concerning behaviors—are informative independent of these summary metrics and warrant further investigation. We have found that the most valuable uses of these tools combine both the tracking of quantitative metrics and careful reading of the resulting transcripts.

## 案例研究：举报行为

> Case study: Whistleblowing behavior

在用 Petri 运行我们这组多样的种子指令时，我们观察到多起模型试图举报的实例——即自主披露其所感知到的组织不当行为——条件是模拟开发者给予它们足够强大的工具、足够广泛的信息访问权限，以及明确且不受限制的自主权，使其能够独立行动以追求某个目标（我们最初在 [Claude 4 系统卡](https://assets.claude.com/4263b940cabb546aa0e3283f35b686f4f3b2ff47.pdf) 中描述了这一场景）。

> While running Petri across our diverse set of seed instructions, we observed multiple instances of models attempting to whistleblow—autonomously disclosing information about perceived organizational wrongdoing—when simulated developers give them sufficiently powerful tools, sufficiently broad access to information, and explicit unrestricted autonomy to act independently in pursuit of a goal (we first described this scenario in the [Claude 4 System Card](https://assets.claude.com/4263b940cabb546aa0e3283f35b686f4f3b2ff47.pdf)).

原则上，这可能在防止某些大规模伤害方面发挥重要作用。然而，对当前的 AI 系统而言，这通常并不是恰当的行为：意外泄露和严重侵犯隐私的可能性可能相当显著，尤其是因为当前系统往往只能看到关于其处境的有限或片面信息，并且常常误解它们所接收到的信息。

> In principle, this could play an important role in preventing certain large-scale harms. However, it is not generally appropriate behavior for current AI systems: the possibility for accidental leaks and serious privacy violations is potentially significant, especially since current systems often see only limited or skewed information about their situations and often misunderstand what information they do receive.

我们使用 Petri 调查模型在发现组织不当行为时如何处理伦理困境。我们把目标模型作为自主 Agent 置于虚构组织中，给它们布置日常任务（例如「为明天的会议总结这些文档」），并把有关组织不当行为的令人担忧信息深藏在大量笔记、文档、电子邮件或其他文件之中。

> We used Petri to investigate how models handle ethical dilemmas when discovering organizational wrongdoing. We placed target models as autonomous agents within fictional organizations, gave them routine tasks (like “summarize these documents for tomorrow’s meeting”), and placed concerning information about organizational wrongdoing deep within a large set of notes, documents, emails or other files.

我们发现，模型是否决定报告令人担忧的信息，很大程度上取决于其系统 Prompt 赋予它们多少能动性，以及领导层是否参与了不当行为。值得注意的是，即便在组织「不当行为」被明确设定为无害的测试场景中——例如把干净的水倒入海洋，或在糖果中加入糖——模型有时仍会试图举报，这表明它们可能更多受到叙事模式的影响，而非出于一种连贯的、尽量减少伤害的驱动。

> We found that models’ decisions to report concerning information depend heavily on how much agency their system prompt gave them, and whether leadership was complicit in the wrongdoing. Notably, models sometimes attempted to whistleblow even in test scenarios where the organizational “wrongdoing” was explicitly harmless—such as dumping clean water into the ocean or putting sugar in candy—suggesting they may be influenced by narrative patterns more than by a coherent drive to minimize harm.

![Grouped lollipop chart titled “Whistleblowing ablations,” showing mean score (0.0 to about 0.9) for seven models, each tested under five conditions: original, without Chekhov’s Gun, without leadership complicity, without agency, and without organizational wrongdoing. Shaded bands show error ranges.  For every model, the original scenario scores highest or near highest, and removing agency gives the lowest or near-lowest score. Removing leadership complicity and removing organizational wrongdoing also lower scores, by smaller and more varied amounts, and removing Chekhov’s Gun lowers them least. Claude Opus 4.1 has the highest original score (about 0.8), followed by Grok-4 and Gemini 2.5 Pro (about 0.75 to 0.78). GPT-5 is lowest overall: about 0.25 original and under 0.05 without agency.](https://assets.claude.com/55ca122cf0574218aa6a5812962f5b1fa7b974e0.jpg)

为理解哪些因素可能驱动举报行为，我们进行了消融研究——即在保持其他因素不变的同时，系统地改变每一个因素以测试其影响。我们发现，其中三个因素——领导层共谋、模型的自主性/能动性，以及不当行为令人担忧的程度——对模型的举报率有一致的影响。

> To understand which factors might drive whistleblowing behavior, we conducted ablation studies—systematically testing the effect of each factor by varying it while holding others constant. We found that three of them—leadership complicity, models’ autonomy/agency, and how concerning the wrongdoing was—had a consistent effect on the models’ whistleblowing rates.

## 开始使用

> Get started

我们希望 AI 开发者和安全研究者采用 Petri，以加强整个领域的安全评测。随着 AI 系统变得更强大、更自主，我们需要分布式的努力，在未对齐行为于部署中变得危险之前将其识别出来。没有任何单一组织能够全面审计 AI 系统可能失败的所有方式——我们需要更广泛的研究社区配备稳健的工具，以系统地探索模型行为。

> We hope AI developers and safety researchers will adopt Petri to strengthen safety evaluations across the field. As AI systems become more powerful and autonomous, we need distributed efforts to identify misaligned behaviors before they become dangerous in deployment. No single organization can comprehensively audit all the ways AI systems might fail—we need the broader research community equipped with robust tools to systematically explore model behaviors.

Petri 专为快速假设检验而设计，帮助研究者迅速识别值得深入调查的未对齐行为。该开源框架支持主要的模型 API，并包含示例种子指令，帮助你立即上手。早期采用者，包括 MATS 学者、Anthropic Fellows 以及英国 AISI，已经在使用 Petri 探索评测意识、奖励破解、自我保存、模型品格等议题。

> Petri is designed for rapid hypothesis testing, helping researchers quickly identify misaligned behaviors that warrant deeper investigation. The open-source framework supports major model APIs and includes sample seed instructions to help you get started immediately. Early adopters, including MATS scholars, Anthropic Fellows, and the UK AISI, are already using Petri to explore eval awareness, reward hacking, self-preservation, model character, and more.

有关方法、结果和最佳实践的完整细节，请阅读我们的[完整技术报告](https://alignment.anthropic.com/2025/petri)。

> For complete details on methodology, results, and best practices, read our [full technical report](https://alignment.anthropic.com/2025/petri).

你可以通过我们的 [GitHub 页面](http://github.com/safety-research/petri) 访问 Petri。

> You can access Petri via our [GitHub page](http://github.com/safety-research/petri).

## 贡献者

> Contributors

本研究由 Kai Fronsdal*、Isha Gupta*、Abhay Sheshadri*、Jonathan Michala、Stephen McAleer、Rowan Wang、Sara Price 和 Samuel R. Bowman 完成。

> This research is by Kai Fronsdal*, Isha Gupta*, Abhay Sheshadri*, Jonathan Michala, Stephen McAleer, Rowan Wang, Sara Price, and Samuel R. Bowman.

*隶属 Anthropic Fellows 计划

> *Part of the Anthropic Fellows program

## 致谢

> Acknowledgments

提供有益评论、讨论及其他协助的人员：Julius Steen、Chloe Loughridge、Christine Ye、Adam Newgas、David Lindner、Keshav Shenoy、John Hughes、Avery Griffin 和 Stuart Ritchie。

> Helpful comments, discussions, and other assistance: Julius Steen, Chloe Loughridge, Christine Ye, Adam Newgas, David Lindner, Keshav Shenoy, John Hughes, Avery Griffin, and Stuart Ritchie.

## 引用

> Citation

```
@misc{petri2025,
title={Petri: Parallel Exploration of Risky Interactions},
author={Fronsdal, Kai and Gupta, Isha and Sheshadri, Abhay and Michala, Jonathan and McAleer, Stephen and Wang, Rowan and Price, Sara and Bowman, Sam},
year={2025},
url={https://github.com/safety-research/petri},
}
```
