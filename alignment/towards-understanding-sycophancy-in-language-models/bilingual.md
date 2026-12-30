# 初探语言模型中的谄媚行为

> Towards understanding sycophancy in language models

Anthropic Alignment · 2023-10-23 · [英文原文](https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

基于人类反馈的强化学习（RLHF）是一种用于训练高质量 AI 助手的流行技术。然而，RLHF 也可能促使模型偏向迎合用户信念的回答，而非如实的回答，这种行为被称为谄媚（sycophancy）。我们研究了谄媚行为在经 RLHF 训练的模型中的普遍程度，以及人类偏好判断是否是其成因。我们首先证明，五个最先进的 AI 助手在四项各不相同的自由形式文本生成任务中一致表现出谄媚行为。为了理解人类偏好是否驱动了 RLHF 模型中这种被广泛观察到的行为，我们分析了现有的人类偏好数据。我们发现，当回答与用户的观点一致时，它更可能受到偏好。此外，无论是人类还是偏好模型（PM），都有不可忽略的比例偏好写得更具说服力的谄媚回答，而非正确的回答。针对偏好模型优化模型输出时，有时也会为了谄媚而牺牲真实性。总体而言，我们的结果表明，谄媚是 RLHF 模型的一种普遍行为，其部分成因可能是人类偏好判断本身偏向谄媚的回答。

> Reinforcement learning from human feedback (RLHF) is a popular technique for training high-quality AI assistants. However, RLHF may also encourage model responses that match user beliefs over truthful responses, a behavior known as sycophancy. We investigate the prevalence of sycophancy in RLHF-trained models and whether human preference judgments are responsible. We first demonstrate that five state-of-the-art AI assistants consistently exhibit sycophancy behavior across four varied free-form text-generation tasks. To understand if human preferences drive this broadly observed behavior of RLHF models, we analyze existing human preference data. We find that when a response matches a user’s views, it is more likely to be preferred. Moreover, both humans and preference models (PMs) prefer convincingly-written sycophantic responses over correct ones a non-negligible fraction of the time. Optimizing model outputs against PMs also sometimes sacrifices truthfulness in favor of sycophancy. Overall, our results indicate that sycophancy is a general behavior of RLHF models, likely driven in part by human preference judgments favoring sycophantic responses.
