# 设计能抵御 AI 的技术评测

> Designing AI-resistant technical evaluations

Anthropic Engineering · 2026-01-21 · [英文原文](https://www.anthropic.com/research/AI-resistant-technical-evaluations) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*本文由 Tristan Hume 撰写，他是 Anthropic 性能优化团队的负责人。Tristan 设计——并重新设计——了这项 take-home 测试，帮助 Anthropic 招聘了数十名性能工程师。*

> *Written by Tristan Hume, a lead on Anthropic's performance optimization team. Tristan designed—and redesigned—the take-home test that's helped Anthropic hire dozens of performance engineers.*

随着 AI 能力提升，评估技术候选人变得更加困难。今天还能很好地区分人类技能水平的 take-home，明天可能被模型轻易解出——从而失去评测价值。

> Evaluating technical candidates becomes harder as AI capabilities improve. A take-home that distinguishes well between human skill levels today may be trivially solved by models tomorrow—rendering it useless for evaluation.

自 2024 年初以来，我们的性能工程团队一直使用一项 take-home 测试，要求候选人为一台模拟加速器优化代码。已有超过 1,000 名候选人完成了这项测试，其中数十人如今在这里工作，包括那些把我们的 Trainium 集群部署上线、并交付了自 Claude 3 Opus 以来每一个模型的工程师。

> Since early 2024, our performance engineering team has used a take-home test where candidates optimize code for a simulated accelerator. Over 1,000 candidates have completed it, and dozens now work here, including engineers who brought up our Trainium cluster and shipped every model since Claude 3 Opus.

但每一个新的 Claude 模型都迫使我们重新设计这项测试。在相同的时间限制下，Claude Opus 4 的表现超过了大多数人类申请者。这仍然让我们能够区分出最强的候选人——但随后 Claude Opus 4.5 连这些人也追平了。在不限时的情况下，人类仍然可以超过模型，但在 take-home 测试的约束下，我们已经无法区分顶尖候选人的产出与我们最强模型的产出。

> But each new Claude model has forced us to redesign the test. When given the same time limit, Claude Opus 4 outperformed most human applicants. That still allowed us to distinguish the strongest candidates—but then Claude Opus 4.5 matched even those. Humans can still outperform models when given unlimited time, but under the constraints of the take-home test, we no longer had a way to distinguish between the output of our top candidates and our most capable model.

为了确保这项测试仍然具有区分信号，我已经迭代了三个版本的 take-home。每一次，我都对什么能让评测对 AI 辅助保持稳健、什么不能，有了新的认识。

> I've now iterated through three versions of our take-home in an attempt to ensure it still carries signal. Each time, I’ve learned something new about what makes evaluations robust to AI assistance and what doesn't.

本文介绍最初的 take-home 设计、每一个 Claude 模型如何将其攻破，以及为了让测试始终领先于我们最强模型的能力，我不得不采取的日益不同寻常的做法。虽然我们所做的工作随着模型一起演进，我们仍然需要更多优秀的工程师——只是需要越来越有创造性的方式来找到他们。

> This post describes the original take-home design, how each Claude model defeated it, and the increasingly unusual approaches I've had to take to ensure our test stays ahead of our top model’s capabilities. While the work we do has evolved alongside our models, we still need more strong engineers—just increasingly creative ways to find them.

为此，我们把最初的 take-home 作为公开挑战发布，因为在不限时的情况下，人类的最佳表现仍然超过 Claude 所能达到的水平。如果你能胜过 Opus 4.5，我们很乐意听到你的消息——详情见本文末尾。

> To that end, we're releasing the original take-home as an open challenge, since with unlimited time the best human performance still exceeds what Claude can achieve. If you can best Opus 4.5, we’d love to hear from you—details are at the bottom of this post.

## 这项 take-home 的起源

> The origin of the take-home

2023 年 11 月，我们正准备训练并发布 Claude Opus 3。我们已经获得了新的 TPU 和 GPU 集群，大型 Trainium 集群即将到位，并且在加速器上的投入远超以往，但我们没有足够的性能工程师来支撑新的规模。我[在 Twitter 上发帖](https://x.com/trishume/status/1730386529997238605?s=20)，请大家给我们发邮件，结果涌入的有希望的候选人超出了我们标准面试流程所能评估的数量；这一流程会消耗员工和候选人大量时间。

> In November 2023, we were preparing to train and launch Claude Opus 3. We’d secured new TPU and GPU clusters, our large Trainium cluster was coming, and we were spending considerably more than we had in the past on accelerators, but we didn't have enough performance engineers for our new scale. I [posted on Twitter](https://x.com/trishume/status/1730386529997238605?s=20) asking people to email us, which brought in more promising candidates than we could evaluate through our standard interview pipeline, a process that consumes significant time for staff and candidates

我们需要一种更高效地评估候选人的方式。于是，我花了两周时间设计一项 take-home 测试，希望它能充分体现这一岗位的要求，并识别出最有能力的申请者。

> We needed a way to evaluate candidates more efficiently. So, I took two weeks to design a take-home test that could adequately capture the demands of the role and identify the most capable applicants.

### 设计目标

> Design goals

Take-home 名声不佳。它们通常塞满工程师觉得无聊的通用问题，因而很难起到筛选作用。我的目标不同：做出真正有吸引力的东西，让候选人愿意投入，并让我们能够更细致地捕捉他们的技术能力。

> Take-homes have a bad reputation. Usually they’re filled with generic problems which engineers find boring, and which make for poor filters. My goal was different: create something genuinely engaging that would make candidates excited to participate and allow us to capture their technical skills at a high-level of resolution.

在评估性能工程技能方面，这种形式相对现场面试也有优势：

> The format also offers advantages over live interviews for evaluating performance engineering skills:

**更长的时间跨度：** 工程师写代码时很少面对不到一小时的截止期限。4 小时的窗口（后来缩短为 2 小时）更能反映这份工作的实际性质。它仍然短于大多数真实任务，但我们需要在这一点与负担之重之间取得平衡。

> **Longer time horizon:** Engineers rarely face deadlines of less than an hour when coding. A 4-hour window (later reduced to 2 hours) better reflects the actual nature of the job. It's still shorter than most real tasks, but we need to balance that with how onerous it is.

**真实的环境：** 没有人旁观，也不要求边做边讲。候选人在自己的编辑器中工作，不受干扰。

> **Realistic environment:** No one watching or expecting narration. Candidates work in their own editor without distraction.

**用于理解和工具构建的时间：** 性能优化需要理解现有系统，有时还需要构建调试工具。这两点都很难在常规的 50 分钟面试中得到真实评估。

> **Time for comprehension and tooling:** Performance optimization requires understanding existing systems and sometimes building debugging tools. Both are hard to realistically evaluate in a normal 50 minute interview.

**与 AI 辅助兼容：** Anthropic 的[一般候选人指引](https://www.anthropic.com/candidate-ai-guidance)要求候选人在未另行说明时，不借助 AI 完成 take-home。对于这项 take-home，我们明确作了另行说明。

> **Compatibility with AI assistance:** Anthropic's [general candidate guidance](https://www.anthropic.com/candidate-ai-guidance) asks candidates to complete take-homes without AI unless indicated otherwise. For this take-home, we explicitly indicate otherwise.

时间跨度更长的问题更难被 AI 完全解决，因此候选人可以使用 AI 工具（就像他们在工作中会做的那样），同时仍需展示自己的技能。

> Longer-horizon problems are harder for AI to solve completely, so candidates can use AI tools (as they would on the job) while still needing to demonstrate their own skills.

除了这些与形式相关的目标，我在设计这项 take-home 时，也沿用了设计任何面试时都会用的原则：

> Beyond these format-specific goals, I applied the same principles I use when designing any interview to make the take-home:

**代表真实工作：** 问题应当让候选人体验到这份工作实际涉及什么。

> **Representative of real work:** The problem should give candidates a taste of what the job actually involves.

**高信号：** take-home 应避免依赖单一洞见的问题，并确保候选人有许多机会展示全部能力——尽量少把结果交给运气。它还应有较宽的得分分布，并保证足够的深度，即使很强的候选人也无法做完所有内容。

> **High signal:** The take-home should avoid problems that hinge on a single insight and ensure candidates have many chances to show their full abilities — leaving as little as possible to chance. It should also have a wide scoring distribution,and ensure enough depth that even strong candidates don't finish everything.

**不要求特定领域知识：** 基础扎实的人可以在工作中学习具体细节。要求狭窄专长会不必要地限制候选人池。

> **No specific domain knowledge:** People with good fundamentals can learn specifics on the job. Requiring narrow expertise unnecessarily limits the candidate pool.

**有趣：** 快速的开发循环、有深度的有趣问题，以及发挥创造力的空间。

> **Fun:** Fast development loops, interesting problems with depth, and room for creativity.

### 模拟机器

> The simulated machine

我为一种特征类似 TPU 的虚构加速器编写了 Python 模拟器。候选人优化在这台机器上运行的代码，并使用可热重载的 [Perfetto](https://perfetto.dev/) 轨迹，它会显示每一条指令，类似于[我们在 Trainium 上的工具](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/tools/neuron-explorer/overview-device-profiles.html)。

> I built a Python simulator for a fake accelerator with characteristics that resemble TPUs. Candidates optimize code running on this machine, using a hot-reloading [Perfetto](https://perfetto.dev/) trace that shows every instruction, similar to [the tooling we have on Trainium](https://awsdocs-neuron.readthedocs-hosted.com/en/latest/tools/neuron-explorer/overview-device-profiles.html).

这台机器包含一些让加速器优化变得有意思的特性：手动管理的暂存存储器（与 CPU 不同，加速器往往需要显式内存管理）、VLIW（每个周期有多个执行单元并行运行，需要高效地打包指令）、SIMD（每条指令对许多元素做向量运算），以及多核（把工作分配到各个核心）。

> The machine includes features that make accelerator optimization interesting: manually managed scratchpad memory (unlike CPUs, accelerators often require explicit memory management), VLIW (multiple execution units running in parallel each cycle, requiring efficient instruction packing), SIMD (vector operations on many elements per instruction), and multicore (distributing work across cores).

![Perfetto 轨迹界面：模拟加速器上每条指令的执行时间线，包括暂存存储器、各执行单元，以及内核中的 load、运算和 store 操作。](https://assets.claude.com/006a27c5a2d3f669b50879fc66409fe15a8cfd3a.png)

*图 1*

> Figure 1

Perfetto 轨迹界面，展示模拟加速器上每条指令的执行时间线，包括暂存存储器、各执行单元，以及内核中的 load、运算和 store 操作。

> Perfetto trace view showing the execution timeline of every instruction on the simulated accelerator, including scratchpad memory, execution units, and the kernel’s load, arithmetic, and store operations.

任务是并行树遍历，刻意不做成深度学习风格，因为当时大多数性能工程师还没有做过深度学习，具体领域知识可以在工作中学习。这个问题的灵感来自无分支 SIMD 决策树推理——一道经典的机器学习优化挑战，算是向过去致意——此前只有少数候选人接触过。

> The task is a parallel tree traversal, deliberately not deep learning flavored, since most performance engineers hadn't worked on deep learning yet and could learn domain specifics on the job. The problem was inspired by branchless SIMD decision tree inference, a classical ML optimization challenge as a nod to the past, which only a few candidates had encountered before.

候选人从完全串行的实现开始，逐步利用这台机器的并行能力。热身是多核并行，然后候选人选择先做 SIMD 向量化还是 VLIW 指令打包。最初版本还包含一个缺陷，候选人需要先调试，从而考察他们构建工具的能力。

> Candidates start with a fully serial implementation and progressively exploit the machine's parallelism. The warmup is multicore parallelism, then candidates choose whether to tackle SIMD vectorization or VLIW instruction packing. The original version also included a bug that candidates needed to debug first, exercising their ability to build tooling.

## 早期结果

> Early results

最初的 take-home 效果很好。Twitter 那一批里有一个人的得分明显高于其他人。他在 2 月初入职，比我们通过标准流程招到的第一批人晚两周。这项测试被证明具有预测力：他立刻开始优化内核，并找到了一个会阻塞发布的编译器缺陷的变通办法，该缺陷涉及张量索引运算溢出 32 位。

> The initial take-home worked well. One person from the Twitter batch scored substantially higher than everyone else. He started in early February, two weeks after our first hires through the standard pipeline. The test proved predictive: He immediately began optimizing kernels and found a workaround for a launch-blocking compiler bug involving tensor indexing math overflowing 32 bits.

在接下来的一年半里，大约 1,000 名候选人完成了这项 take-home，它帮助我们招到了当前性能工程团队的大部分成员。它对纸面经验有限的候选人尤其有价值：我们几位表现最好的工程师直接来自本科，但他们在 take-home 上展现出足够的能力，让我们能够有信心录用。

> Over the next year and a half, about 1,000 candidates completed the take-home, and it helped us hire most of our current performance engineering team. It proved especially valuable for candidates with limited experience on paper: several of our highest-performing engineers came directly from undergrad but showed enough skill on the take-home for us to hire confidently.

反馈是正面的。许多候选人因为乐在其中，做到超过 4 小时限制。最强的不限时提交包括完整的优化型迷你编译器，以及若干我未曾预料到的巧妙优化。

> Feedback was positive. Many candidates worked past the 4-hour limit because they were enjoying themselves. The strongest unlimited-time submissions included full optimizing mini-compilers and several clever optimizations I hadn't anticipated.

### 随后 Claude Opus 4 将其攻破

> Then Claude Opus 4 defeated it

到 2025 年 5 月，Claude 3.7 Sonnet 已经攀升到这样一个程度：超过 50% 的候选人如果把任务完全交给 Claude Code，反而会做得更好。随后我用预发布版本的 Claude Opus 4 测试了这项 take-home。在 4 小时限制内，它给出的解法比几乎所有人类都更优化。

> By May 2025, Claude 3.7 Sonnet had already crept up to the point where over 50% of candidates would have been better off delegating to Claude Code entirely. I then tested a pre-release version of Claude Opus 4 on the take-home. It came up with a more optimized solution than almost all humans did within the 4-hour limit.

这并不是我第一次有面试被 Claude 模型攻破。我在 2023 年专门设计过一道现场面试题，因为当时我们的题目围绕常见任务，早期 Claude 模型对此有大量知识，因而可以轻易解出。我试图设计一道更依赖解题能力而非知识的题目，仍然基于我在工作中解决过的一个真实（但小众）问题。Claude 3 Opus 攻破了该题的第 1 部分；Claude 3.5 Sonnet 攻破了第 2 部分。我们仍在使用它，因为我们其他的现场题目同样无法抵御 AI。

> This wasn't my first interview defeated by a Claude model. I'd designed a live interview question in 2023 specifically because our questions at the time were based around common tasks that early Claude models had lots of knowledge of and so could solve easily. I tried to design a question that required more problem solving skill than knowledge, still based on a real (but niche) problem I'd solved at work. Claude 3 Opus beat part 1 of that question; Claude 3.5 Sonnet beat part 2. We still use it because our other live questions aren't AI-resistant either.

对这项 take-home 来说，有一个直接的修复办法。这个问题的深度远超任何人能在 4 小时内探索的范围，因此我用 Claude Opus 4 找出它开始吃力的位置。那成为第 2 版的新起点。我写了更干净的起始代码，加入新的机器特性以增加深度，并去掉了多核（Claude 已经解决了它，而且它只会拖慢开发循环，并不增加信号）。

> For the take-home, there was a straightforward fix. The problem had far more depth than anyone could explore in 4 hours, so I used Claude Opus 4 to identify where it started struggling. That became the new starting point for version 2. I wrote cleaner starter code, added new machine features for more depth, and removed multicore (which Claude had already solved, and which only slowed down development loops without adding signal).

我还把时间限制从 4 小时缩短到 2 小时。我最初选择 4 小时，是基于候选人反馈：他们更希望如果卡在某个缺陷或困惑上，不至于一下子沉掉；但排期开销正在给我们的流程造成数周延误。两小时更容易塞进一个周末。

> I also shortened the time limit from 4 hours to 2 hours. I'd originally chosen 4 hours based on candidate feedback preferring less risk of getting sunk if they got stuck for a bit on a bug or confusion, but the scheduling overhead was causing multi-week delays in our pipeline. Two hours is much easier to fit into a weekend.

第 2 版更强调巧妙的优化洞见，而不是调试和代码量。它为我们服务得很好——持续了几个月。

> Version 2 emphasized clever optimization insights over debugging and code volume. It served us well—for several months.

### 随后 Claude Opus 4.5 又将其攻破

> Then Claude Opus 4.5 defeated that

当我测试预发布的 Claude Opus 4.5 检查点时，我看着 Claude Code 在这个问题上工作了 2 小时，逐步改进解法。它解决了最初的瓶颈，实现了所有常见的微优化，并在不到一小时内达到我们的通过门槛。

> When I tested a pre-release Claude Opus 4.5 checkpoint, I watched Claude Code work on the problem for 2 hours, gradually improving its solution. It solved the initial bottlenecks, implemented all the common micro-optimizations, and met our passing threshold in under an hour.

然后它停了下来，确信自己撞上了无法逾越的内存带宽瓶颈。大多数人类也会得出同样的结论。但存在一些巧妙技巧，可以利用问题结构绕过这一瓶颈。当我告诉 Claude 可能达到的周期数时，它思考了一会儿，找到了这个技巧。随后它调试、调优，并实现了进一步的优化。到 2 小时节点，它的得分追平了该时限内人类的最佳表现——而那位人类大量借助了 Claude 4，并加以引导。

> Then it stopped, convinced it had hit an insurmountable memory bandwidth bottleneck. Most humans reach the same conclusion. But there are clever tricks that exploit the problem structure to work around that bottleneck. When I told Claude the cycle count it was possible to achieve, it thought for a while and found the trick. It then debugged, tuned, and implemented further optimizations. By the 2-hour mark, its score matched the best human performance within that time limit—and that human had made heavy use of Claude 4 with steering.

我们在内部的测试时计算 Harness 中做了更严格的试验，确认它既能在 2 小时内超过人类，也能随着时间继续攀升。发布之后，我们甚至以通用方式改进了 Harness，并得到了更高的分数。

> We tried it out in our internal test-time compute harness for more rigor and confirmed it could both beat humans in 2 hours and continue climbing with time. Post-launch we even improved our harness in a generic way and got a higher score.

![折线图：Best Score 随时间变化。纵轴约为 7 到 13。四条曲线分别为 Opus 4.5 (new harness)、Opus 4.5、Sonnet 4.5 和 Opus 4.1，分数随时间上升，Opus 4.5 (new harness) 最终最高。](https://assets.claude.com/378256f8023fc3d48f2992b9ee9884a4658e3ab1.png)

*图 2*

> Figure 2

Best Score 随时间变化。纵轴为 Best Score。四条曲线分别为 Opus 4.5 (new harness)、Opus 4.5、Sonnet 4.5 和 Opus 4.1；分数随时间上升，其中 Opus 4.5 (new harness) 最终最高。

> Best Score over time. The vertical axis is Best Score. The four curves are Opus 4.5 (new harness), Opus 4.5, Sonnet 4.5, and Opus 4.1; scores rise over time, and Opus 4.5 (new harness) finishes highest.

我遇到了问题。我们即将发布一个模型，届时在我们的 take-home 上，最佳策略将是把任务交给 Claude Code。

> I had a problem. We were about to release a model where the best strategy on our take-home would be delegating to Claude Code.

## 权衡可选方案

> Considering the options

一些同事建议禁止 AI 辅助。我不想这么做。除了执行上的困难，我还有一种感觉：既然人在我们的工作中仍然发挥着关键作用，我应当能够想出*某种*办法，让他们在*有 AI 的环境中*脱颖而出——就像他们在工作中会面对的那样。我还不想向[那种看法](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/)让步：人类只在超过几小时的任务上才有优势。

> Some colleagues suggested banning AI assistance. I didn't want to do this. Beyond the enforcement challenges, I had a sense that given people continue to play a vital role in our work, I should be able to figure out *some* way for them to distinguish themselves in a setting *with AI*—like they'd have on the job. I didn't want to give in yet to the [idea](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/) that humans only have an advantage on tasks longer than a few hours.

另一些人建议把门槛提高到「显著超过 Claude Code 单独所能达到的水平」。这里的担忧是 Claude 工作很快。人类通常会把 2 小时中的一半花在阅读和理解问题上，然后才开始优化。试图引导 Claude 的人类很可能会一直落后，只能在事后理解 Claude 做了什么。占优策略可能会变成坐在一旁观看。

> Others suggested raising the bar to "substantially outperform what Claude Code achieves alone." The concern here was that Claude works fast. Humans typically spend half the 2 hours reading and understanding the problem before they start optimizing. A human trying to steer Claude would likely be constantly behind, understanding what Claude did only after the fact. The dominant strategy might become sitting back and watching.

如今，Anthropic 的性能工程师仍然有大量工作要做，但这些工作更像是艰难的调试、系统设计、性能分析、弄清如何验证系统的正确性，以及弄清如何让 Claude 的代码更简单、更优雅。不幸的是，如果没有大量时间或共同上下文，这些事情很难用客观方式测试。设计能够代表这份工作的面试从来都不容易，但现在比以往任何时候都更难。

> Nowadays performance engineers at Anthropic still have lots of work to do, but it looks more like tough debugging, systems design, performance analysis, figuring out how to verify the correctness of our systems, and figuring out how to make Claude's code simpler and more elegant. Unfortunately these things are tough to test in an objective way without a lot of time or common context. It's always been hard to design interviews that represent the job, but now it's harder than ever.

但我也担心，如果我投入去设计新的 take-home，要么 Claude Opus 4.5 也会把它解掉，要么它会变得如此困难，以至于人类不可能在两小时内完成。

> But I also worried if I invested in designing a new take-home, either Claude Opus 4.5 would solve that too, or it would become so challenging that it would be impossible for humans to complete in two hours.

### 尝试 1：换一道优化问题

> Attempt 1: A different optimization problem

我意识到 Claude 可以帮我迅速实现我设计的任何东西，这促使我尝试开发更难的 take-home。我选的问题基于我在 Anthropic 做过的较棘手的内核优化之一：在 2D TPU 寄存器上做高效的数据[转置](https://en.wikipedia.org/wiki/Transpose)，同时避免[存储体冲突](https://feldmann.nyc/blog/smem-microbenchmarks)。我把它提炼成模拟机器上的一个更简单的问题，并让 Claude 在不到一天内实现了这些改动。

> I realized Claude could help me implement whatever I designed quickly, which motivated me to try developing a harder take-home. I chose a problem based on one of the trickier kernel optimizations I'd done at Anthropic: an efficient data [transposition](https://en.wikipedia.org/wiki/Transpose) on 2D TPU registers while avoiding [bank conflicts](https://feldmann.nyc/blog/smem-microbenchmarks). I distilled it into a simpler problem on a simulated machine and had Claude implement the changes in under a day.

Claude Opus 4.5 找到了一个我甚至没有想到的出色优化。通过仔细分析，它意识到可以对整个计算做转置，而不必想办法转置数据，并据此重写了整个程序。

> Claude Opus 4.5 found a great optimization I hadn't even thought of. Through careful analysis, it realized it could transpose the entire computation rather than figuring out how to transpose the data, and it rewrote the whole program accordingly.

在我的真实案例中，这样做行不通，因此我修补了问题，去掉了这条路径。Claude 随后取得了进展，但找不到最高效的解法。看起来我已经有了新问题，接下来只需希望人类候选人能够足够快地做出来。但我仍有一些挥之不去的疑虑，于是用 Claude Code 的「ultrathink」功能、配合更长的思考预算再次核对……结果它解出来了。它甚至知道修复存储体冲突的技巧。

> In my real case, this wouldn't have worked, so I patched the problem to remove that approach. Claude then made progress but couldn't find the most efficient solution. It seemed like I had my new problem, now I just had to hope human candidates could get it fast enough. But I had some nagging doubt, so I double-checked using Claude Code's "ultrathink" feature with longer thinking budgets ... and it solved it. It even knew the tricks for fixing bank conflicts.

事后看来，这并不是该尝试的正确问题。许多平台上的工程师都曾为数据转置和存储体冲突头疼，因此 Claude 有大量训练数据可资借鉴。我是从第一性原理找到解法的，而 Claude 可以动用更大的经验工具箱。

> In hindsight, this wasn't the right problem to try. Engineers across many platforms have struggled with data transposition and bank conflicts, so Claude has substantial training data to draw on. While I'd found my solution from first principles, Claude could draw on a larger toolbox of experience.

### 尝试 2：走向更奇特

> Attempt 2: Going weirder

我需要一个人类推理能够胜过 Claude 更大经验库的问题：足够偏离分布的东西。不幸的是，这与我希望题目看起来像这份工作的目标相冲突。

> I needed a problem where human reasoning could win over Claude's larger experience base: something sufficiently out of distribution. Unfortunately, this conflicted with my goal of being recognizably like the job.

我想起自己喜欢过的最不同寻常的优化问题，最后落到了 [Zachtronics 游戏](https://www.zachtronics.com/)上。这些编程解谜游戏使用不同寻常、高度受限的指令集，迫使你以非常规方式编程。例如，在 [Shenzhen I/O](https://www.zachtronics.com/shenzhen-io/) 中，程序被拆分到多个相互通信的芯片上，每个芯片只能容纳大约 10 条指令，以及一两个状态寄存器。巧妙的优化往往涉及把状态编码进指令指针或分支标志。

> I thought about the most unusual optimization problems I'd enjoyed and landed on [Zachtronics games](https://www.zachtronics.com/). These programming puzzle games use unusual, highly constrained instruction sets that force you to program in unconventional ways. For example, in [Shenzhen I/O](https://www.zachtronics.com/shenzhen-io/), programs are split across multiple communicating chips that each hold only about 10 instructions with one or two state registers. Clever optimization often involves encoding state into the instruction pointer or branch flags.

我设计了一项新的 take-home，由使用微小、高度受限指令集的谜题组成，目标是把解法优化到最少指令数。我实现了一道中等偏难的谜题，并在 Claude Opus 4.5 上测试。它失败了。我又补全了更多谜题，并请同事核实：没有我这样深陷其中的人，仍然能够超过 Claude。

> I designed a new take-home consisting of puzzles using a tiny, heavily constrained instruction set, optimizing solutions for minimal instruction count. I implemented one medium-hard puzzle and tested it on Claude Opus 4.5. It failed. I filled out more puzzles and had colleagues verify that people less steeped in the problem than me could still outperform Claude.

与 Zachtronics 游戏不同，我有意不提供可视化或调试工具。起始代码只检查解法是否有效。构建调试工具本身就是被测试的一部分：你可以插入精心编写的打印语句，也可以请编程模型在几分钟内生成一个交互式调试器。如何投入工具构建的判断，本身就是信号的一部分。

> Unlike Zachtronics games, I intentionally provided no visualization or debugging tools. The starter code only checks whether solutions are valid. Building debugging tools is part of what's being tested: you can either insert well-crafted print statements or ask a coding model to generate an interactive debugger in a few minutes. Judgment about how to invest in tooling is part of the signal.

我对新的 take-home 还算满意。它的方差可能低于最初版本，因为它由更多相互独立的子问题组成。早期结果令人鼓舞：得分与候选人过往工作的水准相关良好，而且我一位最有能力的同事得分高于迄今任何候选人。

> I'm reasonably happy with the new take-home. It might have lower variance than the original because it comprises more independent sub-problems. Early results are promising: scores correlate well with the caliber of candidates' past work, and one of my most capable colleagues scored higher than any candidate so far.

放弃最初版本的真实感和多样深度，我仍然感到遗憾。但真实感或许是我们不再拥有的奢侈。最初版本之所以有效，是因为它像真实工作。替代版本之所以有效，是因为它模拟新颖的工作。

> I'm still sad to have given up the realism and varied depth of the original. But realism may be a luxury we no longer have. The original worked because it resembled real work. The replacement works because it simulates novel work.

## 公开挑战

> An open challenge

我们发布最初的 take-home，供任何人在不限时的情况下尝试。在足够长的时间跨度上，人类专家相对当前模型[仍保有优势](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/)。迄今提交过的最快人类解法，大幅超过 Claude 即便在大量测试时计算下所达到的水平。

> We're releasing the original take-home for anyone to try with unlimited time. Human experts [retain an advantage](https://metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/) over current models at sufficiently long time horizons. The fastest human solution ever submitted substantially exceeds what Claude has achieved even with extensive test-time compute.

发布的版本从零开始（与第 1 版一样），但使用第 2 版的指令集和单核设计，因此周期数可与第 2 版比较。

> The released version starts from scratch (like version 1) but uses version 2's instruction set and single-core design, so cycle counts are comparable to version 2.

性能基准（以模拟机器的时钟周期计量）：

> Performance benchmarks (measured in clock cycles from the simulated machine):

- **2164 个周期**：Claude Opus 4 在测试时计算 Harness 中运行许多小时之后<br>**2164 cycles**: Claude Opus 4 after many hours in the test-time compute harness

- **1790 个周期**：Claude Opus 4.5 在一次随意的 Claude Code 会话中，大致追平人类在 2 小时内的最佳表现<br>**1790 cycles**: Claude Opus 4.5 in a casual Claude Code session, approximately matching the best human performance in 2 hours

- **1579 个周期**：Claude Opus 4.5 在我们的测试时计算 Harness 中运行 2 小时之后<br>**1579 cycles**: Claude Opus 4.5 after 2 hours in our test-time compute harness

- **1548 个周期**：Claude Sonnet 4.5 在远超 2 小时的测试时计算之后<br>**1548 cycles**: Claude Sonnet 4.5 after many more than 2 hours of test-time compute

- **1487 个周期**：Claude Opus 4.5 在 Harness 中运行 11.5 小时之后<br>**1487 cycles**: Claude Opus 4.5 after 11.5 hours in the harness

- **1363 个周期**：Claude Opus 4.5 在改进后的测试时计算 Harness 中运行许多小时之后<br>**1363 cycles**: Claude Opus 4.5 in an improved test time compute harness after many hours

[在 GitHub 上下载](https://github.com/anthropics/original_performance_takehome)。如果你优化到低于 1487 个周期，超过 Claude 发布时的最佳表现，请把代码和简历发送到 Anthropic 招聘邮箱 [performance-recruiting@anthropic.com](mailto:performance-recruiting@anthropic.com)。

> [Download it on GitHub](https://github.com/anthropics/original_performance_takehome). If you optimize below 1487 cycles, beating Claude's best performance at launch, email us at [performance-recruiting@anthropic.com](mailto:performance-recruiting@anthropic.com) with your code and a resume.

或者你也可以[通过我们的常规流程申请](https://www.anthropic.com/careers/jobs)，该流程使用我们（如今）能抵御 Claude 的 take-home。我们很好奇它能持续多久。

> Or you can [apply through our typical process](https://www.anthropic.com/careers/jobs), which uses our (now) Claude-resistant take-home. We're curious how long it lasts.
