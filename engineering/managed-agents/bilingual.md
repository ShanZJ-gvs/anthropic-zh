# 扩展 Managed Agents：将大脑与双手解耦

> Scaling Managed Agents: Decoupling the brain from the hands

Anthropic Engineering · 2026-04-08 · [英文原文](https://www.anthropic.com/research/managed-agents) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*若要开始使用 Claude Managed Agents，请参阅我们的 [文档](https://platform.claude.com/docs/en/managed-agents/overview)。*<br><br>工程博客上反复出现的一个主题，是如何[构建有效的 Agent](https://www.anthropic.com/engineering/building-effective-agents)，以及如何为[长时间运行的工作](https://www.anthropic.com/engineering/harness-design-long-running-apps)[设计 Harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)。贯穿这些工作的一条共同线索是：Harness 固化了关于 Claude 无法独自完成什么的假设。然而，这些假设需要经常受到质疑，因为随着模型进步，它们可能会[过时](http://www.incompleteideas.net/IncIdeas/BitterLesson.html)。

> *Get started with Claude Managed Agents by following our [docs](https://platform.claude.com/docs/en/managed-agents/overview).*
> 
> A running topic on the Engineering Blog is how to [build effective agents](https://www.anthropic.com/engineering/building-effective-agents) and [design harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) for [long-running work](https://www.anthropic.com/engineering/harness-design-long-running-apps). A common thread across this work is that harnesses encode assumptions about what Claude can’t do on its own. However, those assumptions need to be frequently questioned because they can [go stale](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) as models improve.

仅举一例：在先前的工作中，[我们发现](https://www.anthropic.com/engineering/harness-design-long-running-apps) Claude Sonnet 4.5 会在感觉到上下文限制临近时过早收尾任务——这种行为有时被称为「上下文焦虑」。我们通过在 Harness 中加入上下文重置来应对这一点。但当我们把同一套 Harness 用在 Claude Opus 4.5 上时，发现这种行为已经消失。那些重置已经成了累赘。

> As just one example, in prior work [we found](https://www.anthropic.com/engineering/harness-design-long-running-apps) that Claude Sonnet 4.5 would wrap up tasks prematurely as it sensed its context limit approaching—a behavior sometimes called “context anxiety.” We addressed this by adding context resets to the harness. But when we used the same harness on Claude Opus 4.5, we found that the behavior was gone. The resets had become dead weight.

我们预期 Harness 会继续演进。因此我们构建了 Managed Agents：Claude Platform 上的一项托管服务，通过一小套旨在比任何特定实现——包括我们今天运行的实现——更持久的接口，代你运行长时程 Agent。

> We expect harnesses to continue evolving. So we built Managed Agents: a hosted service in the Claude Platform that runs long-horizon agents on your behalf through a small set of interfaces meant to outlast any particular implementation—including the ones we run today.

构建 Managed Agents 意味着要解决计算领域的一个老问题：如何为「[尚未被想到的程序](http://www.catb.org/esr/writings/taoup/html/ch03s01.html)」设计系统。几十年前，操作系统通过把硬件虚拟化为抽象——*进程、文件*——解决了这个问题，这些抽象足够通用，能够服务于当时还不存在的程序。抽象比硬件更持久。`read()` 命令并不关心它访问的是 1970 年代的磁盘组还是现代 SSD。上层抽象保持稳定，下层实现则可以自由变化。

> Building Managed Agents meant solving an old problem in computing: how to design a system for “[programs as yet unthought of](http://www.catb.org/esr/writings/taoup/html/ch03s01.html).” Decades ago, operating systems solved this problem by virtualizing hardware into abstractions—*process, file*—general enough for programs that didn't exist yet. The abstractions outlasted the hardware. The `read()` command is agnostic as to whether it’s accessing a disk pack from the 1970s or a modern SSD. The abstractions on top stayed stable while the implementations underneath changed freely.

Managed Agents 遵循同样的模式。我们虚拟化了 Agent 的组成部分：会话（记录所发生一切的只追加日志）、Harness（调用 Claude 并将 Claude 的工具调用路由到相关基础设施的循环），以及沙箱（Claude 可以在其中运行代码和编辑文件的执行环境）。这使得每一部分的实现都可以被替换，而不干扰其他部分。我们对这些接口的形态有明确主张，但对它们背后运行什么则不作主张。

> Managed Agents follow the same pattern. We virtualized the components of an agent: a session (the append-only log of everything that happened), a harness (the loop that calls Claude and routes Claude’s tool calls to the relevant infrastructure), and a sandbox (an execution environment where Claude can run code and edit files). This allows the implementation of each to be swapped without disturbing the others. We're opinionated about the shape of these interfaces, not about what runs behind them.

![](https://assets.claude.com/903b624ada206b10753a24c6a1367e74a869165d.png)

## 不要收养宠物

> Don’t adopt a pet

我们一开始把所有 Agent 组件放进同一个容器，这意味着会话、Agent Harness 和沙箱共享同一个环境。这种做法有好处，包括文件编辑是直接的系统调用，而且没有需要设计的服务边界。

> We started by placing all agent components into a single container, which meant the session, agent harness, and sandbox all shared an environment. There were benefits to this approach, including that file edits are direct syscalls, and there were no service boundaries to design.

但把一切耦合进同一个容器后，我们碰上了一个老的基础设施问题：我们收养了一只 [*宠物*](https://cloudscaling.com/blog/cloud-computing/the-history-of-pets-vs-cattle/)。在宠物与牲畜的类比中，宠物是有名字、需要亲手照料、你承担不起失去的个体，而牲畜则可以互换。在我们这里，服务器成了那只宠物；如果容器失败，会话就丢失了。如果容器没有响应，我们就得把它护理回健康状态。

> But by coupling everything into one container, we ran into an old infrastructure problem: we’d adopted a [*pet*](https://cloudscaling.com/blog/cloud-computing/the-history-of-pets-vs-cattle/). In the pets-vs-cattle analogy, a pet is a named, hand-tended individual you can’t afford to lose, while cattle are interchangeable. In our case, the server became that pet; if a container failed, the session was lost. If a container was unresponsive, we had to nurse it back to health.

护理容器意味着调试没有响应、卡住的会话。我们唯一能看到内部的窗口是 WebSocket 事件流，但它无法告诉我们失败*在哪里*发生，这意味着 Harness 中的缺陷、事件流中的丢包，或容器离线，表现出来都一样。要弄清出了什么问题，工程师必须在容器内打开一个 shell，但由于那个容器往往还存放着用户数据，这种做法实质上意味着我们缺乏调试能力。

> Nursing containers meant debugging unresponsive stuck sessions. Our only window in was the WebSocket event stream, but that couldn’t tell us *where* failures arose, which meant that a bug in the harness, a packet drop in the event stream, or a container going offline all presented the same. To figure out what went wrong, an engineer had to open a shell inside the container, but because that container often also held user data, that approach essentially meant we lacked the ability to debug.

第二个问题是，Harness 假定 Claude 所处理的一切都与它一起位于容器中。当客户要求我们把 Claude 连接到他们的虚拟私有云时，他们要么必须将自己的网络与我们的网络对等互联，要么在自己的环境中运行我们的 Harness。固化在 Harness 中的一项假设，在我们想把它连接到不同基础设施时成了问题。

> A second issue was that the harness assumed that whatever Claude worked on lived in the container with it. When customers asked us to connect Claude to their virtual private cloud, they had to either peer their network with ours, or run our harness in their own environment. An assumption baked into the harness became a problem when we wanted to connect it to different infrastructure.

## 将大脑与双手解耦

> Decouple the brain from the hands

我们得出的解决方案，是把我们所认为的「大脑」（Claude 及其 Harness）同时与「双手」（执行动作的沙箱和工具）以及「会话」（会话事件日志）解耦。每一部分都成为对其他部分几乎不做假设的接口，并且每一部分都可以独立失败或被替换。

> The solution we arrived at was to decouple what we thought of as the “brain” (Claude and its harness) from both the “hands” (sandboxes and tools that perform actions) and the “session” (the log of session events). Each became an interface that made few assumptions about the others, and each could fail or be replaced independently.

**Harness 离开容器。** 将大脑与双手解耦，意味着 Harness 不再位于容器内部。它调用容器的方式与调用任何其他工具相同：`execute(name, input) → string`。容器变成了牲畜。如果容器死掉，Harness 会把这次失败当作工具调用错误捕获，并传回给 Claude。如果 Claude 决定重试，就可以用一套标准方案重新初始化一个新容器：`provision({resources})`。我们不再需要把失败的容器护理回健康状态。

> **The harness leaves the container.** Decoupling the brain from the hands meant the harness no longer lived inside the container. It called the container the way it called any other tool: `execute(name, input) → string`. The container became cattle. If the container died, the harness caught the failure as a tool-call error and passed it back to Claude. If Claude decided to retry, a new container could be reinitialized with a standard recipe: `provision({resources})`. We no longer had to nurse failed containers back to health.

**从 Harness 失败中恢复。** Harness 也变成了牲畜。因为会话日志位于 Harness 之外，Harness 中没有任何东西需要在崩溃后幸存。当一个 Harness 失败时，可以用 `wake(sessionId)` 重新启动一个新的，用 `getSession(id)` 取回事件日志，并从最后一个事件恢复。在 Agent 循环期间，Harness 用 `emitEvent(id, event)` 写入会话，以便保留一份持久的事件记录。

> **Recovering from harness failure.** The harness also became cattle. Because the session log sits outside the harness, nothing in the harness needs to survive a crash. When one fails, a new one can be rebooted with `wake(sessionId)`, use `getSession(id)` to get back the event log, and resume from the last event. During the agent loop, the harness writes to the session with `emitEvent(id, event)` in order to keep a durable record of events.

![](https://assets.claude.com/7e932a72d45541a6a8a7585181f10efbf018d5c8.png)

**安全边界。** 在耦合设计中，Claude 生成的任何不受信任代码都与凭据在同一个容器中运行——因此一次 Prompt 注入只需说服 Claude 读取它自己的环境。一旦攻击者拿到那些 Token，他们就可以生成新的、不受限制的会话，并把工作委派给它们。缩小作用域是一种显而易见的缓解措施，但这固化了一种关于 Claude 用受限 Token 做不到什么的假设——而 Claude 正变得越来越聪明。结构性的修复是确保这些 Token 永远无法从 Claude 生成代码所运行的沙箱中被触及。

> **The security boundary.** In the coupled design, any untrusted code that Claude generated was run in the same container as credentials—so a prompt injection only had to convince Claude to read its own environment. Once an attacker has those tokens, they can spawn fresh, unrestricted sessions and delegate work to them. Narrow scoping is an obvious mitigation, but this encodes an assumption about what Claude can't do with a limited token—and Claude is getting increasingly smart. The structural fix was to make sure the tokens are never reachable from the sandbox where Claude’s generated code runs.

我们用了两种模式来确保这一点。认证可以与资源捆绑在一起，也可以保存在沙箱之外的保险库中。对于 Git，我们在沙箱初始化期间使用每个仓库的访问 Token 来克隆该仓库，并将其接入本地 git remote。Git 的 `push` 和 `pull` 可以从沙箱内部工作，而 Agent 从未亲自处理该 Token。对于自定义工具，我们支持 MCP，并把 OAuth Token 存储在安全的保险库中。Claude 通过专用代理调用 MCP 工具；这个代理接收与会话关联的 Token。然后代理可以从保险库中取出相应凭据，并向外部服务发起调用。Harness 始终不会得知任何凭据。

> We used two patterns to ensure this. Auth can be bundled with a resource or held in a vault outside the sandbox. For Git, we use each repository’s access token to clone the repo during sandbox initialization and wire it into the local git remote. Git `push` and `pull` work from inside the sandbox without the agent ever handling the token itself. For custom tools, we support MCP and store OAuth tokens in a secure vault. Claude calls MCP tools via a dedicated proxy; this proxy takes in a token associated with the session. The proxy can then fetch the corresponding credentials from the vault and make the call to the external service. The harness is never made aware of any credentials.

## 会话不是 Claude 的上下文窗口

> The session is not Claude’s context window

长时程任务往往会超出 Claude 上下文窗口的长度，而应对这一点的标准方法都涉及关于保留什么的不可逆决定。我们已在关于上下文工程的[先前工作](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)中探索过这些技术。例如，上下文压缩让 Claude 保存其上下文窗口的摘要，而记忆工具让 Claude 把上下文写入文件，从而支持跨会话学习。这可以与上下文裁剪配合使用，后者会选择性地移除 Token，例如旧的工具结果或思考块。

> Long-horizon tasks often exceed the length of Claude’s context window, and the standard ways to address this all involve irreversible decisions about what to keep. We’ve explored these techniques in [prior work](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) on context engineering. For example, compaction lets Claude save a summary of its context window and the memory tool lets Claude write context to files, enabling learning across sessions. This can be paired with context trimming, which selectively removes tokens such as old tool results or thinking blocks.

但对选择性地保留或丢弃上下文作出不可逆决定，可能导致失败。很难知道未来的轮次会需要哪些 Token。如果消息经过上下文压缩步骤被转换，Harness 会把已压缩的消息从 Claude 的上下文窗口中移除，而这些消息只有在被存储的情况下才能恢复。先前的工作[已经探索过](https://arxiv.org/pdf/2512.24601)通过把上下文存储为存在于上下文窗口*之外*的对象来应对这一点。例如，上下文可以是 REPL 中的一个对象，LLM 通过编写代码对其进行过滤或切片，以编程方式访问它。

> But irreversible decisions to selectively retain or discard context can lead to failures. It is difficult to know which tokens the future turns will need. If messages are transformed by a compaction step, the harness removes compacted messages from Claude’s context window, and these are recoverable only if they are stored. Prior work [has explored](https://arxiv.org/pdf/2512.24601) ways to address this by storing context as an object that lives *outside* the context window. For example, context can be an object in a REPL that the LLM programmatically accesses by writing code to filter or slice it.

![](https://assets.claude.com/62203b5b91fee236b0e2752e96ff564044bcbc2a.png)

在 Managed Agents 中，会话提供了同样的好处，充当存在于 Claude 上下文窗口之外的上下文对象。但上下文并不是存储在沙箱或 REPL 中，而是持久地存储在会话日志中。接口 `getEvents(),` 允许大脑通过选择事件流的位置切片来查询上下文。这个接口可以灵活使用，让大脑从上次停止阅读的地方继续，回退到某个特定时刻之前的几个事件以查看前因，或在某个特定动作之前重新阅读上下文。

> In Managed Agents, the session provides this same benefit, serving as a context object that lives outside Claude’s context window. But rather than be stored within the sandbox or REPL, context is durably stored in the session log. The interface, `getEvents(),` allows the brain to interrogate context by selecting positional slices of the event stream. The interface can be used flexibly, allowing the brain to pick up from wherever it last stopped reading, rewinding a few events before a specific moment to see the lead up, or rereading context before a specific action.

任何取回的事件也可以在 Harness 中被转换，然后再传入 Claude 的上下文窗口。这些转换可以是 Harness 所规定的任何内容，包括为达到较高 Prompt 缓存命中率而进行的上下文组织，以及上下文工程。我们把会话中可恢复的上下文存储，与 Harness 中任意的上下文管理这两类关注点分开，因为我们无法预测未来的模型会需要什么样的具体上下文工程。这些接口把那种上下文管理推入 Harness，并且只保证会话是持久的、可供查询的。

> Any fetched events can also be transformed in the harness before being passed to Claude’s context window. These transformations can be whatever the harness encodes, including context organization to achieve a high prompt cache hit rate and context engineering. We separated the concerns of recoverable context storage in the session and arbitrary context management in the harness because we can’t predict what specific context engineering will be required in future models. The interfaces push that context management into the harness, and only guarantee that the session is durable and available for interrogation.

## 许多大脑，许多双手

> Many brains, many hands

**许多大脑。** 将大脑与双手解耦，解决了我们最早收到的客户投诉之一。当团队希望 Claude 针对他们自己 VPC 中的资源工作时，唯一的路径是将他们的网络与我们的网络对等互联，因为装着 Harness 的容器假定每一项资源都紧挨着它。一旦 Harness 不再位于容器中，那个假设就消失了。同样的改动也带来了性能上的回报。当我们最初把大脑放进容器时，这意味着许多大脑就需要同样多的容器。对每一个大脑来说，在那个容器被配置完成之前都无法进行推理；每个会话都要预先支付完整的容器设置成本。每个会话，即使是那些永远不会触及沙箱的会话，都必须克隆仓库、启动进程、从我们的服务器获取待处理事件。

> **Many brains.** Decoupling the brain from the hands solved one of our earliest customer complaints. When teams wanted Claude to work against resources in their own VPC, the only path was to peer their network with ours, because the container holding the harness assumed every resource sat next to it. Once the harness was no longer in the container, that assumption went away. The same change had a performance payoff. When we initially put the brain in a container, it meant that many brains required as many containers. For each brain, no inference could happen until that container was provisioned; every session paid the full container setup cost up front. Every session, even ones that would never touch the sandbox, had to clone the repo, boot the process, fetch pending events from our servers.

那段空等时间用首 Token 时间（TTFT）来表示，它衡量会话从接受工作到产出第一个响应 Token 之间等待了多久。TTFT 是用户最能强烈*感受到*的延迟。

> That dead time is expressed in time-to-first-token (TTFT), which measures how long a session waits between accepting work and producing its first response token. TTFT is the latency the user most acutely *feels*.

将大脑与双手解耦，意味着容器仅在需要时才由大脑通过一次工具调用 `(execute(name, input) → string)` 来配置。因此，一个并不立刻需要容器的会话不必等待容器。编排层一旦从会话日志中拉取待处理事件，推理就可以开始。采用这种架构后，我们的 p50 TTFT 大约下降了 60%，p95 下降了超过 90%。扩展到许多大脑，只意味着启动许多无状态 Harness，并且仅在需要时才把它们连接到双手。

> Decoupling the brain from the hands means that containers are provisioned by the brain via a tool call `(execute(name, input) → string)` only if they are needed. So a session that didn't need a container right away didn't wait for one. Inference could start as soon as the orchestration layer pulled pending events from the session log. Using this architecture, our p50 TTFT dropped roughly 60% and p95 dropped over 90%. Scaling to many brains just meant starting many stateless harnesses, and connecting them to hands only if needed.

**许多双手。** 我们也希望能够把每个大脑连接到许多双手。在实践中，这意味着 Claude 必须对许多执行环境进行推理，并决定把工作发往何处——这是比在单个 shell 中操作更难的认知任务。我们一开始把大脑放在单个容器中，因为早期模型还做不到这一点。随着智能扩展，单个容器反而成了限制：当那个容器失败时，我们会丢失大脑当时伸入的每一只手的状态。

> **Many hands.** We also wanted the ability to connect each brain to many hands. In practice, this means Claude must reason about many execution environments and decide where to send work—a harder cognitive task than operating in a single shell. We started with the brain in a single container because earlier models weren't capable of this. As intelligence scaled, the single container became the limitation instead: when that container failed, we lost state for every hand that the brain was reaching into.

将大脑与双手解耦，使每一只手都成为一个工具，`execute(name, input) → string`：传入名称和输入，返回一个字符串。该接口支持任何自定义工具、任何 MCP 服务器，以及我们自己的工具。Harness 并不知道沙箱是一个容器、一部手机，还是一个宝可梦模拟器。并且因为没有任何一只手与任何一个大脑耦合，大脑可以把双手彼此传递。

> Decoupling the brain from the hands makes each hand a tool, `execute(name, input) → string`: a name and input go in, and a string is returned. That interface supports any custom tool, any MCP server, and our own tools. The harness doesn’t know whether the sandbox is a container, a phone, or a Pokémon emulator. And because no hand is coupled to any brain, brains can pass hands to one another.

![](https://assets.claude.com/1dff25b906f1c276cfb27c2a36638b1128dc4d2a.png)

## 结论

> Conclusion

我们面对的挑战是一个老问题：如何为「尚未被想到的程序」设计系统。操作系统之所以能延续数十年，是因为它们把硬件虚拟化为足够通用的抽象，能够服务于当时还不存在的程序。借助 Managed Agents，我们旨在设计一个系统，能够容纳未来围绕 Claude 的 Harness、沙箱或其他组件。

> The challenge we faced is an old one: how to design a system for “programs as yet unthought of.” Operating systems have lasted decades by virtualizing the hardware into abstractions general enough for programs that didn't exist yet. With Managed Agents, we aimed to design a system that accommodates future harnesses, sandboxes, or other components around Claude.

Managed Agents 本着同样的精神，是一个元 Harness，对 Claude 未来将需要的*具体* Harness 不作主张。相反，它是一个具有通用接口、允许许多不同 Harness 的系统。例如，Claude Code 是一个出色的 Harness，我们在各类任务中广泛使用它。我们也已经表明，面向特定任务的 Agent Harness 在狭窄领域中表现出色。Managed Agents 可以容纳其中任何一种，并随着时间推移匹配 Claude 的智能。

> Managed Agents is a meta-harness in the same spirit, unopinionated about the *specific* harness that Claude will need in the future. Rather, it is a system with general interfaces that allow many different harnesses. For example, Claude Code is an excellent harness that we use widely across tasks. We’ve also shown that task-specific agent harnesses excel in narrow domains. Managed Agents can accommodate any of these, matching Claude’s intelligence over time.

元 Harness 设计意味着对围绕 Claude 的接口有明确主张：我们预期 Claude 将需要操纵状态（会话）和执行计算（沙箱）的能力。我们也预期 Claude 将需要扩展到许多大脑和许多双手的能力。我们设计这些接口，是为了让它们能够在长时间跨度上可靠且安全地运行。但我们对 Claude 将需要的大脑或双手的数量或位置不作任何假设。

> Meta-harness design means being opinionated about the interfaces around Claude: we expect that Claude will need the ability to manipulate state (the session) and perform computation (the sandbox). We also expect that Claude will require the ability to scale to many brains and many hands. We designed the interfaces so that these can be run reliably and securely over long time horizons. But we make no assumptions about the number or location of brains or hands that Claude will need.

## 致谢

> Acknowledgments

本文由 Lance Martin、Gabe Cemaj 和 Michael Cohen 撰写。感谢 N.T.A. 和 Jeremy Fox 就这些主题进行的有益讨论。特别感谢 Agents API 团队和 Jake Eaton 的贡献。

> Written by Lance Martin, Gabe Cemaj, and Michael Cohen. Thanks to N.T.A. and Jeremy Fox for helpful conversations on these topics. Special thanks to the Agents API team and Jake Eaton for their contributions.
