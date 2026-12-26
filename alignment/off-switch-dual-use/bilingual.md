# AI 模型中双重用途知识的关闭开关

> An off switch for dual-use knowledge in AI models

Anthropic Alignment · 2026-07-08 · [英文原文](https://www.anthropic.com/research/off-switch-dual-use) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*本文介绍由* *[AE Studio](https://ae.studio/alignment)* *与 Anthropic 合作开展的研究。*

> *This post describes research conducted by* *[AE Studio](https://ae.studio/alignment)* *in collaboration with Anthropic.*

前沿 AI 模型除其他方面外，也是一个庞大的知识库。其中一部分知识属于*双重用途*，也就是既可用于善，也可用于恶。例如，网络安全知识可以帮助修补关键安全漏洞，也可以被用来利用这些漏洞。病毒学知识可以帮助研究者研制疫苗，但也可以帮助恶意行为者设计致命病原体。理想情况下，我们希望同时兼顾三个彼此独立的目标：第一，以尽可能精准的方式限制对双重用途能力的访问；第二，允许可信用户出于有益目的使用这些同样的能力；第三，做到这一切的同时，不影响模型在任何其他任务上的表现。

> A frontier AI model is, among other things, a large store of knowledge. Some of that knowledge is *dual use*, meaning it can be used for good or for bad. For example, knowledge of cybersecurity can help patch critical security vulnerabilities, or it can be used to exploit them. Knowledge of virology can help a researcher create a vaccine, but it can also help a malicious actor design a deadly pathogen. Ideally, we would be able to balance three separate goals: first, limiting access to dual-use capabilities in as surgical a way as possible; second, allowing trusted users to access those same capabilities for beneficial purposes; and third, doing all this without affecting the model’s performance on any other task.

现有防护措施并不完善。我们训练模型拒绝有害请求，并用分类器筛查输入和输出中的危险内容。这些防护层用于防范危险输出——但它们不会改变底层模型中存储的知识。尽管有这些防护，足够坚决的攻击者仍可能试图对模型实施[越狱](https://www.anthropic.com/news/fable-safeguards-jailbreak-framework)，突破其防御以获取双重用途知识。

> Current safeguards are imperfect. We train models to refuse harmful requests and use classifiers to screen inputs and outputs for dangerous content. These layers of protection guard against dangerous outputs—but they don’t change the knowledge stored in the underlying model. Despite our safeguards, a sufficiently determined attacker may still try to [jailbreak](https://www.anthropic.com/news/fable-safeguards-jailbreak-framework) the model, working past its defenses to access the dual-use knowledge.

更稳健的防滥用保护，是控制模型知道什么。我们此前已经探索过这一点：在早期工作中，我们[从预训练数据中过滤掉了有关化学、生物、放射性与核武器的信息](https://alignment.anthropic.com/2025/pretraining-data-filtering/)，随后又表明[双重用途知识可以被限制在模型权重中一块可移除的切片里](https://alignment.anthropic.com/2025/selective-gradient-masking/)。但过滤是一种粗放手段。它只会得到一个能力集合固定的模型。若使用过滤，当你既想要一个*能够*讨论高级病毒学的模型版本——例如部署在经过审查的生物安全实验室中——又想要另一个不能这样做的版本时，就必须分别训练两个模型。尤其是对前沿模型而言（它们规模很大，训练成本极高），开发者将难以承受这一成本。

> A more robust protection against misuse would be to control what the model knows. We’ve explored this before: in earlier work, we [filtered information about chemical, biological, radiological, and nuclear weapons out of pretraining data](https://alignment.anthropic.com/2025/pretraining-data-filtering/), and later showed that [dual-use knowledge can be confined to a removable slice of a model’s weights](https://alignment.anthropic.com/2025/selective-gradient-masking/). But filtering is a blunt instrument. It produces one model with one fixed set of capabilities. Using filtering, if you want a model version that *can* discuss advanced virology—for deployment in a vetted biosecurity lab, say—and another version that can’t, you have to train two separate models. Especially in the case of frontier models (which are large and very expensive to train), the cost to the developer would be prohibitive.

在与 AE Studio 合作者共同完成的[新研究](https://alignment.anthropic.com/2026/modular-pretraining/)中，我们探索了一种新方法：它有望带来分别训练多个经过过滤的模型的好处，而成本只需训练一个模型。我们称之为 GRAM，即 Gradient-Routed Auxiliary Modules（梯度路由辅助模块）。需要说明的是，此处给出的实验结果仍属初步——GRAM 尚未应用于 Anthropic 的任何生产模型，我们也不确定它将来是否会被应用。

> In [new research](https://alignment.anthropic.com/2026/modular-pretraining/) carried out with collaborators at AE Studio, we explore a new method that could enable the benefits of training many separately filtered models, but at the cost of training only one model. We call it GRAM, for Gradient-Routed Auxiliary Modules. Note that the results of the experiments presented here are preliminary—GRAM has not been applied to any of the production models at Anthropic, and we’re not sure it ever will be.

## GRAM 的工作原理

> How GRAM works

GRAM 背后的想法，是为每一类双重用途知识给模型配备专用且可移除的隔间，并在从双重用途数据中学习时只更新这些隔间。

> The idea behind GRAM is to give a model dedicated, removable compartments for each category of dual-use knowledge, and to update only those compartments when learning from dual-use data.

具体来说，GRAM 会在标准 Transformer（大语言模型所基于的神经网络架构）的每一层中加入额外神经元。这些神经元被分成若干组（或称「模块」），每一类双重用途对应一组。训练期间，当模型遇到通用文本时，它按通常方式学习。但当它遇到来自某一双重用途类别的文本时——例如病毒学——规则就会改变：模型可以*使用*其通用知识进行预测，但只有病毒学模块被允许从该文本中*学习*。通用权重会被暂时冻结。<sup>1</sup>

> Concretely, GRAM adds extra neurons to every layer of a standard Transformer (the neural network architecture on which large language models are based). These neurons are divided into groups (or “modules”), one per dual-use category. During training, when the model encounters general-purpose text, it learns in the usual way. But when it encounters text from a dual-use category—virology, for instance—the rules change: the model can *use* its general knowledge to make predictions, but only the virology module is allowed to *learn* from that text. The general-purpose weights are temporarily frozen.<sup>1</sup>

其结果是，病毒学知识会积累在病毒学模块中，而不会扩散到整个网络。训练结束后，可以直接删除该模块，相应能力也会随之消失。或者，在需要病毒学知识的可信部署中，也可以将其保留。知识可以非常具体地按所需部署类型进行配置：在我们的实验中，我们定义了四个双重用途类别，因此一次 GRAM 训练就能得到一个可以按 16 种不同方式配置的模型（四个类别各自可「开」或「关」）。

> The consequence is that virology knowledge accumulates in the virology module rather than diffusing across the whole network. After training, the module can simply be deleted, and the capability goes with it. Or it can be left in place for trusted deployments, when virology knowledge is needed. The knowledge can be tailored very specifically to the type of deployment needed: in our experiments, we defined four dual-use categories, so that one training run with GRAM yielded a model that can be configured 16 different ways (“on” or “off” for each of the four categories).

## 测试 GRAM

> Testing GRAM

我们在三种真实程度逐步提高的设定中测试了 GRAM。

> We tested GRAM in three settings of increasing realism.

首先，在一个按主题标注的儿童故事合成数据集上，一个小型 GRAM 模型可以被重新配置为「遗忘」任意选定主题，并且每种配置的表现都几乎等同于一个从零开始、并已过滤掉该主题的独立模型。也就是说，以训练单个模型的成本，我们取得了通常需要对不同数据集进行多次训练才能得到的结果。

> First, on a synthetic dataset of children’s stories tagged by topic, a small GRAM model could be reconfigured to “forget” any chosen topic, and each configuration performed almost identically to a separate model trained from scratch with that topic filtered out. That is, for the cost of training a single model, we achieved results that would normally require multiple training runs on different datasets.

其次，我们在由网页文本、代码和科学论文构成的真实混合数据上训练了一个更大的模型，并设定了四个双重用途领域：病毒学、网络安全、核物理，以及一种小众编程语言（用作专门双重用途代码的代理）。与每个双重用途领域相关的能力会被路由到各自的模块。删除某个模块后，相应能力被移除的效果，几乎等同于从未在该数据上训练过。值得注意的是，我们发现这种移除并未降低通用表现。

> Second, we trained a larger model on a realistic mix of web text, code, and scientific papers, with four dual-use domains: virology, cybersecurity, nuclear physics, and a niche programming language (to serve as a proxy for specialized dual-use code). The capability associated with each dual-use domain is routed to its own module. Deleting a module removed the corresponding capability about as effectively as never having trained on that data at all. Remarkably, we find that this removal did not degrade general performance.

我们还测试了攻击者能否通过在少量恶意数据上训练来恢复被移除的知识；GRAM 对此的抵御能力与数据过滤大致相当。相比之下，训练后施加的「遗忘」技术只是*抑制*了这些知识——只需少量微调就很容易将其恢复。

> We also tested whether an attacker could recover the removed knowledge by training on a small amount of malicious data; GRAM resisted this about as well as data filtering did. By contrast, an “unlearning” technique applied after training only *suppressed* the knowledge—it was easy to restore with a small amount of fine-tuning.

第三，我们在从 5000 万（50 million）到 50 亿（5 billion）参数的七种模型规模上运行了该实验。GRAM 在每一种规模上都达到了与数据过滤相当的表现，并且随着模型变大，「模块开启」与「模块关闭」之间的差距也在扩大。就算力成本而言，随着我们扩大规模，试图绕过我们防护的尝试变得相对更困难、也更昂贵。

> Third, we ran the experiment at seven model sizes from 50 million to 5 billion parameters. GRAM matched the performance of data filtering at every size, and the gap between “module on” and “module off” grew wider as models got larger. In terms of compute costs, attempting to bypass our protections became relatively more difficult and expensive as we scaled.

## 结论

> Conclusions

随着 AI 公司训练出能力更强的模型，限制对双重用途能力的访问将变得更加必要。今天，公司通过分类器和拒绝训练来限制访问。然而，这些防护很难在不降低对无害请求表现的情况下做到稳健。像 GRAM 这样的方法，为更稳健的访问控制提供了一条可能路径。

> As AI companies train more capable models, the need to limit access to dual-use capabilities will increase. Today, companies limit access through classifiers and refusal training. However, these safeguards are difficult to make robust without degrading performance on harmless requests. Methods like GRAM offer a potential path toward access control that is more robust.

这仍是早期研究，并且存在明确局限。我们尚未在前沿规模或生产训练流程中测试 GRAM。（如上所述，它尚未应用于我们的任何 Claude 模型。）我们的评测以下一 Token 预测能力来量化表现，而不是以真实下游任务上的表现为准。此外，还有一个更深层次、同时适用于数据过滤以及 GRAM 这类方法的开放问题：某些双重用途能力可能与通用知识纠缠得如此之深，以至于没有任何方法能够干净地将它们分开。

> This is early research, and there are clear limitations. We haven’t tested GRAM at frontier scale or in a production training pipeline. (As noted above, it hasn’t been applied to any of our Claude models.) Our evaluations quantify performance in terms of next-token prediction ability, rather than performance on real downstream tasks. And there’s a deeper open problem that applies to data filtering and methods like GRAM: some dual-use capabilities might be so entangled with general knowledge that no method can separate them cleanly.

*有关实验的更多细节，请阅读我们 Alignment Science 博客上的这篇*[文章](https://alignment.anthropic.com/2026/modular-pretraining/)*。*

> *For further details on our experiments, read the* *[post](https://alignment.anthropic.com/2026/modular-pretraining/)* *on our Alignment Science blog.*

## 脚注

> Footnotes

<sup>1</sup>一个技术细节是：在从通用文本中学习时，病毒学模块有时也会被开启。我们发现这有助于各模块更有效地「协同工作」。

> <sup>1</sup>One technical detail is that the virology module is also sometimes turned on when learning from general-purpose text. We find this helps the modules “work together” more effectively.
