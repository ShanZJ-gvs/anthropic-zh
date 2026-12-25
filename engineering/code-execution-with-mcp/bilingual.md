# 结合 MCP 使用代码执行：构建更高效的 Agent

> Code execution with MCP: Building more efficient agents

Anthropic Engineering · 2025-11-04 · [英文原文](https://www.anthropic.com/research/code-execution-with-mcp) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

[Model Context Protocol（MCP）](https://modelcontextprotocol.io/) 是一种开放标准，用于将 AI Agent 连接到外部系统。传统上，要把 Agent 接到工具和数据，每一对组合都需要定制集成，由此造成碎片化和重复劳动，难以扩展真正互联的系统。MCP 提供了一种通用协议——开发者只需在 Agent 中实现一次 MCP，就能解锁整个集成生态。

> [The Model Context Protocol (MCP)](https://modelcontextprotocol.io/) is an open standard for connecting AI agents to external systems. Connecting agents to tools and data traditionally requires a custom integration for each pairing, creating fragmentation and duplicated effort that makes it difficult to scale truly connected systems. MCP provides a universal protocol—developers implement MCP once in their agent and it unlocks an entire ecosystem of integrations.

自 2024 年 11 月推出 MCP 以来，采用速度很快：社区已经构建了数千个 [MCP 服务器](https://github.com/modelcontextprotocol/servers)，所有主流编程语言都有可用的 [SDK](https://modelcontextprotocol.io/docs/sdk)，业界也已将 MCP 采纳为连接 Agent 与工具和数据的事实标准。

> Since launching MCP in November 2024, adoption has been rapid: the community has built thousands of [MCP servers](https://github.com/modelcontextprotocol/servers), [SDKs](https://modelcontextprotocol.io/docs/sdk) are available for all major programming languages, and the industry has adopted MCP as the de-facto standard for connecting agents to tools and data.

如今，开发者经常构建能够访问数十个 MCP 服务器上数百乃至数千个工具的 Agent。然而，随着接入工具数量增长，预先加载全部工具定义、并让中间结果穿过上下文窗口，会拖慢 Agent 并增加成本。

> Today developers routinely build agents with access to hundreds or thousands of tools across dozens of MCP servers. However, as the number of connected tools grows, loading all tool definitions upfront and passing intermediate results through the context window slows down agents and increases costs.

本文将探讨代码执行如何让 Agent 更高效地与 MCP 服务器交互，在处理更多工具的同时使用更少的 Token。

> In this blog we'll explore how code execution can enable agents to interact with MCP servers more efficiently, handling more tools while using fewer tokens.

## 工具带来的过度 Token 消耗会降低 Agent 效率

> Excessive token consumption from tools makes agents less efficient

随着 MCP 使用规模扩大，有两种常见模式会增加 Agent 的成本和延迟：

> As MCP usage scales, there are two common patterns that can increase agent cost and latency:

1. 工具定义使上下文窗口过载；<br>Tool definitions overload the context window;

2. 中间工具结果消耗额外的 Token。<br>Intermediate tool results consume additional tokens.

### 1. 工具定义使上下文窗口过载

> 1. Tool definitions overload the context window

大多数 MCP 客户端会预先把全部工具定义直接加载进上下文，并用直接工具调用语法将其暴露给模型。这些工具定义可能如下所示：

> Most MCP clients load all tool definitions upfront directly into context, exposing them to the model using a direct tool-calling syntax. These tool definitions might look like:

```
gdrive.getDocument
     Description: Retrieves a document from Google Drive
     Parameters:
                documentId (required, string): The ID of the document to retrieve
                fields (optional, string): Specific fields to return
     Returns: Document object with title, body content, metadata, permissions, etc.
```

```
salesforce.updateRecord
    Description: Updates a record in Salesforce
    Parameters:
               objectType (required, string): Type of Salesforce object (Lead, Contact,      Account, etc.)
               recordId (required, string): The ID of the record to update
               data (required, object): Fields to update with their new values
     Returns: Updated record object with confirmation
```

工具描述会占用更多上下文窗口空间，从而增加响应时间和成本。当 Agent 连接到数千个工具时，它们在读取请求之前就需要处理数十万 Token。

> Tool descriptions occupy more context window space, increasing response time and costs. In cases where agents are connected to thousands of tools, they’ll need to process hundreds of thousands of tokens before reading a request.

### 2. 中间工具结果消耗额外的 Token

> 2. Intermediate tool results consume additional tokens

大多数 MCP 客户端允许模型直接调用 MCP 工具。例如，你可能会让 Agent："从 Google Drive 下载我的会议记录，并把它附到这条 Salesforce 线索上。"

> Most MCP clients allow models to directly call MCP tools. For example, you might ask your agent: "Download my meeting transcript from Google Drive and attach it to the Salesforce lead."

模型会发出类似这样的调用：

> The model will make calls like:

```
TOOL CALL: gdrive.getDocument(documentId: "abc123")
        → returns "Discussed Q4 goals...\n[full transcript text]"
           (loaded into model context)

TOOL CALL: salesforce.updateRecord(
			objectType: "SalesMeeting",
			recordId: "00Q5f000001abcXYZ",
  			data: { "Notes": "Discussed Q4 goals...\n[full transcript text written out]" }
		)
		(model needs to write entire transcript into context again)
```

每一个中间结果都必须经过模型。在这个例子中，完整的通话记录会流经模型两次。对于一场 2 小时的销售会议，这可能意味着额外处理 50,000 个 Token。更大的文档甚至可能超出上下文窗口限制，从而打断工作流。

> Every intermediate result must pass through the model. In this example, the full call transcript flows through twice. For a 2-hour sales meeting, that could mean processing an additional 50,000 tokens. Even larger documents may exceed context window limits, breaking the workflow.

面对大型文档或复杂数据结构时，模型在工具调用之间复制数据时可能更容易出错。

> With large documents or complex data structures, models may be more likely to make mistakes when copying data between tool calls.

![示意图：模型、MCP 客户端与 MCP 服务器之间的交互。MCP 客户端把工具定义加载进上下文窗口，并在模型与 MCP 服务器之间转发 tools/list、tools/call 及对应结果；每次工具调用及其结果都会进入上下文窗口。](https://assets.claude.com/9ecf165020005c09a22a9472cee6309555485619.png)

*图 1*

> Figure 1

MCP 客户端把工具定义加载进模型的上下文窗口，并编排一个消息循环：每次工具调用及其结果，都会在操作之间经过模型。

> The MCP client loads tool definitions into the model's context window and orchestrates a message loop where each tool call and result passes through the model between operations.

## 结合 MCP 使用代码执行可提升上下文效率

> Code execution with MCP improves context efficiency

随着代码执行环境在 Agent 中变得越来越常见，一种解决方案是把 MCP 服务器呈现为代码 API，而不是直接工具调用。这样 Agent 就可以编写代码来与 MCP 服务器交互。这种方法同时应对了上述两个挑战：Agent 可以只加载所需的工具，并在执行环境中处理数据，然后再把结果传回模型。

> With code execution environments becoming more common for agents, a solution is to present MCP servers as code APIs rather than direct tool calls. The agent can then write code to interact with MCP servers. This approach addresses both challenges: agents can load only the tools they need and process data in the execution environment before passing results back to the model.

实现方式有很多种。一种做法是根据已连接的 MCP 服务器，生成全部可用工具的文件树。下面是一个使用 TypeScript 的实现：

> There are a number of ways to do this. One approach is to generate a file tree of all available tools from connected MCP servers. Here's an implementation using TypeScript:

```
servers
├── google-drive
│   ├── getDocument.ts
│   ├── ... (other tools)
│   └── index.ts
├── salesforce
│   ├── updateRecord.ts
│   ├── ... (other tools)
│   └── index.ts
└── ... (other servers)
```

然后，每个工具对应一个文件，大致如下：

> Then each tool corresponds to a file, something like:

```
// ./servers/google-drive/getDocument.ts
import { callMCPTool } from "../../../client.js";

interface GetDocumentInput {
  documentId: string;
}

interface GetDocumentResponse {
  content: string;
}

/* Read a document from Google Drive */
export async function getDocument(input: GetDocumentInput): Promise<GetDocumentResponse> {
  return callMCPTool<GetDocumentResponse>('google_drive__get_document', input);
}
```

上文从 Google Drive 到 Salesforce 的例子，就变成了如下代码：

> Our Google Drive to Salesforce example above becomes the code:

```
// Read transcript from Google Docs and add to Salesforce prospect
import * as gdrive from './servers/google-drive';
import * as salesforce from './servers/salesforce';

const transcript = (await gdrive.getDocument({ documentId: 'abc123' })).content;
await salesforce.updateRecord({
  objectType: 'SalesMeeting',
  recordId: '00Q5f000001abcXYZ',
  data: { Notes: transcript }
});
```

Agent 通过探索文件系统来发现工具：列出 `./servers/` 目录以找到可用服务器（例如 `google-drive` 和 `salesforce`），再读取当前需要的具体工具文件（例如 `getDocument.ts` 和 `updateRecord.ts`），以理解每个工具的接口。这样 Agent 只需加载当前任务所需的定义。这会把 Token 用量从 150,000 降到 2,000——时间和成本节省 98.7%。

> The agent discovers tools by exploring the filesystem: listing the `./servers/` directory to find available servers (like `google-drive` and `salesforce`), then reading the specific tool files it needs (like `getDocument.ts` and `updateRecord.ts`) to understand each tool's interface. This lets the agent load only the definitions it needs for the current task. This reduces the token usage from 150,000 tokens to 2,000 tokens—a time and cost saving of 98.7%.**

Cloudflare [发布了类似发现](https://blog.cloudflare.com/code-mode/)，并把结合 MCP 的代码执行称为 “Code Mode”。核心洞见是一样的：LLM 擅长编写代码，开发者应当利用这一优势，构建能更高效地与 MCP 服务器交互的 Agent。

> Cloudflare [published similar findings](https://blog.cloudflare.com/code-mode/), referring to code execution with MCP as “Code Mode.” The core insight is the same: LLMs are adept at writing code and developers should take advantage of this strength to build agents that interact with MCP servers more efficiently.

## 结合 MCP 使用代码执行的好处

> Benefits of code execution with MCP

结合 MCP 使用代码执行，能让 Agent 更高效地使用上下文：按需加载工具、在数据到达模型之前进行过滤，并在单一步骤中执行复杂逻辑。采用这种方法还有安全和状态管理方面的好处。

> Code execution with MCP enables agents to use context more efficiently by loading tools on demand, filtering data before it reaches the model, and executing complex logic in a single step. There are also security and state management benefits to using this approach.

### 渐进披露

> Progressive disclosure

模型很擅长浏览文件系统。把工具以代码形式呈现在文件系统上，可以让模型按需读取工具定义，而不必一开始就全部读完。

> Models are great at navigating filesystems. Presenting tools as code on a filesystem allows models to read tool definitions on-demand, rather than reading them all up-front.

另一种做法是在服务器上增加一个 `search_tools` 工具，用来查找相关定义。例如，在处理上文假设的 Salesforce 服务器时，Agent 搜索 "salesforce"，并只加载当前任务所需的那些工具。在 `search_tools` 工具中加入细节级别参数，让 Agent 选择所需的细节程度（例如仅名称、名称和描述，或带 schema 的完整定义），也有助于 Agent 节省上下文并高效找到工具。

> Alternatively, a `search_tools` tool can be added to the server to find relevant definitions. For example, when working with the hypothetical Salesforce server used above, the agent searches for "salesforce" and loads only those tools that it needs for the current task. Including a detail level parameter in the `search_tools` tool that allows the agent to select the level of detail required (such as name only, name and description, or the full definition with schemas) also helps the agent conserve context and find tools efficiently.

### 上下文高效的工具结果

> Context efficient tool results

处理大型数据集时，Agent 可以在返回结果之前，先用代码过滤和变换结果。以获取一份 10,000 行的电子表格为例：

> When working with large datasets, agents can filter and transform results in code before returning them. Consider fetching a 10,000-row spreadsheet:

```
// Without code execution - all rows flow through context
TOOL CALL: gdrive.getSheet(sheetId: 'abc123')
        → returns 10,000 rows in context to filter manually

// With code execution - filter in the execution environment
const allRows = await gdrive.getSheet({ sheetId: 'abc123' });
const pendingOrders = allRows.filter(row => 
  row["Status"] === 'pending'
);
console.log(`Found ${pendingOrders.length} pending orders`);
console.log(pendingOrders.slice(0, 5)); // Only log first 5 for review
```

Agent 看到的是五行，而不是 10,000 行。类似模式也适用于聚合、跨多个数据源的连接，或提取特定字段——所有这些都不会让上下文窗口膨胀。

> The agent sees five rows instead of 10,000. Similar patterns work for aggregations, joins across multiple data sources, or extracting specific fields—all without bloating the context window.

#### 更强大且更节省上下文的控制流

> More powerful and context-efficient control flow

循环、条件判断和错误处理可以用熟悉的代码模式完成，而不必把单个工具调用串联起来。例如，如果你需要在 Slack 中收到部署通知，Agent 可以这样写：

> Loops, conditionals, and error handling can be done with familiar code patterns rather than chaining individual tool calls. For example, if you need a deployment notification in Slack, the agent can write:

```
let found = false;
while (!found) {
  const messages = await slack.getChannelHistory({ channel: 'C123456' });
  found = messages.some(m => m.text.includes('deployment complete'));
  if (!found) await new Promise(r => setTimeout(r, 5000));
}
console.log('Deployment notification received');
```

这种方法比在 Agent 循环中交替进行 MCP 工具调用和 sleep 命令更高效。

> This approach is more efficient than alternating between MCP tool calls and sleep commands through the agent loop.

此外，能够写出一棵随后被执行的条件树，也能节省“首 Token 延迟”：Agent 不必等待模型去评估 if 语句，而可以让代码执行环境来完成这件事。

> Additionally, being able to write out a conditional tree that gets executed also saves on “time to first token” latency: rather than having to wait for a model to evaluate an if-statement, the agent can let the code execution environment do this.

### 保护隐私的操作

> Privacy-preserving operations

当 Agent 结合 MCP 使用代码执行时，中间结果默认留在执行环境中。这样，Agent 只能看到你明确记录或返回的内容，意味着你不希望与模型共享的数据可以流经工作流，而从不进入模型的上下文。

> When agents use code execution with MCP, intermediate results stay in the execution environment by default. This way, the agent only sees what you explicitly log or return, meaning data you don’t wish to share with the model can flow through your workflow without ever entering the model's context.

对于更敏感的工作负载，Agent Harness 可以自动对敏感数据做 Token 化。例如，假设你需要把电子表格中的客户联系方式导入 Salesforce。Agent 会这样写：

> For even more sensitive workloads, the agent harness can tokenize sensitive data automatically. For example, imagine you need to import customer contact details from a spreadsheet into Salesforce. The agent writes:

```
const sheet = await gdrive.getSheet({ sheetId: 'abc123' });
for (const row of sheet.rows) {
  await salesforce.updateRecord({
    objectType: 'Lead',
    recordId: row.salesforceId,
    data: { 
      Email: row.email,
      Phone: row.phone,
      Name: row.name
    }
  });
}
console.log(`Updated ${sheet.rows.length} leads`);
```

MCP 客户端会拦截数据，并在 PII 到达模型之前将其 Token 化：

> The MCP client intercepts the data and tokenizes PII before it reaches the model:

```
// What the agent would see, if it logged the sheet.rows:
[
  { salesforceId: '00Q...', email: '[EMAIL_1]', phone: '[PHONE_1]', name: '[NAME_1]' },
  { salesforceId: '00Q...', email: '[EMAIL_2]', phone: '[PHONE_2]', name: '[NAME_2]' },
  ...
]
```

随后，当这些数据在另一次 MCP 工具调用中被共享时，会通过 MCP 客户端中的查找完成去 Token 化。真实的电子邮件地址、电话号码和姓名会从 Google Sheets 流向 Salesforce，但从不经过模型。这可以防止 Agent 意外记录或处理敏感数据。你也可以用这种方式定义确定性的安全规则，选择数据可以从哪里流向哪里。

> Then, when the data is shared in another MCP tool call, it is untokenized via a lookup in the MCP client. The real email addresses, phone numbers, and names flow from Google Sheets to Salesforce, but never through the model. This prevents the agent from accidentally logging or processing sensitive data. You can also use this to define deterministic security rules, choosing where data can flow to and from.

### 状态持久化与 Skill

> State persistence and skills

具备文件系统访问能力的代码执行，让 Agent 能够在多次操作之间维持状态。Agent 可以把中间结果写入文件，从而恢复工作并跟踪进度：

> Code execution with filesystem access allows agents to maintain state across operations. Agents can write intermediate results to files, enabling them to resume work and track progress:

```
const leads = await salesforce.query({ 
  query: 'SELECT Id, Email FROM Lead LIMIT 1000' 
});
const csvData = leads.map(l => `${l.Id},${l.Email}`).join('\n');
await fs.writeFile('./workspace/leads.csv', csvData);

// Later execution picks up where it left off
const saved = await fs.readFile('./workspace/leads.csv', 'utf-8');
```

Agent 也可以把自己的代码持久化为可复用函数。一旦 Agent 为某项任务写出了可用代码，就可以保存该实现供以后使用：

> Agents can also persist their own code as reusable functions. Once an agent develops working code for a task, it can save that implementation for future use:

```
// In ./skills/save-sheet-as-csv.ts
import * as gdrive from './servers/google-drive';
export async function saveSheetAsCsv(sheetId: string) {
  const data = await gdrive.getSheet({ sheetId });
  const csv = data.map(row => row.join(',')).join('\n');
  await fs.writeFile(`./workspace/sheet-${sheetId}.csv`, csv);
  return `./workspace/sheet-${sheetId}.csv`;
}

// Later, in any agent execution:
import { saveSheetAsCsv } from './skills/save-sheet-as-csv';
const csvPath = await saveSheetAsCsv('abc123');
```

这与 [Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) 的概念密切相关：Skills 是可复用的说明、脚本和资源文件夹，用来提升模型在专门任务上的表现。给这些已保存的函数加上 SKILL.md 文件，就能形成模型可以引用和使用的结构化 Skill。随着时间推移，这让你的 Agent 能够建立起更高层能力的工具箱，不断演进它高效工作所需的脚手架。

> This ties in closely to the concept of [Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview), folders of reusable instructions, scripts, and resources for models to improve performance on specialized tasks. Adding a SKILL.md file to these saved functions creates a structured skill that models can reference and use. Over time, this allows your agent to build a toolbox of higher-level capabilities, evolving the scaffolding that it needs to work most effectively.

需要注意的是，代码执行本身也会引入复杂性。运行 Agent 生成的代码，需要一个具备适当[沙箱](https://www.anthropic.com/engineering/claude-code-sandboxing)、资源限制和监控的安全执行环境。这些基础设施要求会带来直接工具调用所避免的运维开销和安全考量。代码执行的好处——更低的 Token 成本、更低的延迟以及更好的工具组合——应当与这些实现成本一并权衡。

> Note that code execution introduces its own complexity. Running agent-generated code requires a secure execution environment with appropriate [sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing), resource limits, and monitoring. These infrastructure requirements add operational overhead and security considerations that direct tool calls avoid. The benefits of code execution—reduced token costs, lower latency, and improved tool composition—should be weighed against these implementation costs.

## 总结

> Summary

MCP 为 Agent 连接众多工具和系统提供了基础协议。然而，一旦连接的服务器过多，工具定义和结果就可能消耗过多 Token，从而降低 Agent 效率。

> MCP provides a foundational protocol for agents to connect to many tools and systems. However, once too many servers are connected, tool definitions and results can consume excessive tokens, reducing agent efficiency.

尽管这里的许多问题感觉很新——上下文管理、工具组合、状态持久化——软件工程中其实已有已知解法。代码执行把这些成熟模式应用到 Agent 上，让它们用熟悉的编程结构更高效地与 MCP 服务器交互。如果你实现了这种方法，我们鼓励你与 [MCP 社区](https://modelcontextprotocol.io/community/communication)分享你的发现。

> Although many of the problems here feel novel—context management, tool composition, state persistence—they have known solutions from software engineering. Code execution applies these established patterns to agents, letting them use familiar programming constructs to interact with MCP servers more efficiently. If you implement this approach, we encourage you to share your findings with the [MCP community](https://modelcontextprotocol.io/community/communication).

## 致谢

> Acknowledgments

本文由 Adam Jones 和 Conor Kelly 撰写。感谢 Jeremy Fox、Jerome Swannack、Stuart Ritchie、Molly Vorwerck、Matt Samuels 和 Maggie Vo 对本文草稿提出的反馈。

> This article was written by Adam Jones and Conor Kelly. Thanks to Jeremy Fox, Jerome Swannack, Stuart Ritchie, Molly Vorwerck, Matt Samuels, and Maggie Vo for feedback on drafts of this post.
