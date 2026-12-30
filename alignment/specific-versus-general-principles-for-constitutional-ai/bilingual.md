# Constitutional AI 的具体原则与通用原则

> Specific versus general principles for Constitutional AI

Anthropic Alignment · 2023-10-24 · [英文原文](https://www.anthropic.com/research/specific-versus-general-principles-for-constitutional-ai) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

人类反馈可以防止对话模型说出明显有害的言论，但可能无法自动缓解那些微妙的问题行为，比如模型宣称希望自我保存或追求权力。Constitutional AI 提供了另一种选择：用 AI 模型的反馈取代人类反馈，而这些模型仅以一份书面原则清单为条件。我们发现这一方法能有效防止此类行为的表达。简单原则的成功促使我们追问：模型能否仅凭一条书面原则学会一般性的伦理行为？为了验证这一点，我们用一条大意可表述为“做对人类最有利的事”的原则进行了实验。我们发现，最大的对话模型能够从这份简短的宪法中泛化，得到的无害助手不会宣称对权力等特定动机抱有兴趣。因此，一条通用原则或许能在一定程度上免去针对潜在有害行为编制冗长宪法清单的需要。不过，更详细的宪法仍能提升对特定类型危害的细粒度控制。这表明，通用原则与具体原则对于安全地引导 AI 都有价值。

> Human feedback can prevent overtly harmful utterances in conversational models, but may not automatically mitigate subtle problematic behaviors such as a stated desire for self-preservation or power. Constitutional AI offers an alternative, replacing human feedback with feedback from AI models conditioned only on a list of written principles. We find this approach effectively prevents the expression of such behaviors. The success of simple principles motivates us to ask: can models learn general ethical behaviors from only a single written principle? To test this, we run experiments using a principle roughly stated as "do what's best for humanity." We find that the largest dialogue models can generalize from this short constitution, resulting in harmless assistants with no stated interest in specific motivations like power. A general principle may thus partially avoid the need for a long list of constitutions targeting potentially harmful behaviors. However, more detailed constitutions still improve fine-grained control over specific types of harms. This suggests both general and specific principles have value for steering AI safely.
