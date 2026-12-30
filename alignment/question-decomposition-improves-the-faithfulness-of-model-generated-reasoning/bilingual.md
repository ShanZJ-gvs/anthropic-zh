# 问题分解提升模型生成推理的忠实性

> Question decomposition improves the faithfulness of model-generated reasoning

Anthropic Alignment · 2023-07-18 · [英文原文](https://www.anthropic.com/research/question-decomposition-improves-the-faithfulness-of-model-generated-reasoning) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

随着大型语言模型（LLM）执行的任务愈发困难，验证其行为的正确性与安全性也变得更加困难。帮助应对这一问题的一种方法，是促使 LLM 外化其推理，例如让它们在回答问题的同时逐步生成推理过程（Chain-of-Thought，即思维链，简称 CoT）。这些推理或许能让我们检查模型执行任务时所经历的过程。然而，这一方法依赖于所述推理能忠实反映模型的真实推理，而这并不总是成立。为了改进思维链推理的忠实性，我们让模型通过将问题分解为子问题来生成推理。基于分解的方法在问答任务上表现强劲，有时接近思维链的水平，同时在若干近期提出的指标上提升了模型所述推理的忠实性。通过强制模型在各自独立的上下文中回答更简单的子问题，我们大幅提升了模型生成推理相对于思维链的忠实性，同时仍获得思维链的一部分性能收益。我们的结果表明，提升模型生成推理的忠实性是可行的；持续的改进或许能带来让我们得以验证 LLM 行为正确性与安全性的推理。

> As large language models (LLMs) perform more difficult tasks, it becomes harder to verify the correctness and safety of their behavior. One approach to help with this issue is to prompt LLMs to externalize their reasoning, e.g., by having them generate step-by-step reasoning as they answer a question (Chain-of-Thought; CoT). The reasoning may enable us to check the process that models use to perform tasks. However, this approach relies on the stated reasoning faithfully reflecting the model’s actual reasoning, which is not always the case. To improve over the faithfulness of CoT reasoning, we have models generate reasoning by decomposing questions into subquestions. Decomposition-based methods achieve strong performance on question-answering tasks, sometimes approaching that of CoT while improving the faithfulness of the model’s stated reasoning on several recently-proposed metrics. By forcing the model to answer simpler subquestions in separate contexts, we greatly increase the faithfulness of model-generated reasoning over CoT, while still achieving some of the performance gains of CoT. Our results show it is possible to improve the faithfulness of model-generated reasoning; continued improvements may lead to reasoning that enables us to verify the correctness and safety of LLM behavior.
