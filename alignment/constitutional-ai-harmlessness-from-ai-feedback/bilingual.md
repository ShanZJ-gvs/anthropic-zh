# Constitutional AI：以 AI 反馈实现无害性

> Constitutional AI: Harmlessness from AI feedback

Anthropic Alignment · 2022-12-15 · [英文原文](https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

随着人工智能系统能力的增强，我们希望借助它们来监督其他 AI。我们试验了通过自我改进来训练无害 AI 助手的方法，全程无需任何标注有害输出的人工标签。人工监督仅通过一组规则或原则来提供，因此我们将这种方法称为“Constitutional AI”。这一过程同时包含监督学习和强化学习两个阶段。在监督学习阶段，我们从初始模型采样，生成自我批评与修订后的回答，再用这些修订后的回答微调原模型。在强化学习阶段，我们从微调后的模型采样，用模型评估两个样本中哪个更好，再用这一 AI 偏好数据集训练偏好模型。随后我们以偏好模型作为奖励信号进行强化学习训练，即采用“基于 AI 反馈的强化学习”（RLAIF）。最终，我们训练出了一个无害但不回避问题的 AI 助手：面对有害请求，它会通过解释自己反对的理由来正面回应。监督学习和强化学习两种方法都可以利用思维链式推理，提升经人工评判的性能以及 AI 决策的透明度。这些方法使得对 AI 行为的控制更加精确，同时所需的人工标签大幅减少。

> As AI systems become more capable, we would like to enlist their help to supervise other AIs. We experiment with methods for training a harmless AI assistant through self-improvement, without any human labels identifying harmful outputs. The only human oversight is provided through a list of rules or principles, and so we refer to the method as 'Constitutional AI'. The process involves both a supervised learning and a reinforcement learning phase. In the supervised phase we sample from an initial model, then generate self-critiques and revisions, and then finetune the original model on revised responses. In the RL phase, we sample from the finetuned model, use a model to evaluate which of the two samples is better, and then train a preference model from this dataset of AI preferences. We then train with RL using the preference model as the reward signal, i.e. we use 'RL from AI Feedback' (RLAIF). As a result we are able to train a harmless but non-evasive AI assistant that engages with harmful queries by explaining its objections to them. Both the SL and RL methods can leverage chain-of-thought style reasoning to improve the human-judged performance and transparency of AI decision making. These methods make it possible to control AI behavior more precisely and with far fewer human labels.

### 政策备忘录

> Policy Memo

[Constitutional AI 政策备忘录](https://assets.claude.com/7512771452629584566b6303311496c262da1006.pdf)

> [Constitutional AI Policy Memo](https://assets.claude.com/7512771452629584566b6303311496c262da1006.pdf)
