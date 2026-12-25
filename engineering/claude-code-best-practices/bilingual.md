# Claude Code：Agent 式编程的最佳实践

> Claude Code: Best practices for agentic coding

Anthropic Engineering · 2025-04-18 · [英文原文](https://www.anthropic.com/research/claude-code-best-practices) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### Claude Code 最佳实践已迁至文档

> Claude Code best practices has moved to docs

2026 年 1 月 26 日

> 2026-01-26

这篇博文已不再维护。如需最新的 Claude Code 最佳实践，请参阅[官方文档](https://code.claude.com/docs/en/best-practices)，该文档会随 Claude Code 的演进而持续更新。

> This blog post is no longer maintained. For the most current Claude Code best practices, please refer to the official documentation (https://code.claude.com/docs/en/best-practices), which is kept up to date as Claude Code evolves.

---

我们最近[发布了 Claude Code](https://www.anthropic.com/news/claude-3-7-sonnet)，这是一款用于 Agent 式编程的命令行工具。Claude Code 最初作为研究项目开发，为 Anthropic 的工程师和研究人员提供了一种更原生的方式，把 Claude 融入他们的编程工作流。

> We recently [released Claude Code](https://www.anthropic.com/news/claude-3-7-sonnet), a command line tool for agentic coding. Developed as a research project, Claude Code gives Anthropic engineers and researchers a more native way to integrate Claude into their coding workflows.

Claude Code 有意保持底层且不加限定，提供接近原始模型的访问能力，而不强制特定工作流。这种设计理念造就了一款灵活、可定制、可脚本化且安全的强力工具。尽管功能强大，这种灵活性也给刚接触 Agent 式编程工具的工程师带来了学习曲线——至少在他们形成自己的最佳实践之前是如此。

> Claude Code is intentionally low-level and unopinionated, providing close to raw model access without forcing specific workflows. This design philosophy creates a flexible, customizable, scriptable, and safe power tool. While powerful, this flexibility presents a learning curve for engineers new to agentic coding tools—at least until they develop their own best practices.

本文概述了一些已被证明行之有效的通用模式，既适用于 Anthropic 内部团队，也适用于在各类代码库、语言和环境中使用 Claude Code 的外部工程师。这份清单并非一成不变，也不普遍适用；请把这些建议当作起点。我们鼓励你动手试验，找到最适合自己的做法！

> This post outlines general patterns that have proven effective, both for Anthropic's internal teams and for external engineers using Claude Code across various codebases, languages, and environments. Nothing in this list is set in stone nor universally applicable; consider these suggestions as starting points. We encourage you to experiment and find what works best for you!

*想了解更详细的信息？我们在 [claude.ai/code](https://claude.ai/code) 上的完整文档涵盖了本文提到的全部功能，并提供更多示例、实现细节和高级技巧。*

> *Looking for more detailed information? Our comprehensive documentation at [claude.ai/code](https://claude.ai/code) covers all the features mentioned in this post and provides additional examples, implementation details, and advanced techniques.*

## 1. 定制你的设置

> 1. Customize your setup

Claude Code 是一款 Agent 式编程助手，会自动把上下文拉入 Prompt。收集这些上下文会消耗时间和 Token，但你可以通过调整环境来优化这一过程。

> Claude Code is an agentic coding assistant that automatically pulls context into prompts. This context gathering consumes time and tokens, but you can optimize it through environment tuning.

### a. 创建 `CLAUDE.md` 文件

> a. Create `CLAUDE.md` files

`CLAUDE.md` 是一个特殊文件，Claude 会在开始对话时自动把它拉入上下文。因此，它很适合用来记录：

> `CLAUDE.md` is a special file that Claude automatically pulls into context when starting a conversation. This makes it an ideal place for documenting:

- 常用 bash 命令<br>Common bash commands

- 核心文件和工具函数<br>Core files and utility functions

- 代码风格指南<br>Code style guidelines

- 测试说明<br>Testing instructions

- 仓库礼仪（例如分支命名、merge 与 rebase 等）<br>Repository etiquette (e.g., branch naming, merge vs. rebase, etc.)

- 开发环境设置（例如 pyenv 的使用、哪些编译器可用）<br>Developer environment setup (e.g., pyenv use, which compilers work)

- 该项目特有的任何异常行为或警告<br>Any unexpected behaviors or warnings particular to the project

- 其他你希望 Claude 记住的信息<br>Other information you want Claude to remember

`CLAUDE.md` 文件没有必须遵循的格式。我们建议保持简洁、便于人类阅读。例如：

> There’s no required format for `CLAUDE.md` files. We recommend keeping them concise and human-readable. For example:

```
# Bash commands
- npm run build: Build the project
- npm run typecheck: Run the typechecker

# Code style
- Use ES modules (import/export) syntax, not CommonJS (require)
- Destructure imports when possible (eg. import { foo } from 'bar')

# Workflow
- Be sure to typecheck when you’re done making a series of code changes
- Prefer running single tests, and not the whole test suite, for performance
```

你可以把 `CLAUDE.md` 文件放在多个位置：

> You can place `CLAUDE.md` files in several locations:

- **仓库根目录**，或你运行 `claude` 的任意位置（最常见的用法）。将其命名为 `CLAUDE.md` 并纳入 git，以便跨会话以及与团队共享（推荐）；或者命名为 `CLAUDE.local.md` 并用 `.gitignore` 忽略它<br>**The root of your repo**, or wherever you run `claude` from (the most common usage). Name it `CLAUDE.md` and check it into git so that you can share it across sessions and with your team (recommended), or name it `CLAUDE.local.md` and `.gitignore` it

- **运行 `claude` 时所在目录的任意上级目录**。这对 monorepo 最有用：你可能从 `root/foo` 运行 `claude`，同时在 `root/CLAUDE.md` 和 `root/foo/CLAUDE.md` 都放有 `CLAUDE.md` 文件。这两份文件都会被自动拉入上下文<br>**Any parent of the directory** where you run `claude`. This is most useful for monorepos, where you might run `claude` from `root/foo`, and have `CLAUDE.md` files in both `root/CLAUDE.md` and `root/foo/CLAUDE.md`. Both of these will be pulled into context automatically

- **运行 `claude` 时所在目录的任意下级目录**。这与上一种情况相反；此时，当你处理下级目录中的文件时，Claude 会按需拉入这些 `CLAUDE.md` 文件<br>**Any child of the directory** where you run `claude`. This is the inverse of the above, and in this case, Claude will pull in `CLAUDE.md` files on demand when you work with files in child directories

- **你的主目录**（`~/.claude/CLAUDE.md`），它会作用于你所有的 *Claude* 会话<br>**Your home folder** (`~/.claude/CLAUDE.md`), which applies it to all your *claude* sessions

当你运行 `/init` 命令时，Claude 会自动为你生成一份 `CLAUDE.md`。

> When you run the `/init` command, Claude will automatically generate a `CLAUDE.md` for you.

### b. 调优你的 `CLAUDE.md` 文件

> b. Tune your `CLAUDE.md` files

你的 `CLAUDE.md` 文件会成为 Claude Prompt 的一部分，因此应当像任何经常使用的 Prompt 一样加以打磨。一个常见错误是不断加入大量内容，却不迭代检验其效果。花些时间试验，确定怎样才能让模型最好地遵循指令。

> Your `CLAUDE.md` files become part of Claude’s prompts, so they should be refined like any frequently used prompt. A common mistake is adding extensive content without iterating on its effectiveness. Take time to experiment and determine what produces the best instruction following from the model.

你可以手动向 `CLAUDE.md` 添加内容，也可以按下 `#` 键，给 Claude 一条它会自动写入相关 `CLAUDE.md` 的指令。许多工程师在编码时经常用 `#` 记录命令、文件和风格指南，再把 `CLAUDE.md` 的变更纳入提交，让团队成员也能受益。

> You can add content to your `CLAUDE.md` manually or press the `#` key to give Claude an instruction that it will automatically incorporate into the relevant `CLAUDE.md`. Many engineers use `#` frequently to document commands, files, and style guidelines while coding, then include `CLAUDE.md` changes in commits so team members benefit as well.

在 Anthropic，我们偶尔会把 `CLAUDE.md` 文件交给 [Prompt 改进器](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/prompt-improver)处理，并经常调整指令（例如用 “IMPORTANT” 或 “YOU MUST” 加强语气），以提高遵循程度。

> At Anthropic, we occasionally run `CLAUDE.md` files through the [prompt improver](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/prompt-improver) and often tune instructions (e.g. adding emphasis with "IMPORTANT" or "YOU MUST") to improve adherence.

![截图：Claude Code 权限规则列表，包含 npm 脚本以及 docs.anthropic.com 的 WebFetch 允许项。](https://assets.claude.com/6961243cc6409e41ba93895faded4f4bc1772366.png)

*图 1*

> Figure 1

Claude Code 的权限规则界面，列出已允许的 bash 命令和文档站点抓取规则。

> Claude Code permission rules listing allowed bash commands and a documentation fetch rule.

### c. 整理 Claude 的允许工具列表

> c. Curate Claude's list of allowed tools

默认情况下，Claude Code 会对任何可能修改系统的操作请求权限：写入文件、许多 bash 命令、MCP 工具等。我们有意让 Claude Code 采取这种偏保守的做法，以优先保障安全。你可以定制允许列表，放行你确知安全的额外工具，或放行那些虽可能不安全但容易撤销的工具（例如文件编辑、`git commit`）。

> By default, Claude Code requests permission for any action that might modify your system: file writes, many bash commands, MCP tools, etc. We designed Claude Code with this deliberately conservative approach to prioritize safety. You can customize the allowlist to permit additional tools that you know are safe, or to allow potentially unsafe tools that are easy to undo (e.g., file editing, `git commit`).

管理允许工具有四种方式：

> There are four ways to manage allowed tools:

- **在会话中收到提示时选择 “Always allow”**。<br>**Select "Always allow"** when prompted during a session.

- **启动 Claude Code 后使用 `/permissions` 命令**，从允许列表中添加或移除工具。例如，你可以添加 `Edit` 以始终允许文件编辑，添加 `Bash(git commit:*)` 以允许 git commit，或添加 `mcp__puppeteer__puppeteer_navigate` 以允许通过 Puppeteer MCP 服务器进行导航。<br>**Use the `/permissions` command** after starting Claude Code to add or remove tools from the allowlist. For example, you can add `Edit` to always allow file edits, `Bash(git commit:*)` to allow git commits, or `mcp__puppeteer__puppeteer_navigate` to allow navigating with the Puppeteer MCP server.

- **手动编辑**你的 `.claude/settings.json` 或 `~/.claude.json`（我们建议把前者纳入源代码管理，以便与团队共享）。<br>**Manually edit** your `.claude/settings.json` or `~/.claude.json` (we recommend checking the former into source control to share with your team).

- **使用 `--allowedTools` CLI 标志**，设置仅对当前会话生效的权限。<br>**Use the `--allowedTools` CLI flag** for session-specific permissions.

### d. 如果使用 GitHub，请安装 gh CLI

> d. If using GitHub, install the gh CLI

Claude 知道如何使用 `gh` CLI 与 GitHub 交互，以创建 issue、打开 pull request、阅读评论等。即使没有安装 `gh`，Claude 仍可使用 GitHub API 或 MCP 服务器（如果你已安装）。

> Claude knows how to use the `gh` CLI to interact with GitHub for creating issues, opening pull requests, reading comments, and more. Without `gh` installed, Claude can still use the GitHub API or MCP server (if you have it installed).

## 2. 给 Claude 更多工具

> 2. Give Claude more tools

Claude 可以访问你的 shell 环境，你可以像为自己准备那样，为它积累一套便利脚本和函数。它也可以通过 MCP 和 REST API 使用更复杂的工具。

> Claude has access to your shell environment, where you can build up sets of convenience scripts and functions for it just like you would for yourself. It can also leverage more complex tools through MCP and REST APIs.

### a. 让 Claude 使用 bash 工具

> a. Use Claude with bash tools

Claude Code 会继承你的 bash 环境，从而能够访问你的全部工具。虽然 Claude 了解 unix 工具和 `gh` 等常见实用程序，但如果没有说明，它不会知道你的自定义 bash 工具：

> Claude Code inherits your bash environment, giving it access to all your tools. While Claude knows common utilities like unix tools and `gh`, it won't know about your custom bash tools without instructions:

1. 告诉 Claude 工具名称，并给出用法示例<br>Tell Claude the tool name with usage examples

2. 让 Claude 运行 `--help` 以查看工具文档<br>Tell Claude to run `--help` to see tool documentation

3. 在 `CLAUDE.md` 中记录常用工具<br>Document frequently used tools in `CLAUDE.md`

### b. 让 Claude 使用 MCP

> b. Use Claude with MCP

Claude Code 既可作为 MCP 服务器，也可作为客户端。作为客户端时，它可以通过三种方式连接任意数量的 MCP 服务器，以访问它们的工具：

> Claude Code functions as both an MCP server and client. As a client, it can connect to any number of MCP servers to access their tools in three ways:

- **写在项目配置中**（在该目录运行 Claude Code 时可用）<br>**In project config** (available when running Claude Code in that directory)

- **写在全局配置中**（在所有项目中可用）<br>**In global config** (available in all projects)

- **写在已纳入版本控制的 `.mcp.json` 文件中**（任何在你的代码库中工作的人都可用）。例如，你可以把 Puppeteer 和 Sentry 服务器加入 `.mcp.json`，这样每位在你仓库中工作的工程师都能开箱即用这些工具。<br>**In a checked-in `.mcp.json` file** (available to anyone working in your codebase). For example, you can add Puppeteer and Sentry servers to your `.mcp.json`, so that every engineer working on your repo can use these out of the box.

使用 MCP 时，用 `--mcp-debug` 标志启动 Claude 也有助于排查配置问题。

> When working with MCP, it can also be helpful to launch Claude with the `--mcp-debug` flag to help identify configuration issues.

### c. 使用自定义斜杠命令

> c. Use custom slash commands

对于重复性工作流——调试循环、日志分析等——可以把 Prompt 模板存成 Markdown 文件，放在 `.claude/commands` 文件夹中。当你输入 `/` 时，这些命令会出现在斜杠命令菜单里。你可以把这些命令纳入 git，供团队其他成员使用。

> For repeated workflows—debugging loops, log analysis, etc.—store prompt templates in Markdown files within the `.claude/commands` folder. These become available through the slash commands menu when you type `/`. You can check these commands into git to make them available for the rest of your team.

自定义斜杠命令可以包含特殊关键字 `$ARGUMENTS`，以便从命令调用中传入参数。

> Custom slash commands can include the special keyword `$ARGUMENTS` to pass parameters from command invocation.

例如，下面这条斜杠命令可以用来自动拉取并修复一个 GitHub issue：

> For example, here’s a slash command that you could use to automatically pull and fix a Github issue:

```
Please analyze and fix the GitHub issue: $ARGUMENTS.

Follow these steps:

1. Use `gh issue view` to get the issue details
2. Understand the problem described in the issue
3. Search the codebase for relevant files
4. Implement the necessary changes to fix the issue
5. Write and run tests to verify the fix
6. Ensure code passes linting and type checking
7. Create a descriptive commit message
8. Push and create a PR

Remember to use the GitHub CLI (`gh`) for all GitHub-related tasks.
```

把上述内容放入 `.claude/commands/fix-github-issue.md` 后，它会在 Claude Code 中作为 `/project:fix-github-issue` 命令可用。随后你可以用例如 `/project:fix-github-issue 1234`，让 Claude 修复 issue #1234。同样，你也可以把希望在所有会话中可用的个人命令添加到 `~/.claude/commands` 文件夹。

> Putting the above content into `.claude/commands/fix-github-issue.md` makes it available as the `/project:fix-github-issue` command in Claude Code. You could then for example use `/project:fix-github-issue 1234` to have Claude fix issue #1234. Similarly, you can add your own personal commands to the `~/.claude/commands` folder for commands you want available in all of your sessions.

## 3. 尝试常见工作流

> 3. Try common workflows

Claude Code 并不强加特定工作流，你可以按自己的方式灵活使用。在这种灵活性所允许的空间里，我们的用户社区已经形成了若干有效使用 Claude Code 的成功模式：

> Claude Code doesn’t impose a specific workflow, giving you the flexibility to use it how you want. Within the space this flexibility affords, several successful patterns for effectively using Claude Code have emerged across our community of users:

### a. 探索、规划、编码、提交

> a. Explore, plan, code, commit

这一通用工作流适合许多问题：

> This versatile workflow suits many problems:

1. **请 Claude 阅读相关文件、图片或 URL**，可以给出笼统指引（“阅读处理日志的那个文件”），也可以给出具体文件名（“阅读 logging.py”），但要明确告诉它暂时不要写任何代码。<br>**Ask Claude to read relevant files, images, or URLs**, providing either general pointers ("read the file that handles logging") or specific filenames ("read logging.py"), but explicitly tell it not to write any code just yet.

    2. 在工作流的这一步，你应当考虑充分使用 Subagent，尤其是面对复杂问题时。让 Claude 使用 Subagent 核实细节，或调查它可能有的特定问题，尤其是在对话或任务早期，往往能保留上下文可用性，而效率损失并不大。<br>This is the part of the workflow where you should consider strong use of subagents, especially for complex problems. Telling Claude to use subagents to verify details or investigate particular questions it might have, especially early on in a conversation or task, tends to preserve context availability without much downside in terms of lost efficiency.

3. **请 Claude 制定如何处理某个具体问题的计划**。我们建议使用 “think” 一词来触发扩展思考模式，让 Claude 获得额外计算时间，更充分地评估备选方案。这些特定短语在系统中直接对应逐级增加的思考预算：“think” < “think hard” < “think harder” < “ultrathink.” 每一级都会为 Claude 分配更多可用的思考预算。<br>**Ask Claude to make a plan for how to approach a specific problem**. We recommend using the word "think" to trigger extended thinking mode, which gives Claude additional computation time to evaluate alternatives more thoroughly. These specific phrases are mapped directly to increasing levels of thinking budget in the system: "think" < "think hard" < "think harder" < "ultrathink." Each level allocates progressively more thinking budget for Claude to use.

    4. 如果这一步的结果看起来合理，你可以让 Claude 把它的计划写成文档或 GitHub issue，这样如果实现（第 3 步）不符合你的预期，你还可以回到这里重新开始。<br>If the results of this step seem reasonable, you can have Claude create a document or a GitHub issue with its plan so that you can reset to this spot if the implementation (step 3) isn’t what you want.

5. **请 Claude 用代码实现它的方案**。这也适合请它在实现方案的各个部分时，明确核对其方案是否合理。<br>**Ask Claude to implement its solution in code**. This is also a good place to ask it to explicitly verify the reasonableness of its solution as it implements pieces of the solution.

6. **请 Claude 提交结果并创建 pull request**。如有必要，这时也适合让 Claude 更新 README 或 changelog，说明它刚刚做了什么。<br>**Ask Claude to commit the result and create a pull request**. If relevant, this is also a good time to have Claude update any READMEs or changelogs with an explanation of what it just did.

第 1–2 步至关重要——没有它们，Claude 往往会直接跳去写代码求解。有时这正是你想要的，但对于需要先深入思考的问题，先让 Claude 调研并规划，会显著提升表现。

> Steps #1-#2 are crucial—without them, Claude tends to jump straight to coding a solution. While sometimes that's what you want, asking Claude to research and plan first significantly improves performance for problems requiring deeper thinking upfront.

### b. 写测试、提交；编码、迭代、提交

> b. Write tests, commit; code, iterate, commit

对于容易用单元测试、集成测试或端到端测试验证的改动，这是 Anthropic 很喜欢的一种工作流。有了 Agent 式编程，测试驱动开发（TDD）会变得更加强大：

> This is an Anthropic-favorite workflow for changes that are easily verifiable with unit, integration, or end-to-end tests. Test-driven development (TDD) becomes even more powerful with agentic coding:

1. **请 Claude 根据预期的输入/输出对编写测试**。要明确说明你正在做测试驱动开发，这样它就会避免创建 mock 实现，即便代码库中尚不存在对应功能。<br>**Ask Claude to write tests based on expected input/output pairs**. Be explicit about the fact that you’re doing test-driven development so that it avoids creating mock implementations, even for functionality that doesn’t exist yet in the codebase.

2. **让 Claude 运行测试并确认它们失败**。在这一阶段明确告诉它不要写任何实现代码，通常会有帮助。<br>**Tell Claude to run the tests and confirm they fail**. Explicitly telling it not to write any implementation code at this stage is often helpful.

3. **当你对测试满意时，请 Claude 提交这些测试**。<br>**Ask Claude to commit the tests** when you’re satisfied with them.

4. **请 Claude 编写能通过测试的代码**，并指示它不要修改测试。告诉 Claude 一直做到所有测试通过。Claude 通常需要几轮迭代：写代码、运行测试、调整代码，再运行测试。<br>**Ask Claude to write code that passes the tests**, instructing it not to modify the tests. Tell Claude to keep going until all tests pass. It will usually take a few iterations for Claude to write code, run the tests, adjust the code, and run the tests again.

    5. 在这一阶段，请它用独立的 Subagent 核实实现没有过拟合到测试上，可能会有帮助<br>At this stage, it can help to ask it to verify with independent subagents that the implementation isn’t overfitting to the tests

6. **当你对改动满意后，请 Claude 提交代码**。<br>**Ask Claude to commit the code** once you’re satisfied with the changes.

当 Claude 有清晰的迭代目标时——视觉稿、测试用例或其他形式的输出——它的表现最好。通过提供测试这类预期输出，Claude 可以做出改动、评估结果，并逐步改进直到成功。

> Claude performs best when it has a clear target to iterate against—a visual mock, a test case, or another kind of output. By providing expected outputs like tests, Claude can make changes, evaluate results, and incrementally improve until it succeeds.

### c. 写代码、截图结果、迭代

> c. Write code, screenshot result, iterate

与测试工作流类似，你也可以给 Claude 提供视觉目标：

> Similar to the testing workflow, you can provide Claude with visual targets:

1. **给 Claude 一种截取浏览器屏幕的方式**（例如使用 [Puppeteer MCP 服务器](https://github.com/modelcontextprotocol/servers/tree/c19925b8f0f2815ad72b08d2368f0007c86eb8e6/src/puppeteer)、[iOS 模拟器 MCP 服务器](https://github.com/joshuayoes/ios-simulator-mcp)，或手动把截图复制/粘贴进 Claude）。<br>**Give Claude a way to take browser screenshots** (e.g., with the [Puppeteer MCP server](https://github.com/modelcontextprotocol/servers/tree/c19925b8f0f2815ad72b08d2368f0007c86eb8e6/src/puppeteer), an [iOS simulator MCP server](https://github.com/joshuayoes/ios-simulator-mcp), or manually copy / paste screenshots into Claude).

2. **给 Claude 一份视觉稿**，可以通过复制/粘贴或拖放图片，或把图片文件路径告诉 Claude。<br>**Give Claude a visual mock** by copying / pasting or drag-dropping an image, or giving Claude the image file path.

3. **请 Claude 用代码实现该设计**，对结果截图，并迭代直到结果与视觉稿一致。<br>**Ask Claude to implement the design** in code, take screenshots of the result, and iterate until its result matches the mock.

4. **当你满意时，请 Claude 提交**。<br>**Ask Claude to commit** when you're satisfied.

和人类一样，Claude 的输出往往会因迭代而显著改善。第一版也许不错，但经过 2–3 轮迭代后通常会好看得多。为获得最佳结果，请给 Claude 能够看到自身输出的工具。

> Like humans, Claude's outputs tend to improve significantly with iteration. While the first version might be good, after 2-3 iterations it will typically look much better. Give Claude the tools to see its outputs for best results.

![截图：Claude Code 研究预览界面，右下角显示 Bypass Permissions。](https://assets.claude.com/6ea59a36fe82c2b300bceaf3b880a4b4852c552d.png)

*图 2*

> Figure 2

Claude Code 处于绕过权限模式，输入框中正在询问如何记录错误。

> Claude Code in bypass-permissions mode, with a prompt asking how to log an error.

### d. 安全的 YOLO 模式

> d. Safe YOLO mode

你可以不监督 Claude，而是使用 `claude --dangerously-skip-permissions` 绕过全部权限检查，让 Claude 不受打断地工作直到完成。这对修复 lint 错误或生成样板代码等工作流效果很好。

> Instead of supervising Claude, you can use `claude --dangerously-skip-permissions` to bypass all permission checks and let Claude work uninterrupted until completion. This works well for workflows like fixing lint errors or generating boilerplate code.

让 Claude 运行任意命令是有风险的，可能导致数据丢失、系统损坏，甚至数据外泄（例如通过 Prompt 注入攻击）。为尽量降低这些风险，请在无法访问互联网的容器中使用 `--dangerously-skip-permissions`。你可以参照这份使用 Docker Dev Containers 的[参考实现](https://github.com/anthropics/claude-code/tree/main/.devcontainer)。

> Letting Claude run arbitrary commands is risky and can result in data loss, system corruption, or even data exfiltration (e.g., via prompt injection attacks). To minimize these risks, use `--dangerously-skip-permissions` in a container without internet access. You can follow this [reference implementation](https://github.com/anthropics/claude-code/tree/main/.devcontainer) using Docker Dev Containers.

### e. 代码库问答

> e. Codebase Q&A

在熟悉新代码库时，可以用 Claude Code 来学习和探索。你可以向 Claude 提出结对编程时会问另一位项目工程师的同类问题。Claude 能够以 Agent 方式搜索代码库，回答如下一般性问题：

> When onboarding to a new codebase, use Claude Code for learning and exploration.  You can ask Claude the same sorts of questions you would ask another engineer on the project when pair programming. Claude can agentically search the codebase to answer general questions like:

- 日志是如何工作的？<br>How does logging work?

- 我该如何新增一个 API 端点？<br>How do I make a new API endpoint?

- `foo.rs` 第 134 行的 `async move { ... }` 是做什么的？<br>What does `async move { ... }` do on line 134 of `foo.rs`?

- `CustomerOnboardingFlowImpl` 处理了哪些边界情况？<br>What edge cases does `CustomerOnboardingFlowImpl` handle?

- 为什么我们在第 333 行调用 `foo()` 而不是 `bar()`？<br>Why are we calling `foo()` instead of `bar()` on line 333?

- `baz.py` 第 334 行在 Java 中的等价写法是什么？<br>What’s the equivalent of line 334 of `baz.py` in Java?

在 Anthropic，以这种方式使用 Claude Code 已成为我们的核心入职工作流，显著缩短了上手时间，也减轻了其他工程师的负担。不需要特殊 Prompt！直接提问，Claude 就会探索代码并找出答案。

> At Anthropic, using Claude Code in this way has become our core onboarding workflow, significantly improving ramp-up time and reducing load on other engineers. No special prompting is required! Simply ask questions, and Claude will explore the code to find answers.

![截图：Claude Code 执行 commit，正在检查 git status、diff 和 log。](https://assets.claude.com/a08ea13c2359aac0eceacebf2e15f81e8e8ec8d2.png)

*图 3*

> Figure 3

Claude 根据 git status、diff 和 log 协助提交 README.md 的改动。

> Claude helping commit README.md changes after checking git status, diff, and log.

### f. 用 Claude 与 git 交互

> f. Use Claude to interact with git

Claude 能有效处理许多 git 操作。许多 Anthropic 工程师把我们 90% 以上的 *git* 交互交给 Claude：

> Claude can effectively handle many git operations. Many Anthropic engineers use Claude for 90%+ of our *git* interactions:

- **检索** ***git*** **历史**，回答诸如 “What changes made it into v1.2.3?”、“Who owns this particular feature?” 或 “Why was this API designed this way?” 这类问题。明确提示 Claude 查阅 git 历史来回答这类查询，会有帮助。<br>**Searching** ***git*** **history** to answer questions like "What changes made it into v1.2.3?", "Who owns this particular feature?", or "Why was this API designed this way?" It helps to explicitly prompt Claude to look through git history to answer queries like these.

- **撰写提交说明**。Claude 会自动查看你的改动和近期历史，综合全部相关上下文来撰写说明<br>**Writing commit messages**. Claude will look at your changes and recent history automatically to compose a message taking all the relevant context into account

- **处理复杂的 git 操作**，例如还原文件、解决 rebase 冲突，以及比较和嫁接补丁<br>**Handling complex git operations** like reverting files, resolving rebase conflicts, and comparing and grafting patches

### g. 用 Claude 与 GitHub 交互

> g. Use Claude to interact with GitHub

Claude Code 可以处理许多 GitHub 交互：

> Claude Code can manage many GitHub interactions:

- **创建 pull request**：Claude 理解缩写 “pr”，并会根据 diff 和周围上下文生成合适的提交说明。<br>**Creating pull requests**: Claude understands the shorthand "pr" and will generate appropriate commit messages based on the diff and surrounding context.

- **对简单的代码审查意见做一次性处理**：只需告诉它修复你 PR 上的评论（也可以给出更具体的指示），完成后推回该 PR 分支。<br>**Implementing one-shot resolutions** for simple code review comments: just tell it to fix comments on your PR (optionally, give it more specific instructions) and push back to the PR branch when it's done.

- **修复失败的构建**或 linter 警告<br>**Fixing failing builds** or linter warnings

- **分类并分流未关闭的 issue**，方法是让 Claude 遍历未关闭的 GitHub issue<br>**Categorizing and triaging open issues** by asking Claude to loop over open GitHub issues

这既免去了记忆 `gh` 命令行语法的需要，也把例行任务自动化了。

> This eliminates the need to remember `gh` command line syntax while automating routine tasks.

### h. 用 Claude 处理 Jupyter notebook

> h. Use Claude to work with Jupyter notebooks

Anthropic 的研究人员和数据科学家使用 Claude Code 读写 Jupyter notebook。Claude 能够解读输出，包括图片，从而提供一种快速探索和交互数据的方式。没有必须使用的 Prompt 或工作流，但我们推荐的一种工作流是：在 VS Code 中并排打开 Claude Code 和一个 `.ipynb` 文件。

> Researchers and data scientists at Anthropic use Claude Code to read and write Jupyter notebooks. Claude can interpret outputs, including images, providing a fast way to explore and interact with data. There are no required prompts or workflows, but a workflow we recommend is to have Claude Code and a `.ipynb` file open side-by-side in VS Code.

你也可以请 Claude 在把 Jupyter notebook 展示给同事之前，先做清理或美化。明确告诉它让 notebook 或其数据可视化变得 “aesthetically pleasing”，往往有助于提醒它：优化目标是人类的观看体验。

> You can also ask Claude to clean up or make aesthetic improvements to your Jupyter notebook before you show it to colleagues. Specifically telling it to make the notebook or its data visualizations “aesthetically pleasing” tends to help remind it that it’s optimizing for a human viewing experience.

## 4. 优化你的工作流

> 4. Optimize your workflow

以下建议适用于所有工作流：

> The suggestions below apply across all workflows:

### a. 指令要具体

> a. Be specific in your instructions

指令越具体，Claude Code 的成功率就越高，尤其是在首次尝试时。一开始就给出清晰方向，可以减少后续纠偏的需要。

> Claude Code’s success rate improves significantly with more specific instructions, especially on first attempts. Giving clear directions upfront reduces the need for course corrections later.

例如：

> For example:

| 较差 | 较好 |
| --- | --- |
| 为 foo.py 添加测试 | 为 foo.py 写一个新的测试用例，覆盖用户已登出的边界情况。避免使用 mock |
| 为什么 ExecutionFactory 的 api 这么奇怪？ | 查阅 ExecutionFactory 的 git 历史，并总结其 api 是如何形成的 |
| 添加一个日历小组件 | 查看首页上现有小组件是如何实现的，以理解其中的模式，尤其是代码与接口如何分离。HotDogWidget.php 是一个很好的起点。然后按照该模式实现一个新的日历小组件，让用户选择月份，并向前/向后翻页以选择年份。从零构建，不要使用代码库其余部分尚未使用的库。 |

> | Poor | Good |
> | --- | --- |
> | add tests for foo.py | write a new test case for foo.py, covering the edge case where the user is logged out. avoid mocks |
> | why does ExecutionFactory have such a weird api? | look through ExecutionFactory's git history and summarize how its api came to be |
> | add a calendar widget | look at how existing widgets are implemented on the home page to understand the patterns and specifically how code and interfaces are separated out. HotDogWidget.php is a good example to start with. then, follow the pattern to implement a new calendar widget that lets the user select a month and paginate forwards/backwards to pick a year. Build from scratch without libraries other than the ones already used in the rest of the codebase. |

Claude 可以推断意图，但它读不懂心思。具体明确会让结果更符合预期。

> Claude can infer intent, but it can't read minds. Specificity leads to better alignment with expectations.

![截图：Claude Code 输入框中显示已粘贴图片，并要求把图表柱状改为绿色。](https://assets.claude.com/75e1b57a0b696e7aafeca1ed5fa6ba7c601a5953.png)

*图 4*

> Figure 4

用户把截图粘贴进 Claude Code，并要求把图表柱状改成绿色。

> A pasted image in Claude Code with a request to update the chart bars to green.

### b. 给 Claude 图片

> b. Give Claude images

Claude 擅长通过多种方式处理图片和图表：

> Claude excels with images and diagrams through several methods:

- **粘贴截图**（小技巧：在 macOS 中按 *cmd+ctrl+shift+4* 截图到剪贴板，再按 *ctrl+v* 粘贴。注意这不是你在 mac 上通常用来粘贴的 cmd+v，并且远程环境下不可用。）<br>**Paste screenshots** (pro tip: hit *cmd+ctrl+shift+4* in macOS to screenshot to clipboard and *ctrl+v* to paste. Note that this is not cmd+v like you would usually use to paste on mac and does not work remotely.)

- **拖放**图片，直接放入 Prompt 输入框<br>**Drag and drop** images directly into the prompt input

- **提供图片的文件路径**<br>**Provide file paths** for images

这在把设计稿作为 UI 开发参照、以及用可视化图表做分析和调试时特别有用。即便你没有把视觉材料加入上下文，向 Claude 明确说明结果在视觉上是否吸引人有多重要，仍然会有帮助。

> This is particularly useful when working with design mocks as reference points for UI development, and visual charts for analysis and debugging. If you are not adding visuals to context, it can still be helpful to be clear with Claude about how important it is for the result to be visually appealing.

![截图：Claude Code 中输入 docker 后出现文件补全列表。](https://assets.claude.com/7372868757dd17b6f2d3fef98d499d7991d89800.png)

*图 5*

> Figure 5

在 Claude Code 中输入 docker 后，用 Tab 补全列出相关文件。

> Tab-completion in Claude Code listing files after typing docker.

### c. 点名你希望 Claude 查看或处理的文件

> c. Mention files you want Claude to look at or work on

使用 Tab 补全，快速引用仓库中任意位置的文件或文件夹，帮助 Claude 找到或更新正确的资源。

> Use tab-completion to quickly reference files or folders anywhere in your repository, helping Claude find or update the right resources.

![截图：Claude Code 打开 GitHub issue 427 并开始搜索相关代码。](https://assets.claude.com/e071de707f209bbaa7f16b593cc7ed0739875dae.png)

*图 6*

> Figure 6

Claude 获取 GitHub issue 链接，并开始检索代码库以构思修复方案。

> Claude fetching a GitHub issue URL and searching the codebase to brainstorm fixes.

### d. 给 Claude URL

> d. Give Claude URLs

在 Prompt 旁粘贴具体 URL，供 Claude 获取并阅读。为避免对同一域名（例如 docs.foo.com）反复出现权限提示，可用 `/permissions` 把域名加入允许列表。

> Paste specific URLs alongside your prompts for Claude to fetch and read. To avoid permission prompts for the same domains (e.g., docs.foo.com), use `/permissions` to add domains to your allowlist.

### e. 尽早并经常纠偏

> e. Course correct early and often

虽然自动接受模式（用 shift+tab 切换）能让 Claude 自主工作，但作为积极的协作者并引导 Claude 的做法，通常会得到更好的结果。一开始就把任务向 Claude 解释清楚，可以获得最佳结果；你也可以随时纠正 Claude。

> While auto-accept mode (shift+tab to toggle) lets Claude work autonomously, you'll typically get better results by being an active collaborator and guiding Claude's approach. You can get the best results by thoroughly explaining the task to Claude at the beginning, but you can also course correct Claude at any time.

以下四种工具有助于纠偏：

> These four tools help with course correction:

- **请 Claude 在编码前先做计划**。明确告诉它，在你确认计划看起来没问题之前不要编码。<br>**Ask Claude to make a plan** before coding. Explicitly tell it not to code until you’ve confirmed its plan looks good.

- **在任意阶段按 Escape 打断** Claude（思考、工具调用、文件编辑），同时保留上下文，以便你调整方向或补充指令。<br>**Press Escape to interrupt** Claude during any phase (thinking, tool calls, file edits), preserving context so you can redirect or expand instructions.

- **连按两次 Escape 回到历史记录**，编辑先前的 Prompt，并探索不同方向。你可以反复编辑 Prompt，直到得到想要的结果。<br>**Double-tap Escape to jump back in history**, edit a previous prompt, and explore a different direction. You can edit the prompt and repeat until you get the result you're looking for.

- **请 Claude 撤销更改**，这常常与第 2 项结合使用，以便改走另一条路径。<br>**Ask Claude to undo changes**, often in conjunction with option #2 to take a different approach.

尽管 Claude Code 偶尔能在第一次尝试就完美解决问题，使用这些纠偏工具通常能更快得到更好的方案。

> Though Claude Code occasionally solves problems perfectly on the first attempt, using these correction tools generally produces better solutions faster.

### f. 用 `/clear` 保持上下文聚焦

> f. Use `/clear` to keep context focused

在长时间会话中，Claude 的上下文窗口可能被无关对话、文件内容和命令填满。这会降低表现，有时还会分散 Claude 的注意力。在任务之间经常使用 `/clear` 命令，以重置上下文窗口。

> During long sessions, Claude's context window can fill with irrelevant conversation, file contents, and commands. This can reduce performance and sometimes distract Claude. Use the `/clear` command frequently between tasks to reset the context window.

### g. 对复杂工作流使用清单和草稿本

> g. Use checklists and scratchpads for complex workflows

对于包含多个步骤、或需要穷尽处理的大型任务——例如代码迁移、修复大量 lint 错误，或运行复杂构建脚本——可以让 Claude 把 Markdown 文件（甚至 GitHub issue！）当作清单和工作草稿本，从而提升表现：

> For large tasks with multiple steps or requiring exhaustive solutions—like code migrations, fixing numerous lint errors, or running complex build scripts—improve performance by having Claude use a Markdown file (or even a GitHub issue!) as a checklist and working scratchpad:

例如，要修复大量 lint 问题，你可以这样做：

> For example, to fix a large number of lint issues, you can do the following:

1. **让 Claude 运行 lint 命令**，并把全部报错（含文件名和行号）写入一份 Markdown 清单<br>**Tell Claude to run the lint command** and write all resulting errors (with filenames and line numbers) to a Markdown checklist

2. **指示 Claude 逐项处理每个问题**，修复并核实后再勾选，然后进入下一项<br>**Instruct Claude to address each issue one by one**, fixing and verifying before checking it off and moving to the next

### h. 把数据传入 Claude

> h. Pass data into Claude

向 Claude 提供数据有几种方法：

> Several methods exist for providing data to Claude:

- **复制粘贴**，直接放入你的 Prompt（最常见的做法）<br>**Copy and paste** directly into your prompt (most common approach)

- **通过管道传入 Claude Code**（例如 `cat foo.txt | claude`），这对日志、CSV 和大体量数据特别有用<br>**Pipe into Claude Code** (e.g., `cat foo.txt | claude`), particularly useful for logs, CSVs, and large data

- **让 Claude 拉取数据**，通过 bash 命令、MCP 工具或自定义斜杠命令<br>**Tell Claude to pull data** via bash commands, MCP tools, or custom slash commands

- **请 Claude 读取文件**或获取 URL（对图片同样适用）<br>**Ask Claude to read files** or fetch URLs (works for images too)

大多数会话会组合使用这些方法。例如，你可以先通过管道传入一份日志文件，再让 Claude 用工具拉取额外上下文来调试这些日志。

> Most sessions involve a combination of these approaches. For example, you can pipe in a log file, then tell Claude to use a tool to pull in additional context to debug the logs.

## 5. 用无头模式自动化你的基础设施

> 5. Use headless mode to automate your infra

Claude Code 包含[无头模式](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview#automate-ci-and-infra-workflows)，适用于 CI、pre-commit hook、构建脚本和自动化等非交互场景。使用带 Prompt 的 `-p` 标志启用无头模式，并用 `--output-format stream-json` 输出流式 JSON。

> Claude Code includes [headless mode](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview#automate-ci-and-infra-workflows) for non-interactive contexts like CI, pre-commit hooks, build scripts, and automation. Use the `-p` flag with a prompt to enable headless mode, and `--output-format stream-json` for streaming JSON output.

注意，无头模式不会在会话之间保持。你必须在每个会话中重新触发它。

> Note that headless mode does not persist between sessions. You have to trigger it each session.

### a. 用 Claude 做 issue 分流

> a. Use Claude for issue triage

无头模式可以驱动由 GitHub 事件触发的自动化，例如仓库中新建 issue 时。例如，公开的 [Claude Code 仓库](https://github.com/anthropics/claude-code/blob/main/.github/actions/claude-issue-triage-action/action.yml)会用 Claude 检查新进来的 issue，并分配合适的标签。

> Headless mode can power automations triggered by GitHub events, such as when a new issue is created in your repository. For example, the public [Claude Code repository](https://github.com/anthropics/claude-code/blob/main/.github/actions/claude-issue-triage-action/action.yml) uses Claude to inspect new issues as they come in and assign appropriate labels.

### b. 把 Claude 当作 linter

> b. Use Claude as a linter

Claude Code 可以提供超出传统 lint 工具检测范围的[主观代码审查](https://github.com/anthropics/claude-code-action/blob/main/action.yml)，识别诸如拼写错误、过时评论、误导性的函数名或变量名等问题。

> Claude Code can provide [subjective code reviews](https://github.com/anthropics/claude-code-action/blob/main/action.yml) beyond what traditional linting tools detect, identifying issues like typos, stale comments, misleading function or variable names, and more.

## 6. 用多 Claude 工作流提升效果

> 6. Uplevel with multi-Claude workflows

除了单独使用，一些最强大的用法是并行运行多个 Claude 实例：

> Beyond standalone usage, some of the most powerful applications involve running multiple Claude instances in parallel:

### a. 让一个 Claude 写代码；用另一个 Claude 来验证

> a. Have one Claude write code; use another Claude to verify

一种简单但有效的做法是：让一个 Claude 写代码，另一个负责审查或测试。与和多位工程师协作类似，有时拥有彼此独立的上下文是有益的：

> A simple but effective approach is to have one Claude write code while another reviews or tests it. Similar to working with multiple engineers, sometimes having separate context is beneficial:

1. 用 Claude 写代码<br>Use Claude to write code

2. 运行 `/clear`，或在另一个终端启动第二个 Claude<br>Run `/clear` or start a second Claude in another terminal

3. 让第二个 Claude 审查第一个 Claude 的工作<br>Have the second Claude review the first Claude's work

4. 再启动一个 Claude（或再次 `/clear`），同时阅读代码和审查反馈<br>Start another Claude (or `/clear` again) to read both the code and review feedback

5. 让这个 Claude 根据反馈修改代码<br>Have this Claude edit the code based on the feedback

你也可以对测试做类似的事：让一个 Claude 写测试，再让另一个 Claude 写代码使测试通过。你甚至可以给各个 Claude 实例分配独立的工作草稿本，并告诉它们该写哪一份、该读哪一份，从而让它们彼此通信。

> You can do something similar with tests: have one Claude write tests, then have another Claude write code to make the tests pass. You can even have your Claude instances communicate with each other by giving them separate working scratchpads and telling them which one to write to and which one to read from.

这种分工往往比让单个 Claude 包办一切得到更好的结果。

> This separation often yields better results than having a single Claude handle everything.

### b. 准备仓库的多份检出

> b. Have multiple checkouts of your repo

与其等待 Claude 完成每一步，Anthropic 的许多工程师会这样做：

> Rather than waiting for Claude to complete each step, something many engineers at Anthropic do is:

1. **创建 3–4 份 git 检出**，分别放在不同文件夹<br>**Create 3-4 git checkouts** in separate folders

2. **在各自的终端标签页中打开每个文件夹**<br>**Open each folder** in separate terminal tabs

3. **在每个文件夹中启动 Claude**，并分配不同任务<br>**Start Claude in each folder** with different tasks

4. **轮流查看**进度，并批准或拒绝权限请求<br>**Cycle through** to check progress and approve/deny permission requests

### c. 使用 git worktree

> c. Use git worktrees

这种方法在处理多项彼此独立的任务时尤其出色，是多份检出的更轻量替代方案。Git worktree 允许你把同一仓库的多个分支检出到不同目录。每个 worktree 都有自己的工作目录和隔离文件，同时共享同一份 Git 历史和 reflog。

> This approach shines for multiple independent tasks, offering a lighter-weight alternative to multiple checkouts. Git worktrees allow you to check out multiple branches from the same repository into separate directories. Each worktree has its own working directory with isolated files, while sharing the same Git history and reflog.

使用 git worktree，你可以在项目的不同部分同时运行多个 Claude 会话，每个会话专注于自己的独立任务。例如，你可以让一个 Claude 重构认证系统，同时让另一个构建完全无关的数据可视化组件。由于任务互不重叠，每个 Claude 都能全速工作，无需等待对方的改动，也不必处理合并冲突：

> Using git worktrees enables you to run multiple Claude sessions simultaneously on different parts of your project, each focused on its own independent task. For instance, you might have one Claude refactoring your authentication system while another builds a completely unrelated data visualization component. Since the tasks don't overlap, each Claude can work at full speed without waiting for the other's changes or dealing with merge conflicts:

1. **创建 worktree**：`git worktree add ../project-feature-a feature-a`<br>**Create worktrees**: `git worktree add ../project-feature-a feature-a`

2. **在每个 worktree 中启动 Claude**：`cd ../project-feature-a && claude`<br>**Launch Claude in each worktree**: `cd ../project-feature-a && claude`

3. **按需创建更多 worktree**（在新的终端标签页中重复步骤 1–2）<br>**Create additional worktrees** as needed (repeat steps 1-2 in new terminal tabs)

一些建议：

> Some tips:

- 使用一致的命名约定<br>Use consistent naming conventions

- 每个 worktree 保持一个终端标签页<br>Maintain one terminal tab per worktree

- 如果你在 Mac 上使用 iTerm2，请[设置通知](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview#notification-setup)，以便在 Claude 需要关注时收到提醒<br>If you’re using iTerm2 on Mac, [set up notifications](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview#notification-setup) for when Claude needs attention

- 为不同的 worktree 使用独立的 IDE 窗口<br>Use separate IDE windows for different worktrees

- 完成后清理：`git worktree remove ../project-feature-a`<br>Clean up when finished: `git worktree remove ../project-feature-a`

### d. 将无头模式与自定义 Harness 一起使用

> d. Use headless mode with a custom harness

`claude -p`（无头模式）能把 Claude Code 以编程方式接入更大的工作流，同时利用其内置工具和系统 Prompt。使用无头模式主要有两种模式：

> `claude -p` (headless mode) integrates Claude Code programmatically into larger workflows while leveraging its built-in tools and system prompt. There are two primary patterns for using headless mode:

1\. **扇出**用于处理大规模迁移或分析（例如分析数百份日志中的情感，或分析数千份 CSV）：

> 1\. **Fanning out** handles large migrations or analyses (e.g., analyzing sentiment in hundreds of logs or analyzing thousands of CSVs):

1. 让 Claude 写一个脚本生成任务列表。例如，生成一份需要从框架 A 迁移到框架 B 的 2k 个文件的列表。<br>Have Claude write a script to generate a task list. For example, generate a list of 2k files that need to be migrated from framework A to framework B.

2. 遍历任务，对每一项以编程方式调用 Claude，并给它一项任务以及一组可用工具。例如：`claude -p “migrate foo.py from React to Vue. When you are done, you MUST return the string OK if you succeeded, or FAIL if the task failed.” --allowedTools Edit Bash(git commit:*)`<br>Loop through tasks, calling Claude programmatically for each and giving it a task and a set of tools it can use. For example: `claude -p “migrate foo.py from React to Vue. When you are done, you MUST return the string OK if you succeeded, or FAIL if the task failed.” --allowedTools Edit Bash(git commit:*)`

3. 多次运行该脚本，并打磨你的 Prompt，以得到期望的最终结果。<br>Run the script several times and refine your prompt to get the desired outcome.

2\. **流水线化**把 Claude 接入现有的数据/处理流水线：

> 2\. **Pipelining** integrates Claude into existing data/processing pipelines:

1. 调用 `claude -p “<your prompt>” --json | your_command`，其中 `your_command` 是处理流水线的下一步<br>Call `claude -p “<your prompt>” --json | your_command`, where `your_command` is the next step of your processing pipeline

2. 就是这样！JSON 输出（可选）有助于提供结构，便于自动化处理。<br>That’s it! JSON output (optional) can help provide structure for easier automated processing.

对这两种用例，使用 `--verbose` 标志来调试 Claude 调用会有帮助。我们通常建议在生产环境关闭 verbose 模式，以获得更干净的输出。

> For both of these use cases, it can be helpful to use the `--verbose` flag for debugging the Claude invocation. We generally recommend turning verbose mode off in production for cleaner output.

你在使用 Claude Code 时有哪些技巧和最佳实践？标记 @AnthropicAI，让我们看看你在构建什么！

> What are your tips and best practices for working with Claude Code? Tag @AnthropicAI so we can see what you're building!

## 致谢

> Acknowledgments

本文由 Boris Cherny 撰写。这项工作借鉴了更广泛的 Claude Code 用户社区中的最佳实践，他们富有创意的做法和工作流持续激励着我们。也特别感谢 Daisy Hollman、Ashwin Bhat、Cat Wu、Sid Bidasaria、Cal Rueb、N.T.A.、Barry Zhang、Drew Hodun，以及许多其他 Anthropic 工程师，他们宝贵的洞见和 Claude Code 实践经验帮助塑造了这些建议。

> Written by Boris Cherny. This work draws upon best practices from across the broader Claude Code user community, whose creative approaches and workflows continue to inspire us. Special thanks also to Daisy Hollman, Ashwin Bhat, Cat Wu, Sid Bidasaria, Cal Rueb, N.T.A., Barry Zhang, Drew Hodun and many other Anthropic engineers whose valuable insights and practical experience with Claude Code helped shape these recommendations.
