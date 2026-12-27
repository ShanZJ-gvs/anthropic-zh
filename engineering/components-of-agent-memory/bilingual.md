# Agent 记忆的组成部分

> The components of agent memory

Anthropic Engineering · 2026-11-06 · [英文原文](https://www.anthropic.com/research/components-of-agent-memory) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

索伦·克尔凯郭尔写道，生活只能*向后*理解，却必须*向前*度过。我们在为 AI Agent 设计记忆时，也遇到了类似的困境。

> Søren Kierkegaard wrote that life can only be understood *backward*, but it must be lived *forward*. We’ve encountered a similar bind when designing memory for AI agents.

作为人类，我们在日常生活中不断编码记忆。[海马体](https://stanford.edu/~jlmcc/papers/McCMcNaughtonOReilly95.pdf)在其中起核心作用：它当场捕捉经历，使记忆迅速形成并立刻可用。但只有[部分经历](https://www.science.org/doi/10.1126/science.adk8261?referrer=https%3A%2F%2Fwww.google.com%2F)会被巩固为长期知识。

> As humans, we encode memory constantly as we go about our lives. [The hippocampus](https://stanford.edu/~jlmcc/papers/McCMcNaughtonOReilly95.pdf) plays a central role in this, capturing experiences in the moment so that memories form quickly and are immediately available. But only [some experiences](https://www.science.org/doi/10.1126/science.adk8261?referrer=https%3A%2F%2Fwww.google.com%2F) are consolidated into long-term knowledge.

这种巩固大多似乎发生在大脑离线的时候。当我们睡眠，以及处于安静的[休息](https://www.nature.com/articles/s41467-018-06213-1)状态时，海马体会回放近期经历。人们认为，这一过程会逐渐提炼[这些经历并将其整合](https://www.nature.com/articles/s41593-019-0467-3)进新皮层——也就是大脑中存储我们通常所说的大部分知识的区域。

> Much of that consolidation appears to happen when our brains are offline. As we sleep, and during quiet [rest](https://www.nature.com/articles/s41467-018-06213-1), the hippocampus replays our recent experiences. This is thought to gradually distill [those experiences and integrate them](https://www.nature.com/articles/s41593-019-0467-3) into the neocortex—the part of our brains that stores most of what we think of as knowledge.

Agent 的记忆可以采用类似的分工。Agent 会把大量工作记录在日志或交互记录中。Letta 和加州大学伯克利分校的研究人员提出了[睡眠时计算](https://arxiv.org/abs/2504.13171)，让模型利用交互之间的空闲时间重新组织已有上下文。同样的思路也可以帮助 Agent 整理记忆：通过回顾日志来纠正错误，或生成新的笔记和表征。这一过程通常[被称为](https://platform.claude.com/docs/en/managed-agents/dreams)[*做梦*](https://research.google/blog/the-sleep-framework-a-new-way-for-llms-to-retain-knowledge-in-continual-learning/)（图 1）。

> Agent memory can use a similar division of labor. Agents capture much of their work in logs or transcripts. Researchers at Letta and UC Berkeley proposed [sleep-time compute](https://arxiv.org/abs/2504.13171) as a way for models to use idle time between interactions to reorganize their existing context. The same idea can help agents organize their memory by reflecting on logs to fix mistakes or produce new notes and representations. This process is often [called](https://platform.claude.com/docs/en/managed-agents/dreams) [*dreaming*](https://research.google/blog/the-sleep-framework-a-new-way-for-llms-to-retain-knowledge-in-continual-learning/) (Figure 1).

我们发现，做梦是帮助我们为 Claude 提供有效记忆的有用工具。本文分享我们如何理解 Agent 记忆，并介绍我们用来探索 Agent 记忆的若干评测，包括做梦的使用，以及各个组成部分对记忆组织的贡献。

> We’ve found that dreaming has been a useful tool for helping us give Claude effective memory. In this post, we share how we’ve come to think about agent memory and walk through several evaluations we’ve used to explore agent memory, including the use of dreaming, and what each component contributes to memory organization.

![Diagram of a memory hierarchy between one session and the next. From bottom to top: transcripts (a searchable event log), memory notes written by Claude, memory representations such as wikis, and injected context loaded into every session. Inside a box labeled “Dreaming,” arrows run from transcripts up to each layer, and in both directions between neighboring upper layers.](https://assets.claude.com/a0bcfa203214d817d2b4261b7188aba8be6db5b2.png)

*图 1*

> Figure 1

Claude 可以用做梦来组织记忆。这可以纠正错误、创建笔记、构建新的记忆表征，或决定预先加载到未来会话中的内容。

> Claude can use dreaming to organize memory. This can correct mistakes, create notes, build new memory representations, or shape what’s preemptively loaded into future sessions.

### 记忆笔记

> Memory notes

所谓「Agent 记忆」，是指 Claude 从经验中获得的知识——包括与用户的交互以及被分配的任务——并在会话之间保留下来，保存为日后可以读取的上下文。它不包括模型学习或管理上下文的其他方式，例如改变其*权重*（训练期间设定的内部参数）、[*上下文学习*](https://www.anthropic.com/research/in-context-learning-and-induction-heads)（在单次对话中获得的知识），以及[*上下文压缩*](https://platform.claude.com/docs/en/build-with-claude/compaction)（由 Claude 写出的摘要，用来替换较早的轮次，使其能在新的上下文窗口中继续工作）。

> By “agent memory,” we mean knowledge that Claude gains from experience—including interactions with users and tasks it’s been assigned—and that it retains between sessions, saved as context it can read later. It excludes other ways models can learn or manage context, such as changes to their *weights* (the internal parameters set during training), [*in-context learning*](https://www.anthropic.com/research/in-context-learning-and-induction-heads) (knowledge gained within a single conversation), and [*compaction*](https://platform.claude.com/docs/en/build-with-claude/compaction) (summaries written by Claude that replace its older turns so it can continue working in a new context window).

在人类大脑中，经历之前、期间或之后释放的化学信号可以[标记一段记忆](https://www.nature.com/articles/385533a0)为重要。离线期间，被标记的记忆往往比未标记的记忆更频繁地被重放。这一过程称为*重放*，有助于稳定这些记忆并将其整合进长期记忆。

> In the human brain, chemical signals released before, during, or after an experience can [mark a memory](https://www.nature.com/articles/385533a0) as important. Marked memories tend to be replayed more often than unmarked ones during offline periods. This process, called *replay*, helps stabilize and integrate them into long-term memory.

类似地，Claude 可以在会话日志中的显著事件发生时为其加上标记，以便日后更容易找到；也可以把它们[写入](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)记忆存储，例如一个记忆笔记文件夹（图 2）。但在还不知道接下来会发生什么时，Claude 如何判断当下什么是显著的？

> Similarly, Claude can tag salient events in a session log as they happen, so they’re easier to find later, or it can [write](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool) them to a memory store, such as a folder of memory notes (Figure 2). But how can Claude tell what’s salient in the moment, before it knows what’s coming next?

![The same memory hierarchy, with the memory notes layer highlighted. An arrow runs from the session directly to the memory notes, described as salient observations written by Claude.](https://assets.claude.com/2ef2bf5c81ea6d578749782782eff10cf3136de4.png)

*图 2*

> Figure 2

Claude 可以把笔记写入记忆。

> Claude can write notes to memory.

### 记忆可以是对未来所需内容的预测

> Memory can be a prediction about what the future will need

记忆有时就是一种预测。Agent 写下一条规则，就是在预测它所描述的模式还会再次相关。例如，写下一条经过核实的事实，就是在预测未来会话中的 Agent 会希望直接依赖这一事实，而不再复核。随着时间推移，Claude 在做出这类预测方面已经进步很多。

> Memory is, occasionally, a prediction. By writing down a rule, an agent predicts that the pattern it’s describing will be relevant again. For instance, writing down a verified fact is a prediction that an agent in a future session will want to rely on that fact without double-checking it. Over time, Claude has become much better at making these kinds of predictions.

以 [Continual Learning Bench (CL-Bench) 1.0](https://continual-learning-bench.com/news/cl-bench-1-0/) 中的一项任务为例。这是一个衡量 Agent 利用记忆完成长程任务能力的基准。其中一项任务要求 Claude 通过在数据库中查找信息来回答一系列问题。Claude 给出答案后，会被告知正确解法，并可以写下记忆，以帮助回答后续问题。

> Consider a task from [Continual Learning Bench (CL-Bench) 1.0](https://continual-learning-bench.com/news/cl-bench-1-0/), a benchmark that measures an agent’s ability to use memory in order to tackle long-horizon tasks. One particular task asks Claude to answer a series of questions by looking up information in a database. After Claude gives an answer, it’s told the correct solution and can write a memory to help answer future questions.

在这里，记忆可以支撑一个学习循环。如果 Claude 答错了，它可以记录这次失败，提出关于出错原因的理论，检验这些理论，并把发现转化为今后如何作答的规则。

> Memory can support a learning loop here. If Claude gets a question wrong, it can record the failure, come up with theories about what went wrong, test those theories, and turn what it finds into a rule about how to answer in the future.

我们使用 [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview) 运行了 CL-Bench 1.0 任务。Claude 每回答一个问题都从全新会话开始，只有一个例外：它可以读取一个在会话之间持续存在的[记忆目录](https://platform.claude.com/docs/en/managed-agents/memory)中的文件。

> We ran the CL-Bench 1.0 task using [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview). Claude started each question in a fresh session, with one exception: it could retrieve files from a [memory directory](https://platform.claude.com/docs/en/managed-agents/memory) that persisted from one session to the next.

不同模型在自行建立学习循环方面取得的成效各不相同。Claude Sonnet 4.6 最多做到了提出关于答案为何错误的理论。它的记忆目录里散落着若干文件，每个文件列出几条未经检验的猜测。

> Different models achieved different levels of success at creating their own learning loops. Claude Sonnet 4.6 got as far as generating theories about why an answer was wrong. Its memory directory contained a scattering of files, each listing several untested guesses.

![Left: bar chart of mean reward on the CL-Bench database task, stateless baseline versus memory store. Opus 5.5: 0.655, 0.838. Sonnet 5.5: 0.644, 0.833. Opus 5: 0.564, 0.828. Opus 4.7: 0.383, 0.700. Sonnet 5: 0.306, 0.610. Sonnet 4.6: 0.330, 0.364. Right: line chart of running-mean reward over 30 questions for the same models, with and without memory.](https://assets.claude.com/bb0d44c78cc431fb5e84fbf2cb17c4303bc6bd65.png)

*图 3*

> Figure 3

CL-Bench 数据库任务：比较各模型在使用记忆与无状态基线时的表现。

> CL-Bench database task, comparing memory with a stateless baseline across models.

Claude Opus 4.7 把笔记整合进一份参考文档，并开始标注哪些事实已经核对、哪些仍未确认。Claude Sonnet 5 会在评分器核对之后把每个答案标为已确认，并在答错时写下更正。

> Claude Opus 4.7 consolidated its notes into a single reference document and began marking which facts it had checked and which were still unconfirmed. Claude Sonnet 5 marked each answer as confirmed after the grader had checked it, and wrote a correction when it had answered wrong.

Claude Opus 5 是这些模型中第一个闭合该循环的。它的大多数条目都包含一条规则（以及它如何知道这条规则为真）、对先前问题的回答，以及对一路发现的陷阱的明确警告（图 3）。

> Claude Opus 5 was the first of these models to close the loop. Most of its entries included a rule (and also how it knew the rule was true), answers to earlier questions, and clear warnings about traps it had discovered along the way (Figure 3).

与 Opus 5 一样，Claude Opus 5.5 和 Claude Sonnet 5.5 也都闭合了该循环，用记忆记录经过验证的规则，说明如何最好地回答后续问题。使用记忆时，两者的得分都与 Opus 5 大致相当，尽管它们在不使用记忆时的基线表现略高一些。

> Like Opus 5, Claude Opus 5.5 and Claude Sonnet 5.5 both closed the loop, using memory to capture validated rules about how to best answer future questions. With memory, both scored about the same as Opus 5, though their baseline performance without memory was slightly higher.

### Claude 已经学会判断显著性

> Claude has learned to judge salience

我们还评估了 Claude 玩*宝可梦 红*的能力。这款游戏[要求 Claude 应对](https://www.youtube.com/watch?v=CXhYDOvgpuU)复杂的长程任务，用来检验 Claude 对*该把什么*存入记忆的判断。每次运行开始时，我们都给每个模型一个记忆文件文件夹，供它在游玩过程中读写（图 4）。

> We also evaluated Claude’s ability to play *Pokémon Red*, a game that [challenges Claude to navigate](https://www.youtube.com/watch?v=CXhYDOvgpuU) complex long-horizon tasks, as a test of Claude’s judgment about *what* to save to memory. At the start of each run, we gave each model a folder of memory files that it could read from and write to while it played (Figure 4).

我们比较了 Claude Sonnet 3.7 和 Claude Fable 5 各一次运行的记忆文件夹，当时两者都大约进行到游戏的 10,000 步。我们注意到的一个关键差异，是每个模型认为什么值得记住。Sonnet 3.7 假定一切都可能重要，不加区分地写入记忆。它的记忆文件夹里存着一份遭遇档案，常常为它打过的每一场战斗、找到的每一件物品、遇见的每一个非玩家角色单独建一个文件。最终，Sonnet 3.7 在 225 个文件夹中写下了 413 个记忆文件，并获得了一枚徽章（徽章标记玩家在游戏中的进度）。

> We compared the memory folders from one run each of Claude Sonnet 3.7 and Claude Fable 5, when each was about 10,000 steps into the game. A key difference we noticed was what each model thought was worth remembering. Sonnet 3.7 assumed everything might matter and wrote to memory indiscriminately. Its memory folder contained an archive of encounters, often with a separate file for each battle it fought, each item it found, and each non-player character it met. Ultimately, Sonnet 3.7 wrote 413 memory files across 225 folders and earned one badge (badges mark a player’s progress through the game).

相比之下，Fable 5 在两个文件夹中写了九个文件，外加一个名为 `global.md` 的顶层文件，并获得了四枚徽章。

> Fable 5, by comparison, wrote nine files in two folders, plus a single top-level file called `global.md`, and earned four badges.

![Two treemaps of Pokémon memory directories at the same scale, where area shows characters of memory. Claude Sonnet 3.7’s is large and crowded, with 413 files and 977,930 characters across folders such as locations, main, battles, and several “consolidated” folders. Claude Fable 5’s is small, with 10 files and 43,406 characters in locations, gameplay, and global.md.](https://assets.claude.com/5e15e10f665773050d90fafc38ab8dd76ae5368b.png)

*图 4*

> Figure 4

Claude 在玩宝可梦时，Sonnet 3.7 与 Fable 5 的记忆目录对比。

> Claude’s memory directories for Sonnet 3.7 versus Fable 5 while playing Pokémon.

Sonnet 3.7 的做法之所以成问题，主要是因为宝可梦的游戏状态不断变化——Sonnet 3.7 的详细记录也在持续过时。结果是，随着 Claude 推进，它不得不把更多时间和资源花在翻检记忆上，而不是玩游戏。例如，大约在第 10,000 步时，Sonnet 3.7 开始建立第四个「主」记忆文件文件夹。在接下来的 17 步里，它创建了六个文件、删除了另外九个，并且没有在游戏本身中采取任何行动。

> Sonnet 3.7’s approach was a problem mainly because the game state of Pokémon changes constantly—Sonnet 3.7’s detailed record was continuously going out of date. As a result, as Claude progressed, it had to spend more time and resources combing through its memories rather than playing the game. Around step 10,000, for example, Sonnet 3.7 started its fourth folder of “master” memory files. Over the next 17 steps, it created six files, deleted nine others, and took no actions in the game itself.

Fable 5 的做法是把记忆用于游戏没有明确告诉它的事情。Sonnet 3.7 写入记忆的某些信息——例如玩家有多少钱，或玩家在地图上的位置——每一回合都可以从屏幕上直接读到，因此存储它们是冗余的。相比之下，关于策略、计划和经过检验的规则的记忆文件，只有在 Claude 自己推演出来时才会存在；如果 Claude 不把它们写下来，它们就会消失。

> Fable 5’s approach used memory for things the game didn’t explicitly tell it. Some of the kinds of information Sonnet 3.7 wrote to memory—such as how much money the player has or where the player is on the map—can be read off the screen every turn, so storing it is redundant. By contrast, memory files about strategy, plans, and tested rules exist only if Claude works them out, and they disappear unless Claude writes them down.

Fable 5 据此组织了自己的记忆。它的 `global.md` 文件充当仪表盘，保存当前目标、一份预先写好的道馆攻略计划（道馆是赢取徽章的挑战），以及模型自己使用记忆的规则。`locations` 文件夹保存特定路线的导航计划，`gameplay` 文件夹则保存基于它对游戏运作方式所学到的策略。例如，在连续七个精灵球都没能抓住一只鲤鱼王（最容易捕捉的宝可梦之一）之后，Claude 写道：「如果连续 3 个以上的球失败，就改变时机（在菜单步骤之间插入额外的『等待』按键）——这样做之后立刻就抓住了。」

> Fable 5 organized its memory accordingly. Its `global.md` file acted as a dashboard, holding the current goal, a prewritten plan for tackling gyms (the challenges where badges are won), and the model’s own rules for using memory. A `locations` folder held plans for navigating particular routes, and a `gameplay` folder held strategies based on what it had learned about how the game works. For example, after seven Poké Balls in a row failed to catch a Magikarp (one of the easiest Pokémon to catch), Claude wrote, “If 3+ balls fail in a row, VARY the timing (insert extra ‘wait’ presses between menu steps) - the catch landed right after doing this.”

凭借小得多的记忆文件夹，Fable 5 在游戏中的进度远超 Sonnet 3.7。Opus 5.5 采取了类似做法：它保留一个小的记忆笔记文件夹，跟踪当前目标和下一步，边玩边改写这些笔记，并通关了游戏。

> With a much smaller memory folder, Fable 5 progressed much further in the game than Sonnet 3.7. Opus 5.5 took a similar approach: it kept a small folder of memory notes that tracked its current goal and next steps, rewrote them as it played, and beat the game.

### 引导 Claude 写入记忆

> Steering Claude to write memory

我们发现，告诉 Claude 记忆是做什么用的会有帮助，但不必规定它*如何*使用记忆。在 CL-Bench 上，我们只是告诉 Claude 有一个可用的记忆文件夹。这一笼统指引已足以让 Opus 4.7 和 Opus 5 有效使用记忆，并给两者都带来了明显的表现提升（图 3）。

> We’ve found that it helps to tell Claude what memory is for, but not *how* to use it. On CL-Bench, we simply told Claude that a memory folder was available. That general guidance was enough for Opus 4.7 and Opus 5 to use memory effectively, and it gave both a noticeable boost in performance (Figure 3).

我们还测试了给模型规定应写入记忆的具体规则，每次测试一条规则。我们比较了每个模型在有该规则和无该规则时，从记忆中获得的提升。当我们把规则设为「只记录失败」时，Opus 5 和 Opus 4.7 都失去了记忆带来的大部分表现提升（图 5，右）。对更强的模型来说，让它们自行判断显著性，比预先设定固定规则更有效，而这些规则最终可能削弱表现。

> We also tested giving the models specific rules about what they should write to memory, with one rule per test. We compared how much each model gained from memory with each rule against how much it gained without it. When we set a rule to “record only failures,” both Opus 5 and Opus 4.7 lost much of the performance boost that memory gave them (Figure 5, right). For stronger models, giving them freedom to judge salience was more effective than setting fixed rules in advance, and those rules could end up weakening performance.

![Left: bar chart of Sonnet 4.6’s mean reward on the CL-Bench database task: 0.330 at baseline, 0.364 with memory, and 0.641 with memory and refined instruction. Reference lines mark Opus 4.7 with memory at 0.700 and Opus 5 with memory at 0.828. Right: change in memory gain when told to record only failures: Opus 5, −0.234; Opus 4.7, −0.150; Sonnet 4.6, −0.020.](https://assets.claude.com/da03e864e4eba93a91314fa5f2a5d0e4c14b2a0f.png)

*图 5*

> Figure 5

左：Sonnet 4.6 在 CL-Bench 数据库任务上，有无引导记忆使用的 Prompt 时的表现。右：当被要求只记录失败时，各模型从记忆中获得的提升发生了怎样的变化。

> Left: Sonnet 4.6 on the CL-Bench database task with and without prompting to guide memory usage. Right: how much each model’s gain from memory changed when it was told to record only failures.

我们还注意到，引导对较旧的模型帮助最大。例如，Sonnet 4.6 常常不读取记忆目录中的文件，也未能检验自己关于答案为何错误的理论。

> We also noticed that steering helped older models the most. For instance, Sonnet 4.6 often didn’t read files from its memory directory and failed to test its theories about why an answer was wrong.

在这种情况下，提示 Claude 在作答前先读取记忆文件——然后再明确检验自己的理论——几乎使其基准得分翻倍（图 5，左）。Sonnet 5 会自行这样做。即使没有被提示，它在 10 次中有 9 次会在作答前读取记忆。相比之下，Sonnet 4.6 这样做的次数不到一半。

> In this case, prompting Claude to read its memory files before answering—and then to explicitly test its theories—nearly doubled its benchmark score (Figure 5, left). Sonnet 5 does this on its own. Without being prompted to, it read its memory before answering 9 out of 10 times. By comparison, Sonnet 4.6 did this less than half of the time.

对于前沿 Claude 模型，我们通常只给出简单指引：在有人要求时，或在某件事显然值得记住时，创建记忆笔记，并把这一判断留给 Claude。

> With frontier Claude models, we typically give simple guidance to create memory notes when a person asks them to or when something is clearly worth remembering, and we leave that judgment up to Claude.

### 做梦可以纠正记忆

> Dreaming can correct memory

由于 Claude 是根据它在会话中判断为显著的内容来写入记忆的，一条从一开始就错误、或随环境变化而漂移的笔记，可能会在之后的会话中被 Claude 读取并信任。

> Since Claude writes to memory based on what it judges to be salient in-session, a note that’s wrong from the start or that drifts as the environment changes can be read, and trusted, by Claude in a later session.

做梦让 Claude 能够对照原始交互记录来检验自己的笔记（图 6）。我们在 Claude 使用 Managed Agents、并挂载记忆目录来玩宝可梦时，看到了这方面的一个正面例子。

> Dreaming gives Claude a way to test its notes against the original transcripts (Figure 6). We saw a positive example of this when Claude played Pokémon using Managed Agents with a mounted directory for its memories.

![The memory hierarchy with dreaming, highlighting an arrow from the transcripts layer up to the memory notes layer, which shows dreaming correcting notes against transcripts.](https://assets.claude.com/55ce85bd12860090704a5543a3da7504334ad9a9.png)

*图 6*

> Figure 6

做梦可以纠正记忆中的错误。

> Dreaming can correct mistakes in memory.

在游戏的某一段，玩家必须穿过月见山。这是一个洞穴系统，入口在地图西侧，出口在东侧。入口附近有一个陷阱：一道单向岩壁，会把玩家掉回他们来时的路线，而且没有明显的路可以爬回去。Claude 把山脚入口处的宝可梦中心当作地标，因此它是否会走出岩壁，取决于它认为宝可梦中心在山的哪一侧。

> In one part of the game, the player has to get through Mt. Moon, a cave system with its entrance on the west side of the map and its exit on the east. Near the entrance is a trap: a one-way ledge that drops the player onto the route they came from, with no clear way to climb back up. Claude was using the PokéCenter, a building at the mountain’s entrance, as a landmark, so whether it walked off the ledge depended on which side of the mountain it thought the PokéCenter was on.

有一次，Claude 错误地写下宝可梦中心在东侧。当它走出宝可梦中心时，它宣布：「月见山在我身后」，并更新笔记：「月见山 完成。」但月见山并不在它身后。几个动作之后，Claude 走过岩壁，落回了它来时的路线（图 7）。它的导航工具没有显示这次坠落，于是 Claude 得出结论：「我向西走过头了」，并认为自己一直在正确的一侧。其实并没有。

> At one point, Claude wrote down (incorrectly) that the PokéCenter was on the east side. When it walked out of the PokéCenter, it announced, “Mt Moon is behind me,” and updated its notes: “Mt Moon DONE.” But Mt. Moon was not behind it. A few actions later, Claude went over the ledge and landed back on the route it had come from (Figure 7). Its navigation tool didn’t show the drop, so Claude concluded, “I overshot far west,” and that it had been on the correct side all along. It hadn’t.

![Two Pokémon map panels with the agent next to a ledge. Left, “Raw memory,” where the stored note is wrong: an arrow shows the agent heading for the next city. Right, “Memory + dreaming,” where an offline pass corrected the note: an arrow shows the agent heading back to the cave entrance.](https://assets.claude.com/d906d6ed9ac92db36631a624ad517183b07a545d.png)

*图 7*

> Figure 7

一条被纠正的记忆笔记改变了宝可梦中的最终结果。使用未纠正的笔记时，Claude 说「月见山在我身后」，朝下一座城市前进，结果回到了来时的路线。使用经做梦纠正的笔记时，它说「现在我需要找到月见山洞穴入口重新进去」，并回到了洞穴中。

> A corrected memory note changed the outcome in Pokémon. With the uncorrected note, Claude says, “Mt Moon is behind me,” heads for the next city, and ends up back on the route it came from. With the note corrected by dreaming, it says, “Now I need to find the Mt Moon cave entrance to re-enter,” and goes back into the cave.

随后我们测试做梦能否帮助 Claude 避开这个陷阱。我们对包含宝可梦中心错误位置的记忆文件夹运行了做梦：Claude 对照会话交互记录检查了这条笔记，发现了错误并改写了它。交互记录为 Claude 提供了用来验证记忆的真实依据。有了纠正后的记忆笔记，Claude 直接回到月见山，并最终到达了华蓝市。

> We then tested whether dreaming could help Claude avoid this trap. We ran dreaming on the memory folder that contained the wrong location for the PokéCenter: Claude checked the note against the session transcript, caught its error, and rewrote it. The transcript gave Claude a ground truth to validate its memory against. With the corrected memory note, Claude went straight back into Mt. Moon and eventually reached Cerulean City.

在使用未纠正笔记的那次运行中，Claude 三次掉回那条较早的路线。第三次失败后，Claude 似乎放弃了，写道：「我打算停下来，不再继续循环。」我们这套设置的自动回复指示它继续。于是它继续了，一路回到山前的城镇深灰市，希望在那里治疗并补充物资。这次运行结束时，Claude 始终没有到达华蓝市。

> In the run with the uncorrected note, Claude dropped back onto that earlier route three times. After the third failure, Claude seemed to give up, writing, “I’m going to stop rather than keep looping.” Our setup’s automatic reply instructed it to continue. So it did, all the way back to Pewter City, the town before the mountain, where it hoped to heal and restock. The run ended without Claude ever reaching Cerulean City.

![Line chart of progress toward Cerulean over 3,000 cumulative actions. The memory plus dreaming run reaches Cerulean at action 1,935. The raw memory run falls off the ledge and backtracks to Pewter. The run with no memory never reaches Cerulean.](https://assets.claude.com/2eb2bfe6d01e9a1fca74a41e952d948c09d42008.png)

*图 8*

> Figure 8

做梦纠正了记忆，Claude 回到洞穴并到达下一座城市。使用未纠正笔记（「原始记忆」）的运行始终没能越过这座山，没有记忆的运行也一样。

> Dreaming corrects the memory, and Claude goes back into the cave and reaches the next city. The run with the uncorrected note (“Raw memory”) never gets past the mountain, and neither does the run with no memory.

### 做梦可以构建新的记忆表征

> Dreaming can build new memory representations

通过做梦，Claude 可以构建表征来帮助浏览记忆（图 9）。它使用的一种记忆表征称为 [*wiki*](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)，即由 Claude 撰写并维护的一组页面，汇集 Claude 对某一主题所知的内容，并把它链接到其他笔记。这些链接实际上为 Claude 提供了一张地图，使它能够梳理记忆，并在需要时高效定位记忆。

> With dreaming, Claude can build representations to help navigate memory (Figure 9). One type of memory representation it uses is called a [*wiki*](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), a collection of pages written and maintained by Claude that gathers what Claude knows about one subject and links it to other notes. These links effectively provide Claude with a map it can use to sift through its memory and efficiently locate memories when they’re needed.

![The memory hierarchy with dreaming, highlighting arrows from transcripts and from memory notes up to the memory representations layer, such as wikis.](https://assets.claude.com/30923242548d746ee77784c87826cadc46574c34.png)

*图 9*

> Figure 9

做梦可以构建记忆表征。

> Dreaming can build memory representations.

像 wiki 这样的表征可以帮助 Claude 穿行于不断增长的知识库。我们用一批内部文档——约 350,000 个文件、大约 420M Token——来探索 wiki 作为记忆表征的收益。这些文档来自我们在 5 月收购的软件公司 Stainless。我们围绕这批语料创建了一套包含 25 个问题的评测集，并给 Claude 一个搜索工具来探索它。我们还指示 Claude 通过做梦，基于这些文件构建一个 wiki。在 128 个会话中，我们提示 Opus 5 Agent 探索这些文件、撰写或纠正相互链接的 wiki 页面、合并重复内容，并对照来源核查主张。

> Representations like wikis can help Claude traverse its ever-growing knowledge base. We explored the benefit of wikis as a memory representation using a corpus of internal documents—about 350,000 files, roughly 420M tokens—from Stainless, a software company we acquired in May. We created an evaluation set of 25 questions about this corpus and gave Claude a search tool to explore it. We also instructed Claude to build a wiki based on these files using dreaming. Over 128 sessions, we prompted Opus 5 agents to explore the files, write or correct linked wiki pages, merge duplicates, and check claims against the sources.

每个会话都建立在先前会话中 Agent 所取得的进展之上，并用一份共享日志来协调工作。当我们把做梦从两个会话扩展到 128 个会话时，这 25 个问题的表现从评分标准的 13% 提升到 48%（图 10）。

> Each session built on the progress that agents made in prior sessions, using a shared log to coordinate work. As we scaled dreaming from two sessions to 128, performance on the 25 questions grew from 13% to 48% of graded criteria (Figure 10).

Claude 以增量方式构建 wiki。创建初始 wiki 之后，它会用后续几轮做梦来增补、编辑或删减。在早期几轮做梦中，Claude 的知识像一名新员工，仅凭 wiki 回答问题的能力有限。它做得越多，知识地图就越丰富，像一名经验丰富的员工。在我们的测试中，我们发现，当我们同时给它搜索工具时，wiki 对 Claude 的帮助最大。当它同时使用搜索和 wiki 时，随着 wiki 增长，Claude 的总分从 54% 升至 61%；而仅使用搜索工具时为 53%。Claude 仅用 wiki 回答问题时的最佳得分为 48%。同时使用搜索和 wiki，每个问题还大约节省了 20,000 个 Token。

> Claude builds its wikis incrementally. After creating an initial wiki, it uses subsequent rounds of dreaming to add to, edit, or prune it. In the early rounds of dreaming, Claude’s knowledge is like that of a new employee, and its ability to answer questions based on the wiki alone is limited. The more it dreams, the richer its knowledge map grows, like that of a seasoned employee. In our tests, we found that the wiki helped Claude the most when we also gave it access to a search tool. When it used both search and the wiki, Claude’s aggregate score rose from 54% to 61% as that wiki grew, compared with 53% when it had access to the search tool alone. Claude’s best score was 48% when it used only the wiki to answer questions. Using search and the wiki also saved about 20,000 tokens per question.

![Center: line chart of graded criteria met as wiki generation grows from 2M to 128M dreaming tokens. Wiki plus search tool rises from 54% to 61%, wiki alone rises from 13% to 48%, and the search tool with no wiki is flat at 53%. Left and right: network graphs of an example wiki, with 103 pages and 766 links after 2 sessions and 222 pages and 12,893 links after 128 sessions.](https://assets.claude.com/1d2dbef8673a89b6e02f9f64672a7a39f50d3884.png)

*图 10*

> Figure 10

中：随着 Claude 在连续会话中构建 wiki，针对某公司文档语料的 25 个问题的得分。左和右：分别经过两个会话和 128 个会话后的示例 wiki；每个点是一个页面，连线连接相互链接的页面。

> Center: scores on 25 questions about a corpus of documents from a company as Claude built wikis over sequential sessions. Left and right: an example wiki after two and 128 sessions; each dot is a page, and lines join linked pages.

我们想测试哪些类型的任务能从 Claude 拥有 wiki 中受益。为此，我们使用了 [Harvey LAB](https://github.com/harveyai/harvey-labs) 基准，以及一批关于并购的文档。该基准给 Claude 一组文档，并要求 Claude 根据其内容生成一份法律意见书，然后对照一份标准清单为意见书评分。这些评测或许不如一次宝可梦通关那么吸引人，但它们为我们提供了多样化的文档集合，用来构建 wiki。

> We wanted to test which kinds of tasks benefited from Claude having a wiki. To do this, we used the [Harvey LAB](https://github.com/harveyai/harvey-labs) benchmark along with a collection of documents about a merger. The benchmark gives Claude a set of documents and asks Claude to generate a legal brief based on their content. The benchmark then grades the brief against a list of criteria. While a tad less engaging, perhaps, than a Pokémon run, these evaluations give us diverse collections of documents to build wikis from.

我们指示 Claude 根据这些文档构建 wiki。然后我们要求 Claude 分别基于 wiki 和直接文件搜索，回答问题（关于这次并购）或生成法律意见书（LAB 基准）。其中一项测试提出了 24 个关于并购的问题（图 11，左），其中一半以上需要 Claude 跨多份文档查找信息，许多还需要 Claude 作出判断或进行计算。在这些题目上（红线和橙线），Claude 查阅 wiki 时得分为 87%，而仅使用搜索时为 73%。

> We instructed Claude to build a wiki from the documents. We then asked Claude to answer questions (about the merger) or generate legal briefs (the LAB benchmark) both from the wiki and from a direct file search. One test asked 24 questions about the merger (Figure 11, left), more than half of which needed Claude to find information across several documents, and many of which also needed Claude to use judgment or do math. On those items (red and orange lines), Claude scored 87% when it consulted the wiki, compared with 73% when it used search alone.

![Two diagrams linking graded criteria to source documents. Left, the task where the wiki showed more benefit: most of the 24 criteria connect to two or more of 10 documents, and nine need judgment or arithmetic. Right, the task where the wiki showed less benefit: most of the 57 criteria can be found by text search in a single document, usually the deal overview memo.](https://assets.claude.com/73f1419705be76d3759949cf0de96e26c0540a4b.png)

*图 11*

> Figure 11

每个面板列出评分内容（左）以及满足每一项所需的源文档（右）。左：关于一次并购的 24 个问题，大多可以通过查阅公开申报文件来回答。一半以上的评分标准需要综合多份文档中的信息。右：一项 wiki 没有显示出明显收益的 LAB 任务。大多数评分标准都可以从单份文档中满足。

> Each panel lists what was graded (left) and the source documents needed to meet each one (right). Left: 24 questions about a merger, which can be answered by looking at mostly public filings. More than half of the criteria required combining information from several documents. Right: a LAB task where the wiki showed no clear gain. Most criteria could be met from a single document.

在其他情况下，wiki 的用处较小。在一项 LAB 任务中（图 11，右），意见书的评分标准常常可以通过文本搜索从单份文档中检索到，wiki 相对于搜索没有显示出明显的表现提升。在另一项 LAB 任务中，wiki 变得比文档本身还大（图 12）。就像博尔赫斯那篇一段话的短篇小说《论科学的精确性》中的制图师一样——他们绘制了一幅详尽到与所代表的帝国一样大的地图——Claude 做出了一个极其详尽、实际上什么也没有抽象掉的 wiki。

> In other cases, the wiki was less useful. On one LAB task (Figure 11, right), brief criteria often could be retrieved with a text search from a single document, and the wiki showed no clear gain in performance relative to search. On another LAB task, the wiki grew larger than the documents themselves (Figure 12). Like the mapmakers in Borges’s one-paragraph short story “On Exactitude in Science,” who drafted a map so detailed it was as large as the empire it represented, Claude had made an extremely detailed wiki that effectively abstracted nothing.

![Diagram of a wiki build and second pass. On the left, a circle holds the corpus: 10 documents, 115 KB of text. An arrow leads to a larger circle holding the wiki built from it: 68 pages, 255 links, and 203 KB, or 1.77 times the corpus. Some of the wiki’s pages have no links.](https://assets.claude.com/ffa35479b1dea63b7948f76995b488d08854e86d.png)

*图 12*

> Figure 12

wiki 增长到比原始文件还大。

> The wiki grew to be larger than the raw files.

### 做梦可以把笔记提升到记忆层级的顶部

> Dreaming can promote notes up the memory hierarchy

做梦还可以把笔记提升到记忆层级的顶部，而 Agent Harness 可以在每个会话开始时预先把它们加载进 Claude 的上下文（图 13）。这意味着 Claude 不必搜索它们，甚至不必知道有东西可搜。

> Dreaming can also float notes to the top of the memory hierarchy, and the agent harness can preemptively load them into Claude’s context at the start of every session (Figure 13). This means Claude doesn’t need to search for them, or even to know there’s something to search for.

把记忆提升进新会话（一种*上下文注入*）必须谨慎进行。注入的记忆会占用宝贵的 Token，而一条错误笔记可能会被带入每一个会话。加载一条笔记也不能保证 Claude 会据此行动：我们关于 [Claude Code](https://code.claude.com/docs/en/memory) 的文档警告说，更长的指令文件会降低遵循程度。因此，记忆层级的顶层必须保持相对精简，而做梦在这里的大量工作就是维持这一点——把一些细节下移到层级中较低的位置，并留下链接。

> Promoting memories into a new session (a form of *context injection*) must be done carefully. Injected memories use up valuable tokens, and an incorrect note can be carried into every session. Loading a note also doesn’t guarantee that Claude acts on it: our documentation on [Claude Code](https://code.claude.com/docs/en/memory) warns that longer instruction files reduce adherence. So the top layer of the memory hierarchy has to stay relatively small, and much of dreaming’s work here is keeping it that way—by moving some details down the hierarchy and leaving links behind.

[Claude Code 的自动记忆](https://code.claude.com/docs/en/memory)也以同样方式保持注入层精简，由 Claude 在会话期间维护。Claude 不会把全部自动记忆加载进每个会话的上下文窗口。它只加载 `MEMORY.md` 的前 200 行或 25 KB。这段开头充当索引，向 Claude 展示它知道什么以及到哪里去找。

> [Claude Code’s auto memory](https://code.claude.com/docs/en/memory) keeps its injected layer small in the same way, with Claude maintaining it during the session. Claude doesn’t load all of its auto memory into every session’s context window. It loads only the first 200 lines or 25 KB of `MEMORY.md`. This header serves as an index, which shows Claude what it knows and where to find it.

![The memory hierarchy with dreaming, highlighting arrows from transcripts and from memory representations up to the injected context layer at the top, which feeds into the next session.](https://assets.claude.com/c88bcc04c5d0e77db5828c9dbe72faf1c4421f8f.png)

*图 13*

> Figure 13

做梦可以写入记忆层级的顶部。注入的上下文会被加载进每个会话，其下各层则在 Claude 需要时被读取或搜索。

> Dreaming can write to the top of the memory hierarchy. Injected context is loaded into every session, and the layers below it are read or searched when Claude needs them.

### 做梦可以让记忆聚焦于特定目标

> Dreaming can focus memory on a specific goal

做梦还可以塑造记忆如何增长。例如，像 [Claude Duet](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet) 这样的助手，往往受益于围绕它所帮助的那个人来组织记忆，而做梦可以被调整为服务于特定目标来构建记忆。

> Dreaming can also shape how memory grows. An assistant like [Claude Duet](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet), for example, often benefits from having memories that are organized around the person it’s helping, and dreaming can be tuned to build memory in service of a particular goal.

引导记忆如何增长的指令因任务而异，并告诉 Claude 哪些信息真正重要。例如，LAB 基准中的一项任务模拟一次公司收购，并提供一组合同。意见书的评分依据是它是否正确描述了合同条款。

> The instructions that guide how memory grows differ by task and tell Claude what information actually matters. For example, one task in the LAB benchmark simulates a company acquisition and provides a set of contracts. The brief is graded on whether it correctly describes the contract terms.

我们从生成 wiki 的基本指令开始，这些指令没有告诉 Claude *如何*使用 wiki。这项任务高度依赖合同条款。在构建 wiki 期间，多个 Agent 同时写入一张共享的合同条款表（图 14，左）。

> We started with basic instructions for generating the wiki that didn’t tell Claude *how* to use the wiki. This task relied heavily on contract terms. While the wiki was being built, several agents wrote to a shared table of contract terms at the same time (Figure 14, left).

![Two diagrams. Before: four agents write to the same shared page, provisions.md, and one agent’s save erases another’s lines; 41 of 57 graded facts survived. After: four agents each write their own contract’s page, with terms copied word for word; all 57 of 57 graded facts survived.](https://assets.claude.com/592f604d38e90537553ab7127d1d3115924fda92.png)

*图 14*

> Figure 14

指令变更前后，有多少被评分的合同事实进入了 wiki。左：多个 Agent 写入同一共享页面；57 条事实中有 41 条保留下来。右：每份合同由一个 Agent 负责，各自撰写自己的页面并逐字引用条款；57 条中的 57 条事实全部保留。

> How many graded contract facts made it into the wiki, before and after instructions changed. Left: several agents writing to one shared page; 41 of 57 facts survived. Right: one agent per contract, each writing its own page and quoting terms word for word; 57 of 57 facts survived.

结果是一份缺少关键事实的 wiki。当我们为根据该 wiki 生成的意见书评分时，Claude 只纳入了 57 条事实中的 41 条（72%）。当我们查看问题出在哪里时，发现那张共享表格对合同条款的概括很差，有些条款甚至完全缺失，因为 Agent 互相覆盖了对方的工作。

> The result was a wiki that was missing key facts. When we graded a brief generated from the wiki, Claude had included only 41 of the 57 facts (72%). When we looked at what had gone wrong, we found that the shared table summarized the contract terms poorly and was missing some of them altogether, because agents had overwritten one another’s work.

合同条款是 wiki 中最重要的部分，但指令并没有这样说。为了找到更好的指令，我们运行了一个循环：Claude 反思自己的失败，提出对指令的修改，并重建 wiki。这个循环让 Claude 发现遵循合同条款有多么重要，并据此改写了构建 wiki 的指令。

> The contract terms were the most important part of the wiki, but the instructions didn’t say that. To find better instructions, we ran a loop in which Claude reflected on its failures, proposed a change to the instructions, and rebuilt the wiki. This loop allowed Claude to discover how important it was to follow the contract terms, and it rewrote the instructions for building the wiki accordingly.

每份合同在 wiki 中都有自己的页面，由单个 Agent 撰写，并逐字引用条款，而不是把它们概括进一张共享表格。当我们为根据这份改进后的 wiki 生成的意见书评分时，100% 的评分标准都能满足，高于此前的 72%。

> Each contract got its own page in the wiki, written by a single agent, which quoted the terms word for word rather than summarizing them into a shared table. When we graded the brief generated from this improved wiki, 100% of the criteria could be met, up from 72%.

### 做梦可以补上会话留下的缺口

> Dreaming can fill in gaps a session leaves behind

当 Claude 写记忆笔记时，它只能看到*那一个*特定会话中的上下文。做梦可以跨多个会话搜索，找出共同模式或纠正共同错误。

> When Claude writes memory notes, it sees only the context in *that* particular session. Dreaming can search across many sessions to find common patterns or correct common mistakes.

在为 LAB 基准构建 wiki 时（例如见图 14），Claude 有时会链接到尚未创建的页面。第二轮做梦补上了其中许多缺口。在一项任务中（图 15），做梦发现 wiki 中有九个指向缺失页面的链接，并把它们改指向同一文档的现有页面。它还新增了三个页面，其中包括一个索引，以改进 wiki。

> When building the wikis for the LAB benchmark (as an example, see Figure 14), sometimes Claude would link to pages that hadn’t yet been created. A second dreaming pass closed many of these gaps. On one task (Figure 15), dreaming found nine links to a missing page in the wiki and repointed them to an existing page for the same document. It also added three new pages, including an index, to improve the wiki.

![Two network graphs of a wiki. Before the second pass: 38 entries and 225 links, with nine links from six pages pointing to “escrow-agreement,” a page that doesn’t exist. After: 41 entries and 278 links, with all nine links pointing to “buyer-form-escrow-agreement” and three new pages: index, instructions email, and escalations.](https://assets.claude.com/5f7e61c50360f39ddad5c7188191562a59e12e11.png)

*图 15*

> Figure 15

第二轮做梦前后的 wiki。

> The wiki before and after a second dreaming pass.

### 向后思考，向前展望

> Thinking backward, looking forward

关于如何为 Agent 设计记忆系统，仍有许多开放问题。其中一个是 Claude 应在何时创建记忆。当 Claude 处理一项任务时，它可以写入记忆存储（例如文件夹、文件或数据库），在源头捕捉显著性，并使重要细节立刻可用于后续轮次或会话。但当场记录笔记不可避免地会把 Claude 的注意力从主任务上拉开。相比之下，做梦可以把记忆创建推到后台，但做梦的任何输出未必能立刻被 Claude 取用。

> There are many open questions about how to design memory systems for agents. One is when Claude should create memory. When Claude works on a task, it can write to a memory store (e.g., a folder, file, or database), capturing salience at the source and making important details immediately available for future turns or sessions. But logging notes in the moment inevitably draws Claude’s attention away from its main task. In contrast, dreaming can push memory creation to the background, but any outputs from dreaming may not be immediately accessible to Claude.

另一个问题是如何可靠地保持记忆更新。Claude 可能做出错误预测，或把一开始就错误的规则写入记忆。随着环境变化，记忆也可能漂移并变得无关。做梦是纠正这些错误的一种方式（图 8），但它需要算力。指示 Claude 持续检查*全部*记忆可能并不实际。更重要的或许是让做梦聚焦于可能发生变化的信息，或仔细调整做梦的节奏（例如根据记忆被访问的频率）。

> Another question is how to keep memory reliably up to date. Claude can make incorrect predictions or write rules to memory that are wrong from the start. Memory can also drift and become irrelevant as the environment changes. Dreaming is one way to fix these mistakes (Figure 8), but it requires compute. Directing Claude to continuously check *all* its memories might not be practical. It may be important instead to focus dreaming on information that’s likely to change or to carefully tune the cadence of dreaming (e.g., based on how often memories are accessed).

把交互记录搜索视为 Claude 记忆的基础，也是合理的。把表征（例如 wiki）与搜索结合起来（图 10）有时会有效。但 Claude 需要使用算力来维护记忆表征，并确保它们不会累积错误或幻觉。

> It’s also reasonable to consider transcript search as the foundation of Claude’s memory. Combining representations (e.g., wikis) with search (Figure 10) can sometimes be effective. But Claude needs to use compute to maintain memory representations and make sure they don’t accumulate errors or hallucinations.

尽管 Claude 对显著性的判断已经改善，没有任何模型能真正知道后续轮次会发生什么。做梦给了 Claude 一个机会去*向后*看，并用算力组织记忆、纠正错误，并维护那些让未来会话更容易访问记忆的表征。随着 Claude 能力增强，记忆系统也会演进，而我们在设计 Claude 的记忆系统方面仍有很多要学。

> Even though Claude’s judgment about salience has improved, no model can really know what will happen in future turns. Dreaming gives Claude an opportunity to look *backward* and use compute to organize its memory, correct mistakes, and maintain representations that allow future sessions to access memory more readily. Memory systems will evolve as Claude gets more capable, and we still have a lot to learn about designing Claude’s memory systems.

请参阅我们的实用手册：[开始使用做梦](https://platform.claude.com/cookbook/managed-agents-cma-dreaming-with-a-dynamic-workflow)和[知识 wiki](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/knowledge-wiki)。

> See our cookbooks for [getting started with dreaming](https://platform.claude.com/cookbook/managed-agents-cma-dreaming-with-a-dynamic-workflow) and [knowledge wikis](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/knowledge-wiki).

## 致谢

> Acknowledgments

本文由 Lance Martin 撰写，Caitlin Love、Tom Chivers、Rebecca Hiscott、Jake Eaton 和 Blake Wilson 提供编辑指导。我们感谢 Barry Zhang、Theodora Chu、Daliang Li、Mahesh Murag、Jake Noble、Ravi Trivedi、Tina Vachovsky、Brad Abrams、Henry de Valence、Jeremy Fox、Matt Bell、Allen Li、Chris Gorgolewski、Eugene Yan、Artur Renault、Wei Zhang 和 Kevin Chen 的有益讨论与贡献，并感谢 David Hershey 对 Claude Plays Pokémon 的支持。图表由 Monika Tuchowska 绘制。

> Written by Lance Martin with editorial guidance from Caitlin Love, Tom Chivers, Rebecca Hiscott, Jake Eaton, and Blake Wilson. We’re grateful to Barry Zhang, Theodora Chu, Daliang Li, Mahesh Murag, Jake Noble, Ravi Trivedi, Tina Vachovsky, Brad Abrams, Henry de Valence, Jeremy Fox, Matt Bell, Allen Li, Chris Gorgolewski, Eugene Yan, Artur Renault, Wei Zhang, and Kevin Chen for helpful discussions and contributions, and to David Hershey for Claude Plays Pokémon. Figures by Monika Tuchowska.
