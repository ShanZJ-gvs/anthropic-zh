# 在 Claude Developer Platform 上推出高级工具使用

> Introducing advanced tool use on the Claude Developer Platform

Anthropic Engineering · 2025-11-24 · [英文原文](https://www.anthropic.com/research/advanced-tool-use) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

AI Agent 的未来，是模型能够在数百乃至数千个工具之间无缝协作。例如，一个 IDE 助手可以整合 git 操作、文件处理、包管理器、测试框架和部署流水线；一个运维协调 Agent 可以同时连接 Slack、GitHub、Google Drive、Jira、公司数据库以及数十个 MCP 服务器。

> The future of AI agents is one where models work seamlessly across hundreds or thousands of tools. An IDE assistant that integrates git operations, file manipulation, package managers, testing frameworks, and deployment pipelines. An operations coordinator that connects Slack, GitHub, Google Drive, Jira, company databases, and dozens of MCP servers simultaneously.

要[构建有效的 Agent](https://www.anthropic.com/research/building-effective-agents)，它们需要能够使用不受数量限制的工具库，而不必事先把每一份定义都塞进上下文。我们关于结合 MCP 使用[代码执行](https://www.anthropic.com/engineering/code-execution-with-mcp)的博文讨论过：在 Agent 读到请求之前，工具结果和定义有时就会占用 50,000+ Token。Agent 应当按需发现并加载工具，只保留与当前任务相关的内容。

> To [build effective agents](https://www.anthropic.com/research/building-effective-agents), they need to work with unlimited tool libraries without stuffing every definition into context upfront. Our blog article on using [code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) discussed how tool results and definitions can sometimes consume 50,000+ tokens before an agent reads a request. Agents should discover and load tools on-demand, keeping only what's relevant for the current task.

Agent 还需要能够从代码中调用工具。使用自然语言进行工具调用时，每一次调用都需要完整的一轮推理，中间结果无论是否有用，都会堆积在上下文中。代码天然适合编排逻辑，例如循环、条件判断和数据变换。Agent 需要能够根据手头任务，在代码执行与推理之间灵活选择。

> Agents also need the ability to call tools from code. When using natural language tool calling, each invocation requires a full inference pass, and intermediate results pile up in context whether they're useful or not. Code is a natural fit for orchestration logic, such as loops, conditionals, and data transformations. Agents need the flexibility to choose between code execution and inference based on the task at hand.

Agent 还需要从示例中学习正确的工具用法，而不能只依赖 schema 定义。JSON schema 规定了结构上什么是有效的，却无法表达使用模式：何时应包含可选参数、哪些组合是合理的，或者你的 API 期望遵循哪些约定。

> Agents also need to learn correct tool usage from examples, not just schema definitions. JSON schemas define what's structurally valid, but can't express usage patterns: when to include optional parameters, which combinations make sense, or what conventions your API expects.

今天，我们发布三项功能，使这一切成为可能：

> Today, we're releasing three features that make this possible:

- **Tool Search Tool**，它让 Claude 能够使用搜索工具访问数千个工具，而不占用其上下文窗口<br>**Tool Search Tool,** which allows Claude to use search tools to access thousands of tools without consuming its context window

- **Programmatic Tool Calling**，它让 Claude 能够在代码执行环境中调用工具，从而减轻对模型上下文窗口的影响<br>**Programmatic Tool Calling**, which allows Claude to invoke tools in a code execution environment reducing the impact on the model’s context window

- **工具使用示例**，它提供一套通用标准，用来演示如何有效使用某个给定工具<br>**Tool Use Examples**, which provides a universal standard for demonstrating how to effectively use a given tool

在内部测试中，我们发现这些功能帮助我们做成了用常规工具使用模式无法完成的事情。例如，**[Claude for Excel](https://www.claude.com/claude-for-excel)** 使用 Programmatic Tool Calling 读取并修改包含数千行的电子表格，而不会让模型的上下文窗口过载。

> In internal testing, we’ve found these features have helped us build things that wouldn’t have been possible with conventional tool use patterns. For example, **[Claude for Excel](https://www.claude.com/claude-for-excel)** uses Programmatic Tool Calling to read and modify spreadsheets with thousands of rows without overloading the model’s context window.

根据我们的经验，我们相信这些功能会为你能用 Claude 构建的东西打开新的可能性。

> Based on our experience, we believe these features open up new possibilities for what you can build with Claude.

[视频](https://youtu.be/2MJDdzSXL74)

## Tool Search Tool

> Tool Search Tool

### 挑战

> The challenge

MCP 工具定义为模型提供了重要上下文，但随着接入的服务器增多，这些 Token 会不断累积。设想一套五服务器配置：

> MCP tool definitions provide important context, but as more servers connect, those tokens can add up. Consider a five-server setup:

- GitHub：35 个工具（约 26K Token）<br>GitHub: 35 tools (~26K tokens)

- Slack：11 个工具（约 21K Token）<br>Slack: 11 tools (~21K tokens)

- Sentry：5 个工具（约 3K Token）<br>Sentry: 5 tools (~3K tokens)

- Grafana：5 个工具（约 3K Token）<br>Grafana: 5 tools (~3K tokens)

- Splunk：2 个工具（约 2K Token）<br>Splunk: 2 tools (~2K tokens)

这意味着在对话开始之前，就有 58 个工具占用大约 55K Token。再接入更多服务器，例如 Jira（仅它自己就会占用约 17K Token），你很快就会接近 100K+ Token 的额外开销。在 Anthropic，我们见过工具定义在优化前占用 134K Token 的情况。

> That's 58 tools consuming approximately 55K tokens before the conversation even starts. Add more servers like Jira (which alone uses ~17K tokens) and you're quickly approaching 100K+ token overhead. At Anthropic, we've seen tool definitions consume 134K tokens before optimization.

但 Token 成本并不是唯一的问题。最常见的失败是选错工具和参数不正确，尤其是当工具名称相近时，例如 `notification-send-user` 与 `notification-send-channel`。

> But token cost isn't the only issue. The most common failures are wrong tool selection and incorrect parameters, especially when tools have similar names like `notification-send-user` vs. `notification-send-channel`.

### 我们的方案

> Our solution

Tool Search Tool 不会预先加载全部工具定义，而是按需发现工具。Claude 只会看到当前任务实际需要的工具。

> Instead of loading all tool definitions upfront, the Tool Search Tool discovers tools on-demand. Claude only sees the tools it actually needs for the current task.

![上下文用量对比图：传统做法与 Tool Search Tool。传统做法占用 77.2k/200k Token，剩余 61.4%；使用 Tool Search Tool 后占用 8.7k/200k Token，剩余 95.65%。](https://assets.claude.com/f359296f770706608901eadaffbff4ca0b67874c.png)

*图 1*

> Figure 1

与 Claude 传统做法保留的 122,800 Token 相比，Tool Search Tool 保留了 191,300 Token 的上下文。

> Tool Search Tool preserves 191,300 tokens of context compared to 122,800 with Claude’s traditional approach.

传统做法：

> Traditional approach:

- 预先加载全部工具定义（50+ 个 MCP 工具约 72K Token）<br>All tool definitions loaded upfront (~72K tokens for 50+ MCP tools)

- 对话历史和系统 Prompt 争夺剩余空间<br>Conversation history and system prompt compete for remaining space

- 总上下文消耗：在任何工作开始前约 77K Token<br>Total context consumption: ~77K tokens before any work begins

使用 Tool Search Tool 时：

> With the Tool Search Tool:

- 预先只加载 Tool Search Tool（约 500 Token）<br>Only the Tool Search Tool loaded upfront (~500 tokens)

- 按需发现工具（3-5 个相关工具，约 3K Token）<br>Tools discovered on-demand as needed (3-5 relevant tools, ~3K tokens)

- 总上下文消耗：约 8.7K Token，保留 95% 的上下文窗口<br>Total context consumption: ~8.7K tokens, preserving 95% of context window

这意味着在仍能访问完整工具库的同时，Token 用量减少了 85%。内部测试表明，在处理大型工具库时，MCP 评测的准确率有显著提升。启用 Tool Search Tool 后，Opus 4 从 49% 提升到 74%，Opus 4.5 从 79.5% 提升到 88.1%。

> This represents an 85% reduction in token usage while maintaining access to your full tool library. Internal testing showed significant accuracy improvements on MCP evaluations when working with large tool libraries. Opus 4 improved from 49% to 74%, and Opus 4.5 improved from 79.5% to 88.1% with Tool Search Tool enabled.

### Tool Search Tool 如何工作

> How the Tool Search Tool works

Tool Search Tool 让 Claude 动态发现工具，而不是预先加载全部定义。你把全部工具定义提供给 API，但用 `defer_loading: true` 标记工具，使它们可按需发现。被延迟加载的工具起初不会进入 Claude 的上下文。Claude 起初只能看到 Tool Search Tool 本身，以及任何 `defer_loading: false` 的工具（即你最关键、最常用的工具）。

> The Tool Search Tool lets Claude dynamically discover tools instead of loading all definitions upfront. You provide all your tool definitions to the API, but mark tools with `defer_loading: true` to make them discoverable on-demand. Deferred tools aren't loaded into Claude's context initially. Claude only sees the Tool Search Tool itself plus any tools with `defer_loading: false` (your most critical, frequently-used tools).

当 Claude 需要特定能力时，它会搜索相关工具。Tool Search Tool 返回匹配工具的引用，这些引用随后会在 Claude 的上下文中展开为完整定义。

> When Claude needs specific capabilities, it searches for relevant tools. The Tool Search Tool returns references to matching tools, which get expanded into full definitions in Claude's context.

例如，如果 Claude 需要与 GitHub 交互，它会搜索 "github"，此时只有 `github.createPullRequest` 和 `github.listIssues` 会被加载——而不会加载你来自 Slack、Jira 和 Google Drive 的另外 50+ 个工具。

> For example, if Claude needs to interact with GitHub, it searches for "github," and only `github.createPullRequest` and `github.listIssues` get loaded—not your other 50+ tools from Slack, Jira, and Google Drive.

这样一来，Claude 既能访问你的完整工具库，又只需为实际需要的工具支付 Token 成本。

> This way, Claude has access to your full tool library while only paying the token cost for tools it actually needs.

**Prompt 缓存说明：** Tool Search Tool 不会破坏 Prompt 缓存，因为被延迟加载的工具会完全排除在初始 Prompt 之外。只有在 Claude 搜索到它们之后，它们才会被加入上下文，因此你的系统 Prompt 和核心工具定义仍然可以缓存。

> **Prompt caching note:** Tool Search Tool doesn't break prompt caching because deferred tools are excluded from the initial prompt entirely. They're only added to context after Claude searches for them, so your system prompt and core tool definitions remain cacheable.

**实现：**

> **Implementation:**

```
{
  "tools": [
    // Include a tool search tool (regex, BM25, or custom)
    {"type": "tool_search_tool_regex_20251119", "name": "tool_search_tool_regex"},

    // Mark tools for on-demand discovery
    {
      "name": "github.createPullRequest",
      "description": "Create a pull request",
      "input_schema": {...},
      "defer_loading": true
    }
    // ... hundreds more deferred tools with defer_loading: true
  ]
}
```

对于 MCP 服务器，你可以延迟加载整个服务器，同时保持特定的高频工具处于已加载状态：

> For MCP servers, you can defer loading entire servers while keeping specific high-use tools loaded:

```
{
  "type": "mcp_toolset",
  "mcp_server_name": "google-drive",
  "default_config": {"defer_loading": true}, # defer loading the entire server
  "configs": {
    "search_files": {
"defer_loading": false
    }  // Keep most used tool loaded
  }
}
```

Claude Developer Platform 开箱即提供基于正则表达式和基于 BM25 的搜索工具，你也可以使用嵌入或其他策略实现自定义搜索工具。

> The Claude Developer Platform provides regex-based and BM25-based search tools out of the box, but you can also implement custom search tools using embeddings or other strategies.

### 何时使用 Tool Search Tool

> When to use the Tool Search Tool

与任何架构决策一样，启用 Tool Search Tool 涉及权衡。该功能会在工具调用之前增加一步搜索，因此当上下文节省和准确率提升超过额外延迟时，它能带来最佳回报。

> Like any architectural decision, enabling the Tool Search Tool involves trade-offs. The feature adds a search step before tool invocation, so it delivers the best ROI when the context savings and accuracy improvements outweigh additional latency.

**适合使用的情况：**

> **Use it when:**

- 工具定义占用超过 10K Token<br>Tool definitions consuming >10K tokens

- 遇到工具选择准确率问题<br>Experiencing tool selection accuracy issues

- 构建由多个服务器驱动的 MCP 系统<br>Building MCP-powered systems with multiple servers

- 可用工具达到 10 个以上<br>10+ tools available

**收益较小的情况：**

> **Less beneficial when:**

- 工具库较小（少于 10 个工具）<br>Small tool library (<10 tools)

- 每次会话都会频繁使用全部工具<br>All tools used frequently in every session

- 工具定义本身很精简<br>Tool definitions are compact

## Programmatic Tool Calling

> Programmatic Tool Calling

### 挑战

> The challenge

随着工作流变得更复杂，传统工具调用会带来两个根本问题：

> Traditional tool calling creates two fundamental problems as workflows become more complex:

- **中间结果造成的上下文污染**：当 Claude 分析一个 10MB 日志文件以查找错误模式时，整个文件都会进入其上下文窗口，尽管 Claude 只需要一份错误频率摘要。当跨多张表获取客户数据时，每一条记录无论是否相关，都会累积在上下文中。这些中间结果会消耗大量 Token 预算，甚至可能把重要信息完全挤出上下文窗口。<br>**Context pollution from intermediate results**: When Claude analyzes a 10MB log file for error patterns, the entire file enters its context window, even though Claude only needs a summary of error frequencies. When fetching customer data across multiple tables, every record accumulates in context regardless of relevance. These intermediate results consume massive token budgets and can push important information out of the context window entirely.

- **推理开销与人工综合**：每一次工具调用都需要完整的一轮模型推理。收到结果后，Claude 必须“目测”数据以提取相关信息，推理各部分如何拼合，并决定下一步做什么——这一切都通过自然语言处理完成。一个包含五个工具的工作流意味着五轮推理，再加上 Claude 解析每一份结果、比较数值并综合结论。这既慢又容易出错。<br>**Inference overhead and manual synthesis**: Each tool call requires a full model inference pass. After receiving results, Claude must "eyeball" the data to extract relevant information, reason about how pieces fit together, and decide what to do next—all through natural language processing. A five tool workflow means five inference passes plus Claude parsing each result, comparing values, and synthesizing conclusions. This is both slow and error-prone.

### 我们的方案

> Our solution

Programmatic Tool Calling 让 Claude 通过代码编排工具，而不是通过一次次单独的 API 往返。Claude 不再一次请求一个工具、并把每一份结果都返回到其上下文中，而是编写代码来调用多个工具、处理它们的输出，并控制哪些信息真正进入其上下文窗口。

> Programmatic Tool Calling enables Claude to orchestrate tools through code rather than through individual API round-trips. Instead of Claude requesting tools one at a time with each result being returned to its context, Claude writes code that calls multiple tools, processes their outputs, and controls what information actually enters its context window.

Claude 擅长编写代码；让它用 Python 而不是自然语言工具调用来表达编排逻辑，你会得到更可靠、更精确的控制流。循环、条件判断、数据变换和错误处理都在代码中显式写出，而不是隐含在 Claude 的推理里。

> Claude excels at writing code and by letting it express orchestration logic in Python rather than through natural language tool invocations, you get more reliable, precise control flow. Loops, conditionals, data transformations, and error handling are all explicit in code rather than implicit in Claude's reasoning.

#### 示例：预算合规检查

> Example: Budget compliance check

考虑一项常见的业务任务：“哪些团队成员超出了他们的第三季度差旅预算？”

> Consider a common business task: "Which team members exceeded their Q3 travel budget?"

你有三个可用工具：

> You have three tools available:

- `get_team_members(department)` - 返回带有 ID 和级别的团队成员列表<br>`get_team_members(department)` - Returns team member list with IDs and levels

- `get_expenses(user_id, quarter)` - 返回某位用户的费用明细<br>`get_expenses(user_id, quarter)` - Returns expense line items for a user

- `get_budget_by_level(level)` - 返回某一员工级别的预算上限<br>`get_budget_by_level(level)` - Returns budget limits for an employee level

**传统做法**：

> **Traditional approach**:

- 获取团队成员 → 20 人<br>Fetch team members → 20 people

- 对每个人，获取其第三季度费用 → 20 次工具调用，每次返回 50-100 条明细（机票、酒店、餐饮、收据）<br>For each person, fetch their Q3 expenses → 20 tool calls, each returning 50-100 line items (flights, hotels, meals, receipts)

- 按员工级别获取预算上限<br>Fetch budget limits by employee level

- 所有这些都会进入 Claude 的上下文：2,000+ 条费用明细（50 KB+）<br>All of this enters Claude's context: 2,000+ expense line items (50 KB+)

- Claude 手动加总每个人的费用，查找其预算，并将费用与预算上限比较<br>Claude manually sums each person's expenses, looks up their budget, compares expenses against budget limits

- 更多次往返模型，上下文消耗显著<br>More round-trips to the model, significant context consumption

**使用 Programmatic Tool Calling**：

> **With Programmatic Tool Calling**:

Claude 不再让每一份工具结果都返回给自己，而是编写一个 Python 脚本，编排整个工作流。该脚本在 Code Execution 工具（一个沙箱环境）中运行，并在需要你的工具返回结果时暂停。当你通过 API 返回工具结果时，它们由脚本处理，而不是被模型消耗。脚本继续执行，Claude 只看到最终输出。

> Instead of each tool result returning to Claude, Claude writes a Python script that orchestrates the entire workflow. The script runs in the Code Execution tool (a sandboxed environment), pausing when it needs results from your tools. When you return tool results via the API, they're processed by the script rather than consumed by the model. The script continues executing, and Claude only sees the final output.

![Programmatic Tool Calling 流程图：用户向 API 发送请求，Claude 生成带自定义工具调用的 Python 脚本；脚本在容器中运行，遇到自定义工具调用时暂停，由用户返回结果后继续，最终只把脚本结果交回 Claude。](https://assets.claude.com/65737d69a3290ed5c1f3c3b8dc873645a9dcc2eb.png)

*图 2*

> Figure 2

Programmatic Tool Calling 让 Claude 通过代码而不是一次次单独的 API 往返来编排工具，从而支持并行执行工具。

> Programmatic Tool Calling enables Claude to orchestrate tools through code rather than through individual API round-trips, allowing for parallel tool execution.

下面是 Claude 为这项预算合规任务编写的编排代码：

> Here's what Claude's orchestration code looks like for the budget compliance task:

```
team = await get_team_members("engineering")

# Fetch budgets for each unique level
levels = list(set(m["level"] for m in team))
budget_results = await asyncio.gather(*[
    get_budget_by_level(level) for level in levels
])

# Create a lookup dictionary: {"junior": budget1, "senior": budget2, ...}
budgets = {level: budget for level, budget in zip(levels, budget_results)}

# Fetch all expenses in parallel
expenses = await asyncio.gather(*[
    get_expenses(m["id"], "Q3") for m in team
])

# Find employees who exceeded their travel budget
exceeded = []
for member, exp in zip(team, expenses):
    budget = budgets[member["level"]]
    total = sum(e["amount"] for e in exp)
    if total > budget["travel_limit"]:
        exceeded.append({
            "name": member["name"],
            "spent": total,
            "limit": budget["travel_limit"]
        })

print(json.dumps(exceeded))
```

Claude 的上下文只接收最终结果：那两到三位超出预算的人。2,000+ 条明细、中间加总以及预算查找都不会影响 Claude 的上下文，从而把消耗从 200KB 原始费用数据降到仅 1KB 结果。

> Claude's context receives only the final result: the two to three people who exceeded their budget. The 2,000+ line items, the intermediate sums, and the budget lookups do not affect Claude’s context, reducing consumption from 200KB of raw expense data to just 1KB of results.

效率提升十分显著：

> The efficiency gains are substantial:

- **节省 Token**：通过把中间结果留在 Claude 的上下文之外，PTC 大幅降低了 Token 消耗。在复杂研究任务上，平均用量从 43,588 Token 降到 27,297 Token，减少了 37%。<br>**Token savings**: By keeping intermediate results out of Claude's context, PTC dramatically reduces token consumption. Average usage dropped from 43,588 to 27,297 tokens, a 37% reduction on complex research tasks.

- **降低延迟**：每一次 API 往返都需要模型推理（数百毫秒到数秒）。当 Claude 在单个代码块中编排 20+ 次工具调用时，你可以省去 19+ 轮推理。API 会处理工具执行，而不必每次都回到模型。<br>**Reduced latency**: Each API round-trip requires model inference (hundreds of milliseconds to seconds). When Claude orchestrates 20+ tool calls in a single code block, you eliminate 19+ inference passes. The API handles tool execution without returning to the model each time.

- **提升准确率**：通过写出显式的编排逻辑，Claude 比在自然语言中同时处理多份工具结果时更少出错。内部知识检索从 25.6% 提升到 28.5%；[GIA 基准](https://arxiv.org/abs/2311.12983)从 46.5% 提升到 51.2%。<br>**Improved accuracy**: By writing explicit orchestration logic, Claude makes fewer errors than when juggling multiple tool results in natural language. Internal knowledge retrieval improved from 25.6% to 28.5%; [GIA benchmarks](https://arxiv.org/abs/2311.12983) from 46.5% to 51.2%.

生产工作流涉及杂乱数据、条件逻辑以及需要扩展的操作。Programmatic Tool Calling 让 Claude 以程序化方式处理这种复杂性，同时把注意力放在可采取行动的结果上，而不是原始数据处理上。

> Production workflows involve messy data, conditional logic, and operations that need to scale. Programmatic Tool Calling lets Claude handle that complexity programmatically while keeping its focus on actionable results rather than raw data processing.

### Programmatic Tool Calling 如何工作

> How Programmatic Tool Calling works

#### 1. 将工具标记为可从代码调用

> 1. Mark tools as callable from code

把 code_execution 加入工具，并设置 allowed_callers，让工具选择加入程序化执行：

> Add code_execution to tools, and set allowed_callers to opt-in tools for programmatic execution:

```
{
  "tools": [
    {
      "type": "code_execution_20250825",
      "name": "code_execution"
    },
    {
      "name": "get_team_members",
      "description": "Get all members of a department...",
      "input_schema": {...},
      "allowed_callers": ["code_execution_20250825"] # opt-in to programmatic tool calling
    },
    {
      "name": "get_expenses",
 	...
    },
    {
      "name": "get_budget_by_level",
	...
    }
  ]
}
```

API 会把这些工具定义转换成 Claude 可以调用的 Python 函数。

> The API converts these tool definitions into Python functions that Claude can call.

#### 2. Claude 编写编排代码

> 2. Claude writes orchestration code

Claude 不再一次请求一个工具，而是生成 Python 代码：

> Instead of requesting tools one at a time, Claude generates Python code:

```
{
  "type": "server_tool_use",
  "id": "srvtoolu_abc",
  "name": "code_execution",
  "input": {
    "code": "team = get_team_members('engineering')\n..." # the code example above
  }
}
```

#### 3. 工具执行时不进入 Claude 的上下文

> 3. Tools execute without hitting Claude's context

当代码调用 get_expenses() 时，你会收到一个带有 caller 字段的工具请求：

> When the code calls get_expenses(), you receive a tool request with a caller field:

```
{
  "type": "tool_use",
  "id": "toolu_xyz",
  "name": "get_expenses",
  "input": {"user_id": "emp_123", "quarter": "Q3"},
  "caller": {
    "type": "code_execution_20250825",
    "tool_id": "srvtoolu_abc"
  }
}
```

你提供结果，该结果在 Code Execution 环境中处理，而不是进入 Claude 的上下文。代码中的每一次工具调用都会重复这一请求-响应循环。

> You provide the result, which is processed in the Code Execution environment rather than Claude's context. This request-response cycle repeats for each tool call in the code.

#### 4. 只有最终输出进入上下文

> 4. Only final output enters context

代码运行结束后，只有代码的结果会返回给 Claude：

> When the code finishes running, only the results of the code are returned to Claude:

```
{
  "type": "code_execution_tool_result",
  "tool_use_id": "srvtoolu_abc",
  "content": {
    "stdout": "[{\"name\": \"Alice\", \"spent\": 12500, \"limit\": 10000}...]"
  }
}
```

这就是 Claude 看到的全部内容，而不是沿途处理的 2000+ 条费用明细。

> This is all Claude sees, not the 2000+ expense line items processed along the way.

### 何时使用 Programmatic Tool Calling

> When to use Programmatic Tool Calling

Programmatic Tool Calling 会在你的工作流中增加一步代码执行。当 Token 节省、延迟改善和准确率提升足够显著时，这项额外开销是值得的。

> Programmatic Tool Calling adds a code execution step to your workflow. This extra overhead pays off when the token savings, latency improvements, and accuracy gains are substantial.

**最有收益的情况：**

> **Most beneficial when:**

- 处理大型数据集，而你只需要聚合结果或摘要<br>Processing large datasets where you only need aggregates or summaries

- 运行包含三次或更多相互依赖工具调用的多步骤工作流<br>Running multi-step workflows with three or more dependent tool calls

- 在 Claude 看到工具结果之前对其进行过滤、排序或变换<br>Filtering, sorting, or transforming tool results before Claude sees them

- 处理中间数据不应影响 Claude 推理的任务<br>Handling tasks where intermediate data shouldn't influence Claude's reasoning

- 对许多条目运行并行操作（例如检查 50 个端点）<br>Running parallel operations across many items (checking 50 endpoints, for example)

**收益较小的情况：**

> **Less beneficial when:**

- 进行简单的单工具调用<br>Making simple single-tool invocations

- 处理 Claude 应当看到并推理全部中间结果的任务<br>Working on tasks where Claude should see and reason about all intermediate results

- 运行响应很小的快速查找<br>Running quick lookups with small responses

## 工具使用示例

> Tool Use Examples

### 挑战

> The challenge

JSON Schema 擅长定义结构——类型、必填字段、允许的枚举值——但它无法表达使用模式：何时应包含可选参数、哪些组合是合理的，或者你的 API 期望遵循哪些约定。

> JSON Schema excels at defining structure–types, required fields, allowed enums–but it can't express usage patterns: when to include optional parameters, which combinations make sense, or what conventions your API expects.

考虑一个支持工单 API：

> Consider a support ticket API:

```
{
  "name": "create_ticket",
  "input_schema": {
    "properties": {
      "title": {"type": "string"},
      "priority": {"enum": ["low", "medium", "high", "critical"]},
      "labels": {"type": "array", "items": {"type": "string"}},
      "reporter": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "name": {"type": "string"},
          "contact": {
            "type": "object",
            "properties": {
              "email": {"type": "string"},
              "phone": {"type": "string"}
            }
          }
        }
      },
      "due_date": {"type": "string"},
      "escalation": {
        "type": "object",
        "properties": {
          "level": {"type": "integer"},
          "notify_manager": {"type": "boolean"},
          "sla_hours": {"type": "integer"}
        }
      }
    },
    "required": ["title"]
  }
}
```

该 schema 定义了什么是有效的，却留下了一些关键问题没有回答：

> The schema defines what's valid, but leaves critical questions unanswered:

- **格式歧义：** `due_date` 应使用 "2024-11-06"、"Nov 6, 2024"，还是 "2024-11-06T00:00:00Z"？<br>**Format ambiguity:** Should `due_date` use "2024-11-06", "Nov 6, 2024", or "2024-11-06T00:00:00Z"?

- **ID 约定：** `reporter.id` 是 UUID、"USR-12345"，还是仅仅 "12345"？<br>**ID conventions:** Is `reporter.id` a UUID, "USR-12345", or just "12345"?

- **嵌套结构用法：** Claude 应在何时填充 `reporter.contact`？<br>**Nested structure usage:** When should Claude populate `reporter.contact`?

- **参数关联：** `escalation.level` 和 `escalation.sla_hours` 与优先级如何相关？<br>**Parameter correlations:** How do `escalation.level` and `escalation.sla_hours` relate to priority?

这些歧义可能导致格式错误的工具调用，以及不一致的参数用法。

> These ambiguities can lead to malformed tool calls and inconsistent parameter usage.

### 我们的方案

> Our solution

工具使用示例让你可以直接在工具定义中提供示例工具调用。你不再只依赖 schema，而是向 Claude 展示具体的使用模式：

> Tool Use Examples let you provide sample tool calls directly in your tool definitions. Instead of relying on schema alone, you show Claude concrete usage patterns:

```
{
    "name": "create_ticket",
    "input_schema": { /* same schema as above */ },
    "input_examples": [
      {
        "title": "Login page returns 500 error",
        "priority": "critical",
        "labels": ["bug", "authentication", "production"],
        "reporter": {
          "id": "USR-12345",
          "name": "Jane Smith",
          "contact": {
            "email": "jane@acme.com",
            "phone": "+1-555-0123"
          }
        },
        "due_date": "2024-11-06",
        "escalation": {
          "level": 2,
          "notify_manager": true,
          "sla_hours": 4
        }
      },
      {
        "title": "Add dark mode support",
        "labels": ["feature-request", "ui"],
        "reporter": {
          "id": "USR-67890",
          "name": "Alex Chen"
        }
      },
      {
        "title": "Update API documentation"
      }
    ]
  }
```

从这三个示例中，Claude 学到：

> From these three examples, Claude learns:

- **格式约定**：日期使用 YYYY-MM-DD，用户 ID 遵循 USR-XXXXX，标签使用 kebab-case<br>**Format conventions**: Dates use YYYY-MM-DD, user IDs follow USR-XXXXX, labels use kebab-case

- **嵌套结构模式**：如何构造 reporter 对象及其嵌套的 contact 对象<br>**Nested structure patterns**: How to construct the reporter object with its nested contact object

- **可选参数关联**：严重缺陷包含完整联系信息，以及带有严格 SLA 的升级；功能请求包含报告人，但不包含联系信息或升级；内部任务只有标题<br>**Optional parameter correlations**: Critical bugs have full contact info + escalation with tight SLAs; feature requests have reporter but no contact/escalation; internal tasks have title only

在我们自己的内部测试中，工具使用示例把复杂参数处理的准确率从 72% 提升到了 90%。

> In our own internal testing, tool use examples improved accuracy from 72% to 90% on complex parameter handling.

### 何时使用工具使用示例

> When to use Tool Use Examples

工具使用示例会给你的工具定义增加 Token，因此当准确率提升超过额外成本时，它们最有价值。

> Tool Use Examples add tokens to your tool definitions, so they’re most valuable when accuracy improvements outweigh the additional cost.

**最有收益的情况：**

> **Most beneficial when:**

- 复杂的嵌套结构，其中有效的 JSON 并不意味着用法正确<br>Complex nested structures where valid JSON doesn't imply correct usage

- 具有许多可选参数、且包含模式很重要的工具<br>Tools with many optional parameters and inclusion patterns matter

- 带有 schema 未能覆盖的领域特定约定的 API<br>APIs with domain-specific conventions not captured in schemas

- 相似工具，示例可以澄清该用哪一个（例如 `create_ticket` 与 `create_incident`）<br>Similar tools where examples clarify which one to use (e.g., `create_ticket` vs `create_incident`)

**收益较小的情况：**

> **Less beneficial when:**

- 用法显而易见的简单单参数工具<br>Simple single-parameter tools with obvious usage

- Claude 已经理解的标准格式，例如 URL 或电子邮件<br>Standard formats like URLs or emails that Claude already understands

- 更适合由 JSON Schema 约束处理的校验问题<br>Validation concerns better handled by JSON Schema constraints

## 最佳实践

> Best practices

构建会采取真实世界行动的 Agent，意味着要同时处理规模、复杂性和精确性。这三项功能协同工作，分别解决工具使用工作流中的不同瓶颈。下面说明如何有效组合它们。

> Building agents that take real-world actions means handling scale, complexity, and precision simultaneously. These three features work together to solve different bottlenecks in tool use workflows. Here's how to combine them effectively.

### 有策略地叠加功能

> Layer features strategically

并非每个 Agent 在给定任务上都需要使用全部三项功能。从你最大的瓶颈开始：

> Not every agent needs to use all three features for a given task. Start with your biggest bottleneck:

- 工具定义造成的上下文膨胀 → Tool Search Tool<br>Context bloat from tool definitions → Tool Search Tool

- 大型中间结果污染上下文 → Programmatic Tool Calling<br>Large intermediate results polluting context → Programmatic Tool Calling

- 参数错误和格式错误的调用 → 工具使用示例<br>Parameter errors and malformed calls → Tool Use Examples

这种聚焦的做法让你能够针对限制 Agent 表现的具体约束采取措施，而不是一开始就增加复杂性。

> This focused approach lets you address the specific constraint limiting your agent's performance, rather than adding complexity upfront.

然后再按需叠加其他功能。它们是互补的：Tool Search Tool 确保找到正确的工具，Programmatic Tool Calling 确保高效执行，工具使用示例确保正确调用。

> Then layer additional features as needed. They're complementary: Tool Search Tool ensures the right tools are found, Programmatic Tool Calling ensures efficient execution, and Tool Use Examples ensure correct invocation.

### 配置 Tool Search Tool 以改进发现

> Set up Tool Search Tool for better discovery

工具搜索会匹配名称和描述，因此清晰、描述性强的定义能提高发现准确率。

> Tool search matches against names and descriptions, so clear, descriptive definitions improve discovery accuracy.

```
// Good
{
    "name": "search_customer_orders",
    "description": "Search for customer orders by date range, status, or total amount. Returns order details including items, shipping, and payment info."
}

// Bad
{
    "name": "query_db_orders",
    "description": "Execute order query"
}
```

加入系统 Prompt 指引，让 Claude 知道有哪些可用能力：

> Add system prompt guidance so Claude knows what's available:

```
You have access to tools for Slack messaging, Google Drive file management, 
Jira ticket tracking, and GitHub repository operations. Use the tool search 
to find specific capabilities.
```

始终加载你最常用的三到五个工具，其余则延迟加载。这样既能让常见操作立即可用，又能对其余能力按需发现。

> Keep your three to five most-used tools always loaded, defer the rest. This balances immediate access for common operations with on-demand discovery for everything else.

### 配置 Programmatic Tool Calling 以确保正确执行

> Set up Programmatic Tool Calling for correct execution

由于 Claude 会编写代码来解析工具输出，请清楚记录返回格式。这有助于 Claude 写出正确的解析逻辑：

> Since Claude writes code to parse tool outputs, document return formats clearly. This helps Claude write correct parsing logic:

```
{
    "name": "get_orders",
    "description": "Retrieve orders for a customer.
Returns:
    List of order objects, each containing:
    - id (str): Order identifier
    - total (float): Order total in USD
    - status (str): One of 'pending', 'shipped', 'delivered'
    - items (list): Array of {sku, quantity, price}
    - created_at (str): ISO 8601 timestamp"
}
```

下面列出适合选择加入、并能从程序化编排中受益的工具：

> See below for opt-in tools that benefit from programmatic orchestration:

- 可以并行运行的工具（相互独立的操作）<br>Tools that can run in parallel (independent operations)

- 可以安全重试的操作（幂等）<br>Operations safe to retry (idempotent)

### 配置工具使用示例以提高参数准确率

> Set up Tool Use Examples for parameter accuracy

为行为清晰度编写示例：

> Craft examples for behavioral clarity:

- 使用真实数据（真实城市名、合理价格，而不是 "string" 或 "value"）<br>Use realistic data (real city names, plausible prices, not "string" or "value")

- 用最小、部分和完整指定模式展示多样性<br>Show variety with minimal, partial, and full specification patterns

- 保持简洁：每个工具 1-5 个示例<br>Keep it concise: 1-5 examples per tool

- 聚焦歧义（只在正确用法无法从 schema 明显看出时添加示例）<br>Focus on ambiguity (only add examples where correct usage isn't obvious from schema)

## 开始使用

> Getting started

这些功能目前以测试版提供。要启用它们，请添加 beta 请求头，并包含你需要的工具：

> These features are available in beta. To enable them, add the beta header and include the tools you need:

```
client.beta.messages.create(
    betas=["advanced-tool-use-2025-11-20"],
    model="claude-sonnet-4-5-20250929",
    max_tokens=4096,
    tools=[
        {"type": "tool_search_tool_regex_20251119", "name": "tool_search_tool_regex"},
        {"type": "code_execution_20250825", "name": "code_execution"},
        # Your tools with defer_loading, allowed_callers, and input_examples
    ]
)
```

有关详细的 API 文档和 SDK 示例，请参阅我们的：

> For detailed API documentation and SDK examples, see our:

- Tool Search Tool 的[文档](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)和 [cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/tool_search_with_embeddings.ipynb)<br>[Documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) and [cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/tool_search_with_embeddings.ipynb) for Tool Search Tool

- Programmatic Tool Calling 的[文档](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling)和 [cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/programmatic_tool_calling_ptc.ipynb)<br>[Documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling) and [cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/programmatic_tool_calling_ptc.ipynb) for Programmatic Tool Calling

- 工具使用示例的[文档](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use#providing-tool-use-examples)<br>[Documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use#providing-tool-use-examples) for Tool Use Examples

这些功能把工具使用从简单的函数调用，推进到智能编排。随着 Agent 处理跨越数十个工具和大型数据集的更复杂工作流，动态发现、高效执行和可靠调用会成为基础能力。

> These features move tool use from simple function calling toward intelligent orchestration. As agents tackle more complex workflows spanning dozens of tools and large datasets, dynamic discovery, efficient execution, and reliable invocation become foundational.

我们很期待看到你构建出什么。

> We're excited to see what you build.

## 致谢

> Acknowledgments

本文由 Bin Wu 撰写，Adam Jones、Artur Renault、Henry Tay、Jake Noble、Noah Picard、Sam Jiang 以及 Claude Developer Platform 团队亦有贡献。这项工作建立在 Chris Gorgolewski、Daniel Jiang、Jeremy Fox 和 Mike Lambert 的基础研究之上。我们也从整个 AI 生态系统中汲取了灵感，包括 [Joel Pobar 的 LLMVM](https://github.com/9600dev/llmvm)、[Cloudflare 的 Code Mode](https://blog.cloudflare.com/code-mode/) 以及 [Code Execution as MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)。特别感谢 Andy Schumeister、Hamish Kerr、Keir Bradwell、Matt Bleifer 和 Molly Vorwerck 的支持。

> Written by Bin Wu, with contributions from Adam Jones, Artur Renault, Henry Tay, Jake Noble, Noah Picard, Sam Jiang, and the Claude Developer Platform team. This work builds on foundational research by Chris Gorgolewski, Daniel Jiang, Jeremy Fox and Mike Lambert. We also drew inspiration from across the AI ecosystem, including [Joel Pobar's LLMVM](https://github.com/9600dev/llmvm), [Cloudflare's Code Mode](https://blog.cloudflare.com/code-mode/) and [Code Execution as MCP](https://www.anthropic.com/engineering/code-execution-with-mcp). Special thanks to Andy Schumeister, Hamish Kerr, Keir Bradwell, Matt Bleifer and Molly Vorwerck for their support.
