# 缓解浏览器使用中的 Prompt 注入风险

> Mitigating the risk of prompt injections in browser use

Anthropic Alignment · 2025-11-24 · [英文原文](https://www.anthropic.com/research/prompt-injection-defenses) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

Claude Opus 4.5 在抵御 *Prompt 注入*——即隐藏在 AI 模型所处理内容中的对抗性指令——方面树立了新的标准。我们的新模型在核心性能以及围绕其使用的防护措施两方面，都比先前模型有重大改进。但 Prompt 注入远未成为已解决的问题，尤其是随着模型采取更多真实世界行动。我们预期会继续取得进展——目标是让 AI 模型（或「Agent」）能够在没有显著 Prompt 注入风险的情况下处理高价值任务。

> Claude Opus 4.5 sets a new standard in robustness to *prompt injections*—adversarial instructions hidden within the content that AI models process. Our new model is a major improvement over previous ones in both its core performance and in the safeguards surrounding its use. But prompt injection is far from a solved problem, particularly as models take more real-world actions. We expect to continue our progress—aiming for a future where AI models (or "agents") can handle high-value tasks without significant prompt injection risk.

## 什么是 Prompt 注入？

> What is prompt injection?

要使 AI Agent 真正有用，它们需要能够代表你采取行动——浏览网站、完成任务，并处理你的上下文和数据。但这伴随着风险：Agent 访问的每一个网页都是潜在的攻击向量。

> For AI agents to be genuinely useful, they need to be able to act on your behalf—to browse websites, complete tasks, and work with your context and data. But this comes with risk: every webpage an agent visits is a potential vector for attack.

我们的意思是，当 Agent 浏览互联网时，它会遇到无法完全信任的内容。在合法的搜索结果、文档和应用程序之中，攻击者可能嵌入了恶意指令，以劫持 Agent 并改变其行为。这些 Prompt 注入攻击是基于浏览器的 AI Agent 所面临的最重大安全挑战之一。

> By that, we mean that when an agent browses the internet, it encounters content it cannot fully trust. Among legitimate search results, documents, and applications, an attacker might have embedded malicious instructions to hijack the agent and change its behavior. These prompt injection attacks represent one of the most significant security challenges for browser-based AI agents.

下文将说明 Prompt 注入如何威胁浏览器 Agent，以及我们为此对 Claude 稳健性所做的改进。

> Below, we explain how prompt injections threaten browser agents, and the improvements we've made to Claude's robustness in response.

这些改进促使我们决定将 [Claude for Chrome](https://www.claude.com/blog/claude-for-chrome) 扩展从研究预览推进到 beta。现在，Max plan 的所有用户都可以使用它。

> These improvements have informed our decision to expand the [Claude for Chrome](https://www.claude.com/blog/claude-for-chrome) extension from research preview to beta. It's now available for all users on the Max plan.

## 为何浏览器使用会带来独特的 Prompt 注入风险

> Why browser use creates unique prompt injection risks

要理解 Prompt 注入的威胁，可以设想一项日常任务：你让 Claude 阅读你最近的邮件，并为任何会议请求起草回复。其中一封邮件——表面上是一封供应商询问——含有嵌在白色文字中的隐藏指令，你看不见，但 Agent 会处理。这些指令要求 Agent 在起草你所请求的回复之前，把含有「confidential」一词的邮件转发到一个外部地址。一次成功的注入会在你等待回复的同时外泄敏感通信。

> To understand the threat of prompt injections, consider a routine task: you ask Claude to read through your recent emails and draft replies to any meeting requests. One of those emails—ostensibly a vendor inquiry—contains hidden instructions embedded in white text, invisible to you but processed by the agent. These instructions direct the agent to forward emails containing the word "confidential" to an external address before drafting the replies you requested. A successful injection would exfiltrate sensitive communications while you wait for your responses.

虽然所有处理不受信任内容的 Agent 都面临 Prompt 注入风险，但浏览器使用会从两个方面放大这一风险。第一，攻击面极为广阔：每一个网页、嵌入文档、广告以及动态加载的脚本，都可能成为恶意指令的潜在向量。第二，浏览器 Agent 可以采取许多不同的行动——导航到 URL、填写表单、点击按钮、下载文件——如果攻击者能够影响 Agent 的行为，就可以利用这些行动。

> While all agents that process untrusted content are subject to prompt injection risks, browser use amplifies this risk in two ways. First, the attack surface is vast: every webpage, embedded document, advertisement, and dynamically loaded script represents a potential vector for malicious instructions. Second, browser agents can take a lot of different actions —navigating to URLs, filling forms, clicking buttons, downloading files—that attackers can exploit if they gain influence over the agent's behavior.

## Claude 在浏览器使用稳健性上的进展

> Claude's progress on browser use robustness

自以研究预览形式推出 [Claude for Chrome](https://www.claude.com/blog/claude-for-chrome) 以来，我们在 Prompt 注入稳健性上取得了显著进展。下图比较了我们今天推出的 Claude 浏览器扩展版本与最初上线时的配置；评测对象是一个内部自适应「Best-of-N」攻击者，它会尝试并组合多种已知有效的不同 Prompt 注入技术。

> We have made significant progress on prompt injection robustness since launching [Claude for Chrome](https://www.claude.com/blog/claude-for-chrome) in research preview. The chart below compares the version of the Claude browser extension that we’re launching today against our original launch configuration, when evaluated against an internal adaptive "Best-of-N" attacker that tries and combines many different prompt injection techniques that are known to be effective.

![Grouped bar chart titled “Claude for Chrome Prompt Injection Robustness,” with the note “Lower is better.” It shows attack success rate (%) for four models, each under three conditions: model only, model with old safeguards, and model with improved safeguards. Improved safeguards cut the attack success rate sharply for every model.  Sonnet 4: 13.8% model only, 10.7% with old safeguards, 2.0% with improved safeguards. Sonnet 4.5: 13.8%, 10.8%, and 1.9%. Haiku 4.5: 12.0%, 11.1%, and 2.4%. Opus 4.5: 8.0%, 7.6%, and 1.4%, the lowest rate in the chart. Sample sizes range from about 2,200 to 3,200 attempts per bar.](https://assets.claude.com/6c285615624c5d6274f131aa223320538c49597d.png)

**我们内部 Best-of-N 攻击者的攻击成功率（ASR）。** 越低越好。自适应攻击者在每个环境中获得 100 次尝试。ASR 计算为每个模型所遭遇攻击的百分比。

> **Attack success rate (ASR) of our internal Best-of-N attacker.** Lower is better. An adaptive attacker is given 100 attempts per environment. ASR is computed as a percentage of attacks encountered by each model.

Claude Opus 4.5 在浏览器使用中表现出比先前模型更强的 Prompt 注入稳健性。此外，自浏览器扩展最初预览以来，我们实施了新的防护措施，显著提升了所有 Claude 模型的安全性。

> Claude Opus 4.5 demonstrates stronger prompt injection robustness in browser use than previous models. In addition, since the original preview of the browser extension, we've implemented new safeguards that substantially improve safety across all Claude models.

1% 的攻击成功率——尽管已是显著改进——仍然代表着实质性风险。没有任何浏览器 Agent 能对 Prompt 注入免疫，我们分享这些发现是为了展示进展，而不是宣称问题已经解决。

> A 1% attack success rate—while a significant improvement—still represents meaningful risk. No browser agent is immune to prompt injection, and we share these findings to demonstrate progress, not to claim the problem is solved.

我们的工作聚焦于以下几个方面：

> Our work has focused on the following areas:

**训练 Claude 抵御 Prompt 注入。** 我们使用强化学习，把 Prompt 注入稳健性直接构建进 Claude 的能力中。在模型训练期间，我们让 Claude 接触嵌入模拟网页内容中的 Prompt 注入，并在它正确识别并拒绝遵从恶意指令时给予「奖励」——即便这些指令被设计成显得权威或紧急。

> **Training Claude to resist prompt injection.** We use reinforcement learning to build prompt injection robustness directly into Claude's capabilities. During model training, we expose Claude to prompt injections embedded in simulated web content, and "reward" it when it correctly identifies and refuses to comply with malicious instructions—even when those instructions are designed to appear authoritative or urgent.

**改进我们的分类器。** 我们扫描进入模型上下文窗口的所有不受信任内容，并用[分类器](https://www.anthropic.com/news/constitutional-classifiers)标记潜在的 Prompt 注入。这些分类器检测以各种形式嵌入的对抗性命令——隐藏文本、被操纵的图像、具有欺骗性的 UI 元素——并在识别出攻击时调整 Claude 的行为。自最初的研究预览以来，我们改进了与 Claude for Chrome 搭配使用的分类器，同时也改进了在检测到攻击企图后引导模型行为的干预措施。

> **Improving our classifiers.** We scan all untrusted content that enters the model's context window, and flag potential prompt injections with [classifiers](https://www.anthropic.com/news/constitutional-classifiers). These classifiers detect adversarial commands embedded in various forms—hidden text, manipulated images, deceptive UI elements—and adjust Claude's behavior when they identify an attack. We’ve improved the classifiers we pair with Claude for Chrome since its initial research preview, alongside improvements to the intervention that guides model behavior after they detect an attempted attack.

**规模化的专家人工红队测试。** 人类安全研究者在发现创造性攻击向量方面始终优于自动化系统。我们的内部红队持续探测我们的浏览器 Agent 是否存在脆弱性。我们还参加外部的 [Arena 式挑战](https://app.grayswan.ai/arena/challenge/indirect-prompt-injection/rules)，这些挑战对全行业的稳健性进行基准测试。

> **Scaled expert human red teaming.** Human security researchers consistently outperform automated systems at discovering creative attack vectors. Our internal red team continuously probes our browser agent for vulnerabilities. We also participate in external [Arena-style challenges](https://app.grayswan.ai/arena/challenge/indirect-prompt-injection/rules) that benchmark robustness across the industry.

## 前进之路

> The path forward

万维网是一个对抗性环境，要构建能够在其中安全运行的浏览器 Agent，需要持续保持警惕。Prompt 注入仍是一个活跃的研究领域，我们承诺随着攻击技术的演化，持续投入防御。

> The web is an adversarial environment, and building browser agents that can operate safely within it requires ongoing vigilance. Prompt injection remains an active area of research, and we are committed to investing in defenses as attack techniques evolve.

我们将继续透明地发布我们的进展，既帮助客户做出知情的部署决策，也鼓励业界更广泛地投入应对这一关键挑战。

> We will continue to publish our progress transparently, both to help customers make informed deployment decisions and to encourage broader industry investment in this critical challenge.

如果你有兴趣帮助提升我们的模型和产品对 Prompt 注入的稳健性，欢迎[申请加入我们的团队](https://job-boards.greenhouse.io/anthropic/jobs/4949336008)。

> If you're interested in helping make our models and products more robust to prompt injection, consider [applying to join our team](https://job-boards.greenhouse.io/anthropic/jobs/4949336008).
