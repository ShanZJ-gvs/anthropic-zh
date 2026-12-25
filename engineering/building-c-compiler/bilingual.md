# 用一组并行的 Claude 构建 C 编译器

> Building a C compiler with a team of parallel Claudes

Anthropic Engineering · 2026-02-05 · [英文原文](https://www.anthropic.com/research/building-c-compiler) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*本文由 Nicholas Carlini 撰写，他是我们 Safeguards 团队的研究员。*

> *Written by Nicholas Carlini, a researcher on our Safeguards team.*

我一直在试验一种监督语言模型的新方法，我们称之为「Agent 团队」。

> I've been experimenting with a new approach to supervising language models that we’re calling "agent teams."

在 Agent 团队中，多个 Claude 实例在共享代码库上并行工作，无需人工主动介入。这种方法大幅扩展了 LLM Agent 所能达成的范围。

> With agent teams, multiple Claude instances work in parallel on a shared codebase without active human intervention. This approach dramatically expands the scope of what's achievable with LLM agents.

为了对它做压力测试，我让 16 个 Agent 从零开始编写一个基于 Rust 的 C 编译器，要求它能够编译 Linux 内核。经过将近 2,000 次 Claude Code 会话、花费 $20,000 的 API 成本后，这个 Agent 团队产出了一个 100,000 行的编译器，能够在 x86、ARM 和 RISC-V 上构建 Linux 6.9。

> To stress test it, I tasked 16 agents with writing a Rust-based C compiler, from scratch, capable of compiling the Linux kernel. Over nearly 2,000 Claude Code sessions and $20,000 in API costs, the agent team produced a 100,000-line compiler that can build Linux 6.9 on x86, ARM, and RISC-V.

[视频](https://www.youtube.com/watch?v=vNeIQS9GsZ8)

[这个编译器本身就是一件有趣的产物](https://github.com/anthropics/claudes-c-compiler)，但我在这里聚焦于我在为长时间运行的自主 Agent 团队设计 Harness 时所学到的东西：如何编写能在没有人工监督的情况下让 Agent 保持正轨的测试，如何组织工作以便多个 Agent 能并行推进，以及这种方法会在何处触及上限。

> [The compiler is an interesting artifact](https://github.com/anthropics/claudes-c-compiler) on its own, but I focus here on what I learned about designing harnesses for long-running autonomous agent teams: how to write tests that keep agents on track without human oversight, how to structure work so multiple agents can make progress in parallel, and where this approach hits its ceiling.

## 让 Claude 长时间运行

> Enabling long-running Claudes

现有的 Agent 脚手架（如 Claude Code）需要操作者在线并随时可以共同工作。如果你要求解决一个又长又复杂的问题，模型也许能解决其中一部分，但最终它会停下来，等待后续输入——一个问题、一次状态更新，或一次澄清请求。

> Existing agent scaffolds like Claude Code require an operator to be online and available to work jointly. If you ask for a solution to a long and complex problem, the model may solve part of it, but eventually it will stop and wait for continued input—a question, a status update, or a request for clarification.

为了引出持续、自主的进展，我构建了一个把 Claude 放进简单循环的 Harness（如果你见过 Ralph-loop，这看起来应该很眼熟）。它完成一项任务后，会立刻接手下一项。*（请在容器中运行，不要在你的实际机器上运行）。*

> To elicit sustained, autonomous progress, I built a harness that sticks Claude in a simple loop (if you’ve seen Ralph-loop, this should look familiar). When it finishes one task, it immediately picks up the next. *(Run this in a container, not your actual machine).*

```
#!/bin/bash

while true; do
    COMMIT=$(git rev-parse --short=6 HEAD)
    LOGFILE="agent_logs/agent_${COMMIT}.log"

    claude --dangerously-skip-permissions \
           -p "$(cat AGENT_PROMPT.md)" \
           --model claude-opus-X-Y &> "$LOGFILE"
done
```

在 Agent Prompt 中，我告诉 Claude 要解决什么问题，并要求它把问题拆成小块来处理、跟踪自己正在做的工作、弄清下一步该做什么，并且实际上一直做到完美为止。（关于最后一点，Claude 别无选择。循环会永远运行下去——尽管有一次，我确实看到 Claude 不小心执行了 `pkill -9 bash`，从而把自己杀掉并结束了循环。糟糕！）。

> In the agent prompt, I tell Claude what problem to solve and ask it to approach the problem by breaking it into small pieces, tracking what it’s working on, figuring out what to work on next, and to effectively keep going until it’s perfect. (On this last point, Claude has no choice. The loop runs forever—although in one instance, I did see Claude `pkill -9 bash` on accident, thus killing itself and ending the loop. Whoops!).

## 并行运行 Claude

> Running Claude in parallel

并行运行多个实例，可以应对单 Agent Harness 的两个弱点：

> Running multiple instances in parallel can address two weaknesses of a single-agent harness:

- 一次 Claude Code 会话一次只能做一件事。尤其是随着项目范围扩大，并行调试多个问题要高效得多。<br>One Claude Code session can only do one thing at a time. Especially as the scope of a project expands, debugging multiple issues in parallel is far more efficient.

- 运行多个 Claude Agent 可以实现专业化。在少数 Agent 被派去解决眼前实际问题的同时，还可以调用其他专职 Agent，例如维护文档、盯住代码质量，或解决专门的子任务。<br>Running multiple Claude agents allows for specialization. While a few agents are tasked to solve the actual problem at hand, other specialized agents can be invoked to (for example) maintain documentation, keep an eye on code quality, or solve specialized sub-tasks.

我对并行 Claude 的实现非常简陋。会新建一个裸 git 仓库，并为每个 Agent 启动一个 Docker 容器，把该仓库挂载到 `/upstream`。每个 Agent 把本地副本克隆到 `/workspace`，完成后从自己的本地容器推送到 upstream。

> My implementation of parallel Claude is bare-bones. A new bare git repo is created, and for each agent, a Docker container is spun up with the repo mounted to `/upstream`. Each agent clones a local copy to `/workspace`, and when it's done, pushes from its own local container to upstream.

为防止两个 Agent 同时试图解决同一个问题，Harness 使用了一个简单的同步算法：

> To prevent two agents from trying to solve the same problem at the same time, the harness uses a simple synchronization algorithm:

1. Claude 通过向 current_tasks/ 写入一个文本文件来对任务加「锁」（例如，一个 Agent 可能锁定 current_tasks/parse_if_statement.txt，另一个则锁定 current_tasks/codegen_function_definition.txt）。如果两个 Agent 试图认领同一任务，git 的同步机制会迫使第二个 Agent 另选一个。<br>Claude takes a "lock" on a task by writing a text file to current_tasks/ (e.g., one agent might lock current_tasks/parse_if_statement.txt, while another locks current_tasks/codegen_function_definition.txt). If two agents try to claim the same task, git's synchronization forces the second agent to pick a different one.

2. Claude 处理该任务，然后从 upstream 拉取、合并其他 Agent 的更改、推送自己的更改，并移除锁。合并冲突很常见，但 Claude 足够聪明，能把这件事处理好。<br>Claude works on the task, then pulls from upstream, merges changes from other agents, pushes its changes, and removes the lock. Merge conflicts are frequent, but Claude is smart enough to figure that out.

3. 无限的 Agent 生成循环会在一个全新容器中启动新的 Claude Code 会话，然后周期重复。<br>The infinite agent-generation-loop spawns a new Claude Code session in a fresh container, and the cycle repeats.

这是一个非常早期的研究原型。我尚未实现 Agent 之间的任何其他通信方式，也没有强制任何管理高层目标的流程。我没有使用编排 Agent。

> This is a very early research prototype. I haven’t yet implemented any other method for communication between agents, nor do I enforce any process for managing high-level goals. I don’t use an orchestration agent.

相反，我让每个 Claude Agent 自行决定如何行动。大多数情况下，Claude 会接手「下一个最显而易见」的问题。卡在某个缺陷上时，Claude 常常会维护一份持续更新的文档，记录失败的方法和剩余任务。在该项目的 [git 仓库](https://github.com/anthropics/claudes-c-compiler)中，你可以翻阅历史，看着它给各种任务加锁。

> Instead, I leave it up to each Claude agent to decide how to act. In most cases, Claude picks up the “next most obvious” problem. When stuck on a bug, Claude will often maintain a running doc of failed approaches and remaining tasks. In the [git repository](https://github.com/anthropics/claudes-c-compiler) of the project, you can read through the history and watch it take out locks on various tasks.

## 用 Claude Agent 团队编程的经验

> Lessons from programming with Claude agent teams

脚手架让 Claude 在循环中运行，但只有当 Claude 能判断如何取得进展时，这个循环才有用。我的大部分精力都花在设计 Claude 周围的环境——测试、环境、反馈——好让它能在没有我的情况下给自己定位。以下是我在编排多个 Claude 实例时发现最有帮助的做法。

> The scaffolding runs Claude in a loop, but that loop is only useful if Claude can tell how to make progress. Most of my effort went into designing the environment around Claude—the tests, the environment, the feedback—so that it could orient itself without me. These are the approaches I’ve found most helpful when orchestrating multiple Claude instances.

### 编写质量极高的测试

> Write extremely high-quality tests

Claude 会自主工作，去解决我交给它的任何问题。因此任务验证器必须近乎完美，否则 Claude 会解决错误的问题。改进测试 Harness 需要找到高质量的编译器测试套件、为开源软件包编写验证器和构建脚本、观察 Claude 正在犯的错误，然后在我识别出那些失败模式时设计新测试。

> Claude will work autonomously to solve whatever problem I give it. So it’s important that the task verifier is nearly perfect, otherwise Claude will solve the wrong problem. Improving the testing harness required finding high-quality compiler test suites, writing verifiers and build scripts for open-source software packages, and watching for mistakes Claude was making, then designing new tests as I identified those failure modes.

例如，在项目接近尾声时，Claude 每次实现新功能，都会开始频繁破坏已有功能。为解决这一点，我搭建了持续集成流水线，并实施了更严格的强制措施，让 Claude 能更好地测试自己的工作，从而使新提交无法破坏现有代码。

> For example, near the end of the project, Claude started to frequently break existing functionality each time it implemented a new feature. To address this, I built a continuous integration pipeline and implemented stricter enforcement that allowed Claude to better test its work so that new commits can’t break existing code.

### 设身处地为 Claude 着想

> Put yourself in Claude’s shoes

我不得不不断提醒自己：我是在为 Claude 编写这个测试 Harness，而不是为我自己，这意味着我需要重新思考许多关于测试应如何传达结果的假设。

> I had to constantly remind myself that I was writing this test harness for Claude and not for myself, which meant rethinking many of my assumptions about how tests should communicate results.

例如，每个 Agent 都会被放进一个没有上下文的全新容器，并且会花大量时间给自己定位，尤其是在大型项目上。甚至在我们到达测试之前，为了帮助 Claude 自助，我加入了维护详尽 README 和进度文件的说明，这些文件应频繁更新当前状态。

> For example, each agent is dropped into a fresh container with no context and will spend significant time orienting itself, especially on large projects. Before we even reach the tests, to help Claude help itself, I included instructions to maintain extensive READMEs and progress files that should be updated frequently with the current status.

我也始终记得语言模型有固有局限，在这个案例中需要围绕它们来设计。这些局限包括：

> I also kept in mind the fact that language models have inherent limitations, which, in this case, needed to be designed around. These include:

- **上下文窗口污染：** 测试 Harness 不应打印成千上万无用的字节。它最多应打印几行输出，并把所有重要信息记录到文件中，以便 Claude 在需要时找到。日志文件应易于自动处理：如果有错误，Claude 应写出 ERROR，并把原因放在同一行，这样 grep 就能找到。预先计算汇总统计信息会有帮助，这样 Claude 就不必重新计算它们。<br>**Context window pollution:** The test harness should not print thousands of useless bytes. At most, it should print a few lines of output and log all important information to a file so Claude can find it when needed. Logfiles should be easy to process automatically: if there are errors, Claude should write ERROR and put the reason on the same line so grep will find it. It helps to pre-compute aggregate summary statistics so Claude doesn't have to recompute them.

- **时间盲区：** Claude 无法感知时间，如果放任不管，它会乐意花几个小时跑测试，而不是取得进展。Harness 会不频繁地打印增量进度（以免污染上下文），并包含一个默认的 `--fast` 选项，运行 1% 或 10% 的随机抽样。这个子样本对每个 Agent 是确定的，但在不同 VM 之间是随机的，因此 Claude 仍能覆盖所有文件，而每个 Agent 都能准确识别回归。<br>**Time blindness:** Claude can't tell time and, left alone, will happily spend hours running tests instead of making progress. The harness prints incremental progress infrequently (to avoid polluting context) and includes a default `--fast` option that runs a 1% or 10% random sample. This subsample is deterministic per-agent but random across VMs, so Claude still covers all files but each agent can perfectly identify regressions.

### 让并行变得容易

> Make parallelism easy

当存在许多互不相同的失败测试时，并行化很简单：每个 Agent 挑选一个不同的失败测试来处理。在测试套件达到 99% 通过率之后，每个 Agent 着手让一个不同的小型开源项目（例如 SQlite、Redis、libjpeg、MQuickJS、Lua）能够编译。

> When there are many distinct failing tests, parallelization is trivial: each agent picks a different failing test to work on. After the test suite reached a 99% pass rate, each agent worked on getting a different small open-source project (e.g., SQlite, Redis, libjpeg, MQuickJS, Lua) to compile.

但当 Agent 开始编译 Linux 内核时，它们卡住了。与拥有数百个独立测试的测试套件不同，编译 Linux 内核是一项巨大的任务。每个 Agent 都会碰到同一个缺陷、修好那个缺陷，然后覆盖彼此的更改。运行 16 个 Agent 并没有帮助，因为每个 Agent 都卡在解决同一项任务上。

> But when agents started to compile the Linux kernel, they got stuck. Unlike a test suite with hundreds of independent tests, compiling the Linux kernel is one giant task. Every agent would hit the same bug, fix that  bug, and then overwrite each other's changes. Having 16 agents running didn't help because each was stuck solving the same task.

解决办法是使用 [GCC](https://gcc.gnu.org/) 作为在线的已知正确编译器对照（oracle）来比较。我编写了一个新的测试 Harness，随机用 GCC 编译内核的大部分文件，只用 Claude 的 C Compiler 编译其余文件。如果内核仍能工作，那么问题就不在 Claude 负责的那部分文件里。如果内核坏了，就可以通过把其中一些文件改回用 GCC 编译来进一步缩小范围。这让每个 Agent 能够并行工作，修复不同文件中的不同缺陷，直到 Claude 的编译器最终能够编译所有文件。（在这套方法奏效之后，仍然需要应用 delta debugging 技术，找出那些单独编译都能工作、合在一起却会失败的文件对。）

> The fix was to use [GCC](https://gcc.gnu.org/) as an online known-good compiler oracle to compare against. I wrote a new test harness that randomly compiled most of the kernel using GCC, and only the remaining files with Claude's C Compiler. If the kernel worked, then the problem wasn’t in Claude’s subset of the files. If it broke, then it could further refine by re-compiling some of these files with GCC. This let each agent work in parallel, fixing different bugs in different files, until Claude's compiler could eventually compile all files. (After this worked, it was still necessary to apply delta debugging techniques to find pairs of files that failed together but worked independently.)

### 多种 Agent 角色

> Multiple agent roles

并行也使专业化成为可能。LLM 写出的代码常常会重新实现已有功能，因此我让一个 Agent 负责合并它发现的任何重复代码。我让另一个负责提升编译器本身的性能，第三个负责输出高效的编译后代码。我请另一个 Agent 从 Rust 开发者的角度批评项目设计，并对项目做结构性改动以提升整体代码质量，再让另一个负责文档。

> Parallelism also enables specialization. LLM-written code frequently re-implements existing functionality, so I tasked one agent with coalescing any duplicate code it found. I put another in charge of improving the performance of the compiler itself, and a third I made responsible for outputting efficient compiled code. I asked another agent to critique the design of the project from the perspective of a Rust developer, and make structural changes to the project to improve the overall code quality, and another to work on documentation.

## 对 Agent 团队的极限做压力测试

> Stress testing the limits of agent teams

这个项目被设计成一项能力基准。我感兴趣的是对 LLM 今天*勉强*能做到的极限做压力测试，以便帮助我们为模型将来能可靠做到的事情做准备。

> This project was designed as a capability benchmark. I am interested in stress-testing the limits of what LLMs can just *barely* achieve today in order to help us prepare for what models will reliably achieve in the future.

我一直把这个 C Compiler 项目当作覆盖整个 Claude 4 模型系列的基准。和以往项目一样，我先起草了我想要的东西：一个从零开始、无依赖、兼容 GCC、能够编译 Linux 内核、并设计为支持多个后端的优化编译器。虽然我指定了设计的某些方面（例如，它应有 SSA IR 以支持多轮优化），但我没有详细说明该如何做到。

> I’ve been using the C Compiler project as a benchmark across the entire Claude 4 model series. As I did with prior projects, I started by drafting what I wanted: a from-scratch optimizing compiler with no dependencies, GCC-compatible, able to compile the Linux kernel, and designed to support multiple backends. While I specified some aspects of the design (e.g., that it should have an SSA IR to enable multiple optimization passes) I did not go into any detail on how to do so.

先前的 Opus 4 模型几乎只能勉强产出一个能用的编译器。Opus 4.5 是第一个跨过门槛、能够产出可通过大型测试套件的功能性编译器的模型，但它仍然无法编译任何真正的大型项目。我对 Opus 4.6 的目标是再次测试极限。

> Previous Opus 4 models were barely capable of producing a functional compiler. Opus 4.5 was the first to cross a threshold that allowed it to produce a functional compiler which could pass large test suites, but it was still incapable of compiling any real large projects. My goal with Opus 4.6 was to again test the limits.

### 评测

> Evaluation

在两周内将近 2,000 次 Claude Code 会话中，Opus 4.6 消耗了 2 billion 输入 Token，并生成了 140 million 输出 Token，总成本略低于 $20,000。即便与最贵的 Claude Max 套餐相比，这也是一个极其昂贵的项目。但这个总额只是我自己完成这项工作所需成本的一小部分——更不用说一整支团队了。

> Over nearly 2,000 Claude Code sessions across two weeks, Opus 4.6 consumed 2 billion input tokens and generated 140 million output tokens, a total cost just under $20,000. Compared to even the most expensive Claude Max plans, this was an extremely expensive project. But that total is a fraction of what it would cost me to produce this myself—let alone an entire team.

这是一次净室实现（Claude 在开发过程中的任何时刻都没有互联网访问）；它只依赖 Rust 标准库。这个 100,000 行的编译器可以在 x86、ARM 和 RISC-V 上构建可引导的 Linux 6.9。它还能编译 QEMU、FFmpeg、SQlite、postgres、redis，并且在包括 [GCC torture 测试套件](https://gcc.gnu.org/onlinedocs/gccint/Torture-Tests.html)在内的大多数编译器测试套件上达到 99% 通过率。它也通过了开发者的终极试金石：它能编译并运行 Doom。

> This was a clean-room implementation (Claude did not have internet access at any point during its development); it depends only on the Rust standard library. The 100,000-line compiler can build a bootable Linux 6.9 on x86, ARM, and RISC-V. It can also compile QEMU, FFmpeg, SQlite, postgres, redis, and has a 99% pass rate on most compiler test suites including the [GCC torture test suite](https://gcc.gnu.org/onlinedocs/gccint/Torture-Tests.html). It also passes the developer's ultimate litmus test: it can compile and run Doom.

不过，这个编译器并非没有局限。这些局限包括：

> The compiler, however, is not without limitations. These include:

- 它缺少把 Linux 从实模式引导起来所需的 16 位 x86 编译器。为此，它会调用 GCC（x86_32 和 x86_64 编译器是它自己的）。<br>It lacks the 16-bit x86 compiler that is necessary to boot Linux out of real mode. For this, it calls out to GCC (the x86_32 and x86_64 compilers are its own).

- 它没有自己的汇编器和链接器；这些是 Claude 开始自动化的最后部分，并且仍有一些缺陷。演示视频是用 GCC 汇编器和链接器制作的。<br>It does not have its own assembler and linker; these are the very last bits that Claude started automating and are still somewhat buggy. The demo video was produced with a GCC assembler and linker.

- 该编译器能成功构建许多项目，但不是全部。它还不能作为真正编译器的直接替代品。<br>The compiler successfully builds many projects, but not all. It's not yet a drop-in replacement for a real compiler.

- 生成的代码效率不高。即便启用了全部优化，它输出的代码仍不如 GCC 在全部优化*关闭*时高效。<br>The generated code is not very efficient. Even with all optimizations enabled, it outputs less efficient code than GCC with all optimizations *disabled.*

- Rust 代码质量尚可，但远达不到专家级 Rust 程序员可能产出的质量。<br>The Rust code quality is reasonable, but is nowhere near the quality of what an expert Rust programmer might produce.

最终得到的编译器几乎已经触及 Opus 能力的极限。我曾（很努力地！）尝试修复上述若干局限，但并未完全成功。新功能和缺陷修复经常破坏已有功能。

> The resulting compiler has nearly reached the limits of Opus’s abilities. I tried (hard!) to fix several of the above limitations but wasn’t fully successful. New features and bugfixes frequently broke existing functionality.

作为一个特别棘手的例子，Opus 未能实现引导进入 16 位实模式所需的 16 位 x86 代码生成器。虽然该编译器可以通过 66/67 操作码前缀输出正确的 16 位 x86，但编译产物超过 60kb，远超 Linux 强制的 32k 代码上限。于是 Claude 干脆在这里取巧，在这一阶段调用 GCC（这只适用于 x86。对于 ARM 或 RISC-V，Claude 的编译器可以完全自行编译。）

> As one particularly challenging example, Opus was unable to implement a 16-bit x86 code generator needed to boot into 16-bit real mode. While the compiler can output correct 16-bit x86 via the 66/67 opcode prefixes, the resulting compiled output is over 60kb, far exceeding the 32k code limit enforced by Linux. Instead, Claude simply cheats here and calls out to GCC for this phase (This is only the case for x86. For ARM or RISC-V, Claude’s compiler can compile completely by itself.)

[该编译器的源代码已经公开](https://github.com/anthropics/claudes-c-compiler)。下载它，通读代码，并在你喜欢的 C 项目上试用。我一直发现，理解语言模型能做什么的最好办法，是把它们推到极限，然后研究它们从何处开始失效。在接下来的几天里，如果你想跟进 Claude 继续尝试应对这些局限，我会继续让 Claude 推送新的更改。

> The [source code for the compiler is available](https://github.com/anthropics/claudes-c-compiler). Download it, read through the code, and try it on your favorite C projects. I’ve consistently found the best way to understand what language models can do is to push them to their limits, and then study where they start to break down. Over the coming days, I’ll continue having Claude push new changes if you want to follow along with Claude’s continued attempts at addressing these limitations.

## 展望

> Looking forward

每一代语言模型都会开启与它们协作的新方式。早期模型可用于 IDE 中的 Tab 补全。不久之后，模型就能根据函数的文档字符串补全函数体。Claude Code 的发布把 Agent 带入了主流，并使开发者能够与 Claude 结对编程。但这些产品中的每一个都基于这样一种假设：用户定义一项任务，LLM 运行几秒或几分钟并返回答案，然后用户再给出后续。

> Each generation of language models opens up new ways of working with them. Early models were useful for tab-completion in IDEs. Before long, models could complete a function body from its docstring. The launch of Claude Code brought agents into the mainstream and enabled developers to pair-program with Claude. But each of these products operates under the assumption that a user defines a task, an LLM runs for a few seconds or minutes and returns an answer, and then the user provides a follow-up.

Agent 团队展示了自主实现整个复杂项目的可能性。这让我们这些工具的使用者，可以对自己的目标更有野心。

> Agent teams show the possibility of implementing entire, complex projects autonomously. This allows us, as users of these tools, to become more ambitious with our goals.

我们仍处于早期，完全自主的开发伴随着真实风险。当人类在开发过程中与 Claude 坐在一起时，他们可以确保质量一致，并实时发现错误。对于自主系统，很容易看到测试通过就假定工作已经完成，而事实很少如此。我过去从事渗透测试，利用大型公司所产产品中的漏洞，而程序员部署他们从未亲自验证过的软件，这一想法确实令人担忧。

> We are still early, and fully autonomous development comes with real risks. When a human sits with Claude during development, they can ensure consistent quality and catch errors in real time. For autonomous systems, it is easy to see tests pass and assume the job is done, when this is rarely the case. I used to work in penetration testing, exploiting vulnerabilities in products produced by large companies, and the thought of programmers deploying software they’ve never personally verified is a real concern.

因此，虽然这项实验让我兴奋，它也让我感到不安。构建这个编译器是我最近最有乐趣的事情之一，但我没想到早在 2026 年这么早的时候，这会变得几乎可能。语言模型以及我们用来与它们交互的脚手架的快速进步，打开了编写海量新代码的大门。我预期正面应用会超过负面应用，但我们正在进入一个新世界，需要新的策略才能安全地穿行其中。

> So, while this experiment excites me, it also leaves me feeling uneasy. Building this compiler has been some of the most fun I’ve had recently, but I did not expect this to be anywhere near possible so early in 2026. The rapid progress in both language models and the scaffolds we use to interact with them opens the door to writing an enormous amount of new code. I expect the positive applications to outweigh the negative, but we’re entering a new world which will require new strategies to navigate safely.

## 致谢

> Acknowledgments

特别感谢 Josef Bacik、Edwin Chen、Bernardo Meurer Costa、Jake Eaton、Dan Kelley、Felix Klock、Jannet Park、Steve Weis，以及 Anthropic 内部许多其他人的协助与贡献。

> Special thanks to Josef Bacik, Edwin Chen, Bernardo Meurer Costa, Jake Eaton, Dan Kelley, Felix Klock, Jannet Park, Steve Weis, and many other people across Anthropic for their assistance and contributions.
