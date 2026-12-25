# 近期 Claude Code 质量报告的更新

> An update on recent Claude Code quality reports

Anthropic Engineering · 2026-04-23 · [英文原文](https://www.anthropic.com/research/april-23-postmortem) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

过去一个月里，我们一直在调查有关 Claude 对部分用户的回复变差了的报告。我们已将这些报告追溯到三项独立变更，它们分别影响了 Claude Code、Claude Agent SDK 和 Claude Cowork。API 未受影响。

> Over the past month, we’ve been looking into reports that Claude’s responses have worsened for some users. We’ve traced these reports to three separate changes that affected Claude Code, the Claude Agent SDK, and Claude Cowork. The API was not impacted.

截至 4 月 20 日（v2.1.116），这三项问题均已解决。

> All three issues have now been resolved as of April 20 (v2.1.116).

在本文中，我们说明我们发现了什么、修复了什么，以及我们将采取哪些不同做法，以确保类似问题再次发生的可能性大幅降低。

> In this post, we explain what we found, what we fixed, and what we’ll do differently to ensure similar issues are much less likely to happen again.

我们非常重视有关质量下降的报告。我们从未有意让模型质量下降，并且能够立即确认我们的 API 和推理层未受影响。

> We take reports about degradation very seriously. We never intentionally degrade our models, and we were able to immediately confirm that our API and inference layer were unaffected.

经过调查，我们确认了三个不同的问题：

> After investigation, we identified three different issues:

1. 3 月 4 日，我们将 Claude Code 的默认推理强度从 `high` 改为 `medium`，以降低部分用户在 `high` 模式下遇到的极长延迟——长到足以让界面看起来像是卡住了。这是错误的权衡。4 月 7 日，在用户告诉我们他们更希望默认使用更高的智能、并在简单任务上自行选择较低强度之后，我们撤回了这项变更。这影响了 Sonnet 4.6 和 Opus 4.6。<br>On March 4, we changed Claude Code's default reasoning effort from `high` to `medium` to reduce the very long latency—enough to make the UI appear frozen—some users were seeing in `high` mode. This was the wrong tradeoff. We reverted this change on April 7 after users told us they'd prefer to default to higher intelligence and opt into lower effort for simple tasks. This impacted Sonnet 4.6 and Opus 4.6.

2. 3 月 26 日，我们上线了一项变更：清除闲置超过一小时的会话中 Claude 较早的思考内容，以降低用户恢复这些会话时的延迟。一个缺陷导致这一清除在该会话余下的每一轮都持续发生，而不只是发生一次，从而使 Claude 显得健忘且重复。我们于 4 月 10 日修复了该问题。这影响了 Sonnet 4.6 和 Opus 4.6。<br>On March 26, we shipped a change to clear Claude's older thinking from sessions that had been idle for over an hour, to reduce latency when users resumed those sessions. A bug caused this to keep happening every turn for the rest of the session instead of just once, which made Claude seem forgetful and repetitive. We fixed it on April 10. This affected Sonnet 4.6 and Opus 4.6.

3. 4 月 16 日，我们在系统 Prompt 中加入了一条用于减少冗长输出的指令。它与其他 Prompt 变更叠加后，损害了编程质量，并于 4 月 20 日撤回。这影响了 Sonnet 4.6、Opus 4.6 和 Opus 4.7。<br>On April 16, we added a system prompt instruction to reduce verbosity. In combination with other prompt changes, it hurt coding quality and was reverted on April 20. This impacted Sonnet 4.6, Opus 4.6, and Opus 4.7.

由于每项变更在不同时间影响了不同的流量切片，总体效果看起来像是广泛且不一致的质量下降。虽然我们在 3 月初就开始调查这些报告，但起初很难把它们与用户反馈中的正常波动区分开来，而且我们的内部使用和评测最初都未能复现所指出的问题。

> Because each change affected a different slice of traffic on a different schedule, the aggregate effect looked like broad, inconsistent degradation. While we began investigating reports in early March, they were challenging to distinguish from normal variation in user feedback at first, and neither our internal usage nor evals initially reproduced the issues identified.

这不是用户应当从 Claude Code 得到的体验。截至 4 月 23 日，我们正在为所有订阅用户重置用量上限。

> This isn’t the experience users should expect from Claude Code. As of April 23, we’re resetting usage limits for all subscribers.

## Claude Code 默认推理强度的一项变更

> A change to Claude Code's default reasoning effort

2 月，当我们在 Claude Code 中发布 Opus 4.6 时，我们将默认推理强度设为 `high`。

> When we released Opus 4.6 in Claude Code in February, we set the default reasoning effort to `high`.

不久之后，我们收到用户反馈：Claude Opus 4.6 在高强度模式下偶尔会思考过久，导致界面看起来像是卡住了，并给这些用户带来不成比例的延迟和 Token 用量。

> Soon after, we received user feedback that Claude Opus 4.6 in high effort mode would occasionally think for too long, causing the UI to appear frozen and leading to disproportionate latency and token usage for those users.

一般来说，模型思考得越久，输出就越好。强度档位是 Claude Code 让用户设定这一权衡的方式——更多思考，还是更低延迟和更少触及用量上限。在为我们的模型校准强度档位时，我们会考虑这一权衡，以便在测试时计算曲线上选取能给人们最佳选项范围的点。然后在产品层，我们再选择把这条曲线上的哪一点设为默认值，而这就是我们作为 effort 参数发送给 Messages API 的值；随后我们通过 `/effort` 提供其他选项。

> In general, the longer the model thinks, the better the output. Effort levels are how Claude Code lets users set that tradeoff—more thinking versus lower latency and fewer usage limit hits. As we calibrate effort levels for our models, we take this tradeoff into account in order to pick points along the test-time-compute curve that give people the best range of options. In the product layer, we then choose which point along this curve we set as our default, and that is the value we send to the Messages API as the effort parameter; we then make the other options available via `/effort`.

![](https://assets.claude.com/3ca36de232895a8469b5b98022a11cf8f494d433.png)

在我们的内部评测和测试中，中等强度在大多数任务上以显著更低的延迟达到了略低的智能水平。它也没有出现思考过程中偶尔极长的长尾延迟问题，并且有助于最大化用户的用量上限。因此，我们推出了将中等强度设为默认的变更，并通过产品内对话框说明了理由。

> In our internal evals and testing, medium effort achieved slightly lower intelligence with significantly less latency for the majority of tasks. It also didn’t suffer from the same issues with occasional very long tail latencies for thinking, and it helped maximize users’ usage limits. As a result, we rolled out a change making medium the default effort, and explained the rationale via in-product dialog.

![](https://assets.claude.com/7f2ad98d96f6e2c6eaca87eb8446a5ac36aad227.png)

推出后不久，用户开始报告 Claude Code 感觉没那么智能了。我们做了若干设计迭代，让当前强度设置更清晰，以便提醒人们可以更改默认值（启动时的提示、内联强度选择器，以及重新引入 ultrathink），但大多数用户仍保留了中等强度这一默认值。

> Soon after rolling out, users began reporting that Claude Code felt less intelligent. We shipped a number of design iterations to make the current effort setting clearer in order to alert people they could change the default (notices on startup, an inline effort selector, and bringing back ultrathink), but most users retained the medium effort default.

在听取更多客户的反馈后，我们于 4 月 7 日撤销了这一决定。现在，所有用户对 Opus 4.7 默认使用 `xhigh` 强度，对所有其他模型默认使用 `high` 强度。

> After hearing feedback from more customers, we reversed this decision on April 7. All users now default to `xhigh` effort for Opus 4.7, and `high` effort for all other models.

## 一项丢弃了先前推理的缓存优化

> A caching optimization that dropped prior reasoning

当 Claude 对一项任务进行推理时，这些推理通常会保留在对话历史中，以便在随后的每一轮，Claude 都能看到它为何做出那些编辑和工具调用。

> When Claude reasons through a task, that reasoning is normally kept in the conversation history so that on every subsequent turn, Claude can see why it made the edits and tool calls it did.

3 月 26 日，我们上线了一项本意是对该功能进行效率改进的变更。我们使用 Prompt 缓存，使用户连续的 API 调用更便宜、更快。Claude 在发出 API 请求时会把输入 Token 写入缓存，然后在一段时间不活动之后，该 Prompt 会从缓存中被逐出，为其他 Prompt 腾出空间。缓存利用率是我们会仔细管理的事项（更多内容见我们的[做法](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything)）。

> On March 26, we shipped what was meant to be an efficiency improvement to this feature. We use prompt caching to make back-to-back API calls cheaper and faster for users. Claude writes the input tokens to the cache when it makes an API request, then after a period of inactivity the prompt is evicted from cache, making room for other prompts. Cache utilization is something we manage carefully (more on our [approach](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything)).

设计本应很简单：如果某个会话已闲置超过一小时，我们可以通过清除旧的思考部分，降低用户恢复该会话的成本。由于该请求无论如何都会是缓存未命中，我们可以从请求中删去不必要的消息，以减少发送给 API 的未缓存 Token 数量。之后我们会恢复发送完整的推理历史。为此，我们使用了 `clear_thinking_20251015` API 请求头以及 `keep:1`。

> The design should have been simple: if a session has been idle for more than an hour, we could reduce users’ cost of resuming that session by clearing old thinking sections. Since the request would be a cache miss anyway, we could prune unnecessary messages from the request to reduce the number of uncached tokens sent to the API. We’d then resume sending full reasoning history. To do this we used the `clear_thinking_20251015` API header along with `keep:1`.

实现中存在一个缺陷。它没有只清除一次思考历史，而是在该会话余下的每一轮都进行清除。一旦某个会话越过闲置阈值一次，该进程余下的每一次请求都会指示 API 只保留最近一块推理，并丢弃此前的全部内容。这一问题还会叠加：如果你在 Claude 正处于工具使用过程中时发送后续消息，这会在这一出错标志下开始新的一轮，因此甚至当前这一轮的推理也会被丢弃。Claude 会继续执行，但越来越记不得自己为何选择去做正在做的事。这表现为人们所报告的健忘、重复和奇怪的工具选择。

> The implementation had a bug. Instead of clearing thinking history once, it cleared it on every turn for the rest of the session. After a session crossed the idle threshold once, each request for the rest of that process told the API to keep only the most recent block of reasoning and discard everything before it. This compounded: if you sent a follow-up message while Claude was in the middle of a tool use, that started a new turn under the broken flag, so even the reasoning from the current turn was dropped. Claude would continue executing, but increasingly without memory of why it had chosen to do what it was doing. This surfaced as the forgetfulness, repetition, and odd tool choices people reported.

由于这会持续从后续请求中丢弃思考块，这些请求也会导致缓存未命中。我们认为，这正是另外那些关于用量上限消耗快于预期的报告的原因。

> Because this would continuously drop thinking blocks from subsequent requests, those requests also resulted in cache misses. We believe this is what drove the separate reports of usage limits draining faster than expected.

![](https://assets.claude.com/979ebec0e54a82a8f600a55225e60e4866be506f.png)

两个互不相关的实验起初让我们难以复现该问题：一项仅限内部的、与消息排队相关的服务端实验；以及一项正交的、关于我们如何展示思考内容的变更，它在大多数 CLI 会话中抑制了这一缺陷，因此即使测试外部构建版本，我们也没有发现它。

> Two unrelated experiments made it challenging for us to reproduce the issue at first: an internal-only server-side experiment related to message queuing; and an orthogonal change in how we display thinking suppressed this bug in most CLI sessions, so we didn’t catch it even when testing external builds.

这一缺陷位于 Claude Code 的上下文管理、Anthropic API 和扩展思考的交汇处。它所引入的变更通过了多次人工和自动化代码审查，以及单元测试、端到端测试、自动化验证和内部自用。再加上这只发生在边缘情况（过期会话）中，以及复现该问题的难度，我们花了一周多才发现并确认根本原因。

> This bug was at the intersection of Claude Code’s context management, the Anthropic API, and extended thinking. The changes it introduced made it past multiple human and automated code reviews, as well as unit tests, end-to-end tests, automated verification, and dogfooding. Combined with this only happening in a corner case (stale sessions) and the difficulty of reproducing the issue, it took us over a week to discover and confirm the root cause.

作为调查的一部分，我们使用 Opus 4.7，针对有问题的拉取请求对 [Code Review](https://code.claude.com/docs/en/code-review) 进行了回溯测试。在提供了收集完整上下文所需的代码仓库后，Opus 4.7 找到了该缺陷，而 Opus 4.6 没有找到。为防止此类问题再次发生，我们现在正在落地为代码审查提供额外仓库作为上下文的支持。

> As part of the investigation, we back-tested [Code Review](https://code.claude.com/docs/en/code-review) against the offending pull requests using Opus 4.7. When provided the code repositories necessary to gather complete context, Opus 4.7 found the bug, while Opus 4.6 didn't. To prevent this from happening again, we are now landing support for additional repositories as context for code reviews.

我们于 4 月 10 日在 v2.1.101 中修复了这一缺陷。

> We fixed this bug on April 10 in v2.1.101.

## 一项用于减少冗长输出的系统 Prompt 变更

> A system prompt change to reduce verbosity

我们的最新模型 Claude Opus 4.7，相对于其前代有一个显著的行为特点：正如我们在发布时[所写](https://www.anthropic.com/news/claude-opus-4-7)，它往往相当冗长。这使它在难题上更聪明，但也会产生更多输出 Token。

> Our latest model, Claude Opus 4.7, has a notable behavioral quirk relative to its predecessor: as we [wrote about](https://www.anthropic.com/news/claude-opus-4-7) at launch, it tends to be quite verbose. This makes it smarter on hard problems, but it also produces more output tokens.

在我们发布 Opus 4.7 的几周前，我们就开始为准备工作调优 Claude Code。每个模型的行为都略有不同，我们会在每次发布前花时间为其优化 Harness 和产品。

> A few weeks before we released Opus 4.7, we started tuning Claude Code in preparation. Each model behaves slightly differently, and we spend time before each release optimizing the harness and product for it.

我们有若干减少冗长输出的手段：模型训练、编写 Prompt，以及改进产品中的思考体验。最终我们全都用上了，但对系统 Prompt 的一处增补，对 Claude Code 中的智能产生了过大的影响：

> We have a number of tools to reduce verbosity: model training, prompting, and improving thinking UX in the product. Ultimately we used all of these, but one addition to the system prompt caused an outsized effect on intelligence in Claude Code:

> *“长度限制：工具调用之间的文本保持在 ≤25 个词。最终回复保持在 ≤100 个词，除非任务需要更多细节。”*

> *“Length limits: keep text between tool calls to ≤25 words. Keep final responses to ≤100 words unless the task requires more detail.”*

经过数周内部测试，并且在我们运行的那组评测中没有出现回归之后，我们对这项变更有了信心，并于 4 月 16 日随 Opus 4.7 一同上线。

> After multiple weeks of internal testing and no regressions in the set of evaluations we ran, we felt confident about the change and shipped it alongside Opus 4.7 on April 16.

作为此次调查的一部分，我们使用更广泛的一组评测进行了更多消融实验（从系统 Prompt 中删除若干行，以理解每一行的影响）。其中一项评测显示，Opus 4.6 和 Opus 4.7 都下降了 3%。我们立即在 4 月 20 日的发布中撤回了该 Prompt。

> As part of this investigation, we ran more ablations (removing lines from the system prompt to understand the impact of each line) using a broader set of evaluations. One of these evaluations showed a 3% drop for both Opus 4.6 and 4.7. We immediately reverted the prompt as part of the April 20 release.

## 今后

> Going forward

为避免这些问题，我们将采取几项不同做法：我们会确保更大比例的内部员工使用与公开版本完全相同的 Claude Code 构建（而不是我们用来测试新功能的版本）；我们还会改进内部使用的 [Code Review](https://code.claude.com/docs/en/code-review) 工具，并将这一改进后的版本提供给客户。

> We are going to do several things differently to avoid these issues: we’ll ensure that a larger share of internal staff use the exact public build of Claude Code (as opposed to the version we use to test new features); and we'll make improvements to our [Code Review](https://code.claude.com/docs/en/code-review) tool that we use internally, and ship this improved version to customers.

我们还在加强对系统 Prompt 变更的管控。对于 Claude Code 的每一次系统 Prompt 变更，我们都会运行一套广泛的、按模型划分的评测，继续进行消融实验以理解每一行的影响，并且我们已经构建了新工具，使 Prompt 变更更易于审查和审计。此外，我们已在 CLAUDE.md 中加入指引，以确保针对特定模型的变更仅作用于它们所针对的那个模型。对于任何可能以智能为代价进行权衡的变更，我们将加入观察期、更广泛的评测套件以及逐步推出，以便更早发现问题。

> We’re also adding tighter controls on system prompt changes. We will run a broad suite of per-model evals for every system prompt change to Claude Code, continuing ablations to understand the impact of each line, and we have built new tooling to make prompt changes easier to review and audit. We've additionally added guidance to our CLAUDE.md to ensure model-specific changes are gated to the specific model they're targeting. For any change that could trade off against intelligence, we'll add soak periods, a broader eval suite, and gradual rollouts so we catch issues earlier.

我们最近在 X 上创建了 @ClaudeDevs，以便有空间深入说明产品决策及其背后的理由。我们会在 GitHub 上的集中讨论串中分享同样的更新。

> We recently created @ClaudeDevs on X to give us the room to explain product decisions and the reasoning behind them in depth. We'll share the same updates in centralized threads on GitHub.

最后，我们想感谢用户：那些使用 `/feedback` 命令向我们反馈问题的人（或在网上发布具体、可复现示例的人），最终让我们得以识别并修复这些问题。今天，我们正在为所有订阅用户重置用量上限。

> Finally, we’d like to thank our users: the people who used the `/feedback` command to share their issues with us (or who posted specific, reproducible examples online) are the ones who ultimately allowed us to identify and fix these problems. Today we are resetting usage limits for all subscribers.

我们非常感谢你们的反馈和耐心。

> We’re immensely grateful for your feedback and for your patience.
