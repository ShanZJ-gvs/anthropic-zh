# 用 Agent Skills 让 Agent 胜任真实世界

> Equipping agents for the real world with Agent Skills

Anthropic Engineering · 2025-10-16 · [英文原文](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 更新

> Update

2025 年 12 月 18 日

> 2025-12-18

我们已将 Agent Skills 作为开放标准发布，使 Skill 能够跨平台移植。

> We've published Agent Skills as an open standard for cross-platform portability.

[查看更多](https://agentskills.io/)

> [View more](https://agentskills.io/)

---

随着模型能力提升，我们现在可以构建与完整计算环境交互的通用 Agent。[Claude Code](https://claude.com/product/claude-code) 就是一例：它能借助本地代码执行和文件系统，完成跨领域的复杂任务。但随着这些 Agent 变得更强大，我们需要更可组合、可扩展、可移植的方式，为它们配备领域专长。

> As model capabilities improve, we can now build general-purpose agents that interact with full-fledged computing environments. [Claude Code](https://claude.com/product/claude-code), for example, can accomplish complex tasks across domains using local code execution and filesystems. But as these agents become more powerful, we need more composable, scalable, and portable ways to equip them with domain-specific expertise.

这促使我们创建了 **[Agent Skills](https://www.anthropic.com/news/skills)**：由指令、脚本和资源组成的有序文件夹，Agent 可以发现并动态加载它们，从而在特定任务上表现得更好。Skill 通过把你的专业知识打包成可供 Claude 使用的可组合资源，来扩展 Claude 的能力，把通用 Agent 转变为契合你需求的专用 Agent。

> This led us to create **[Agent Skills](https://www.anthropic.com/news/skills)**: organized folders of instructions, scripts, and resources that agents can discover and load dynamically to perform better at specific tasks. Skills extend Claude’s capabilities by packaging your expertise into composable resources for Claude, transforming general-purpose agents into specialized agents that fit your needs.

为 Agent 构建一项 Skill，就像为新员工整理一份入职指南。任何人现在都可以通过沉淀并分享程序性知识，用可组合的能力来专业化自己的 Agent，而不必为每个用例构建彼此割裂、专门定制的 Agent。本文将说明 Skill 是什么、展示它们如何工作，并分享构建你自己的 Skill 的最佳实践。

> Building a skill for an agent is like putting together an onboarding guide for a new hire. Instead of building fragmented, custom-designed agents for each use case, anyone can now specialize their agents with composable capabilities by capturing and sharing their procedural knowledge. In this article, we explain what Skills are, show how they work, and share best practices for building your own.

![示意图：Agent、Skill 与虚拟机。左侧是 Agent 配置，包含核心系统 Prompt、已装备的 Skill（如 bigquery、docx、pdf、xlsx）以及 MCP 服务器；右侧是 Agent 虚拟机，包含 Bash、Python、Nodejs，以及文件系统中的 skills 目录。Skill 目录内容存放在 Agent 计算机的文件系统中。](https://assets.claude.com/d8fc1b7c5e60a82895f26bdd2ead5dc2f19fac50.jpg)

*图 1*

> Figure 1

一项 Skill 是一个目录，其中包含一个 SKILL.md 文件；该文件包含由指令、脚本和资源组成的有序内容，为 Agent 提供额外能力。

> A skill is a directory containing a SKILL.md file that contains organized folders of instructions, scripts, and resources that give agents additional capabilities.

## 一项 Skill 的构成

> The anatomy of a skill

为了看看 Skill 如何实际运作，我们来走一遍真实例子：支撑 [Claude 最近推出的文档编辑能力](https://www.anthropic.com/news/create-files)的其中一项 Skill。Claude 已经很了解如何理解 PDF，但直接操作它们的能力有限（例如填写表单）。这项 [PDF Skill](https://github.com/anthropics/skills/tree/main/document-skills/pdf) 让我们能够赋予 Claude 这些新能力。

> To see Skills in action, let’s walk through a real example: one of the skills that powers [Claude’s recently launched document editing abilities](https://www.anthropic.com/news/create-files). Claude already knows a lot about understanding PDFs, but is limited in its ability to manipulate them directly (e.g. to fill out a form). This [PDF skill](https://github.com/anthropics/skills/tree/main/document-skills/pdf) lets us give Claude these new abilities.

最简单的情况下，一项 Skill 是一个包含 `SKILL.md file` 的目录。该文件必须以 YAML frontmatter 开头，其中包含一些必需的元数据：`name` 和 `description`。启动时，Agent 会把每项已安装 Skill 的 `name` 和 `description` 预加载到其系统 Prompt 中。

> At its simplest, a skill is a directory that contains a `SKILL.md file`. This file must start with YAML frontmatter that contains some required metadata: `name` and `description`. At startup, the agent pre-loads the `name` and `description` of every installed skill into its system prompt.

这些元数据是*渐进披露*的**第一层**：它提供刚好足够的信息，让 Claude 知道何时应使用每项 Skill，而不必把全部内容加载进上下文。该文件的正文是细节的**第二层**。如果 Claude 认为这项 Skill 与当前任务相关，它会通过把完整的 `SKILL.md` 读入上下文来加载这项 Skill。

> This metadata is the **first level** of *progressive disclosure*: it provides just enough information for Claude to know when each skill should be used without loading all of it into context. The actual body of this file is the **second level** of detail. If Claude thinks the skill is relevant to the current task, it will load the skill by reading its full `SKILL.md` into context.

![示意图：一个简单的 SKILL.md 文件。pdf/SKILL.md 以 YAML Frontmatter 开头，包含 name 和 description，下方是 Markdown 正文，包括 Overview 与 Quick Start。](https://assets.claude.com/10eadeae20d054c871c511c1b8529ad6d04860da.jpg)

*图 2*

> Figure 2

一项 Skill 的 SKILL.md 文件必须以 YAML Frontmatter 开头，其中包含文件名和描述；这些内容会在启动时加载到其系统 Prompt 中。

> A SKILL.md file must begin with YAML Frontmatter that contains a file name and description, which is loaded into its system prompt at startup.

随着 Skill 变得更复杂，它们可能包含过多上下文，无法全部放进单个 `SKILL.md`，或者包含只在特定场景下才相关的上下文。在这些情况下，Skill 可以在 Skill 目录中捆绑额外文件，并从 `SKILL.md` 按名称引用它们。这些额外的链接文件是细节的**第三层**（以及更深层），Claude 可以选择仅在需要时再去浏览和发现。

> As skills grow in complexity, they may contain too much context to fit into a single `SKILL.md`, or context that’s relevant only in specific scenarios. In these cases, skills can bundle additional files within the skill directory and reference them by name from `SKILL.md`. These additional linked files are the **third level** (and beyond) of detail, which Claude can choose to navigate and discover only as needed.

在下面展示的 PDF Skill 中，`SKILL.md` 引用了另外两个文件（`reference.md` 和 `forms.md`），Skill 作者选择把它们与核心 `SKILL.md` 捆绑在一起。通过把填写表单的说明移到单独的文件（`forms.md`）中，Skill 作者能够让 Skill 的核心保持精简，并相信 Claude 只会在填写表单时阅读 `forms.md`。

> In the PDF skill shown below, the `SKILL.md` refers to two additional files (`reference.md` and `forms.md`) that the skill author chooses to bundle alongside the core `SKILL.md`. By moving the form-filling instructions to a separate file (`forms.md`), the skill author is able to keep the core of the skill lean, trusting that Claude will read `forms.md` only when filling out a form.

![示意图：如何把额外内容捆绑进 Skill。pdf/SKILL.md 通过链接引用 pdf/reference.md 和 pdf/forms.md。](https://assets.claude.com/af7cdbe16981bba4bb0c3747df15ab1ccf0c4dab.jpg)

*图 3*

> Figure 3

你可以把更多上下文（通过额外文件）纳入你的 Skill，随后由 Claude 根据系统 Prompt 触发。

> You can incorporate more context (via additional files) into your skill that can then be triggered by Claude based on the system prompt.

渐进披露是让 Agent Skills 既灵活又可扩展的核心设计原则。就像一本组织良好的手册，先有目录，再有具体章节，最后是详细附录，Skill 让 Claude 只在需要时加载信息：

> Progressive disclosure is the core design principle that makes Agent Skills flexible and scalable. Like a well-organized manual that starts with a table of contents, then specific chapters, and finally a detailed appendix, skills let Claude load information only as needed:

![表格：Skill 中上下文的渐进披露。第 1 层是 SKILL.md 的 YAML 元数据，始终加载，约 100 Token；第 2 层是 SKILL.md 的 Markdown 正文，在 Skill 触发时加载，少于 5k Token；第 3 层及以上是捆绑文件，由 Claude 按需加载，Token 数量不设上限。](https://assets.claude.com/bfd8dd295b841601ea21a352b6e7218e232f341c.jpg)

*图 4*

> Figure 4

Skill 按层级渐进披露上下文：元数据始终加载，正文在 Skill 触发时加载，捆绑文件由 Claude 按需加载。

> Progressive disclosure of context in Skills: metadata is always loaded, the body is loaded when the Skill triggers, and bundled files are loaded by Claude as needed.

具备文件系统和代码执行工具的 Agent，在处理某项具体任务时，不必把整项 Skill 全部读入其上下文窗口。这意味着，可以捆绑进一项 Skill 的上下文量实际上没有上限。

> Agents with a filesystem and code execution tools don’t need to read the entirety of a skill into their context window when working on a particular task. This means that the amount of context that can be bundled into a skill is effectively unbounded.

### Skill 与上下文窗口

> Skills and the context window

下图展示了当一项 Skill 被用户消息触发时，上下文窗口如何变化。

> The following diagram shows how the context window changes when a skill is triggered by a user’s message.

![示意图：Skill 与上下文窗口。系统 Prompt 附带各 Skill 的简短片段；用户请求填写 PDF 后，Claude 读取 pdf/SKILL.md，再按引用读取 forms.md。](https://assets.claude.com/828ab412ad0e017ea440071b8f2c9324765dcd9c.jpg)

*图 5*

> Figure 5

Skill 通过你的系统 Prompt 在上下文窗口中被触发。

> Skills are triggered in the context window via your system prompt.

图中所示的操作顺序如下：

> The sequence of operations shown:

1. 开始时，上下文窗口中有核心系统 Prompt、每项已安装 Skill 的元数据，以及用户的初始消息；<br>To start, the context window has the core system prompt and the metadata for each of the installed skills, along with the user’s initial message;

2. Claude 通过调用 Bash 工具读取 `pdf/SKILL.md` 的内容，从而触发 PDF Skill；<br>Claude triggers the PDF skill by invoking a Bash tool to read the contents of `pdf/SKILL.md`;

3. Claude 选择读取与该 Skill 捆绑的 `forms.md` 文件；<br>Claude chooses to read the `forms.md` file bundled with the skill;

4. 最后，Claude 在从 PDF Skill 加载了相关说明之后，继续处理用户的任务。<br>Finally, Claude proceeds with the user’s task now that it has loaded relevant instructions from the PDF skill.

### Skill 与代码执行

> Skills and code execution

Skill 还可以包含代码，供 Claude 自行决定作为工具来执行。

> Skills can also include code for Claude to execute as tools at its discretion.

大语言模型擅长许多任务，但某些操作更适合用传统代码执行。例如，通过 Token 生成来对列表排序，远比直接运行排序算法昂贵。除了效率问题，许多应用还需要只有代码才能提供的确定性可靠性。

> Large language models excel at many tasks, but certain operations are better suited for traditional code execution. For example, sorting a list via token generation is far more expensive than simply running a sorting algorithm. Beyond efficiency concerns, many applications require the deterministic reliability that only code can provide.

在我们的例子中，PDF Skill 包含一段预先写好的 Python 脚本，用于读取 PDF 并提取全部表单字段。Claude 可以运行这段脚本，而不必把脚本或 PDF 加载进上下文。并且因为代码是确定性的，这一工作流是一致且可重复的。

> In our example, the PDF skill includes a pre-written Python script that reads a PDF and extracts all form fields. Claude can run this script without loading either the script or the PDF into context. And because code is deterministic, this workflow is consistent and repeatable.

![示意图：捆绑可执行脚本。pdf/forms.md 指示在需要填写表单时运行 extract_fields.py；右侧是 pdf/extract_fields.py 的 Python 代码。](https://assets.claude.com/c1c869ca120319486777db6c42794243fc426c8f.jpg)

*图 6*

> Figure 6

Skill 还可以包含代码，供 Claude 根据任务性质自行决定作为工具来执行。

> Skills can also include code for Claude to execute as tools at its discretion based on the nature of the task.

## 开发与评测 Skill

> Developing and evaluating skills

以下是一些有助于开始编写和测试 Skill 的指引：

> Here are some helpful guidelines for getting started with authoring and testing skills:

- **从评测开始：** 让 Agent 运行有代表性的任务，观察它们在何处遇到困难或需要额外上下文，从而找出其能力中的具体缺口。然后逐步构建 Skill，以弥补这些不足。<br>**Start with evaluation:** Identify specific gaps in your agents’ capabilities by running them on representative tasks and observing where they struggle or require additional context. Then build skills incrementally to address these shortcomings.

- **为规模化而组织：** 当 `SKILL.md` 文件变得难以驾驭时，把它的内容拆到单独的文件中并加以引用。如果某些上下文互斥或很少一起使用，把路径分开可以减少 Token 用量。最后，代码既可以充当可执行工具，也可以充当文档。应当清楚 Claude 是应直接运行脚本，还是把它们作为参考读入上下文。<br>**Structure for scale:** When the `SKILL.md` file becomes unwieldy, split its content into separate files and reference them. If certain contexts are mutually exclusive or rarely used together, keeping the paths separate will reduce the token usage. Finally, code can serve as both executable tools and as documentation. It should be clear whether Claude should run scripts directly or read them into context as reference.

- **从 Claude 的视角思考：** 在真实场景中观察 Claude 如何使用你的 Skill，并根据观察迭代：留意意外的轨迹，或对某些上下文的过度依赖。特别注意 Skill 的 `name` 和 `description`。Claude 会在决定是否针对当前任务触发这项 Skill 时使用它们。<br>**Think from Claude’s perspective:** Monitor how Claude uses your skill in real scenarios and iterate based on observations: watch for unexpected trajectories or overreliance on certain contexts. Pay special attention to the `name` and `description` of your skill. Claude will use these when deciding whether to trigger the skill in response to its current task.

- **与 Claude 一起迭代：** 当你与 Claude 一起处理某项任务时，请 Claude 把它成功的做法和常见错误，沉淀为 Skill 中可复用的上下文和代码。如果它在使用某项 Skill 完成任务时偏离轨道，请它自我反思出了什么问题。这一过程会帮助你发现 Claude 实际需要哪些上下文，而不是试图事先预判。<br>**Iterate with Claude:** As you work on a task with Claude, ask Claude to capture its successful approaches and common mistakes into reusable context and code within a skill. If it goes off track when using a skill to complete a task, ask it to self-reflect on what went wrong. This process will help you discover what context Claude actually needs, instead of trying to anticipate it upfront.

### 使用 Skill 时的安全考虑

> Security considerations when using Skills

Skill 通过指令和代码为 Claude 提供新能力。这使它们很强大，但也意味着恶意 Skill 可能在其使用环境中引入漏洞，或指示 Claude 外泄数据并采取非预期行动。

> Skills provide Claude with new capabilities through instructions and code. While this makes them powerful, it also means that malicious skills may introduce vulnerabilities in the environment where they’re used or direct Claude to exfiltrate data and take unintended actions.

我们建议只从可信来源安装 Skill。从可信度较低的来源安装 Skill 时，使用前应彻底审计。首先阅读 Skill 中捆绑文件的内容，了解它做什么，并特别注意代码依赖以及图像或脚本等捆绑资源。同样，也要注意 Skill 中指示 Claude 连接可能不受信任的外部网络来源的指令或代码。

> We recommend installing skills only from trusted sources. When installing a skill from a less-trusted source, thoroughly audit it before use. Start by reading the contents of the files bundled in the skill to understand what it does, paying particular attention to code dependencies and bundled resources like images or scripts. Similarly, pay attention to instructions or code within the skill that instruct Claude to connect to potentially untrusted external network sources.

## Skill 的未来

> The future of Skills

Agent Skills 这项 Skill 规范目前已在 [Claude.ai](http://claude.ai)、Claude Code、Claude Agent SDK 和 Claude Developer Platform 上[获得支持](https://www.anthropic.com/news/skills)。

> Agent Skills are [supported today](https://www.anthropic.com/news/skills) across [Claude.ai](http://claude.ai), Claude Code, the Claude Agent SDK, and the Claude Developer Platform.

在接下来的几周里，我们将继续添加功能，以支持创建、编辑、发现、分享和使用 Skill 的完整生命周期。我们尤其期待 Skill 能帮助组织和个人与 Claude 分享他们的上下文和工作流。我们还将探索 Skill 如何通过教导 Agent 涉及外部工具和软件的更复杂工作流，来补充 [Model Context Protocol](https://modelcontextprotocol.io/)（MCP）服务器。

> In the coming weeks, we’ll continue to add features that support the full lifecycle of creating, editing, discovering, sharing, and using Skills. We’re especially excited about the opportunity for Skills to help organizations and individuals share their context and workflows with Claude. We’ll also explore how Skills can complement [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) servers by teaching agents more complex workflows that involve external tools and software.

展望更远的未来，我们希望让 Agent 能够自行创建、编辑和评测 Skill，使它们把自己的行为模式编码为可复用的能力。

> Looking further ahead, we hope to enable agents to create, edit, and evaluate Skills on their own, letting them codify their own patterns of behavior into reusable capabilities.

Skill 是一个简单的概念，格式也同样简单。这种简单性使组织、开发者和最终用户更容易构建定制 Agent，并赋予它们新能力。

> Skills are a simple concept with a correspondingly simple format. This simplicity makes it easier for organizations, developers, and end users to build customized agents and give them new capabilities.

我们很期待看到人们用 Skill 构建出什么。今天就可以查阅我们的 Skill [文档](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)和 [cookbook](https://github.com/anthropics/claude-cookbooks/tree/main/skills) 开始上手。

> We’re excited to see what people build with Skills. Get started today by checking out our Skills [docs](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) and [cookbook](https://github.com/anthropics/claude-cookbooks/tree/main/skills).

## 致谢

> Acknowledgments

本文由 Barry Zhang、Keith Lazuka 和 Mahesh Murag 撰写，他们都非常喜欢文件夹。特别感谢 Anthropic 许多支持、推动并构建了 Skill 的其他同事。

> Written by Barry Zhang, Keith Lazuka, and Mahesh Murag, who all really like folders. Special thanks to the many others across Anthropic who championed, supported, and built Skills.
