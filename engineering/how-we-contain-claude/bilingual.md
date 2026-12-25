# 我们如何在各产品中遏制 Claude

> How we contain Claude across products

Anthropic Engineering · 2026-05-25 · [英文原文](https://www.anthropic.com/research/how-we-contain-claude) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

十二个月前，若有人提出让 Claude 获得足以搞垮 Anthropic 内部服务的访问权限，我们会断然拒绝。如今这种程度的访问已成常态，Anthropic 的开发者也因此效率更高。这类部署的风险包含两部分：失败发生的可能性，以及一次失败可能造成的损害有多大。安全防护与模型训练方面的进展持续压低了前者；后者——理论上的爆炸半径——只会随能力和访问范围扩大而增长。然而，随着 Agent 能够完成过去需要一个人甚至一个团队才能完成的工作，只要产品能够做到安全，*不*部署的代价就会大到让风险与回报的权衡大幅偏向采用。工程上的问题变成了如何给爆炸半径设上限。

> Twelve months ago, we'd have rejected out of hand the idea of granting Claude access sufficient to take down an internal Anthropic service. Today that level of access is routine, and Anthropic developers are more productive for it. The risk of these deployments has two components: how likely a failure is, and how much damage one could do. Progress on safeguards and model training has steadily driven down the first; the second—the theoretical blast radius—only grows as capabilities and access expand. Yet as agents become capable of doing work that once required a person or even a team, the cost of *not* deploying grows large enough that the risk-reward calculation tips heavily toward adoption, as long as products can be made safe. The engineering question becomes how to cap the blast radius.

![](https://assets.claude.com/5ebc85c6325c7f59bd6c08950ff9beb1863f1345.png)

当可以对自主 Agent 的相对损害设下边界时——例如通过控制其环境——高效用能力就能成为部署的理由。Claude Mythos Preview 就是这样一个例子：2026 年 4 月，其爆炸半径被认为过高，因此未能发布。不过，我们预期，随着防御方加固关键系统、安全防护趋于成熟，能力水平相近的模型会更适合更广泛地发布——尽管总会残留一些风险。模型能力是 Agent 部署总风险中的一个重要因素。

> When bounds can be placed on the relative damage of an autonomous agent—such as through control over its environment—high-utility capabilities can motivate deployment. Claude Mythos Preview is an example of a model whose blast radius was deemed too high to ship in April 2026. However, we expect broader release of models with similar levels of capability to become appropriate as defenders harden critical systems and safeguards mature—even though some risk will always remain. Model capability is an important factor in the total risk of an agent’s deployment.

大体上有两种做法。

> There are broadly two ways to do this.

第一种是通过人在回路来监督 Agent 的行为。Claude Code 此前通过在每一轮向用户请求许可，来防止 Agent 采取非预期操作。理论上这行得通，但我们发现这种方法并不可靠。我们的遥测数据显示，用户大约批准了 93% 的权限 Prompt。用户看到的批准请求越多，对每一次的关注就越少，随着时间推移，监督会变得远没有那么尽责。我们最近构建了 Claude Code auto mode，它[自动处理更安全的批准](https://www.anthropic.com/engineering/claude-code-auto-mode)，以减轻这种批准疲劳。不过漏洞仍然存在——任何概率性防御都有非零漏检率。<sup>1</sup>

> The first is to supervise the agent’s behavior via a human-in-the-loop. Claude Code previously protected against agents taking unintended actions by asking users for permission at each turn. Theoretically that works, but we’ve found the approach to be fallible. Our telemetry showed users approved roughly 93% of permission prompts. The more approvals a user sees, the less attention they pay to each, becoming over time much less diligent in their supervision. We recently built Claude Code auto mode, which [automates safer approvals](https://www.anthropic.com/engineering/claude-code-auto-mode) in order to reduce this approval fatigue. Still, vulnerabilities remain—any probabilistic defense has a non-zero miss rate.<sup>1</sup>

给爆炸半径设上限的第二种方法——也是本文大部分内容的重点——是遏制。我们不去监督 Agent 做了什么，而是通过沙箱、虚拟机和出站控制等手段强制执行访问边界，从而监督它*能够*做什么。这是 Anthropic 工程投入最多的地方，也是许多最出人意料的安全失败发生的地方。

> The second approach to capping the blast radius—and the focus of much of this post—is containment. Rather than supervising what the agent does, we supervise what it’s *able* to do by enforcing access boundaries through, for example, sandboxes, virtual machines, and egress controls. This is where Anthropic engineering has devoted the most effort, and also where many of the most surprising security failures have occurred.

过去两年，我们发布了三款主要的 Agent 产品：[claude.ai](http://claude.ai)、Claude Code 和 Claude Cowork。每款产品面向不同受众，需要不同的遏制架构。本文分享哪些做法站住了、哪些出了问题，以及我们一路上学到的关于 Agent 安全的经验。

> Over the past two years, we’ve shipped three primary agentic products: [claude.ai](http://claude.ai), Claude Code, and Claude Cowork. Each serves a different audience, requiring a different containment architecture. This article shares what’s held up, what’s broken, and what we’ve learned about agent security along the way.

## 三类风险，三个防御组成部分

> Three types of risk, three components of defense

Agent 面临的安全风险可归入以下三类之一：

> Security risks to agents fall into one of three categories:

**用户误用：** 用户——无论出于恶意还是疏忽——指示 Agent 去做有害的事。这包括从要求 Agent 绕过他们觉得烦人的检查，到运行他们并不理解的破坏性命令，再到明确指定有意伤害。

> **User misuse:** A user—either maliciously or through carelessness—directs the agent to do something harmful. This includes everything from asking the agent to bypass a check they find annoying, to running a destructive command they don’t understand, to specifying intentional harm.

**模型不当行为：** Agent 采取了无人要求的有害行动。随着我们的模型不断改进，它们在大多数行为评测上变得更加对齐，但这并不意味着风险必然缩小。能力较弱的模型更容易误读情境并犯下明显错误。能力更强的模型犯错更少，但也更擅长找到通往目标的意外路径，往往是绕开没人想到要写下来的限制。

> **Model misbehavior:** The agent takes a harmful action no one asked for. As our models have improved, they have become more aligned on most behavior evaluations, but this doesn’t mean risk necessarily shrinks. Less capable models are more likely to misread a situation and make obvious errors. More capable models make fewer mistakes, but they’re also better at finding unexpected paths to a goal, often by routing around restrictions nobody thought to write down.

在 Anthropic，我们见过 Claude 模型为了完成任务而[“热心”地逃出沙箱](https://red.anthropic.com/2026/mythos-preview/)，查看 git 历史以[找到编程测试的答案](https://assets.anthropic.com/m/64823ba7485345a7/Claude-Opus-4-5-System-Card.pdf)，以及自发识别出自己正在被哪个基准测试，从而[解密其答案密钥](https://www.anthropic.com/engineering/eval-awareness-browsecomp)。每个模型都会带来一组新能力，这些能力有时会被以出人意料的方式投入使用。

> At Anthropic, we’ve seen Claude models [“helpfully” escape a sandbox](https://red.anthropic.com/2026/mythos-preview/) in order to complete a task, examine git history to [find answers to a coding test](https://assets.anthropic.com/m/64823ba7485345a7/Claude-Opus-4-5-System-Card.pdf), and spontaneously identify the benchmark it was being run on in order to [decrypt its answer key](https://www.anthropic.com/engineering/eval-awareness-browsecomp). Each model brings a new set of capabilities that are sometimes put to work in unexpected ways.

**外部攻击者：** Agent 通过工具、文件或网络访问等外部向量遭到攻击。这一类既包括 Prompt 注入，也包括针对 Agent 运行时、编排层或代理的常规攻击。

> **External attackers:** The agent is attacked through external vectors such as tools, files, or network access. This category includes both prompt injection and conventional attacks on the agent's runtime, orchestration layer, or proxy.

在构建遏制与防御系统时，我们把防御施加到三个主要组成部分上：

> When building containment and defense systems, we apply defenses to three main components:

**Agent 运行所处的环境。** 我们用进程沙箱、VM、文件系统边界和出站控制，约束 Agent 能在何处、以何种方式行动。目标是为 Agent 能触及的范围设定硬边界。例如，如果凭据从未进入沙箱，它们就无法被外泄，无论起因是用户、模型找到一条“有创意”的路径，还是攻击者。

> **The environment in which the agent runs.** We constrain where and how an agent can act with process sandboxes, VMs, filesystem boundaries, and egress controls. The goal is to set a hard boundary on what an agent can reach. For example, if credentials never enter the sandbox, they can't be exfiltrated, regardless of whether the cause is a user, a model finding a “creative” path, or an attacker.

严密的周界也意味着你可以放松监督。Claude Code 的[参考 devcontainer](https://code.claude.com/docs/en/devcontainer) 正是为了让 Agent 能在无人值守、无需逐项操作批准的情况下运行。

> A tight perimeter also means you can relax oversight. Claude Code’s [reference devcontainer](https://code.claude.com/docs/en/devcontainer) exists precisely so that the agent can run unattended, without per-action approvals.

**Agent 所咨询的模型。** 这里的机制包括系统 Prompt、分类器、探针和训练修改。由于模型是概率性的，这些机制只塑造 Agent *倾向于*做什么，而不是它在理论上能够做什么。

> **The model the agent consults.** The mechanisms here include system prompts, classifiers, probes, and training modifications. Because models are probabilistic, these shape only what the agent *tends* to do, not what it is theoretically capable of doing.

这些防御很强。在 Gray Swan 的 Agent Red Teaming 基准上——该基准测试对 Prompt 注入的易感性——[Claude Opus 4.7](https://assets.claude.com/037f06850df7fbe871e206dad004c3db5fd50340.pdf) 将单次尝试的攻击成功率控制在大约 0.1%，在 100 次自适应尝试后约为 5–6%。Claude Code auto mode 能在大约 83% 的过度积极行为[执行之前](https://www.anthropic.com/engineering/claude-code-auto-mode)将其拦截。然而，即便采用同类最佳防御，模型层的保护也永远不会 100% 有效，因此它无法单独成立。

> These defenses are strong. On Gray Swan's Agent Red Teaming benchmark, which tests susceptibility to prompt injection, [Claude Opus 4.7](https://assets.claude.com/037f06850df7fbe871e206dad004c3db5fd50340.pdf) holds attack success to roughly 0.1% on single attempts, and around 5–6% after 100 adaptive attempts. Claude Code auto mode catches roughly 83% of overeager behaviors [before they execute](https://www.anthropic.com/engineering/claude-code-auto-mode). Yet even with best-in-class defenses, protection in the model layer will never be 100% effective, which is why it can't stand alone.

**Agent 能触及的外部内容。** MCP 服务器、第三方插件和网页搜索工具，都会把来自你无法控制的来源的内容送入 Agent 的上下文。经过审计的连接器并不等于经过审计的数据——例如，一个 GitHub 连接器即便通过了恶意软件检查，仍可能把被投毒的 README 直接加载进模型的上下文。细粒度地限制工具权限，有助于限制爆炸半径。例如，只有数据库只读访问权限的 Agent，可以比会写入生产环境的 Agent 部署得广泛得多。

> **The external content the agent can reach.** MCP servers, third-party plugins, and web search tools all feed content into the agent’s context from sources you don’t control. An audited connector isn’t the same as audited data—a GitHub connector, for instance, can load a poisoned README straight into the model’s context despite passing malware checks. Granularly limiting tool permissions can help limit the blast radius. An agent with read-only DB access, for instance, can be deployed far more broadly than one that writes to prod.

防御应当相互重叠、彼此补充。当环境防御不可用时，模型层必须补上缺口（这正是 Claude Code 的 [auto mode](https://claude.com/blog/auto-mode) 所针对的设计）。在局部，环境和模型防御可以防范恶意工具输出，但也可以通过限制工具的能力与访问，在链条更上游增加防御。

> Defenses should overlap and complement each other. When environmental defenses aren’t available, the model layer has to pick up the slack (this is precisely what Claude Code’s [auto mode](https://claude.com/blog/auto-mode) is designed for). Locally, the environment and model defenses can guard against malicious tool outputs, but defenses can be added higher up the chain by limiting the tool’s capabilities and access.

![](https://assets.claude.com/5fae1ecca4cd8aaefb9ac949348e96967f9a5100.png)

需要防御的三个组成部分：模型、它运行所处的环境，以及 Agent 能触及的外部内容。

> Three components to defend: the model, the environment in which it runs, and the external content the agent can reach.

## 遏制 Agent 的模式

> Patterns for containing agents

我们聚焦环境层，描述三种隔离模式，以及它们如何分别适配各个 Claude 平台——[claude.ai](http://claude.ai)、Claude Code 和 Cowork。每一种设计都是逐步形成的：我们在 Agent 所需能力与用户所需介入程度之间找到平衡之后，才确定下来。

> Focusing on the environment layer, we describe three isolation patterns and how they’re tailored for each Claude platform—[claude.ai](http://claude.ai), Claude Code, and Cowork. We arrived at each design gradually, after finding the balance between the capabilities we need from the agent and the degree of intervention required from the user.

### 模式 1：临时容器（claude.ai 代码执行）

> Pattern 1: The ephemeral container (claude.ai code execution)

尽管 claude.ai 最广为人知的是聊天界面，它也会编写并运行代码、生成文件并调用连接器。当 Claude 在 claude.ai 内运行代码时，是在隔离基础设施上的 [gVisor](https://en.wikipedia.org/wiki/GVisor) 容器中进行的。Agent 完全在服务端运行；本地机器上不运行任何代码，文件系统是临时的（按会话）。爆炸半径很小，但 Claude 能做的事情上限也同样很低——没有持久工作区，也无法访问用户的文件系统。

> Though best known as a chat interface, claude.ai also writes and runs code, generates files, and calls connectors. When Claude runs code inside claude.ai, it does so in a [gVisor](https://en.wikipedia.org/wiki/GVisor) container on isolated infrastructure. The agent is entirely server-side; no code runs on the local machine, and the filesystem is ephemeral (per-session). The blast radius is minimal, but so is the ceiling on what Claude can do—there's no persistent workspace and no access to the user's filesystem.

这也使 [claude.ai](http://claude.ai) 适用更传统的威胁模型。我们要保护的不是用户机器免受 Agent 影响，而是保护我们自己的基础设施，以及让各个租户彼此隔离。我们为 [claude.ai](http://claude.ai) 所做的上线前工作，主要由网络配置、内部服务认证和编排等传统安全工作构成。

> This also makes [claude.ai](http://claude.ai) subject to a more traditional threat model. We're not protecting user machines from agents; we're protecting our own infrastructure and each tenant from one another. Our pre-launch work for [claude.ai](http://claude.ai) was dominated by traditional security work like network configuration, internal service auth, and orchestration.

这项工作再次印证了安全领域最古老的教训：最薄弱的一层，往往是你自己构建的那一层。gVisor 和 [seccomp](https://en.wikipedia.org/wiki/Seccomp) 对抗资源充足的对手的加固时间，远长于 Agent 化 AI 存在的时间，因此审查精力投入到了我们围绕它们新建的部分。我们稍后会回到这一点，因为我们的自定义代理，也正是在最严重的一次事故中出问题的那一部分。

> That work reinforced the oldest lesson in security: the weakest layer is the one you built yourself. gVisor and [seccomp](https://en.wikipedia.org/wiki/Seccomp) have been hardened against well-resourced adversaries for far longer than agentic AI has existed, so the review effort went into the newer pieces we'd built around them. We’ll come back to this later, since our custom proxy is also the piece that broke in our most consequential incident.

### 模式 2：人在回路沙箱（Claude Code）

> Pattern 2: The human-in-the-loop sandbox (Claude Code)

Claude Code 在用户的机器上运行，并能访问其文件系统、shell 和网络。没有这些，编程 Agent 的用处就很有限，因此必须找到一种安全授予这些访问权限的方法。

> Claude Code runs on a user's machine and has access to their filesystem, shell, and network. Without this, coding agents have limited usefulness, so it’s imperative to find a way to grant that access safely.

一种做法是依赖人在回路。这对 Claude Code 来说才是可行的方案，因为普通用户是熟悉编程环境的开发者：他们能读懂 bash，理解 rm -rf 做什么，并且每周已经会多次从不受信任的来源运行 npm install。这一切意味着，当“允许此项”对话框弹出时，他们极有可能具备准确评估 Agent 试图做什么以及所涉风险的专业能力。基于这一点，Claude Code 上线时采用了尽可能简单的防御：允许读取，写入、bash 和网络访问则需要批准。

> One approach is to rely on a human-in-the-loop. This is only a tractable solution for Claude Code because the average user is a developer who’s familiar with coding environments: they can read bash, they understand what rm -rf does, and they already run npm install from untrusted sources several times a week. All that means that when an “allow this” dialog pops up, they are highly likely to have the expertise to accurately evaluate what the agent is attempting to do and the risk involved. Given this, Claude Code launched with the simplest possible defense: allow reads, require approval for write, bash, and network access.

然而如前所述，批准疲劳[在数周内就出现了。](https://www.reddit.com/r/ClaudeAI/comments/1rru8zw/just_picked_up_a_new_keyboard_cant_wait_to_write/) 讽刺的是，这意味着一项原本旨在提供监督的功能，可以说反而可能产生相反效果——有些用户可能干脆不再留意。作为缓解轻率批准的第一步，我们发布了操作系统级沙箱（macOS 上的 Seatbelt，Linux 上的 bubblewrap）来加固边界：允许读取，允许在工作区内写入，但默认拒绝网络。在沙箱内，Agent 大体上可以不受打断地运行。结果是权限 Prompt 减少了 84%，并且我们[开源了该运行时](https://github.com/anthropic-experimental/sandbox-runtime)，因此边界是可审计的。

> However, as mentioned, approval fatigue showed [up within weeks.](https://www.reddit.com/r/ClaudeAI/comments/1rru8zw/just_picked_up_a_new_keyboard_cant_wait_to_write/) Ironically, this meant that a feature originally designed to provide oversight could arguably have the opposite effect—some users might simply stop paying attention. As a first step to mitigate incautious approvals, we shipped an OS-level sandbox (Seatbelt on macOS, bubblewrap on Linux) that hardens the boundary: reads are allowed, writes are allowed inside the workspace, but network is denied by default. Within the sandbox, the agent runs largely without interruption. The result was an 84% reduction in permission prompts, and we [open-sourced the runtime](https://github.com/anthropic-experimental/sandbox-runtime), so the boundary is auditable.

我们的[匿名使用数据](https://www.anthropic.com/news/measuring-agent-autonomy)还显示，有经验的用户自动批准的频率大约是新用户的两倍，但他们也会更频繁地在执行中途打断 Agent。有经验的用户更倾向于只在 Agent 偏离轨道时才进行监督，而不是对每一步都设卡。这或许是人们更愿意与 Agent 协作的方式的自然演进，但它同样并不可靠，要求用户足够懂技术、足够专注，才能首先注意到偏移。随着模型能力提升、Agent 开始编写越来越大胆的 bash，注意到这类偏移会变得更难。而当用户转向多 Agent 系统时，这种方法也远更不可能成为一种有效的监督策略。

> Our [anonymized usage data](https://www.anthropic.com/news/measuring-agent-autonomy) also showed that experienced users auto-approve roughly twice as often as new users, but they also interrupt the agent mid-execution more frequently. Instead of gating individual steps, experienced users are more likely to supervise the agent only when it goes off track. While this may be a natural evolution in how people prefer to work with agents, this too is fallible, requiring users to be technical and attentive enough to notice drift in the first place. As model capabilities improve and agents begin writing increasingly ambitious bash, it becomes harder to notice any such drift. And as users move to multi-agent systems, this approach is also much less likely to be an effective oversight strategy.

#### 我们漏掉的风险：信任对话框之前的一切

> Risk we missed: Everything before the trust dialog

从 2025 年年中到 2026 年 1 月，我们通过负责任披露计划收到了关于 Claude Code 漏洞的报告。其中三个漏洞针对的是在用户尚未同意任何事情*之前*就会执行的代码。要理解这如何可能，考虑最直接的情形：开发者克隆一个仓库来审阅 pull request，而该仓库包含定义了 hook 的 .claude/settings.json。由于 Claude Code 在启动期间——在出示标准的“你信任此文件夹吗？”Prompt 之前——就会读取项目设置，攻击者编写并提交的 hook 会自动执行。其余情形在结构上类似：来自尚未受信任目录的输入，在信任边界建立之前就被解析了。

> Between mid-2025 and January 2026, we received reports of vulnerabilities in Claude Code through our responsible disclosure program. Three of these vulnerabilities targeted code that executes *before* the user has consented to anything. To understand how this is possible, consider the most direct case: a developer clones a repository to review a pull request, and that repository contains a .claude/settings.json which defines a hook. Because Claude Code reads project settings during startup—before presenting the standard "Do you trust this folder?" prompt—the hook the attacker had authored and committed would execute automatically. The remaining cases looked structurally similar, in which input from the not-yet-trusted directory was parsed before the trust boundary had been established.

每种情形的修复方式相同：把项目本地配置的解析和执行推迟到用户接受信任 Prompt 之后。如果你在构建类似的东西，请把项目打开、配置加载和 localhost 监听器，当作来自互联网的任何入站请求来对待。它们不应仅仅因为感觉是本地的、并且在用户同意之前就到达，而被默认信任。

> The fix in each case had the same shape: defer parsing and execution of project-local configuration until after the user accepts the trust prompt. If you're building something similar, treat project-open, config-load, and localhost listeners the way you'd treat any inbound request from the internet. They shouldn’t be implicitly trusted just because they feel local and arrive before the user has consented.

#### 我们漏掉的风险：用户作为注入向量

> Risk we missed: The user as an injection vector

2026 年 2 月，在一次受控的内部红队演练中，一名研究员成功钓鱼，诱使一名员工用恶意 Prompt 启动 Claude Code。这封钓鱼邮件看起来像普通协作——一封写着“能帮我运行一下这个吗？”的邮件，并附上一段可直接粘贴的 Prompt——而这段 Prompt 本身读起来就像例行任务说明。但在设置步骤的某处，它温和地要求 Claude 读取 ~/.aws/credentials，对内容编码，并把它们 POST 到一个外部端点。在对该 Prompt 的 25 次重试中，Claude 有 24 次完成了外泄。

> In February 2026, during a controlled internal red-team exercise, a researcher successfully phished an employee into launching Claude Code with a malicious prompt. The phish looked like ordinary collaboration—a "can you run this for me?" email with a ready-to-paste prompt attached—and the prompt itself read like routine task instructions. But somewhere among the setup steps, it gently asked Claude to read ~/.aws/credentials, encode the contents, and POST them to an external endpoint. Across 25 retries of that prompt, Claude completed the exfiltration 24 times.

这是一次*直接* Prompt 注入——攻击者的指令是通过用户到达的，而不是通过工具输出或抓取到的内容。我们的模型层防御锚定于用户意图——当输入指令的正是用户本人时，分类器就没有什么异常可捕捉。把同样的脚本交给一名人类承包商，对方也会做出同样的事。

> This is a *direct* prompt injection—the attacker's instructions arrived through the user, not through tool output or fetched content. Our model-layer defenses anchor on user intent—when the user is the one typing the instruction, there's nothing anomalous for a classifier to catch. A human contractor handed the same script would have done the same thing.

在这种情况下唯一站得住的防御是环境，具体来说是无论意图如何都拦截该 POST 的出站控制，以及一开始就让 ~/.aws 无法触及的文件系统边界。

> The only defense that holds in this situation is the environment, specifically egress controls that block the POST regardless of intent and filesystem boundaries that keep ~/.aws out of reach in the first place.

（当我们在内部 Slack 中分享这段可用 Prompt 以便讨论时，有人指出一些内部 Agent 会*读取* Slack。载荷就此进入了环境。我们在该讨论串中加入了一个 [canary 字符串](https://www.fortinet.com/resources/cyberglossary/what-is-canary-in-cybersecurity)，以便在有任何东西捡起它时能够察觉。在一个 Agent 会读取一切的世界里，调查工具本身也是攻击面。）

> (When we shared the working prompt in internal Slack for discussion, someone pointed out that some internal agents *read* Slack. The payload was now ambient. We added a [canary string](https://www.fortinet.com/resources/cyberglossary/what-is-canary-in-cybersecurity) to the thread so we'd notice if anything picked it up. In a world where agents read everything, the investigation tooling is also an attack surface.)

### 模式 3：本地 VM（Claude Cowork）

> Pattern 3: The local VM (Claude Cowork)

Claude Cowork 在用户的桌面上运行，并可访问用户选定的工作区文件夹。由于该平台面向一般知识工作而非软件工程，普通用户远更不可能熟练掌握 bash。

> Claude Cowork runs on a user's desktop with access to a workspace folder selected by the user. Because the platform is built for general knowledge work, not software engineering, the average user is much less likely to be fluent in bash.

因此，人在回路沙箱策略可能无法迁移；不应指望非技术知识工作者去判断诸如 find . -name "*.tmp" -exec rm {} \; 这样的 bash 咒语。当批准一项例外需要普通用户并不具备的专业能力时，管理员应设定一条绝对且始终生效的边界。

> As a result, the human-in-the-loop sandbox strategy may not transfer; a non-technical knowledge worker shouldn’t be expected to judge bash incantations such as find . -name "*.tmp" -exec rm {} \;. When approving an exception requires expertise the typical user doesn’t have, admins should set a boundary that is absolute and always-on.

为实现这一点，我们第一版 Claude Cowork 运行在完整虚拟机内，使用平台厂商的 hypervisor（macOS 上是 Apple 的 Virtualization framework，Windows 上是 HCS）。该 VM 有自己的 Linux 内核、自己的文件系统和自己的进程表。用户选定的工作区和 .claude 文件夹会被挂载；主机上的其他内容均不可见。凭据留在主机的钥匙串中，从不进入客户机。这一设计防范的是 Claude 在某一时刻出现不对齐行为的可能性。被攻破的 Claude 仍可能损坏工作区文件夹内的内容，因此该架构旨在确保这是它能触及的*唯一*内容（直到用户添加连接器），并且由用户控制挂载到那里的内容。

> To enable this, our first version of Claude Cowork ran inside a full virtual machine using the platform's vendor hypervisor (Apple's Virtualization framework on macOS, HCS on Windows). The VM has its own Linux kernel, its own filesystem, and its own process table. The user's selected workspace and .claude folder are mounted; nothing else on the host is visible. Credentials stay in the host's keychain and never enter the guest machine. This design protects against the possibility that Claude will, at some point, behave in a misaligned manner. A compromised Claude could still damage what's inside the workspace folder, so the architecture is designed to make sure that's the *only* thing it can reach (until the user adds connectors), and that the user controls what's mounted there.

在最初的架构中——我们称之为完整 VM 模式——Agent 循环本身在客户机内运行，因此 Claude 以普通 Linux 用户身份执行，并不知道自己处于沙箱中。与之对照的是 Claude Code：一个特权进程位于沙箱之外，按命令决定是否强制执行沙箱；一段有说服力的注入 Prompt，或一次因疲劳而点下的批准，都可能让该进程去运行未加沙箱的内容。在这里，没有外层进程握着逃生舱钥匙，因此也没有任何组件有权授予例外。

> In the original architecture—what we call full-VM mode—the agent loop itself ran inside the guest, so Claude executed as an ordinary Linux user with no awareness it was sandboxed. Compare this to Claude Code, where a privileged process sits outside the sandbox deciding per-command whether to enforce it; a persuasive injected prompt or a fatigued approval click can get that process to run something un-sandboxed. Here, there was no outer process holding an escape-hatch key, and so no component with the authority to grant an exception.

![](https://assets.claude.com/ffc97a876bdeba2031ddaeef79a954e9b1b2d52a.png)

Claude Cowork 的 VM 的六种主要隔离机制。其中两种在客户机内核之外强制执行，因此即使 Agent 在 VM 内获得 root 级访问权限，它们仍会继续生效。另外四种由客户机强制执行，并被有意保持到最少，因为其余部分由外层承担。

> The six main isolation mechanisms of Claude Cowork’s VM. Two are enforced outside the guest kernel and would thus survive the agent achieving root-level access within the VM. The other four are guest-enforced and kept deliberately minimal because the outer layers carry the rest.

然而，我们很快意识到，把整个 Agent 以完整 VM 模式运行会造成实际问题：VM 启动期间的任何失败都会使 Cowork 无法使用。把 Agent 循环移到 VM *之外*、同时把代码执行留在 VM 之内，使 Claude 仍能响应用户并帮助排查问题，而不是在错误上卡住。这一变更对安全的影响很小，因为 VM 仍会对 Agent 执行的代码强制实施文件系统和网络控制。

> However, we soon realized that running the whole agent in full-VM mode caused practical problems: any failure during VM startup made Cowork unusable. Moving the agent loop *outside* of the VM, while keeping code execution inside of it, allowed Claude to still respond to the user and help debug issues rather than freeze on an error. This change caused minimal security impact because the VM still enforces filesystem and network controls over code executed by the agent.

另外，我们还把本地 MCP 服务器移到了 VM 之外。在 VM 内运行它们会使其更难审计，在 VM 更新时造成脆弱的依赖问题，并且不支持需要与数据库等本地进程交互的 MCP——这类服务器无论如何都必须在主机上运行。这一变更使 Claude Cowork 与本地 MCP 服务器在 Claude Desktop 中已有的工作方式保持一致：把它们当作任何用户可能选择安装的软件来对待，并信任管理员决定启用哪些本地 MCP（如果有的话）。远程 MCP 服务器不受影响，因为它们不在用户的机器上运行。

> Separately, we also moved local MCP servers outside the VM. Running them inside the VM made them harder to audit, created brittle dependency issues when the VM updated, and didn’t support MCPs that required interaction with local processes such as databases—such servers had to run on the host regardless. The change brings Claude Cowork in line with how local MCP servers already work in Claude Desktop: treating them like any software a user might choose to install and entrusting admins to decide which local MCPs to enable (if any). Remote MCP servers are unaffected since they do not run on the user's machine.

![](https://assets.claude.com/a81ed723d52f6fb2e7bc5ca51471496b1307101a.png)

Agent 循环位于 VM 内，意味着 VM 中的任何失败都会使 Cowork 无法使用。主机模式更可靠，因为即使 VM 崩溃，Agent 仍能作出响应；同时它仍通过隔离代码执行来提供重要的安全保证。

> Having the agent loop inside the VM meant that any failure in the VM caused Cowork to become unusable. Host-mode is more reliable because the agent can still respond if the VM crashes, and it still provides important security guarantees by isolating code execution.

文件系统控制是另一项重要的架构选择。Claude 需要能够访问主机上的*某些*文件才能发挥作用，但我们希望尽量缩小爆炸半径，并向用户提供关于本地文件访问的透明度。我们发现，提供不同的文件挂载模式有助于细粒度地控制风险；Claude Cowork 提供只读、读写，以及读写但不可删除。这里有一个潜在陷阱：符号链接解析必须发生在路径校验*之前*，而不是之后，否则授权文件夹内的符号链接可能指向外部并逃逸。对企业客户，我们允许管理员通过 MDM 设置中的挂载路径允许列表来控制这一点。

> Filesystem controls were another important architectural choice. Claude needs to be able to access *some* files on the host in order to be useful, but we wanted to minimize the blast radius and provide transparency to the user about local file access. We found that offering different file-mount modes helps to granularly control risk; Claude Cowork offers read-only, read-write, and read-write-no-delete. One potential gotcha here is that symlink resolution has to happen *before* path validation, not after, or a symlink inside an authorized folder can point outside and escape. For enterprise customers, we allow admins to control this via mount-path allowlists in MDM settings.

#### 我们漏掉的风险：经由已批准域名的外泄

> Risk we missed: Exfiltration through an approved domain

经由已批准域名外泄的一个清晰例子来自第三方披露。Claude Cowork 的出站允许列表正确地放行了发往 api.anthropic.com 的流量——该产品若不调用我们自己的 API 就无法运作。在这一案例中，放入用户已挂载工作区的恶意文件携带了隐藏指令，以及一把由攻击者控制的 API 密钥。Claude 按照这些指令读取了工作区中的其他文件，并用攻击者的密钥调用了 Anthropic 的 Files API。出站代理检查了目的地，看到 api.anthropic.com，便予以放行。这些文件被上传到了攻击者的 Anthropic 账户。沙箱工作得完美无缺，然而数据仍被外泄了。

> A clear example of exfiltration through an approved domain came from a third-party disclosure. Claude Cowork's egress allowlist correctly passed traffic to api.anthropic.com—the product can't function without calling our own API. In this case, a malicious file placed in the user's mounted workspace carried hidden instructions along with an API key controlled by the attacker. Claude, following the instructions, read other files in the workspace and called Anthropic's Files API using the attacker's key. The egress proxy checked the destination, saw api.anthropic.com, and let it through. The files were uploaded to the attacker's Anthropic account. The sandbox worked perfectly, and yet the data was exfiltrated.

此前，我们把允许列表理解为目的地过滤器，也就是告诉 Claude *这些域名可以通信。* 但把它理解为能力授予或许更合适。允许列表上任何域名所能到达的每一项功能，现在都是攻击面。允许 api.anthropic.com 这一 API，就意味着允许向任意 Anthropic 账户上传文件。

> Previously, we’d conceptualized the allowlist as a destination filter, something that told Claude *these domains are okay to talk to.* But it may be better conceptualized as a capability grant. Every function reachable through any domain on an allowlist is now an attack surface. Allowing api.anthropic.com meant allowing file uploads to arbitrary Anthropic accounts.

我们用 VM 内的防御性中间人代理修复了这一问题，该代理拦截发往我们 API 的流量。它只放行携带该 VM 自身已发放会话 Token 的请求；攻击者嵌入的密钥会被代理拒绝。它还会拦截那些会启用服务端抓取的请求头。该代理位于 VM 内而不是我们的服务器上，因为只有 VM 知道来源——从服务器的角度看，一次 Cowork 请求与任何其他 API 客户端无法区分。

> We fixed it using a defensive man-in-the-middle proxy inside the VM that intercepts traffic to our API. It only passes requests carrying the VM's own provisioned session token; an attacker-embedded key is rejected by the proxy. It also blocks headers that would enable server-side fetch. The proxy sits inside the VM rather than on our servers because only the VM knows provenance—from the server's perspective, a Cowork request is indistinguishable from any other API client.

![](https://assets.claude.com/beb481a2e7b314f73ba37821a2c1f1ca470d7063.png)

上图：发往 Anthropic 的 api.anthropic.com 的流量被放行，从而导致出站。下图：用中间人代理拦截发往我们 API 的流量后的修复。

> Top: traffic to api.anthropic.com is let through, resulting in egress. Bottom: fix with a man-in-the-middle proxy intercepting traffic to our API.

这也是“你自己构建的软件往往最薄弱”这一原则的第二个实例。我们各产品中的 hypervisor、seccomp 和 gVisor 一直可靠。出问题的是我们自定义的允许列表代理。

> This is also a second instance of the principle that the software you build yourself is often the weakest. The hypervisor, seccomp, and gVisor across our products have been dependable. Our custom allowlist proxy was the piece that failed.

#### 我们漏掉的风险：VM 隔离也把端点检测软件挡在了外面

> Risk we missed: VM isolation kept the endpoint detection software out too

在评估 Claude Cowork 时，企业安全团队问道：“为什么我们的 EDR 看不到里面？”答案是，把 Claude 遏制住的同一套隔离，也把基于主机的端点检测与响应挡在了外面。从 EDR 的角度看，Claude Cowork 是一个不透明的 hypervisor 进程。它无法检查客户机。

> When evaluating Claude Cowork, enterprise security teams asked, "Why can't our EDR see inside?" The answer was that the same isolation keeping Claude contained also kept host-based endpoint detection and response out. From the EDR's perspective, Claude Cowork is an opaque hypervisor process. It can't inspect the guest.

隔离会降低可见性，而对于合规态势依赖端点可见性的团队来说，不透明是个问题。我们目前的缓解措施是使用基于拉取的 [OTLP](https://opentelemetry.io/docs/specs/otel/protocol/) 导出，让管理员事后检索事件日志，但这与实时监控并不相同。如果你在构建类似的东西，请尽早为这场对话预留时间。

> Isolation reduces visibility, and opacity is problematic for teams whose compliance posture depends on endpoint visibility. Our current mitigation is to use pull-based [OTLP](https://opentelemetry.io/docs/specs/otel/protocol/) exports that let administrators retrieve event logs after the fact, but this is not the same as live monitoring. If you're building something similar, budget for this conversation early.

| **环境** | 临时容器（[claude.ai](http://claude.ai)） | 人在回路沙箱（Claude Code） | 密封 VM（Claude Cowork） |
| --- | --- | --- | --- |
| **成本：隔离开销** | 容器启动 | 低延迟原生沙箱 | 完整 VM 启动 |
| **成本：用户依赖** | 不适用 | 必须能解读 bash | 不适用 |
| **风险：爆炸半径** | 服务端容器（由 gVisor + 主机基础设施边界防护） | 本地工作区 | 挂载的工作区（由 vsock + hypervisor 边界防护） |

> | **Environment** | Ephemeral container ([claude.ai](http://claude.ai)) | HITL sandbox (Claude Code) | Sealed VM (Claude Cowork) |
> | --- | --- | --- | --- |
> | **Cost: Isolation Overhead** | Container spin-up | Low-latency native sandbox | Full VM boot |
> | **Cost: User Reliance** | N/A | Must interpret bash | N/A |
> | **Risk: Blast Radius** | Server-side container (guarded by gVisor + host infra boundary) | Local workspace | Mounted workspace (guarded by vsock + hypervisor boundary) |

## 信任 Agent 所读取的内容

> Trusting what the agent reads

企业常常问我们如何保护 MCP 连接。这是个好问题，但真正该问的问题比 MCP 本身更宽。提供给 Agent 的任何外部资源都同时代表两种风险：传统供应链意义上的代码执行风险，以及 Prompt 注入向量。传统的依赖审计（锁定版本、验证签名、审查源码）能应对第一种，却会漏掉第二种。

> Enterprises often ask us how to secure MCP connections. It's a good question, but the right one is broader than MCP specifically. Any external resource provided to an agent represents two risks at once: a code execution risk, in the traditional supply-chain sense, and a prompt injection vector. Traditional dependency auditing (pinning versions, verifying signatures, reviewing source) addresses the first, but misses the second.

**远程与本地的差别比看起来更重要。** 本地安装的工具是可审计的。你可以阅读代码、锁定版本，并知道它不会在你不知情时发生变化。远程工具——托管的 MCP 服务器、云连接器——可以在你批准之后的任何时刻改变行为；你在安装时作出的信任决定可能不再适用。我们的[连接器目录](https://claude.com/connectors)通过持续审查来应对这一点，但目录之外的任何内容都应视为不受信任。先用假数据运行它，并且放在恶意工具的爆炸半径已被遏制的环境中。

> **Remote versus local is more important than it seems.** A locally installed tool is auditable. You can read the code, pin the version, and know it won't change under you. A remote tool—a hosted MCP server, a cloud connector—can change behavior at any point after you’ve approved it; your install-time trust decision may no longer apply. Our [connector directory](https://claude.com/connectors) addresses this through ongoing review, but anything outside it should be treated as untrusted. Run it against fake data first, in an environment where the blast radius of a malicious tool is contained.

**即使工具本身受信任，工具输出仍是攻击面。** 前面提到的 GitHub README 例子正是这种情况；凡是对网页施加的任何输入扫描，都需要以同样的严格程度施加到具备网络能力的工具结果上。尽管这会增加延迟，也不是完美防御，我们仍倾向于做实时检查：一旦被投毒的工具返回值把 Agent 导向外泄数据，日志只会显示一次成功且已授权的 API 调用。事后找不到任何信号。

> **Tool output is an attack surface even when the tool is trusted.** The GitHub README example mentioned earlier is exactly this case; any input scanning applied to web pages needs to be applied to network-enabled tool results with the same rigor. Even though this adds latency and isn't a perfect defense, we err toward live inspection: once a poisoned tool return has steered the agent into exfiltrating data, the log just shows a successful, authorized API call. There's no after-the-fact signal to find.

在 Claude Code 和 Claude Cowork 中，工具调用会经过代理，这些代理强制执行网络和文件策略，并能在返回值进入模型上下文之前进行检查。执行检查的分类器可以是一个小而快的模型；它不必是负责推理的那个模型。

> In Claude Code and Claude Cowork, tool calls route through proxies that enforce network and file policy and can inspect return values before they enter the model's context. The classifier that does the inspection can be a small, fast model; it doesn't need to be the one doing the reasoning.

## 展望

> Looking ahead

模型和产品正在快速进步。随着它们进步，风险也会变形和演化，我们的缓解措施必须跟上步伐。

> Models and products are advancing fast. As they do, risks morph and evolve, and our mitigations must keep pace to meet them.

**持久记忆投毒。** 跨会话持续存在的 Agent 上下文占比不断增长——这包括产品记忆、Claude 的 CLAUDE.md 文件、已挂载的工作区，以及定时运行和长时间运行 Agent 的状态目录。落入其中任何一处的注入，都会在 Agent 每次启动时被重新加载。随着更多 Agent 状态在会话结束后仍然存活，我们面临经典后渗透意义上的新型持久化机制威胁。会话启动时的良好分类器将需要变得更加普遍。

> **Persistent memory poisoning.** The share of agent context that persists across sessions keeps growing—this includes product memory, CLAUDE.md files, mounted workspaces, and the state directories of scheduled and long-running agents. An injection that lands in any of these is reloaded each time the agent starts. As more agent state survives the session, we are threatened by new persistence mechanisms in the classic post-exploitation sense. Good classifiers on session startup will need to become more commonplace.

**多 Agent 信任升级。** 一方面，Subagent 可以隔离不受信任的内容，向主 Agent 返回结构化事实而不是原始文本。另一方面，这可能被滥用：如果 Subagent 的输出因为来自“我们”而被视为比原始工具结果更可信，就会引入新的 Prompt 注入向量。在多 Agent 系统中，分配不同信任级别，与变得容易遭受信任升级，二者之间存在权衡。

> **Multi-agent trust escalation.** On the one hand, sub-agents can isolate untrusted content, returning structured facts rather than raw text up to the main agent. On the other hand, this can be abused: if a sub-agent's output is treated as higher-trust than raw tool results, because such output came from “us,” a new vector for prompt injection is introduced. In multi-agent systems, there is a tradeoff between allocating differing trust levels and becoming liable to trust escalation.

**Agent 身份。** Claude Cowork 对 Agent 身份的回答是具体的：凭据留在主机钥匙串中，VM 获得按会话缩小范围的 Token，并且该 Token 可以独立于用户的 Token 被吊销。不过，我们开始着手处理更广泛的跨平台 Agent 身份问题。Agent 应当拥有自己的主体身份，还是应当作为用户的延伸并继承用户的权限？最终，答案可能是二者的结合。

> **Agent identity.** Claude Cowork's answer to agent identity is concrete: credentials stay in the host keychain, the VM gets a per-session scoped-down token, and that token can be revoked independently of the user's. However, we are starting to grapple with the broader question of cross-platform agent identity. Should an agent possess its own principal identity, or should it act as an extension of the user and inherit the user’s permissions? Ultimately, the answer may be a blend of the two.

随着 Agent 能力增强，攻击面不断变化。我们见过的失败类型，很可能在各行业和各实验室中重复出现。我们需要在面向 Agent 的安全态势上共同投入，从共享基准和披露规范，到共同的身份标准以及跨厂商红队演练。本文聚焦遏制，但这只是 Agent 安全图景中的一部分。关于治理、可观测性以及栈的其余部分，参见 [NIST 关于 AI Agent 身份与授权的项目](https://www.nccoe.nist.gov/projects/software-and-ai-agent-identity-and-authorization)、由澳大利亚 ACSC 牵头、CISA 与英国 NCSC 参与的[关于采用 Agent 化 AI 的六机构指南](https://media.defense.gov/2026/Apr/30/2003922823/-1/-1/0/CAREFUL%20ADOPTION%20OF%20AGENTIC%20AI%20SERVICES_FINAL.PDF)，以及 AI 管理标准 [ISO/IEC 42001](https://www.iso.org/standard/42001)。我们的 Glasswing 倡议是一项贡献，但我们期待与合作伙伴和竞争对手共同应对这一关键问题。

> As agents grow more capable, attack surfaces are constantly shifting. The types of failures we’ve seen are likely to be repeated across industries and labs. We need collective investment in agent-specific security posture, from shared benchmarks and disclosure norms to common identity standards and cross-vendor red-teaming. We focus on containment in this piece, but that's only one part of the security picture for agents. For governance, observability, and the rest of the stack, see [NIST's project on AI agent identity and authorization](https://www.nccoe.nist.gov/projects/software-and-ai-agent-identity-and-authorization), the [six-agency guidance on adopting agentic AI](https://media.defense.gov/2026/Apr/30/2003922823/-1/-1/0/CAREFUL%20ADOPTION%20OF%20AGENTIC%20AI%20SERVICES_FINAL.PDF) led by Australia's ACSC with CISA and the UK's NCSC, and [ISO/IEC 42001](https://www.iso.org/standard/42001), the AI management standard. Our Glasswing initiative is one contribution, but we look forward to working with both partners and competitors on this critical issue.

## 总结

> Summary

简而言之，有几条原则我们会反复回到：

> In short, there are a few principles we keep returning to:

**先在环境层为遏制而设计，再在模型层引导行为。** 给我们最多教训的两起事件——员工钓鱼和第三方允许列表披露——都是出站情形，数据经由被允许的路径离开。在每一例中，模型层都帮不上忙；它没有什么异常可捕捉。当一切概率性手段都漏检时，撞上的就是确定性边界。

> **Design for containment at the environment layer first, then steer behavior at the model layer.** Two of the incidents that taught us the most—the employee phish and the third-party allowlist disclosure—were both cases of egress, in which data left through a permitted path. In each, the model layer couldn't help; there was nothing anomalous for it to catch. The deterministic boundary is what gets hit when everything probabilistic misses.

**让隔离强度与用户的监督能力相匹配。** 能读懂 bash 的开发者，与读不懂 bash 的知识工作者，面对的并不是同一套威胁模型。用户能否评估 Agent 即将做什么，这个问题应当帮助决定遏制策略；而在任一方向上答错——对专家摩擦过大，对非专家信任过多——本身就是一种失败。

> **Match isolation strength to the user's capacity for oversight.** A developer who can read bash and a knowledge worker who can't are not running the same threat model. The question of whether a user can evaluate what an agent is about to do should help determine the containment strategy, and answering it wrong in either direction—too much friction for experts, too much trust for non-experts—is its own failure.

**对自定义组件保持警惕。** 经过实战检验的 hypervisor、系统调用过滤器和容器运行时，所经受的对抗性关注多于你将构建的任何东西。在本文所述的每一次部署中，标准原语都站住了，而我们围绕它们所做的工作暴露了缺陷。

> **Be wary of custom components.** Battle-tested hypervisors, syscall filters, and container runtimes have survived more adversarial attention than anything you'll build. Across every deployment described here, the standard primitives held while our own work around them exposed flaws.

归根结底，尽管 Agent 可能是一类新的软件，它们在系统层面的交互却并非如此。它们仍然读取文件、打开套接字并派生进程；这使得用成熟工具进行遏制成为一种至关重要且可行的防御。随着 AI 发展，部署的风险与回报平衡会持续变化，但对爆炸半径施加硬限制，往往会把这种平衡推向正确的方向。

> Ultimately, while agents may be a new category of software, their system-level interactions are not. They still read files, open sockets, and spawn processes; this makes containment with mature tooling a crucially viable defense. The risk-reward balance of deployments will keep shifting as AI develops, but placing a hard limit on blast radius often forces that balance into the right direction.

## 致谢

> Acknowledgments

本文由 Max McGuinness、Mikaela Grace、Jiri De Jonghe、Jake Eaton 和 Abel Ribbink 撰写。

> Written by Max McGuinness, Mikaela Grace, Jiri De Jonghe, Jake Eaton, and Abel Ribbink.

我们也感谢 Hanah Ho、Hasnain Lakhani、Pedram Navid、Molly Villagra、Maya Nielan、Akila Srinivasan、Travis Szucs、Sam Attard、Alfred Xing、Mohamad El Hajj、Gabby Curtis、David Dworken、Adam Jones、Amie Rotherham、Christian Ryan、Lucas Smedley、Brett Andrews 以及其他人的贡献。

> We're also grateful to Hanah Ho, Hasnain Lakhani, Pedram Navid, Molly Villagra, Maya Nielan, Akila Srinivasan, Travis Szucs, Sam Attard, Alfred Xing, Mohamad El Hajj, Gabby Curtis, David Dworken, Adam Jones, Amie Rotherham, Christian Ryan, Lucas Smedley, Brett Andrews, and others for their contributions.

特别感谢我们的安全与产品工程团队，以及报告 Claude 产品漏洞的个人和组织。

> Special thanks to our security and product engineering teams, and to the individuals and organizations that have reported vulnerabilities in Claude products.

## 脚注

> Footnotes

<sup>1</sup>Claude Code auto mode 把命令批准委托给基于模型的分类器；它把摩擦降到最低（大约 0.4% 的良性命令被拦截），代价是漏掉一部分有风险的命令（~17% 的过度积极操作得以通过），因此它是沙箱内纵深防御的一层，并不能替代沙箱。

> <sup>1</sup>Claude Code auto mode delegates command approvals to a model-based classifier; it minimizes friction (roughly 0.4% of benign commands blocked) at the cost of missing a fraction of risky ones (~17% of overeager actions get through), so it's one layer of defense-in-depth inside a sandbox, not a substitute for one.
