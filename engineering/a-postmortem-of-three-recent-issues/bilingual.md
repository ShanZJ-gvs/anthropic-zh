# 近期三起问题的事后分析

> A postmortem of three recent issues

Anthropic Engineering · 2025-09-17 · [英文原文](https://www.anthropic.com/research/a-postmortem-of-three-recent-issues) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

8 月至 9 月初，三处基础设施缺陷间歇性地降低了 Claude 的回复质量。这些问题现已解决，我们希望说明发生了什么。

> Between August and early September, three infrastructure bugs intermittently degraded Claude's response quality. We've now resolved these issues and want to explain what happened.

8 月初，一些用户开始报告 Claude 的回复质量下降。这些最初的报告很难与用户反馈中的正常波动区分开来。到 8 月下旬，这些报告的频率和持续性不断上升，促使我们展开调查，并由此发现了三处彼此独立的基础设施缺陷。

> In early August, a number of users began reporting degraded responses from Claude. These initial reports were difficult to distinguish from normal variation in user feedback. By late August, the increasing frequency and persistence of these reports prompted us to open an investigation that led us to uncover three separate infrastructure bugs.

直截了当地说：我们绝不会因为需求、时段或服务器负载而降低模型质量。用户报告的问题完全由基础设施缺陷导致。

> To state it plainly: We never reduce model quality due to demand, time of day, or server load. The problems our users reported were due to infrastructure bugs alone.

我们认识到用户期望 Claude 保持稳定的质量，我们也对确保基础设施变更不影响模型输出设有极高标准。在这些近期事件中，我们没有达到这一标准。下文的事后分析说明了出了什么问题、为何检测和解决所花的时间比我们希望的更长，以及我们正在做出哪些改变以防止今后发生类似事件。

> We recognize users expect consistent quality from Claude, and we maintain an extremely high bar for ensuring infrastructure changes don't affect model outputs. In these recent incidents, we didn't meet that bar. The following postmortem explains what went wrong, why detection and resolution took longer than we would have wanted, and what we're changing to prevent similar future incidents.

我们通常不会分享如此详细的基础设施技术细节，但这些问题的范围和复杂性，使得更全面的说明成为必要。

> We don't typically share this level of technical detail about our infrastructure, but the scope and complexity of these issues justified a more comprehensive explanation.

## 我们如何大规模服务 Claude

> How we serve Claude at scale

我们通过第一方 API、Amazon Bedrock 以及 Google Cloud 的 Vertex AI，向数百万用户提供 Claude。我们将 Claude 部署在多种硬件平台上，即 AWS Trainium、NVIDIA GPU 和 Google TPU。这种方式提供了服务全球用户所需的容量和地理分布。

> We serve Claude to millions of users via our first-party API, Amazon Bedrock, and Google Cloud's Vertex AI. We deploy Claude across multiple hardware platforms, namely AWS Trainium, NVIDIA GPUs, and Google TPUs. This approach provides the capacity and geographic distribution necessary to serve users worldwide.

每种硬件平台都有不同特性，需要特定优化。尽管存在这些差异，我们对模型实现有严格的等价标准。我们的目标是：无论由哪个平台处理请求，用户都应获得同等质量的回复。这种复杂性意味着，任何基础设施变更都需要在所有平台和配置上仔细验证。

> Each hardware platform has different characteristics and requires specific optimizations. Despite these variations, we have strict equivalence standards for model implementations. Our aim is that users should get the same quality responses regardless of which platform serves their request. This complexity means that any infrastructure change requires careful validation across all platforms and configurations.

## 事件时间线

> Timeline of events

![示意图：Claude API 上事件的示意时间线。黄色表示发现问题，红色表示质量下降加剧，绿色表示修复已部署。](https://assets.claude.com/d707dfc2effceba608d04007bc776132a3e57838.png)

*图 1*

> Figure 1

**Claude API** 上事件的示意时间线。黄色：发现问题，红色：质量下降加剧，绿色：修复已部署。

> Illustrative timeline of events on the **Claude API**. Yellow: issue detected, Red: degradation worsened, Green: fix deployed.

这些缺陷相互重叠，使诊断尤为困难。第一处缺陷于 8 月 5 日引入，影响了约 0.8% 发往 Sonnet 4 的请求。另外两处缺陷分别源于 8 月 25 日和 26 日的部署。

> The overlapping nature of these bugs made diagnosis particularly challenging. The first bug was introduced on August 5, affecting approximately 0.8% of requests made to Sonnet 4. Two more bugs arose from deployments on August 25 and 26.

尽管最初影响有限，8 月 29 日的一次负载均衡变更开始扩大受影响流量。这导致更多用户遇到问题，而另一些用户仍看到正常表现，从而产生了令人困惑且相互矛盾的报告。

> Although initial impacts were limited, a load balancing change on August 29 started to increase affected traffic. This caused many more users to experience issues while others continued to see normal performance, creating confusing and contradictory reports.

## 三起重叠的问题

> Three overlapping issues

下面我们说明导致质量下降的三处缺陷、它们何时发生，以及我们如何解决：

> Below we describe the three bugs that caused the degradation, when they occurred, and how we resolved them:

### 1. 上下文窗口路由错误

> 1. Context window routing error

8 月 5 日，部分 Sonnet 4 请求被错误路由到为即将推出的 [100 万 Token](https://docs.claude.com/en/docs/build-with-claude/context-windows#1m-token-context-window) [上下文窗口](https://docs.claude.com/en/docs/build-with-claude/context-windows) 配置的服务器。该缺陷最初影响 0.8% 的请求。8 月 29 日，一次例行负载均衡变更无意中增加了被路由到 100 万上下文服务器的短上下文请求数量。在 8 月 31 日受影响最严重的那一小时，16% 的 Sonnet 4 请求受到影响。

> On August 5, some Sonnet 4 requests were misrouted to servers configured for the upcoming [1M token](https://docs.claude.com/en/docs/build-with-claude/context-windows#1m-token-context-window) [context window](https://docs.claude.com/en/docs/build-with-claude/context-windows). This bug initially affected 0.8% of requests. On August 29, a routine load balancing change unintentionally increased the number of short-context requests routed to the 1M context servers. At the worst impacted hour on August 31, 16% of Sonnet 4 requests were affected.

在此期间发出请求的 Claude Code 用户中，约有 30% 至少有一条消息被路由到错误的服务器类型，从而导致回复质量下降。在 Amazon Bedrock 上，错误路由流量从 8 月 12 日起最高达到全部 Sonnet 4 请求的 0.18%。8 月 27 日至 9 月 16 日期间，错误路由影响了 Google Cloud 的 Vertex AI 上不到 0.0004% 的请求。

> Approximately 30% of Claude Code users who made requests during this period had at least one message routed to the wrong server type, resulting in degraded responses. On Amazon Bedrock, misrouted traffic peaked at 0.18% of all Sonnet 4 requests from August 12. Incorrect routing affected less than 0.0004% of requests on Google Cloud's Vertex AI between August 27 and September 16.

不过，部分用户受到的影响更严重，因为我们的路由是「粘性」的。这意味着一旦某个请求由错误的服务器处理，后续跟进请求也很可能由同一台错误服务器处理。

> However, some users were affected more severely, as our routing is "sticky". This meant that once a request was served by the incorrect server, subsequent follow-ups were likely to be served by the same incorrect server.

**解决：** 我们修复了路由逻辑，确保短上下文和长上下文请求被导向正确的服务器池。我们于 9 月 4 日部署了该修复。向第一方平台和 Google Cloud 的 Vertex AI 的推出在 9 月 16 日完成，向 AWS Bedrock 的推出在 9 月 18 日完成。

> **Resolution:** We fixed the routing logic to ensure short- and long-context requests were directed to the correct server pools. We deployed the fix on September 4. Rollout to our first-party platform and Google Cloud's Vertex AI was completed by September 16, and to AWS Bedrock by September 18.

### 2. 输出损坏

> 2. Output corruption

8 月 25 日，我们向 Claude API 的 TPU 服务器部署了一项错误配置，导致 Token 生成过程中出错。由一项运行时性能优化引起的问题，偶尔会给在给定上下文下本应很少产生的 Token 分配高概率，例如在回应英文 Prompt 时生成泰文或中文字符，或在代码中产生明显的语法错误。例如，一小部分用英文提问的用户可能会在回复中间看到「สวัสดี」。

> On August 25, we deployed a misconfiguration to the Claude API TPU servers that caused an error during token generation. An issue caused by a runtime performance optimization occasionally assigned a high probability to tokens that should rarely be produced given the context, for example producing Thai or Chinese characters in response to English prompts, or producing obvious syntax errors in code. A small subset of users that asked a question in English might have seen "สวัสดี" in the middle of the response, for example.

这次损坏影响了 8 月 25-28 日发往 Opus 4.1 和 Opus 4 的请求，以及 8 月 25 日–9 月 2 日发往 Sonnet 4 的请求。第三方平台未受此问题影响。

> This corruption affected requests made to Opus 4.1 and Opus 4 on August 25-28, and requests to Sonnet 4 August 25–September 2. Third-party platforms were not affected by this issue.

**解决：** 我们于 9 月 2 日确认了该问题并回滚了变更。我们已在部署流程中加入针对意外字符输出的检测测试。

> **Resolution:** We identified the issue and rolled back the change on September 2. We've added detection tests for unexpected character outputs to our deployment process.

### 3. 近似 top-k 的 XLA:TPU 误编译

> 3. Approximate top-k XLA:TPU miscompilation

8 月 25 日，我们部署了用于改进 Claude 在文本生成过程中如何选择 Token 的代码。这项变更无意中触发了 XLA:TPU<sup>1</sup> 编译器中的一个潜在缺陷，现已确认会影响发往 Claude Haiku 3.5 的请求。

> On August 25, we deployed code to improve how Claude selects tokens during text generation. This change inadvertently triggered a latent bug in the XLA:TPU<sup>1</sup> compiler, which has been confirmed to affect requests to Claude Haiku 3.5.

我们还认为，这可能影响了 Claude API 上一部分 Sonnet 4 和 Opus 3 请求。第三方平台未受此问题影响。

> We also believe this could have impacted a subset of Sonnet 4 and Opus 3 on the Claude API. Third-party platforms were not affected by this issue.

**解决：** 我们首先观察到该缺陷影响 Haiku 3.5，并于 9 月 4 日将其回滚。随后我们注意到用户报告的 Opus 3 问题与该缺陷相符，并于 9 月 12 日将其回滚。经过大量调查，我们无法在 Sonnet 4 上复现该缺陷，但出于充分谨慎仍决定一并回滚。

> **Resolution:** We first observed the bug affecting Haiku 3.5 and rolled it back on September 4. We later noticed user reports of problems with Opus 3 that were compatible with this bug, and rolled it back on September 12. After extensive investigation we were unable to reproduce this bug on Sonnet 4 but decided to also roll it back out of an abundance of caution.

与此同时，我们（a）一直在与 XLA:TPU 团队合作修复该编译器缺陷，以及（b）推出了改用精确 top-k 并提高精度的修复。详情见下文深入分析。

> Simultaneously, we have (a) been working with the XLA:TPU team on a fix for the compiler bug and (b) rolled out a fix to use exact top-k with enhanced precision. For details, see the deep dive below.

## 深入审视 XLA 编译器缺陷

> A closer look at the XLA compiler bug

为说明这些问题的复杂性，下面介绍 XLA 编译器缺陷如何显现，以及为何它特别难以诊断。

> To illustrate the complexity of these issues, here's how the XLA compiler bug manifested and why it proved particularly challenging to diagnose.

当 Claude 生成文本时，它会计算每个可能的下一个词的概率，然后从这一概率分布中随机抽样。我们使用「top-p 采样」来避免无意义的输出——只考虑累积概率达到阈值（通常为 0.99 或 0.999）的词。在 TPU 上，我们的模型跨多块芯片运行，概率计算发生在不同位置。要对这些概率排序，我们需要在芯片之间协调数据，而这很复杂。<sup>2</sup>

> When Claude generates text, it calculates probabilities for each possible next word, then randomly chooses a sample from this probability distribution. We use "top-p sampling" to avoid nonsensical outputs—only considering words whose cumulative probability reaches a threshold (typically 0.99 or 0.999). On TPUs, our models run across multiple chips, with probability calculations happening in different locations. To sort these probabilities, we need to coordinate data between chips, which is complex.<sup>2</sup>

2024 年 12 月，我们发现当 [temperature](https://docs.claude.com/en/docs/about-claude/glossary#temperature) 为零时，我们的 TPU 实现偶尔会丢掉概率最高的 Token。我们部署了一个变通方案来修复这种情况。

> In December 2024, we discovered our TPU implementation would occasionally drop the most probable token when [temperature](https://docs.claude.com/en/docs/about-claude/glossary#temperature) was zero. We deployed a workaround to fix this case.

![代码片段：2024 年 12 月用于绕过 temperature = 0 时意外丢失 Token 缺陷的补丁。](https://assets.claude.com/acc01e92c47e604e7d05229b33c143b78043821d.png)

*图 2*

> Figure 2

2024 年 12 月用于绕过 temperature = 0 时意外丢失 Token 缺陷的补丁代码片段。

> Code snippet of a December 2024 patch to work around the unexpected dropped token bug when temperature = 0.

根本原因涉及混合精度算术。我们的模型以 [bf16](https://github.com/tensorflow/tensorflow/blob/f41959ccb2d9d4c722fe8fc3351401d53bcf4900/tensorflow/core/framework/bfloat16.h)（16 位浮点）计算下一 Token 概率。然而，向量处理器是 [fp32 原生](https://dl.acm.org/doi/pdf/10.1145/3360307) 的，因此 TPU 编译器（XLA）可以通过将部分运算转换为 fp32（32 位）来优化运行时。这一优化过程由 `xla_allow_excess_precision` 标志控制，该标志默认为 true。

> The root cause involved mixed precision arithmetic. Our models compute next-token probabilities in [bf16](https://github.com/tensorflow/tensorflow/blob/f41959ccb2d9d4c722fe8fc3351401d53bcf4900/tensorflow/core/framework/bfloat16.h) (16-bit floating point). However, the vector processor is [fp32-native](https://dl.acm.org/doi/pdf/10.1145/3360307), so the TPU compiler (XLA) can optimize runtime by converting some operations to fp32 (32-bit). This optimization pass is guarded by the `xla_allow_excess_precision` flag which defaults to true.

这造成了不一致：本应对概率最高的 Token 达成一致的运算，却在不同精度级别上运行。精度不一致意味着它们对哪个 Token 概率最高意见不一。这导致概率最高的 Token 有时会完全从候选中消失。

> This caused a mismatch: operations that should have agreed on the highest probability token were running at different precision levels. The precision mismatch meant they didn't agree on which token had the highest probability. This caused the highest probability token to sometimes disappear from consideration entirely.

8 月 26 日，我们部署了采样代码的重写，以修复精度问题，并改进我们处理达到 top-p 阈值极限处概率的方式。但在修复这些问题时，我们暴露了一个更棘手的问题。

> On August 26, we deployed a rewrite of our sampling code to fix the precision issues and improve how we handled probabilities at the limit that reach the top-p threshold. But in fixing these problems, we exposed a trickier one.

![代码片段：8 月 11 日变更中合并的最小化复现用例。该变更定位了 2024 年 12 月所绕过的那个「缺陷」的根本原因；实际上，这是 xla_allow_excess_precision 标志的预期行为。](https://assets.claude.com/6d10e58c0bd5fd7cb03dc0adc716cb1e4f039343.png)

*图 3*

> Figure 3

代码片段展示了一个最小化复现用例，它作为 8 月 11 日变更的一部分被合并；该变更定位了 2024 年 12 月所绕过的那个「缺陷」的根本原因。实际上，这是 `xla_allow_excess_precision` 标志的预期行为。

> Code snippet showing a minimized reproducer merged as part of the August 11 change that root-caused the "bug" being worked around in December 2024. In reality, it’s expected behavior of the `xla_allow_excess_precision` flag.

我们的修复移除了 12 月的变通方案，因为我们以为已经解决了根本原因。这导致 [近似 top-k](https://docs.jax.dev/en/latest/_autosummary/jax.lax.approx_max_k.html) 运算中出现了一个更深的缺陷——一种能快速找出最高概率 Token 的性能优化。<sup>3</sup> 这种近似有时会返回完全错误的结果，但仅在某些批次大小和模型配置下发生。12 月的变通方案无意中掩盖了这一问题。

> Our fix removed the December workaround because we believed we'd solved the root cause. This led to a deeper bug in the [approximate top-k](https://docs.jax.dev/en/latest/_autosummary/jax.lax.approx_max_k.html) operation—a performance optimization that quickly finds the highest probability tokens.<sup>3</sup> This approximation sometimes returned completely wrong results, but only for certain batch sizes and model configurations. The December workaround had been inadvertently masking this problem.

![Slack 消息：与开发该算法的 XLA:TPU 工程师分享的底层近似 top-k 缺陷复现。该代码在 CPU 上运行时返回正确结果。](https://assets.claude.com/7e42db934d0e84ea40fc56b416ddb09b2097a5ff.png)

*图 4*

> Figure 4

底层近似 top-k 缺陷的复现，曾分享给 [开发了该算法](https://arxiv.org/pdf/2206.14286) 的 XLA:TPU 工程师。该代码在 CPU 上运行时返回正确结果。

> Reproducer of the underlying approximate top-k bug shared with the XLA:TPU engineers who [developed the algorithm](https://arxiv.org/pdf/2206.14286). The code returns correct results when run on CPUs.

该缺陷的行为令人沮丧地不稳定。它会随无关因素变化，例如它之前或之后运行了哪些运算，以及是否启用了调试工具。同一 Prompt 可能在一次请求中完全正常，在下一次却失败。

> The bug's behavior was frustratingly inconsistent. It changed depending on unrelated factors such as what operations ran before or after it, and whether debugging tools were enabled. The same prompt might work perfectly on one request and fail on the next.

在调查过程中，我们还发现精确 top-k 运算已不再具有以往那种难以承受的性能代价。我们从近似 top-k 切换到精确 top-k，并将另外一些运算统一到 fp32 精度。<sup>4</sup> 模型质量不容妥协，因此我们接受了这一轻微的效率影响。

> While investigating, we also discovered that the exact top-k operation no longer had the prohibitive performance penalty it once did. We switched from approximate to exact top-k and standardized some additional operations on fp32 precision.<sup>4</sup> Model quality is non-negotiable, so we accepted the minor efficiency impact.

## 为何检测如此困难

> Why detection was difficult

我们的验证流程通常依赖基准测试，以及安全评测和性能指标。工程团队会进行抽查，并首先部署到小规模「金丝雀」群组。

> Our validation process ordinarily relies on benchmarks alongside safety evaluations and performance metrics. Engineering teams perform spot checks and deploy to small "canary" groups first.

这些问题暴露了我们本应更早发现的关键缺口。我们运行的评测未能捕捉用户报告的质量下降，部分原因是 Claude 常常能从孤立错误中很好地恢复。我们自身的隐私实践也给调查报告带来了挑战。我们的内部隐私和安全控制限制了工程师访问用户与 Claude 交互的方式和时机，尤其是当这些交互并未作为反馈报告给我们时。这保护了用户隐私，但也使工程师无法检查识别或复现缺陷所需的那些有问题的交互。

> These issues exposed critical gaps that we should have identified earlier. The evaluations we ran simply didn't capture the degradation users were reporting, in part because Claude often recovers well from isolated mistakes. Our own privacy practices also created challenges in investigating reports. Our internal privacy and security controls limit how and when engineers can access user interactions with Claude, in particular when those interactions are not reported to us as feedback. This protects user privacy but prevents engineers from examining the problematic interactions needed to identify or reproduce bugs.

每处缺陷在不同平台上以不同比率产生不同症状。这造成了一组令人困惑的报告，它们并未指向任何单一原因。这看起来像是随机、不一致的质量下降。

> Each bug produced different symptoms on different platforms at different rates. This created a confusing mix of reports that didn't point to any single cause. It looked like random, inconsistent degradation.

更根本的是，我们过于依赖噪声很大的评测。尽管我们注意到网上报告有所增加，但缺乏把这些报告与我们近期各项变更对应起来的清晰方法。当负面报告在 8 月 29 日激增时，我们没有立即把它与一次原本标准的负载均衡变更联系起来。

> More fundamentally, we relied too heavily on noisy evaluations. Although we were aware of an increase in reports online, we lacked a clear way to connect these to each of our recent changes. When negative reports spiked on August 29, we didn't immediately make the connection to an otherwise standard load balancing change.

## 我们正在做出的改变

> What we're changing

在继续改进基础设施的同时，我们也在改进评估和预防上述这类缺陷的方式，覆盖我们提供 Claude 的所有平台。以下是我们正在做出的改变：

> As we continue to improve our infrastructure, we're also improving the way we evaluate and prevent bugs like those discussed above across all platforms where we serve Claude. Here's what we're changing:

- **更敏感的评测：** 为帮助发现任一问题的根本原因，我们开发了能更可靠地区分正常实现与损坏实现的评测。我们将继续改进这些评测，以更密切地关注模型质量。<br>**More sensitive evaluations:** To help discover the root cause of any given issue, we’ve developed evaluations that can more reliably differentiate between working and broken implementations. We’ll keep improving these evaluations to keep a closer eye on model quality.

- **在更多地方运行质量评测：** 尽管我们会定期对系统运行评测，但我们将在真实生产系统上持续运行它们，以捕捉诸如上下文窗口负载均衡错误这类问题。<br>**Quality evaluations in more places:** Although we run regular evaluations on our systems, we will run them continuously on true production systems to catch issues such as the context window load balancing error.

- **更快的调试工具：** 我们将开发基础设施和工具，在不牺牲用户隐私的前提下更好地调试来自社区的反馈。此外，这里开发的一些专用工具将用于缩短今后类似事件的修复时间——如果此类事件再次发生。<br>**Faster debugging tooling:** We'll develop infrastructure and tooling to better debug community-sourced feedback without sacrificing user privacy. Additionally, some bespoke tools developed here will be used to reduce the remediation time in future similar incidents, if those should occur.

评测和监控很重要。但这些事件表明，当 Claude 的回复达不到通常标准时，我们还需要来自用户的持续信号。关于所观察到的具体变化的报告、遇到的意外行为示例，以及不同用例中的模式，都帮助我们隔离了这些问题。

> Evals and monitoring are important. But these incidents have shown that we also need continuous signal from users when responses from Claude aren't up to the usual standard. Reports of specific changes observed, examples of unexpected behavior encountered, and patterns across different use cases all helped us isolate the issues.

用户继续直接向我们发送反馈仍然特别有帮助。你可以在 Claude Code 中使用 `/bug` 命令，或在 Claude 应用中使用「点踩」按钮来这样做。开发者和研究者常常会创造新颖而有趣的方法来评估模型质量，以补充我们的内部测试。如果你愿意分享你的方法，请通过 Anthropic 联系我们：[feedback@anthropic.com](mailto:feedback@anthropic.com)。

> It remains particularly helpful for users to continue to send us their feedback directly. You can use the `/bug` command in Claude Code or you can use the "thumbs down" button in the Claude apps to do so. Developers and researchers often create new and interesting ways to evaluate model quality that complement our internal testing. If you'd like to share yours, reach out to [feedback@anthropic.com](mailto:feedback@anthropic.com).

我们始终感谢社区的这些贡献。

> We remain grateful to our community for these contributions.

## 致谢

> Acknowledgments

本文由 Sam McAllister 撰写，并感谢 Stuart Ritchie、Jonathan Gray、Kashyap Murali、Brennan Saeta、Oliver Rausch、Alex Palcuie 以及许多其他人。

> Written by Sam McAllister, with thanks to Stuart Ritchie, Jonathan Gray, Kashyap Murali, Brennan Saeta, Oliver Rausch, Alex Palcuie, and many others.

## 脚注

> Footnotes

<sup>[1]</sup> XLA:TPU 是将 [XLA](https://openxla.org/xla/architecture) 高级优化语言——通常使用 [JAX](https://docs.jax.dev/en/latest) 编写——翻译为 TPU 机器指令的优化编译器。

> <sup>[1]</sup> XLA:TPU is the optimizing compiler that translates [XLA](https://openxla.org/xla/architecture) High Level Optimizing language—often written using [JAX](https://docs.jax.dev/en/latest)—to TPU machine instructions.

<sup>[2]</sup> 我们的模型对单块芯片来说过大，会被划分到数十块甚至更多芯片上，因此我们的排序运算是一次分布式排序。TPU（与 GPU 和 Trainium 一样）的性能特性也与 CPU 不同，需要使用向量化运算而非串行算法的不同实现技术。

> <sup>[2]</sup> Our models are too large for single chips and are partitioned across tens of chips or more, making our sorting operation a distributed sort. TPUs (just like GPUs and Trainium) also have different performance characteristics than CPUs, requiring different implementation techniques using vectorized operations instead of serial algorithms.

<sup>[3]</sup> 我们一直使用这一近似运算，因为它带来了显著的性能提升。该近似通过接受最低概率 Token 上可能的不准确来工作，这本不应影响质量——除非该缺陷导致它丢掉了概率最高的 Token。

> <sup>[3]</sup> We had been using this approximate operation because it yielded substantial performance improvements. The approximation works by accepting potential inaccuracies in the lowest probability tokens, which shouldn't affect quality—except when the bug caused it to drop the highest probability token instead.

<sup>[4]</sup> 请注意，现在正确的 top-k 实现可能导致 top-p 阈值附近 Token 的纳入出现细微差异，在少数情况下，用户可能需要重新调整其对 top-p 的选择。

> <sup>[4]</sup> Note that the now-correct top-k implementation may result in slight differences in the inclusion of tokens near the top-p threshold, and in rare cases users may benefit from re-tuning their choice of top-p.
