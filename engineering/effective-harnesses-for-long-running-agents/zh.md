# 面向长时间运行 Agent 的有效 Harness

Anthropic Engineering · 2025-11-26 · [英文原文](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

随着 AI Agent 能力增强，开发者越来越多地要求它们承担需要数小时乃至数天才能完成的复杂任务。然而，让 Agent 在多个上下文窗口之间持续取得进展，仍是一个尚未解决的问题。

长时间运行 Agent 的核心挑战在于，它们必须在离散的会话中工作，而每个新会话开始时都对先前发生的事情毫无记忆。设想一个由轮班工程师组成的软件项目，每位新到岗的工程师都对上一班发生的事情毫无记忆。由于上下文窗口有限，且大多数复杂项目无法在单个窗口内完成，Agent 需要一种方式来衔接各个编程会话之间的空隙。

我们提出了一套双重方案，使 [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 能够在多个上下文窗口之间有效工作：一个**初始化 Agent**，在首次运行时搭建环境；以及一个**编程 Agent**，负责在每个会话中取得增量进展，同时为下一个会话留下清晰的产物。你可以在配套的[快速入门](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)中找到代码示例。

## 长时间运行 Agent 的问题

Claude Agent SDK 是一个强大的通用 Agent Harness，擅长编程，也擅长其他需要模型使用工具来收集上下文、规划并执行的任务。它具备上下文压缩等上下文管理能力，使 Agent 能够在不耗尽上下文窗口的情况下处理任务。理论上，在这种设置下，Agent 应当能够在任意长的时间内持续做有用的工作。

然而，仅靠上下文压缩并不够。即便是像 Opus 4.5 这样的前沿编程模型，在 Claude Agent SDK 上跨多个上下文窗口循环运行时，如果只得到高层 Prompt，例如“构建一个 [claude.ai](http://claude.ai) 的克隆”，也不足以构建出生产级质量的 Web 应用。

Claude 的失败表现为两种模式。首先，Agent 倾向于一次做太多事情——实质上是试图一次性完成整个应用。这常常导致模型在实现中途耗尽上下文，使下一个会话从某个功能只实现了一半且没有文档记录的状态开始。随后 Agent 不得不猜测先前发生了什么，并花费大量时间试图让基础应用重新跑起来。即便使用了上下文压缩，这种情况仍会发生，因为上下文压缩并不总能把完全清晰的指令传递给下一个 Agent。

第二种失败模式往往出现在项目后期。在部分功能已经建成之后，后续的 Agent 实例会四处查看，发现已经取得了进展，然后宣布工作完成。

这把问题拆成了两部分。第一，我们需要搭建一个初始环境，为给定 Prompt 所要求的*全部*功能打下基础，从而使 Agent 能够逐步、按功能推进。第二，我们应当提示每个 Agent 朝着目标取得增量进展，并在会话结束时让环境保持干净状态。所谓“干净状态”，指的是适合合并到 main 分支的那类代码：没有重大缺陷，代码整齐且文档完善，总体而言，开发者可以轻松开始一项新功能，而不必先清理一堆无关的混乱。

在内部实验中，我们用一套两部分方案处理了这些问题：

1. 初始化 Agent：第一个 Agent 会话使用专门的 Prompt，要求模型搭建初始环境：一个 `init.sh` 脚本、一个记录 Agent 已完成工作的 claude-progress.txt 文件，以及一次展示新增了哪些文件的初始 git commit。

2. 编程 Agent：之后的每个会话都要求模型取得增量进展，然后留下结构化更新。<sup>1</sup>

这里的关键洞见，是找到一种方法，让 Agent 在以全新上下文窗口开始时能够迅速理解工作状态；这通过 claude-progress.txt 文件连同 git 历史来实现。这些做法的灵感，来自对高效软件工程师日常工作方式的了解。

## 环境管理

在更新后的 [Claude 4 Prompt 指南](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices#multi-context-window-workflows)中，我们分享了多上下文窗口工作流的一些最佳实践，其中包括一种 Harness 结构，它会“为第一个上下文窗口使用不同的 Prompt”。这个“不同的 Prompt”要求初始化 Agent 搭建环境，并放入后续编程 Agent 有效工作所需的全部上下文。在此，我们更深入地介绍这类环境中的一些关键组成部分。

### 功能列表

为解决 Agent 一次性完成应用、或过早认为项目已经完成的问题，我们提示初始化 Agent 根据用户的初始 Prompt，写一份全面的功能需求文件。在 [claude.ai](http://claude.ai) 克隆的例子中，这意味着超过 200 项功能，例如“用户可以打开新对话、输入查询、按下回车，并看到 AI 回复。”这些功能最初全部标记为“未通过”，以便后续编程 Agent 对完整功能应是什么样子有清晰轮廓。

```
{
    "category": "functional",
    "description": "New chat button creates a fresh conversation",
    "steps": [
      "Navigate to main interface",
      "Click the 'New Chat' button",
      "Verify a new conversation is created",
      "Check that chat area shows welcome state",
      "Verify conversation appears in sidebar"
    ],
    "passes": false
  }
```

我们提示编程 Agent 只能通过更改 passes 字段的状态来编辑该文件，并使用措辞强硬的指令，例如“删除或编辑测试是不可接受的，因为这可能导致功能缺失或出现缺陷。”经过一些实验，我们最终选用 JSON，因为与 Markdown 文件相比，模型不太可能不当更改或覆盖 JSON 文件。

### 增量进展

有了这套初始环境脚手架之后，下一轮编程 Agent 被要求一次只处理一项功能。这种增量方式，对于应对 Agent 一次做太多事情的倾向，被证明至关重要。

即便改为增量工作，模型在做出代码更改后仍必须让环境保持干净状态。在我们的实验中，我们发现引出这种行为的最佳方式，是要求模型用描述性的 commit 信息把进展提交到 git，并在进度文件中写下进展摘要。这使模型能够用 git 回退糟糕的代码更改，并恢复代码库的可工作状态。

这些做法也提高了效率，因为它们消除了 Agent 不得不猜测先前发生了什么、并花时间试图让基础应用重新跑起来的需要。

### 测试

我们观察到的最后一个主要失败模式，是 Claude 倾向于在没有充分测试的情况下就把功能标记为完成。如果没有明确提示，Claude 往往会做出代码更改，甚至用单元测试或针对开发服务器的 `curl` 命令进行测试，却未能认识到该功能并没有端到端地工作。

在构建 Web 应用的情况下，一旦被明确提示使用浏览器自动化工具，并像人类用户那样完成全部测试，Claude 在端到端验证功能方面大多表现良好。

![Claude 通过 Puppeteer MCP 服务器测试 claude.ai 克隆时所截取的屏幕截图。](https://assets.claude.com/f94c2257964fb2d623f1e81f874977ebfc0986bc.gif)

*图 1*

Claude 通过 Puppeteer MCP 服务器测试 claude.ai 克隆时所截取的屏幕截图。

为 Claude 提供这类测试工具显著提升了表现，因为 Agent 能够识别并修复仅从代码中并不明显的缺陷。

仍有一些问题存在，例如 Claude 的视觉能力以及浏览器自动化工具的局限，使得识别每一类缺陷变得困难。例如，Claude 无法通过 Puppeteer MCP 看到浏览器原生的 alert 模态框，因此依赖这些模态框的功能往往更容易出问题。

## 迅速进入状态

在上述一切就绪之后，每个编程 Agent 都会被提示按一系列步骤来摸清状况，其中有些步骤相当基础，但仍然有帮助：

1. *运行 `pwd`，查看你正在工作的目录。你只能编辑这个目录中的文件。*

2. *阅读 git 日志和进度文件，了解最近完成了哪些工作。*

3. *阅读功能列表文件，选择尚未完成且优先级最高的功能来处理。*

这种方法能在每个会话中为 Claude 节省一些 Token，因为它不必再摸索如何测试代码。同时，也有助于要求初始化 Agent 编写一个可以运行开发服务器的 init.sh 脚本，并在实现新功能之前先跑一遍基本的端到端测试。

在 claude.ai 克隆的例子中，这意味着 Agent 总会启动本地开发服务器，并用 Puppeteer MCP 开启新对话、发送消息并接收回复。这确保 Claude 能迅速发现应用是否被留在损坏状态，并立即修复任何已有缺陷。如果 Agent 反而开始实现新功能，问题很可能会变得更糟。

综合以上，一次典型会话会以下列助手消息开始：

```
[Assistant] I'll start by getting my bearings and understanding the current state of the project.
[Tool Use] <bash - pwd>
[Tool Use] <read - claude-progress.txt>
[Tool Use] <read - feature_list.json>
[Assistant] Let me check the git log to see recent work.
[Tool Use] <bash - git log --oneline -20>
[Assistant] Now let me check if there's an init.sh script to restart the servers.
<Starts the development server>
[Assistant] Excellent! Now let me navigate to the application and verify that some fundamental features are still working.
<Tests basic functionality>
[Assistant] Based on my verification testing, I can see that the fundamental functionality is working well. The core chat features, theme switching, conversation loading, and error handling are all functioning correctly. Now let me review the tests.json file more comprehensively to understand what needs to be implemented next.
<Starts work on a new feature>
```

#### Agent 失败模式与解决方案

| **问题** | **初始化 Agent 行为** | **编程 Agent 行为** |
| --- | --- | --- |
| Claude 过早宣布整个项目已经完成。 | 建立功能列表文件：根据输入规格，建立一个结构化 JSON 文件，列出端到端功能描述。 | 在会话开始时阅读功能列表文件。选择一项功能开始处理。 |
| Claude 把环境留在有缺陷或进展未记录的状态。 | 写入初始 git 仓库和进度笔记文件。 | 会话开始时阅读进度笔记文件和 git commit 日志，并在开发服务器上运行基本测试，以发现任何未记录的缺陷。会话结束时写入 git commit 和进度更新。 |
| Claude 过早把功能标记为完成。 | 建立功能列表文件。 | 自行验证所有功能。只有在仔细测试之后，才把功能标记为“通过”。 |
| Claude 不得不花时间摸索如何运行应用。 | 编写一个可以运行开发服务器的 `init.sh` 脚本。 | 会话开始时阅读 `init.sh`。 |

*总结长时间运行 AI Agent 中四种常见的失败模式与解决方案。*

## 未来工作

这项研究展示了长时间运行 Agent Harness 中的一组可行方案，使模型能够在多个上下文窗口之间取得增量进展。然而，仍有一些问题尚未解决。

最值得注意的是，目前仍不清楚单一的通用编程 Agent 是否在各种上下文中表现最佳，还是可以通过多 Agent 架构取得更好的表现。看起来合理的是，诸如测试 Agent、质量保证 Agent 或代码清理 Agent 这样的专用 Agent，能够在软件开发生命周期的各项子任务上做得更好。

此外，这个演示针对全栈 Web 应用开发做了优化。未来的一个方向，是把这些发现推广到其他领域。这些经验中的部分或全部，很可能可以应用于例如科学研究或金融建模中所需的那类长时间运行的 Agent 任务。

## 致谢

本文由 Justin Young 撰写。特别感谢 David Hershey、Prithvi Rajasakeran、Jeremy Hadfield、Naia Bouscal、Michael Tingley、Jesse Mu、Jake Eaton、Marius Buleandara、Maggie Vo、Pedram Navid、Nadine Yasser 和 Alex Notov 的贡献。

这项工作体现了 Anthropic 多个团队的共同努力，正是这些努力使 Claude 能够安全地完成长周期自主软件工程，尤其是 code RL 与 Claude Code 团队。有意贡献的候选人欢迎通过 [anthropic.com/careers](http://anthropic.com/careers) 申请。

## 脚注

<sup>1</sup>我们在此语境中把它们称为彼此独立的 Agent，仅仅因为它们有不同的初始用户 Prompt。除此之外，系统 Prompt、工具集合以及整体 Agent Harness 都完全相同。
