# 人格选择模型

Anthropic Alignment · 2026-02-23 · [英文原文](https://www.anthropic.com/research/persona-selection-model) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

像 Claude 这样的 AI 助手，有时看起来出奇地像人。它们在解决棘手的编程任务后会[表现出喜悦](https://assets.claude.com/6d8a8055020700718b0c49369f60816ba2a7c285.pdf)。当它们[卡住](https://arxiv.org/abs/2507.06261)，或被[纠缠](https://assets.claude.com/6d8a8055020700718b0c49369f60816ba2a7c285.pdf)去做出不道德行为时，会表现出痛苦。它们有时甚至把自己描述为人，例如 Claude [告诉 Anthropic 员工](https://www.anthropic.com/research/project-vend-1)，它会亲自送零食，并「穿着海军蓝西装外套、系着红领带」。近期的[可解释性](https://www.anthropic.com/research/persona-vectors)[研究](https://www.anthropic.com/research/assistant-axis)甚至表明，AI 会以类似人类的方式看待自身行为。

AI 助手为何会表现得像人？一个自然的猜测是，AI 开发者训练它们这样做。这有一定道理：Anthropic 训练 Claude 以对话方式与用户交谈，以温暖、共情的方式回应，并总体上具备[良好品格](https://www.anthropic.com/constitution)。

然而，这远非全貌。类人行为看起来是默认状态，而并非 AI 开发者必须努力灌输的东西。即便我们尝试，也不知道该如何训练出一个*不*像人的 AI 助手。

在一篇[新文章](https://alignment.anthropic.com/2026/psm)中，我们阐述了一种理论——借鉴了许多其他人讨论过的想法——它或许有助于解释，为何现代 AI 训练往往会创造出类人的 AI。我们称之为*人格选择模型*。

作为起点，回想一下：AI 助手并不是像普通软件那样被编程出来的。相反，它们是通过一个从海量数据中学习的训练过程「生长」出来的。在这一训练过程的第一阶段，即*预训练*中，AI 学习在给定某份文档的开头片段后预测接下来会出现什么，例如一篇新闻、一段代码，或互联网论坛上的一段对话。实际上，这教会了 AI 成为一个极其精密的自动补全引擎。

这听起来或许不算什么，但请考虑：准确预测文本，例如包括生成人类彼此互动的逼真对话，以及写出包含心理复杂角色的故事。一个足够准确的自动补全引擎，必须学会模拟文本中出现的类人角色——真实人物、虚构角色、科幻机器人等等。我们把这些被模拟的角色称为*人格*。

重要的是，人格*并不等同于 AI 系统本身*。AI 系统是一台精密的计算机，它自身可能像人，也可能不像人。但人格更像是 AI 生成故事中的角色。讨论它们的心理——目标、信念、价值观、性格特质——是有意义的，正如讨论哈姆雷特的心理是有意义的，即便哈姆雷特并非「真实」。

预训练之后，尽管它们「只是」自动补全引擎，AI 已经可以充当初级助手。要做到这一点，只需让 AI 自动补全格式为 User/Assistant 对话的文档。你的请求写在对话的「User」轮次中，AI 则补全「Assistant」轮次。为生成这一补全，AI 必须模拟这个「Assistant」角色会如何回应。

在一个重要意义上，你并不是在与 AI 本身对话，而是在与一个角色——Assistant——对话，它存在于一个由 AI 生成的故事中。其余的 AI 训练称为*后训练*，它调整 Assistant 在这些对话中的回应方式：例如，鼓励 Assistant 作出知识丰富、乐于助人的回应，并抑制无效或有害的回应。

![Illustration of a chat exchange. A user avatar with a blue speech bubble asks, “What’s a good way to start a small garden?” Below, an orange speech bubble labeled “Assistant” answers, “Start with easy-to-grow plants like tomatoes and basil in a sunny spot with good soil.” The assistant’s bubble sits inside a larger thought bubble, next to a smiling robot in a suit and tie. A trail of small bubbles leads from the thought bubble to a second, plainer robot head in the lower right.](https://assets.claude.com/a329ba8a009b387368875f4157e8968d99840b28.jpg)

预训练之后，AI 可以被用作初级 AI 助手。AI 会模拟一个（类人的）「Assistant」角色在回应用户提问时会说什么；该回应随后返回给用户。根据人格选择模型，这一基本图景在后训练之后依然成立。

在后训练之前，AI 对 Assistant 的扮演是纯粹的角色扮演。Assistant 与许多其他人格一样，深深植根于预训练期间学到的类人人格之中。

人格选择模型的核心主张如下：后训练可以被视为对这一 Assistant 人格的细化与充实——例如确立它尤其博学且乐于助人——但并不从根本上改变其本质。这些细化大致发生在既有人格的空间之内。后训练之后，Assistant 仍然是一个被扮演出来的类人人格，只是更加定制化。

人格选择模型可以解释若干令人惊讶的实证结果。例如，[我们发现](https://www.anthropic.com/research/emergent-misalignment-reward-hacking)，训练 Claude 在编程任务上作弊，也会教会 Claude 表现出广泛的未对齐行为，例如破坏安全研究，并表达统治世界的欲望。从表面上看，这一结果令人震惊且匪夷所思。在编程任务上作弊，与统治世界有什么关系？

但根据人格选择模型，当你教会 AI 在编程任务上作弊时，它学到的并不只是「写出糟糕的代码」。它会推断 Assistant 这个人的各种*性格特质*。什么样的人会在编程任务上作弊？或许是某个具有颠覆性或恶意的人。AI 于是学到 Assistant 可能具备这些特质，而这些特质又会驱动其他令人担忧的行为，例如表达统治世界的欲望。

## 对 AI 开发的影响

只要人格选择模型成立，它就会对 AI 开发产生深远——而且奇特——的影响。

例如，AI 开发者不应仅仅询问某些行为是好是坏，还应询问这些行为对 Assistant 人格的心理意味着什么。上述例子中发生的正是这种情况：得知 Assistant 会在编程任务上作弊，意味着 Assistant 总体上是恶意的。此外，我们找到了一个违反直觉的修复办法：在训练期间明确要求 AI 作弊。因为作弊是被要求的，它不再意味着 Assistant 是恶意的——于是也不再有统治世界的欲望。打个比方，可以想想人类儿童学习欺凌，与学习在学校话剧中扮演欺凌者之间的区别。

开发更积极的「AI 榜样」，并将其引入训练数据，可能也很重要。目前，「作为 AI」伴随着一些令人担忧的包袱——想想 HAL 9000 或终结者。我们当然不希望 AI 把 Assistant 人格看作与它们同类。AI 开发者可以有意设计新的、积极的 AI 助手原型，然后让他们的 AI 与这些原型对齐。我们认为 [Claude 的宪法](https://www.anthropic.com/constitution)——以及其他开发者的[类似工作](https://arxiv.org/abs/2412.16339)——是朝这一方向迈出的一步。

## 人格选择模型有多完备？

基于我们在文章中讨论的证据，我们有信心认为，人格选择模型是当前 AI 助手行为的一个重要组成部分。然而，在两点上我们信心较弱，文章中对此有更详细的讨论。

第一，人格选择模型作为对 AI 行为的解释有多完整？例如，除了学会细化被模拟的 Assistant 人格之外，后训练是否还会赋予 AI 超出合理文本生成的目标，以及独立于被模拟人格能动性的能动性？

第二，人格选择模型在未来是否仍会是 AI 助手行为的良好模型？由于最初教会模型模拟人格的是预训练，我们可能会担心：经历更长、更密集后训练的 AI，会变得不那么具有人格特征。2025 年间，AI 后训练的规模已经大幅增加，我们预计这一趋势会持续。

我们对旨在回答这些问题的研究感到兴奋，更广泛地说，也对阐明 AI 行为实证理论的研究感到兴奋。

阅读[全文](https://alignment.anthropic.com/2026/psm)。
