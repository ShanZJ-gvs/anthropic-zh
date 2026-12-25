# 超越权限 Prompt：让 Claude Code 更安全、更自主

> Beyond permission prompts: making Claude Code more secure and autonomous

Anthropic Engineering · 2025-10-20 · [英文原文](https://www.anthropic.com/research/claude-code-sandboxing) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

在 [Claude Code](https://www.claude.com/product/claude-code) 中，Claude 与你一起编写、测试和调试代码：浏览你的代码库、编辑多个文件，并运行命令来验证其工作。让 Claude 对你的代码库和文件拥有如此多的访问权限，可能带来风险，尤其是在 Prompt 注入的情况下。

> In [Claude Code](https://www.claude.com/product/claude-code), Claude writes, tests, and debugs code alongside you, navigating your codebase, editing multiple files, and running commands to verify its work. Giving Claude this much access to your codebase and files can introduce risks, especially in the case of prompt injection.

为帮助应对这一问题，我们在 Claude Code 中推出了两项基于沙箱构建的新功能。这两项功能旨在为开发者提供更安全的工作环境，同时让 Claude 能够更自主地运行，并减少权限 Prompt。在我们的内部使用中，我们发现沙箱化能安全地将权限 Prompt 减少 84%。通过划定 Claude 可以自由工作的既定边界，它们提升了安全性和自主性。

> To help address this, we’ve introduced two new features in Claude Code built on top of sandboxing, both of which are designed to provide a more secure place for developers to work, while also allowing Claude to run more autonomously and with fewer permission prompts. In our internal usage, we've found that sandboxing safely reduces permission prompts by 84%. By defining set boundaries within which Claude can work freely, they increase security and agency.

## 在 Claude Code 上保障用户安全

> Keeping users secure on Claude Code

Claude Code 采用基于权限的模型：默认情况下它是只读的，这意味着在进行修改或运行任何命令之前，它会请求权限。对此有一些例外：我们会自动允许 echo 或 cat 这类安全命令，但大多数操作仍需要明确批准。

> Claude Code runs on a permission-based model: by default, it's read-only, which means it asks for permission before making modifications or running any commands. There are some exceptions to this: we auto-allow safe commands like echo or cat, but most operations still need explicit approval.

不断点击“批准”会拖慢开发周期，并可能导致“批准疲劳”——用户可能不再仔细留意自己正在批准什么，进而使开发变得不那么安全。

> Constantly clicking "approve" slows down development cycles and can lead to ‘approval fatigue’, where users might not pay close attention to what they're approving, and in turn making development less safe.

为解决这一问题，我们为 Claude Code 推出了沙箱。

> To address this, we launched sandboxing for Claude Code.

## 沙箱化：一种更安全、更自主的方法

> Sandboxing: a safer and more autonomous approach

沙箱化会创建预先定义的边界，让 Claude 可以在其中更自由地工作，而不必为每项操作请求权限。启用沙箱后，你会看到权限 Prompt 大幅减少，安全性也随之提升。

> Sandboxing creates pre-defined boundaries within which Claude can work more freely, instead of asking for permission for each action. With sandboxing enabled, you get drastically fewer permission prompts and increased safety.

我们的沙箱化方法建立在操作系统级功能之上，以实现两项边界：

> Our approach to sandboxing is built on top of operating system-level features to enable two boundaries:

1. **文件系统隔离**，确保 Claude 只能访问或修改特定目录。这对于防止遭到 Prompt 注入的 Claude 修改敏感系统文件尤为重要。<br>**Filesystem isolation**, which ensures that Claude can only access or modify specific directories. This is particularly important in preventing a prompt-injected Claude from modifying sensitive system files.

2. **网络隔离**，确保 Claude 只能连接到已批准的服务器。这可以防止遭到 Prompt 注入的 Claude 泄露敏感信息或下载恶意软件。<br>**Network isolation**, which ensures that Claude can only connect to approved servers. This prevents a prompt-injected Claude from leaking sensitive information or downloading malware.

值得注意的是，有效的沙箱化需要*同时*具备文件系统隔离和网络隔离。没有网络隔离，被攻破的 Agent 可能外泄 SSH 密钥等敏感文件；没有文件系统隔离，被攻破的 Agent 可以轻易逃出沙箱并获得网络访问。正是通过同时使用这两种技术，我们才能为 Claude Code 用户提供更安全、更快速的 Agent 体验。

> It is worth noting that effective sandboxing requires *both* filesystem and network isolation. Without network isolation, a compromised agent could exfiltrate sensitive files like SSH keys; without filesystem isolation, a compromised agent could easily escape the sandbox and gain network access. It’s by using both techniques that we can provide a safer and faster agentic experience for Claude Code users.

### Claude Code 中的两项新沙箱功能

> Two new sandboxing features in Claude Code

#### 沙箱化 bash 工具：无需权限 Prompt 即可安全执行 bash

> Sandboxed bash tool: safe bash execution without permission prompts

我们正在推出[一种新的沙箱运行时](https://docs.claude.com/en/docs/claude-code/sandboxing)，目前作为研究预览以测试版形式提供。它让你可以精确指定 Agent 可以访问哪些目录和网络主机，而无需承担启动和管理容器的开销。这可用于沙箱化任意进程、Agent 和 MCP 服务器。它也作为[开源研究预览](https://github.com/anthropic-experimental/sandbox-runtime)提供。

> We're introducing [a new sandbox runtime](https://docs.claude.com/en/docs/claude-code/sandboxing), available in beta as a research preview, that lets you define exactly which directories and network hosts your agent can access, without the overhead of spinning up and managing a container. This can be used to sandbox arbitrary processes, agents and MCP servers. It is also available as [an open source research preview](https://github.com/anthropic-experimental/sandbox-runtime).

在 Claude Code 中，我们使用这一运行时来沙箱化 bash 工具，从而让 Claude 在你设定的既定限制内运行命令。在安全的沙箱内部，Claude 可以更自主地运行，并在无需权限 Prompt 的情况下安全执行命令。如果 Claude 试图访问沙箱*之外*的内容，你会立即收到通知，并可以选择是否允许。

> In Claude Code, we use this runtime to sandbox the bash tool, which allows Claude to run commands within the defined limits you set. Inside the safe sandbox, Claude can run more autonomously and safely execute commands without permission prompts. If Claude tries to access something *outside* of the sandbox, you'll be notified immediately, and can choose whether or not to allow it.

我们将其构建在操作系统级原语之上，例如 [Linux bubblewrap](https://github.com/containers/bubblewrap) 和 MacOS seatbelt，以便在操作系统层面强制执行这些限制。它们不仅覆盖 Claude Code 的直接交互，也覆盖由该命令派生的任何脚本、程序或子进程。如上所述，这个沙箱同时强制执行：

> We’ve built this on top of OS level primitives such as [Linux bubblewrap](https://github.com/containers/bubblewrap) and MacOS seatbelt to enforce these restrictions at the OS level. They cover not just Claude Code's direct interactions, but also any scripts, programs, or subprocesses that are spawned by the command. As described above, this sandbox enforces both:

1. **文件系统隔离**，允许对当前工作目录进行读写访问，但阻止修改该目录之外的任何文件。<br>**Filesystem isolation,** by allowing read and write access to the current working directory, but blocking the modification of any files outside of it.

2. **网络隔离**，仅允许通过连接到沙箱外代理服务器的 Unix 域套接字访问互联网。该代理服务器会对进程可以连接的域名施加限制，并处理用户对新请求域名的确认。如果你希望进一步提高安全性，我们也支持自定义此代理，以对出站流量强制执行任意规则。<br>**Network isolation,** by only allowing internet access through a unix domain socket connected to a proxy server running outside the sandbox. This proxy server enforces restrictions on the domains that a process can connect to, and handles user confirmation for newly requested domains. And if you’d like further-increased security, we also support customizing this proxy to enforce arbitrary rules on outgoing traffic.

这两个组件都可配置：你可以轻松选择允许或禁止特定文件路径或域名。

> Both components are configurable: you can easily choose to allow or disallow specific file paths or domains.

![示意图：Claude Code 沙箱架构。用户通过 Claude Code 发起 bash 命令，命令在沙箱中执行；文件系统规则允许或拒绝写入，网络调用经域套接字和代理转发，并按允许、拒绝或向用户请求权限处理。](https://assets.claude.com/0d1c612947c798aef48e6ab4beb7e8544da9d41a.png)

*图 1*

> Figure 1

Claude Code 的沙箱架构通过文件系统和网络控制隔离代码执行，自动允许安全操作、阻止恶意操作，并仅在需要时请求权限。

> Claude Code's sandboxing architecture isolates code execution with filesystem and network controls, automatically allowing safe operations, blocking malicious ones, and asking permission only when needed.

沙箱化确保即便 Prompt 注入成功，也会被完全隔离，无法影响用户的整体安全。这样一来，被攻破的 Claude Code 无法窃取你的 SSH 密钥，也无法向攻击者的服务器回连。

> Sandboxing ensures that even a successful prompt injection is fully isolated, and cannot impact overall user security. This way, a compromised Claude Code can't steal your SSH keys, or phone home to an attacker's server.

要开始使用此功能，请在 Claude Code 中运行 /sandbox，并查阅有关我们安全模型的[更多技术细节](https://docs.claude.com/en/docs/claude-code/sandboxing)。

> To get started with this feature, run /sandbox in Claude Code and check out [more technical details](https://docs.claude.com/en/docs/claude-code/sandboxing) about our security model.

为了让其他团队更容易构建更安全的 Agent，我们已将此功能[开源](https://github.com/anthropic-experimental/sandbox-runtime)。我们认为，其他人也应考虑为自己的 Agent 采用这项技术，以增强其 Agent 的安全态势。

> To make it easier for other teams to build safer agents, we have [open sourced](https://github.com/anthropic-experimental/sandbox-runtime) this feature. We believe that others should consider adopting this technology for their own agents in order to enhance the security posture of their agents.

#### Claude Code on the web：在云端安全运行 Claude Code

> Claude Code on the web: running Claude Code securely in the cloud

今天，我们还发布了 [Claude Code on the web](https://docs.claude.com/en/docs/claude-code/claude-code-on-the-web)，使用户能够在云端的隔离沙箱中运行 Claude Code。Claude Code on the web 会在隔离沙箱中执行每个 Claude Code 会话，并使其能够以安全可靠的方式完全访问其服务器。我们设计这个沙箱，是为了确保敏感凭据（例如 git 凭据或签名密钥）永远不会与 Claude Code 一起出现在沙箱内。这样一来，即使沙箱中运行的代码遭到攻破，用户也能免受进一步伤害。

> Today, we're also releasing [Claude Code on the web](https://docs.claude.com/en/docs/claude-code/claude-code-on-the-web) enabling users to run Claude Code in an isolated sandbox in the cloud. Claude Code on the web executes each Claude Code session in an isolated sandbox where it has full access to its server in a safe and secure way. We've designed this sandbox to ensure that sensitive credentials (such as git credentials or signing keys) are never inside the sandbox with Claude Code. This way, even if the code running in the sandbox is compromised, the user is kept safe from further harm.

Claude Code on the web 使用自定义代理服务，透明地处理所有 git 交互。在沙箱内部，git 客户端使用专门构建的限定范围凭据向该服务进行身份验证。代理会验证此凭据以及 git 交互的内容（例如确保它只推送到已配置的分支），然后在将请求发送到 GitHub 之前附加正确的认证 Token。

> Claude Code on the web uses a custom proxy service that transparently handles all git interactions. Inside the sandbox, the git client authenticates to this service with a custom-built scoped credential. The proxy verifies this credential and the contents of the git interaction (e.g. ensuring it is only pushing to the configured branch), then attaches the right authentication token before sending the request to GitHub.

![示意图：Claude Code on the web 通过自定义 Git 代理处理 git 交互。沙箱内的 Claude Code 使用 JWT 认证执行 git commit 与 git push；代理验证 JWT、推送分支名和仓库目标后，再将请求发送到 GitHub.com。](https://assets.claude.com/e8f66bcf73d9d23cae67e67776b2d31373c13050.png)

*图 2*

> Figure 2

Claude Code 的 Git 集成会将命令路由到一个安全代理，该代理会验证认证 Token、分支名称和仓库目标——从而允许安全的版本控制工作流，同时防止未经授权的推送。

> Claude Code's Git integration routes commands through a secure proxy that validates authentication tokens, branch names, and repository destinations—allowing safe version control workflows while preventing unauthorized pushes.

## 开始使用

> Getting started

我们新推出的沙箱化 bash 工具和 Claude Code on the web，为使用 Claude 进行工程工作的开发者在安全性和生产力方面都带来了显著提升。

> Our new sandboxed bash tool and Claude Code on the web offer substantial improvements in both security and productivity for developers using Claude for their engineering work.

要开始使用这些工具：

> To get started with these tools:

1. 在 Claude 中运行 `/sandbox`，并查阅[我们的文档](https://docs.claude.com/en/docs/claude-code/sandboxing)，了解如何配置此沙箱。<br>Run `/sandbox` in Claude and check out [our docs](https://docs.claude.com/en/docs/claude-code/sandboxing) on how to configure this sandbox.

2. 前往 [claude.com/code](http://claude.ai/code) 试用 Claude Code on the web。<br>Go to [claude.com/code](http://claude.ai/code) to try out Claude Code on the web.

或者，如果你正在构建自己的 Agent，请查看我们的[开源沙箱代码](https://github.com/anthropic-experimental/sandbox-runtime)，并考虑将其集成到你的工作中。我们期待看到你所构建的成果。

> Or, if you're building your own agents, check out our [open-sourced sandboxing code](https://github.com/anthropic-experimental/sandbox-runtime), and consider integrating it into your work. We look forward to seeing what you build.

要进一步了解 Claude Code on the web，请查阅我们的[发布博文](https://www.anthropic.com/news/claude-code-on-the-web)。

> To learn more about Claude Code on the web, check out our [launch blog post](https://www.anthropic.com/news/claude-code-on-the-web).

## 致谢

> Acknowledgments

本文由 David Dworken 和 Oliver Weller-Davies 撰写，Meaghan Choi、Catherine Wu、Molly Vorwerck、Alex Isken、Kier Bradwell 和 Kevin Garcia 亦有贡献。

> Article written by David Dworken and Oliver Weller-Davies, with contributions from Meaghan Choi, Catherine Wu, Molly Vorwerck, Alex Isken, Kier Bradwell, and Kevin Garcia
