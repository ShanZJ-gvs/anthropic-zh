# 测量思维链推理的忠实性

> Measuring faithfulness in Chain-of-Thought reasoning

Anthropic Alignment · 2023-07-18 · [英文原文](https://www.anthropic.com/research/measuring-faithfulness-in-chain-of-thought-reasoning) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

当大语言模型（LLM）在回答问题前先生成逐步的「思维链」（Chain-of-Thought，简称 CoT）推理时，其表现会更好，但这种所述推理是否忠实解释了模型的实际推理（即其回答问题的过程），仍不清楚。我们通过考察在干预思维链（例如向其中添加错误或对其改写）时模型预测如何变化，检验了关于思维链推理何以可能不忠实的若干假设。模型在预测答案时会在多大程度上依赖思维链，在不同任务间呈现很大差异：有时高度依赖思维链，有时则基本忽略它。思维链带来的性能提升似乎并非仅仅来自其增加的测试时计算，也不是来自经由思维链特定措辞所编码的信息。随着模型变得更大、更强，在我们研究的大多数任务上，它们生成推理的忠实性反而下降。总体而言，我们的结果表明，只要谨慎选择模型规模与任务等条件，思维链是可以做到忠实的。

> Large language models (LLMs) perform better when they produce step-by-step, “Chain-of-Thought” (CoT) reasoning before answering a question, but it is unclear if the stated reasoning is a faithful explanation of the model’s actual reasoning (i.e., its process for answering the question). We investigate hypotheses for how CoT reasoning may be unfaithful, by examining how the model predictions change when we intervene on the CoT (e.g., by adding mistakes or paraphrasing it). Models show large variation across tasks in how strongly they condition on the CoT when predicting their answer, sometimes relying heavily on the CoT and other times primarily ignoring it. CoT’s performance boost does not seem to come from CoT’s added test-time compute alone or from information encoded via the particular phrasing of the CoT. As models become larger and more capable, they produce less faithful reasoning on most tasks we study. Overall, our results suggest that CoT can be faithful if the circumstances such as the model size and task are carefully chosen.
