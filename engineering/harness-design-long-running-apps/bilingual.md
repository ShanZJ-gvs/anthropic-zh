# 面向长时间运行应用开发的 Harness 设计

> Harness design for long-running application development

Anthropic Engineering · 2026-03-24 · [英文原文](https://www.anthropic.com/research/harness-design-long-running-apps) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*作者 Prithvi Rajasekaran，我们 [Labs](https://www.anthropic.com/news/introducing-anthropic-labs) 团队的成员。*

> *Written by Prithvi Rajasekaran, a member of our [Labs](https://www.anthropic.com/news/introducing-anthropic-labs) team.*

过去几个月里，我一直在处理两个相互关联的问题：让 Claude 产出高质量的前端设计，以及让它在没有人工干预的情况下构建完整应用。这项工作源于我们此前在[前端设计 Skill](https://github.com/anthropics/claude-code/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md)和[长时间运行的编程 Agent Harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)上的努力。我和同事通过 Prompt 工程与 Harness 设计，把 Claude 的表现提升到明显高于基线的水平——但这两项工作最终都碰到了上限。

> Over the past several months I’ve been working on two interconnected problems: getting Claude to produce high-quality frontend designs, and getting it to build complete applications without human intervention. This work originated with earlier efforts on our [frontend design skill](https://github.com/anthropics/claude-code/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md) and [long-running coding agent harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), where my colleagues and I were able to improve Claude’s performance well above baseline through prompt engineering and harness design—but both eventually hit ceilings.

为了突破这些上限，我寻找了能同时适用于两个截然不同领域的新型 AI 工程方法：一个由主观品味定义，另一个由可验证的正确性与可用性定义。受[生成对抗网络](https://en.wikipedia.org/wiki/Generative_adversarial_network)（GAN）的启发，我设计了一种包含**生成器**与**评估器** Agent 的多 Agent 结构。要构建一个能可靠评分——并且有品味——的评估器，首先需要制定一套标准，把「这个设计好不好？」这类主观判断转化为具体、可评分的表述。

> To break through, I sought out novel AI engineering approaches that held across two quite different domains, one defined by subjective taste, the other by verifiable correctness and usability. Taking inspiration from [Generative Adversarial Networks](https://en.wikipedia.org/wiki/Generative_adversarial_network) (GANs), I designed a multi-agent structure with a **generator** and **evaluator** agent. Building an evaluator that graded outputs reliably—and with taste—meant first developing a set of criteria that could turn subjective judgments like “is this design good?” into concrete, gradable terms.

随后，我把这些技术应用到长时间运行的自主编程上，并沿用了我们此前 Harness 工作中的两条经验：把构建过程拆成可处理的块，以及用结构化产物在会话之间交接上下文。最终结果是一个三 Agent 架构——规划器、生成器和评估器——它在长达数小时的自主编程会话中产出了功能丰富的全栈应用。

> I then applied these techniques to long-running autonomous coding, carrying over two lessons from our earlier harness work: decomposing the build into tractable chunks, and using structured artifacts to hand off context between sessions. The final result was a three-agent architecture—planner, generator, and evaluator—that produced rich full-stack applications over multi-hour autonomous coding sessions.

## 朴素实现为何不够

> Why naive implementations fall short

我们此前已经表明，Harness 设计对长时间运行的 Agent 编程效果有重大影响。在一次更早的[实验](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)中，我们用一个初始化 Agent 把产品规格拆成任务列表，再用一个编程 Agent 一次实现一个功能，然后交接产物，以便跨会话携带上下文。更广泛的开发者社区也得出了类似洞见，例如「[Ralph Wiggum](https://ghuntley.com/ralph/)」方法会用钩子或脚本来让 Agent 保持在持续迭代循环中。

> We've previously shown that harness design has a substantial impact on the effectiveness of long running agentic coding. In an earlier [experiment](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), we used an initializer agent to decompose a product spec into a task list, and a coding agent that implemented the tasks one feature at a time before handing off artifacts to carry context across sessions. The broader developer community has converged on similar insights, with approaches like the "[Ralph Wiggum](https://ghuntley.com/ralph/)" method using hooks or scripts to keep agents in continuous iteration cycles.

但仍有一些问题持续存在。对于更复杂的任务，Agent 仍倾向于随着时间推移逐渐偏离正轨。在拆解这个问题时，我们观察到 Agent 执行这类任务时有两种常见的失败模式。

> But some problems remained persistent. For more complex tasks, the agent still tends to go off the rails over time. While decomposing this issue, we observed two common failure modes with agents executing these sorts of tasks.

首先，随着上下文窗口被填满，模型在冗长任务上往往会失去连贯性（见我们关于[上下文工程](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)的文章）。有些模型还会表现出「上下文焦虑」：当它们接近自己认为的上下文上限时，会过早开始收尾。上下文重置——彻底清空上下文窗口并启动一个新的 Agent，同时结合结构化交接，携带上一个 Agent 的状态和下一步——可以同时解决这两个问题。

> First is that models tend to lose coherence on lengthy tasks as the context window fills (see our post on [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). Some models also exhibit "context anxiety," in which they begin wrapping up work prematurely as they approach what they believe is their context limit. Context resets—clearing the context window entirely and starting a fresh agent, combined with a structured handoff that carries the previous agent's state and the next steps—addresses both these issues.

这与上下文压缩不同。上下文压缩会就地总结对话的较早部分，让同一个 Agent 能在缩短后的历史上继续工作。上下文压缩虽然保留了连续性，却没有给 Agent 一块干净的白板，这意味着上下文焦虑仍可能持续。重置会提供一块干净的白板，代价是交接产物必须包含足够的状态，好让下一个 Agent 能干净地接手工作。在我们更早的测试中，我们发现 Claude Sonnet 4.5 的上下文焦虑强烈到仅靠上下文压缩不足以支撑出色的长任务表现，因此上下文重置成为 Harness 设计中必不可少的部分。这解决了核心问题，但也为每次 Harness 运行增加了编排复杂度、Token 开销和延迟。

> This differs from compaction, where earlier parts of the conversation are summarized in place so the same agent can keep going on a shortened history. While compaction preserves continuity, it doesn't give the agent a clean slate, which means context anxiety can still persist. A reset provides a clean slate, at the cost of the handoff artifact having enough state for the next agent to pick up the work cleanly. In our earlier testing, we found Claude Sonnet 4.5 exhibited context anxiety strongly enough that compaction alone wasn't sufficient to enable strong long task performance, so context resets became essential to the harness design. This solves the core issue, but adds orchestration complexity, token overhead, and latency to each harness run.

第二个问题是自我评估，我们此前尚未处理过。当被要求评估自己产出的工作时，Agent 往往会自信地称赞这些工作——即便在人类观察者看来，质量明显平庸。这个问题在设计这类主观任务上尤其突出，因为那里没有相当于可验证软件测试的二元检查。布局是显得精致还是普通，属于判断题，而 Agent 给自己的工作打分时，总会稳定地偏向正面。

> A second issue, which we haven’t previously addressed, is self-evaluation. When asked to evaluate work they've produced, agents tend to respond by confidently praising the work—even when, to a human observer, the quality is obviously mediocre. This problem is particularly pronounced for subjective tasks like design, where there is no binary check equivalent to a verifiable software test. Whether a layout feels polished or generic is a judgment call, and agents reliably skew positive when grading their own work.

然而，即便在确实有可验证最终结果的任务上，Agent 有时仍会表现出糟糕的判断，从而妨碍它们在完成任务过程中的表现。把负责做事的 Agent 与负责评判的 Agent 分开，被证明是应对这一问题的有力杠杆。这种分离本身并不能立刻消除那种宽松；评估器仍然是一个 LLM，倾向于对 LLM 生成的输出手下留情。但把独立的评估器调成持怀疑态度，结果证明远比让生成器对自己的工作吹毛求疵更容易做到。一旦有了这种外部反馈，生成器就有了可以对照迭代的具体依据。

> However, even on tasks that do have verifiable outcomes, agents still sometimes exhibit poor judgment that impedes their performance while completing the task. Separating the agent doing the work from the agent judging it proves to be a strong lever to address this issue. The separation doesn't immediately eliminate that leniency on its own; the evaluator is still an LLM that is inclined to be generous towards LLM-generated outputs. But tuning a standalone evaluator to be skeptical turns out to be far more tractable than making a generator critical of its own work, and once that external feedback exists, the generator has something concrete to iterate against.

## 前端设计：让主观质量变得可评分

> Frontend design: making subjective quality gradable

我先从前端设计开始实验，那里的自我评估问题最为明显。在没有任何干预的情况下，Claude 通常会偏向安全、可预测的布局：技术上能用，但视觉上平平无奇。

> I started by experimenting on frontend design, where the self-evaluation issue was most visible. Absent any intervention, Claude normally gravitates toward safe, predictable layouts that are technically functional but visually unremarkable.

两个洞见塑造了我为前端设计构建的 Harness。第一，虽然审美无法完全被压缩成一个分数——而且个人品味总会有差异——但仍可以用编码了设计原则与偏好的评分标准来改进它们。「这个设计美吗？」很难给出一致的回答，但「这是否遵循了我们关于好设计的原则？」能给 Claude 一个具体的评分依据。第二，通过把前端生成与前端评分分开，我们可以形成一个反馈循环，推动生成器产出更强的结果。

> Two insights shaped the harness I built for frontend design. First, while aesthetics can’t be fully reduced to a score—and individual tastes will always vary—they can be improved with grading criteria that encode design principles and preferences. "Is this design beautiful?" is hard to answer consistently, but "does this follow our principles for good design?" gives Claude something concrete to grade against. Second, by separating frontend generation from frontend grading, we can create a feedback loop that drives the generator toward stronger outputs.

带着这些想法，我写下了四条评分标准，并在 Prompt 中同时交给生成器 Agent 和评估器 Agent：

> With this in mind, I wrote four grading criteria that I gave to both the generator and evaluator agents in their prompts:

- **设计质量：** 这个设计感觉像一个连贯的整体，而不是零件的堆砌吗？这方面做得好，意味着颜色、字体、布局、图像和其他细节结合起来，创造出独特的氛围与个性。<br>**Design quality:** Does the design feel like a coherent whole rather than a collection of parts? Strong work here means the colors, typography, layout, imagery, and other details combine to create a distinct mood and identity.

- **原创性：** 是否能看出定制决策，还是这只是模板布局、库默认值和 AI 生成的模式？人类设计师应当能识别出有意的创意选择。未经改动的现成组件——或像白色卡片上的紫色渐变这类 AI 生成的典型迹象——在这一项上不合格。<br>**Originality:** Is there evidence of custom decisions, or is this template layouts, library defaults, and AI-generated patterns? A human designer should recognize deliberate creative choices. Unmodified stock components—or telltale signs of AI generation like purple gradients over white cards—fail here.

- **工艺：** 技术执行：字体层级、间距一致性、色彩和谐、对比度。这是能力检查，而不是创意检查。大多数合理的实现默认就能在这一项上做得不错；不合格意味着基本功出了问题。<br>**Craft:** Technical execution: typography hierarchy, spacing consistency, color harmony, contrast ratios. This is a competence check rather than a creativity check. Most reasonable implementations do fine here by default; failing means broken fundamentals.

- **功能性：** 与审美无关的可用性。用户能否理解界面做什么、找到主要操作，并在无需猜测的情况下完成任务？<br>**Functionality:** Usability independent of aesthetics. Can users understand what the interface does, find primary actions, and complete tasks without guessing?

我把设计质量和原创性放在工艺和功能性之上。Claude 默认就能在工艺和功能性上拿到不错的分数，因为所需的技术能力对模型来说往往来得自然。但在设计和原创性上，Claude 常常产出充其量只能说平淡的结果。这些标准明确惩罚高度通用的「AI 垃圾」模式，并且通过给设计和原创性更高的权重，推动模型承担更多审美风险。

> I emphasized design quality and originality over craft and functionality. Claude already scored well on craft and functionality by default, as the required technical competence tended to come naturally to the model. But on design and originality, Claude often produced outputs that were bland at best. The criteria explicitly penalized highly generic “AI slop” patterns, and by weighting design and originality more heavily it pushed the model toward more aesthetic risk-taking.

我用带有详细分数拆解的少样本示例来校准评估器。这确保了评估器的判断与我的偏好一致，并减少了各轮迭代之间的分数漂移。

> I calibrated the evaluator using few-shot examples with detailed score breakdowns. This ensured the evaluator’s judgment aligned with my preferences, and reduced score drift across iterations.

我在 [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 上构建了这个循环，这让编排保持简单直接。生成器 Agent 先根据用户 Prompt 创建一个 HTML/CSS/JS 前端。我给评估器提供了 Playwright MCP，让它能在给每条标准打分并写出详细批评之前，直接与实时页面交互。实际上，评估器会自行浏览页面，截图并仔细研究实现，然后再给出评估。这些反馈会作为下一轮迭代的输入流回生成器。每次生成我运行 5 到 15 轮迭代，每一轮通常都会在生成器回应评估器的批评时，把它推向更有辨识度的方向。因为评估器是在主动浏览页面，而不是给一张静态截图打分，每一轮都花费了真实的墙钟时间。完整运行最长可达四个小时。我还指示生成器在每次评估之后做出策略决定：如果分数走势良好，就细化当前方向；如果这条路行不通，就转向完全不同的审美。

> I built the loop on the [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview), which kept the orchestration straightforward. A generator agent first created an HTML/CSS/JS frontend based on a user prompt. I gave the evaluator the Playwright MCP, which let it interact with the live page directly before scoring each criterion and writing a detailed critique. In practice, the evaluator would navigate the page on its own, screenshotting and carefully studying the implementation before producing its assessment. That feedback flowed back to the generator as input for the next iteration. I ran 5 to 15 iterations per generation, with each iteration typically pushing the generator in a more distinctive direction as it responded to the evaluator's critique. Because the evaluator was actively navigating the page rather than scoring a static screenshot, each cycle took real wall-clock time. Full runs stretched up to four hours. I also instructed the generator to make a strategic decision after each evaluation: refine the current direction if scores were trending well, or pivot to an entirely different aesthetic if the approach wasn't working.

在多次运行中，评估器的评估在迭代过程中先是提升，随后进入平台期，但仍有提升空间。有些生成是逐步细化的。另一些则在迭代之间发生了剧烈的审美转向。

> Across runs, the evaluator's assessments improved over iterations before plateauing, with headroom still remaining. Some generations refined incrementally. Others took sharp aesthetic turns between iterations.

这些标准的措辞以我未能完全预料的方式引导了生成器。加入诸如「最好的设计是博物馆级别」这样的表述，会把设计推向某种特定的视觉趋同，这表明与标准相关的 Prompt 写法直接塑造了输出的特征。

> The wording of the criteria steered the generator in ways I didn't fully anticipate. Including phrases like "the best designs are museum quality" pushed designs toward a particular visual convergence, suggesting that the prompting associated with the criteria directly shaped the character of the output.

虽然分数总体上随迭代提升，但这一模式并不总是干净的线性。后期实现整体上往往更好，但我经常看到自己更喜欢中间某一轮、而不是最后一轮的情况。实现复杂度也往往随轮次增加，生成器会为回应评估器的反馈而寻求更有野心的方案。即便在第一轮迭代，输出也明显好于完全没有任何提示的基线，这表明标准和相关用语本身，在任何评估器反馈带来进一步细化之前，就已经把模型从通用默认值上拉开了。

> While scores generally improved over iterations, the pattern was not always cleanly linear. Later implementations tended to be better as a whole, but I regularly saw cases where I preferred a middle iteration over the last one. Implementation complexity also tended to increase across rounds, with the generator reaching for more ambitious solutions in response to the evaluator’s feedback. Even on the first iteration, outputs were noticeably better than a baseline with no prompting at all, suggesting the criteria and associated language themselves steered the model away from generic defaults before any evaluator feedback led to further refinement.

在一个值得注意的例子中，我提示模型为一个荷兰艺术博物馆创建网站。到第九轮迭代时，它已经为一个虚构博物馆做出了一个干净的深色主题落地页。页面在视觉上很精致，但大体符合我的预期。然后，在第十轮，它完全抛弃了这一做法，把网站重新想象成一种空间体验：一个用 CSS 透视渲染的棋盘格地板 3D 房间，艺术品以自由摆放的方式挂在墙上，展厅之间通过门洞导航，而不是滚动或点击。这是我此前从未在单次生成中见过的那种创意飞跃。

> In one notable example, I prompted the model to create a website for a Dutch art museum. By the ninth iteration, it had produced a clean, dark-themed landing page for a fictional museum. The page was visually polished but largely in line with my expectations. Then, on the tenth cycle, it scrapped the approach entirely and reimagined the site as a spatial experience: a 3D room with a checkered floor rendered in CSS perspective, artwork hung on the walls in free-form positions, and doorway-based navigation between gallery rooms instead of scroll or click. It was the kind of creative leap that I hadn't seen before from a single-pass generation.

[视频](https://assets.claude.com/9877febd34432f7f582aecd0023b951223605c6a.mp4)

## 扩展到全栈编程

> Scaling to full-stack coding

带着这些发现，我把这种受 GAN 启发的模式应用到全栈开发上。生成器-评估器循环自然对应到软件开发生命周期，其中代码审查和 QA 扮演的结构角色，与设计评估器相同。

> With these findings in hand, I applied this GAN-inspired pattern to full-stack development. The generator-evaluator loop maps naturally onto the software development lifecycle, where code review and QA serve the same structural role as the design evaluator.

### 架构

> The architecture

在我们更早的[长时间运行 Harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)中，我们用一个初始化 Agent、一个一次只做一个功能的编程 Agent，以及会话之间的上下文重置，解决了跨多会话编程的连贯性问题。上下文重置是一个关键突破：该 Harness 使用 Sonnet 4.5，它表现出前文提到的「上下文焦虑」倾向。做出一个能在上下文重置之间良好工作的 Harness，是让模型持续专注于任务的关键。Opus 4.5 自身在很大程度上消除了这种行为，因此我能够从这个 Harness 中完全去掉上下文重置。这些 Agent 在整个构建过程中作为一次连续会话运行，由 [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 的自动上下文压缩一路处理上下文增长。

> In our earlier [long-running harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), we had solved for coherent multi-session coding with an initializer agent, a coding agent that worked one feature at a time, and context resets between sessions. Context resets were a key unlock: the harness used Sonnet 4.5, which exhibited the “context anxiety” tendency mentioned earlier. Creating a harness that worked well across context resets was key to keeping the model on task. Opus 4.5 largely removed that behavior on its own, so I was able to drop context resets from this harness entirely. The agents were run as one continuous session across the whole build, with the [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview)'s automatic compaction handling context growth along the way.

在这项工作中，我在原有 Harness 的基础上构建了一个三 Agent 系统，每个 Agent 针对我在先前运行中观察到的一个具体缺口。该系统包含以下 Agent 角色：

> For this work I built on the foundation from the original harness with a three-agent system, with each agent addressing a specific gap I'd observed in prior runs. The system contained the following agent personas:

**规划器：** 我们此前的长时间运行 Harness 要求用户事先提供详细规格。我想把这一步自动化，因此创建了一个规划器 Agent，它接收一段简单的 1-4 句 Prompt，并将其扩展为完整的产品规格。我提示它在范围上要有野心，并专注于产品语境和高层次技术设计，而不是详细的技术实现。之所以强调这一点，是因为担心如果规划器试图事先指定细粒度的技术细节并且弄错了，规格中的错误会级联到下游实现。看起来更聪明的做法是约束 Agent 要产出的交付物，并让它们在工作过程中自己找出路径。我还要求规划器寻找机会，把 AI 功能编织进产品规格。（见文末附录中的示例。）

> **Planner:** Our previous long-running harness required the user to provide a detailed spec upfront. I wanted to automate that step, so I created a planner agent that took a simple 1-4 sentence prompt and expanded it into a full product spec. I prompted it to be ambitious about scope and to stay focused on product context and high level technical design rather than detailed technical implementation. This emphasis was due to the concern that if the planner tried to specify granular technical details upfront and got something wrong, the errors in the spec would cascade into the downstream implementation. It seemed smarter to constrain the agents on the deliverables to be produced and let them figure out the path as they worked. I also asked the planner to find opportunities to weave AI features into the product specs. (See example in the Appendix at the bottom.)

**生成器：** 早期 Harness 中一次做一个功能的做法，对范围管理效果很好。我在这里采用了类似的模式，指示生成器按冲刺工作，每次从规格中领取一个功能。每个冲刺都用 React、Vite、FastAPI 和 SQLite（后来是 PostgreSQL）技术栈实现应用，并且生成器被指示在每个冲刺结束时自我评估其工作，然后再交给 QA。它还有 git 用于版本控制。

> **Generator:** The one-feature-at-a-time approach from the earlier harness worked well for scope management. I applied a similar model here, instructing the generator to work in sprints, picking up one feature at a time from the spec. Each sprint implemented the app with a React, Vite, FastAPI, and SQLite (later PostgreSQL) stack, and the generator was instructed to self-evaluate its work at the end of each sprint before handing off to QA. It also had git for version control.

**评估器：** 早期 Harness 产出的应用常常看起来令人印象深刻，但当你真正试用时，仍然有真实的缺陷。为了抓住这些问题，评估器使用 Playwright MCP，像用户那样点击正在运行的应用，测试 UI 功能、API 端点和数据库状态。然后它根据发现的缺陷，以及一套以前端实验为蓝本、在此调整为覆盖产品深度、功能性、视觉设计和代码质量的标准，给每个冲刺打分。每条标准都有硬阈值，只要有任何一项低于阈值，该冲刺就失败，生成器会得到关于出了什么问题的详细反馈。

> **Evaluator:** Applications from earlier harnesses often looked impressive but still had real bugs when you actually tried to use them. To catch these, the evaluator used the Playwright MCP to click through the running application the way a user would, testing UI features, API endpoints, and database states. It then graded each sprint against both the bugs it had found and a set of criteria modeled on the frontend experiment, adapted here to cover product depth, functionality, visual design, and code quality. Each criterion had a hard threshold, and if any one fell below it, the sprint failed and the generator got detailed feedback on what went wrong.

在每个冲刺之前，生成器和评估器会协商一份冲刺合同：在写下任何代码之前，先就这块工作的「完成」是什么样子达成一致。之所以有这一步，是因为产品规格有意保持在高层次，而我想用一个步骤来弥合用户故事与可测试实现之间的差距。生成器提出它将构建什么以及如何验证成功，评估器审查该提案，以确保生成器在构建正确的东西。双方迭代直到达成一致。

> Before each sprint, the generator and evaluator negotiated a sprint contract: agreeing on what "done" looked like for that chunk of work before any code was written. This existed because the product spec was intentionally high-level, and I wanted a step to bridge the gap between user stories and testable implementation. The generator proposed what it would build and how success would be verified, and the evaluator reviewed that proposal to make sure the generator was building the right thing. The two iterated until they agreed.

通信通过文件处理：一个 Agent 写入一个文件，另一个 Agent 读取它，并在该文件内回复，或用一个新文件回复，再由前一个 Agent 读取。然后生成器按照约定的合同进行构建，再把工作交给 QA。这让工作忠实于规格，同时避免过早过度指定实现。

> Communication was handled via files: one agent would write a file, another agent would read it and respond either within that file or with a new file that the previous agent would read in turn. The generator then built against the agreed-upon contract before handing the work off to QA. This kept the work faithful to the spec without over-specifying implementation too early.

### 运行 Harness

> Running the harness

对于这个 Harness 的第一版，我使用了 Claude Opus 4.5，把用户 Prompt 分别跑在完整 Harness 和单 Agent 系统上以作比较。我使用 Opus 4.5，因为在我开始这些实验时，这是我们最好的编程模型。

> For the first version of this harness, I used Claude Opus 4.5, running user prompts against both the full harness and a single-agent system for comparison. I used Opus 4.5 since this was our best coding model when I began these experiments.

我写了如下 Prompt 来生成一个复古电子游戏制作器：

> I wrote the following prompt to generate a retro video game maker:

> *创建一个 2D 复古游戏制作器，功能包括关卡编辑器、精灵编辑器、实体行为，以及可游玩的测试模式。*

> *Create a 2D retro game maker with features including a level editor, sprite editor, entity behaviors, and a playable test mode.*

下表显示了 Harness 类型、运行时长和总成本。

> The table below shows the harness type, length it ran for, and the total cost.

| **Harness** | **时长** | **成本** |
| --- | --- | --- |
| 单独运行 | 20 min | $9 |
| 完整 Harness | 6 hr | $200 |

> | **Harness** | **Duration** | **Cost** |
> | --- | --- | --- |
> | Solo | 20 min | $9 |
> | Full harness | 6 hr | $200 |

该 Harness 的成本高出 20x 以上，但输出质量的差异立刻就能看出来。

> The harness was over 20x more expensive, but the difference in output quality was immediately apparent.

我预期会有这样一个界面：我可以构建一个关卡及其组成部分（精灵、实体、图块布局），然后按下播放，真正去玩这个关卡。我先打开了单独运行的输出，最初的应用看起来符合这些预期。

> I was expecting an interface where I could construct a level and its component parts (sprites, entities, tile layout) then hit play to actually play the level. I started by opening the solo run’s output, and the initial application seemed in line with those expectations.

然而，当我一路点下去时，问题开始显现。布局浪费空间，固定高度的面板让视口的大部分都空着。工作流很死板。试图填充关卡时，系统提示我先创建精灵和实体，但 UI 里没有任何东西引导我按这个顺序操作。更关键的是，实际游戏是坏的。我的实体出现在屏幕上，但没有任何东西响应输入。深入代码后发现，实体定义与游戏运行时之间的接线是断的，而且表面上完全看不出断在哪里。

> As I clicked through, however, issues started to emerge. The layout wasted space, with fixed-height panels leaving most of the viewport empty. The workflow was rigid. Trying to populate a level prompted me to create sprites and entities first, but nothing in the UI guided me toward that sequence. More to the point, the actual game was broken. My entities appeared on screen but nothing responded to input. Digging into the code revealed that the wiring between entity definitions and the game runtime was broken, with no surface indication of where.

#### 打开画面

> Opening screen

![Opening screen](https://assets.claude.com/b9c44b2792676cbfe2a4880c04b3a66f129560bc.png)

打开由单独 Harness 创建的应用时的初始画面。

> Initial screen when opening the app created by the solo harness.

#### 精灵编辑器

> Sprite editor

![Sprite editor](https://assets.claude.com/24472c85629a6c82a092f25def4a659042be1f7c.png)

在单独 Harness 制作的精灵编辑器中创建精灵

> Creating a sprite in the sprite editor made by the solo harness

#### 游戏试玩

> Game play

![Game play](https://assets.claude.com/79217dbfce3f31172eb7fd4deee5449023c9b2ac.png)

尝试游玩我创建的关卡但未成功

> Trying unsuccessfully to play the level I created

评估完单独运行之后，我把注意力转向了 Harness 运行。这次运行从同一句 Prompt 出发，但规划器步骤把那段 Prompt 扩展成了一份包含 16 个功能、分布在十个冲刺中的规格。它远远超出了单独运行所尝试的范围。除了核心编辑器和游玩模式之外，规格还要求精灵动画系统、行为模板、音效与音乐、AI 辅助的精灵生成器和关卡设计师，以及带可分享链接的游戏导出。我让规划器可以访问我们的[前端设计 Skill](https://github.com/anthropics/claude-code/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md)，它阅读并使用了该 Skill，作为规格的一部分为应用创建了一套视觉设计语言。每个冲刺中，生成器和评估器都会协商一份合同，定义该冲刺的具体实现细节，以及用来验证完成情况的可测试行为。

> After evaluating the solo run, I turned my attention to the harness run. This run started from the same one-sentence prompt, but the planner step expanded that prompt into a 16-feature spec spread across ten sprints. It went well beyond what the solo run attempted. In addition to the core editors and play mode, the spec called for a sprite animation system, behavior templates, sound effects and music, an AI-assisted sprite generator and level designer, and game export with shareable links. I gave the planner access to our [frontend design skill](https://github.com/anthropics/claude-code/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md), which it read and used to create a visual design language for the app as part of the spec. For each sprint, the generator and evaluator negotiated a contract defining the specific implementation details for the sprint, and the testable behaviors that would be tested to verify completion.

这个应用立刻显得比单独运行更精致、更顺滑。画布用满了整个视口，面板尺寸合理，界面有一致的视觉识别，并跟随规格中的设计方向。单独运行中我看到的一些笨拙之处确实还在——工作流仍然没有说清楚，你应该先构建精灵和实体，再去填充关卡，我只能靠四处点点才弄明白。这看起来更像是基础模型在产品直觉上的缺口，而不是 Harness 原本要解决的问题，不过它也提示了一个位置：在 Harness 内部做有针对性的迭代，或许能进一步提升输出质量。

> The app immediately showed more polish and smoothness than the solo run. The canvas used the full viewport, the panels were sized sensibly, and the interface had a consistent visual identity that tracked the design direction from the spec. Some of the clunkiness I'd seen in the solo run did remain—the workflow still didn't make it clear that you should build sprites and entities before trying to populate a level, and I had to figure that out by poking around. This read as a gap in the base model’s product intuition rather than something the harness was designed to address, though it did suggest a place where targeted iteration inside the harness could help to further improve output quality.

在逐个使用编辑器的过程中，这次新运行相对单独运行的优势变得更明显。精灵编辑器更丰富、功能更完整，工具面板更干净，取色器更好用，缩放控件也更好操作。

> Working through the editors, the new run's advantages over solo became more apparent. The sprite editor was richer and more fully featured, with cleaner tool palettes, a better color picker, and more usable zoom controls.

因为我曾要求规划器把 AI 功能编织进它的规格，这个应用还带有内置的 Claude 集成，让我可以通过提示生成游戏的不同部分。这显著加快了工作流。

> Because I'd asked the planner to weave AI features into its specs, the app also came with a built-in Claude integration that let me generate different parts of the game through prompting. This significantly sped up the workflow.

#### 打开画面

> Opening screen

![Opening screen](https://assets.claude.com/a8bef95425966495629095a5cb38bde4a8b13558.png)

初始画面：在用完整 Harness 构建的应用中创建新游戏

> Initial screen: Creating a new game, in the app built with the full harness

#### 精灵编辑器

> Sprite editor

![Sprite editor](https://assets.claude.com/c05aa3ef8daaf0ef3d0dba66d6480ab753e9cbaa.png)

精灵编辑器感觉更干净、更好用

> The sprite editor felt cleaner and easier to use

#### AI 游戏设计

> AI game design

![AI game design](https://assets.claude.com/287b35f4683ecb77ac6a8d66bf2b3ed5956d1db9.png)

使用内置 AI 功能生成关卡

> Using the built in AI feature to generate the level

#### AI 游戏设计

> AI game design

![AI game design](https://assets.claude.com/8596eab2b4a06124df41ad6b2f7ff4ff9d9f105f.png)

使用内置 AI 功能生成关卡

> Using the built in AI feature to generate the level

#### 游戏试玩

> Game play

![Game play](https://assets.claude.com/d32b1f83cdd48297ee1790ef1fe190607263845e.png)

游玩我生成的游戏

> Playing the game I generated

最大的差异在游玩模式。我确实能够移动我的实体并玩游戏。物理效果有一些毛边——我的角色跳上一个平台，结果却和平台重叠在一起，直觉上感觉不对——但核心功能是能用的，而单独运行并没有做到这一点。稍微走动一会儿之后，我确实碰到了 AI 关卡构建上的一些限制。有一面大墙我跳不过去，于是卡住了。这表明还有一些常识性改进和边缘情况，Harness 可以处理，从而进一步打磨这个应用。

> The biggest difference was in play mode. I was actually able to move my entity and play the game. The physics had some rough edges—my character jumped onto a platform but ended up overlapping with it, which felt intuitively wrong—but the core thing worked, which the solo run did not manage. After moving around a bit, I did hit some limitations with the AI’s game level construction. There was a large wall that I wasn’t able to jump past, so I was stuck. This suggested there were some common sense improvements and edge cases that the harness could handle to further refine the app.

通读日志后可以清楚看到，评估器让实现与规格保持一致。每个冲刺，它都会走一遍冲刺合同中的测试标准，并通过 Playwright 实际操作正在运行的应用，对任何偏离预期行为的地方提交缺陷。这些合同很细——仅第 3 个冲刺就有 27 条覆盖关卡编辑器的标准——而且评估器的发现足够具体，无需额外调查就能据此行动。下表展示了我们的评估器识别出的若干问题示例：

> Reading through the logs, it was clear that the evaluator kept the implementation in line with the spec. Each sprint, it walked through the sprint contract's test criteria and exercised the running application through Playwright, filing bugs against anything that diverged from expected behavior. The contracts were granular—Sprint 3 alone had 27 criteria covering the level editor—and the evaluator's findings were specific enough to act on without extra investigation. The table below shows several examples of issues our evaluator identified:

| **合同标准** | **评估器发现** |
| --- | --- |
| 矩形填充工具允许通过点击拖拽，用所选图块填充一个矩形区域 | **失败** — 工具只在拖拽起点/终点放置图块，而没有填充该区域。`fillRectangle` 函数存在，但在 mouseUp 时没有被正确触发。 |
| 用户可以选择并删除已放置的实体出生点 | **失败** — `LevelEditor.tsx:892` 处的 Delete 键处理函数要求同时设置 `selection` 和 `selectedEntityId`，但点击实体只会设置 `selectedEntityId`。条件应为 `selection \|\| (selectedEntityId && activeLayer === 'entity')`。 |
| 用户可以通过 API 重新排序动画帧 | **失败** — `PUT /frames/reorder` 路由定义在 `/{frame_id}` 路由之后。FastAPI 把 'r`eorder`' 匹配成 frame_id 整数，并返回 422："unable to parse string as an integer." |

> | **Contract criterion** | **Evaluator finding** |
> | --- | --- |
> | Rectangle fill tool allows click-drag to fill a rectangular area with selected tile | **FAIL** — Tool only places tiles at drag start/end points instead of filling the region. `fillRectangle` function exists but isn't triggered properly on mouseUp. |
> | User can select and delete placed entity spawn points | **FAIL** — Delete key handler at `LevelEditor.tsx:892` requires both `selection` and `selectedEntityId` to be set, but clicking an entity only sets `selectedEntityId`. Condition should be `selection \|\| (selectedEntityId && activeLayer === 'entity')`. |
> | User can reorder animation frames via API | **FAIL** — `PUT /frames/reorder` route defined after `/{frame_id}` routes. FastAPI matches 'r`eorder`' as a frame_id integer and returns 422: "unable to parse string as an integer." |

要让评估器达到这种表现水平，需要下功夫。开箱即用时，Claude 是一个糟糕的 QA Agent。在早期运行中，我看着它识别出正当的问题，然后说服自己这些问题没什么大不了，并照样批准了工作。它也倾向于做表面测试，而不是探查边缘情况，因此更细微的缺陷常常漏过去。调优循环是：阅读评估器的日志，找出它的判断与我不一致的例子，并更新 QA 的 Prompt 来解决这些问题。经过若干轮这样的开发循环，评估器才以一种我觉得合理的方式打分。即便如此，Harness 的输出仍显示出模型 QA 能力的局限：小的布局问题、某些地方感觉不直观的交互，以及评估器没有彻底操作到的、嵌套更深的功能中尚未发现的缺陷。显然，进一步调优还能挖出更多验证空间。但与单独运行相比——那里应用的核心功能根本不能用——提升是显而易见的。

> Getting the evaluator to perform at this level took work. Out of the box, Claude is a poor QA agent. In early runs, I watched it identify legitimate issues, then talk itself into deciding they weren't a big deal and approve the work anyway. It also tended to test superficially, rather than probing edge cases, so more subtle bugs often slipped through. The tuning loop was to read the evaluator's logs, find examples where its judgment diverged from mine, and update the QAs prompt to solve for those issues. It took several rounds of this development loop before the evaluator was grading in a way that I found reasonable. Even then, the harness output showed the limits of the model’s QAing capabilities: small layout issues, interactions that felt unintuitive in places, and undiscovered bugs in more deeply nested features that the evaluator hadn't exercised thoroughly. There was clearly more verification headroom to capture with further tuning. But compared to the solo run, where the central feature of the application simply didn't work, the lift was obvious.

### 迭代 Harness

> Iterating on the harness

第一组 Harness 结果令人鼓舞，但它也臃肿、缓慢且昂贵。合乎逻辑的下一步，是在不降低性能的前提下寻找简化 Harness 的方法。这既是常识，也部分来自一条更普遍的原则：Harness 中的每个组件都固化了关于模型无法独自完成什么的假设，而这些假设值得做压力测试，既因为它们可能是错的，也因为随着模型进步，它们会很快过时。我们的博文[构建有效的 Agent](https://www.anthropic.com/research/building-effective-agents)把底层想法表述为「找到尽可能简单的方案，只在必要时增加复杂度」，而对任何维护 Agent Harness 的人来说，这一模式都会反复出现。

> The first set of harness results was encouraging, but it was also bulky, slow, and expensive. The logical next step was to find ways to simplify the harness without degrading its performance. This was partly common sense and partly a function of a more general principle: every component in a harness encodes an assumption about what the model can't do on its own, and those assumptions are worth stress testing, both because they may be incorrect, and because they can quickly go stale as models improve. Our blog post [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) frames the underlying idea as "find the simplest solution possible, and only increase complexity when needed," and it's a pattern that shows up consistently for anyone maintaining an agent harness.

在第一次尝试简化时，我大幅削减了 Harness，并试了几个有创意的新想法，但没能复现原来的表现。也很难判断 Harness 设计中哪些部分真正起支撑作用，以及以何种方式起作用。基于那次经验，我转向了更有条理的做法：一次去掉一个组件，并审视它对最终结果的影响。

> In my first attempt to simplify, I cut the harness back radically and tried a few creative new ideas, but I wasn't able to replicate the performance of the original. It also became difficult to tell which pieces of the harness design were actually load-bearing, and in what ways. Based on that experience, I moved to a more methodical approach, removing one component at a time and reviewing what impact it had on the final result.

在我经历这些迭代循环的同时，我们也发布了 Opus 4.6，这进一步推动我去降低 Harness 的复杂度。有充分理由预期 4.6 会比 4.5 需要更少的脚手架。来自我们的[发布博文：](https://www.anthropic.com/news/claude-opus-4-6)「[Opus 4.6] 规划得更仔细，能把 Agent 任务维持得更久，能在更大的代码库中更可靠地运作，并且有更好的代码审查和调试能力来发现自己的错误。」它在长上下文检索上也有显著提升。这些都是当初构建该 Harness 所要补充的能力。

> As I was going through these iteration cycles, we also released Opus 4.6, which provided further motivation to reduce harness complexity. There was good reason to expect 4.6 would need less scaffolding than 4.5 did. From our [launch blog:](https://www.anthropic.com/news/claude-opus-4-6) "[Opus 4.6] plans more carefully, sustains agentic tasks for longer, can operate more reliably in larger codebases, and has better code review and debugging skills to catch its own mistakes." It also improved substantially on long-context retrieval. These were all capabilities the harness had been built to supplement.

### 去掉冲刺结构

> Removing the sprint construct

我先完全去掉了冲刺结构。冲刺结构曾帮助把工作拆成块，让模型能够连贯地工作。鉴于 Opus 4.6 的改进，有充分理由相信，模型可以原生地完成这项工作，而不需要这种拆分。

> I started by removing the sprint construct entirely. The sprint structure had helped to decompose work into chunks for the model to work coherently. Given the improvements in Opus 4.6, there was good reason to believe that the model could natively handle the job without this sort of decomposition.

我保留了规划器和评估器，因为它们各自仍在带来明显价值。没有规划器时，生成器会把范围定得过小：拿到原始 Prompt 后，它会在没有先写规格的情况下开始构建，最终做出的应用功能不如规划器所做的丰富。

> I kept both the planner and evaluator, as each continued to add obvious value. Without the planner, the generator under-scoped: given the raw prompt, it would start building without first speccing its work, and end up creating a less feature-rich application than the planner did.

去掉冲刺结构之后，我把评估器改到运行结束时做一次评分，而不是按冲刺打分。由于模型能力强了很多，这改变了评估器在某些运行中的支撑作用，其有用程度取决于任务相对于模型独自可靠完成能力的位置。在 4.5 上，这条边界很近：我们的构建处在生成器单独也能做好的边缘，评估器在整个构建过程中抓住了有意义的问题。在 4.6 上，模型的原始能力提高了，因此边界向外移动。过去需要评估器检查才能被连贯实现的任务，现在常常落在生成器独自就能处理好的范围内；对落在这条边界之内的任务，评估器变成了不必要的开销。但对构建中仍处于生成器能力边缘的部分，评估器继续带来了实实在在的提升。

> With the sprint construct removed, I moved the evaluator to a single pass at the end of the run rather than grading per sprint. Since the model was much more capable, it changed how load-bearing the evaluator was for certain runs, with its usefulness depending on where the task sat relative to what the model could do reliably on its own. On 4.5, that boundary was close: our builds were at the edge of what the generator could do well solo, and the evaluator caught meaningful issues across the build. On 4.6, the model's raw capability increased, so the boundary moved outward. Tasks that used to need the evaluator's check to be implemented coherently were now often within what the generator handled well on its own, and for tasks within that boundary, the evaluator became unnecessary overhead. But for the parts of the build that were still at the edge of the generator’s capabilities, the evaluator continued to give real lift.

实际含义是，评估器并不是一个固定的要或不要的决定。当任务超出当前模型独自可靠完成的范围时，它就值得付出成本。

> The practical implication is that the evaluator is not a fixed yes-or-no decision. It is worth the cost when the task sits beyond what the current model does reliably solo.

在结构简化的同时，我也增加了提示，以改进 Harness 把 AI 功能构建进每个应用的方式，具体来说是让生成器构建一个合格的 Agent，能够通过工具驱动应用自身的功能。这确实需要反复迭代，因为相关知识足够新，Claude 的训练数据对它覆盖得很薄。但经过足够的调优，生成器已经能正确地构建 Agent。

> Alongside the structural simplification, I also added prompting to improve how the harness built AI features into each app, specifically getting the generator to build a proper agent that could drive the app's own functionality through tools. That took real iteration, since the relevant knowledge is recent enough that Claude's training data covers it thinly. But with enough tuning, the generator was building agents correctly.

### 更新后 Harness 的结果

> Results from the updated harness

为了检验更新后的 Harness，我用如下 Prompt 生成一个数字音频工作站（DAW），也就是用于作曲、录音和混音的音乐制作程序：

> To put the updated harness to the test, I used the following prompt to generate a Digital Audio Workstation (DAW), a music production program for composing, recording, and mixing songs:

> *使用 Web Audio API 在浏览器中构建一个功能完整的 DAW。*

> *Build a fully featured DAW in the browser using the Web Audio API.*

这次运行仍然漫长且昂贵，大约 4 小时，Token 成本为 $124。

> The run was still lengthy and expensive, at about 4 hours and $124 in token costs.

大部分时间花在构建器上，它在没有 Opus 4.5 所需的冲刺拆分的情况下，连贯地运行了两个多小时。

> Most of the time went to the builder, which ran coherently for over two hours without the sprint decomposition that Opus 4.5 had needed.

| **Agent &amp; 阶段** | **时长** | **成本** |
| --- | --- | --- |
| 规划器 | 4.7 min | $0.46 |
| 构建（第 1 轮） | 2 hr 7 min | $71.08 |
| QA（第 1 轮） | 8.8 min | $3.24 |
| 构建（第 2 轮） | 1 hr 2 min | $36.89 |
| QA（第 2 轮） | 6.8 min | $3.09 |
| 构建（第 3 轮） | 10.9 min | $5.88 |
| QA（第 3 轮） | 9.6 min | $4.06 |
| **V2 Harness 合计** | **3 hr 50 min** | **$124.70** |

> | **Agent &amp; Phase** | **Duration** | **Cost** |
> | --- | --- | --- |
> | Planner | 4.7 min | $0.46 |
> | Build (Round 1) | 2 hr 7 min | $71.08 |
> | QA (Round 1) | 8.8 min | $3.24 |
> | Build (Round 2) | 1 hr 2 min | $36.89 |
> | QA (Round 2) | 6.8 min | $3.09 |
> | Build (Round 3) | 10.9 min | $5.88 |
> | QA (Round 3) | 9.6 min | $4.06 |
> | **Total V2 Harness** | **3 hr 50 min** | **$124.70** |

与此前的 Harness 一样，规划器把那一行 Prompt 扩展成了完整规格。从日志中我可以看到，生成器模型在规划应用和 Agent 设计、把 Agent 接好，以及在交给 QA 之前进行测试方面，都做得不错。

> As with the previous harness, the planner expanded the one-line prompt into a full spec. From the logs, I could see the generator model did a good job planning the app and the agent design, wiring the agent up, and testing it before handing off to QA.

话虽如此，QA Agent 仍然抓住了真实的缺口。在第一轮反馈中，它指出：

> That being said, the QA agent still caught real gaps. In its first-round feedback, it noted:

> 这是一个很强的应用，设计还原度出色，AI Agent 扎实，后端也不错。主要失败点是功能完整性——虽然应用看起来令人印象深刻，AI 集成也运作良好，但若干核心 DAW 功能只是展示、没有交互深度：片段无法在时间线上拖拽/移动，没有乐器 UI 面板（合成器旋钮、鼓垫），也没有可视化效果编辑器（EQ 曲线、压缩器电平表）。这些不是边缘情况——它们是让 DAW 可用的核心交互，而且规格明确要求了它们。

> This is a strong app with excellent design fidelity, solid AI agent, and good backend. The main failure point is Feature Completeness — while the app looks impressive and the AI integration works well, several core DAW features are display-only without interactive depth: clips can't be dragged/moved on the timeline, there are no instrument UI panels (synth knobs, drum pads), and no visual effect editors (EQ curves, compressor meters). These aren't edge cases — they're the core interactions that make a DAW usable, and the spec explicitly calls for them.

在第二轮反馈中，它再次抓住了若干功能缺口：

> In its second round feedback, it again caught several functionality gaps:

> 仍待解决的缺口：
> - 音频录制仍只是桩实现（按钮能切换，但没有麦克风采集）
> - 通过边缘拖拽调整片段大小以及片段分割尚未实现
> - 效果可视化是数值滑块，而不是图形化的（没有 EQ 曲线）

> Remaining gaps:
> - Audio recording is still stub-only (button toggles but no mic capture)
> - Clip resize by edge drag and clip split not implemented
> - Effect visualizations are numeric sliders, not graphical (no EQ curve)

生成器在无人看管时仍容易漏掉细节或把功能做成桩实现，而 QA 在抓住这些最后一公里问题、交给生成器去修方面，仍然增加了价值。

> The generator was still liable to miss details or stub features when left to its own devices, and the QA still added value in catching those last mile issues for the generator to fix.

根据这段 Prompt，我预期会有这样一个程序：我可以创建旋律、和声和鼓点模式，把它们编成一首歌，并在过程中得到集成 Agent 的帮助。下面的视频展示了结果。

> Based on the prompt, I was expecting a program where I could create melodies, harmonies, and drum patterns, arrange them into a song, and get help from an integrated agent along the way. The video below shows the result.

[视频](https://assets.claude.com/555910f9adb3938734940224e7a6f4c7cbbbd8f2.mp4)

这个应用离专业音乐制作程序还很远，Agent 的歌曲创作能力显然还有很大改进空间。此外，Claude 实际上听不见，这使得 QA 反馈循环在音乐品味方面效果较差。

> The app is far from a professional music production program, and the agent's song composition skills could clearly use a lot of work. Additionally, Claude can’t actually hear, which made the QA feedback loop less effective with respect to musical taste.

但最终应用具备了一个可用音乐制作程序的全部核心部件：可工作的编曲视图、混音台和走带控制，都在浏览器中运行。除此之外，我还能完全通过提示拼出一段短歌曲片段：Agent 设定了速度和调性，铺了一条旋律，做了一条鼓轨，调整了混音台电平，并加上了混响。歌曲创作的核心原语已经具备，Agent 也能自主驱动它们，用工具从头到尾做出一个简单的作品。你可以说它还谈不上音准完美——但它正在接近。

> But the final app had all the core pieces of a functional music production program: a working arrangement view, mixer, and transport running in the browser. Beyond that, I was able to put together a short song snippet entirely through prompting: the agent set the tempo and key, laid down a melody, built a drum track, adjusted mixer levels, and added reverb. The core primitives for song composition were present, and the agent could drive them autonomously, using tools to create a simple production from end to end. You might say it’s not pitch-perfect yet—but it’s getting there.

## 接下来做什么

> What comes next

随着模型持续进步，我们可以大致预期它们能够工作更久，并处理更复杂的任务。在某些情况下，这意味着围绕模型的脚手架会随时间变得不那么重要，开发者可以等待下一个模型，看着某些问题自行解决。另一方面，模型变得越好，就越有空间去开发能够完成复杂任务的 Harness，超出模型在基线上所能做到的范围。

> As models continue to improve, we can roughly expect them to be capable of working for longer, and on more complex tasks. In some cases, that will mean the scaffold surrounding the model matters less over time, and developers can wait for the next model and see certain problems solve themselves. On the other hand, the better the models get, the more space there is to develop harnesses that can achieve complex tasks beyond what the model can do at baseline.

带着这一点，这项工作有几条经验值得继续带下去。始终值得去做的是：对你正在用来构建的模型做实验，阅读它在真实问题上的轨迹，并调优其表现以达到你想要的最终结果。在处理更复杂的任务时，有时可以通过拆解任务、并把专门的 Agent 应用到问题的各个方面来获得提升空间。而当新模型到来时，通常值得重新审视 Harness，去掉那些对性能不再起支撑作用的部分，并加入新的部分，以实现此前可能无法达到的更强能力。

> With this in mind, there are a few lessons from this work worth carrying forward. It is always good practice to experiment with the model you're building against, read its traces on realistic problems, and tune its performance to achieve your desired outcomes. When working on more complex tasks, there is sometimes headroom from decomposing the task and applying specialized agents to each aspect of the problem. And when a new model lands, it is generally good practice to re-examine a harness, stripping away pieces that are no longer load-bearing to performance and adding new pieces to achieve greater capability that may not have been possible before.

从这项工作出发，我的信念是：有趣的 Harness 组合空间并不会随着模型进步而缩小。相反，它会移动，而对 AI 工程师来说，有趣的工作就是不断寻找下一个新颖的组合。

> From this work, my conviction is that the space of interesting harness combinations doesn't shrink as models improve. Instead, it moves, and the interesting work for AI engineers is to keep finding the next novel combination.

## 附录

> Appendix

规划器 Agent 生成的示例计划。

> Example plan generated by planner agent.

```
RetroForge - 2D Retro Game Maker

Overview
RetroForge is a web-based creative studio for designing and building 2D retro-style video games. It combines the nostalgic charm of classic 8-bit and 16-bit game aesthetics with modern, intuitive editing tools—enabling anyone from hobbyist creators to indie developers to bring their game ideas to life without writing traditional code.

The platform provides four integrated creative modules: a tile-based Level Editor for designing game worlds, a pixel-art Sprite Editor for crafting visual assets, a visual Entity Behavior system for defining game logic, and an instant Playable Test Mode for real-time gameplay testing. By weaving AI assistance throughout (powered by Claude), RetroForge accelerates the creative process—helping users generate sprites, design levels, and configure behaviors through natural language interaction.

RetroForge targets creators who love retro gaming aesthetics but want modern conveniences. Whether recreating the platformers, RPGs, or action games of their childhood, or inventing entirely new experiences within retro constraints, users can prototype rapidly, iterate visually, and share their creations with others.

Features
1. Project Dashboard & Management
The Project Dashboard is the home base for all creative work in RetroForge. Users need a clear, organized way to manage their game projects—creating new ones, returning to works-in-progress, and understanding what each project contains at a glance.

User Stories: As a user, I want to:

- Create a new game project with a name and description, so that I can begin designing my game
- See all my existing projects displayed as visual cards showing the project name, last modified date, and a thumbnail preview, so that I can quickly find and continue my work
- Open any project to enter the full game editor workspace, so that I can work on my game
- Delete projects I no longer need, with a confirmation dialog to prevent accidents, so that I can keep my workspace organized
- Duplicate an existing project as a starting point for a new game, so that I can reuse my previous work

Project Data Model: Each project contains:

Project metadata (name, description, created/modified timestamps)
Canvas settings (resolution: e.g., 256x224, 320x240, or 160x144)
Tile size configuration (8x8, 16x16, or 32x32 pixels)
Color palette selection 
All associated sprites, tilesets, levels, and entity definitions

...
```

## 致谢

> Acknowledgments

特别感谢 Mike Krieger、Michael Agaby、Justin Young、Jeremy Hadfield、David Hershey、Julius Tarng、Xiaoyi Zhang、Barry Zhang、Orowa Sidker、Michael Tingley、Ibrahim Madha、Martina Long 和 Canyon Robbins 对这项工作的贡献。

> Special thanks to Mike Krieger, Michael Agaby, Justin Young, Jeremy Hadfield, David Hershey, Julius Tarng, Xiaoyi Zhang, Barry Zhang, Orowa Sidker, Michael Tingley, Ibrahim Madha, Martina Long, and Canyon Robbins for their contributions to this work.

也感谢 Jake Eaton、Alyssa Leonard 和 Stef Sequeira 帮助打磨这篇文章。

> Thanks also to Jake Eaton, Alyssa Leonard, and Stef Sequeira for their help shaping the post.
