# 为 Agent 编写有效工具——借助 Agent

Anthropic Engineering · 2025-09-11 · [英文原文](https://www.anthropic.com/research/writing-tools-for-agents) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

[Model Context Protocol (MCP)](https://modelcontextprotocol.io/docs/getting-started/intro) 可以让 LLM Agent 借助可能多达数百个工具来解决真实世界的任务。但我们如何让这些工具发挥最大效力？

本文将介绍我们在多种 Agent 式 AI 系统<sup>1</sup>中提升表现时最有效的技术。

我们首先介绍你可以如何：

- 构建并测试工具原型

- 与 Agent 一起创建并运行对工具的全面评测

- 与 Claude Code 等 Agent 协作，自动提升工具表现

最后，我们总结一路上归纳出的高质量工具编写原则：

- 选择该实现（以及不该实现）的工具

- 用命名空间划分工具，明确功能边界

- 让工具向 Agent 返回有意义的上下文

- 针对 Token 效率优化工具响应

- 对工具描述和规格做 Prompt 工程

![示意图：工程师可能如何使用 Claude Code 评测 Agent 工具的效力。](https://assets.claude.com/50174ea4fc501866625b411b73d490f84059560c.png)

*图 1*

构建评测可以让你系统地衡量工具表现。你可以用 Claude Code 对照这项评测自动优化工具。

## 什么是工具？

在计算中，确定性系统在输入相同时每次都会产生相同输出，而像 Agent 这样的*非确定性*系统，即便起始条件相同，也可能生成不同的回复。

传统上编写软件时，我们是在确定性系统之间订立契约。例如，像 `getWeather(“NYC”)` 这样的函数调用，每次被调用时都会以完全相同的方式获取纽约市的天气。

工具是一种新型软件，反映的是确定性系统与非确定性 Agent 之间的契约。当用户问“我今天该带伞吗？”，Agent 可能会调用天气工具、凭通用知识作答，甚至先追问地点。偶尔，Agent 也可能产生幻觉，甚至没弄明白如何使用某个工具。

这意味着，为 Agent 编写软件时需要从根本上重新思考方法：不要像给其他开发者或系统编写函数和 API 那样去写工具和 [MCP 服务器](https://modelcontextprotocol.io/)，而需要为 Agent 来设计它们。

我们的目标是扩大 Agent 借助工具、采取多种成功策略来解决广泛任务时能够有效发挥作用的范围。幸运的是，根据我们的经验，对 Agent 最“顺手”的工具，对人类来说往往也出人意料地容易理解。

## 如何编写工具

本节介绍如何与 Agent 协作，既编写也改进你交给它们的工具。先快速搭起工具原型并在本地测试。接着运行全面评测，衡量后续改动。与 Agent 并肩工作，你可以反复评测并改进工具，直到 Agent 在真实世界任务上取得出色表现。

### 构建原型

如果不亲自上手，很难预判 Agent 会觉得哪些工具顺手、哪些不顺手。先快速搭起工具原型。如果你用 [Claude Code](https://www.anthropic.com/claude-code) 来编写工具（也可能一次完成），给 Claude 提供工具将依赖的软件库、API 或 SDK 文档会很有帮助（其中也可能包括 [MCP SDK](https://modelcontextprotocol.io/docs/sdk)）。对 LLM 友好的文档通常可以在官方文档站点的扁平 `llms.txt` 文件中找到（这是我们的 [API](https://docs.anthropic.com/llms.txt) 文档）。

把工具包装进[本地 MCP 服务器](https://modelcontextprotocol.io/docs/develop/connect-local-servers)或 [Desktop 扩展](https://www.anthropic.com/engineering/desktop-extensions)（DXT），就可以在 Claude Code 或 Claude Desktop 应用中连接并测试这些工具。

要将本地 MCP 服务器连接到 Claude Code，运行 `claude mcp add <name> <command> [args...]`。

要将本地 MCP 服务器或 DXT 连接到 Claude Desktop 应用，分别前往 `Settings > Developer` 或 `Settings > Extensions`。

工具也可以直接传入 [Anthropic API](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview) 调用，以便做程序化测试。

亲自测试工具，找出粗糙之处。收集用户反馈，围绕你期望工具支撑的用例和 Prompt 建立直觉。

### 运行评测

接下来，你需要通过运行评测来衡量 Claude 使用你的工具的效果。先生成大量扎根于真实用途的评测任务。我们建议与 Agent 协作，帮助分析结果并决定如何改进工具。可在我们的[工具评测手册](https://platform.claude.com/cookbook/tool-evaluation-tool-evaluation)中查看这一过程的端到端示例。

![图表：人工编写与 Claude 优化的 Slack MCP 服务器在测试集上的准确率。](https://assets.claude.com/3a39cc76d1215b134f7e9784c56d8513dd47ee21.png)

*图 2*

我们内部 Slack 工具在留出测试集上的表现

#### 生成评测任务

有了早期原型，Claude Code 可以迅速探索你的工具，并创建数十组 Prompt 与回复对。Prompt 应受真实用途启发，并基于真实的数据源和服务（例如内部知识库和微服务）。我们建议避免过于简单或表面化的“沙箱”环境，因为它们无法用足够的复杂度对工具做压力测试。扎实的评测任务可能需要多次工具调用——甚至数十次。

下面是一些扎实任务的例子：

- 下周与 Jane 安排一次会议，讨论我们最新的 Acme Corp 项目。附上上次项目规划会议的笔记，并预订一间会议室。

- 客户 ID 9182 报告称，一次购买尝试被扣了三次款。找出所有相关日志条目，并判断是否还有其他客户受到同一问题影响。

- 客户 Sarah Chen 刚提交了取消请求。准备一份挽留方案。判断：（1）他们为何离开，（2）哪种挽留方案最有吸引力，以及（3）在提出方案前我们应注意哪些风险因素。

下面是一些较弱任务的例子：

- 下周与 jane@acme.corp 安排一次会议。

- 在支付日志中搜索 `purchase_complete` 和 `customer_id=9182`。

- 找出客户 ID 45892 的取消请求。

每个评测 Prompt 都应配有可核验的回复或最终结果。核验器可以简单到对标准答案与采样回复做精确字符串比较，也可以复杂到请 Claude 评判回复。避免过于严格的核验器，以免因格式、标点或合理的替代表述等无关差异而拒绝正确回复。

对每一组 Prompt-回复，你还可以选择指定 Agent 在完成任务时应调用的工具，以便在评测中衡量 Agent 是否成功把握了每个工具的用途。不过，由于正确完成任务可能有多条有效路径，应尽量避免过度指定或过拟合到某一种策略。

#### 运行评测

我们建议通过直接的 LLM API 调用，以程序化方式运行评测。使用简单的 Agent 循环（用 `while` 循环包裹交替进行的 LLM API 调用与工具调用）：每个评测任务一个循环。每个评测 Agent 应获得单个任务 Prompt 和你的工具。

在评测 Agent 的系统 Prompt 中，我们建议指示 Agent 不仅输出结构化回复块（用于核验），还输出推理和反馈块。指示 Agent 在工具调用和回复块*之前*输出这些内容，可能通过触发思维链（CoT）行为来提升 LLM 的有效智能。

如果你用 Claude 运行评测，可以打开[交错思考](https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking#interleaved-thinking)，获得类似的“开箱即用”功能。这有助于你探究 Agent 为何调用或不调用某些工具，并指出工具描述和规格中需要改进的具体方面。

除了顶层准确率，我们还建议收集其他指标，例如单次工具调用和任务的总运行时间、工具调用总数、Token 总消耗以及工具错误。跟踪工具调用有助于揭示 Agent 常走的工作流，并为合并工具提供一些机会。

![图表：人工编写与 Claude 优化的 Asana MCP 服务器在测试集上的准确率。](https://assets.claude.com/4d7c32b695b79f433893434ea1536c5d1851f5bd.png)

*图 3*

我们内部 Asana 工具在留出测试集上的表现

#### 分析结果

Agent 是你发现问题和提供反馈的得力伙伴，范围从相互矛盾的工具描述，到低效的工具实现和令人困惑的工具 schema。不过请记住，Agent 在反馈和回复中省略的内容，往往比它们写出来的更重要。LLM 并不总是[言其所指](https://www.anthropic.com/research/tracing-thoughts-language-model)。

观察 Agent 在何处卡住或困惑。通读评测 Agent 的推理和反馈（或 CoT），找出粗糙之处。审阅原始交互记录（包括工具调用和工具响应），捕捉 Agent 的 CoT 中未明确描述的任何行为。要读出言外之意；记住，你的评测 Agent 并不一定知道正确答案和策略。

分析你的工具调用指标。大量重复的工具调用可能意味着需要合理调整分页或 Token 上限参数；大量因无效参数导致的工具错误，可能意味着工具需要更清晰的描述或更好的示例。当我们推出 Claude 的[网页搜索工具](https://www.anthropic.com/news/web-search)时，我们发现 Claude 会不必要地在工具的 `query` 参数后追加 `2025`，使搜索结果产生偏差并降低表现（我们通过改进工具描述，把 Claude 引导回了正确方向）。

### 与 Agent 协作

你甚至可以让 Agent 分析你的结果并为你改进工具。只需把评测 Agent 的交互记录拼接起来，粘贴到 Claude Code 中。Claude 擅长分析交互记录并一次性重构大量工具——例如，确保在做出新改动时，工具实现和描述仍保持自洽。

事实上，本文中的大部分建议，都来自我们用 Claude Code 反复优化内部工具实现。我们的评测建立在内部工作区之上，映射了内部工作流的复杂性，包括真实的项目、文档和消息。

我们依靠留出测试集，确保没有过拟合到“训练”评测。这些测试集表明，即便超出我们用“专家”工具实现所达到的水平——无论这些工具是由研究人员手写，还是由 Claude 自己生成——我们仍能进一步提升表现。

下一节，我们将分享从这一过程中学到的部分内容。

## 编写有效工具的原则

本节将我们的经验提炼为编写有效工具的几条指导原则。

### 为 Agent 选择合适的工具

工具更多并不总是带来更好的最终结果。我们观察到的一个常见错误，是工具仅仅包装现有软件功能或 API 端点——无论这些工具是否适合 Agent。这是因为 Agent 与传统软件具有不同的“可供性”——也就是说，它们感知自己能用这些工具采取哪些潜在行动的方式不同。

LLM Agent 的“上下文”有限（也就是说，它们一次能处理的信息量有上限），而计算机内存便宜且充足。考虑在通讯录中搜索联系人的任务。传统软件程序可以高效地存储并逐个处理联系人列表，检查完一个再处理下一个。

然而，如果 LLM Agent 使用一个返回全部联系人的工具，然后不得不逐 Token 阅读每一个，它就是在把有限的上下文空间浪费在无关信息上（想象一下在通讯录里从上到下逐页阅读来找联系人——也就是暴力搜索）。更好、也更自然的做法（对 Agent 和人类都一样）是先跳到相关页面（也许按字母顺序找到它）。

我们建议构建少量经过深思熟虑、针对特定高影响工作流的工具，使其与评测任务匹配，再由此扩展。在通讯录这个例子中，你可以选择实现 `search_contacts` 或 `message_contact` 工具，而不是 `list_contacts` 工具。

工具可以合并功能，在底层处理可能的*多个*离散操作（或 API 调用）。例如，工具可以用相关元数据充实工具响应，或在单次工具调用中处理经常串联的多步任务。

下面是一些例子：

- 与其实现 `list_users`、`list_events` 和 `create_event` 工具，不如考虑实现一个 `schedule_event` 工具，由它查找空闲时间并安排活动。

- 与其实现 `read_logs` 工具，不如考虑实现一个 `search_logs` 工具，只返回相关日志行以及一些周围上下文。

- 与其实现 `get_customer_by_id`、`list_transactions` 和 `list_notes` 工具，不如实现一个 `get_customer_context` 工具，一次性汇总客户近期且相关的全部信息。

确保你构建的每个工具都有清晰、独特的用途。工具应使 Agent 能够像人类在获得相同底层资源时那样拆分并解决任务，同时减少原本会被中间输出消耗的上下文。

工具过多或工具功能重叠，也可能分散 Agent 的注意力，使其无法采取高效策略。仔细、有选择地规划你构建（或不构建）的工具，确实会带来回报。

### 为工具划分命名空间

你的 AI Agent 可能会获得数十个 MCP 服务器和数百个不同工具的访问权限——包括其他开发者提供的工具。当工具功能重叠或用途含糊时，Agent 可能会搞不清该用哪一个。

命名空间划分（把相关工具归到共同前缀下）有助于在大量工具之间划清边界；MCP 客户端有时默认就会这样做。例如，按服务划分命名空间（如 `asana_search`、`jira_search`）以及按资源划分（如 `asana_projects_search`、`asana_users_search`），可以帮助 Agent 在正确的时机选择正确的工具。

我们发现，在基于前缀和基于后缀的命名空间划分之间做选择，会对我们的工具使用评测产生不可忽视的影响。影响因 LLM 而异，我们鼓励你根据自己的评测选择命名方案。

Agent 可能会调用错误的工具、用错误的参数调用正确的工具、调用过少的工具，或错误地处理工具响应。通过有选择地实现那些名称反映任务自然划分的工具，你可以同时减少加载到 Agent 上下文中的工具和工具描述数量，并把 Agent 式计算从 Agent 的上下文卸载回工具调用本身。这会降低 Agent 整体出错的风险。

### 让工具返回有意义的上下文

同样地，工具实现应小心只向 Agent 返回高信号信息。它们应优先考虑上下文相关性而非灵活性，并避免低层技术标识符（例如：`uuid`、`256px_image_url`、`mime_type`）。像 `name`、`image_url` 和 `file_type` 这样的字段，更有可能直接指导 Agent 的后续行动和回复。

与晦涩的标识符相比，Agent 处理自然语言名称、术语或标识符通常也要成功得多。我们发现，仅仅把任意的字母数字 UUID 解析为语义更明确、更可解释的语言（甚至是从 0 开始编号的 ID 方案），就能通过减少幻觉，显著提升 Claude 在检索任务中的精度。

在某些情况下，Agent 可能需要灵活地同时处理自然语言和技术标识符输出，哪怕只是为了触发下游工具调用（例如，`search_user(name=’jane’)` → `send_message(id=12345)`）。你可以通过在工具中暴露一个简单的 `response_format` 枚举参数来同时支持两者，让 Agent 控制工具返回 `“concise”` 还是 `“detailed”` 响应（见下图）。

你可以添加更多格式以获得更大灵活性，类似 GraphQL，你可以精确选择想接收哪些信息。下面是一个用于控制工具响应详略程度的 ResponseFormat 枚举示例：

```
enum ResponseFormat {
   DETAILED = "detailed",
   CONCISE = "concise"
}
```

下面是详细工具响应的示例（206 个 Token）：

![代码片段：详细工具响应示例。](https://assets.claude.com/539db7ca7a096880267718e85cc47b4fe399237b.png)

*图 4*

下面是简洁工具响应的示例（72 个 Token）：

![代码片段：简洁工具响应示例。](https://assets.claude.com/d4f649a66482efb5a80cf14ea85e84974ede1c49.png)

*图 5*

Slack 线程和线程回复由唯一的 `thread_ts` 标识，获取线程回复时需要用到它们。`thread_ts` 和其他 ID（`channel_id`、`user_id`）可以从 `“detailed”` 工具响应中取得，以便继续进行需要这些信息的工具调用。`“concise”` 工具响应只返回线程内容，不含 ID。在这个例子中，使用 `“concise”` 工具响应时，我们只用了约 ⅓ 的 Token。

即便是工具响应的结构——例如 XML、JSON 或 Markdown——也可能影响评测表现：并不存在放之四海而皆准的方案。这是因为 LLM 是在下一 Token 预测上训练的，往往在与训练数据匹配的格式上表现更好。最优响应结构会因任务和 Agent 而有很大差异。我们鼓励你根据自己的评测选择最佳响应结构。

### 针对 Token 效率优化工具响应

优化上下文的质量很重要。但优化工具响应返回给 Agent 的上下文*数量*也同样重要。

对于任何可能占用大量上下文的工具响应，我们建议组合实现分页、范围选择、过滤和/或截断，并设置合理的默认参数值。对于 Claude Code，我们默认将工具响应限制为 25,000 个 Token。我们预期 Agent 的有效上下文长度会随时间增长，但对上下文高效工具的需求仍会存在。

如果你选择截断响应，务必用有帮助的说明引导 Agent。你可以直接鼓励 Agent 采取更节省 Token 的策略，例如在知识检索任务中做多次小而定向的搜索，而不是一次宽泛搜索。同样，如果工具调用引发错误（例如在输入校验期间），你可以对错误响应做 Prompt 工程，清楚传达具体且可执行的改进建议，而不是给出晦涩的错误码或堆栈跟踪。

下面是截断工具响应的示例：

![截断工具响应示例。](https://assets.claude.com/ab8215ec703f716da62dbab2da54367a99435667.png)

*图 6*

下面是无帮助错误响应的示例：

![无帮助的工具错误响应示例。](https://assets.claude.com/2445187904704fec8c50af0b950e310ba743fac2.png)

*图 7*

下面是有帮助错误响应的示例：

![有帮助的错误响应示例。](https://assets.claude.com/810661bd44a35fb273806ae95160040155978c3e.png)

*图 8*

工具截断和错误响应可以引导 Agent 采取更节省 Token 的工具使用行为（使用过滤器或分页），或给出格式正确的工具输入示例。

### 对工具描述做 Prompt 工程

现在我们来到改进工具最有效的方法之一：对工具描述和规格做 Prompt 工程。因为这些内容会加载到 Agent 的上下文中，它们可以共同引导 Agent 采取有效的工具调用行为。

编写工具描述和规格时，想想你会如何向团队里的新同事介绍这个工具。考虑你可能默认带入的上下文——专门的查询格式、小众术语的定义、底层资源之间的关系——并把它写清楚。通过清楚描述（并用严格的数据模型强制约束）预期的输入和输出，避免歧义。特别是，输入参数应有不含糊的命名：与其使用名为 `user` 的参数，不如尝试名为 `user_id` 的参数。

借助评测，你可以更有把握地衡量 Prompt 工程的影响。即便对工具描述做很小的改进，也可能带来显著提升。在我们对工具描述做出精确改进之后，Claude Sonnet 3.5 在 [SWE-bench Verified](https://www.anthropic.com/engineering/swe-bench-sonnet) 评测上取得了当时最先进的表现，大幅降低了错误率并提高了任务完成度。

你可以在我们的[开发者指南](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/implement-tool-use#best-practices-for-tool-definitions)中找到工具定义的其他最佳实践。如果你在为 Claude 构建工具，我们也建议阅读工具如何被动态加载进 Claude 的[系统 Prompt](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/implement-tool-use#tool-use-system-prompt)。最后，如果你在为 MCP 服务器编写工具，[工具注解](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)有助于披露哪些工具需要开放世界访问或会做出破坏性更改。

## 展望未来

要为 Agent 构建有效工具，我们需要把软件开发实践从可预测的确定性模式，重新定向到非确定性模式。

通过本文所述的迭代、评测驱动过程，我们识别出使工具成功的一些一致模式：有效的工具经过有意且清晰的定义，审慎使用 Agent 上下文，能够在多样的工作流中组合使用，并使 Agent 能够直觉地解决真实世界任务。

未来，我们预期 Agent 与世界交互的具体机制会继续演进——从 MCP 协议的更新，到底层 LLM 本身的升级。通过对面向 Agent 的工具采取系统化、评测驱动的改进方法，我们可以确保随着 Agent 变得更有能力，它们所使用的工具也会同步演进。

## 致谢

本文由 Ken A 撰写，并得到以下同事的宝贵贡献：Research（Barry Zhang、Zachary Witten、Daniel Jiang、Matt Bell、Maggie Vo）、MCP（Theodora Chu、John Welsh、David Soria Parra、Adam Jones）、Product Engineering（Santiago Seira）、Marketing（Molly Vorwerck）、Design（Drew Roper）以及 Applied AI（Christian Ryan、Alexander Bricken）。

## 脚注

<sup>1</sup>训练底层 LLM 本身除外。
