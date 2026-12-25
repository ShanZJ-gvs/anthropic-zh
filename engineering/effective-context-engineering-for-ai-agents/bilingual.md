# 面向 AI Agent 的有效上下文工程

> Effective context engineering for AI agents

Anthropic Engineering · 2025-09-29 · [英文原文](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

在应用 AI 领域，Prompt 工程作为关注焦点已持续数年，如今一个新术语开始受到重视：**上下文工程**。用语言模型构建应用，越来越少是在为 Prompt 寻找恰当的词语和短语，而更多是在回答一个更宽泛的问题：“什么样的上下文配置最有可能产生我们期望的模型行为？”

> After a few years of prompt engineering being the focus of attention in applied AI, a new term has come to prominence: **context engineering**. Building with language models is becoming less about finding the right words and phrases for your prompts, and more about answering the broader question of “what configuration of context is most likely to generate our model’s desired behavior?"

**上下文**指从大语言模型（LLM）采样时所包含的那组 Token。眼前的**工程**问题，是在 LLM 固有约束下优化这些 Token 的效用，以便稳定地达成期望的最终结果。要有效驾驭 LLM，往往需要*在上下文中思考*——换句话说：考虑 LLM 在任一时刻可获得的整体状态，以及该状态可能产生哪些行为。

> **Context** refers to the set of tokens included when sampling from a large-language model (LLM). The **engineering** problem at hand is optimizing the utility of those tokens against the inherent constraints of LLMs in order to consistently achieve a desired outcome. Effectively wrangling LLMs often requires *thinking in context* — in other words: considering the holistic state available to the LLM at any given time and what potential behaviors that state might yield.

本文将探讨正在兴起的上下文工程技艺，并为构建可引导、有效的 Agent 提供一种更精细的心智模型。

> In this post, we’ll explore the emerging art of context engineering and offer a refined mental model for building steerable, effective agents.

## 上下文工程与 Prompt 工程

> Context engineering vs. prompt engineering

在 Anthropic，我们把上下文工程视为 Prompt 工程的自然演进。Prompt 工程指为获得最优最终结果而撰写和组织 LLM 指令的方法（概览与实用的 Prompt 工程策略见[我们的文档](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)）。**上下文工程**指在 LLM 推理过程中，策划并维护最优 Token（信息）集合的一系列策略，其中包括 Prompt 之外可能进入上下文的所有其他信息。

> At Anthropic, we view context engineering as the natural progression of prompt engineering. Prompt engineering refers to methods for writing and organizing LLM instructions for optimal outcomes (see [our docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview) for an overview and useful prompt engineering strategies). **Context engineering** refers to the set of strategies for curating and maintaining the optimal set of tokens (information) during LLM inference, including all the other information that may land there outside of the prompts.

在用 LLM 做工程的早期，Prompt 是 AI 工程工作中最大的组成部分，因为日常聊天交互之外的大多数用例，都需要针对一次性分类或文本生成任务优化过的 Prompt。顾名思义，Prompt 工程的主要焦点是如何写出有效的 Prompt，尤其是系统 Prompt。然而，随着我们转向构建能在多轮推理和更长时间跨度上运行的更强 Agent，我们需要管理整个上下文状态的策略（系统指令、工具、[Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro)（MCP）、外部数据、消息历史等）。

> In the early days of engineering with LLMs, prompting was the biggest component of AI engineering work, as the majority of use cases outside of everyday chat interactions required prompts optimized for one-shot classification or text generation tasks. As the term implies, the primary focus of prompt engineering is how to write effective prompts, particularly system prompts. However, as we move towards engineering more capable agents that operate over multiple turns of inference and longer time horizons, we need strategies for managing the entire context state (system instructions, tools, [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro) (MCP), external data, message history, etc).

在循环中运行的 Agent 会生成越来越多*可能*与下一轮推理相关的数据，而这些信息必须被循环地提炼。上下文工程是从不断演化的可能信息宇宙中，策划哪些内容将进入有限上下文窗口的[艺术与科学](https://x.com/karpathy/status/1937902205765607626?lang=en)。

> An agent running in a loop generates more and more data that *could* be relevant for the next turn of inference, and this information must be cyclically refined. Context engineering is the [art and science](https://x.com/karpathy/status/1937902205765607626?lang=en) of curating what will go into the limited context window from that constantly evolving universe of possible information.

![示意图：Prompt 工程与上下文工程对比。左侧是单轮查询的 Prompt 工程，上下文窗口中只有系统 Prompt 和用户消息，模型据此生成助手消息。右侧是面向 Agent 的上下文工程：从文档、工具、记忆文件、综合指令、领域知识和消息历史等可能上下文中进行策划，选出进入上下文窗口的内容；模型可生成助手消息或工具调用，工具结果再回流。](https://assets.claude.com/40cb719b19a16e6b505519933a19250177f25bb8.png)

*图 1*

> Figure 1

与撰写 Prompt 这一离散任务不同，上下文工程是迭代的，并且每次我们决定向模型传入什么时，都会发生策划阶段。

> In contrast to the discrete task of writing a prompt, context engineering is iterative and the curation phase happens each time we decide what to pass to the model.

## 为何上下文工程对构建有能力的 Agent 很重要

> Why context engineering is important to building capable agents

尽管 LLM 速度快，也能处理越来越大的数据量，我们观察到它们和人类一样，到了某个点会失去焦点或陷入困惑。针对大海捞针式基准测试的研究揭示了[上下文腐烂](https://research.trychroma.com/context-rot)这一概念：随着上下文窗口中 Token 数量增加，模型从该上下文中准确回忆信息的能力会下降。

> Despite their speed and ability to manage larger and larger volumes of data, we’ve observed that LLMs, like humans, lose focus or experience confusion at a certain point. Studies on needle-in-a-haystack style benchmarking have uncovered the concept of [context rot](https://research.trychroma.com/context-rot): as the number of tokens in the context window increases, the model’s ability to accurately recall information from that context decreases.

尽管有些模型的退化比其他模型更平缓，这一特性在所有模型中都会出现。因此，上下文必须被视为一种边际收益递减的有限资源。就像人类具有[有限的工作记忆容量](https://journals.sagepub.com/doi/abs/10.1177/0963721409359277)一样，LLM 在解析大量上下文时会动用一份“注意力预算”。每引入一个新 Token，都会在一定程度上消耗这份预算，从而更需要仔细策划提供给 LLM 的 Token。

> While some models exhibit more gentle degradation than others, this characteristic emerges across all models. Context, therefore, must be treated as a finite resource with diminishing marginal returns. Like humans, who have [limited working memory capacity](https://journals.sagepub.com/doi/abs/10.1177/0963721409359277), LLMs have an “attention budget” that they draw on when parsing large volumes of context. Every new token introduced depletes this budget by some amount, increasing the need to carefully curate the tokens available to the LLM.

这种注意力稀缺源于 LLM 的架构约束。LLM 基于 [Transformer 架构](https://arxiv.org/abs/1706.03762)，它使每个 Token 都能在整个上下文中[关注每一个其他 Token](https://huggingface.co/blog/Esmail-AGumaan/attention-is-all-you-need)。对于 n 个 Token，这会产生 n² 对两两关系。

> This attention scarcity stems from architectural constraints of LLMs. LLMs are based on the [transformer architecture](https://arxiv.org/abs/1706.03762), which enables every token to [attend to every other token](https://huggingface.co/blog/Esmail-AGumaan/attention-is-all-you-need) across the entire context. This results in n² pairwise relationships for n tokens.

随着上下文长度增加，模型捕捉这些两两关系的能力会被摊薄，从而在上下文规模与注意力焦点之间形成天然张力。此外，模型的注意力模式来自训练数据分布，其中较短序列通常比较长序列更常见。这意味着模型对跨上下文依赖的经验更少，相关的专用参数也更少。

> As its context length increases, a model's ability to capture these pairwise relationships gets stretched thin, creating a natural tension between context size and attention focus. Additionally, models develop their attention patterns from training data distributions where shorter sequences are typically more common than longer ones. This means models have less experience with, and fewer specialized parameters for, context-wide dependencies.

[位置编码插值](https://arxiv.org/pdf/2306.15595)等技术让模型能够处理更长序列，方法是把它们适配到原先训练时较小的上下文，不过对 Token 位置的理解会有所下降。这些因素形成的是性能梯度，而非一道硬悬崖：模型在更长上下文上仍然很有能力，但与较短上下文上的表现相比，信息检索和长程推理的精度可能会下降。

> Techniques like [position encoding interpolation](https://arxiv.org/pdf/2306.15595) allow models to handle longer sequences by adapting them to the originally trained smaller context, though with some degradation in token position understanding. These factors create a performance gradient rather than a hard cliff: models remain highly capable at longer contexts but may show reduced precision for information retrieval and long-range reasoning compared to their performance on shorter contexts.

这些现实意味着，深思熟虑的上下文工程对构建有能力的 Agent 至关重要。

> These realities mean that thoughtful context engineering is essential for building capable agents.

## 有效上下文的构成

> The anatomy of effective context

既然 LLM 受有限注意力预算约束，*好的*上下文工程意味着找到高信号 Token 的*尽可能小的*集合，以最大化达成某种期望最终结果的可能性。落实这一做法说起来容易做起来难，但在下一节中，我们会概述这一指导原则在上下文各个组成部分上的实践含义。

> Given that LLMs are constrained by a finite attention budget, *good* context engineering means finding the *smallest* *possible* set of high-signal tokens that maximize the likelihood of some desired outcome. Implementing this practice is much easier said than done, but in the following section, we outline what this guiding principle means in practice across the different components of context.

**系统 Prompt**应当极其清晰，并使用简单、直接的语言，以对 Agent *合适的高度*呈现想法。合适的高度，是两种常见失败模式之间的恰到好处区间。在一个极端，我们看到工程师在 Prompt 中硬编码复杂、脆弱的逻辑，以求引出精确的 Agent 行为。这种方式会造成脆弱性，并随时间增加维护复杂度。在另一个极端，工程师有时会提供含糊的高层指导，既未能给 LLM 关于期望输出的具体信号，又错误地假定存在共享上下文。最优高度要取得平衡：具体到足以有效引导行为，同时又灵活到足以给模型提供强有力的启发式来引导行为。

> **System prompts** should be extremely clear and use simple, direct language that presents ideas at the *right altitude* for the agent. The right altitude is the Goldilocks zone between two common failure modes. At one extreme, we see engineers hardcoding complex, brittle logic in their prompts to elicit exact agentic behavior. This approach creates fragility and increases maintenance complexity over time. At the other extreme, engineers sometimes provide vague, high-level guidance that fails to give the LLM concrete signals for desired outputs or falsely assumes shared context. The optimal altitude strikes a balance: specific enough to guide behavior effectively, yet flexible enough to provide the model with strong heuristics to guide behavior.

![示意图：校准系统 Prompt。光谱从过于具体，经恰到好处，到过于含糊。过于具体的一侧是冗长、硬编码步骤的客服 Prompt；中间是结构清晰、具体但灵活的 Prompt；过于含糊的一侧只有简短笼统的助手说明。](https://assets.claude.com/519a8efee7ac74f4e8c9c96af1bc9408eb3ccc75.png)

*图 2*

> Figure 2

在光谱的一端，我们看到脆弱的 if-else 硬编码 Prompt；在另一端，我们看到过于笼统、或错误假定共享上下文的 Prompt。

> At one end of the spectrum, we see brittle if-else hardcoded prompts, and at the other end we see prompts that are overly general or falsely assume shared context.

我们建议把 Prompt 组织成彼此区分的章节（例如 `<background_information>`、`<instructions>`、`## Tool guidance`、`## Output description` 等），并用 XML 标记或 Markdown 标题等技术划分这些章节；不过随着模型能力增强，Prompt 的具体格式很可能变得不那么重要。

> We recommend organizing prompts into distinct sections (like `<background_information>`, `<instructions>`, `## Tool guidance`, `## Output description`, etc) and using techniques like XML tagging or Markdown headers to delineate these sections, although the exact formatting of prompts is likely becoming less important as models become more capable.

无论你决定如何组织系统 Prompt，都应努力给出能完整勾勒期望行为的最小信息集合。（注意，最小并不一定意味着短；你仍需预先给 Agent 足够的信息，以确保它遵循期望行为。）最好先用当前可用的最佳模型测试一份最小 Prompt，看它在你的任务上表现如何，再根据初始测试中发现的失败模式，补充清晰的指令和示例以提升表现。

> Regardless of how you decide to structure your system prompt, you should be striving for the minimal set of information that fully outlines your expected behavior. (Note that minimal does not necessarily mean short; you still need to give the agent sufficient information up front to ensure it adheres to the desired behavior.) It’s best to start by testing a minimal prompt with the best model available to see how it performs on your task, and then add clear instructions and examples to improve performance based on failure modes found during initial testing.

**工具**让 Agent 能够与环境交互，并在工作过程中拉取新的、额外的上下文。因为工具定义了 Agent 与其信息/行动空间之间的契约，所以工具必须促进效率，这一点极其重要：既要返回在 Token 上高效的信息，也要鼓励高效的 Agent 行为。

> **Tools** allow agents to operate with their environment and pull in new, additional context as they work. Because tools define the contract between agents and their information/action space, it’s extremely important that tools promote efficiency, both by returning information that is token efficient and by encouraging efficient agent behaviors.

在[为 AI Agent 编写工具——与 AI Agent 一起](https://www.anthropic.com/engineering/writing-tools-for-agents)中，我们讨论了构建能被 LLM 很好理解、且功能重叠最少的工具。与设计良好的代码库中的函数类似，工具应当自包含、对错误稳健，并且对其预期用途极其清晰。输入参数同样应当描述清楚、没有歧义，并发挥模型的固有优势。

> In [Writing tools for AI agents – with AI agents](https://www.anthropic.com/engineering/writing-tools-for-agents), we discussed building tools that are well understood by LLMs and have minimal overlap in functionality. Similar to the functions of a well-designed codebase, tools should be self-contained, robust to error, and extremely clear with respect to their intended use. Input parameters should similarly be descriptive, unambiguous, and play to the inherent strengths of the model.

我们看到的最常见失败模式之一，是臃肿的工具集覆盖了过多功能，或导致在该使用哪个工具上出现含糊的决策点。如果人类工程师无法明确说出在给定情形下该用哪个工具，就不能指望 AI Agent 做得更好。正如我们稍后会讨论的，为 Agent 策划一套最小可行工具集，也能在长时间交互中带来更可靠的上下文维护与裁剪。

> One of the most common failure modes we see is bloated tool sets that cover too much functionality or lead to ambiguous decision points about which tool to use. If a human engineer can’t definitively say which tool should be used in a given situation, an AI agent can’t be expected to do better. As we’ll discuss later, curating a minimal viable set of tools for the agent can also lead to more reliable maintenance and pruning of context over long interactions.

提供示例，也就是所谓的少样本 Prompt，是一项众所周知的最佳实践，我们仍强烈建议这样做。然而，团队常常把一长串边缘情况塞进 Prompt，试图阐明 LLM 在特定任务上应遵循的每一条可能规则。我们不建议这样做。相反，我们建议着力策划一组多样、典型的示例，有效呈现 Agent 的期望行为。对 LLM 而言，示例就是“一图胜千言”中的那些图。

> Providing examples, otherwise known as few-shot prompting, is a well known best practice that we continue to strongly advise. However, teams will often stuff a laundry list of edge cases into a prompt in an attempt to articulate every possible rule the LLM should follow for a particular task. We do not recommend this. Instead, we recommend working to curate a set of diverse, canonical examples that effectively portray the expected behavior of the agent. For an LLM, examples are the “pictures” worth a thousand words.

我们对上下文各组成部分（系统 Prompt、工具、示例、消息历史等）的总体建议是：深思熟虑，让上下文既信息充分又足够紧凑。现在让我们深入探讨如何在运行时动态检索上下文。

> Our overall guidance across the different components of context (system prompts, tools, examples, message history, etc) is to be thoughtful and keep your context informative, yet tight. Now let's dive into dynamically retrieving context at runtime.

## 上下文检索与 Agent 式搜索

> Context retrieval and agentic search

在[构建有效的 AI Agent](https://www.anthropic.com/research/building-effective-agents)中，我们强调了基于 LLM 的工作流与 Agent 之间的差异。自那篇文章以来，我们逐渐倾向用一个[简单定义](https://simonwillison.net/2025/Sep/18/agents/)来描述 Agent：在循环中自主使用工具的 LLM。

> In [Building effective AI agents](https://www.anthropic.com/research/building-effective-agents), we highlighted the differences between LLM-based workflows and agents. Since we wrote that post, we’ve gravitated towards a [simple definition](https://simonwillison.net/2025/Sep/18/agents/) for agents: LLMs autonomously using tools in a loop.

在与客户并肩工作的过程中，我们看到这一领域正在收敛到这个简单范式。随着底层模型变得更强，Agent 的自主程度可以随之扩展：更聪明的模型让 Agent 能够独立穿行于细致的问题空间，并从错误中恢复。

> Working alongside our customers, we’ve seen the field converging on this simple paradigm. As the underlying models become more capable, the level of autonomy of agents can scale: smarter models allow agents to independently navigate nuanced problem spaces and recover from errors.

我们现在看到工程师在为 Agent 设计上下文时的思路正在转变。如今，许多 AI 原生应用会采用某种基于嵌入的推理前检索，为 Agent 提供可供推理的重要上下文。随着这一领域转向更偏 Agent 的做法，我们越来越多地看到团队用“即时”上下文策略来增强这些检索系统。

> We’re now seeing a shift in how engineers think about designing context for agents. Today, many AI-native applications employ some form of embedding-based pre-inference time retrieval to surface important context for the agent to reason over. As the field transitions to more agentic approaches, we increasingly see teams augmenting these retrieval systems with “just in time” context strategies.

采用“即时”做法构建的 Agent，不会预先处理所有相关数据，而是维护轻量标识符（文件路径、已存储的查询、网页链接等），并在运行时用工具通过这些引用把数据动态加载进上下文。Anthropic 的 Agent 式编程方案 [Claude Code](https://www.anthropic.com/claude-code) 用这一做法对大型数据库进行复杂数据分析。模型可以编写有针对性的查询、存储结果，并借助 head 和 tail 等 Bash 命令分析大量数据，而无需把完整数据对象加载进上下文。这一做法映射了人类认知：我们通常不会记住整套信息语料，而是引入文件系统、收件箱和书签等外部组织与索引系统，按需检索相关信息。

> Rather than pre-processing all relevant data up front, agents built with the “just in time” approach maintain lightweight identifiers (file paths, stored queries, web links, etc.) and use these references to dynamically load data into context at runtime using tools. Anthropic’s agentic coding solution [Claude Code](https://www.anthropic.com/claude-code) uses this approach to perform complex data analysis over large databases. The model can write targeted queries, store results, and leverage Bash commands like head and tail to analyze large volumes of data without ever loading the full data objects into context. This approach mirrors human cognition: we generally don’t memorize entire corpuses of information, but rather introduce external organization and indexing systems like file systems, inboxes, and bookmarks to retrieve relevant information on demand.

除了存储效率之外，这些引用的元数据还提供了一种高效细化行为的机制，无论这些元数据是被明确给出还是凭直觉理解。对在文件系统中运行的 Agent 而言，`tests` 文件夹中名为 `test_utils.py` 的文件，与位于 `src/core_logic/` 中的同名文件，意味着不同用途。文件夹层级、命名约定和时间戳都提供了重要信号，帮助人类和 Agent 理解如何以及何时利用信息。

> Beyond storage efficiency, the metadata of these references provides a mechanism to efficiently refine behavior, whether explicitly provided or intuitive. To an agent operating in a file system, the presence of a file named `test_utils.py` in a `tests` folder implies a different purpose than a file with the same name located in `src/core_logic/`. Folder hierarchies, naming conventions, and timestamps all provide important signals that help both humans and agents understand how and when to utilize information.

让 Agent 自主导航并检索数据，也使渐进披露成为可能——换句话说，让 Agent 通过探索逐步发现相关上下文。每次交互都会产生为下一步决策提供依据的上下文：文件大小暗示复杂度；命名约定暗示用途；时间戳可以作为相关性的代理。Agent 可以一层一层地组装理解，只在工作记忆中保留必要内容，并借助记笔记策略获得额外持久性。这种自我管理的上下文窗口让 Agent 聚焦于相关子集，而不是淹没在详尽但可能无关的信息中。

> Letting agents navigate and retrieve data autonomously also enables progressive disclosure—in other words, allows agents to incrementally discover relevant context through exploration. Each interaction yields context that informs the next decision: file sizes suggest complexity; naming conventions hint at purpose; timestamps can be a proxy for relevance. Agents can assemble understanding layer by layer, maintaining only what's necessary in working memory and leveraging note-taking strategies for additional persistence. This self-managed context window keeps the agent focused on relevant subsets rather than drowning in exhaustive but potentially irrelevant information.

当然，这存在权衡：运行时探索比检索预先计算好的数据更慢。不仅如此，还需要有主见、深思熟虑的工程，才能确保 LLM 拥有合适的工具和启发式，从而有效穿行于其信息景观。若缺少恰当引导，Agent 可能因误用工具、追逐死胡同或未能识别关键信息而浪费上下文。

> Of course, there's a trade-off: runtime exploration is slower than retrieving pre-computed data. Not only that, but opinionated and thoughtful engineering is required to ensure that an LLM has the right tools and heuristics for effectively navigating its information landscape. Without proper guidance, an agent can waste context by misusing tools, chasing dead-ends, or failing to identify key information.

在某些场景中，最有效的 Agent 可能会采用混合策略：预先检索部分数据以求速度，并自行决定是否继续自主探索。关于“恰当”自主程度的决策边界取决于任务。Claude Code 就是采用这种混合模型的 Agent：[CLAUDE.md](http://claude.md) 文件会直接预先放入上下文，而 glob 和 grep 等原语则让它能够导航环境并即时检索文件，从而有效绕开索引过期和复杂语法树的问题。

> In certain settings, the most effective agents might employ a hybrid strategy, retrieving some data up front for speed, and pursuing further autonomous exploration at its discretion. The decision boundary for the ‘right’ level of autonomy depends on the task. Claude Code is an agent that employs this hybrid model: [CLAUDE.md](http://claude.md) files are naively dropped into context up front, while primitives like glob and grep allow it to navigate its environment and retrieve files just-in-time, effectively bypassing the issues of stale indexing and complex syntax trees.

混合策略可能更适合内容不那么动态的上下文，例如法律或金融工作。随着模型能力提升，Agent 设计将趋向于让智能模型智能地行动，并逐步减少人工策划。鉴于该领域进展迅速，“做能奏效的最简单的事”很可能仍是我们对在 Claude 之上构建 Agent 的团队的最佳建议。

> The hybrid strategy might be better suited for contexts with less dynamic content, such as legal or finance work. As model capabilities improve, agentic design will trend towards letting intelligent models act intelligently, with progressively less human curation. Given the rapid pace of progress in the field, "do the simplest thing that works" will likely remain our best advice for teams building agents on top of Claude.

### 面向长时程任务的上下文工程

> Context engineering for long-horizon tasks

长时程任务要求 Agent 在 Token 数量超过 LLM 上下文窗口的一系列行动中，保持连贯性、上下文和目标导向行为。对于持续数十分钟到数小时的任务，例如大型代码库迁移或全面的研究项目，Agent 需要专门技术来绕过上下文窗口大小的限制。

> Long-horizon tasks require agents to maintain coherence, context, and goal-directed behavior over sequences of actions where the token count exceeds the LLM’s context window. For tasks that span tens of minutes to multiple hours of continuous work, like large codebase migrations or comprehensive research projects, agents require specialized techniques to work around the context window size limitation.

等待更大的上下文窗口看起来或许是显而易见的策略。但在可预见的未来，各种规模的上下文窗口都很可能仍会受到上下文污染和信息相关性问题的影响——至少在希望获得最强 Agent 表现的情形下如此。为使 Agent 能在更长的时间跨度上有效工作，我们开发了几项直接应对这些上下文污染约束的技术：上下文压缩、结构化记笔记，以及多 Agent 架构。

> Waiting for larger context windows might seem like an obvious tactic. But it's likely that for the foreseeable future, context windows of all sizes will be subject to context pollution and information relevance concerns—at least for situations where the strongest agent performance is desired. To enable agents to work effectively across extended time horizons, we've developed a few techniques that address these context pollution constraints directly: compaction, structured note-taking, and multi-agent architectures.

#### 上下文压缩

> Compaction

上下文压缩是指：取出一段接近上下文窗口上限的对话，总结其内容，并用该摘要重新开启一个新的上下文窗口。上下文压缩通常是上下文工程中用来推动更好长期连贯性的第一根杠杆。就其核心而言，上下文压缩以高保真方式提炼上下文窗口的内容，使 Agent 能够在性能几乎不下降的情况下继续工作。

> Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary. Compaction typically serves as the first lever in context engineering to drive better long-term coherence. At its core, compaction distills the contents of a context window in a high-fidelity manner, enabling the agent to continue with minimal performance degradation.

例如在 Claude Code 中，我们的实现方式是把消息历史交给模型，让它总结并压缩最关键的细节。模型会保留架构决策、未解决的缺陷和实现细节，同时丢弃冗余的工具输出或消息。随后，Agent 可以带着这份压缩后的上下文，再加上最近访问的五个文件继续工作。用户获得连续性，而不必担心上下文窗口限制。

> In Claude Code, for example, we implement this by passing the message history to the model to summarize and compress the most critical details. The model preserves architectural decisions, unresolved bugs, and implementation details while discarding redundant tool outputs or messages. The agent can then continue with this compressed context plus the five most recently accessed files. Users get continuity without worrying about context window limitations.

上下文压缩的技艺在于选择保留什么、丢弃什么，因为过于激进的压缩可能导致丢失细微但关键的上下文，而这些上下文的重要性往往要到后来才显现。对于实现压缩系统的工程师，我们建议在复杂的 Agent 轨迹上仔细调校你的 Prompt。先最大化召回，确保压缩 Prompt 从轨迹中捕获每一条相关信息，再迭代提升精度，剔除多余内容。

> The art of compaction lies in the selection of what to keep versus what to discard, as overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later. For engineers implementing compaction systems, we recommend carefully tuning your prompt on  complex agent traces. Start by maximizing recall to ensure your compaction prompt captures every relevant piece of information from the trace, then iterate to improve precision by eliminating superfluous content.

一个容易剔除的多余内容例子，是清除工具调用及其结果——一旦某个工具已在消息历史深处被调用过，Agent 为何还需要再次看到原始结果？最稳妥、最轻量的上下文压缩形式之一，就是清除工具结果；该能力最近已作为 [Claude Developer Platform 上的一项功能](https://www.anthropic.com/news/context-management)推出。

> An example of low-hanging superfluous content is clearing tool calls and results – once a tool has been called deep in the message history, why would the agent need to see the raw result again? One of the safest lightest touch forms of compaction is tool result clearing, most recently launched as a [feature on the Claude Developer Platform](https://www.anthropic.com/news/context-management).

#### 结构化记笔记

> Structured note-taking

结构化记笔记，或称 Agent 记忆，是一种技术：Agent 定期把笔记写入上下文窗口之外的持久记忆。这些笔记会在之后被重新拉回上下文窗口。

> Structured note-taking, or agentic memory, is a technique where the agent regularly writes notes persisted to memory outside of the context window. These notes get pulled back into the context window at later times.

这一策略以最小开销提供持久记忆。就像 Claude Code 创建待办清单，或你的自定义 Agent 维护一个 NOTES.md 文件，这种简单模式让 Agent 能够在复杂任务中跟踪进度，保住否则会在数十次工具调用中丢失的关键上下文和依赖关系。

> This strategy provides persistent memory with minimal overhead. Like Claude Code creating a to-do list, or your custom agent maintaining a NOTES.md file, this simple pattern allows the agent to track progress across complex tasks, maintaining critical context and dependencies that would otherwise be lost across dozens of tool calls.

[Claude 玩宝可梦](https://www.twitch.tv/claudeplayspokemon)展示了记忆如何在非编程领域改变 Agent 的能力。该 Agent 在数千个游戏步骤中保持精确计数——跟踪诸如“在过去 1,234 步里，我一直在 1 号道路训练我的宝可梦，皮卡丘已朝着目标 10 级升了 8 级”这样的目标。在没有任何关于记忆结构的 Prompt 的情况下，它会绘制已探索区域的地图，记住自己解锁了哪些关键成就，并维护战斗策略的战略笔记，帮助它学会哪些攻击对不同对手最有效。

> [Claude playing Pokémon](https://www.twitch.tv/claudeplayspokemon) demonstrates how memory transforms agent capabilities in non-coding domains. The agent maintains precise tallies across thousands of game steps—tracking objectives like "for the last 1,234 steps I've been training my Pokémon in Route 1, Pikachu has gained 8 levels toward the target of 10." Without any prompting about memory structure, it develops maps of explored regions, remembers which key achievements it has unlocked, and maintains strategic notes of combat strategies that help it learn which attacks work best against different opponents.

在上下文重置之后，Agent 会阅读自己的笔记，并继续长达数小时的训练序列或地下城探索。这种跨越摘要步骤的连贯性，使仅靠把全部信息留在 LLM 上下文窗口中无法实现的长时程策略成为可能。

> After context resets, the agent reads its own notes and continues multi-hour training sequences or dungeon explorations. This coherence across summarization steps enables long-horizon strategies that would be impossible when keeping all the information in the LLM’s context window alone.

作为 [Sonnet 4.5 发布](http://www.anthropic.com/effective-context-engineering-for-ai-agents)的一部分，我们在 Claude Developer Platform 上以公开测试形式推出了[一项记忆工具](http://anthropic.com/news/context-management)，通过基于文件的系统，更轻松地在上下文窗口之外存储和查阅信息。这让 Agent 能够随时间积累知识库、跨会话维护项目状态，并在不必把一切都留在上下文中的情况下引用先前的工作。

> As part of our [Sonnet 4.5 launch](http://www.anthropic.com/effective-context-engineering-for-ai-agents), we released [a memory tool](http://anthropic.com/news/context-management) in public beta on the Claude Developer Platform that makes it easier to store and consult information outside the context window through a file-based system. This allows agents to build up knowledge bases over time, maintain project state across sessions, and reference previous work without keeping everything in context.

#### Subagent 架构

> Sub-agent architectures

Subagent 架构提供了另一种绕过上下文限制的方式。与其让一个 Agent 试图在整个项目中维持状态，不如让专门的 Subagent 用干净的上下文窗口处理聚焦任务。主 Agent 以高层计划进行协调，同时 Subagent 执行深入的技术工作，或使用工具寻找相关信息。每个 Subagent 都可能进行广泛探索，使用数万 Token 甚至更多，但只返回一份浓缩、提炼后的工作摘要（通常为 1,000-2,000 个 Token）。

> Sub-agent architectures provide another way around context limitations. Rather than one agent attempting to maintain state across an entire project, specialized sub-agents can handle focused tasks with clean context windows. The main agent coordinates with a high-level plan while subagents perform deep technical work or use tools to find relevant information. Each subagent might explore extensively, using tens of thousands of tokens or more, but returns only a condensed, distilled summary of its work (often 1,000-2,000 tokens).

这一做法实现了清晰的关注点分离——详细的搜索上下文仍隔离在 Subagent 内部，而主导 Agent 则专注于综合与分析结果。这一模式在[我们如何构建多 Agent 研究系统](https://www.anthropic.com/engineering/multi-agent-research-system)中有所讨论，在复杂研究任务上相对单 Agent 系统显示出显著提升。

> This approach achieves a clear separation of concerns—the detailed search context remains isolated within sub-agents, while the lead agent focuses on synthesizing and analyzing the results. This pattern, discussed in [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), showed a substantial improvement over single-agent systems on complex research tasks.

在这些做法之间如何选择，取决于任务特征。例如：

> The choice between these approaches depends on task characteristics. For example:

- 上下文压缩能为需要大量来回交流的任务维持对话流；<br>Compaction maintains conversational flow for tasks requiring extensive back-and-forth;

- 记笔记擅长带有清晰里程碑的迭代开发；<br>Note-taking excels for iterative development with clear milestones;

- 多 Agent 架构能处理复杂的研究与分析，在这类工作中并行探索会带来回报。<br>Multi-agent architectures handle complex research and analysis where parallel exploration pays dividends.

即便模型持续进步，在长时间交互中保持连贯性的挑战，仍将是构建更有效 Agent 的核心。

> Even as models continue to improve, the challenge of maintaining coherence across extended interactions will remain central to building more effective agents.

## 结语

> Conclusion

上下文工程代表着我们用 LLM 进行构建的方式发生了根本转变。随着模型变得更强，挑战已不只是写出完美的 Prompt——而是在每一步都深思熟虑地策划哪些信息进入模型有限的注意力预算。无论你是在为长时程任务实现上下文压缩、设计 Token 高效的工具，还是让 Agent 即时探索其环境，指导原则始终如一：找到能最大化达成期望最终结果之可能性的、最小的高信号 Token 集合。

> Context engineering represents a fundamental shift in how we build with LLMs. As models become more capable, the challenge isn't just crafting the perfect prompt—it's thoughtfully curating what information enters the model's limited attention budget at each step. Whether you're implementing compaction for long-horizon tasks, designing token-efficient tools, or enabling agents to explore their environment just-in-time, the guiding principle remains the same: find the smallest set of high-signal tokens that maximize the likelihood of your desired outcome.

随着模型改进，我们概述的这些技术将继续演化。我们已经看到，更聪明的模型需要更少规定性的工程，从而让 Agent 以更高自主性运行。但即便能力不断扩展，把上下文当作珍贵的有限资源，仍将是构建可靠、有效 Agent 的核心。

> The techniques we've outlined will continue evolving as models improve. We're already seeing that smarter models require less prescriptive engineering, allowing agents to operate with more autonomy. But even as capabilities scale, treating context as a precious, finite resource will remain central to building reliable, effective agents.

立即在 Claude Developer Platform 上开始实践上下文工程，并通过我们的[记忆与上下文管理](https://platform.claude.com/cookbook/tool-use-memory-cookbook)手册获取有用提示和最佳实践。

> Get started with context engineering in the Claude Developer Platform today, and access helpful tips and best practices via our [memory and context management](https://platform.claude.com/cookbook/tool-use-memory-cookbook) cookbook.

## 致谢

> Acknowledgments

本文由 Anthropic 应用 AI 团队撰写：Prithvi Rajasekaran、Ethan Dixon、Carly Ryan 和 Jeremy Hadfield，团队成员 Rafi Ayub、Hannah Moran、Cal Rueb 和 Connor Jennings 亦有贡献。特别感谢 Molly Vorwerck、Stuart Ritchie 和 Maggie Vo 的支持。

> Written by Anthropic's Applied AI team: Prithvi Rajasekaran, Ethan Dixon, Carly Ryan, and Jeremy Hadfield, with contributions from team members Rafi Ayub, Hannah Moran, Cal Rueb, and Connor Jennings. Special thanks to Molly Vorwerck, Stuart Ritchie, and Maggie Vo for their support.
