# 面向长时间运行 Agent 的有效 Harness

> Effective harnesses for long-running agents

Anthropic Engineering · 2025-11-26 · [英文原文](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

随着 AI Agent 能力增强，开发者越来越多地要求它们承担需要数小时乃至数天才能完成的复杂任务。然而，让 Agent 在多个上下文窗口之间持续取得进展，仍是一个尚未解决的问题。

> As AI agents become more capable, developers are increasingly asking them to take on complex tasks requiring work that spans hours, or even days. However, getting agents to make consistent progress across multiple context windows remains an open problem.

长时间运行 Agent 的核心挑战在于，它们必须在离散的会话中工作，而每个新会话开始时都对先前发生的事情毫无记忆。设想一个由轮班工程师组成的软件项目，每位新到岗的工程师都对上一班发生的事情毫无记忆。由于上下文窗口有限，且大多数复杂项目无法在单个窗口内完成，Agent 需要一种方式来衔接各个编程会话之间的空隙。

> The core challenge of long-running agents is that they must work in discrete sessions, and each new session begins with no memory of what came before. Imagine a software project staffed by engineers working in shifts, where each new engineer arrives with no memory of what happened on the previous shift. Because context windows are limited, and because most complex projects cannot be completed within a single window, agents need a way to bridge the gap between coding sessions.

我们提出了一套双重方案，使 [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 能够在多个上下文窗口之间有效工作：一个**初始化 Agent**，在首次运行时搭建环境；以及一个**编程 Agent**，负责在每个会话中取得增量进展，同时为下一个会话留下清晰的产物。你可以在配套的[快速入门](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)中找到代码示例。

> We developed a two-fold solution to enable the [Claude Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) to work effectively across many context windows: an **initializer agent** that sets up the environment on the first run, and a **coding agent** that is tasked with making incremental progress in every session, while leaving clear artifacts for the next session. You can find code examples in the accompanying [quickstart.](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding)

## 长时间运行 Agent 的问题

> The long-running agent problem

Claude Agent SDK 是一个强大的通用 Agent Harness，擅长编程，也擅长其他需要模型使用工具来收集上下文、规划并执行的任务。它具备上下文压缩等上下文管理能力，使 Agent 能够在不耗尽上下文窗口的情况下处理任务。理论上，在这种设置下，Agent 应当能够在任意长的时间内持续做有用的工作。

> The Claude Agent SDK is a powerful, general-purpose agent harness adept at coding, as well as other tasks that require the model to use tools to gather context, plan, and execute. It has context management capabilities such as compaction, which enables an agent to work on a task without exhausting the context window. Theoretically, given this setup, it should be possible for an agent to continue to do useful work for an arbitrarily long time.

然而，仅靠上下文压缩并不够。即便是像 Opus 4.5 这样的前沿编程模型，在 Claude Agent SDK 上跨多个上下文窗口循环运行时，如果只得到高层 Prompt，例如“构建一个 [claude.ai](http://claude.ai) 的克隆”，也不足以构建出生产级质量的 Web 应用。

> However, compaction isn’t sufficient. Out of the box, even a frontier coding model like Opus 4.5 running on the Claude Agent SDK in a loop across multiple context windows will fall short of building a production-quality web app if it’s only given a high-level prompt, such as “build a clone of [claude.ai](http://claude.ai).”

Claude 的失败表现为两种模式。首先，Agent 倾向于一次做太多事情——实质上是试图一次性完成整个应用。这常常导致模型在实现中途耗尽上下文，使下一个会话从某个功能只实现了一半且没有文档记录的状态开始。随后 Agent 不得不猜测先前发生了什么，并花费大量时间试图让基础应用重新跑起来。即便使用了上下文压缩，这种情况仍会发生，因为上下文压缩并不总能把完全清晰的指令传递给下一个 Agent。

> Claude’s failures manifested in two patterns. First, the agent tended to try to do too much at once—essentially to attempt to one-shot the app. Often, this led to the model running out of context in the middle of its implementation, leaving the next session to start with a feature half-implemented and undocumented. The agent would then have to guess at what had happened, and spend substantial time trying to get the basic app working again. This happens even with compaction, which doesn’t always pass perfectly clear instructions to the next agent.

第二种失败模式往往出现在项目后期。在部分功能已经建成之后，后续的 Agent 实例会四处查看，发现已经取得了进展，然后宣布工作完成。

> A second failure mode would often occur later in a project. After some features had already been built, a later agent instance would look around, see that progress had been made, and declare the job done.

这把问题拆成了两部分。第一，我们需要搭建一个初始环境，为给定 Prompt 所要求的*全部*功能打下基础，从而使 Agent 能够逐步、按功能推进。第二，我们应当提示每个 Agent 朝着目标取得增量进展，并在会话结束时让环境保持干净状态。所谓“干净状态”，指的是适合合并到 main 分支的那类代码：没有重大缺陷，代码整齐且文档完善，总体而言，开发者可以轻松开始一项新功能，而不必先清理一堆无关的混乱。

> This decomposes the problem into two parts. First, we need to set up an initial environment that lays the foundation for *all* the features that a given prompt requires, which sets up the agent to work step-by-step and feature-by-feature. Second, we should prompt each agent to make incremental progress towards its goal while also leaving the environment in a clean state at the end of a session. By “clean state” we mean the kind of code that would be appropriate for merging to a main branch: there are no major bugs, the code is orderly and well-documented, and in general, a developer could easily begin work on a new feature without first having to clean up an unrelated mess.

在内部实验中，我们用一套两部分方案处理了这些问题：

> When experimenting internally, we addressed these problems using a two-part solution:

1. 初始化 Agent：第一个 Agent 会话使用专门的 Prompt，要求模型搭建初始环境：一个 `init.sh` 脚本、一个记录 Agent 已完成工作的 claude-progress.txt 文件，以及一次展示新增了哪些文件的初始 git commit。<br>Initializer agent: The very first agent session uses a specialized prompt that asks the model to set up the initial environment: an `init.sh` script, a claude-progress.txt file that keeps a log of what agents have done, and an initial git commit that shows what files were added.

2. 编程 Agent：之后的每个会话都要求模型取得增量进展，然后留下结构化更新。<sup>1</sup><br>Coding agent: Every subsequent session asks the model to make incremental progress, then leave structured updates.<sup>1</sup>

这里的关键洞见，是找到一种方法，让 Agent 在以全新上下文窗口开始时能够迅速理解工作状态；这通过 claude-progress.txt 文件连同 git 历史来实现。这些做法的灵感，来自对高效软件工程师日常工作方式的了解。

> The key insight here was finding a way for agents to quickly understand the state of work when starting with a fresh context window, which is accomplished with the claude-progress.txt file alongside the git history. Inspiration for these practices came from knowing what effective software engineers do every day.

## 环境管理

> Environment management

在更新后的 [Claude 4 Prompt 指南](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices#multi-context-window-workflows)中，我们分享了多上下文窗口工作流的一些最佳实践，其中包括一种 Harness 结构，它会“为第一个上下文窗口使用不同的 Prompt”。这个“不同的 Prompt”要求初始化 Agent 搭建环境，并放入后续编程 Agent 有效工作所需的全部上下文。在此，我们更深入地介绍这类环境中的一些关键组成部分。

> In the updated [Claude 4 prompting guide](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices#multi-context-window-workflows), we shared some best practices for multi-context window workflows, including a harness structure that uses “a different prompt for the very first context window.” This “different prompt” requests that the initializer agent set up the environment with all the necessary context that future coding agents will need to work effectively. Here, we provide a deeper dive on some of the key components of such an environment.

### 功能列表

> Feature list

为解决 Agent 一次性完成应用、或过早认为项目已经完成的问题，我们提示初始化 Agent 根据用户的初始 Prompt，写一份全面的功能需求文件。在 [claude.ai](http://claude.ai) 克隆的例子中，这意味着超过 200 项功能，例如“用户可以打开新对话、输入查询、按下回车，并看到 AI 回复。”这些功能最初全部标记为“未通过”，以便后续编程 Agent 对完整功能应是什么样子有清晰轮廓。

> To address the problem of the agent one-shotting an app or prematurely considering the project complete, we prompted the initializer agent to write a comprehensive file of feature requirements expanding on the user’s initial prompt. In the [claude.ai](http://claude.ai) clone example, this meant over 200 features, such as “a user can open a new chat, type in a query, press enter, and see an AI response.” These features were all initially marked as “failing” so that later coding agents would have a clear outline of what full functionality looked like.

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

> We prompt coding agents to edit this file only by changing the status of a passes field, and we use strongly-worded instructions like “It is unacceptable to remove or edit tests because this could lead to missing or buggy functionality.” After some experimentation, we landed on using JSON for this, as the model is less likely to inappropriately change or overwrite JSON files compared to Markdown files.

### 增量进展

> Incremental progress

有了这套初始环境脚手架之后，下一轮编程 Agent 被要求一次只处理一项功能。这种增量方式，对于应对 Agent 一次做太多事情的倾向，被证明至关重要。

> Given this initial environment scaffolding, the next iteration of the coding agent was then asked to work on only one feature at a time. This incremental approach turned out to be critical to addressing the agent’s tendency to do too much at once.

即便改为增量工作，模型在做出代码更改后仍必须让环境保持干净状态。在我们的实验中，我们发现引出这种行为的最佳方式，是要求模型用描述性的 commit 信息把进展提交到 git，并在进度文件中写下进展摘要。这使模型能够用 git 回退糟糕的代码更改，并恢复代码库的可工作状态。

> Once working incrementally, it’s still essential that the model leaves the environment in a clean state after making a code change. In our experiments, we found that the best way to elicit this behavior was to ask the model to commit its progress to git with descriptive commit messages and to write summaries of its progress in a progress file. This allowed the model to use git to revert bad code changes and recover working states of the code base.

这些做法也提高了效率，因为它们消除了 Agent 不得不猜测先前发生了什么、并花时间试图让基础应用重新跑起来的需要。

> These approaches also increased efficiency, as they eliminated the need for an agent to have to guess at what had happened and spend its time trying to get the basic app working again.

### 测试

> Testing

我们观察到的最后一个主要失败模式，是 Claude 倾向于在没有充分测试的情况下就把功能标记为完成。如果没有明确提示，Claude 往往会做出代码更改，甚至用单元测试或针对开发服务器的 `curl` 命令进行测试，却未能认识到该功能并没有端到端地工作。

> One final major failure mode that we observed was Claude’s tendency to mark a feature as complete without proper testing. Absent explicit prompting, Claude tended to make code changes, and even do testing with unit tests or `curl` commands against a development server, but would fail recognize that the feature didn’t work end-to-end.

在构建 Web 应用的情况下，一旦被明确提示使用浏览器自动化工具，并像人类用户那样完成全部测试，Claude 在端到端验证功能方面大多表现良好。

> In the case of building a web app, Claude mostly did well at verifying features end-to-end once explicitly prompted to use browser automation tools and do all testing as a human user would.

![Claude 通过 Puppeteer MCP 服务器测试 claude.ai 克隆时所截取的屏幕截图。](https://assets.claude.com/f94c2257964fb2d623f1e81f874977ebfc0986bc.gif)

*图 1*

> Figure 1

Claude 通过 Puppeteer MCP 服务器测试 claude.ai 克隆时所截取的屏幕截图。

> Screenshots taken by Claude through the Puppeteer MCP server as it tested the claude.ai clone.

为 Claude 提供这类测试工具显著提升了表现，因为 Agent 能够识别并修复仅从代码中并不明显的缺陷。

> Providing Claude with these kinds of testing tools dramatically improved performance, as the agent was able to identify and fix bugs that weren’t obvious from the code alone.

仍有一些问题存在，例如 Claude 的视觉能力以及浏览器自动化工具的局限，使得识别每一类缺陷变得困难。例如，Claude 无法通过 Puppeteer MCP 看到浏览器原生的 alert 模态框，因此依赖这些模态框的功能往往更容易出问题。

> Some issues remain, like limitations to Claude’s vision and to browser automation tools making it difficult to identify every kind of bug. For example, Claude can’t see browser-native alert modals through the Puppeteer MCP, and features relying on these modals tended to be buggier as a result.

## 迅速进入状态

> Getting up to speed

在上述一切就绪之后，每个编程 Agent 都会被提示按一系列步骤来摸清状况，其中有些步骤相当基础，但仍然有帮助：

> With all of the above in place, every coding agent is prompted to run through a series of steps to get its bearings, some quite basic but still helpful:

1. *运行 `pwd`，查看你正在工作的目录。你只能编辑这个目录中的文件。*<br>*Run `pwd` to see the directory you’re working in. You’ll only be able to edit files in this directory.*

2. *阅读 git 日志和进度文件，了解最近完成了哪些工作。*<br>*Read the git logs and progress files to get up to speed on what was recently worked on.*

3. *阅读功能列表文件，选择尚未完成且优先级最高的功能来处理。*<br>*Read the features list file and choose the highest-priority feature that’s not yet done to work on.*

这种方法能在每个会话中为 Claude 节省一些 Token，因为它不必再摸索如何测试代码。同时，也有助于要求初始化 Agent 编写一个可以运行开发服务器的 init.sh 脚本，并在实现新功能之前先跑一遍基本的端到端测试。

> This approach saves Claude some tokens in every session since it doesn’t have to figure out how to test the code. It also helps to ask the initializer agent to write an init.sh script that can run the development server, and then run through a basic end-to-end test before implementing a new feature.

在 claude.ai 克隆的例子中，这意味着 Agent 总会启动本地开发服务器，并用 Puppeteer MCP 开启新对话、发送消息并接收回复。这确保 Claude 能迅速发现应用是否被留在损坏状态，并立即修复任何已有缺陷。如果 Agent 反而开始实现新功能，问题很可能会变得更糟。

> In the case of the claude.ai clone, this meant that the agent always started the local development server and used the Puppeteer MCP to start a new chat, send a message, and receive a response. This ensured that Claude could quickly identify if the app had been left in a broken state, and immediately fix any existing bugs. If the agent had instead started implementing a new feature, it would likely make the problem worse.

综合以上，一次典型会话会以下列助手消息开始：

> Given all this, a typical session starts off with the following assistant messages:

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

> Agent failure modes and solutions 

| **问题** | **初始化 Agent 行为** | **编程 Agent 行为** |
| --- | --- | --- |
| Claude 过早宣布整个项目已经完成。 | 建立功能列表文件：根据输入规格，建立一个结构化 JSON 文件，列出端到端功能描述。 | 在会话开始时阅读功能列表文件。选择一项功能开始处理。 |
| Claude 把环境留在有缺陷或进展未记录的状态。 | 写入初始 git 仓库和进度笔记文件。 | 会话开始时阅读进度笔记文件和 git commit 日志，并在开发服务器上运行基本测试，以发现任何未记录的缺陷。会话结束时写入 git commit 和进度更新。 |
| Claude 过早把功能标记为完成。 | 建立功能列表文件。 | 自行验证所有功能。只有在仔细测试之后，才把功能标记为“通过”。 |
| Claude 不得不花时间摸索如何运行应用。 | 编写一个可以运行开发服务器的 `init.sh` 脚本。 | 会话开始时阅读 `init.sh`。 |

> | **Problem** | **Initializer Agent Behavior** | **Coding Agent Behavior** |
> | --- | --- | --- |
> | Claude declares victory on the entire project too early. | Set up a feature list file: based on the input spec, set up a structured JSON file with a list of end-to-end feature descriptions. | Read the feature list file at the beginning of a session. Choose a single feature to start working on. |
> | Claude leaves the environment in a state with bugs or undocumented progress. | An initial git repo and progress notes file is written. | Start the session by reading the progress notes file and git commit logs, and run a basic test on the development server to catch any undocumented bugs. End the session by writing a git commit and progress update. |
> | Claude marks features as done prematurely. | Set up a feature list file. | Self-verify all features. Only mark features as “passing” after careful testing. |
> | Claude has to spend time figuring out how to run the app. | Write an `init.sh` script that can run the development server. | Start the session by reading `init.sh`. |

*总结长时间运行 AI Agent 中四种常见的失败模式与解决方案。*

> Summarizing four common failure modes and solutions in long-running AI agents.

## 未来工作

> Future work

这项研究展示了长时间运行 Agent Harness 中的一组可行方案，使模型能够在多个上下文窗口之间取得增量进展。然而，仍有一些问题尚未解决。

> This research demonstrates one possible set of solutions in a long-running agent harness to enable the model to make incremental progress across many context windows. However, there remain open questions.

最值得注意的是，目前仍不清楚单一的通用编程 Agent 是否在各种上下文中表现最佳，还是可以通过多 Agent 架构取得更好的表现。看起来合理的是，诸如测试 Agent、质量保证 Agent 或代码清理 Agent 这样的专用 Agent，能够在软件开发生命周期的各项子任务上做得更好。

> Most notably, it’s still unclear whether a single, general-purpose coding agent performs best across contexts, or if better performance can be achieved through a multi-agent architecture. It seems reasonable that specialized agents like a testing agent, a quality assurance agent, or a code cleanup agent, could do an even better job at sub-tasks across the software development lifecycle.

此外，这个演示针对全栈 Web 应用开发做了优化。未来的一个方向，是把这些发现推广到其他领域。这些经验中的部分或全部，很可能可以应用于例如科学研究或金融建模中所需的那类长时间运行的 Agent 任务。

> Additionally, this demo is optimized for full-stack web app development. A future direction is to generalize these findings to other fields. It’s likely that some or all of these lessons can be applied to the types of long-running agentic tasks required in, for example, scientific research or financial modeling.

## 致谢

> Acknowledgments

本文由 Justin Young 撰写。特别感谢 David Hershey、Prithvi Rajasakeran、Jeremy Hadfield、Naia Bouscal、Michael Tingley、Jesse Mu、Jake Eaton、Marius Buleandara、Maggie Vo、Pedram Navid、Nadine Yasser 和 Alex Notov 的贡献。

> Written by Justin Young. Special thanks to David Hershey, Prithvi Rajasakeran, Jeremy Hadfield, Naia Bouscal, Michael Tingley, Jesse Mu, Jake Eaton, Marius Buleandara, Maggie Vo, Pedram Navid, Nadine Yasser, and Alex Notov for their contributions.

这项工作体现了 Anthropic 多个团队的共同努力，正是这些努力使 Claude 能够安全地完成长周期自主软件工程，尤其是 code RL 与 Claude Code 团队。有意贡献的候选人欢迎通过 [anthropic.com/careers](http://anthropic.com/careers) 申请。

> This work reflects the collective efforts of several teams across Anthropic who made it possible for Claude to safely do long-horizon autonomous software engineering, especially the code RL & Claude Code teams. Interested candidates who would like to contribute are welcome to apply at [anthropic.com/careers](http://anthropic.com/careers).

## 脚注

> Footnotes

<sup>1</sup>我们在此语境中把它们称为彼此独立的 Agent，仅仅因为它们有不同的初始用户 Prompt。除此之外，系统 Prompt、工具集合以及整体 Agent Harness 都完全相同。

> <sup>1</sup>We refer to these as separate agents in this context only because they have different initial user prompts. The system prompt, set of tools, and overall agent harness was otherwise identical.
