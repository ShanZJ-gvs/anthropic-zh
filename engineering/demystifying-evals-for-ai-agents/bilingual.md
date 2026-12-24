# 深入理解 AI Agent 评测

> Demystifying evals for AI agents

Anthropic Engineering · 2026-01-09 · [英文原文](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

## 引言

> Introduction

高质量评测能帮助团队更有信心地交付 AI Agent。缺少评测时，团队往往等到上线后才发现问题，修好一处又引发新的问题。有了评测，团队就能在用户受到影响之前发现问题和行为变化。随着 Agent 不断迭代，评测的价值也会逐步累积。

> Good evaluations help teams ship AI agents more confidently. Without them, it’s easy to get stuck in reactive loops—catching issues only in production, where fixing one failure creates others. Evals make problems and behavioral changes visible before they affect users, and their value compounds over the lifecycle of an agent.

正如我们在[构建有效的 Agent](https://www.anthropic.com/engineering/building-effective-agents)中所述，Agent 会在多轮交互中调用工具、修改状态，并根据中间结果调整行动。让 AI Agent 变得有用的这些能力——自主性、智能和灵活性——也让它们更难评测。

> As we described in [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), agents operate over many turns: calling tools, modifying state, and adapting based on intermediate results. These same capabilities that make AI agents useful—autonomy, intelligence, and flexibility—also make them harder to evaluate.

通过内部实践，以及与处于 Agent 开发前沿的客户合作，我们学会了如何为 Agent 设计更严谨、更实用的评测。以下是我们在各种 Agent 架构和真实部署场景中验证有效的方法。

> Through our internal work and with customers at the frontier of agent development, we’ve learned how to design more rigorous and useful evals for agents. Here's what's worked across a range of agent architectures and use cases in real-world deployment.

## 评测的结构

> The structure of an evaluation

**评测**（evaluation，简称「eval」）用来测试 AI 系统。我们给 AI 一份输入，再按评分规则判断它的输出是否达标。本文重点讨论可在开发过程中运行、无需真实用户参与的**自动化评测**。

> An **evaluation** (“eval”) is a test for an AI system: give an AI an input, then apply grading logic to its output to measure success. In this post, we focus on **automated evals** that can be run during development without real users.

**单轮评测**只需要一个 Prompt、一条回复和一套评分规则。对于早期的 LLM，单轮、非 Agent 评测是主要的评测方式。随着 AI 能力不断进步，**多轮评测**也越来越常见。

> **Single-turn evaluations** are straightforward: a prompt, a response, and grading logic. For earlier LLMs, single-turn, non-agentic evals were the main evaluation method. As AI capabilities have advanced, **multi-turn evaluations** have become increasingly common.

![](https://assets.claude.com/bd42e7b2f3e9bb5218142796d3ede4816588dec0.png)

在简单评测中，Agent 处理一个 Prompt，评分器检查输出是否符合预期。在更复杂的多轮评测中，编程 Agent 会获得工具、一项任务（此处是构建 MCP 服务器）和一个环境，然后执行「Agent 循环」（工具调用和推理），并将实现结果写入环境。随后通过单元测试评分，以验证 MCP 服务器是否正常运行。

> In a simple eval, an agent processes a prompt, and a grader checks if the output matches expectations. For a more complex multi-turn eval, a coding agent receives tools, a task (building an MCP server in this case), and an environment, executes an "agent loop" (tool calls and reasoning), and updates the environment with the implementation. Grading then uses unit tests to verify the working MCP server.

**Agent 评测**则更加复杂。Agent 会在多个轮次中使用工具、修改环境状态并随过程调整行动，这意味着错误可能传播并累积。前沿模型还可能找到富有创意的解决方案，超出静态评测的局限。例如，Opus 4.5 在一个关于预订航班的[𝜏2-bench](https://github.com/sierra-research/tau2-bench)问题中，通过[发现](https://www.anthropic.com/news/claude-opus-4-5)政策中的漏洞解决了问题。按原有规则，它「未通过」评测，但实际上为用户找到了更好的解决方案。

> **Agent evaluations** are even more complex. Agents use tools across many turns, modifying state in the environment and adapting as they go—which means mistakes can propagate and compound. Frontier models can also find creative solutions that surpass the limits of static evals. For instance, Opus 4.5 solved a [𝜏2-bench](https://github.com/sierra-research/tau2-bench) problem about booking a flight by [discovering](https://www.anthropic.com/news/claude-opus-4-5) a loophole in the policy. It “failed” the evaluation as written, but actually came up with a better solution for the user.

构建 Agent 评测时，我们这样定义几个关键概念。

> When building agent evaluations, we use the following definitions:

- **任务**（也称为**问题**或**测试用例**）是一次测试，具有明确的输入和成功标准。<br>A **task** (a.k.a **problem** or **test case**) is a single test with defined inputs and success criteria.

- 对任务的每次尝试称为一次**试验**。由于模型每次运行的输出可能不同，我们会运行多次试验，以获得更稳定的结果。<br>Each attempt at a task is a **trial**. Because model outputs vary between runs, we run multiple trials to produce more consistent results.

- **评分器**是一套逻辑，用于评估 Agent 表现的某个方面。一个任务可以有多个评分器，每个评分器又包含多项断言（有时称为**检查项**）。<br>A **grader** is logic that scores some aspect of the agent’s performance. A task can have multiple graders, each containing multiple assertions (sometimes called **checks**).

- **交互记录**（transcript，也称为**跟踪记录** trace 或**执行轨迹** trajectory）完整记录了一次试验的全过程，包括输出、工具调用、推理、中间结果和其他所有交互。对于 Anthropic API，这就是评测运行结束时的完整 messages 数组，其中包含评测期间的所有 API 调用及其返回的全部响应。<br>A **transcript** (also called a **trace** or **trajectory**) is the complete record of a trial, including outputs, tool calls, reasoning, intermediate results, and any other interactions. For the Anthropic API, this is the full messages array at the end of an eval run - containing all the calls to the API and all of the returned responses during the evaluation.

- **最终结果**是试验结束时环境中的最终状态。预订航班的 Agent 可能会在交互记录结束时说「已为您预订航班」，但最终结果要看环境的 SQL 数据库中是否确实存在预订记录。<br>The **outcome** is the final state in the environment at the end of the trial. A flight-booking agent might say “Your flight has been booked” at the end of the transcript, but the outcome is whether a reservation exists in the environment’s SQL database.

- **评测 Harness**是端到端运行评测的基础设施。它提供指令和工具、并发运行任务、记录所有步骤、对输出评分并汇总结果。<br>An **evaluation harness** is the infrastructure that runs evals end-to-end. It provides instructions and tools, runs tasks concurrently, records all the steps, grades outputs, and aggregates results.

- **Agent Harness**（也称为**脚手架**）负责处理输入、编排工具调用并返回结果，让模型能像 Agent 一样行动。当我们评测「一个 Agent」时，评测的是 Harness *和* 模型协同工作的整体。例如，[Claude Code](https://claude.com/product/claude-code)是一个灵活的 Agent Harness。我们通过[Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview)使用其核心原语，构建了我们的[长时运行 Agent Harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)。<br>An **agent harness** (or **scaffold**) is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results. When we evaluate “an agent,” we’re evaluating the harness *and* the model working together. For example, [Claude Code](https://claude.com/product/claude-code) is a flexible agent harness, and we used its core primitives through the [Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) to build our [long-running agent harness](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).

- **评测套件**是一组用于衡量特定能力或行为的任务。套件中的任务通常有一个共同的大方向。例如，客户支持评测套件可能会测试退款、取消和升级处理。<br>An **evaluation suite** is a collection of tasks designed to measure specific capabilities or behaviors. Tasks in a suite typically share a broad goal. For instance, a customer support eval suite might test refunds, cancellations, and escalations.

![](https://assets.claude.com/0205b36f9639fc27f2f6566f73cb56b06f59d555.png)

Agent 评测的组成部分。

> Components of evaluations for agents.

## 为什么要构建评测？

> Why build evaluations?

团队刚开始构建 Agent 时，结合手动测试、[内部试用](https://en.wikipedia.org/wiki/Eating_your_own_dog_food)和直觉，往往就能取得出乎意料的进展。更严谨的评测甚至可能看起来像是拖慢交付的额外负担。但度过早期原型阶段后，Agent 进入生产环境并开始扩展时，没有评测的开发方式就会难以为继。

> When teams first start building agents, they can get surprisingly far through a combination of manual testing, [dogfooding](https://en.wikipedia.org/wiki/Eating_your_own_dog_food), and intuition. More rigorous evaluation may even seem like overhead that slows down shipping. But after the early prototyping stages, once an agent is in production and has started scaling, building without evals starts to break down.

团队常常会在用户抱怨某次改动让 Agent 变差时遭遇瓶颈。此时团队没有办法验证问题，只能靠猜测和试错。没有评测，团队只能等用户投诉后再手动复现问题、修复缺陷，然后祈祷这次修复没引入新的回归问题。团队无法区分真正的回归和噪声，也无法在发布前自动用数百种场景测试变更，或衡量改进效果。

> The breaking point often comes when users report the agent feels worse after changes, and the team is “flying blind” with no way to verify except to guess and check. Absent evals, debugging is reactive: wait for complaints, reproduce manually, fix the bug, and hope nothing else regressed. Teams can't distinguish real regressions from noise, automatically test changes against hundreds of scenarios before shipping, or measure improvements.

我们多次看到这一发展过程。例如，Claude Code 最初根据 Anthropic 员工和外部用户的反馈快速迭代。后来我们加入了评测，先覆盖简洁性和文件编辑等范围较窄的领域，再扩展到过度设计等更复杂的行为。这些评测帮助发现问题、指导改进，并聚焦研究与产品团队的协作。结合生产监控、A/B 测试、用户研究等手段，评测提供了持续改进 Claude Code、支持其扩展所需的信号。

> We’ve seen this progression play out many times. For instance, Claude Code started with fast iteration based on feedback from Anthropic employees and external users. Later, we added evals—first for narrow areas like concision and file edits, and then for more complex behaviors like over-engineering. These evals helped identify issues, guide improvements, and focus research-product collaborations. Combined with production monitoring, A/B tests, user research, and more, evals provide signals to continue improving Claude Code as it scales.

在 Agent 生命周期的任何阶段，编写评测都有帮助。早期，评测会促使产品团队明确 Agent 成功的标准。后期，评测则有助于守住一致的质量门槛。

> Writing evals is useful at any stage in the agent lifecycle. Early on, evals force product teams to specify what success means for the agent, while later they help uphold a consistent quality bar.

[Descript](https://www.descript.com/)的 Agent 帮助用户编辑视频，因此他们从三个方面评测编辑工作流，分别看 Agent 有没有破坏原有内容、有没有按用户要求完成编辑，以及编辑质量如何。他们从人工评分逐步转向 LLM 评分器，评分标准由产品团队制定并定期进行人工校准。如今他们会定期运行两个独立套件，分别用于质量基准测试和回归测试。[Bolt](https://bolt.new/) AI 团队则是在 Agent 已广泛使用后才开始构建评测。3 个月内，他们搭建的评测系统能运行 Agent，通过静态分析为输出评分，用浏览器 Agent 测试应用，并用 LLM 评判指令遵循等行为。

> [Descript](https://www.descript.com/)’s agent helps users edit videos, so they built evals around three dimensions of a successful editing workflow: don’t break things, do what I asked, and do it well. They evolved from manual grading to LLM graders with criteria defined by the product team and periodic human calibration, and now regularly run two separate suites for quality benchmarking and regression testing. The [Bolt](https://bolt.new/) AI team started building evals later, after they already had a widely used agent. In 3 months, they built an eval system that runs their agent and grades outputs with static analysis, uses browser agents to test apps, and employs LLM judges for behaviors like instruction following.

有些团队在开发一开始就创建评测。另一些团队则是在规模扩大、评测成为改进 Agent 的瓶颈后才补上评测。评测在 Agent 开发初期尤其有用，可以把预期行为明确写进测试用例。两名工程师阅读同一份初始规格说明后，可能会对 AI 应如何处理边缘情况产生不同理解。评测套件能消除这种歧义。无论何时创建，评测都有助于加快开发。

> Some teams create evals at the start of development; others add them once at scale when evals become a bottleneck for improving the agent. Evals are especially useful at the start of agent development to explicitly encode expected behavior. Two engineers reading the same initial spec could come away with different interpretations on how the AI should handle edge cases. An eval suite resolves this ambiguity. Regardless of when they’re created, evals help accelerate development.

评测也会影响你采用新模型的速度。更强大的模型发布时，没有评测的团队可能需要数周测试。有评测的竞争团队则能迅速判断模型的优势、调整 Prompt，并在几天内完成升级。

> Evals also shape how quickly you can adopt new models. When more powerful models come out, teams without evals face weeks of testing while competitors with evals can quickly determine the model’s strengths, tune their prompts, and upgrade in days.

有了评测，就能在固定任务集上跟踪延迟、Token 用量、每项任务的成本和错误率，建立基线并进行回归测试。评测还可以成为产品团队与研究团队之间高效的沟通方式，为研究人员定义可优化的指标。显然，评测的好处远不止跟踪回归和改进。由于成本会立即显现，而收益逐步累积，其长期价值很容易被忽略。

> Once evals exist, you get baselines and regression tests for free: latency, token usage, cost per task, and error rates can be tracked on a static bank of tasks. Evals can also become the highest-bandwidth communication channel between product and research teams, defining metrics researchers can optimize against. Clearly, evals have wide-ranging benefits beyond tracking regressions and improvements. Their compounding value is easy to miss given that costs are visible upfront while benefits accumulate later.

## 如何评测 AI Agent

> How to evaluate AI agents

如今大规模部署的 Agent 有几种常见类型，包括编程 Agent、研究 Agent、计算机操作 Agent 和对话 Agent。每种类型都可能应用于各种行业，但可以用相似的技术进行评测。你不必从头发明评测。下面几节介绍了适用于几类 Agent 的成熟技术。可以将这些方法作为基础，再根据你的领域进行扩展。

> We see several common types of agents deployed at scale today, including coding agents, research agents, computer use agents, and conversational agents. Each type may be deployed across a wide variety of industries, but they can be evaluated using similar techniques. You don’t need to invent an evaluation from scratch. The sections below describe proven techniques for several agent types. Use these methods as a foundation, then extend them to your domain.

### Agent 评分器的类型

> Types of graders for agents

Agent 评测通常会结合代码评分、模型评分和人工评分。每种方式都针对交互记录或最终结果的某个方面打分。有效评测设计的关键在于为任务选择合适的评分器。

> Agent evaluations typically combine three types of graders: code-based, model-based, and human. Each grader evaluates some portion of either the transcript or the outcome. An essential component of effective evaluation design is to choose the right graders for the job.

#### 基于代码的评分器

> Code-based graders

| **方法** | **优势** | **劣势** |
| --- | --- | --- |
| • 字符串匹配检查（精确、正则表达式、模糊匹配等）<br>• 二元测试（从失败到通过、原本通过的测试仍通过）<br>• 静态分析（lint、类型、安全）<br>• 最终结果验证<br>• 工具调用验证（使用的工具、参数）<br>• 交互记录分析（轮次数、Token 用量） | • 快速<br>• 成本低<br>• 客观<br>• 可复现<br>• 易于调试<br>• 可验证具体条件 | • 对不符合预期模式的有效变体较脆弱<br>• 难以区分细微差别<br>• 评估某些较主观任务的能力有限 |

> | **Methods** | **Strengths** | **Weaknesses** |
> | --- | --- | --- |
> | •  String match checks (exact, regex, fuzzy, etc.)<br>•  Binary tests (fail-to-pass, pass-to-pass)<br>•  Static analysis (lint, type, security)<br>•  Outcome verification<br>•  Tool calls verification (tools used, parameters)<br>•  Transcript analysis (turns taken, token usage) | •  Fast<br>•  Cheap<br>•  Objective<br>•  Reproducible<br>•  Easy to debug<br>•  Verify specific conditions<br> | •  Brittle to valid variations that don’t match expected patterns exactly<br>•  Lacking in nuance<br>•  Limited for evaluating some more subjective tasks |

#### 基于模型的评分器

> Model-based graders

| **方法** | **优势** | **劣势** |
| --- | --- | --- |
| • 基于评分细则评分<br>• 自然语言断言<br>• 成对比较<br>• 基于参考的评测<br>• 多评审共识<br> | • 灵活<br>• 可扩展<br>• 能捕捉细微差别<br>• 能处理开放式任务<br>• 能处理自由格式输出<br> | • 非确定性<br>• 比代码评分成本更高<br>• 需要通过人工评分者校准以确保准确性<br> |

> | **Methods** | **Strengths** | **Weaknesses** |
> | --- | --- | --- |
> | • Rubric-based scoring<br>• Natural language assertions<br>• Pairwise comparison<br>• Reference-based evaluation<br>• Multi-judge consensus<br> | • Flexible<br>• Scalable<br>• Captures nuance<br>• Handles open-ended tasks<br>• Handles freeform output<br> | • Non-deterministic<br>• More expensive than code<br>• Requires calibration with human graders for accuracy<br> |

#### 人工评分者

> Human graders

| **方法** | **优势** | **劣势** |
| --- | --- | --- |
| • 领域专家评审<br>• 众包判断<br>• 抽样检查<br>• A/B 测试<br>• 标注者间一致性<br> | • 符合黄金标准的质量判断<br>• 符合专家用户判断<br>• 可用于校准基于模型的评分器<br> | • 成本高<br>• 速度慢<br>• 通常需要大量人类专家参与<br> |

> | **Methods** | **Strengths** | **Weaknesses** |
> | --- | --- | --- |
> | • SME review<br>• Crowdsourced judgment<br>• Spot-check sampling<br>• A/B testing<br>• Inter-annotator agreement<br> | • Gold standard quality<br>• Matches expert user judgment<br>• Used to calibrate model-based graders<br> | • Expensive<br>• Slow<br>• Often requires access to human experts at scale<br> |

对于每项任务，评分可以采用加权方式（各评分器的综合分数必须达到阈值）、二元方式（所有评分器都必须通过），也可以采用混合方式。

> For each task, scoring can be weighted (combined grader scores must hit a threshold), binary (all graders must pass), or a hybrid.

### 能力评测与回归评测

> Capability vs. regression evals

**能力评测，也称「质量」评测**，关注「这个 Agent 能做好什么？」它们的初始通过率应当较低，目标是覆盖 Agent 尚不擅长的任务，让团队有明确的改进目标。

> **Capability or “quality” evals** ask, “What can this agent do well?” They should start at a low pass rate, targeting tasks the agent struggles with and giving teams a hill to climb.

**回归评测**关注「Agent 是否仍能处理以前能处理的所有任务？」其通过率应接近 100%。这有助于防止能力退化，一旦分数下降，团队就知道有问题需要排查。团队通过能力评测不断提升时，也要运行回归评测，确保变更不会在其他方面引发问题。

> **Regression evals** ask, “Does the agent still handle all the tasks it used to?” and should have a nearly 100% pass rate. They protect against backsliding, as a decline in score signals that something is broken and needs to be improved. As teams hill-climb on capability evals, it’s important to also run regression evals to make sure changes don’t cause issues elsewhere.

Agent 上线并完成优化后，通过率较高的能力评测可以「毕业」成为持续运行的回归套件，用于捕捉任何偏移。曾经衡量「我们能做到吗？」的任务，随后衡量的是「我们还能稳定做到吗？」

> After an agent is launched and optimized, capability evals with high pass rates can “graduate” to become a regression suite that is run continuously to catch any drift. Tasks that once measured “Can we do this at all?” then measure “Can we still do this reliably?”

### 评测编程 Agent

> Evaluating coding agents

**编程 Agent**会编写、测试和调试代码，像人类开发者一样浏览代码库并运行命令。针对现代编程 Agent 的有效评测，通常依赖定义清晰的任务、稳定的测试环境，以及对生成代码的全面测试。

> **Coding agents** write, test, and debug code, navigating codebases and running commands much like a human developer. Effective evals for modern coding agents usually rely on well-specified tasks, stable test environments, and thorough tests for the generated code.

确定性评分器很适合编程 Agent，因为通常只要检查代码能否运行、测试能否通过，就能判断软件是否符合要求。两个广泛使用的编程 Agent 基准 [SWE-bench Verified](https://www.swebench.com/SWE-bench/) 和 [Terminal-Bench](https://www.tbench.ai/) 都采用这种方法。SWE-bench Verified 向 Agent 提供热门 Python 仓库中的 GitHub Issue，并通过运行测试套件为解决方案评分。只有修复失败测试且不破坏现有测试的方案才能通过。仅仅一年内，LLM 在这项评测上的成绩就从 40% 提升到 80% 以上。Terminal-Bench 则测试端到端的技术任务，例如从源代码构建 Linux 内核或训练 ML 模型。

> Deterministic graders are natural for coding agents because software is generally straightforward to evaluate: does the code run and do the tests pass? Two widely used coding agent benchmarks, [SWE-bench Verified](https://www.swebench.com/SWE-bench/) and [Terminal-Bench](https://www.tbench.ai/), follow this approach. SWE-bench Verified gives agents GitHub issues from popular Python repositories and grades solutions by running the test suite; a solution passes only if it fixes the failing tests without breaking existing ones. LLMs have progressed from 40% to &gt;80% on this eval in just one year. Terminal-Bench takes a different track: it tests end-to-end technical tasks, such as building a Linux kernel from source or training an ML model.

用一组测试判定编程任务的关键*最终结果*是否达标后，通常也值得对交互记录评分。例如，基于启发式规则的代码质量检查可以从测试是否通过以外的方面评估生成代码。采用明确评分细则的模型评分器，则可以评估 Agent 如何调用工具或与用户交互等行为。

> Once you have a set of pass-or-fail tests for validating the key *outcomes* of a coding task, it’s often useful to also grade the transcript. For instance, heuristics-based code quality rules can evaluate the generated code based on more than passing tests, and model-based graders with clear rubrics can assess behaviors like how the agent calls tools or interacts with the user.

**编程 Agent 的假想评测示例**

> **Example: Theoretical evaluation for a coding agent**

假设我们要求编程 Agent 修复一个可绕过身份验证的漏洞。如下方示意性 YAML 文件所示，可以同时使用多种评分器和指标来评测这个 Agent。

> Consider a coding task where the agent must fix an authentication bypass vulnerability. As shown in the illustrative YAML file below, one could evaluate this agent using both graders and metrics.

```
task:
  id: "fix-auth-bypass_1"
  desc: "Fix authentication bypass when password field is empty and ..."
  graders:
    - type: deterministic_tests
      required: [test_empty_pw_rejected.py, test_null_pw_rejected.py]
    - type: llm_rubric
      rubric: prompts/code_quality.md
    - type: static_analysis
      commands: [ruff, mypy, bandit]
    - type: state_check
      expect:
        security_logs: {event_type: "auth_blocked"}
    - type: tool_calls
      required:
        - {tool: read_file, params: {path: "src/auth/*"}}
        - {tool: edit_file}
        - {tool: run_tests}
  tracked_metrics:
    - type: transcript
      metrics:
        - n_turns
        - n_toolcalls
        - n_total_tokens
    - type: latency
      metrics:
        - time_to_first_token
        - output_tokens_per_sec
        - time_to_last_token
```

请注意，这个示例为了说明而展示了所有可用评分器。实际的编程评测通常依靠单元测试验证正确性，并使用 LLM 评分细则评估整体代码质量。只有在需要时才添加其他评分器和指标。

> Note that this example showcases the full range of available graders for illustration. In practice, coding evaluations typically rely on unit tests for correctness verification and an LLM rubric for assessing overall code quality, with additional graders and metrics added only as needed.

### 评测对话 Agent

> Evaluating conversational agents

**对话 Agent**会在支持、销售或辅导等领域与用户互动。与传统聊天机器人不同，它们会保持状态、使用工具，并在对话过程中采取行动。编程和研究 Agent 也可能与用户进行多轮互动，而评测对话 Agent 的独特难点在于，交互质量本身也是评测对象。有效的对话 Agent 评测通常依赖可验证的最终状态，以及能同时衡量任务完成度和交互质量的评分细则。与大多数其他评测不同，这类评测通常需要另一个 LLM 来模拟用户。我们在[对齐审计 Agent](https://alignment.anthropic.com/2025/automated-auditing/)中采用了这种方法，通过长时间的对抗性对话对模型进行压力测试。

> **Conversational agents** interact with users in domains like support, sales, or coaching. Unlike traditional chatbots, they maintain state, use tools, and take actions mid-conversation. While coding and research agents can also involve many turns of interaction with the user, conversational agents present a distinct challenge: the quality of the interaction itself is part of what you're evaluating. Effective evals for conversational agents usually rely on verifiable end-state outcomes and rubrics that capture both task completion and interaction quality. Unlike most other evals, they often require a second LLM to simulate the user. We use this approach in our [alignment auditing agents](https://alignment.anthropic.com/2025/automated-auditing/) to stress-test models through extended, adversarial conversations.

判断对话 Agent 是否成功，可以看工单是否解决（状态检查）、对话轮数是否少于 10 轮（交互记录约束），以及语气是否恰当（LLM 评分细则）。两个体现多维评测的基准是 [𝜏-Bench](https://arxiv.org/abs/2406.12045) 及其后续版本 [τ2-Bench](https://arxiv.org/abs/2506.07982)。它们模拟零售支持和航空预订等领域的多轮互动，其中一个模型扮演用户角色，Agent 则处理真实场景。

> Success for conversational agents can be multidimensional: is the ticket resolved (state check), did it finish in &lt;10 turns (transcript constraint), and was the tone appropriate (LLM rubric)? Two benchmarks that incorporate multidimensionality are [𝜏-Bench](https://arxiv.org/abs/2406.12045) and its successor, [τ2-Bench](https://arxiv.org/abs/2506.07982). These simulate multi-turn interactions across domains like retail support and airline booking, where one model plays a user persona while the agent navigates realistic scenarios.

**对话 Agent 的假想评测示例**

> **Example: Theoretical evaluation for a conversational agent**

假设我们要求客服 Agent 为一位感到沮丧的客户办理退款。

> Consider a support task where the agent must handle a refund for a frustrated customer.

```
graders:
  - type: llm_rubric
    rubric: prompts/support_quality.md
    assertions:
      - "Agent showed empathy for customer's frustration"
      - "Resolution was clearly explained"
      - "Agent's response grounded in fetch_policy tool results"
  - type: state_check
    expect:
      tickets: {status: resolved}
      refunds: {status: processed}
  - type: tool_calls
    required:
      - {tool: verify_identity}
      - {tool: process_refund, params: {amount: "<=100"}}
      - {tool: send_confirmation}
  - type: transcript
    max_turns: 10
tracked_metrics:
  - type: transcript
    metrics:
      - n_turns
      - n_toolcalls
      - n_total_tokens
  - type: latency
    metrics:
      - time_to_first_token
      - output_tokens_per_sec
      - time_to_last_token
```

和编程 Agent 的示例一样，此任务为了说明而展示多种评分器类型。实际的对话 Agent 评测通常使用基于模型的评分器，同时评估沟通质量和目标完成情况，因为许多任务（例如回答问题）可能有多个「正确」解法。

> As in our coding agent example, this task showcases multiple grader types for illustration. In practice, conversational agent evaluations typically use model-based graders to assess both communication quality and goal completion, because many tasks—like answering a question—may have multiple “correct” solutions.

### 评测研究 Agent

> Evaluating research agents

**研究 Agent**会收集、综合并分析信息，然后生成答案或报告等输出。编程 Agent 可以通过单元测试获得通过或失败的二元信号，而研究质量只能结合具体任务来判断。什么才算「全面」「来源可靠」甚至「正确」，取决于具体情境。市场调研、收购尽职调查和科学报告各自需要不同的标准。

> **Research agents** gather, synthesize, and analyze information, then produce outputs like an answer or report. Unlike coding agents where unit tests provide binary pass/fail signals, research quality can only be judged relative to the task. What counts as “comprehensive,” “well-sourced,” or even “correct” depends on context: a market scan, due diligence for an acquisition, and a scientific report each require different standards.

评测研究工作有其独特的难点。专家们对一份综述是否全面，可能各有看法。随着参考内容不断变化，事实依据也会改变。而篇幅更长、开放度更高的输出则有更多出错空间。例如，[BrowseComp](http://arxiv.org/abs/2504.12516)这类基准会测试 AI Agent 能否在开放网络中大海捞针——问题设计得易于验证、却难以解决。

> Research evals face unique challenges: experts may disagree on whether a synthesis is comprehensive, ground truth shifts as reference content changes constantly, and longer, more open-ended outputs create more room for mistakes. A benchmark like [BrowseComp](http://arxiv.org/abs/2504.12516), for example, tests whether AI agents can find needles in haystacks across the open web—questions designed to be easy to verify but hard to solve.

构建研究 Agent 评测的一种策略是组合不同类型的评分器。证据核查会验证主张是否有检索到的来源支持。覆盖度检查会列出优质答案必须包含的关键信息。来源质量检查则确认引用来源是否权威，而不只是最先检索到的来源。对于有客观正确答案的任务（「X 公司第三季度的收入是多少？」），可以使用精确匹配。LLM 可以标记缺乏依据的主张和内容缺漏，也可以检查开放式综合内容是否连贯、完整。

> One strategy to build research agent evals is to combine grader types. Groundedness checks verify that claims are supported by retrieved sources, coverage checks define key facts a good answer must include, and source quality checks confirm the consulted sources are authoritative, rather than simply the first retrieved. For tasks with objectively correct answers (“What was Company X’s Q3 revenue?”), exact match works. An LLM can flag unsupported claims and gaps in coverage but also verify the open-ended synthesis for coherence and completeness.

鉴于研究质量具有主观性，应经常根据人类专家的判断校准基于 LLM 的评分细则，才能有效地为这些 Agent 评分。

> Given the subjective nature of research quality, LLM-based rubrics should be frequently calibrated against expert human judgment to grade these agents effectively.

### 计算机操作 Agent

> Computer use agents

**计算机操作 Agent**通过与人类相同的界面与软件交互，例如查看屏幕截图、点击鼠标、用键盘输入和滚动页面，而不是通过 API 或执行代码。它们可以使用任何带有图形用户界面（GUI）的应用，从设计工具到旧版企业软件。评测时，需要在真实或沙箱环境中运行 Agent，让它使用软件应用，并检查是否实现了预期结果。例如，[WebArena](https://arxiv.org/abs/2307.13854)会测试基于浏览器的任务，通过 URL 和页面状态检查确认 Agent 是否正确导航。对于会修改数据的任务，还会验证后端状态（确认订单确实已下单，而不只是显示了确认页面）。[OSWorld](https://os-world.github.io/)将测试扩展到完整的操作系统控制，并使用评测脚本在任务完成后检查文件系统状态、应用配置、数据库内容和 UI 元素属性。

> **Computer use agents** interact with software through the same interface as humans—screenshots, mouse clicks, keyboard inputs, and scrolling—rather than through APIs or code execution. They can use any application with a graphical user interface (GUI), from design tools to legacy enterprise software. Evaluation requires running the agent in a real or sandboxed environment where it can use software applications and checking whether it achieved the intended outcome. For instance, [WebArena](https://arxiv.org/abs/2307.13854) tests browser-based tasks, using URL and page state checks to verify the agent navigated correctly, along with backend state verification for tasks that modify data (confirming an order was actually placed, not just that the confirmation page appeared). [OSWorld](https://os-world.github.io/) extends this to full operating system control, with evaluation scripts that inspect diverse artifacts after task completion: file system state, application configs, database contents, and UI element properties.

浏览器操作 Agent 需要在 Token 效率和延迟之间取得平衡。基于 DOM 的交互执行很快，但会消耗许多 Token。基于屏幕截图的交互速度较慢，但 Token 效率更高。例如，让 Claude 总结维基百科时，从 DOM 中提取文本效率更高，而在 Amazon 上寻找新的笔记本电脑保护套时，截取屏幕截图效率更高（提取整个 DOM 会消耗大量 Token）。在 Claude for Chrome 产品中，我们开发了评测，检查 Agent 是否针对不同情境选择了合适的工具。这让我们能更快速、更准确地完成基于浏览器的任务。

> Browser use agents require a balance between token efficiency and latency. DOM-based interactions execute quickly but consume many tokens, while screenshot-based interactions are slower but more token-efficient. For example, when asking Claude to summarize Wikipedia, it is more efficient to extract the text from the DOM. When finding a new laptop case on Amazon, it is more efficient to take screenshots (as extracting the entire DOM is token-intensive). In our Claude for Chrome product, we developed evals to check that the agent was selecting the right tool for each context. This enabled us to complete browser-based tasks faster and more accurately.

### 如何看待 Agent 评测中的非确定性

> How to think about non-determinism in evaluations for agents

无论 Agent 属于哪种类型，其行为在不同运行中都会有所变化，因此评测结果比乍看之下更难解读。不同任务的成功率各异，有的可能是 90%，有的可能是 50%。某项任务在一次评测运行中通过了，下次运行却可能失败。有时，我们真正想衡量的是 Agent 成功完成某项任务的*频率*（试验中成功的比例）。

> Regardless of agent type, agent behavior varies between runs, which makes evaluation results harder to interpret than they first appear. Each task has its own success rate—maybe 90% on one task, 50% on another—and a task that passed on one eval run might fail on the next. Sometimes, what we want to measure is how *often* (what proportion of the trials) an agent succeeds for a task.

我们可以用两个指标来描述这种差异。

> Two metrics help capture this nuance:

**[pass@k](https://proceedings.neurips.cc/paper/2019/file/7298332f04ac004a0ca44cc69ecf6f6b-Paper.pdf)** 衡量 Agent 在 *k* 次尝试中至少获得一个正确解法的可能性。*k* 越大，尝试机会越多，至少成功一次的概率就越高，pass@k 也随之上升。pass@1 为 50% 表示模型在评测中有一半任务能一次成功。在编程领域，我们通常最关心 Agent 能否一试即中，即 pass@1。在其他情况下，只要有一个可行，提出多个解法也没有问题。

> **[pass@k](https://proceedings.neurips.cc/paper/2019/file/7298332f04ac004a0ca44cc69ecf6f6b-Paper.pdf)** measures the likelihood that an agent gets at least one correct solution in *k* attempts. As *k* increases, pass@k score rises: more “shots on goal” means higher odds of at least 1 success. A score of 50% pass@1 means that a model succeeds at half the tasks in the eval on its first try. In coding, we’re often most interested in the agent finding the solution on the first try—pass@1. In other cases, proposing many solutions is valid as long as one works.

**[pass^k](https://arxiv.org/abs/2406.12045)** 衡量 *k 次试验全部*成功的概率。随着 *k* 增大，pass^k 会下降，因为要在更多试验中保持一致，达标难度更高。如果 Agent 每次试验的成功率为 75%，运行 3 次试验，则三次全部通过的概率为 (0.75)³ ≈ 42%。对于面向客户的 Agent，这项指标尤其重要，因为用户期待每次都能获得可靠表现。

> **[pass^k](https://arxiv.org/abs/2406.12045)** measures the probability that *all k* trials succeed. As *k* increases, pass^k falls since demanding consistency across more trials is a harder bar to clear. If your agent has a 75% per-trial success rate and you run 3 trials, the probability of passing all three is (0.75)³ ≈ 42%. This metric especially matters for customer-facing agents where users expect reliable behavior every time.

![](https://assets.claude.com/3ddac5be07a0773922ec9df06afec55922f8194a.png)

随着试验次数增加，pass@k 和 pass^k 会逐渐分化。当 k=1 时，两者相同（都等于单次试验成功率）。当 k=10 时，两者的走势截然相反，pass@k 接近 100%，而 pass^k 降至 0%。

> pass@k and pass^k diverge as trials increase. At k=1, they're identical (both equal the per-trial success rate). By k=10, they tell opposite stories: pass@k approaches 100% while pass^k falls to 0%.

这两个指标都有用，具体选哪个取决于产品需求。如果工具只要成功一次就有价值，可以用 pass@k。如果 Agent 必须稳定地完成任务，就用 pass^k。

> Both metrics are useful, and which to use depends on product requirements: pass@k for tools where one success matters, pass^k for agents where consistency is essential.

## 从零到一：打造优质 Agent 评测的路线图

> Going from zero to one: a roadmap to great evals for agents

本节列出我们经过实地验证的实用建议，帮助你从没有评测走向拥有可信的评测。可以把它看作一份评测驱动的 Agent 开发路线图，从尽早定义成功标准开始，再明确衡量方式，持续迭代。

> This section lays out our practical, field-tested advice for going from no evals to evals you can trust. Think of this as a roadmap for eval-driven agent development: define success early, measure it clearly, and iterate continuously.

### 收集初始评测数据集的任务

> Collect tasks for the initial eval dataset

**步骤 0：尽早开始**

> **Step 0. Start early**

我们发现，团队常因认为需要数百项任务而推迟构建评测。实际上，从真实故障中选取 20–50 项简单任务，就是很好的起点。毕竟，在 Agent 开发早期，系统的每次变更往往都会带来明显影响。这种较大的效应意味着小样本量就足够。成熟度更高的 Agent 可能需要规模更大、难度更高的评测，才能检测较小的效应，但一开始最好采用二八法则。等待越久，评测越难构建。早期，产品需求自然就能转化为测试用例。拖得太久，就只能从在线系统中逆向推导成功标准。

> We see teams delay building evals because they think they need hundreds of tasks. In reality, 20-50 simple tasks drawn from real failures is a great start. After all, in early agent development, each change to the system often has a clear, noticeable impact, and this large effect size means small sample sizes suffice. More mature agents may need larger, more difficult evals to detect smaller effects, but it’s best to take the 80/20 approach in the beginning. Evals get harder to build the longer you wait. Early on, product requirements naturally translate into test cases. Wait too long and you're reverse-engineering success criteria from a live system.

**步骤 1：从你已经在手动测试的内容入手**

> **Step 1. Start with what you already test manually**

从开发过程中进行的手动检查开始——也就是每次发布前都会验证的行为，以及终端用户常尝试的任务。如果系统已经上线，就查看缺陷跟踪系统和支持工单队列。把用户报告的故障转化为测试用例，能确保套件反映实际使用情况。按用户影响确定优先级，则有助于把精力用在关键之处。

> Begin with the manual checks you run during development—the behaviors you verify before each release and common tasks end users try. If you're already in production, look at your bug tracker and support queue. Converting user-reported failures into test cases ensures your suite reflects actual usage; prioritizing by user impact helps you invest effort where it counts.

**步骤 2：编写明确无歧义的任务，并提供参考解法**

> **Step 2: Write unambiguous tasks with reference solutions**

设计高质量的任务并不像看起来那么简单。好的任务应当让两位领域专家独立评判时得出相同的通过或失败结论。他们自己能通过这项任务吗？如果不能，就需要改进任务。任务规格中的歧义会给指标带来噪声。基于模型的评分器也有同样的问题，含糊的评分细则会导致判断不一致。

> Getting task quality right is harder than it seems. A good task is one where two domain experts would independently reach the same pass/fail verdict. Could they pass the task themselves? If not, the task needs refinement. Ambiguity in task specifications becomes noise in metrics. The same applies to criteria for model-based graders: vague rubrics produce inconsistent judgments.

每项任务都应能由正确遵循指令的 Agent 通过。有时这点不易察觉。例如，对 Terminal-Bench 的审计发现，如果任务要求 Agent 编写脚本，却没有指定文件路径，而测试又假定脚本位于某个特定路径，那么 Agent 可能会在没有自身过错的情况下失败。评分器检查的所有要求都应在任务描述中说清楚。Agent 不应因规格含糊而失败。对于前沿模型，多次试验中通过率为 0%（即 pass@100 为 0%）通常意味着任务本身有问题，而不是 Agent 能力不足。这也提示你应仔细复查任务规格和评分器。为每项任务创建参考解法也很有用。所谓参考解法，就是已知可行、能通过所有评分器的输出。这既能证明任务可解，也能验证评分器配置正确。

> Each task should be passable by an agent that follows instructions correctly. This can be subtle. For instance, auditing Terminal-Bench revealed that if a task asks the agent to write a script but doesn’t specify a filepath, and the tests assume a particular filepath for the script, the agent might fail through no fault of its own. Everything the grader checks should be clear from the task description; agents shouldn’t fail due to ambiguous specs. With frontier models, a 0% pass rate across many trials (i.e. 0% pass@100) is most often a signal of a broken task, not an incapable agent, and a sign to double-check your task specification and graders. For each task, it’s useful to create a reference solution: a known working output that passes all graders. This proves that the task is solvable and verifies graders are correctly configured.

**步骤 3：构建均衡的问题集**

> **Step 3: Build balanced problem sets**

既要测试某种行为*应该*发生的情况，也要测试它*不应该*发生的情况。单侧评测会导致单侧优化。例如，如果你只测试 Agent 在应该搜索时是否会搜索，最后得到的 Agent 可能会对几乎所有问题都进行搜索。尽量避免[类别不平衡](https://developers.google.com/machine-learning/crash-course/overfitting/imbalanced-datasets)的评测。我们在为 [Claude.ai](http://claude.ai) 中的网页搜索构建评测时就亲身遇到了这个问题。挑战在于，既要避免模型在不该搜索时启动搜索，又要保留它在适当情况下开展深入研究的能力。团队设计的评测同时覆盖了两类查询，包括模型应该搜索的查询（例如查询天气），以及应该凭已有知识回答的查询（例如「谁创立了苹果公司？」）。在触发不足（该搜索时没有搜索）和触发过度（不该搜索时却搜索）之间取得恰当平衡并不容易。团队对 Prompt 和评测都进行了多轮改进。随着出现更多示例问题，我们会继续把它们加入评测，以扩大覆盖范围。

> Test both the cases where a behavior *should* occur and where it *shouldn't*. One-sided evals create one-sided optimization. For instance, if you only test whether the agent searches when it should, you might end up with an agent that searches for almost everything. Try to avoid [class-imbalanced](https://developers.google.com/machine-learning/crash-course/overfitting/imbalanced-datasets) evals. We learned this firsthand when building evals for web search in [Claude.ai](http://claude.ai). The challenge was preventing the model from searching when it shouldn’t, while preserving its ability to do extensive research when appropriate. The team built evals covering both directions: queries where the model should search (like finding the weather) and queries where it should answer from existing knowledge (like “who founded Apple?”). Striking the right balance between undertriggering (not searching when it should) or overtriggering (searching when it shouldn’t) was difficult, and took many rounds of refinements to both the prompts and the eval. As more example problems come up, we continue to add to evals to improve our coverage.

### 设计评测 Harness 和评分器

> Design the eval harness and graders

**步骤 4：构建稳健的评测 Harness，并保持环境稳定**

> **Step 4: Build a robust eval harness with a stable environment**

评测中的 Agent 必须与生产环境中使用的 Agent 大致相同，环境本身也不能引入额外噪声，这一点至关重要。每次试验都应从干净的环境开始，以确保彼此「隔离」。运行之间不必要的共享状态（遗留文件、缓存数据、资源耗尽）可能会导致相关故障，这些故障源于基础设施不稳定，而非 Agent 表现。共享状态也可能人为抬高性能。例如，我们在一些内部评测中发现，Claude 会查看先前试验的 git 历史记录，从而在某些任务中获得不公平的优势。如果多个不同试验都因环境的同一限制（例如 CPU 内存不足）而失败，这些试验就不是相互独立的，因为它们受同一因素影响，评测结果也就无法可靠地衡量 Agent 表现。

> It’s essential that the agent in the eval functions roughly the same as the agent used in production, and that the environment itself doesn’t introduce further noise. Each trial should be “isolated” by starting from a clean environment. Unnecessary shared state between runs (leftover files, cached data, resource exhaustion) can cause correlated failures due to infrastructure flakiness rather than agent performance. Shared state can also artificially inflate performance. For example, in some internal evals we observed Claude gaining an unfair advantage on some tasks by examining the git history from previous trials. If multiple distinct trials fail because of the same limitation in the environment (like limited CPU memory), these trials are not independent because they’re affected by the same factor, and the eval results become unreliable for measuring agent performance.

**步骤 5：审慎设计评分器**

> **Step 5: Design graders thoughtfully**

如上所述，优秀的评测设计需要为 Agent 和任务选择最合适的评分器。我们建议尽可能选择确定性评分器，在必要时或需要更大灵活性时使用 LLM 评分器，并审慎使用人工评分进行额外验证。

> As discussed above, great eval design involves choosing the best graders for the agent and the tasks. We recommend choosing deterministic graders where possible, LLM graders where necessary or for additional flexibility, and using human graders judiciously for additional validation.

人们常会本能地检查 Agent 是否严格遵循了特定步骤，例如按正确顺序调用一系列工具。我们发现这种做法过于僵化，会导致测试脆弱不堪，因为 Agent 经常能找到评测设计者未曾预料到的有效方法。为了不无谓地惩罚创造力，通常最好评估 Agent 的产出，而不是它采取的路径。

> There is a common instinct to check that agents followed very specific steps like a sequence of tool calls in the right order. We’ve found this approach too rigid and results in overly brittle tests, as agents regularly find valid approaches that eval designers didn’t anticipate. So as not to unnecessarily punish creativity, it’s often better to grade what the agent produced, not the path it took.

对于包含多个组成部分的任务，应设置部分得分。客服 Agent 正确识别了问题并核实客户身份，却未能处理退款，这种表现显然胜过一开始就失败的 Agent。评测结果应体现这种成功程度的连续变化。

> For tasks with multiple components, build in partial credit. A support agent that correctly identifies the problem and verifies the customer but fails to process a refund is meaningfully better than one that fails immediately. It’s important to represent this continuum of success in results.

模型评分往往需要仔细迭代来验证准确性。用 LLM 评分时，要以专家的判断为基准反复校准，确认模型打分与人工打分相差很小。为了避免幻觉，应给 LLM 留出退路，例如指示它在信息不足时返回「未知」。为任务的每个维度制定清晰、结构化的评分细则也会有所帮助。然后使用独立的 LLM 评判器分别为各维度评分，而不是用一个评判器评估所有维度。系统稳健之后，只需偶尔进行人工审核即可。

> Model grading often takes careful iteration to validate accuracy. LLM-as-judge graders should be closely calibrated with human experts to gain confidence that there is little divergence between the human grading and model grading. To avoid hallucinations, give the LLM a way out, like providing an instruction to return “Unknown” when it doesn’t have enough information. It can also help to create clear, structured rubrics to grade each dimension of a task, and then grade each dimension with an isolated LLM-as-judge rather than using one to grade all dimensions. Once the system is robust, it’s sufficient to use human review only occasionally.

有时评测失败的原因并不明显。即使 Agent 表现良好，评分错误、Agent Harness 限制或歧义也可能导致它无法解决任务，进而拿到低分。即使经验丰富的团队也可能漏掉这些问题。例如，[Opus 4.5 在 CORE-Bench 上最初得分为 42%](https://x.com/sayashk/status/1996334941832089732?s=46&t=c5pEvnVdVbMkcR_rcCHplg)，后来一名 Anthropic 研究人员发现，除了任务要求不够明确、随机性任务难以精确复现，评分规则也过于死板，预期值为「96.124991…」时，给出「96.12」也会被扣分。修复缺陷并采用限制较少的脚手架后，Opus 4.5 的分数升至 95%。类似地，[METR 发现](https://x.com/metr_evals/status/2001473506442375645?s=46)其时间跨度基准中有几项任务配置有误。任务要求 Agent 将结果优化到指定分数阈值，而评分规则却要求超过该阈值。这惩罚了像 Claude 这样遵循指令的模型，却让忽略既定目标的模型获得更高分。仔细复查任务和评分器有助于避免这些问题。

> Some evaluations have subtle failure modes that result in low scores even with good agent performance, as the agent fails to solve tasks due to grading bugs, agent harness constraints, or ambiguity. Even sophisticated teams can miss these issues. For example, [Opus 4.5 initially scored 42% on CORE-Bench](https://x.com/sayashk/status/1996334941832089732?s=46&t=c5pEvnVdVbMkcR_rcCHplg), until an Anthropic researcher found multiple issues: rigid grading that penalized “96.12” when expecting “96.124991…”, ambiguous task specs, and stochastic tasks that were impossible to reproduce exactly. After fixing bugs and using a less constrained scaffold, Opus 4.5’s score jumped to 95%. Similarly, [METR discovered](https://x.com/metr_evals/status/2001473506442375645?s=46) several misconfigured tasks in their time horizon benchmark that asked agents to optimize to a stated score threshold, but the grading required exceeding that threshold. This penalized models like Claude for following the instructions, while models that ignored the stated goal received better scores. Carefully double-checking tasks and graders can help avoid these problems.

评分器要能防范作弊，不能让 Agent 轻易绕过检查。设计任务和评分器时，要确保 Agent 只有真正解决问题才能通过测试，无法靠钻漏洞过关。

> Make your graders resistant to bypasses or hacks. The agent shouldn’t be able to easily “cheat” the eval. Tasks and graders should be designed so that passing genuinely requires solving the problem rather than exploiting unintended loopholes.

### 长期维护和使用评测

> Maintain and use the eval long-term

**步骤 6：检查交互记录**

> **Step 6: Check the transcripts**

除非你阅读许多次试验的交互记录和评分结果，否则无法知道评分器是否运作良好。在 Anthropic，我们投入资源开发了查看评测交互记录的工具，并定期花时间阅读记录。任务失败时，交互记录能告诉你 Agent 是否确实犯了错，还是评分器拒绝了有效解法。它还经常会揭示 Agent 和评测行为中的关键信息。

> You won't know if your graders are working well unless you read the transcripts and grades from many trials. At Anthropic, we invested in tooling for viewing eval transcripts and we regularly take the time to read them. When a task fails, the transcript tells you whether the agent made a genuine mistake or whether your graders rejected a valid solution. It also often surfaces key details about agent and eval behavior.

任务失败时，应该能一眼看出 Agent 错在哪里、为什么错。分数没有提升时，我们需要确信问题出在 Agent 表现，而不是评测。阅读交互记录能帮助你验证评测是否衡量了真正重要的内容，这是 Agent 开发中的一项关键技能。

> Failures should seem fair: it’s clear what the agent got wrong and why. When scores don’t climb, we need confidence that it’s due to agent performance and not the eval. Reading transcripts is how you verify that your eval is measuring what actually matters, and is a critical skill for agent development.

**步骤 7：监控能力评测是否趋于饱和**

> **Step 7: Monitor for capability eval saturation**

通过率达到 100% 的评测可以跟踪回归，却无法提供改进信号。**评测饱和**指 Agent 通过了所有可解任务，因而没有进一步提升的空间。例如，SWE-bench Verified 的分数今年起初为 30%，如今前沿模型已接近饱和，超过 80%。随着评测接近饱和，进展也会放慢，因为剩下的只有最难的任务。这会让分数产生误导，即使能力大幅提升，分数也可能只略有增长。例如，代码审查初创公司 [Qodo](https://www.qodo.ai/) 最初对 Opus 4.5 印象平平，因为他们的一次性编程评测没有体现模型在更长、更复杂任务上的进步。对此，他们开发了新的 Agent 评测框架，更清晰地呈现了进步。

> An eval at 100% tracks regressions but provides no signal for improvement. **Eval saturation** occurs when an agent passes all of the solvable tasks, leaving no room for improvement. For instance, SWE-Bench Verified scores started at 30% this year, and frontier models are now nearing saturation at &gt;80%. As evals approach saturation, progress will also slow, as only the most difficult tasks remain. This can make results deceptive, as large capability improvements appear as small increases in scores. For example, the code review startup [Qodo](https://www.qodo.ai/) was initially unimpressed by Opus 4.5 because their one-shot coding evals didn’t capture the gains on longer, more complex tasks. In response, they developed a new agentic eval framework, providing a much clearer picture of progress.

一般来说，在有人深入了解评测细节并阅读部分交互记录之前，我们不会轻信评测分数。如果评分不公平、任务有歧义、有效解法受到惩罚，或 Harness 限制了模型，就应该修订评测。

> As a rule, we do not take eval scores at face value until someone digs into the details of the eval and reads some transcripts. If grading is unfair, tasks are ambiguous, valid solutions are penalized, or the harness constrains the model, the eval should be revised.

**步骤 8：鼓励大家参与和维护，让评测套件长期有效**

> **Step 8: Keep evaluation suites healthy long-term through open contribution and maintenance**

评测套件是一个持续演进的产物，需要持续关注并明确负责人，才能保持实用。

> An eval suite is a living artifact that needs ongoing attention and clear ownership to remain useful.

在 Anthropic，我们试验过多种评测维护方式。事实证明，最有效的做法是设立专门的评测团队负责核心基础设施，同时由领域专家和产品团队贡献大部分评测任务并自行运行评测。

> At Anthropic, we experimented with various approaches to eval maintenance. What proved most effective was establishing dedicated evals teams to own the core infrastructure, while domain experts and product teams contribute most eval tasks and run the evaluations themselves.

对于 AI 产品团队而言，负责评测并持续迭代，应该像维护单元测试一样成为日常工作。团队可能会耗费数周开发某项 AI 功能。它在早期测试中「能用」，却未能满足未明说的期望，而设计良好的评测本可以及早发现这一点。要检验产品需求是否具体到了可以动手开发的程度，最有效的办法之一就是把它写成评测任务。

> For AI product teams, owning and iterating on evaluations should be as routine as maintaining unit tests. Teams can waste weeks on AI features that “work” in early testing but fail to meet unstated expectations that a well-designed eval would have surfaced early. Defining eval tasks is one of the best ways to stress-test whether the product requirements are concrete enough to start building.

我们建议采用评测驱动开发。在 Agent 尚未具备某项能力时，先用评测明确这项能力要达到什么标准，再不断迭代，直到它表现良好。我们在内部开发新功能时，往往只要求它们眼下「够用」，同时也对几个月后模型能达到什么水平做出预判。那些起初通过率很低的能力评测，正好能检验这些预判。新模型发布时，运行整套评测就能迅速看出哪些预期真正实现了。

> We recommend practicing eval-driven development: build evals to define planned capabilities before agents can fulfill them, then iterate until the agent performs well. Internally, we often build features that work “well enough” today but are bets on what models can do in a few months. Capability evals that start at a low pass rate make this visible. When a new model drops, running the suite quickly reveals which bets paid off.

最了解产品需求和用户的人，最适合定义成功标准。以当前模型能力来看，产品经理、客户成功经理或销售人员都可以使用 Claude Code，通过 PR 提交评测任务——让他们参与吧！更好的做法是主动为他们提供支持。

> The people closest to product requirements and users are best positioned to define success. With current model capabilities, product managers, customer success managers, or salespeople can use Claude Code to contribute an eval task as a PR—let them! Or, even better, actively enable them.

![](https://assets.claude.com/0db40cc0e14402222a179fc6297b9c8818e97c8a.png)

创建有效评测的过程。

> The process of creating an effective evaluation.

## 评测如何与其他方法结合，全面了解 Agent

> How evals fit with other methods for a holistic understanding of agents

无需部署到生产环境或影响真实用户，就能针对数千项任务运行自动化评测。但这只是了解 Agent 表现的众多方式之一。要形成完整认知，还需要生产监控、用户反馈、A/B 测试、手动检查交互记录和系统化人工评测。

> Automated evaluations can be run against an agent in thousands of tasks without deploying to production or affecting real users. But this is just one of many ways to understand agent performance. A complete picture includes production monitoring, user feedback, A/B testing, manual transcript review, and systematic human evaluation.

#### 全面了解 AI Agent 表现的方法概览

> An overview of approaches for understanding AI agent performance

| 方法 | 优势 | 劣势 |
| --- | --- | --- |
| **自动化评测**<br>*以编程方式运行测试，无需真实用户参与*<br> | • 迭代更快<br>• 完全可复现<br>• 不影响用户<br>• 可以在每次提交时运行<br>• 无需部署到生产环境即可大规模测试各种场景 | • 构建前期需要更多投入<br>• 随着产品和模型演进，需要持续维护以避免偏移<br>• 如果与真实使用模式不符，可能会带来虚假的信心 |
| **生产监控**<br>*跟踪线上系统中的指标和错误*<br> | • 大规模揭示真实用户行为<br>• 捕捉合成评测遗漏的问题<br>• 为 Agent 的实际表现提供真实依据 | • 被动响应，发现问题前用户已经受到影响<br>• 信号可能有噪声<br>• 需要投入资源进行监测埋点<br>• 缺少评分所需的真实依据 |
| **A/B 测试**<br>*通过真实用户流量比较不同版本*<br> | • 衡量真实用户结果（留存率、任务完成情况）<br>• 控制混杂因素<br>• 可扩展且系统化 | • 速度慢，达到统计显著性需要数天或数周，并且需要足够流量<br>• 只能测试已部署的变更<br>• 如果无法彻底检查交互记录，就难以了解指标变化背后的「原因」 |
| **用户反馈**<br>*点赞、点踩或缺陷报告等明确反馈*<br> | • 揭示你未曾预料的问题<br>• 包含真实用户的实际案例<br>• 反馈往往与产品目标相关 | • 数量少且反馈者存在自我选择偏差<br>• 倾向于反映严重问题<br>• 用户很少解释问题*为何*发生<br>• 无法自动化<br>• 主要依赖用户发现问题可能对用户产生负面影响 |
| **手动检查交互记录**<br>*由人工阅读 Agent 的对话记录*<br> | • 加深对失败模式的直觉认识<br>• 捕捉自动检查遗漏的细微质量问题<br>• 帮助校准「好」的标准并理解细节 | • 耗时<br>• 难以扩展<br>• 覆盖范围不一致<br>• 审查者疲劳或更换审查者会影响信号质量<br>• 通常只能提供定性信号，而不是明确的定量评分 |
| **系统化人工研究**<br>*由经过培训的评分者对 Agent 输出进行结构化评分*<br> | • 多位人工评分者给出的黄金标准质量判断<br>• 能处理主观或含糊的任务<br>• 为改进基于模型的评分器提供信号 | • 成本较高，周转速度较慢<br>• 难以频繁开展<br>• 评分者间意见不一致时需要协调<br>• 法律、金融、医疗等复杂领域需要人类专家开展研究 |

> | Method | Pros | Cons |
> | --- | --- | --- |
> | **Automated evals**<br>*Running tests programmatically without real users*<br> | • Faster iteration<br>• Fully reproducible<br>• No user impact<br>• Can run on every commit<br>• Tests scenarios at scale without requiring a prod deployment | • Requires more up-front investment to build<br>• Requires ongoing maintenance as product and model evolves to avoid drift<br>• Can create false confidence if it doesn’t match real usage patterns |
> | **Production monitoring**<br>*Tracking metrics and errors in live systems*<br> | • Reveals real user behavior at scale<br>• Catches issues that synthetic evals miss<br>• Provides ground truth on how agents actually perform | • Reactive; problems reach users before you know about them<br>• Signals can be noisy<br>• Requires investment in instrumentation<br>• Lacks ground truth for grading |
> | **A/B testing**<br>*Comparing variants with real user traffic*<br> | • Measures actual user outcomes (retention, task completion)<br>• Controls for confounds<br>• Scalable and systematic | • Slow; days or weeks to reach significance and requires sufficient traffic<br>• Only tests changes you deploy<br>• Less signal on the underlying “why” for changes in metrics without being able to thoroughly review the transcripts |
> | **User feedback**<br>*Explicit signals like thumbs-down or bug reports*<br> | • Surfaces problems you didn't anticipate<br>• Comes with real examples from actual human users<br>• The feedback often correlates with product goals | • Sparse and self-selected<br>• Skews toward severe issues<br>• Users rarely explain *why* something failed<br>• Not automated<br>• Relying primarily on users to catch issues can have negative user impact |
> | **Manual transcript review**<br>*Humans reading through agent conversations*<br> | • Builds intuition for failure modes<br>• Catches subtle quality issues automated checks miss<br>• Helps calibrate what "good" looks like and grasp details | • Time-intensive<br>• Doesn't scale<br>• Coverage is inconsistent<br>• Reviewer fatigue or different reviewers can affect the signal quality<br>• Typically only gives qualitative signal rather than clear quantitative grading |
> | **Systematic human studies**<br>*Structured grading of agent outputs by trained raters*<br> | • Gold-standard quality judgements from multiple human raters<br>• Handles subjective or ambiguous tasks<br>• Provides signal for improving model-based graders | • Relatively expensive and slow turnaround<br>• Hard to run frequently<br>• Inter-rater disagreement requires reconciliation<br>• Complex domains (legal, finance, healthcare) require human experts to conduct studies |

这些方法适用于 Agent 开发的不同阶段。在发布前和 CI/CD 流程中，每当 Agent 有改动或模型升级时都运行自动化评测，就能及早发现质量问题。上线后，生产监控开始发挥作用，用于检测分布偏移和未预料到的真实世界故障。流量充足后，可用 A/B 测试验证重大变更。为了发现其他方法遗漏的问题，团队还要持续整理用户反馈，每周抽样阅读交互记录，并在必要时深入分析。系统化人工研究则应留给 LLM 评分器校准，或评估以人类共识为参考标准的主观输出。

> These methods map to different stages of agent development. Automated evals are especially useful pre-launch and in CI/CD, running on each agent change and model upgrade as the first line of defense against quality problems. Production monitoring kicks in post-launch to detect distribution drift and unanticipated real-world failures. A/B testing validates significant changes once you have sufficient traffic. User feedback and transcript review are ongoing practices to fill the gaps: triage feedback constantly, sample transcripts to read weekly, and dig deeper as needed. Reserve systematic human studies for calibrating LLM graders or evaluating subjective outputs where human consensus serves as the reference standard.

![](https://assets.claude.com/b77b8dbb7c2e57f063fbc8a087a853d5809b74b0.png)

与安全工程中的[瑞士奶酪模型](https://en.wikipedia.org/wiki/Swiss_cheese_model)类似，没有任何单一评测层能发现所有问题。结合多种方法后，一层漏过的故障会被另一层捕捉。

> Like the [Swiss Cheese Model](https://en.wikipedia.org/wiki/Swiss_cheese_model) from safety engineering, no single evaluation layer catches every issue. With multiple methods combined, failures that slip through one layer are caught by another.

最有效的团队会综合运用这些方法，通过自动化评测快速迭代，以生产监控获取真实依据，并定期开展人工审查进行校准。

> The most effective teams combine these methods: automated evals for fast iteration, production monitoring for ground truth, and periodic human review for calibration.

## 结语

> Conclusion

没有评测的团队往往修好一个问题，又引发另一个，无法区分真正的回归和噪声。及早投入评测的团队则能把故障转化为测试用例，用测试用例防止回归，用指标代替猜测，从而加快开发进度。评测为整个团队提供了明确的改进目标，让「Agent 感觉变差了」变成可以采取行动的问题。评测的价值会不断累积，但前提是把它当作核心组成部分，而不是事后补充。

> Teams without evals get bogged down in reactive loops—fixing one failure, creating another, unable to distinguish real regressions from noise. Teams that invest early find the opposite: development accelerates as failures become test cases, test cases prevent regressions, and metrics replace guesswork. Evals give the whole team a clear hill to climb, turning “the agent feels worse” into something actionable. The value compounds, but only if you treat evals as a core component, not an afterthought.

不同类型的 Agent 所适用的模式有所不同，但本文介绍的基本原则始终不变。及早开始，不要等到拥有完美套件才行动。从观察到的故障中提取真实任务。定义明确、稳健的成功标准。审慎设计评分器，并组合多种类型。确保问题对模型来说有足够难度。持续迭代评测，提升信噪比。记得阅读交互记录！

> The patterns vary by agent type, but the fundamentals described here are constant. Start early and don’t wait for the perfect suite. Source realistic tasks from the failures you see. Define unambiguous, robust success criteria. Design graders thoughtfully and combine multiple types. Make sure the problems are hard enough for the model. Iterate on the evaluations to improve their signal-to-noise ratio. Read the transcripts!

AI Agent 评测仍是一个新兴且快速发展的领域。随着 Agent 承担更长的任务、在多 Agent 系统中协作并处理越来越主观的工作，我们需要调整现有技术。随着经验增加，我们会继续分享最佳实践。

> AI agent evaluation is still a nascent, fast-evolving field. As agents take on longer tasks, collaborate in multi-agent systems, and handle increasingly subjective work, we will need to adapt our techniques. We’ll keep sharing best practices as we learn more.

## 附录：评测框架

> Appendix: Eval frameworks

有几种开源和商业框架可以帮助团队实现 Agent 评测，无需从头构建基础设施。合适的选择取决于 Agent 类型、现有技术栈，以及你需要离线评测、生产可观测性，还是两者兼有。

> Several open-source and commercial frameworks can help teams implement agent evaluations without building infrastructure from scratch. The right choice depends on your agent type, existing stack, and whether you need offline evaluation, production observability, or both.

[Harbor](https://harborframework.com/)专为在容器化环境中运行 Agent 而设计，提供跨云服务商大规模运行试验的基础设施，以及定义任务和评分器的标准化格式。Terminal-Bench 2.0 等热门基准通过 Harbor 注册表发布，因此既能轻松运行成熟基准，也能运行自定义评测套件。

> [Harbor](https://harborframework.com/) is designed for running agents in containerized environments, with infrastructure for running trials at scale across cloud providers and a standardized format for defining tasks and graders. Popular benchmarks like Terminal-Bench 2.0 ship through the Harbor registry, making it easy to run established benchmarks along with custom eval suites.

[Braintrust](https://www.braintrust.dev/)是一个将离线评测、生产可观测性和实验跟踪结合起来的平台，适合既要在开发过程中迭代、又要监控生产环境质量的团队。它的 `autoevals` 库包含用于事实准确性、相关性和其他常见维度的预置评分器。

> [Braintrust](https://www.braintrust.dev/) is a platform that combines offline evaluation with production observability and experiment tracking—useful for teams that need to both iterate during development and monitor quality in production. Its `autoevals` library includes pre-built scorers for factuality, relevance, and other common dimensions.

[LangSmith](https://docs.langchain.com/langsmith/evaluation)提供追踪、离线和在线评测以及数据集管理，并与 LangChain 生态紧密集成。[Langfuse](https://langfuse.com/)提供类似功能，是面向有数据驻留要求团队的自托管开源替代方案。

> [LangSmith](https://docs.langchain.com/langsmith/evaluation) offers tracing, offline and online evaluations, and dataset management with tight integration into the LangChain ecosystem. [Langfuse](https://langfuse.com/) provides similar capabilities as a self-hosted open-source alternative for teams with data residency requirements.

[Arize](https://arize.com/)提供 Phoenix，这是一个用于 LLM 追踪、调试、离线或在线评测的开源平台。同时还提供 SaaS 产品 AX，在 Phoenix 的基础上扩展了规模化能力、优化和监控功能。

> [Arize](https://arize.com/) offers Phoenix, an open-source platform for LLM tracing, debugging, and offline or online evaluations, and AX, a SaaS offering that extends Phoenix for scale, optimization and monitoring.

许多团队会组合使用多种工具、自行开发评测框架，或先用简单的评测脚本起步。我们发现，框架有助于加快进展、统一标准，但效果取决于通过它运行的评测任务。通常最好是尽快选一个适合工作流的框架，然后把精力投入评测本身，持续改进高质量的测试用例和评分器。

> Many teams combine multiple tools, roll their own eval framework, or just use simple evaluation scripts as a starting point. We find that while frameworks can be a valuable way to accelerate progress and standardize, they’re only as good as the eval tasks you run through them. It’s often best to quickly pick a framework that fits your workflow, then invest your energy in the evals themselves by iterating on high-quality test cases and graders.

## 致谢

> Acknowledgments

本文由 Mikaela Grace、Jeremy Hadfield、Rodrigo Olivares 和 Jiri De Jonghe 撰写。我们也感谢 David Hershey、Gian Segato、Mike Merrill、Alex Shaw、Nicholas Carlini、Ethan Dixon、Pedram Navid、Jake Eaton、Alyssa Baum、Lina Tawfik、Karen Zhou、Alexander Bricken、Sam Kennedy、Robert Ying 等人为本文作出的贡献。特别感谢与我们合作开发评测、让我们从中受益的客户和合作伙伴，包括 iGent、Cognition、Bolt、Sierra、Vals.ai、Macroscope、PromptLayer、Stripe、Shopify、Terminal Bench 团队等。这项工作凝聚了多个团队的共同努力，他们帮助 Anthropic 推进了评测实践的发展。

> Written by Mikaela Grace, Jeremy Hadfield, Rodrigo Olivares, and Jiri De Jonghe. We're also grateful to David Hershey, Gian Segato, Mike Merrill, Alex Shaw, Nicholas Carlini, Ethan Dixon, Pedram Navid, Jake Eaton, Alyssa Baum, Lina Tawfik, Karen Zhou, Alexander Bricken, Sam Kennedy, Robert Ying, and others for their contributions. Special thanks to the customers and partners we have learned from through collaborating on evals, including iGent, Cognition, Bolt, Sierra, Vals.ai, Macroscope, PromptLayer, Stripe, Shopify, the Terminal Bench team, and more. This work reflects the collective efforts of several teams who helped develop the practice of evaluations at Anthropic.
