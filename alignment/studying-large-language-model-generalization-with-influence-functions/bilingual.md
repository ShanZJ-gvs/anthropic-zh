# 用影响函数研究大语言模型的泛化

> Studying large language model generalization with influence functions

Anthropic Alignment · 2023-08-08 · [英文原文](https://www.anthropic.com/research/studying-large-language-model-generalization-with-influence-functions) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 摘要

> Abstract

为了更好地洞察机器学习模型，从而理解和缓解相关风险，一个潜在宝贵的证据来源是：哪些训练样本对特定行为的贡献最大？影响函数旨在回答一个反事实问题：如果将某个给定序列加入训练集，模型的参数（进而其输出）会发生怎样的变化？影响函数虽已为小模型带来洞见，但由于逆 Hessian 向量积（IHVP）的计算困难，它们难以扩展到大规模语言模型（LLM）。我们使用特征值校正的 Kronecker 分解近似曲率（EK-FAC）近似方法，将影响函数扩展到参数量高达 520 亿的 LLM。在实验中，尽管 IHVP 计算快了几个数量级，EK-FAC 仍达到了与传统影响函数估计器相当的精度。我们研究了两种降低候选训练序列梯度计算成本的算法技术：TF-IDF 过滤和查询批处理。我们利用影响函数研究 LLM 的泛化模式，包括影响模式的稀疏性、随规模增长而增强的抽象能力、数学与编程能力、跨语言泛化以及角色扮演行为。尽管存在许多看似复杂的泛化形式，我们发现了一个出人意料的局限：当关键短语的顺序被调换时，影响会衰减至近乎为零。总的来说，影响函数为我们提供了一个强大的新工具，用于研究 LLM 的泛化特性。

> When trying to gain better visibility into a machine learning model in order to understand and mitigate the associated risks, a potentially valuable source of evidence is: which training examples most contribute to a given behavior? Influence functions aim to answer a counterfactual: how would the model's parameters (and hence its outputs) change if a given sequence were added to the training set? While influence functions have produced insights for small models, they are difficult to scale to large language models (LLMs) due to the difficulty of computing an inverse-Hessian-vector product (IHVP). We use the Eigenvalue-corrected Kronecker-Factored Approximate Curvature (EK-FAC) approximation to scale influence functions up to LLMs with up to 52 billion parameters. In our experiments, EK-FAC achieves similar accuracy to traditional influence function estimators despite the IHVP computation being orders of magnitude faster. We investigate two algorithmic techniques to reduce the cost of computing gradients of candidate training sequences: TF-IDF filtering and query batching. We use influence functions to investigate the generalization patterns of LLMs, including the sparsity of the influence patterns, increasing abstraction with scale, math and programming abilities, cross-lingual generalization, and role-playing behavior. Despite many apparently sophisticated forms of generalization, we identify a surprising limitation: influences decay to near-zero when the order of key phrases is flipped. Overall, influence functions give us a powerful new tool for studying the generalization properties of LLMs.
