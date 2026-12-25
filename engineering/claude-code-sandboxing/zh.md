# 超越权限 Prompt：让 Claude Code 更安全、更自主

Anthropic Engineering · 2025-10-20 · [英文原文](https://www.anthropic.com/research/claude-code-sandboxing) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

在 [Claude Code](https://www.claude.com/product/claude-code) 中，Claude 与你一起编写、测试和调试代码：浏览你的代码库、编辑多个文件，并运行命令来验证其工作。让 Claude 对你的代码库和文件拥有如此多的访问权限，可能带来风险，尤其是在 Prompt 注入的情况下。

为帮助应对这一问题，我们在 Claude Code 中推出了两项基于沙箱构建的新功能。这两项功能旨在为开发者提供更安全的工作环境，同时让 Claude 能够更自主地运行，并减少权限 Prompt。在我们的内部使用中，我们发现沙箱化能安全地将权限 Prompt 减少 84%。通过划定 Claude 可以自由工作的既定边界，它们提升了安全性和自主性。

## 在 Claude Code 上保障用户安全

Claude Code 采用基于权限的模型：默认情况下它是只读的，这意味着在进行修改或运行任何命令之前，它会请求权限。对此有一些例外：我们会自动允许 echo 或 cat 这类安全命令，但大多数操作仍需要明确批准。

不断点击“批准”会拖慢开发周期，并可能导致“批准疲劳”——用户可能不再仔细留意自己正在批准什么，进而使开发变得不那么安全。

为解决这一问题，我们为 Claude Code 推出了沙箱。

## 沙箱化：一种更安全、更自主的方法

沙箱化会创建预先定义的边界，让 Claude 可以在其中更自由地工作，而不必为每项操作请求权限。启用沙箱后，你会看到权限 Prompt 大幅减少，安全性也随之提升。

我们的沙箱化方法建立在操作系统级功能之上，以实现两项边界：

1. **文件系统隔离**，确保 Claude 只能访问或修改特定目录。这对于防止遭到 Prompt 注入的 Claude 修改敏感系统文件尤为重要。

2. **网络隔离**，确保 Claude 只能连接到已批准的服务器。这可以防止遭到 Prompt 注入的 Claude 泄露敏感信息或下载恶意软件。

值得注意的是，有效的沙箱化需要*同时*具备文件系统隔离和网络隔离。没有网络隔离，被攻破的 Agent 可能外泄 SSH 密钥等敏感文件；没有文件系统隔离，被攻破的 Agent 可以轻易逃出沙箱并获得网络访问。正是通过同时使用这两种技术，我们才能为 Claude Code 用户提供更安全、更快速的 Agent 体验。

### Claude Code 中的两项新沙箱功能

#### 沙箱化 bash 工具：无需权限 Prompt 即可安全执行 bash

我们正在推出[一种新的沙箱运行时](https://docs.claude.com/en/docs/claude-code/sandboxing)，目前作为研究预览以测试版形式提供。它让你可以精确指定 Agent 可以访问哪些目录和网络主机，而无需承担启动和管理容器的开销。这可用于沙箱化任意进程、Agent 和 MCP 服务器。它也作为[开源研究预览](https://github.com/anthropic-experimental/sandbox-runtime)提供。

在 Claude Code 中，我们使用这一运行时来沙箱化 bash 工具，从而让 Claude 在你设定的既定限制内运行命令。在安全的沙箱内部，Claude 可以更自主地运行，并在无需权限 Prompt 的情况下安全执行命令。如果 Claude 试图访问沙箱*之外*的内容，你会立即收到通知，并可以选择是否允许。

我们将其构建在操作系统级原语之上，例如 [Linux bubblewrap](https://github.com/containers/bubblewrap) 和 MacOS seatbelt，以便在操作系统层面强制执行这些限制。它们不仅覆盖 Claude Code 的直接交互，也覆盖由该命令派生的任何脚本、程序或子进程。如上所述，这个沙箱同时强制执行：

1. **文件系统隔离**，允许对当前工作目录进行读写访问，但阻止修改该目录之外的任何文件。

2. **网络隔离**，仅允许通过连接到沙箱外代理服务器的 Unix 域套接字访问互联网。该代理服务器会对进程可以连接的域名施加限制，并处理用户对新请求域名的确认。如果你希望进一步提高安全性，我们也支持自定义此代理，以对出站流量强制执行任意规则。

这两个组件都可配置：你可以轻松选择允许或禁止特定文件路径或域名。

![示意图：Claude Code 沙箱架构。用户通过 Claude Code 发起 bash 命令，命令在沙箱中执行；文件系统规则允许或拒绝写入，网络调用经域套接字和代理转发，并按允许、拒绝或向用户请求权限处理。](https://assets.claude.com/0d1c612947c798aef48e6ab4beb7e8544da9d41a.png)

*图 1*

Claude Code 的沙箱架构通过文件系统和网络控制隔离代码执行，自动允许安全操作、阻止恶意操作，并仅在需要时请求权限。

沙箱化确保即便 Prompt 注入成功，也会被完全隔离，无法影响用户的整体安全。这样一来，被攻破的 Claude Code 无法窃取你的 SSH 密钥，也无法向攻击者的服务器回连。

要开始使用此功能，请在 Claude Code 中运行 /sandbox，并查阅有关我们安全模型的[更多技术细节](https://docs.claude.com/en/docs/claude-code/sandboxing)。

为了让其他团队更容易构建更安全的 Agent，我们已将此功能[开源](https://github.com/anthropic-experimental/sandbox-runtime)。我们认为，其他人也应考虑为自己的 Agent 采用这项技术，以增强其 Agent 的安全态势。

#### Claude Code on the web：在云端安全运行 Claude Code

今天，我们还发布了 [Claude Code on the web](https://docs.claude.com/en/docs/claude-code/claude-code-on-the-web)，使用户能够在云端的隔离沙箱中运行 Claude Code。Claude Code on the web 会在隔离沙箱中执行每个 Claude Code 会话，并使其能够以安全可靠的方式完全访问其服务器。我们设计这个沙箱，是为了确保敏感凭据（例如 git 凭据或签名密钥）永远不会与 Claude Code 一起出现在沙箱内。这样一来，即使沙箱中运行的代码遭到攻破，用户也能免受进一步伤害。

Claude Code on the web 使用自定义代理服务，透明地处理所有 git 交互。在沙箱内部，git 客户端使用专门构建的限定范围凭据向该服务进行身份验证。代理会验证此凭据以及 git 交互的内容（例如确保它只推送到已配置的分支），然后在将请求发送到 GitHub 之前附加正确的认证 Token。

![示意图：Claude Code on the web 通过自定义 Git 代理处理 git 交互。沙箱内的 Claude Code 使用 JWT 认证执行 git commit 与 git push；代理验证 JWT、推送分支名和仓库目标后，再将请求发送到 GitHub.com。](https://assets.claude.com/e8f66bcf73d9d23cae67e67776b2d31373c13050.png)

*图 2*

Claude Code 的 Git 集成会将命令路由到一个安全代理，该代理会验证认证 Token、分支名称和仓库目标——从而允许安全的版本控制工作流，同时防止未经授权的推送。

## 开始使用

我们新推出的沙箱化 bash 工具和 Claude Code on the web，为使用 Claude 进行工程工作的开发者在安全性和生产力方面都带来了显著提升。

要开始使用这些工具：

1. 在 Claude 中运行 `/sandbox`，并查阅[我们的文档](https://docs.claude.com/en/docs/claude-code/sandboxing)，了解如何配置此沙箱。

2. 前往 [claude.com/code](http://claude.ai/code) 试用 Claude Code on the web。

或者，如果你正在构建自己的 Agent，请查看我们的[开源沙箱代码](https://github.com/anthropic-experimental/sandbox-runtime)，并考虑将其集成到你的工作中。我们期待看到你所构建的成果。

要进一步了解 Claude Code on the web，请查阅我们的[发布博文](https://www.anthropic.com/news/claude-code-on-the-web)。

## 致谢

本文由 David Dworken 和 Oliver Weller-Davies 撰写，Meaghan Choi、Catherine Wu、Molly Vorwerck、Alex Isken、Kier Bradwell 和 Kevin Garcia 亦有贡献。
