# 构建有效的 Agent

> Building effective agents

Anthropic Engineering · 2024-12-19 · [英文原文](https://www.anthropic.com/research/building-effective-agents) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*说明：本文所述的许多工具生态自 2024 年 12 月以来已经变化。若要了解我们当前的做法，请参阅[我们如何构建 Claude Managed Agents](https://www.anthropic.com/engineering/managed-agents)以及 [Managed Agents 文档](https://platform.claude.com/docs/en/managed-agents/overview)。*

> *Note: Much of the tooling landscape described in this post has changed since December 2024. For our current approach, see [how we built Claude Managed Agents](https://www.anthropic.com/engineering/managed-agents) and the [Managed Agents documentation](https://platform.claude.com/docs/en/managed-agents/overview).*

过去一年，我们与数十个团队合作，在各行业构建大语言模型（LLM）Agent。始终如一的是，最成功的实现并没有使用复杂框架或专用库，而是用简单、可组合的模式来构建。

> Over the past year, we've worked with dozens of teams building large language model (LLM) agents across industries. Consistently, the most successful implementations weren't using complex frameworks or specialized libraries. Instead, they were building with simple, composable patterns.

在本文中，我们分享与客户合作以及自行构建 Agent 的过程中所学到的经验，并为开发者提供关于如何构建有效 Agent 的实用建议。

> In this post, we share what we’ve learned from working with our customers and building agents ourselves, and give practical advice for developers on building effective agents.

## 什么是 Agent？

> What are agents?

「Agent」可以有多种定义。有些客户把 Agent 定义为在较长时间内独立运行、使用各种工具完成复杂任务的完全自主系统。另一些人则用这个词描述遵循预定义工作流的、更具规定性的实现。在 Anthropic，我们把所有这些变体都归为 **Agent 式系统**，但在 **工作流** 与 **Agent** 之间划出一条重要的架构区分：

> "Agent" can be defined in several ways. Some customers define agents as fully autonomous systems that operate independently over extended periods, using various tools to accomplish complex tasks. Others use the term to describe more prescriptive implementations that follow predefined workflows. At Anthropic, we categorize all these variations as **agentic systems**, but draw an important architectural distinction between **workflows** and **agents**:

- **工作流**是通过预定义代码路径来编排 LLM 和工具的系统。<br>**Workflows** are systems where LLMs and tools are orchestrated through predefined code paths.

- **Agent** 则是由 LLM 动态主导自身流程和工具使用、并掌控如何完成任务的系统。<br>**Agents**, on the other hand, are systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks.

下文我们将详细探讨这两类 Agent 式系统。在附录 1（「Agent 实践」）中，我们描述了客户发现使用这类系统特别有价值的两个领域。

> Below, we will explore both types of agentic systems in detail. In Appendix 1 (“Agents in Practice”), we describe two domains where customers have found particular value in using these kinds of systems.

## 何时（以及何时不）使用 Agent

> When (and when not) to use agents

在用 LLM 构建应用时，我们建议找到尽可能简单的方案，只在必要时增加复杂度。这可能意味着根本不构建 Agent 式系统。Agent 式系统往往用延迟和成本换取更好的任务表现，你应当考虑这种权衡何时说得通。

> When building applications with LLMs, we recommend finding the simplest solution possible, and only increasing complexity when needed. This might mean not building agentic systems at all. Agentic systems often trade latency and cost for better task performance, and you should consider when this tradeoff makes sense.

当确实需要更高复杂度时，工作流能为定义明确的任务提供可预测性和一致性；而当需要规模化的灵活性和由模型驱动的决策时，Agent 是更好的选择。不过对许多应用来说，用检索和上下文示例优化单次 LLM 调用通常就足够了。

> When more complexity is warranted, workflows offer predictability and consistency for well-defined tasks, whereas agents are the better option when flexibility and model-driven decision-making are needed at scale. For many applications, however, optimizing single LLM calls with retrieval and in-context examples is usually enough.

## 何时以及如何使用框架

> When and how to use frameworks

有许多框架能让 Agent 式系统更容易实现，包括：

> There are many frameworks that make agentic systems easier to implement, including:

- [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview)；<br>The [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview);

- [AWS 的 Strands Agents SDK](https://strandsagents.com/latest/)；<br>[Strands Agents SDK by AWS](https://strandsagents.com/latest/);

- [Rivet](https://rivet.ironcladapp.com/)，一款拖放式 GUI LLM 工作流构建器；以及<br>[Rivet](https://rivet.ironcladapp.com/), a drag and drop GUI LLM workflow builder; and

- [Vellum](https://www.vellum.ai/)，另一款用于构建和测试复杂工作流的 GUI 工具。<br>[Vellum](https://www.vellum.ai/), another GUI tool for building and testing complex workflows.

这些框架通过简化调用 LLM、定义和解析工具、以及把调用串联起来等标准底层任务，让上手变得容易。然而，它们往往会增加额外的抽象层，可能掩盖底层的 Prompt 和回复，使调试更困难。它们也可能让人在更简单的设置就足够时，仍忍不住增加复杂度。

> These frameworks make it easy to get started by simplifying standard low-level tasks like calling LLMs, defining and parsing tools, and chaining calls together. However, they often create extra layers of abstraction that can obscure the underlying prompts and responses, making them harder to debug. They can also make it tempting to add complexity when a simpler setup would suffice.

我们建议开发者先直接使用 LLM API：许多模式只需几行代码就能实现。如果你确实使用框架，请确保理解底层代码。对底层实现做出错误假设，是客户出错的常见来源。

> We suggest that developers start by using LLM APIs directly: many patterns can be implemented in a few lines of code. If you do use a framework, ensure you understand the underlying code. Incorrect assumptions about what's under the hood are a common source of customer error.

一些示例实现见我们的 [cookbook](https://platform.claude.com/cookbook/patterns-agents-basic-workflows)。

> See our [cookbook](https://platform.claude.com/cookbook/patterns-agents-basic-workflows) for some sample implementations.

## 构建模块、工作流与 Agent

> Building blocks, workflows, and agents

在本节中，我们将探讨在生产中见过的 Agent 式系统常见模式。我们从基础构建模块——增强型 LLM——开始，逐步增加复杂度，从简单的组合式工作流到自主 Agent。

> In this section, we’ll explore the common patterns for agentic systems we’ve seen in production. We'll start with our foundational building block—the augmented LLM—and progressively increase complexity, from simple compositional workflows to autonomous agents.

### 构建模块：增强型 LLM

> Building block: The augmented LLM

Agent 式系统的基本构建模块，是增强了检索、工具和记忆等能力的 LLM。我们当前的模型能够主动使用这些能力——生成自己的搜索查询、选择合适的工具，并决定保留哪些信息。

> The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. Our current models can actively use these capabilities—generating their own search queries, selecting appropriate tools, and determining what information to retain.

![Diagram of the augmented LLM. Input goes into the LLM and produces output; the LLM can query retrieval and receive results, call tools and receive responses, and read from or write to memory.](https://assets.claude.com/bba3d0e7336751fea8440726d52709047334962d.png)

*图 1*

> Figure 1

增强型 LLM

> The augmented LLM

我们建议关注实现中的两个关键方面：让这些能力贴合你的具体用例，并确保它们为你的 LLM 提供简单、文档完善的接口。实现这些增强的方式有很多，其中一种是通过我们最近发布的 [Model Context Protocol](https://www.anthropic.com/news/model-context-protocol)，它让开发者能够通过简单的[客户端实现](https://modelcontextprotocol.io/tutorials/building-a-client#building-mcp-clients)，接入不断增长的第三方工具生态。

> We recommend focusing on two key aspects of the implementation: tailoring these capabilities to your specific use case and ensuring they provide an easy, well-documented interface for your LLM. While there are many ways to implement these augmentations, one approach is through our recently released [Model Context Protocol](https://www.anthropic.com/news/model-context-protocol), which allows developers to integrate with a growing ecosystem of third-party tools with a simple [client implementation](https://modelcontextprotocol.io/tutorials/building-a-client#building-mcp-clients).

在本文其余部分，我们假定每次 LLM 调用都能使用这些增强能力。

> For the remainder of this post, we'll assume each LLM call has access to these augmented capabilities.

### 工作流：Prompt 链

> Workflow: Prompt chaining

Prompt 链把任务分解为一系列步骤，每次 LLM 调用处理上一次的输出。你可以在任何中间步骤加入程序化检查（见下图中的「关卡」），以确保流程仍在正轨上。

> Prompt chaining decomposes a task into a sequence of steps, where each LLM call processes the output of the previous one. You can add programmatic checks (see "gate” in the diagram below) on any intermediate steps to ensure that the process is still on track.

![Diagram of the prompt chaining workflow. Input goes to LLM Call 1; Output 1 passes through a Gate. On pass, it continues to LLM Call 2, then Output 2 to LLM Call 3 and Out. On fail, it exits.](https://assets.claude.com/430f593e41769039c477d3e4d6222dc9ad304816.png)

*图 2*

> Figure 2

Prompt 链工作流

> The prompt chaining workflow

**何时使用这种工作流：** 当任务可以轻松、干净地分解为固定子任务时，这种工作流最为理想。主要目标是用延迟换取更高准确率，让每次 LLM 调用都成为更容易的任务。

> **When to use this workflow:** This workflow is ideal for situations where the task can be easily and cleanly decomposed into fixed subtasks. The main goal is to trade off latency for higher accuracy, by making each LLM call an easier task.

**Prompt 链有用的例子：**

> **Examples where prompt chaining is useful:**

- 生成营销文案，再将其翻译成另一种语言。<br>Generating Marketing copy, then translating it into a different language.

- 撰写文档大纲，检查大纲是否满足某些标准，再根据大纲撰写文档。<br>Writing an outline of a document, checking that the outline meets certain criteria, then writing the document based on the outline.

### 工作流：路由

> Workflow: Routing

路由对输入进行分类，并将其导向专门的后续任务。这种工作流有助于关注点分离，并构建更专门的 Prompt。若没有这种工作流，针对一种输入做优化可能会损害其他输入上的表现。

> Routing classifies an input and directs it to a specialized followup task. This workflow allows for separation of concerns, and building more specialized prompts. Without this workflow, optimizing for one kind of input can hurt performance on other inputs.

![Diagram of the routing workflow. Input goes to an LLM Call Router, which directs it to LLM Call 1, LLM Call 2, or LLM Call 3, then to Out.](https://assets.claude.com/65050af354d6cb7a930735dc3c6f6e693b9385a4.png)

*图 3*

> Figure 3

路由工作流

> The routing workflow

**何时使用这种工作流：** 路由适用于复杂任务，其中存在更适合分开处理的不同类别，并且分类可以由 LLM 或更传统的分类模型/算法准确完成。

> **When to use this workflow:** Routing works well for complex tasks where there are distinct categories that are better handled separately, and where classification can be handled accurately, either by an LLM or a more traditional classification model/algorithm.

**路由有用的例子：**

> **Examples where routing is useful:**

- 把不同类型的客服查询（一般问题、退款请求、技术支持）导向不同的下游流程、Prompt 和工具。<br>Directing different types of customer service queries (general questions, refund requests, technical support) into different downstream processes, prompts, and tools.

- 把简单/常见问题路由到更小、更经济的模型，如 Claude Haiku 4.5，把困难/少见问题路由到能力更强的模型，如 Claude Sonnet 4.5，以优化最佳表现。<br>Routing easy/common questions to smaller, cost-efficient models like Claude Haiku 4.5 and hard/unusual questions to more capable models like Claude Sonnet 4.5 to optimize for best performance.

### 工作流：并行化

> Workflow: Parallelization

LLM 有时可以同时处理一项任务，再以程序方式汇总它们的输出。这种工作流——并行化——主要表现为两种关键变体：

> LLMs can sometimes work simultaneously on a task and have their outputs aggregated programmatically. This workflow, parallelization, manifests in two key variations:

- **分段**：把任务拆成可并行运行的独立子任务。<br>**Sectioning**: Breaking a task into independent subtasks run in parallel.

- **投票：** 多次运行同一任务，以获得多样的输出。<br>**Voting:** Running the same task multiple times to get diverse outputs.

![Diagram of the parallelization workflow. Input is sent simultaneously to LLM Call 1, LLM Call 2, and LLM Call 3; an Aggregator combines the results into Out.](https://assets.claude.com/1ac29508ce49cac6f58ec37dd360982dd618cbaa.png)

*图 4*

> Figure 4

并行化工作流

> The parallelization workflow

**何时使用这种工作流：** 当拆分后的子任务可以并行以提升速度，或需要多个视角或多次尝试以获得更高置信度的结果时，并行化很有效。对于有多项考量的复杂任务，LLM 通常在每项考量由单独的 LLM 调用处理时表现更好，从而能专注于每个具体方面。

> **When to use this workflow:** Parallelization is effective when the divided subtasks can be parallelized for speed, or when multiple perspectives or attempts are needed for higher confidence results. For complex tasks with multiple considerations, LLMs generally perform better when each consideration is handled by a separate LLM call, allowing focused attention on each specific aspect.

**并行化有用的例子：**

> **Examples where parallelization is useful:**

- **分段**：<br>**Sectioning**:

    - 实现护栏：一个模型实例处理用户查询，另一个筛查不当内容或请求。这通常比让同一次 LLM 调用同时处理护栏和核心回复表现更好。<br>Implementing guardrails where one model instance processes user queries while another screens them for inappropriate content or requests. This tends to perform better than having the same LLM call handle both guardrails and the core response.

    - 自动化评测以评估 LLM 表现：每次 LLM 调用评估模型在给定 Prompt 上某一方面的表现。<br>Automating evals for evaluating LLM performance, where each LLM call evaluates a different aspect of the model’s performance on a given prompt.

- **投票**：<br>**Voting**:

    - 审查一段代码是否存在漏洞：若干不同的 Prompt 审查代码，若发现问题则标记。<br>Reviewing a piece of code for vulnerabilities, where several different prompts review and flag the code if they find a problem.

    - 评估给定内容是否不当：多个 Prompt 评估不同方面，或要求不同的投票阈值，以平衡假阳性与假阴性。<br>Evaluating whether a given piece of content is inappropriate, with multiple prompts evaluating different aspects or requiring different vote thresholds to balance false positives and negatives.

### 工作流：编排者-工作者

> Workflow: Orchestrator-workers

在编排者-工作者工作流中，一个中心 LLM 动态拆解任务，把它们委派给工作者 LLM，并综合它们的结果。

> In the orchestrator-workers workflow, a central LLM dynamically breaks down tasks, delegates them to worker LLMs, and synthesizes their results.

![Diagram of the orchestrator-workers workflow. Input goes to an Orchestrator, which assigns work to LLM Call 1, LLM Call 2, and LLM Call 3; a Synthesizer combines the results into Out.](https://assets.claude.com/c8fc5373e187c2e37ab755fac1cf82b3bf366718.png)

*图 5*

> Figure 5

编排者-工作者工作流

> The orchestrator-workers workflow

**何时使用这种工作流：** 这种工作流很适合你无法预测所需子任务的复杂任务（例如在编程中，需要改哪些文件以及每个文件改动的性质，很可能取决于任务本身）。尽管在拓扑上相似，它与并行化的关键区别在于灵活性——子任务并非预先定义，而是由编排者根据具体输入决定。

> **When to use this workflow:** This workflow is well-suited for complex tasks where you can’t predict the subtasks needed (in coding, for example, the number of files that need to be changed and the nature of the change in each file likely depend on the task). Whereas it’s topographically similar, the key difference from parallelization is its flexibility—subtasks aren't pre-defined, but determined by the orchestrator based on the specific input.

**编排者-工作者有用的例子：**

> **Example where orchestrator-workers is useful:**

- 每次都要对多个文件做复杂改动的编程产品。<br>Coding products that make complex changes to multiple files each time.

- 涉及从多个来源收集并分析信息、以寻找可能相关信息的搜索任务。<br>Search tasks that involve gathering and analyzing information from multiple sources for possible relevant information.

### 工作流：评估者-优化者

> Workflow: Evaluator-optimizer

在评估者-优化者工作流中，一次 LLM 调用生成回复，另一次在循环中提供评测和反馈。

> In the evaluator-optimizer workflow, one LLM call generates a response while another provides evaluation and feedback in a loop.

![Diagram of the evaluator-optimizer workflow. Input goes to an LLM Call Generator; the Solution is sent to an LLM Call Evaluator. If accepted, it becomes Out; if rejected, feedback returns to the generator.](https://assets.claude.com/4b2dd710371f70a2380356de4ee3ebbf902f319c.png)

*图 6*

> Figure 6

评估者-优化者工作流

> The evaluator-optimizer workflow

**何时使用这种工作流：** 当我们有清晰的评测标准，并且迭代改进能带来可衡量的价值时，这种工作流特别有效。契合良好的两个迹象是：第一，当人类清楚表达反馈时，LLM 的回复能够得到可证明的改进；第二，LLM 能够提供这类反馈。这类似于人类作者在写出润色文稿时可能经历的迭代写作过程。

> **When to use this workflow:** This workflow is particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value. The two signs of good fit are, first, that LLM responses can be demonstrably improved when a human articulates their feedback; and second, that the LLM can provide such feedback. This is analogous to the iterative writing process a human writer might go through when producing a polished document.

**评估者-优化者有用的例子：**

> **Examples where evaluator-optimizer is useful:**

- 文学翻译：译者 LLM 起初可能捕捉不到其中的细微差别，但评估者 LLM 可以提供有用的批评。<br>Literary translation where there are nuances that the translator LLM might not capture initially, but where an evaluator LLM can provide useful critiques.

- 需要多轮搜索和分析才能收集全面信息的复杂搜索任务，由评估者决定是否有必要继续搜索。<br>Complex search tasks that require multiple rounds of searching and analysis to gather comprehensive information, where the evaluator decides whether further searches are warranted.

### Agent

> Agents

随着 LLM 在关键能力上日趋成熟——理解复杂输入、进行推理和规划、可靠地使用工具，以及从错误中恢复——Agent 正在生产中出现。Agent 的工作始于人类用户的指令，或与人类用户的交互讨论。任务一旦明确，Agent 就会独立规划并运行，必要时再回到人类那里获取进一步信息或判断。在执行过程中，Agent 必须在每一步从环境中获得「真实反馈」（例如工具调用结果或代码执行），以评估自身进展，这一点至关重要。随后，Agent 可以在检查点或遇到阻碍时暂停，等待人类反馈。任务通常在完成后终止，但也常见加入停止条件（例如最大迭代次数）以保持控制。

> Agents are emerging in production as LLMs mature in key capabilities—understanding complex inputs, engaging in reasoning and planning, using tools reliably, and recovering from errors. Agents begin their work with either a command from, or interactive discussion with, the human user. Once the task is clear, agents plan and operate independently, potentially returning to the human for further information or judgement. During execution, it's crucial for the agents to gain “ground truth” from the environment at each step (such as tool call results or code execution) to assess its progress. Agents can then pause for human feedback at checkpoints or when encountering blockers. The task often terminates upon completion, but it’s also common to include stopping conditions (such as a maximum number of iterations) to maintain control.

Agent 可以处理复杂任务，但其实现往往很直接。它们通常只是在循环中根据环境反馈使用工具的 LLM。因此，清晰、审慎地设计工具集及其文档至关重要。我们在附录 2（「对工具做 Prompt 工程」）中进一步阐述工具开发的最佳实践。

> Agents can handle sophisticated tasks, but their implementation is often straightforward. They are typically just LLMs using tools based on environmental feedback in a loop. It is therefore crucial to design toolsets and their documentation clearly and thoughtfully. We expand on best practices for tool development in Appendix 2 ("Prompt Engineering your Tools").

![Diagram of an autonomous agent. A Human interacts with an LLM Call; the LLM Call takes Action on the Environment and receives Feedback, and can also Stop.](https://assets.claude.com/ecba32d35b19d94e892c3c89c3bf59b130e25eb0.png)

*图 7*

> Figure 7

自主 Agent

> Autonomous agent

**何时使用 Agent：** Agent 可用于开放式问题，这类问题难以或无法预测所需步骤数，也无法硬编码固定路径。LLM 可能会运行很多轮，你必须对其决策有一定程度的信任。Agent 的自主性使它们非常适合在可信环境中规模化处理任务。

> **When to use agents:** Agents can be used for open-ended problems where it’s difficult or impossible to predict the required number of steps, and where you can’t hardcode a fixed path. The LLM will potentially operate for many turns, and you must have some level of trust in its decision-making. Agents' autonomy makes them ideal for scaling tasks in trusted environments.

Agent 的自主性意味着更高的成本，以及错误不断累积的可能。我们建议在沙箱环境中进行充分测试，并配合适当的护栏。

> The autonomous nature of agents means higher costs, and the potential for compounding errors. We recommend extensive testing in sandboxed environments, along with the appropriate guardrails.

**Agent 有用的例子：**

> **Examples where agents are useful:**

以下例子来自我们自己的实现：

> The following examples are from our own implementations:

- 一个用于解决 [SWE-bench 任务](https://www.anthropic.com/research/swe-bench-sonnet) 的编程 Agent，这些任务需要根据任务描述编辑许多文件；<br>A coding Agent to resolve [SWE-bench tasks](https://www.anthropic.com/research/swe-bench-sonnet), which involve edits to many files based on a task description;

- 我们的[「计算机使用」参考实现](https://github.com/anthropics/anthropic-quickstarts/tree/main/computer-use-demo)，其中 Claude 使用计算机完成任务。<br>Our [“computer use” reference implementation](https://github.com/anthropics/anthropic-quickstarts/tree/main/computer-use-demo), where Claude uses a computer to accomplish tasks.

![Diagram of the high-level flow of a coding agent. A Human sends a Query through the Interface and clarifies or refines with the LLM until the task is clear; the LLM searches files, writes code, and tests until tests pass, then returns Complete through the Interface for Display.](https://assets.claude.com/41f764808903bc7f18215b43f04e3ed4fc72e2ca.png)

*图 8*

> Figure 8

编程 Agent 的高层流程

> High-level flow of a coding agent

## 组合并定制这些模式

> Combining and customizing these patterns

这些构建模块并非规定性的。它们是开发者可以塑造和组合、以适应不同用例的常见模式。与任何 LLM 功能一样，成功的关键是衡量表现并迭代实现。再说一遍：你应当*只*在复杂度确实能改善最终结果时才考虑增加它。

> These building blocks aren't prescriptive. They're common patterns that developers can shape and combine to fit different use cases. The key to success, as with any LLM features, is measuring performance and iterating on implementations. To repeat: you should consider adding complexity *only* when it demonstrably improves outcomes.

## 总结

> Summary

在 LLM 领域取得成功，并不在于构建最精密的系统，而在于构建适合你需求的*正确*系统。从简单的 Prompt 开始，用全面的评测优化它们，只在更简单的方案不够时才加入多步 Agent 式系统。

> Success in the LLM space isn't about building the most sophisticated system. It's about building the *right* system for your needs. Start with simple prompts, optimize them with comprehensive evaluation, and add multi-step agentic systems only when simpler solutions fall short.

在实现 Agent 时，我们尽量遵循三条核心原则：

> When implementing agents, we try to follow three core principles:

1. 在 Agent 设计中保持**简单**。<br>Maintain **simplicity** in your agent's design.

2. 通过明确展示 Agent 的规划步骤，优先保证**透明**。<br>Prioritize **transparency** by explicitly showing the agent’s planning steps.

3. 通过充分的工具**文档与测试**，精心打造 Agent-计算机接口（ACI）。<br>Carefully craft your agent-computer interface (ACI) through thorough tool **documentation and testing**.

框架可以帮助你快速上手，但在走向生产时，不要犹豫减少抽象层并用基础组件构建。遵循这些原则，你可以创建不仅强大，而且可靠、可维护、并被用户信任的 Agent。

> Frameworks can help you get started quickly, but don't hesitate to reduce abstraction layers and build with basic components as you move to production. By following these principles, you can create agents that are not only powerful but also reliable, maintainable, and trusted by their users.

## 附录 1：Agent 实践

> Appendix 1: Agents in practice

我们与客户的合作揭示了 AI Agent 的两个特别有前景的应用，它们展示了上文所讨论模式的实用价值。这两个应用都说明，对于既需要对话也需要行动、有清晰成功标准、能形成反馈循环，并纳入有意义的人类监督的任务，Agent 能带来最大价值。

> Our work with customers has revealed two particularly promising applications for AI agents that demonstrate the practical value of the patterns discussed above. Both applications illustrate how agents add the most value for tasks that require both conversation and action, have clear success criteria, enable feedback loops, and integrate meaningful human oversight.

### A. 客户支持

> A. Customer support

客户支持把熟悉的聊天机器人界面，与通过工具集成获得的增强能力结合起来。这对更开放式的 Agent 来说是天然契合，因为：

> Customer support combines familiar chatbot interfaces with enhanced capabilities through tool integration. This is a natural fit for more open-ended agents because:

- 支持交互自然遵循对话流程，同时需要访问外部信息和行动；<br>Support interactions naturally follow a conversation flow while requiring access to external information and actions;

- 可以集成工具以拉取客户数据、订单历史和知识库文章；<br>Tools can be integrated to pull customer data, order history, and knowledge base articles;

- 发放退款或更新工单等行动可以程序化处理；以及<br>Actions such as issuing refunds or updating tickets can be handled programmatically; and

- 成功可以通过用户定义的解决结果清晰衡量。<br>Success can be clearly measured through user-defined resolutions.

已有多家公司通过按用量计费的模式证明了这一做法的可行性：只对成功解决的问题收费，这表明它们对其 Agent 的有效性有信心。

> Several companies have demonstrated the viability of this approach through usage-based pricing models that charge only for successful resolutions, showing confidence in their agents' effectiveness.

### B. 编程 Agent

> B. Coding agents

软件开发领域已展现出 LLM 功能的显著潜力，能力从代码补全演进到自主解决问题。Agent 特别有效，因为：

> The software development space has shown remarkable potential for LLM features, with capabilities evolving from code completion to autonomous problem-solving. Agents are particularly effective because:

- 代码方案可以通过自动化测试验证；<br>Code solutions are verifiable through automated tests;

- Agent 可以用测试结果作为反馈来迭代方案；<br>Agents can iterate on solutions using test results as feedback;

- 问题空间定义明确且结构清晰；以及<br>The problem space is well-defined and structured; and

- 输出质量可以客观衡量。<br>Output quality can be measured objectively.

在我们自己的实现中，Agent 现在仅凭 pull request 描述，就能解决 [SWE-bench Verified](https://www.anthropic.com/research/swe-bench-sonnet) 基准中的真实 GitHub issue。然而，尽管自动化测试有助于验证功能，人工审查对于确保方案符合更广泛的系统要求仍然至关重要。

> In our own implementation, agents can now solve real GitHub issues in the [SWE-bench Verified](https://www.anthropic.com/research/swe-bench-sonnet) benchmark based on the pull request description alone. However, whereas automated testing helps verify functionality, human review remains crucial for ensuring solutions align with broader system requirements.

## 附录 2：对工具做 Prompt 工程

> Appendix 2: Prompt engineering your tools

无论你在构建哪种 Agent 式系统，工具都很可能是 Agent 的重要组成部分。[工具](https://www.anthropic.com/news/tool-use-ga)使 Claude 能够通过在我们的 API 中指定其确切结构和定义，与外部服务和 API 交互。当 Claude 回复时，如果它计划调用工具，API 回复中会包含一个[工具使用块](https://docs.anthropic.com/en/docs/build-with-claude/tool-use#example-api-response-with-a-tool-use-content-block)。工具定义和规格应当得到与整体 Prompt 同等的 Prompt 工程关注。在这篇简短附录中，我们说明如何对工具做 Prompt 工程。

> No matter which agentic system you're building, tools will likely be an important part of your agent. [Tools](https://www.anthropic.com/news/tool-use-ga) enable Claude to interact with external services and APIs by specifying their exact structure and definition in our API. When Claude responds, it will include a [tool use block](https://docs.anthropic.com/en/docs/build-with-claude/tool-use#example-api-response-with-a-tool-use-content-block) in the API response if it plans to invoke a tool. Tool definitions and specifications should be given just as much prompt engineering attention as your overall prompts. In this brief appendix, we describe how to prompt engineer your tools.

指定同一行动往往有多种方式。例如，你可以通过写 diff，或重写整个文件来指定文件编辑。对于结构化输出，你可以在 markdown 或 JSON 中返回代码。在软件工程中，这类差异是表面的，可以无损地从一种转换成另一种。然而，有些格式对 LLM 来说比其他格式难写得多。写 diff 需要在写出新代码之前，就知道块头中有多少行正在变化。在 JSON 中写代码（相比 markdown）需要对换行和引号做额外转义。

> There are often several ways to specify the same action. For instance, you can specify a file edit by writing a diff, or by rewriting the entire file. For structured output, you can return code inside markdown or inside JSON. In software engineering, differences like these are cosmetic and can be converted losslessly from one to the other. However, some formats are much more difficult for an LLM to write than others. Writing a diff requires knowing how many lines are changing in the chunk header before the new code is written. Writing code inside JSON (compared to markdown) requires extra escaping of newlines and quotes.

我们对决定工具格式的建议如下：

> Our suggestions for deciding on tool formats are the following:

- 给模型足够的 Token，让它在把自己写进死角之前先「思考」。<br>Give the model enough tokens to "think" before it writes itself into a corner.

- 让格式接近模型在互联网文本中自然见过的样子。<br>Keep the format close to what the model has seen naturally occurring in text on the internet.

- 确保没有格式「开销」，例如必须准确计数数千行代码，或对它写出的任何代码做字符串转义。<br>Make sure there's no formatting "overhead" such as having to keep an accurate count of thousands of lines of code, or string-escaping any code it writes.

一条经验法则是：想想投入人机接口（HCI）的精力有多少，并计划在创建良好的 *Agent*-计算机接口（ACI）上投入同样多的精力。以下是一些做法上的想法：

> One rule of thumb is to think about how much effort goes into human-computer interfaces (HCI), and plan to invest just as much effort in creating good *agent*-computer interfaces (ACI). Here are some thoughts on how to do so:

- 设身处地为模型着想。根据描述和参数，这个工具的用法是否一目了然，还是你需要仔细思考？如果是后者，模型很可能也一样。好的工具定义通常包括用法示例、边界情况、输入格式要求，以及与其他工具的清晰边界。<br>Put yourself in the model's shoes. Is it obvious how to use this tool, based on the description and parameters, or would you need to think carefully about it? If so, then it’s probably also true for the model. A good tool definition often includes example usage, edge cases, input format requirements, and clear boundaries from other tools.

- 如何更改参数名称或描述，让事情更明显？把这当作给团队里初级开发者写一份出色的 docstring。在使用许多相似工具时，这一点尤其重要。<br>How can you change parameter names or descriptions to make things more obvious? Think of this as writing a great docstring for a junior developer on your team. This is especially important when using many similar tools.

- 测试模型如何使用你的工具：在我们的 [workbench](https://console.anthropic.com/workbench) 中运行许多示例输入，看看模型会犯哪些错误，并迭代。<br>Test how the model uses your tools: Run many example inputs in our [workbench](https://console.anthropic.com/workbench) to see what mistakes the model makes, and iterate.

- 对工具做 [Poka-yoke](https://en.wikipedia.org/wiki/Poka-yoke)（防错）。更改参数，使犯错变得更难。<br>[Poka-yoke](https://en.wikipedia.org/wiki/Poka-yoke) your tools. Change the arguments so that it is harder to make mistakes.

在为我们的 [SWE-bench](https://www.anthropic.com/research/swe-bench-sonnet) Agent 构建过程中，我们实际上花在优化工具上的时间比花在整体 Prompt 上的更多。例如，我们发现，当 Agent 离开根目录之后，模型会在使用相对文件路径的工具上犯错。为解决这个问题，我们把工具改成始终要求绝对文件路径——结果发现模型能完美地使用这种方式。

> While building our agent for [SWE-bench](https://www.anthropic.com/research/swe-bench-sonnet), we actually spent more time optimizing our tools than the overall prompt. For example, we found that the model would make mistakes with tools using relative filepaths after the agent had moved out of the root directory. To fix this, we changed the tool to always require absolute filepaths—and we found that the model used this method flawlessly.

## 致谢

> Acknowledgments

作者：Erik S. 和 Barry Zhang。这项工作借鉴了我们在 Anthropic 构建 Agent 的经验，以及客户分享的宝贵见解，我们深表感激。

> Written by Erik S. and Barry Zhang. This work draws upon our experiences building agents at Anthropic and the valuable insights shared by our customers, for which we're deeply grateful.
