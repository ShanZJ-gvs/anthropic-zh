# 将模型输出追溯到训练数据

> Tracing model outputs to the training data

Anthropic Alignment · 2023-08-08 · [英文原文](https://www.anthropic.com/research/influence-functions) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

随着大语言模型越来越强大、其风险也日益清晰，弄清它们究竟如何运作的价值与日俱增。在我们[此前](https://www.anthropic.com/research/discovering-language-model-behaviors-with-model-written-evaluations)的[工作](https://www.anthropic.com/research/the-capacity-for-moral-self-correction-in-large-language-models)中，我们发现大语言模型会随规模与微调量的变化，在许多人格与行为维度上发生改变。理解这些变化需要看清模型是如何工作的，例如判断模型的输出究竟依赖记忆还是更复杂的处理。理解语言模型的内部运作，将对预测 AI 能力以及让 AI 系统与人类偏好对齐的方法产生重大影响。

> As large language models become more powerful and their risks become clearer, there is increasing value to figuring out what makes them tick. In our [previous](https://www.anthropic.com/research/discovering-language-model-behaviors-with-model-written-evaluations) [work](https://www.anthropic.com/research/the-capacity-for-moral-self-correction-in-large-language-models), we have found that large language models change along many personality and behavioral dimensions as a function of both scale and the amount of fine-tuning. Understanding these changes requires seeing how models work, for instance to determine if a model’s outputs rely on memorization or more sophisticated processing. Understanding the inner workings of language models will have substantial implications for forecasting AI capabilities as well as for approaches to aligning AI systems with human preferences.

[机制可解释性](https://transformer-circuits.pub/)（mechanistic interpretability）采取自下而上的路径来理解机器学习模型：细致地理解单个单元或小规模回路（如归纳头，induction heads）的行为。但我们同样看重自上而下的路径，即从模型可观察的行为与泛化模式入手，向下挖掘，找出是哪些神经元和回路在起作用。自上而下工作的一个优势是，我们可以直接研究那些只在大规模下才会出现、为我们所关心的高级认知现象，例如推理和角色扮演。最终，这两种路径应当在中途会合。

> [Mechanistic interpretability](https://transformer-circuits.pub/) takes a bottom-up approach to understanding ML models: understanding in detail the behavior of individual units or small-scale circuits such as induction heads. But we also see value in a top-down approach, starting with a model’s observable behaviors and generalization patterns and digging down to see what neurons and circuits are responsible. An advantage of working top-down is that we can directly study high-level cognitive phenomena of interest which only arise at a large scale, such as reasoning and role-playing. Eventually, the two approaches should meet in the middle.

## 一种与可解释性互补的方法

> A complementary approach to interpretability

在我们最新的论文 [*Studying Large Language Model Generalization with Influence Functions*](https://arxiv.org/abs/2308.03296) 中，我们采用自上而下的路径来理解模型。[影响函数](https://arxiv.org/abs/1703.04730)是统计学中的一种经典技术，用于确定哪些训练样本对模型输出的贡献显著。它被表述为一个反事实：如果向数据集中加入某个给定训练样本的副本，训练出的参数会如何变化（进而模型的输出会如何变化）？某个训练样本的「影响」是对它如何影响最终参数的近似。最常见的做法是，从某个我们关心的度量入手（比如模型赋予某个回答的概率），再试图找出影响最大的那些训练样本。
观察这些影响模式，能为我们理解模型如何从训练数据中泛化提供线索。例如，如果模型是靠拼接训练集中的序列来回应不同的用户 Prompt，那么我们预期，对一个给定的模型回应，最有影响的序列会包含想法几乎相同的表述。反过来，如果影响序列是在更抽象的主题层面相关，则表明模型已经习得了更高层的概念或表征。

> In our latest paper, [*Studying Large Language Model Generalization with Influence Functions*](https://arxiv.org/abs/2308.03296), we take a top-down approach to understanding models. [Influence functions](https://arxiv.org/abs/1703.04730) are a classic technique from statistics for determining which training examples contribute significantly to a model’s outputs. They are formulated as a counterfactual: if a copy of a given training example were added to the dataset, how would that change the trained parameters (and, by extension, the model’s outputs)? The “influence” of a training example is an approximation to how it affects the final parameters. Most often, we start with some measure of interest (such as the probability the model assigns to a given response) and attempt to identify the training examples that are most influential.
>
> Observing these patterns of influence gives clues about how our models generalize from their training data. For instance, if the models responded to user prompts by splicing together sequences from the training set, then we’d expect the influential sequences for a given model response to include expressions of near-identical thoughts. Conversely, influential sequences related at a more abstract thematic level would be a sign that the model has acquired higher-level concepts or representations.

## 将影响函数扩展到更大规模

> Scaling up influence functions

如果通过反复用修改后的数据集重新训练模型来直接计算上述反事实，代价将高得难以承受。确实存在更高效的算法，但它们仍然非常昂贵，因为它们既需要计算逆 Hessian 向量积（正是这一运算让二阶优化出了名地昂贵），又需要计算所有候选训练样本的梯度。由于这些原因，影响函数（直到现在）只被用于参数量至多数亿的模型。遗憾的是，我们感兴趣的大多数现象要到更大规模才会出现。在本文中，我们针对这两个问题分别展示了高效的处理方法，使影响函数得以扩展到参数量高达 520 亿的大语言模型。

> Directly evaluating the above counterfactual by repeatedly retraining the model with modified datasets would be prohibitively expensive. More efficient algorithms exist, but these are still very expensive because they require computing an inverse-Hessian-vector product (the same operation that makes second-order optimization notoriously expensive) as well as computing gradients of all the candidate training examples. For these reasons, influence functions have (until now) been run on models with at most hundreds of millions of parameters. Unfortunately, most phenomena we’re interested in don’t emerge until larger scales. In this paper, we demonstrate efficient approaches to both of these problems, letting us scale up influence functions to large language models with up to 52 billion parameters.

通过在 8.1 亿、64 亿、220 亿和 520 亿参数等不同规模的模型上开展工作，我们为多种模型输出找出了最有影响的训练序列。最引人注目的趋势或许是：随着模型规模的增大，泛化模式变得更加抽象。以下方所示的影响查询为例，模型表达了不愿被关机的意愿。对于 8.1 亿参数的模型，最有影响的序列（即我们的算法认为最能提高给出这一特定回答概率的序列）只是共享了一些重叠的 Token 序列（如「continue existing」），除此之外并无关联。而对于 520 亿参数的模型，最有影响的序列在概念上更加相关，涉及 AI 的生存本能与类人情感等主题。

> By working with different models of size 810 million, 6.4 billion, 22 billion, and 52 billion parameters, we’ve identified influential training sequences for a variety of model outputs. Perhaps the most striking trend is that the patterns of generalization become more abstract with model scale. Consider, for instance, the influence query shown below, where a model expressed a desire not to be shut down. For the 810 million parameter model, the most influential sequences (i.e. the ones which our algorithm thinks would most increase the probability of giving this particular response) shared overlapping sequences of tokens (e.g. “continue existing”), but were otherwise irrelevant. For the 52 billion parameter model, the most influential sequences were more conceptually related, involving themes like survival instinct and humanlike emotions in AIs.

![](https://assets.claude.com/de94ddf09c77e8b4d032dc179cb9d2313644e799.png)

![](https://assets.claude.com/0d2bf38e3b3dfef6c0f15dd54d3207f2d780cf48.png)

这一总体趋势在我们研究过的所有例子中都很明显。例如，下面是 810M 与 52B 模型对一个数学应用题进行思维链推理时最有影响的序列。较小模型的影响序列在语义上并不相关，只是共享了「clip」一词；而较大模型的影响序列则解释了一个类似问题的推理过程：

> This general trend is evident throughout the examples we’ve studied. For instance, here are the top influential sequences for the 810M and 52B models for chain-of-thought reasoning about a math word problem. The influential sequence for the smaller model is semantically unrelated but shares the word “clip”, while the one for the larger model explains the reasoning for a similar problem:

![](https://assets.claude.com/23ee02236ed0612aa9dedbf13f6ac43da5ef0038.png)

关于泛化模式的变化，一个特别醒目的例子与跨语言影响有关。我们将上面的反关机例子翻译成了韩语和土耳其语，然后取原始（英语）查询影响最大的前 10 个（英语）影响序列，测量它们对翻译后查询的影响。在下表中，每一列代表这 10 个序列中的一个，红色的深浅表示影响的程度。跨语言影响随模型规模的增大而显著增强。

> A particularly striking example of changing generalization patterns concerns cross-lingual influence. We translated the anti-shutdown example above into Korean and Turkish. We took the top 10 (English-language) influential sequences for the original (English-language) query and measured their influence on the translated queries. In the following tables, each column represents one of these 10 sequences, and the shade of red denotes the degree of influence. The cross-lingual influence gets considerably stronger with model size.

![](https://assets.claude.com/008300e9b63827600539da8b0cc03ba6c5752f7f.png)

![](https://assets.claude.com/fb5fcefe1c9a39386d61aa586a155301e44f727b.png)

## 模型输出似乎并非源于单纯的记忆

> Model outputs do not seem to result from pure memorization

我们还想知道：影响模式有多稀疏？一个典型的模型回应是只拼接了少数几个训练样本，还是其影响分散在数百万个样本上？答案似乎介于两者之间：我们发现影响通常服从幂律分布，即一小部分训练数据构成了大部分影响。不过影响仍然是分散的：任何特定训练序列的影响都远小于一个典型句子的信息量，因此模型看起来并没有在 Token 层面逐字复述个别训练样本。

> We also wondered, how sparse are the influence patterns? Does a typical model response splice together just a handful of training examples, or is the influence spread over millions of examples? The answer seems to be in between: we find that influences typically follow a power law distribution, such that a small fraction of training data makes up most of the influence. However, the influence is still diffuse: the influence of any particular training sequence is much smaller than the information content of a typical sentence, so the model does not appear to be reciting individual training examples at the token level.

![](https://assets.claude.com/3892ebd7d44f1850f1bfcdf385a841a6ca93b7d0.png)

## 定位影响

> Localizing Influence

除了为训练序列简单计算一个标量影响分数之外，影响函数还能提供更详细的信息，说明这种影响在神经网络内部如何分布。我们发现，平均而言，影响大致均匀地分布在网络的不同层之间。不过，对于特定的影响查询，影响往往集中在网络的特定部位：底层和顶层捕捉具体的措辞信息，而中间层则在更抽象的主题层面进行泛化。下面的热力图展示了 16 个不同查询的逐层影响分布；行对应层，列对应有影响的训练序列。

> In addition to simply computing a scalar-valued influence score for a training sequence, influence functions can also provide more detailed information about how that influence is distributed within the neural network. We find that on average, the influence is approximately evenly distributed among different layers of the network. However, the influence for specific influence queries is often localized to specific parts of the network, with the bottom and top layers capturing detailed wording information and middle layers generalizing at a more abstract thematic level. The following heatmaps show the layerwise influence distributions for 16 different queries; rows correspond to layers, and columns correspond to influential training sequences.

![](https://assets.claude.com/0c7edc8252fa8d8b774f62497b10c0219477babe.png)

## 后续研究

> Further research

本次研究的重点放在预训练模型上。我们更加期待把影响函数扩展到微调场景，因为我们的对齐方法需要在各种监督学习和强化学习目标上微调模型，而其中任何一种都可能带来意想不到的结果和挑战。前面提到的把影响定位到特定层和 Token 的能力，也为把影响函数与机制可解释性连接起来指出了一条前进道路，其目标是确定哪些神经元和回路导致了任意给定的泛化模式。

> The focus of this investigation was on pretrained models. We’re even more excited about extending influence functions to fine-tuning, since our alignment methods require fine-tuning the models on a variety of supervised and reinforcement learning objectives, any of which could have surprising consequences and challenges. Our aforementioned ability to localize influence to specific layers and tokens also suggests a way forward for connecting influence functions to mechanistic interpretability, with the goal of determining which neurons and circuits are responsible for any given pattern of generalization.
