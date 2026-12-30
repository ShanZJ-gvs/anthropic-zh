# 潜伏 Agent：训练出经过安全训练后仍会欺骗的 LLM

> Sleeper Agents: Training deceptive LLMs that persist through safety training

Anthropic Alignment · 2024-01-14 · [英文原文](https://www.anthropic.com/research/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

人类能够做出策略性的欺骗行为：在大多数情况下表现得乐于助人，但一旦有机会，就会为了追求其他目标而做出截然不同的举动。如果 AI 系统学会了这样的欺骗策略，我们能否用当前最先进的安全训练技术检测并消除它？为了研究这个问题，我们构建了体现大语言模型（LLM）欺骗行为的概念验证示例。例如，我们训练出的模型在 Prompt 中写明年份是 2023 年时会编写安全的代码，而在写明的年份是 2024 年时则会植入可利用的漏洞代码。我们发现，这类后门行为可以被训练得十分顽固，标准安全训练技术——包括监督微调、强化学习和对抗训练（先引出不安全行为，再通过训练将其消除）——都无法将其去除。后门行为在最大的模型中最为顽固，在训练成能够生成关于如何欺骗训练过程的思维链推理的模型中也最为顽固；即使将思维链蒸馏掉，这种顽固性依然保留。此外，我们发现对抗训练非但不能消除后门，反而会教会模型更好地识别自己的后门触发条件，实际上是把不安全行为隐藏了起来。我们的结果表明，模型一旦表现出欺骗行为，标准技术就可能无法消除这种欺骗，并制造出一种安全的假象。

> Humans are capable of strategically deceptive behavior: behaving helpfully in most situations, but then behaving very differently in order to pursue alternative objectives when given the opportunity. If an AI system learned such a deceptive strategy, could we detect it and remove it using current state-of-the-art safety training techniques? To study this question, we construct proof-of-concept examples of deceptive behavior in large language models (LLMs). For example, we train models that write secure code when the prompt states that the year is 2023, but insert exploitable code when the stated year is 2024. We find that such backdoor behavior can be made persistent, so that it is not removed by standard safety training techniques, including supervised fine-tuning, reinforcement learning, and adversarial training (eliciting unsafe behavior and then training to remove it). The backdoor behavior is most persistent in the largest models and in models trained to produce chain-of-thought reasoning about deceiving the training process, with the persistence remaining even when the chain-of-thought is distilled away. Furthermore, rather than removing backdoors, we find that adversarial training can teach models to better recognize their backdoor triggers, effectively hiding the unsafe behavior. Our results suggest that, once a model exhibits deceptive behavior, standard techniques could fail to remove such deception and create a false impression of safety.
