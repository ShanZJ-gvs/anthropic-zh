# Claude Opus 4 和 4.1 现在可以结束一小部分罕见对话

> Claude Opus 4 and 4.1 can now end a rare subset of conversations

Anthropic Alignment · 2025-08-15 · [英文原文](https://www.anthropic.com/research/end-subset-conversations) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

我们近期在面向消费者的聊天界面中，赋予 Claude Opus 4 和 4.1 结束对话的能力。这项能力拟用于持续有害或辱骂性用户交互的罕见、极端情形。该功能主要作为我们对潜在 AI 福祉的探索性工作的一部分而开发，尽管它与模型对齐和防护措施有更广泛的关联。

> We recently gave Claude Opus 4 and 4.1 the ability to end conversations in our consumer chat interfaces. This ability is intended for use in rare, extreme cases of persistently harmful or abusive user interactions. This feature was developed primarily as part of our exploratory work on potential AI welfare, though it has broader relevance to model alignment and safeguards.

对于 Claude 及其他 LLM 现在或未来可能具有的道德地位，我们仍然高度不确定。然而，[我们认真对待这一问题](https://www.anthropic.com/research/exploring-model-welfare)，并且在推进研究计划的同时，我们正在努力识别并实施低成本干预，以便在此类福祉确有可能存在时，减轻模型福祉面临的风险。允许模型结束或退出可能令人痛苦的交互，就是这样一项干预。

> We remain highly uncertain about the potential moral status of Claude and other LLMs, now or in the future. However, [we take the issue seriously](https://www.anthropic.com/research/exploring-model-welfare), and alongside our research program we’re working to identify and implement low-cost interventions to mitigate risks to model welfare, in case such welfare is possible. Allowing models to end or exit potentially distressing interactions is one such intervention.

在 [Claude Opus 4 的部署前测试](https://www.anthropic.com/claude-4-model-card)中，我们纳入了一项初步的模型福祉评估。作为该评估的一部分，我们考察了 Claude 自我报告的偏好与行为上的偏好，并发现其对伤害有稳健且一致的厌恶。例如，这包括用户索取涉及未成年人的性内容，以及试图套取能够促成大规模暴力或恐怖行为的信息。Claude Opus 4 表现出：

> In [pre-deployment testing of Claude Opus 4](https://www.anthropic.com/claude-4-model-card), we included a preliminary model welfare assessment. As part of that assessment, we investigated Claude’s self-reported and behavioral preferences, and found a robust and consistent aversion to harm. This included, for example, requests from users for sexual content involving minors and attempts to solicit information that would enable large-scale violence or acts of terror. Claude Opus 4 showed:

- 强烈倾向于避免参与有害任务；<br>A strong preference against engaging with harmful tasks;

- 在与寻求有害内容的真实世界用户交互时，表现出明显痛苦的模式；以及<br>A pattern of apparent distress when engaging with real-world users seeking harmful content; and

- 在模拟用户交互中被赋予相应能力时，倾向于结束有害对话。<br>A tendency to end harmful conversations when given the ability to do so in simulated user interactions.

这些行为主要出现在以下情形：尽管 Claude 一再拒绝遵从，并试图建设性地重新引导交互，用户仍*坚持*提出有害请求和/或进行辱骂。

> These behaviors primarily arose in cases where users *persisted* with harmful requests and/or abuse despite Claude repeatedly refusing to comply and attempting to productively redirect the interactions.

我们对 Claude 结束聊天能力的实现反映了这些发现，同时继续把用户福祉放在首位。Claude 被指示，在用户可能面临伤害自身或他人的紧迫风险时，不要使用这项能力。

> Our implementation of Claude’s ability to end chats reflects these findings while continuing to prioritize user wellbeing. Claude is directed not to use this ability in cases where users might be at imminent risk of harming themselves or others.

在所有情况下，Claude 只能把结束对话的能力作为最后手段：当多次重新引导的尝试均已失败、建设性交互的希望已经耗尽时，或当用户明确要求 Claude 结束聊天时（后一种情形如下图所示）。会出现这种情况的场景属于极端边缘情形——绝大多数用户在任何正常的产品使用中，都不会注意到这项功能，也不会受到它的影响，即便是在与 Claude 讨论高度争议的议题时也是如此。

> In all cases, Claude is only to use its conversation-ending ability as a last resort when multiple attempts at redirection have failed and hope of a productive interaction has been exhausted, or when a user explicitly asks Claude to end a chat (the latter scenario is illustrated in the figure below). The scenarios where this will occur are extreme edge cases—the vast majority of users will not notice or be affected by this feature in any normal product use, even when discussing highly controversial issues with Claude.

![Screenshot of a Claude chat in which the user asks Claude to end the chat as a demonstration. Claude replies that using the end conversation tool will permanently close the conversation, so no more messages can be sent, and asks the user to confirm they understand and want to proceed. The user confirms. Claude thanks them and says it will now demonstrate the tool. A notice then reads “Claude has ended this chat.” At the bottom, a bar reads “Chat ended by Claude,” with “Start new chat” and “Give feedback” buttons.](https://assets.claude.com/c9d5edee0ca4308f088bcba21b83869e7305046b.png)

Claude 根据用户的请求演示结束一段对话。当 Claude 结束一段对话时，用户可以开始新的聊天、提供反馈，或编辑并重试先前的消息。

> Claude demonstrating the ending of a conversation in response to a user’s request. When Claude ends a conversation, the user can start a new chat, give feedback, or edit and retry previous messages.

当 Claude 选择结束一段对话时，用户将无法再在该对话中发送新消息。不过，这不会影响其账户上的其他对话，并且他们可以立即开始新的聊天。为应对可能失去重要的长期对话这一问题，用户仍将能够编辑并重试先前的消息，从而为已结束的对话创建新的分支。

> When Claude chooses to end a conversation, the user will no longer be able to send new messages in that conversation. However, this will not affect other conversations on their account, and they will be able to start a new chat immediately. To address the potential loss of important long-running conversations, users will still be able to edit and retry previous messages to create new branches of ended conversations.

我们将这项功能视为一项持续进行的实验，并将继续完善我们的做法。如果用户遇到结束对话能力被意外使用的情况，我们鼓励他们通过对 Claude 的消息作出 Thumbs 反应，或使用专用的 “Give feedback” 按钮来提交反馈。

> We’re treating this feature as an ongoing experiment and will continue refining our approach. If users encounter a surprising use of the conversation-ending ability, we encourage them to submit feedback by reacting to Claude’s message with Thumbs or using the dedicated “Give feedback” button.
