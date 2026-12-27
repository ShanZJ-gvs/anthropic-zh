# Claude Opus 4 和 4.1 现在可以结束一小部分罕见对话

Anthropic Alignment · 2025-08-15 · [英文原文](https://www.anthropic.com/research/end-subset-conversations) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

我们近期在面向消费者的聊天界面中，赋予 Claude Opus 4 和 4.1 结束对话的能力。这项能力拟用于持续有害或辱骂性用户交互的罕见、极端情形。该功能主要作为我们对潜在 AI 福祉的探索性工作的一部分而开发，尽管它与模型对齐和防护措施有更广泛的关联。

对于 Claude 及其他 LLM 现在或未来可能具有的道德地位，我们仍然高度不确定。然而，[我们认真对待这一问题](https://www.anthropic.com/research/exploring-model-welfare)，并且在推进研究计划的同时，我们正在努力识别并实施低成本干预，以便在此类福祉确有可能存在时，减轻模型福祉面临的风险。允许模型结束或退出可能令人痛苦的交互，就是这样一项干预。

在 [Claude Opus 4 的部署前测试](https://www.anthropic.com/claude-4-model-card)中，我们纳入了一项初步的模型福祉评估。作为该评估的一部分，我们考察了 Claude 自我报告的偏好与行为上的偏好，并发现其对伤害有稳健且一致的厌恶。例如，这包括用户索取涉及未成年人的性内容，以及试图套取能够促成大规模暴力或恐怖行为的信息。Claude Opus 4 表现出：

- 强烈倾向于避免参与有害任务；

- 在与寻求有害内容的真实世界用户交互时，表现出明显痛苦的模式；以及

- 在模拟用户交互中被赋予相应能力时，倾向于结束有害对话。

这些行为主要出现在以下情形：尽管 Claude 一再拒绝遵从，并试图建设性地重新引导交互，用户仍*坚持*提出有害请求和/或进行辱骂。

我们对 Claude 结束聊天能力的实现反映了这些发现，同时继续把用户福祉放在首位。Claude 被指示，在用户可能面临伤害自身或他人的紧迫风险时，不要使用这项能力。

在所有情况下，Claude 只能把结束对话的能力作为最后手段：当多次重新引导的尝试均已失败、建设性交互的希望已经耗尽时，或当用户明确要求 Claude 结束聊天时（后一种情形如下图所示）。会出现这种情况的场景属于极端边缘情形——绝大多数用户在任何正常的产品使用中，都不会注意到这项功能，也不会受到它的影响，即便是在与 Claude 讨论高度争议的议题时也是如此。

![Screenshot of a Claude chat in which the user asks Claude to end the chat as a demonstration. Claude replies that using the end conversation tool will permanently close the conversation, so no more messages can be sent, and asks the user to confirm they understand and want to proceed. The user confirms. Claude thanks them and says it will now demonstrate the tool. A notice then reads “Claude has ended this chat.” At the bottom, a bar reads “Chat ended by Claude,” with “Start new chat” and “Give feedback” buttons.](https://assets.claude.com/c9d5edee0ca4308f088bcba21b83869e7305046b.png)

Claude 根据用户的请求演示结束一段对话。当 Claude 结束一段对话时，用户可以开始新的聊天、提供反馈，或编辑并重试先前的消息。

当 Claude 选择结束一段对话时，用户将无法再在该对话中发送新消息。不过，这不会影响其账户上的其他对话，并且他们可以立即开始新的聊天。为应对可能失去重要的长期对话这一问题，用户仍将能够编辑并重试先前的消息，从而为已结束的对话创建新的分支。

我们将这项功能视为一项持续进行的实验，并将继续完善我们的做法。如果用户遇到结束对话能力被意外使用的情况，我们鼓励他们通过对 Claude 的消息作出 Thumbs 反应，或使用专用的 “Give feedback” 按钮来提交反馈。
