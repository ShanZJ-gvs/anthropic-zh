# Claude Code：Agent 式编程的最佳实践

Anthropic Engineering · 2025-04-18 · [英文原文](https://www.anthropic.com/research/claude-code-best-practices) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

### Claude Code 最佳实践已迁至文档

2026 年 1 月 26 日

这篇博文已不再维护。如需最新的 Claude Code 最佳实践，请参阅[官方文档](https://code.claude.com/docs/en/best-practices)，该文档会随 Claude Code 的演进而持续更新。

---

我们最近[发布了 Claude Code](https://www.anthropic.com/news/claude-3-7-sonnet)，这是一款用于 Agent 式编程的命令行工具。Claude Code 最初作为研究项目开发，为 Anthropic 的工程师和研究人员提供了一种更原生的方式，把 Claude 融入他们的编程工作流。

Claude Code 有意保持底层且不加限定，提供接近原始模型的访问能力，而不强制特定工作流。这种设计理念造就了一款灵活、可定制、可脚本化且安全的强力工具。尽管功能强大，这种灵活性也给刚接触 Agent 式编程工具的工程师带来了学习曲线——至少在他们形成自己的最佳实践之前是如此。

本文概述了一些已被证明行之有效的通用模式，既适用于 Anthropic 内部团队，也适用于在各类代码库、语言和环境中使用 Claude Code 的外部工程师。这份清单并非一成不变，也不普遍适用；请把这些建议当作起点。我们鼓励你动手试验，找到最适合自己的做法！

*想了解更详细的信息？我们在 [claude.ai/code](https://claude.ai/code) 上的完整文档涵盖了本文提到的全部功能，并提供更多示例、实现细节和高级技巧。*

## 1. 定制你的设置

Claude Code 是一款 Agent 式编程助手，会自动把上下文拉入 Prompt。收集这些上下文会消耗时间和 Token，但你可以通过调整环境来优化这一过程。

### a. 创建 `CLAUDE.md` 文件

`CLAUDE.md` 是一个特殊文件，Claude 会在开始对话时自动把它拉入上下文。因此，它很适合用来记录：

- 常用 bash 命令

- 核心文件和工具函数

- 代码风格指南

- 测试说明

- 仓库礼仪（例如分支命名、merge 与 rebase 等）

- 开发环境设置（例如 pyenv 的使用、哪些编译器可用）

- 该项目特有的任何异常行为或警告

- 其他你希望 Claude 记住的信息

`CLAUDE.md` 文件没有必须遵循的格式。我们建议保持简洁、便于人类阅读。例如：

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

- **仓库根目录**，或你运行 `claude` 的任意位置（最常见的用法）。将其命名为 `CLAUDE.md` 并纳入 git，以便跨会话以及与团队共享（推荐）；或者命名为 `CLAUDE.local.md` 并用 `.gitignore` 忽略它

- **运行 `claude` 时所在目录的任意上级目录**。这对 monorepo 最有用：你可能从 `root/foo` 运行 `claude`，同时在 `root/CLAUDE.md` 和 `root/foo/CLAUDE.md` 都放有 `CLAUDE.md` 文件。这两份文件都会被自动拉入上下文

- **运行 `claude` 时所在目录的任意下级目录**。这与上一种情况相反；此时，当你处理下级目录中的文件时，Claude 会按需拉入这些 `CLAUDE.md` 文件

- **你的主目录**（`~/.claude/CLAUDE.md`），它会作用于你所有的 *Claude* 会话

当你运行 `/init` 命令时，Claude 会自动为你生成一份 `CLAUDE.md`。

### b. 调优你的 `CLAUDE.md` 文件

你的 `CLAUDE.md` 文件会成为 Claude Prompt 的一部分，因此应当像任何经常使用的 Prompt 一样加以打磨。一个常见错误是不断加入大量内容，却不迭代检验其效果。花些时间试验，确定怎样才能让模型最好地遵循指令。

你可以手动向 `CLAUDE.md` 添加内容，也可以按下 `#` 键，给 Claude 一条它会自动写入相关 `CLAUDE.md` 的指令。许多工程师在编码时经常用 `#` 记录命令、文件和风格指南，再把 `CLAUDE.md` 的变更纳入提交，让团队成员也能受益。

在 Anthropic，我们偶尔会把 `CLAUDE.md` 文件交给 [Prompt 改进器](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/prompt-improver)处理，并经常调整指令（例如用 “IMPORTANT” 或 “YOU MUST” 加强语气），以提高遵循程度。

![截图：Claude Code 权限规则列表，包含 npm 脚本以及 docs.anthropic.com 的 WebFetch 允许项。](https://assets.claude.com/6961243cc6409e41ba93895faded4f4bc1772366.png)

*图 1*

Claude Code 的权限规则界面，列出已允许的 bash 命令和文档站点抓取规则。

### c. 整理 Claude 的允许工具列表

默认情况下，Claude Code 会对任何可能修改系统的操作请求权限：写入文件、许多 bash 命令、MCP 工具等。我们有意让 Claude Code 采取这种偏保守的做法，以优先保障安全。你可以定制允许列表，放行你确知安全的额外工具，或放行那些虽可能不安全但容易撤销的工具（例如文件编辑、`git commit`）。

管理允许工具有四种方式：

- **在会话中收到提示时选择 “Always allow”**。

- **启动 Claude Code 后使用 `/permissions` 命令**，从允许列表中添加或移除工具。例如，你可以添加 `Edit` 以始终允许文件编辑，添加 `Bash(git commit:*)` 以允许 git commit，或添加 `mcp__puppeteer__puppeteer_navigate` 以允许通过 Puppeteer MCP 服务器进行导航。

- **手动编辑**你的 `.claude/settings.json` 或 `~/.claude.json`（我们建议把前者纳入源代码管理，以便与团队共享）。

- **使用 `--allowedTools` CLI 标志**，设置仅对当前会话生效的权限。

### d. 如果使用 GitHub，请安装 gh CLI

Claude 知道如何使用 `gh` CLI 与 GitHub 交互，以创建 issue、打开 pull request、阅读评论等。即使没有安装 `gh`，Claude 仍可使用 GitHub API 或 MCP 服务器（如果你已安装）。

## 2. 给 Claude 更多工具

Claude 可以访问你的 shell 环境，你可以像为自己准备那样，为它积累一套便利脚本和函数。它也可以通过 MCP 和 REST API 使用更复杂的工具。

### a. 让 Claude 使用 bash 工具

Claude Code 会继承你的 bash 环境，从而能够访问你的全部工具。虽然 Claude 了解 unix 工具和 `gh` 等常见实用程序，但如果没有说明，它不会知道你的自定义 bash 工具：

1. 告诉 Claude 工具名称，并给出用法示例

2. 让 Claude 运行 `--help` 以查看工具文档

3. 在 `CLAUDE.md` 中记录常用工具

### b. 让 Claude 使用 MCP

Claude Code 既可作为 MCP 服务器，也可作为客户端。作为客户端时，它可以通过三种方式连接任意数量的 MCP 服务器，以访问它们的工具：

- **写在项目配置中**（在该目录运行 Claude Code 时可用）

- **写在全局配置中**（在所有项目中可用）

- **写在已纳入版本控制的 `.mcp.json` 文件中**（任何在你的代码库中工作的人都可用）。例如，你可以把 Puppeteer 和 Sentry 服务器加入 `.mcp.json`，这样每位在你仓库中工作的工程师都能开箱即用这些工具。

使用 MCP 时，用 `--mcp-debug` 标志启动 Claude 也有助于排查配置问题。

### c. 使用自定义斜杠命令

对于重复性工作流——调试循环、日志分析等——可以把 Prompt 模板存成 Markdown 文件，放在 `.claude/commands` 文件夹中。当你输入 `/` 时，这些命令会出现在斜杠命令菜单里。你可以把这些命令纳入 git，供团队其他成员使用。

自定义斜杠命令可以包含特殊关键字 `$ARGUMENTS`，以便从命令调用中传入参数。

例如，下面这条斜杠命令可以用来自动拉取并修复一个 GitHub issue：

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

## 3. 尝试常见工作流

Claude Code 并不强加特定工作流，你可以按自己的方式灵活使用。在这种灵活性所允许的空间里，我们的用户社区已经形成了若干有效使用 Claude Code 的成功模式：

### a. 探索、规划、编码、提交

这一通用工作流适合许多问题：

1. **请 Claude 阅读相关文件、图片或 URL**，可以给出笼统指引（“阅读处理日志的那个文件”），也可以给出具体文件名（“阅读 logging.py”），但要明确告诉它暂时不要写任何代码。

    2. 在工作流的这一步，你应当考虑充分使用 Subagent，尤其是面对复杂问题时。让 Claude 使用 Subagent 核实细节，或调查它可能有的特定问题，尤其是在对话或任务早期，往往能保留上下文可用性，而效率损失并不大。

3. **请 Claude 制定如何处理某个具体问题的计划**。我们建议使用 “think” 一词来触发扩展思考模式，让 Claude 获得额外计算时间，更充分地评估备选方案。这些特定短语在系统中直接对应逐级增加的思考预算：“think” < “think hard” < “think harder” < “ultrathink.” 每一级都会为 Claude 分配更多可用的思考预算。

    4. 如果这一步的结果看起来合理，你可以让 Claude 把它的计划写成文档或 GitHub issue，这样如果实现（第 3 步）不符合你的预期，你还可以回到这里重新开始。

5. **请 Claude 用代码实现它的方案**。这也适合请它在实现方案的各个部分时，明确核对其方案是否合理。

6. **请 Claude 提交结果并创建 pull request**。如有必要，这时也适合让 Claude 更新 README 或 changelog，说明它刚刚做了什么。

第 1–2 步至关重要——没有它们，Claude 往往会直接跳去写代码求解。有时这正是你想要的，但对于需要先深入思考的问题，先让 Claude 调研并规划，会显著提升表现。

### b. 写测试、提交；编码、迭代、提交

对于容易用单元测试、集成测试或端到端测试验证的改动，这是 Anthropic 很喜欢的一种工作流。有了 Agent 式编程，测试驱动开发（TDD）会变得更加强大：

1. **请 Claude 根据预期的输入/输出对编写测试**。要明确说明你正在做测试驱动开发，这样它就会避免创建 mock 实现，即便代码库中尚不存在对应功能。

2. **让 Claude 运行测试并确认它们失败**。在这一阶段明确告诉它不要写任何实现代码，通常会有帮助。

3. **当你对测试满意时，请 Claude 提交这些测试**。

4. **请 Claude 编写能通过测试的代码**，并指示它不要修改测试。告诉 Claude 一直做到所有测试通过。Claude 通常需要几轮迭代：写代码、运行测试、调整代码，再运行测试。

    5. 在这一阶段，请它用独立的 Subagent 核实实现没有过拟合到测试上，可能会有帮助

6. **当你对改动满意后，请 Claude 提交代码**。

当 Claude 有清晰的迭代目标时——视觉稿、测试用例或其他形式的输出——它的表现最好。通过提供测试这类预期输出，Claude 可以做出改动、评估结果，并逐步改进直到成功。

### c. 写代码、截图结果、迭代

与测试工作流类似，你也可以给 Claude 提供视觉目标：

1. **给 Claude 一种截取浏览器屏幕的方式**（例如使用 [Puppeteer MCP 服务器](https://github.com/modelcontextprotocol/servers/tree/c19925b8f0f2815ad72b08d2368f0007c86eb8e6/src/puppeteer)、[iOS 模拟器 MCP 服务器](https://github.com/joshuayoes/ios-simulator-mcp)，或手动把截图复制/粘贴进 Claude）。

2. **给 Claude 一份视觉稿**，可以通过复制/粘贴或拖放图片，或把图片文件路径告诉 Claude。

3. **请 Claude 用代码实现该设计**，对结果截图，并迭代直到结果与视觉稿一致。

4. **当你满意时，请 Claude 提交**。

和人类一样，Claude 的输出往往会因迭代而显著改善。第一版也许不错，但经过 2–3 轮迭代后通常会好看得多。为获得最佳结果，请给 Claude 能够看到自身输出的工具。

![截图：Claude Code 研究预览界面，右下角显示 Bypass Permissions。](https://assets.claude.com/6ea59a36fe82c2b300bceaf3b880a4b4852c552d.png)

*图 2*

Claude Code 处于绕过权限模式，输入框中正在询问如何记录错误。

### d. 安全的 YOLO 模式

你可以不监督 Claude，而是使用 `claude --dangerously-skip-permissions` 绕过全部权限检查，让 Claude 不受打断地工作直到完成。这对修复 lint 错误或生成样板代码等工作流效果很好。

让 Claude 运行任意命令是有风险的，可能导致数据丢失、系统损坏，甚至数据外泄（例如通过 Prompt 注入攻击）。为尽量降低这些风险，请在无法访问互联网的容器中使用 `--dangerously-skip-permissions`。你可以参照这份使用 Docker Dev Containers 的[参考实现](https://github.com/anthropics/claude-code/tree/main/.devcontainer)。

### e. 代码库问答

在熟悉新代码库时，可以用 Claude Code 来学习和探索。你可以向 Claude 提出结对编程时会问另一位项目工程师的同类问题。Claude 能够以 Agent 方式搜索代码库，回答如下一般性问题：

- 日志是如何工作的？

- 我该如何新增一个 API 端点？

- `foo.rs` 第 134 行的 `async move { ... }` 是做什么的？

- `CustomerOnboardingFlowImpl` 处理了哪些边界情况？

- 为什么我们在第 333 行调用 `foo()` 而不是 `bar()`？

- `baz.py` 第 334 行在 Java 中的等价写法是什么？

在 Anthropic，以这种方式使用 Claude Code 已成为我们的核心入职工作流，显著缩短了上手时间，也减轻了其他工程师的负担。不需要特殊 Prompt！直接提问，Claude 就会探索代码并找出答案。

![截图：Claude Code 执行 commit，正在检查 git status、diff 和 log。](https://assets.claude.com/a08ea13c2359aac0eceacebf2e15f81e8e8ec8d2.png)

*图 3*

Claude 根据 git status、diff 和 log 协助提交 README.md 的改动。

### f. 用 Claude 与 git 交互

Claude 能有效处理许多 git 操作。许多 Anthropic 工程师把我们 90% 以上的 *git* 交互交给 Claude：

- **检索** ***git*** **历史**，回答诸如 “What changes made it into v1.2.3?”、“Who owns this particular feature?” 或 “Why was this API designed this way?” 这类问题。明确提示 Claude 查阅 git 历史来回答这类查询，会有帮助。

- **撰写提交说明**。Claude 会自动查看你的改动和近期历史，综合全部相关上下文来撰写说明

- **处理复杂的 git 操作**，例如还原文件、解决 rebase 冲突，以及比较和嫁接补丁

### g. 用 Claude 与 GitHub 交互

Claude Code 可以处理许多 GitHub 交互：

- **创建 pull request**：Claude 理解缩写 “pr”，并会根据 diff 和周围上下文生成合适的提交说明。

- **对简单的代码审查意见做一次性处理**：只需告诉它修复你 PR 上的评论（也可以给出更具体的指示），完成后推回该 PR 分支。

- **修复失败的构建**或 linter 警告

- **分类并分流未关闭的 issue**，方法是让 Claude 遍历未关闭的 GitHub issue

这既免去了记忆 `gh` 命令行语法的需要，也把例行任务自动化了。

### h. 用 Claude 处理 Jupyter notebook

Anthropic 的研究人员和数据科学家使用 Claude Code 读写 Jupyter notebook。Claude 能够解读输出，包括图片，从而提供一种快速探索和交互数据的方式。没有必须使用的 Prompt 或工作流，但我们推荐的一种工作流是：在 VS Code 中并排打开 Claude Code 和一个 `.ipynb` 文件。

你也可以请 Claude 在把 Jupyter notebook 展示给同事之前，先做清理或美化。明确告诉它让 notebook 或其数据可视化变得 “aesthetically pleasing”，往往有助于提醒它：优化目标是人类的观看体验。

## 4. 优化你的工作流

以下建议适用于所有工作流：

### a. 指令要具体

指令越具体，Claude Code 的成功率就越高，尤其是在首次尝试时。一开始就给出清晰方向，可以减少后续纠偏的需要。

例如：

| 较差 | 较好 |
| --- | --- |
| 为 foo.py 添加测试 | 为 foo.py 写一个新的测试用例，覆盖用户已登出的边界情况。避免使用 mock |
| 为什么 ExecutionFactory 的 api 这么奇怪？ | 查阅 ExecutionFactory 的 git 历史，并总结其 api 是如何形成的 |
| 添加一个日历小组件 | 查看首页上现有小组件是如何实现的，以理解其中的模式，尤其是代码与接口如何分离。HotDogWidget.php 是一个很好的起点。然后按照该模式实现一个新的日历小组件，让用户选择月份，并向前/向后翻页以选择年份。从零构建，不要使用代码库其余部分尚未使用的库。 |

Claude 可以推断意图，但它读不懂心思。具体明确会让结果更符合预期。

![截图：Claude Code 输入框中显示已粘贴图片，并要求把图表柱状改为绿色。](https://assets.claude.com/75e1b57a0b696e7aafeca1ed5fa6ba7c601a5953.png)

*图 4*

用户把截图粘贴进 Claude Code，并要求把图表柱状改成绿色。

### b. 给 Claude 图片

Claude 擅长通过多种方式处理图片和图表：

- **粘贴截图**（小技巧：在 macOS 中按 *cmd+ctrl+shift+4* 截图到剪贴板，再按 *ctrl+v* 粘贴。注意这不是你在 mac 上通常用来粘贴的 cmd+v，并且远程环境下不可用。）

- **拖放**图片，直接放入 Prompt 输入框

- **提供图片的文件路径**

这在把设计稿作为 UI 开发参照、以及用可视化图表做分析和调试时特别有用。即便你没有把视觉材料加入上下文，向 Claude 明确说明结果在视觉上是否吸引人有多重要，仍然会有帮助。

![截图：Claude Code 中输入 docker 后出现文件补全列表。](https://assets.claude.com/7372868757dd17b6f2d3fef98d499d7991d89800.png)

*图 5*

在 Claude Code 中输入 docker 后，用 Tab 补全列出相关文件。

### c. 点名你希望 Claude 查看或处理的文件

使用 Tab 补全，快速引用仓库中任意位置的文件或文件夹，帮助 Claude 找到或更新正确的资源。

![截图：Claude Code 打开 GitHub issue 427 并开始搜索相关代码。](https://assets.claude.com/e071de707f209bbaa7f16b593cc7ed0739875dae.png)

*图 6*

Claude 获取 GitHub issue 链接，并开始检索代码库以构思修复方案。

### d. 给 Claude URL

在 Prompt 旁粘贴具体 URL，供 Claude 获取并阅读。为避免对同一域名（例如 docs.foo.com）反复出现权限提示，可用 `/permissions` 把域名加入允许列表。

### e. 尽早并经常纠偏

虽然自动接受模式（用 shift+tab 切换）能让 Claude 自主工作，但作为积极的协作者并引导 Claude 的做法，通常会得到更好的结果。一开始就把任务向 Claude 解释清楚，可以获得最佳结果；你也可以随时纠正 Claude。

以下四种工具有助于纠偏：

- **请 Claude 在编码前先做计划**。明确告诉它，在你确认计划看起来没问题之前不要编码。

- **在任意阶段按 Escape 打断** Claude（思考、工具调用、文件编辑），同时保留上下文，以便你调整方向或补充指令。

- **连按两次 Escape 回到历史记录**，编辑先前的 Prompt，并探索不同方向。你可以反复编辑 Prompt，直到得到想要的结果。

- **请 Claude 撤销更改**，这常常与第 2 项结合使用，以便改走另一条路径。

尽管 Claude Code 偶尔能在第一次尝试就完美解决问题，使用这些纠偏工具通常能更快得到更好的方案。

### f. 用 `/clear` 保持上下文聚焦

在长时间会话中，Claude 的上下文窗口可能被无关对话、文件内容和命令填满。这会降低表现，有时还会分散 Claude 的注意力。在任务之间经常使用 `/clear` 命令，以重置上下文窗口。

### g. 对复杂工作流使用清单和草稿本

对于包含多个步骤、或需要穷尽处理的大型任务——例如代码迁移、修复大量 lint 错误，或运行复杂构建脚本——可以让 Claude 把 Markdown 文件（甚至 GitHub issue！）当作清单和工作草稿本，从而提升表现：

例如，要修复大量 lint 问题，你可以这样做：

1. **让 Claude 运行 lint 命令**，并把全部报错（含文件名和行号）写入一份 Markdown 清单

2. **指示 Claude 逐项处理每个问题**，修复并核实后再勾选，然后进入下一项

### h. 把数据传入 Claude

向 Claude 提供数据有几种方法：

- **复制粘贴**，直接放入你的 Prompt（最常见的做法）

- **通过管道传入 Claude Code**（例如 `cat foo.txt | claude`），这对日志、CSV 和大体量数据特别有用

- **让 Claude 拉取数据**，通过 bash 命令、MCP 工具或自定义斜杠命令

- **请 Claude 读取文件**或获取 URL（对图片同样适用）

大多数会话会组合使用这些方法。例如，你可以先通过管道传入一份日志文件，再让 Claude 用工具拉取额外上下文来调试这些日志。

## 5. 用无头模式自动化你的基础设施

Claude Code 包含[无头模式](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview#automate-ci-and-infra-workflows)，适用于 CI、pre-commit hook、构建脚本和自动化等非交互场景。使用带 Prompt 的 `-p` 标志启用无头模式，并用 `--output-format stream-json` 输出流式 JSON。

注意，无头模式不会在会话之间保持。你必须在每个会话中重新触发它。

### a. 用 Claude 做 issue 分流

无头模式可以驱动由 GitHub 事件触发的自动化，例如仓库中新建 issue 时。例如，公开的 [Claude Code 仓库](https://github.com/anthropics/claude-code/blob/main/.github/actions/claude-issue-triage-action/action.yml)会用 Claude 检查新进来的 issue，并分配合适的标签。

### b. 把 Claude 当作 linter

Claude Code 可以提供超出传统 lint 工具检测范围的[主观代码审查](https://github.com/anthropics/claude-code-action/blob/main/action.yml)，识别诸如拼写错误、过时评论、误导性的函数名或变量名等问题。

## 6. 用多 Claude 工作流提升效果

除了单独使用，一些最强大的用法是并行运行多个 Claude 实例：

### a. 让一个 Claude 写代码；用另一个 Claude 来验证

一种简单但有效的做法是：让一个 Claude 写代码，另一个负责审查或测试。与和多位工程师协作类似，有时拥有彼此独立的上下文是有益的：

1. 用 Claude 写代码

2. 运行 `/clear`，或在另一个终端启动第二个 Claude

3. 让第二个 Claude 审查第一个 Claude 的工作

4. 再启动一个 Claude（或再次 `/clear`），同时阅读代码和审查反馈

5. 让这个 Claude 根据反馈修改代码

你也可以对测试做类似的事：让一个 Claude 写测试，再让另一个 Claude 写代码使测试通过。你甚至可以给各个 Claude 实例分配独立的工作草稿本，并告诉它们该写哪一份、该读哪一份，从而让它们彼此通信。

这种分工往往比让单个 Claude 包办一切得到更好的结果。

### b. 准备仓库的多份检出

与其等待 Claude 完成每一步，Anthropic 的许多工程师会这样做：

1. **创建 3–4 份 git 检出**，分别放在不同文件夹

2. **在各自的终端标签页中打开每个文件夹**

3. **在每个文件夹中启动 Claude**，并分配不同任务

4. **轮流查看**进度，并批准或拒绝权限请求

### c. 使用 git worktree

这种方法在处理多项彼此独立的任务时尤其出色，是多份检出的更轻量替代方案。Git worktree 允许你把同一仓库的多个分支检出到不同目录。每个 worktree 都有自己的工作目录和隔离文件，同时共享同一份 Git 历史和 reflog。

使用 git worktree，你可以在项目的不同部分同时运行多个 Claude 会话，每个会话专注于自己的独立任务。例如，你可以让一个 Claude 重构认证系统，同时让另一个构建完全无关的数据可视化组件。由于任务互不重叠，每个 Claude 都能全速工作，无需等待对方的改动，也不必处理合并冲突：

1. **创建 worktree**：`git worktree add ../project-feature-a feature-a`

2. **在每个 worktree 中启动 Claude**：`cd ../project-feature-a && claude`

3. **按需创建更多 worktree**（在新的终端标签页中重复步骤 1–2）

一些建议：

- 使用一致的命名约定

- 每个 worktree 保持一个终端标签页

- 如果你在 Mac 上使用 iTerm2，请[设置通知](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview#notification-setup)，以便在 Claude 需要关注时收到提醒

- 为不同的 worktree 使用独立的 IDE 窗口

- 完成后清理：`git worktree remove ../project-feature-a`

### d. 将无头模式与自定义 Harness 一起使用

`claude -p`（无头模式）能把 Claude Code 以编程方式接入更大的工作流，同时利用其内置工具和系统 Prompt。使用无头模式主要有两种模式：

1\. **扇出**用于处理大规模迁移或分析（例如分析数百份日志中的情感，或分析数千份 CSV）：

1. 让 Claude 写一个脚本生成任务列表。例如，生成一份需要从框架 A 迁移到框架 B 的 2k 个文件的列表。

2. 遍历任务，对每一项以编程方式调用 Claude，并给它一项任务以及一组可用工具。例如：`claude -p “migrate foo.py from React to Vue. When you are done, you MUST return the string OK if you succeeded, or FAIL if the task failed.” --allowedTools Edit Bash(git commit:*)`

3. 多次运行该脚本，并打磨你的 Prompt，以得到期望的最终结果。

2\. **流水线化**把 Claude 接入现有的数据/处理流水线：

1. 调用 `claude -p “<your prompt>” --json | your_command`，其中 `your_command` 是处理流水线的下一步

2. 就是这样！JSON 输出（可选）有助于提供结构，便于自动化处理。

对这两种用例，使用 `--verbose` 标志来调试 Claude 调用会有帮助。我们通常建议在生产环境关闭 verbose 模式，以获得更干净的输出。

你在使用 Claude Code 时有哪些技巧和最佳实践？标记 @AnthropicAI，让我们看看你在构建什么！

## 致谢

本文由 Boris Cherny 撰写。这项工作借鉴了更广泛的 Claude Code 用户社区中的最佳实践，他们富有创意的做法和工作流持续激励着我们。也特别感谢 Daisy Hollman、Ashwin Bhat、Cat Wu、Sid Bidasaria、Cal Rueb、N.T.A.、Barry Zhang、Drew Hodun，以及许多其他 Anthropic 工程师，他们宝贵的洞见和 Claude Code 实践经验帮助塑造了这些建议。
