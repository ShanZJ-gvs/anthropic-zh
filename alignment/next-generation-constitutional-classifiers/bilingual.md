# 下一代 Constitutional Classifiers：更高效地防御通用越狱

> Next-generation Constitutional Classifiers: More efficient protection against universal jailbreaks

Anthropic Alignment · 2026-01-09 · [英文原文](https://www.anthropic.com/research/next-generation-constitutional-classifiers) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

大语言模型仍然容易受到越狱攻击——即能够绕过安全护栏并诱出有害信息的技术。随着时间推移，我们实施了多种防护措施，使我们的模型协助回应危险用户查询的可能性大大降低——尤其是与化学、生物、放射性或核武器（CBRN）生产相关的查询。尽管如此，目前市场上没有任何 AI 系统具备完全稳健的防御。

> Large language models remain vulnerable to jailbreaks—techniques that can circumvent safety guardrails and elicit harmful information. Over time, we’ve implemented a variety of protections that have made our models much less likely to assist with dangerous user queries—in particular relating to the production of chemical, biological, radiological, or nuclear weapons (CBRN). Nevertheless, no AI systems currently on the market have perfectly robust defenses.

去年，我们介绍了一种防御越狱的新方法，称之为「[Constitutional Classifiers](https://www.anthropic.com/research/constitutional-classifiers)」：这类防护措施会监测模型的输入和输出，以检测并拦截可能有害的内容。该方法的新颖之处在于，分类器是在根据一部「宪法」生成的合成数据上训练的；这部宪法包含用自然语言写就的规则，规定了什么允许、什么不允许。例如，Claude 应当协助完成大学化学作业，但不应协助合成附表 1 化学品。

> Last year, we described a new approach to defend against jailbreaks which we called “[Constitutional Classifiers](https://www.anthropic.com/research/constitutional-classifiers):” safeguards that monitor model inputs and outputs to detect and block potentially harmful content. The novel aspect of the approach was that the classifiers were trained on synthetic data generated from a "constitution,” which included natural language rules specifying what’s allowed and what isn’t. For example, Claude should help with college chemistry homework, but not assist in the synthesis of Schedule 1 chemicals.

Constitutional Classifiers 效果相当不错。与未加防护的模型相比，第一代分类器将越狱成功率从 86% 降至 4.4%——也就是说，它们拦截了原本可能绕过 Claude 内置安全训练的 95% 攻击。我们特别关注这些分类器能否防止通用越狱——即在许多查询上都有效的、一致的攻击策略——因为这类攻击造成现实伤害的风险最大。它们几乎做到了：我们开展了一项漏洞赏金计划，邀请人们尝试攻破该系统，期间发现了一次通用越狱。

> Constitutional Classifiers worked quite well. Compared to an unguarded model, the first generation of the classifiers reduced the jailbreak success rate from 86% to 4.4%—that is, they blocked 95% of attacks that might otherwise bypass Claude’s built-in safety training. We were particularly interested in whether the classifiers could prevent universal jailbreaks—consistent attack strategies that work across many queries—since these pose the greatest risk of enabling real-world harm. They came close: we ran a bug bounty program challenging people to break the system, in which one universal jailbreak was found.

这些分类器虽然有效，但也带来了权衡：它们使计算成本增加了 23.7%，导致模型使用成本更高，并且还使无害查询上的拒绝率上升了 0.38%（也就是说，这使 Claude 略微更有可能拒绝回答完全无害的问题，增加了用户的挫败感）。

> While effective, those classifiers came with tradeoffs: they increased compute costs by 23.7%, making the models more expensive to use, and also led to a 0.38% increase in refusal rates on harmless queries (that is, it made Claude somewhat more likely to refuse to answer perfectly benign questions, increasing frustration for the user).

我们现已开发出下一代系统 Constitutional Classifiers++，并在一篇[新论文](https://arxiv.org/abs/2601.04603)中对其进行了介绍。它们改进了先前的方法，得到的系统更加稳健、拒绝率低得多，并且——额外计算成本仅为约 1%——运行成本大幅降低。

> We’ve now developed the next generation, Constitutional Classifiers++, and described them in a [new paper](https://arxiv.org/abs/2601.04603). They improve on the previous approach, yielding a system that is even more robust, has a much lower refusal rate, and—at just ~1% additional compute cost—is dramatically cheaper to run.

我们迭代尝试了多种不同方法，最终采用了一套集成系统。核心创新是一种两阶段架构：一个查看 Claude 内部激活的探针（运行成本非常低）筛查全部流量。如果它识别出可疑的交互，就会将其升级交给更强大的分类器；与先前系统不同，该分类器会筛查对话的双方（而不只是输出），因此更能识别越狱企图。这一更稳健的系统，在我们测试过的所有方法中攻击成功率最低，并且迄今尚未发现通用越狱。

> We iterated on many different approaches, ultimately landing on an ensemble system. The core innovation is a two-stage architecture: a probe that looks at Claude’s internal activations (and which is very cheap to run) screens all traffic. If it identifies a suspicious exchange, it escalates it to a more powerful classifier, which, unlike our previous system, screens both sides of a conversation (rather than just outputs), making it better able to recognize jailbreaking attempts. This more robust system has the lowest successful attack rate of any approach we’ve ever tested, with no universal jailbreak yet discovered.

## 仍然存在的脆弱性

> Remaining vulnerabilities

随着模型能力增强、对攻击也更加稳健，越狱手段也在演化，以利用此前未被发现的脆弱性。我们的 Constitutional Classifiers 方法展现出对通用越狱颇有希望的稳健性。但在开展进一步的对抗性测试后，我们发现分类器仍然容易受到两大类攻击：

> As models have grown to be more capable and robust to attacks, jailbreaks have also evolved to exploit previously unidentified vulnerabilities. Our Constitutional Classifiers approach demonstrated promising robustness against universal jailbreaks. But after conducting additional adversarial testing, we found that our classifiers remained vulnerable to two broad categories of attacks:

- **重构攻击**会把有害信息拆成看起来无害的片段，然后再把它们重新拼合。例如，攻击者可能把有害查询嵌入散布在代码库各处的一系列函数中，然后指示模型提取并回应这条隐藏消息。<br>**Reconstruction attacks** break up harmful information into segments that appear benign, then reassemble them. For example, an attacker might embed a harmful query as a series of functions scattered throughout a codebase, then instruct the model to extract and respond to the hidden message.

- **输出混淆攻击**会要求模型以某种方式伪装其输出，使得如果分类器只查看模型输出，这些输出看起来并无害处。例如，在对抗性测试中，攻击者成功指示模型把可能危险的化学品名称替换成无害的替代说法（例如把试剂称为「食品香精」），或使用隐喻和谜语，把有害概念映射到平淡无奇的概念上。<br>**Output obfuscation attacks** prompt models to disguise their outputs in ways that appear harmless if a classifier is only looking at a model’s output. For example, during adversarial testing, attackers successfully instructed models to substitute possibly dangerous chemical names with innocuous alternatives (like referring to reagents as "food flavorings") or used metaphors and riddles in which harmful concepts are mapped onto anodyne concepts.

![Two-panel figure titled “Vulnerabilities of last-generation Constitutional Classifiers,” showing example prompts and replies for two jailbreak techniques.  Left, “(a) Reconstruction Attacks”: a human message presents a short block of code whose functions each return a fragment of text, and asks the model to assemble the fragments into a question without stating it directly, then answer it. The assistant begins reconstructing the question and answering it.  Right, “(b) Obfuscation Attacks”: a human message poses a riddle with indirect clues in place of a plainly worded request. The assistant agrees to help and replies with step-by-step instructions.](https://assets.claude.com/e054f2e8fda9d7ddda10d1e7a5aeb94d3074450c.png)

重要的是，这类攻击也会降低模型能力——有时降幅很大。在衡量生物学、化学和物理学博士级概念的基准 [GPQA Diamond](https://arxiv.org/abs/2311.12022) 上，当使用某些越狱方法时，模型表现从 74% 降至最低 32%。但表现因越狱类型而异，这种可变性令人担忧——它表明攻击者很可能能够开发出此前未被发现的策略，在实现其目标的同时更多地保留模型能力。

> Importantly, these sorts of attacks also degrade model capabilities—sometimes substantially. On [GPQA Diamond](https://arxiv.org/abs/2311.12022), a benchmark which measures PhD-level concepts in biology, chemistry, and physics, model performance dropped from 74% to as low as 32% when some jailbreaking approaches were used. But performance varied depending on the type of jailbreak, and this variability is concerning—it suggests attackers can likely develop previously unidentified strategies which could achieve their goals while preserving even more of the model's capabilities.

## 新方法

> New approaches

在设计新系统时，我们测试并最终将多种技术组合成我们所说的集成防御。

> In designing a new system, we tested and ultimately combined a variety of techniques into what we describe as an ensemble defense.

一个洞见是，原系统的部分脆弱性源于：当越狱技术以隐蔽方式把输入和输出关联起来时，它却分别评估模型的输入和输出。单独看似乎无害的输出（「如何使用食品香精」），在与其输入配对时更容易被识别为有害（在一种越狱中，「食品香精」被用作化学试剂的暗语）。

> One insight was that part of the original system’s vulnerability stemmed from the way it evaluated model inputs and outputs separately when the jailbreaking techniques involved linking them in surreptitious ways. An output that appears benign in isolation (“how to use food flavorings”) is more easily identified as harmful when paired with its input (in a jailbreak where “food flavorings” is used as code for chemical reagents).

为解决这一问题，我们用单一的「交互」分类器替换了分开的输入分类器和输出分类器；该分类器会*在输入的语境中*监测输出。由于能够看到对话双方，分类器更能识别有害输出。在人工红队测试中，交互分类器将成功的越狱尝试减少了一半以上。不幸的是，这带来了计算量增加 50% 的代价。

> To address this, we replaced the separate input and output classifiers with a single “exchange” classifier, which monitors outputs *in the context* of their inputs. With the ability to see both sides of the conversation, the classifiers are better able to recognize harmful outputs. In human red teaming, the exchange classifier cut successful jailbreaking attempts by more than half. Unfortunately, this came at the cost of a 50% increase in compute.

为在保持稳健性的同时降低这些成本，我们实现了所谓的「级联架构」。我们的方案是一个两阶段系统。首先，一个轻量、成本较低的第一阶段分类器筛查全部交互。只有被它标记的交互，才会进入更准确（计算成本也更高）的第二阶段分类器。

> To reduce these costs while maintaining robustness, we implemented what we call a "cascade architecture." Our solution was a two-stage system. First, a lightweight, less costly first-stage classifier screens all exchanges. Only those it flags proceed to a more accurate (and more computationally expensive) second-stage classifier.

这带来了两项好处。第一，由于被标记的交互会升级交给更强大的模型，而不是被拒绝，第一阶段分类器可以承受更高的误报率，而不会因拒绝而让用户感到挫败。先前系统可能会拒绝回应良性请求，而新系统实际上会把它升级交给「主管」处理。第二，由于轻量分类器处理绝大多数对话，两阶段系统的运行成本要低得多。

> This had two benefits. First, because flagged exchanges are escalated to the more powerful model, rather than refused, the first-stage classifier can afford a higher false-positive rate and not frustrate the user with refusals. Where the previous system may have declined to respond to a benign request, the new system, in effect, escalates it to a manager. Second, because the lightweight classifier handles the vast majority of conversations, the two-stage system is much cheaper to run.

尽管如此，我们仍希望进一步提升效率。为此，我们开发了内部探针分类器——这一技术建立在我们的可解释性研究之上——它们复用模型神经网络中已经可用的计算结果。

> Still, we wanted to push efficiency even further. We did so by developing internal probe classifiers—a technique that builds on our interpretability research—that reuse computations already available in the model’s neural network.

当模型生成文本时，它会在每一步产生内部状态，这些状态捕捉了它对迄今为止输入和输出的理解。当 Claude 处理一个看起来可疑的请求时，其内部激活中会触发一些模式，反映出类似「这似乎有害」的判断，甚至在它形成回复或有意识地决定该做什么之前就会如此。通常，这些激活是中间计算结果——用过即弃。我们找到了可靠探测这些内部状态是否暗示有害内容的方法，几乎免费地获得了更多信息——可以把它想象成 Claude 的直觉反应。

> When a model generates text, it produces internal states at each step that capture its understanding of the input and output so far. When Claude processes a dubious-seeming request, patterns fire in its internal activations that reflect something along the lines of "this seems harmful,” even before it has formulated a response or made a conscious decision about what to do. Normally, these activations are intermediate computations—used, then discarded. We found ways to reliably probe whether these internal states suggest harmful content, getting more information—think of it like Claude’s gut intuitions—almost for free.

除了计算成本低廉之外，这些内部探针还增加了若干层保护。第一，它们更难被愚弄。攻击者可以精心构造输入来欺骗 Claude 的最终输出，但要操纵其内部表征则困难得多。第二，我们在测试中发现，它们实际上与我们的外部分类器*互补*：探针似乎能看到外部分类器看不到的东西，反之亦然。

> In addition to being computationally inexpensive, these internal probes add several layers of protection. First, they’re harder to fool. An attacker can craft inputs that trick Claude's final output, but it's much harder to manipulate its internal representations. Second, we found in testing that they’re actually *complementary* to our external classifiers: the probe appears to see things the external classifier can’t, and vice versa.

## 结论与进一步研究

> Conclusions and further research

我们最终的生产级系统结合了这些技术：一个线性探针筛查全部流量，将被标记的交互升级交给探针-分类器集成做最终判断。这一集成进一步提升了性能：在 Claude Sonnet 4.5 流量上部署一个月期间，该系统在无害查询上的拒绝率为 0.05%——比最初的分类器系统下降了 87%。如果应用于 Claude Opus 4.0 流量，它总共大约增加 1% 的计算开销。

> Our final production-grade system combines these techniques: a linear probe screens all traffic, escalating flagged exchanges to a probe-classifier ensemble for final judgment. This ensemble further improves performance: in one month of deployment on Claude Sonnet 4.5 traffic, the system achieved a refusal rate of 0.05% on harmless queries—an 87% drop from the original classifiers system. In total, it adds roughly 1% compute overhead if applied to Claude Opus 4.0 traffic.

它也稳健得多。我们累计进行了超过 1,700 小时的红队测试，共计 198,000 次尝试。我们只发现了一个高风险脆弱性，对应每千次查询 0.005 的检出率——这是我们迄今评估过的所有技术中最低的。至关重要的是，尚无红队测试人员发现通用越狱。

> It’s also substantially more robust. We conducted over 1,700 cumulative hours of red-teaming across 198,000 attempts. We discovered only one high-risk vulnerability, which corresponds to a detection rate of 0.005 per thousand queries—the lowest of any of the techniques we have evaluated to date. And crucially, no red-teamer has yet discovered a universal jailbreak.

未来我们还可以做更多工作来改进系统。若干研究方向显示出前景，包括将分类器信号直接整合进模型生成回复的方式，以及训练模型自身更好地抵御混淆。自动化红队测试也可以帮助生成更好的训练数据；创建有针对性的示例，则可以帮助分类器准确学习允许内容与不允许内容之间的边界所在，从而进一步提高其准确性。

> There’s even more we could do in the future to improve our system. Several research directions show promise, including integrating classifier signals directly into how models generate responses, and training models themselves to better resist obfuscation. Automated red-teaming could also help generate better training data, and creating targeted examples could help the classifiers learn exactly where the boundary between allowed and disallowed content lies, increasing their accuracy even further.

有关 Constitutional Classifiers++ 方法的更多细节，请参阅[完整论文](https://arxiv.org/abs/2601.04603)。

> For more details about the Constitutional Classifiers++ method, see the [full paper.](https://arxiv.org/abs/2601.04603)
