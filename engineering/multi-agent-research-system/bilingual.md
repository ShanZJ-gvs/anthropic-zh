# 我们如何构建多 Agent 研究系统

> How we built our multi-agent research system

Anthropic Engineering · 2025-06-13 · [英文原文](https://www.anthropic.com/research/multi-agent-research-system) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

Claude 现已具备 [Research 能力](https://www.anthropic.com/news/research)，可以在网页、Google Workspace 以及各类集成中进行搜索，以完成复杂任务。

> Claude now has [Research capabilities](https://www.anthropic.com/news/research) that allow it to search across the web, Google Workspace, and any integrations to accomplish complex tasks.

这套多 Agent 系统从原型走到生产的过程，让我们在系统架构、工具设计和 Prompt 工程方面学到了关键经验。多 Agent 系统由多个 Agent（在循环中自主使用工具的 LLM）协同工作组成。我们的 Research 功能包含一个 Agent：它根据用户查询规划研究过程，然后使用工具创建并行 Agent，同时搜索信息。多 Agent 系统会在 Agent 协调、评测和可靠性方面引入新的挑战。

> The journey of this multi-agent system from prototype to production taught us critical lessons about system architecture, tool design, and prompt engineering. A multi-agent system consists of multiple agents (LLMs autonomously using tools in a loop) working together. Our Research feature involves an agent that plans a research process based on user queries, and then uses tools to create parallel agents that search for information simultaneously. Systems with multiple agents introduce new challenges in agent coordination, evaluation, and reliability.

本文拆解了对我们行之有效的原则——我们希望你在构建自己的多 Agent 系统时也能用上它们。

> This post breaks down the principles that worked for us—we hope you'll find them useful to apply when building your own multi-agent systems.

## 多 Agent 系统的优势

> Benefits of a multi-agent system

研究工作涉及开放式问题，事先很难预测所需步骤。你无法为探索复杂主题硬编码一条固定路径，因为这一过程本质上是动态且路径依赖的。人们做研究时，往往会根据发现不断更新方法，并跟进调查过程中出现的线索。

> Research work involves open-ended problems where it’s very difficult to predict the required steps in advance. You can’t hardcode a fixed path for exploring complex topics, as the process is inherently dynamic and path-dependent. When people conduct research, they tend to continuously update their approach based on discoveries, following leads that emerge during investigation.

这种不可预测性使 AI Agent 特别适合研究任务。研究需要在调查展开时灵活转向，或探索旁支关联。模型必须自主运行许多轮，根据中间发现决定要推进哪些方向。线性的、一次性流水线无法处理这些任务。

> This unpredictability makes AI agents particularly well-suited for research tasks. Research demands the flexibility to pivot or explore tangential connections as the investigation unfolds. The model must operate autonomously for many turns, making decisions about which directions to pursue based on intermediate findings. A linear, one-shot pipeline cannot handle these tasks.

搜索的本质是压缩：从庞大语料中提炼洞见。Subagent 通过在各自的上下文窗口中并行运作来促进压缩，同时探索问题的不同方面，再把最重要的 Token 浓缩后交给主导研究 Agent。每个 Subagent 还提供关注点分离——不同的工具、Prompt 和探索轨迹——从而降低路径依赖，并支持彻底、独立的调查。

> The essence of search is compression: distilling insights from a vast corpus. Subagents facilitate compression by operating in parallel with their own context windows, exploring different aspects of the question simultaneously before condensing the most important tokens for the lead research agent. Each subagent also provides separation of concerns—distinct tools, prompts, and exploration trajectories—which reduces path dependency and enables thorough, independent investigations.

一旦智能达到某个阈值，多 Agent 系统就成为扩展性能的重要方式。例如，尽管过去 100,000 年里个体人类变得更聪明，人类社会在信息时代却因为*集体*智能和协调能力而变得*指数级*更有能力。即便是具备通用智能的 Agent，作为个体运作时也会面临极限；成组的 Agent 能完成的事情要多得多。

> Once intelligence reaches a threshold, multi-agent systems become a vital way to scale performance. For instance, although individual humans have become more intelligent in the last 100,000 years, human societies have become *exponentially* more capable in the information age because of our *collective* intelligence and ability to coordinate. Even generally-intelligent agents face limits when operating as individuals; groups of agents can accomplish far more.

我们的内部评测显示，多 Agent 研究系统尤其擅长需要同时沿多个独立方向推进的广度优先查询。我们发现，以 Claude Opus 4 为主导 Agent、以 Claude Sonnet 4 为 Subagent 的多 Agent 系统，在我们的内部研究评测上比单 Agent 的 Claude Opus 4 高出 90.2%。例如，当被要求找出信息技术类 S&P 500 公司的全部董事会成员时，多 Agent 系统通过把任务分解给 Subagent 找到了正确答案，而单 Agent 系统则在缓慢的顺序搜索中未能找到答案。

> Our internal evaluations show that multi-agent research systems excel especially for breadth-first queries that involve pursuing multiple independent directions simultaneously. We found that a multi-agent system with Claude Opus 4 as the lead agent and Claude Sonnet 4 subagents outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval. For example, when asked to identify all the board members of the companies in the Information Technology S&P 500, the multi-agent system found the correct answers by decomposing this into tasks for subagents, while the single agent system failed to find the answer with slow, sequential searches.

多 Agent 系统之所以有效，主要是因为它们有助于投入足够的 Token 来解决问题。在我们的分析中，三个因素解释了 [BrowseComp](https://openai.com/index/browsecomp/) 评测（该评测测试浏览型 Agent 定位难以查找信息的能力）中 95% 的性能方差。我们发现，仅 Token 用量本身就能解释 80% 的方差，另外两个解释因素是工具调用次数和模型选择。这一发现验证了我们的架构：把工作分配给具有独立上下文窗口的 Agent，从而为并行推理增加更多容量。最新的 Claude 模型对 Token 使用起到巨大的效率倍增作用，因为升级到 Claude Sonnet 4 带来的性能提升，大于在 Claude Sonnet 3.7 上把 Token 预算翻倍。对于超出单个 Agent 极限的任务，多 Agent 架构能有效扩展 Token 用量。

> Multi-agent systems work mainly because they help spend enough tokens to solve the problem. In our analysis, three factors explained 95% of the performance variance in the [BrowseComp](https://openai.com/index/browsecomp/) evaluation (which tests the ability of browsing agents to locate hard-to-find information). We found that token usage by itself explains 80% of the variance, with the number of tool calls and the model choice as the two other explanatory factors. This finding validates our architecture that distributes work across agents with separate context windows to add more capacity for parallel reasoning. The latest Claude models act as large efficiency multipliers on token use, as upgrading to Claude Sonnet 4 is a larger performance gain than doubling the token budget on Claude Sonnet 3.7. Multi-agent architectures effectively scale token usage for tasks that exceed the limits of single agents.

也有缺点：在实践中，这些架构消耗 Token 很快。在我们的数据中，Agent 通常比聊天交互多用约 4× 的 Token，多 Agent 系统则比聊天多用约 15×。要从经济上可行，多 Agent 系统需要任务价值足够高，足以支付性能提升的成本。此外，有些领域要求所有 Agent 共享同一上下文，或 Agent 之间存在许多依赖，目前并不适合多 Agent 系统。例如，大多数编程任务中真正可并行的任务比研究更少，而且 LLM Agent 还不擅长实时协调其他 Agent 并向其委派。我们发现，多 Agent 系统擅长那些涉及大量并行化、信息量超出单个上下文窗口、以及需要对接众多复杂工具的高价值任务。

> There is a downside: in practice, these architectures burn through tokens fast. In our data, agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats. For economic viability, multi-agent systems require tasks where the value of the task is high enough to pay for the increased performance. Further, some domains that require all agents to share the same context or involve many dependencies between agents are not a good fit for multi-agent systems today. For instance, most coding tasks involve fewer truly parallelizable tasks than research, and LLM agents are not yet great at coordinating and delegating to other agents in real time. We’ve found that multi-agent systems excel at valuable tasks that involve heavy parallelization, information that exceeds single context windows, and interfacing with numerous complex tools.

## Research 架构概览

> Architecture overview for Research

我们的 Research 系统采用带有编排者-工作者模式的多 Agent 架构：主导 Agent 协调整个过程，同时把任务委派给并行运作的专用 Subagent。

> Our Research system uses a multi-agent architecture with an orchestrator-worker pattern, where a lead agent coordinates the process while delegating to specialized subagents that operate in parallel.

![架构图：Claude.ai 聊天中的用户请求进入多 Agent 研究系统。主导 Agent（编排者）连接 Memory、Citations Subagent 和三个 Search Subagent，并返回最终报告。](https://assets.claude.com/1198befc0b33726c45692ac40f764022f4de1bf2.png)

多 Agent 架构的实际运作：用户查询流经主导 Agent，由其创建专用 Subagent，并行搜索不同方面。

> The multi-agent architecture in action: user queries flow through a lead agent that creates specialized subagents to search for different aspects in parallel.

当用户提交查询时，主导 Agent 会分析查询、制定策略，并派生 Subagent 同时探索不同方面。如上图所示，Subagent 充当智能过滤器：它们迭代使用搜索工具收集信息——在此例中是 2025 年的 AI Agent 公司——然后把公司列表返回给主导 Agent，以便其汇总最终答案。

> When a user submits a query, the lead agent analyzes it, develops a strategy, and spawns subagents to explore different aspects simultaneously. As shown in the diagram above, the subagents act as intelligent filters by iteratively using search tools to gather information, in this case on AI agent companies in 2025, and then returning a list of companies to the lead agent so it can compile a final answer.

使用检索增强生成（RAG）的传统方法采用静态检索。也就是说，它们取出与输入查询最相似的一组文本块，并用这些文本块生成回复。相比之下，我们的架构使用多步搜索，动态查找相关信息，适应新发现，并分析结果以形成高质量答案。

> Traditional approaches using Retrieval Augmented Generation (RAG) use static retrieval. That is, they fetch some set of chunks that are most similar to an input query and use these chunks to generate a response. In contrast, our architecture uses a multi-step search that dynamically finds relevant information, adapts to new findings, and analyzes results to formulate high-quality answers.

![多 Agent 系统流程图：User 向 System 发送查询后，LeadResearcher 进入迭代研究过程，与 Memory、Subagent1 和 Subagent2 协作，再由 CitationAgent 插入引用并返回带引用的研究结果。](https://assets.claude.com/3bde53c9578d74f6e05c3e515e20b910c5a8c20a.png)

流程图，展示我们多 Agent Research 系统的完整工作流。当用户提交查询时，系统会创建一个 LeadResearcher Agent，进入迭代研究过程。LeadResearcher 首先思考方法，并把计划保存到 Memory 中以持久化上下文，因为如果上下文窗口超过 200,000 个 Token，内容会被截断，而保留计划十分重要。随后它创建带有具体研究任务的专用 Subagent（此处展示了两个，但数量可以是任意的）。每个 Subagent 独立执行网页搜索，使用[交错思考](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking#interleaved-thinking)评估工具结果，并把发现返回给 LeadResearcher。LeadResearcher 综合这些结果，并决定是否需要更多研究——如果需要，它可以创建额外的 Subagent 或完善策略。一旦收集到足够信息，系统退出研究循环，把全部发现交给 CitationAgent；后者处理文档和研究报告，以确定引用的具体位置。这确保所有主张都正确归因于其来源。最终带有引用的研究结果随后返回给用户。

> Process diagram showing the complete workflow of our multi-agent Research system. When a user submits a query, the system creates a LeadResearcher agent that enters an iterative research process. The LeadResearcher begins by thinking through the approach and saving its plan to Memory to persist the context, since if the context window exceeds 200,000 tokens it will be truncated and it is important to retain the plan. It then creates specialized Subagents (two are shown here, but it can be any number) with specific research tasks. Each Subagent independently performs web searches, evaluates tool results using [interleaved thinking](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking#interleaved-thinking), and returns findings to the LeadResearcher. The LeadResearcher synthesizes these results and decides whether more research is needed—if so, it can create additional subagents or refine its strategy. Once sufficient information is gathered, the system exits the research loop and passes all findings to a CitationAgent, which processes the documents and research report to identify specific locations for citations. This ensures all claims are properly attributed to their sources. The final research results, complete with citations, are then returned to the user.

## 面向研究 Agent 的 Prompt 工程与评测

> Prompt engineering and evaluations for research agents

多 Agent 系统与单 Agent 系统有关键差异，其中包括协调复杂度的迅速增长。早期 Agent 会犯这样的错误：为简单查询派生 50 个 Subagent、在网上无休止地搜寻并不存在的来源，以及用过多更新互相干扰。由于每个 Agent 都由 Prompt 引导，Prompt 工程是我们改进这些行为的主要杠杆。以下是我们在为 Agent 编写 Prompt 时学到的一些原则：

> Multi-agent systems have key differences from single-agent systems, including a rapid growth in coordination complexity. Early agents made errors like spawning 50 subagents for simple queries, scouring the web endlessly for nonexistent sources, and distracting each other with excessive updates. Since each agent is steered by a prompt, prompt engineering was our primary lever for improving these behaviors. Below are some principles we learned for prompting agents:

1. **像你的 Agent 一样思考。** 要迭代 Prompt，你必须理解它们的效果。为此，我们用系统中完全相同的 Prompt 和工具，在 [Console](https://console.anthropic.com/) 中构建了模拟，然后逐步观察 Agent 的工作。这立刻揭示了失败模式：Agent 在已经有足够结果时仍继续、使用过于冗长的搜索查询，或选错工具。有效的 Prompt 编写依赖于建立对 Agent 的准确心智模型，这能让影响最大的改动变得显而易见。<br>**Think like your agents.** To iterate on prompts, you must understand their effects. To help us do this, we built simulations using our [Console](https://console.anthropic.com/) with the exact prompts and tools from our system, then watched agents work step-by-step. This immediately revealed failure modes: agents continuing when they already had sufficient results, using overly verbose search queries, or selecting incorrect tools. Effective prompting relies on developing an accurate mental model of the agent, which can make the most impactful changes obvious.

2. **教会编排者如何委派。** 在我们的系统中，主导 Agent 把查询分解为子任务，并向 Subagent 描述它们。每个 Subagent 都需要目标、输出格式、关于所用工具和来源的指导，以及清晰的任务边界。没有详细的任务描述，Agent 会重复劳动、留下缺口，或找不到必要信息。我们一开始允许主导 Agent 给出简单、简短的指令，例如“研究半导体短缺”，但发现这些指令往往模糊到 Subagent 会误解任务，或与其他 Agent 执行完全相同的搜索。例如，一个 Subagent 去探索 2021 年的汽车芯片危机，而另外 2 个则重复调查当前 2025 年的供应链，没有形成有效分工。<br>**Teach the orchestrator how to delegate.** In our system, the lead agent decomposes queries into subtasks and describes them to subagents. Each subagent needs an objective, an output format, guidance on the tools and sources to use, and clear task boundaries. Without detailed task descriptions, agents duplicate work, leave gaps, or fail to find necessary information. We started by allowing the lead agent to give simple, short instructions like 'research the semiconductor shortage,' but found these instructions often were vague enough that subagents misinterpreted the task or performed the exact same searches as other agents. For instance, one subagent explored the 2021 automotive chip crisis while 2 others duplicated work investigating current 2025 supply chains, without an effective division of labor.

3. **让投入与查询复杂度相匹配。** Agent 很难判断不同任务应投入多少努力，因此我们把扩展规则写入 Prompt。简单的事实查找只需 1 个 Agent 和 3-10 次工具调用，直接比较可能需要 2-4 个 Subagent、每个进行 10-15 次调用，而复杂研究可能使用超过 10 个 Subagent，并明确划分职责。这些明确指引帮助主导 Agent 高效分配资源，并防止在简单查询上过度投入——这是我们早期版本中常见的失败模式。<br>**Scale effort to query complexity.** Agents struggle to judge appropriate effort for different tasks, so we embedded scaling rules in the prompts. Simple fact-finding requires just 1 agent with 3-10 tool calls, direct comparisons might need 2-4 subagents with 10-15 calls each, and complex research might use more than 10 subagents with clearly divided responsibilities. These explicit guidelines help the lead agent allocate resources efficiently and prevent overinvestment in simple queries, which was a common failure mode in our early versions.

4. **工具设计与选择至关重要。** Agent 与工具的接口，与人机接口同样关键。使用正确的工具是高效的——而且往往是严格必要的。例如，一个 Agent 若在网上搜索只存在于 Slack 中的上下文，从一开始就注定失败。借助让模型访问外部工具的 [MCP 服务器](https://modelcontextprotocol.io/introduction)，这个问题会进一步加剧，因为 Agent 会遇到从未见过、描述质量参差不齐的工具。我们给 Agent 明确的启发式规则：例如，先检查所有可用工具，让工具使用与用户意图匹配，用网页搜索做广泛的外部探索，或优先使用专用工具而非通用工具。糟糕的工具描述可能把 Agent 引向完全错误的路径，因此每个工具都需要独特用途和清晰描述。<br>**Tool design and selection are critical.** Agent-tool interfaces are as critical as human-computer interfaces. Using the right tool is efficient—often, it’s strictly necessary. For instance, an agent searching the web for context that only exists in Slack is doomed from the start. With [MCP servers](https://modelcontextprotocol.io/introduction) that give the model access to external tools, this problem compounds, as agents encounter unseen tools with descriptions of wildly varying quality. We gave our agents explicit heuristics: for example, examine all available tools first, match tool usage to user intent, search the web for broad external exploration, or prefer specialized tools over generic ones. Bad tool descriptions can send agents down completely wrong paths, so each tool needs a distinct purpose and a clear description.

5. **让 Agent 自我改进**。我们发现 Claude 4 模型可以成为出色的 Prompt 工程师。当给定一个 Prompt 和一种失败模式时，它们能够诊断 Agent 失败的原因并提出改进建议。我们甚至创建了一个工具测试 Agent——当给定一个有缺陷的 MCP 工具时，它会尝试使用该工具，然后重写工具描述以避免失败。通过数十次测试该工具，这个 Agent 发现了关键细节和缺陷。这一改进工具易用性的过程，使后续使用新描述的 Agent 任务完成时间减少了 40%，因为它们能够避免大多数错误。<br>**Let agents improve themselves**. We found that the Claude 4 models can be excellent prompt engineers. When given a prompt and a failure mode, they are able to diagnose why the agent is failing and suggest improvements. We even created a tool-testing agent—when given a flawed MCP tool, it attempts to use the tool and then rewrites the tool description to avoid failures. By testing the tool dozens of times, this agent found key nuances and bugs. This process for improving tool ergonomics resulted in a 40% decrease in task completion time for future agents using the new description, because they were able to avoid most mistakes.

6. **先宽后窄。** 搜索策略应模仿人类专家的研究方式：先探索全貌，再深入细节。Agent 往往默认使用过长、过于具体、返回结果很少的查询。我们通过提示 Agent 从简短、宽泛的查询开始，评估现有信息，再逐步收窄焦点，来纠正这一倾向。<br>**Start wide, then narrow down.** Search strategy should mirror expert human research: explore the landscape before drilling into specifics. Agents often default to overly long, specific queries that return few results. We counteracted this tendency by prompting agents to start with short, broad queries, evaluate what’s available, then progressively narrow focus.

7. **引导思考过程。** [扩展思考模式](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking)会让 Claude 在可见的思考过程中输出额外 Token，它可以充当可控的草稿本。主导 Agent 用思考来规划方法，评估哪些工具适合任务、判断查询复杂度和 Subagent 数量，并定义每个 Subagent 的角色。我们的测试表明，扩展思考改善了指令遵循、推理和效率。Subagent 也会先做规划，然后在工具结果之后使用[交错思考](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking#interleaved-thinking)，以评估质量、识别缺口并完善下一次查询。这使 Subagent 更能适应任何任务。<br>**Guide the thinking process.** [Extended thinking mode](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking), which leads Claude to output additional tokens in a visible thinking process, can serve as a controllable scratchpad. The lead agent uses thinking to plan its approach, assessing which tools fit the task, determining query complexity and subagent count, and defining each subagent’s role. Our testing showed that extended thinking improved instruction-following, reasoning, and efficiency. Subagents also plan, then use [interleaved thinking](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking#interleaved-thinking) after tool results to evaluate quality, identify gaps, and refine their next query. This makes subagents more effective in adapting to any task.

8. **并行工具调用改变速度与性能。** 复杂研究任务自然涉及探索许多来源。我们早期的 Agent 执行顺序搜索，速度慢得令人痛苦。为了提速，我们引入了两种并行化：（1）主导 Agent 并行而非串行地启动 3-5 个 Subagent；（2）Subagent 并行使用 3 个以上工具。这些改动使复杂查询的研究时间最多缩短 90%，让 Research 能在几分钟而非几小时内完成更多工作，同时覆盖比其他系统更多的信息。<br>**Parallel tool calling transforms speed and performance.** Complex research tasks naturally involve exploring many sources. Our early agents executed sequential searches, which was painfully slow. For speed, we introduced two kinds of parallelization: (1) the lead agent spins up 3-5 subagents in parallel rather than serially; (2) the subagents use 3+ tools in parallel. These changes cut research time by up to 90% for complex queries, allowing Research to do more work in minutes instead of hours while covering more information than other systems.

我们的 Prompt 策略侧重于灌输良好的启发式，而不是僵硬的规则。我们研究了熟练人类如何处理研究任务，并把这些策略编码进 Prompt——例如把难题分解为更小的任务、仔细评估来源质量、根据新信息调整搜索方法，以及识别何时应聚焦深度（详细调查一个主题）还是广度（并行探索许多主题）。我们还通过设置明确护栏，防止 Agent 失控螺旋，从而主动减轻意外副作用。最后，我们聚焦于带有可观测性和测试用例的快速迭代循环。

> Our prompting strategy focuses on instilling good heuristics rather than rigid rules. We studied how skilled humans approach research tasks and encoded these strategies in our prompts—strategies like decomposing difficult questions into smaller tasks, carefully evaluating the quality of sources, adjusting search approaches based on new information, and recognizing when to focus on depth (investigating one topic in detail) vs. breadth (exploring many topics in parallel). We also proactively mitigated unintended side effects by setting explicit guardrails to prevent the agents from spiraling out of control. Finally, we focused on a fast iteration loop with observability and test cases.

## Agent 的有效评测

> Effective evaluation of agents

良好的评测对于构建可靠的 AI 应用至关重要，Agent 也不例外。然而，评测多 Agent 系统会带来独特挑战。传统评测往往假定 AI 每次都遵循相同步骤：给定输入 X，系统应沿路径 Y 产生输出 Z。但多 Agent 系统并非如此运作。即便起点相同，Agent 也可能走完全不同但有效的路径到达目标。一个 Agent 可能搜索三个来源，另一个可能搜索十个，或者它们可能使用不同工具找到同一答案。因为我们并不总是知道正确步骤是什么，通常不能只检查 Agent 是否遵循了我们事先规定的“正确”步骤。相反，我们需要灵活的评测方法，既判断 Agent 是否达成了正确的最终结果，也判断它们是否遵循了合理过程。

> Good evaluations are essential for building reliable AI applications, and agents are no different. However, evaluating multi-agent systems presents unique challenges. Traditional evaluations often assume that the AI follows the same steps each time: given input X, the system should follow path Y to produce output Z. But multi-agent systems don't work this way. Even with identical starting points, agents might take completely different valid paths to reach their goal. One agent might search three sources while another searches ten, or they might use different tools to find the same answer. Because we don’t always know what the right steps are, we usually can't just check if agents followed the “correct” steps we prescribed in advance. Instead, we need flexible evaluation methods that judge whether agents achieved the right outcomes while also following a reasonable process.

**立即用小样本开始评测**。在 Agent 开发早期，改动往往影响巨大，因为存在大量容易摘取的果实。一次 Prompt 微调可能把成功率从 30% 提升到 80%。效应量如此之大时，只需几个测试用例就能看出变化。我们从一组约 20 个代表真实使用模式的查询开始。测试这些查询常常让我们清楚看到改动的影响。我们经常听到 AI 开发团队推迟创建评测，因为他们认为只有包含数百个测试用例的大型评测才有用。然而，最好立刻用几个例子开始小规模测试，而不是等到能构建更全面的评测再动手。

> **Start evaluating immediately with small samples**. In early agent development, changes tend to have dramatic impacts because there is abundant low-hanging fruit. A prompt tweak might boost success rates from 30% to 80%. With effect sizes this large, you can spot changes with just a few test cases. We started with a set of about 20 queries representing real usage patterns. Testing these queries often allowed us to clearly see the impact of changes. We often hear that AI developer teams delay creating evals because they believe that only large evals with hundreds of test cases are useful. However, it’s best to start with small-scale testing right away with a few examples, rather than delaying until you can build more thorough evals.

**做好 LLM 作为评分者的评测，就能规模化。** 研究结果难以用程序评测，因为它们是自由形式文本，很少有唯一正确答案。LLM 天然适合为输出打分。我们使用一个 LLM 评分者，依据评分细则中的标准评估每个输出：事实准确性（主张是否与来源相符？）、引用准确性（所引来源是否与主张相符？）、完整性（是否覆盖了所有要求的方面？）、来源质量（是否优先使用一手来源，而非质量较低的二手来源？），以及工具效率（是否以合理次数使用了正确工具？）。我们尝试用多个评分者评估每个组成部分，但发现单次 LLM 调用、单个 Prompt、输出 0.0-1.0 分数和及格/不及格等级，最为一致，也最符合人工判断。当评测测试用例*确实*有明确答案时，这种方法尤其有效，我们可以让 LLM 评分者直接检查答案是否正确（例如，它是否准确列出了研发预算最高的前 3 家制药公司？）。使用 LLM 作为评分者，使我们能够规模化地评测数百个输出。

> **LLM-as-judge evaluation scales when done well.** Research outputs are difficult to evaluate programmatically, since they are free-form text and rarely have a single correct answer. LLMs are a natural fit for grading outputs. We used an LLM judge that evaluated each output against criteria in a rubric: factual accuracy (do claims match sources?), citation accuracy (do the cited sources match the claims?), completeness (are all requested aspects covered?), source quality (did it use primary sources over lower-quality secondary sources?), and tool efficiency (did it use the right tools a reasonable number of times?). We experimented with multiple judges to evaluate each component, but found that a single LLM call with a single prompt outputting scores from 0.0-1.0 and a pass-fail grade was the most consistent and aligned with human judgements. This method was especially effective when the eval test cases *did* have a clear answer, and we could use the LLM judge to simply check if the answer was correct (i.e. did it accurately list the pharma companies with the top 3 largest R&D budgets?). Using an LLM as a judge allowed us to scalably evaluate hundreds of outputs.

**人工评测能抓住自动化遗漏的问题。** 测试 Agent 的人会发现评测遗漏的边缘情况。这些包括对异常查询的幻觉答案、系统故障，或微妙的来源选择偏差。在我们的案例中，人工测试者注意到，早期 Agent 总是选择 SEO 优化的内容农场，而不是权威但排名不那么靠前的来源，例如学术 PDF 或个人博客。在 Prompt 中加入来源质量启发式后，这一问题得到缓解。即便在自动化评测的世界里，人工测试仍然必不可少。

> **Human evaluation catches what automation misses.** People testing agents find edge cases that evals miss. These include hallucinated answers on unusual queries, system failures, or subtle source selection biases. In our case, human testers noticed that our early agents consistently chose SEO-optimized content farms over authoritative but less highly-ranked sources like academic PDFs or personal blogs. Adding source quality heuristics to our prompts helped resolve this issue. Even in a world of automated evaluations, manual testing remains essential.

多 Agent 系统具有涌现行为，这些行为并非通过特定编程产生。例如，对主导 Agent 的微小改动，可能不可预测地改变 Subagent 的行为。成功需要理解交互模式，而不只是单个 Agent 的行为。因此，这些 Agent 的最佳 Prompt 不只是严格指令，而是定义分工、问题解决方法和投入预算的协作框架。要把这一点做好，依赖细致的 Prompt 与工具设计、扎实的启发式、可观测性，以及紧密的反馈循环。示例 Prompt 见我们 [Cookbook 中的开源 Prompt](https://platform.claude.com/cookbook/patterns-agents-basic-workflows)。

> Multi-agent systems have emergent behaviors, which arise without specific programming. For instance, small changes to the lead agent can unpredictably change how subagents behave. Success requires understanding interaction patterns, not just individual agent behavior. Therefore, the best prompts for these agents are not just strict instructions, but frameworks for collaboration that define the division of labor, problem-solving approaches, and effort budgets. Getting this right relies on careful prompting and tool design, solid heuristics, observability, and tight feedback loops. See the [open-source prompts in our Cookbook](https://platform.claude.com/cookbook/patterns-agents-basic-workflows) for example prompts from our system.

## 生产可靠性与工程挑战

> Production reliability and engineering challenges

在传统软件中，一个缺陷可能破坏某项功能、降低性能或导致故障。在 Agent 化系统中，微小改动会级联成巨大的行为变化，这使得为必须在长时间运行过程中维持状态的复杂 Agent 编写代码变得异常困难。

> In traditional software, a bug might break a feature, degrade performance, or cause outages. In agentic systems, minor changes cascade into large behavioral changes, which makes it remarkably difficult to write code for complex agents that must maintain state in a long-running process.

**Agent 有状态，且错误会叠加。** Agent 可以长时间运行，并在多次工具调用之间维持状态。这意味着我们需要持久地执行代码，并在过程中处理错误。没有有效缓解措施时，轻微的系统故障对 Agent 可能是灾难性的。发生错误时，我们不能简单地从头重启：重启成本高，也会让用户沮丧。相反，我们构建了能从 Agent 出错时所在位置恢复的系统。我们还利用模型的智能来妥善处理问题：例如，在工具失败时告知 Agent 并让它自行适应，效果出奇地好。我们把基于 Claude 构建的 AI Agent 的适应性，与重试逻辑和定期检查点等确定性保障结合起来。

> **Agents are stateful and errors compound.** Agents can run for long periods of time, maintaining state across many tool calls. This means we need to durably execute code and handle errors along the way. Without effective mitigations, minor system failures can be catastrophic for agents. When errors occur, we can't just restart from the beginning: restarts are expensive and frustrating for users. Instead, we built systems that can resume from where the agent was when the errors occurred. We also use the model’s intelligence to handle issues gracefully: for instance, letting the agent know when a tool is failing and letting it adapt works surprisingly well. We combine the adaptability of AI agents built on Claude with deterministic safeguards like retry logic and regular checkpoints.

**调试受益于新方法。** Agent 会做出动态决策，即便 Prompt 完全相同，不同运行之间也是非确定性的。这使调试更难。例如，用户会报告 Agent“找不到显而易见的信息”，但我们看不出原因。是 Agent 用了糟糕的搜索查询？选了较差的来源？还是遇到了工具失败？加入完整的生产追踪后，我们能够诊断 Agent 失败的原因并系统地修复问题。除了标准可观测性，我们还监控 Agent 的决策模式和交互结构——同时不监控单次对话的内容，以维护用户隐私。这种高层可观测性帮助我们诊断根本原因、发现意外行为，并修复常见故障。

> **Debugging benefits from new approaches.** Agents make dynamic decisions and are non-deterministic between runs, even with identical prompts. This makes debugging harder. For instance, users would report agents “not finding obvious information,” but we couldn't see why. Were the agents using bad search queries? Choosing poor sources? Hitting tool failures? Adding full production tracing let us diagnose why agents failed and fix issues systematically. Beyond standard observability, we monitor agent decision patterns and interaction structures—all without monitoring the contents of individual conversations, to maintain user privacy. This high-level observability helped us diagnose root causes, discover unexpected behaviors, and fix common failures.

**部署需要仔细协调。** Agent 系统是高度有状态的 Prompt、工具和执行逻辑网络，几乎持续运行。这意味着每当我们部署更新时，Agent 可能正处于其过程的任何位置。因此我们需要防止善意的代码变更破坏正在运行的 Agent。我们无法同时把每个 Agent 更新到新版本。相反，我们使用[彩虹部署](https://brandon.dimcheff.com/2018/02/rainbow-deploys-with-kubernetes/)，在保持新旧版本同时运行的同时，逐步把流量从旧版本切到新版本，从而避免打断正在运行的 Agent。

> **Deployment needs careful coordination.** Agent systems are highly stateful webs of prompts, tools, and execution logic that run almost continuously. This means that whenever we deploy updates, agents might be anywhere in their process. We therefore need to prevent our well-meaning code changes from breaking existing agents. We can’t update every agent to the new version at the same time. Instead, we use [rainbow deployments](https://brandon.dimcheff.com/2018/02/rainbow-deploys-with-kubernetes/) to avoid disrupting running agents, by gradually shifting traffic from old to new versions while keeping both running simultaneously.

**同步执行会造成瓶颈。** 目前，我们的主导 Agent 同步执行 Subagent，等待每一组 Subagent 完成后再继续。这简化了协调，但会在 Agent 之间的信息流中造成瓶颈。例如，主导 Agent 无法引导 Subagent，Subagent 无法互相协调，整个系统可能在等待单个 Subagent 完成搜索时被阻塞。异步执行将支持额外的并行：Agent 并发工作，并在需要时创建新的 Subagent。但这种异步性会在结果协调、状态一致性以及跨 Subagent 的错误传播方面增加挑战。随着模型能够处理更长、更复杂的研究任务，我们预期性能收益将证明这种复杂性是值得的。

> **Synchronous execution creates bottlenecks.** Currently, our lead agents execute subagents synchronously, waiting for each set of subagents to complete before proceeding. This simplifies coordination, but creates bottlenecks in the information flow between agents. For instance, the lead agent can’t steer subagents, subagents can’t coordinate, and the entire system can be blocked while waiting for a single subagent to finish searching. Asynchronous execution would enable additional parallelism: agents working concurrently and creating new subagents when needed. But this asynchronicity adds challenges in result coordination, state consistency, and error propagation across the subagents. As models can handle longer and more complex research tasks, we expect the performance gains will justify the complexity.

## 结论

> Conclusion

在构建 AI Agent 时，最后一英里往往成为旅程的大部分。能在开发者机器上运行的代码库，需要大量工程才能成为可靠的生产系统。Agent 化系统中错误的叠加性质意味着，对传统软件而言的小问题，可能彻底让 Agent 偏离轨道。某一步失败可能导致 Agent 探索完全不同的轨迹，从而产生不可预测的最终结果。基于本文所述的所有原因，原型与生产之间的差距往往比预期更大。

> When building AI agents, the last mile often becomes most of the journey. Codebases that work on developer machines require significant engineering to become reliable production systems. The compound nature of errors in agentic systems means that minor issues for traditional software can derail agents entirely. One step failing can cause agents to explore entirely different trajectories, leading to unpredictable outcomes. For all the reasons described in this post, the gap between prototype and production is often wider than anticipated.

尽管存在这些挑战，多 Agent 系统已被证明对开放式研究任务很有价值。用户表示，Claude 帮助他们发现了未曾考虑过的商业机会、梳理复杂的医疗选项、解决棘手的技术缺陷，并通过揭开他们独自无法找到的研究关联，节省了最多几天的工作。只要有细致的工程、全面的测试、注重细节的 Prompt 与工具设计、稳健的运维实践，以及研究、产品和工程团队之间的紧密协作——这些团队对当前 Agent 能力有深刻理解——多 Agent 研究系统就能在规模上可靠运行。我们已经看到这些系统正在改变人们解决复杂问题的方式。

> Despite these challenges, multi-agent systems have proven valuable for open-ended research tasks. Users have said that Claude helped them find business opportunities they hadn’t considered, navigate complex healthcare options, resolve thorny technical bugs, and save up to days of work by uncovering research connections they wouldn't have found alone. Multi-agent research systems can operate reliably at scale with careful engineering, comprehensive testing, detail-oriented prompt and tool design, robust operational practices, and tight collaboration between research, product, and engineering teams who have a strong understanding of current agent capabilities. We're already seeing these systems transform how people solve complex problems.

![Clio 嵌入图：彩色点簇展示 Research 功能的常见用途，包括跨专业领域开发软件系统、优化专业与技术内容、制定业务增长策略，以及协助学术研究和教育材料开发。](https://assets.claude.com/ba255d00e4c7be101b2fe98a9c709e97d71eebee.png)

一张 [Clio](https://www.anthropic.com/research/clio) 嵌入图，展示人们目前使用 Research 功能最常见的方式。排名靠前的用例类别是：跨专业领域开发软件系统（10%）、开发并优化专业与技术内容（8%）、制定业务增长与创收策略（8%）、协助学术研究和教育材料开发（7%），以及研究并核实有关人物、地点或组织的信息（5%）。

> A [Clio](https://www.anthropic.com/research/clio) embedding plot showing the most common ways people are using the Research feature today. The top use case categories are developing software systems across specialized domains (10%), develop and optimize professional and technical content (8%), develop business growth and revenue generation strategies (8%), assist with academic research and educational material development (7%), and research and verify information about people, places, or organizations (5%).

## 附录

> Appendix

以下是关于多 Agent 系统的一些其他零散建议。

> Below are some additional miscellaneous tips for multi-agent systems.

**对在多轮中改变状态的 Agent 做终态评测。** 评测在多轮对话中修改持久状态的 Agent 会带来独特挑战。与只读研究任务不同，每个动作都可能改变后续步骤的环境，从而产生传统评测方法难以处理的依赖。我们发现，聚焦终态评测而非逐轮分析更为成功。与其判断 Agent 是否遵循了特定过程，不如评估它是否达到了正确的最终状态。这种方法承认 Agent 可能找到通往同一目标的其他路径，同时仍确保它们交付预期的最终结果。对于复杂工作流，把评测拆成离散检查点——在这些点上应已发生特定状态变化——而不是试图验证每一个中间步骤。

> **End-state evaluation of agents that mutate state over many turns.** Evaluating agents that modify persistent state across multi-turn conversations presents unique challenges. Unlike read-only research tasks, each action can change the environment for subsequent steps, creating dependencies that traditional evaluation methods struggle to handle. We found success focusing on end-state evaluation rather than turn-by-turn analysis. Instead of judging whether the agent followed a specific process, evaluate whether it achieved the correct final state. This approach acknowledges that agents may find alternative paths to the same goal while still ensuring they deliver the intended outcome. For complex workflows, break evaluation into discrete checkpoints where specific state changes should have occurred, rather than attempting to validate every intermediate step.

**长时程对话管理。** 生产环境中的 Agent 经常进行跨越数百轮的对话，需要仔细的上下文管理策略。随着对话延长，标准上下文窗口变得不够用，因而需要智能压缩和记忆机制。我们实现了这样的模式：Agent 总结已完成的工作阶段，并在进入新任务之前把必要信息存入外部记忆。当接近上下文限制时，Agent 可以派生具有干净上下文的新 Subagent，同时通过仔细交接保持连续性。此外，它们可以从记忆中取回研究计划等已存储上下文，而不是在达到上下文限制时丢失先前工作。这种分布式方法既能防止上下文溢出，又能在长时间交互中保持对话连贯。

> **Long-horizon conversation management.** Production agents often engage in conversations spanning hundreds of turns, requiring careful context management strategies. As conversations extend, standard context windows become insufficient, necessitating intelligent compression and memory mechanisms. We implemented patterns where agents summarize completed work phases and store essential information in external memory before proceeding to new tasks. When context limits approach, agents can spawn fresh subagents with clean contexts while maintaining continuity through careful handoffs. Further, they can retrieve stored context like the research plan from their memory rather than losing previous work when reaching the context limit. This distributed approach prevents context overflow while preserving conversation coherence across extended interactions.

**把 Subagent 输出写入文件系统，以尽量减少“传话游戏”。** 对于某些类型的结果，Subagent 的直接输出可以绕过主协调者，从而同时提高保真度和性能。与其要求 Subagent 通过主导 Agent 传达一切，不如实现产物系统，让专用 Agent 创建可独立持久存在的输出。Subagent 调用工具把工作存入外部系统，然后把轻量引用传回协调者。这能防止多阶段处理中的信息丢失，并减少通过对话历史复制大型输出带来的 Token 开销。对于代码、报告或数据可视化等结构化输出，这一模式尤其有效，因为 Subagent 的专用 Prompt 能产出比经过通用协调者过滤更好的结果。

> **Subagent output to a filesystem to minimize the ‘game of telephone.’** Direct subagent outputs can bypass the main coordinator for certain types of results, improving both fidelity and performance. Rather than requiring subagents to communicate everything through the lead agent, implement artifact systems where specialized agents can create outputs that persist independently. Subagents call tools to store their work in external systems, then pass lightweight references back to the coordinator. This prevents information loss during multi-stage processing and reduces token overhead from copying large outputs through conversation history. The pattern works particularly well for structured outputs like code, reports, or data visualizations where the subagent's specialized prompt produces better results than filtering through a general coordinator.

### 想了解更多？

> Want to learn more?

通过 Anthropic Academy 上的课程，掌握 API 开发、Model Context Protocol 和 Claude Code。完成后可获得证书。

> Master API development, Model Context Protocol, and Claude Code with courses on Anthropic Academy. Earn certificates upon completion.

[探索课程](https://anthropic.skilljar.com/)

> [Explore courses](https://anthropic.skilljar.com/)

## 致谢

> Acknowledgments

本文由 Jeremy Hadfield、Barry Zhang、Kenneth、Florian Scholz、Jeremy Fox 和 Daniel Ford 撰写。

> Written by Jeremy Hadfield, Barry Zhang, Kenneth, Florian Scholz, Jeremy Fox, and Daniel Ford.

这项工作体现了 Anthropic 多个团队的共同努力，他们使 Research 功能成为可能。特别感谢 Anthropic 应用工程团队，他们的投入把这套复杂的多 Agent 系统带到了生产环境。我们也感谢早期用户提供的出色反馈。

> This work reflects the collective efforts of several teams across Anthropic who made the Research feature possible. Special thanks go to the Anthropic apps engineering team, whose dedication brought this complex multi-agent system to production. We're also grateful to our early users for their excellent feedback.
