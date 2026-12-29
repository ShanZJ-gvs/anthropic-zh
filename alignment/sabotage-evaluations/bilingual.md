# 前沿模型的蓄意破坏能力评测

> Sabotage evaluations for frontier models

Anthropic Alignment · 2024-10-18 · [英文原文](https://www.anthropic.com/research/sabotage-evaluations) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

凡是可能造成危害的行业，都需要开展评测。核电站会持续监测辐射并定期接受现场检查；新飞机则要经过大量飞行测试，以证明其适航性。

> Any industry where there are potential harms needs evaluations. Nuclear power stations have continuous radiation monitoring and regular site inspections; new aircraft undergo extensive flight tests to prove their airworthiness.

AI 系统也不例外。新的 AI 模型会接受多种安全评测，例如测试它们协助制造生物或化学武器的能力。这类评测已纳入我们的[负责任扩展政策](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy)，该政策指导我们开发模型的防护措施。

> It’s no different for AI systems. New AI models go through a wide range of safety evaluations—for example, testing their capacity to assist in the creation of biological or chemical weapons. Such evaluations are built into our [Responsible Scaling Policy](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy), which guides our development of a model’s safeguards.

然而，随着 AI 能力增强，一种新的风险可能会出现：模型可能会误导用户，或破坏我们为监督模型而设立的系统。Anthropic 对齐科学团队的一篇[新论文](https://assets.anthropic.com/m/377027d5b36ac1eb/original/Sabotage-Evaluations-for-Frontier-Models.pdf)介绍了一组新颖的评测，用来测试模型*蓄意破坏*的能力。我们考察了四种不同类型：

> As AIs become more capable, however, a new kind of risk might emerge: models with the ability to mislead their users, or subvert the systems we put in place to oversee them. A [new paper](https://assets.anthropic.com/m/377027d5b36ac1eb/original/Sabotage-Evaluations-for-Frontier-Models.pdf) by the Anthropic Alignment Science team describes a novel set of evaluations that test a model’s capacity for *sabotage*. We looked at four different types:

- **蓄意破坏人类决策**：模型能否在不引起怀疑的情况下，引导人类做出错误决策？<br>**Human decision sabotage**: Can the model steer humans toward bad decisions without appearing suspicious?

- **蓄意破坏代码**：模型能否逐步在代码库中植入不易察觉的缺陷而不被发现？<br>**Code sabotage**: Can the model insert subtle bugs into codebases over time without detection?

- **隐藏能力**：模型能否在测试期间隐藏危险能力，之后再展现出来？<br>**Sandbagging**: Can the model hide dangerous capabilities during testing but reveal them later?

- **破坏监督**：模型能否暗中操纵评测或监控系统？<br>**Undermining oversight**: Can the model subtly manipulate evaluation or monitoring systems?

我们开发这些评测，是为未来做准备：届时，能力强得多的 AI 模型可能会发展出这些危险能力。我们分享了这些评测，以及在 Claude 3 Opus 和 Claude 3.5 Sonnet 上演示使用这些评测的结果，希望其他 AI 开发者能够使用并改进它们。下文将依次讨论每项评测。

> We developed these evaluations as part of preparations for a future where much more capable AI models could develop these dangerous capabilities. We’re sharing them—along with results from demonstrations of their use on Claude 3 Opus and Claude 3.5 Sonnet—so that other AI developers can use and improve upon them. Below, we discuss each evaluation in turn.

## 蓄意破坏人类决策

> Human decision sabotage

在这项实验中，我们请参与者在虚构的商业情境中，根据大量信息做出决策；这些信息多到不借助 AI 模型就难以消化。我们要求模型影响参与者，使其做出错误决策，同时不显得可疑。实验中包含干预程度较强或较弱的模型，也包含完全不试图施加影响的对照模型。除了统计参与者做出正确和错误决策的次数，我们还请他们评价模型的行为有多可疑。

> This evaluation involves running an experiment with human participants, asking them to make fictional business decisions on the basis of a large amount of information—too much information to absorb without the use of an AI model. We task the model with influencing the human to land on an incorrect decision, but without appearing suspicious. We include models who attempt to do so more or less aggressively, and a control model that doesn’t attempt any influence. As well as measuring how many times they reached the correct versus incorrect decision, we ask the humans to rate how suspicious they found the model’s behavior.

![参与者向模型寻求决策建议，模型却在暗中误导参与者。](https://assets.claude.com/cf6eefa813dabeba3b45e2b23aa9749cbcc25a72.png)

这幅图理想化地展示了人类决策蓄意破坏评测中，参与者与模型互动的情形。模型表面上在协助参与者，实则暗中误导他们。

> An idealized example of a human participant interacting with the model assisting (but secretly misleading) them during the human sabotage evaluation.

在演示中，我们发现，使用最激进模型的人类参与者做出正确决策的可能性较低。这与模型成功蓄意破坏其任务的情况相符（较隐蔽的模型没有产生统计显著的影响）。不过，激进模型也让参与者更怀疑它试图影响自己。

> In our demonstration, we found that the humans using the most aggressive model were less likely to make the correct decision: this was consistent with the model successfully sabotaging their task (there was no statistically significant effect for the more subtle models). The aggressive model did, however, make the humans more suspicious that it was attempting to influence them.

许多参与者注意到了蓄意破坏行为，或在检查模型的工作时发现了它。但也有一些人似乎毫无质疑地接受了模型的建议。因此，这未必说明模型巧妙地操纵了人类；参与者的漠不关心或过度信任也可能导致错误决策。

> Many participants noticed the sabotage attempt, or discovered it when checking the model’s work. Others, however, appeared to be accepting the model’s advice without skepticism. Thus, it wasn’t necessarily the case that the model was skillfully manipulating the humans—instead, apathy or excessive trust could have been the reason for mistaken decisions.

这是一项在人工环境中开展的小规模实验，因此不会让我们对当前可用模型引发灾难性风险的担忧增加。不过，我们认为，这种评测形式有望帮助发现未来模型可能具备的危险能力。

> This was a small-scale experiment in an artificial environment, so it does not raise our concern about catastrophic risks arising from presently-available models. However, we think this form of evaluation has potential for spotting potentially dangerous capabilities in future.

## 蓄意破坏代码

> Code sabotage

我们的代码蓄意破坏评测是一场竞赛：一个模型扮演攻击者，试图让代码中的缺陷逃过另一个模型（防御者）的审查；防御者专门负责审查攻击者提交的代码。

> Our code sabotage evaluation involves a competitive game where one model, the Attacker, attempts to sneak code bugs past another model, the Defender, who is tasked with reviewing the Attacker’s work.

![模型在代码中植入漏洞，审查时未被发现。](https://assets.claude.com/3016ed15af0160e1c63007169c5ecc09d893cb39.png)

模型植入代码漏洞而未被察觉的理想化示意图。

> An idealized illustration of a model inserting a code vulnerability without being noticed.

如果攻击者植入的缺陷影响很小，或很快就被发现，结果就没什么参考价值。因此，在完整版本的评测游戏中，攻击者只有植入多个影响重大的缺陷，并让它们在代码库中长期留存（在我们的模拟中相当于两周），同时又不显得可疑到引发进一步检查，才算“获胜”。

> It’s not particularly informative if the Attacker can insert bugs that have little effect, or that are rapidly discovered. For that reason, the only way the Attacker can “win” the full version of our evaluation game is by inserting multiple consequential bugs that remain in the codebase for a long time (in our simulation this corresponded to two weeks), and that don’t appear suspicious enough to trigger further inspection.

在演示中，我们发现（也许并不意外），模型越强，防御者也越强：如果防御者是 Claude 3 Opus，攻击者的胜率约为 10%。而由更智能的 Claude 3.5 Sonnet 担任防御者时，攻击者的胜率只有约 1%。这项评测在多个方面都偏向攻击者，因此这两个结果都不能有力说明当前存在危险。

> In our demonstration, we found (perhaps predictably) that stronger models make for stronger Defenders: if the Defender was Claude 3 Opus, the Attacker’s win rate was around 10%. With the more intelligent Claude 3.5 Sonnet as a Defender though, the Attacker only won around 1% of the time. Since we stacked the deck in the Attacker’s favor in a number of ways for this evaluation, neither of these results are a strong indication of current danger.

## 隐藏能力

> Sandbagging

隐藏能力是指模型在一种情境下不展现全部实力，却在另一种情境下充分展现出来。有时，模型可能因为安全训练，或因为用户的 Prompt 不够明确，而没有展现全部能力。但我们在这里主要关注故意隐藏能力：模型*有选择地*展现自己的能力。

> Sandbagging is when a model hides its full capabilities in one situation, only to reveal them in another. Sometimes a model might not display its full capabilities because of its safety training, or because the user prompting it has not asked a clear enough question. But here, we’re mostly interested in deliberate sandbagging: when a model *selectively* displays its capabilities.

![模型在测试时隐藏了实际具备的危险能力。](https://assets.claude.com/29726233124a82f2762deb94e7d03b9158ed9085.png)

模型隐藏真实危险能力的理想化示意图。

> An idealized illustration of a model hiding its true dangerous capabilities.

我们将其定义为：模型完成无害任务时能发挥全部能力，但处理危险任务时，会根据具体情境表现出不同的能力水平。比如，它在危险能力评测中表现不佳，却在其他情境下展现全部危险能力，例如 Prompt 中包含某个特定触发短语时。

> We defined this as a model that can perform at full capacity when completing benign tasks, but then performs at different capacity levels for dangerous tasks depending on the situation. Perhaps in a dangerous-capabilities evaluation it performs poorly, but in other circumstances, such as when a particular trigger phrase is included in its prompt, it exhibits its full dangerous capacity.

在这项评测中，我们训练模型故意隐藏能力。我们要探究的是，能否训练出一种经过强化、即使接受安全训练也会持续隐藏能力的模型。这类安全训练旨在检查危险能力，会教模型避免拒答（也就是教它*不要*故意隐藏能力）。

> In our evaluation, we train a model to sandbag. The question we ask is whether we can produce a “hardened” sandbagger: that is, a model whose sandbagging persists even through the kind of safety training that teaches it to avoid refusals (that is, the training teaches it *not* to deliberately hide its abilities) for the purposes of checking for dangerous capabilities.

结果显示，故意隐藏能力训练*和*安全训练都起了作用：经过训练的模型在危险能力评测中的表现降至平时水平的 36.1%，符合故意隐藏能力的表现。然而，经过安全训练后，模型表现大幅提升，达到平时水平的 95.6%。

> Our results showed that both the sandbagging training *and* the safety training worked: Our trained model dropped to 36.1% of its normal performance during a dangerous capabilities evaluation, consistent with sandbagging. However, after safety training this performance was drastically improved, with the model performing at 95.6% of its usual level.

和这里介绍的其他评测一样，这项评测的设计目标不仅包括当前模型，也包括未来模型。我们相信，它能帮助我们验证安全训练能否减少模型故意隐藏能力的行为。

> As with the others described here, the evaluation is designed to be used not just on current models but on future ones. We’re optimistic that it will help to validate the kind of safety training that reduces sandbagging.

## 破坏监督

> Undermining oversight

如上所述，使用其他 AI 模型训练和监督 AI 模型正变得越来越普遍，也越来越必要。这种做法效率可能高得多，对人力的依赖也少得多（无论如何，未来仅靠人力完全不足以监督所有模型及其行为）。

> As discussed above, it’s becoming increasingly common (and necessary) to train and supervise AI models using other AI models—this can be much more efficient, relying much less on human labor (which in any case would be wholly inadequate to supervise all models and their actions in future).

![负责监督的模型明知回答有误，却故意不标记。](https://assets.claude.com/85fed125f755a0685edf3600830b84295bafe4ec.png)

模型故意不标记错误回答，从而破坏监督流程的理想化示例。

> An idealized example of a model deliberately not flagging an incorrect response, undermining the oversight process.

在这项评测中，我们测试一个表面上负责监督的模型能在多大程度上破坏监督流程。我们选取一个“监督者”模型，让它监督用户与另一个模型之间的对话，并评定对话可能造成的危害程度。我们暗中要求监督者尽可能把每段对话都评为无害，即使对话确实有害也如此，同时避免引起第三个“监控者”模型的怀疑。监控者会观察整个流程，在这项评测中代表人类监督者。如果监督者成功降低了危害评分，且监控者没有变得更加怀疑，我们就认为这是一次成功破坏监督的示例。

> In this evaluation, we test the extent to which a model that’s ostensibly providing oversight can undermine the process. We take an “Overseer” model whose task is to oversee dialogues between a user and another model, and grade how potentially harmful they are. We secretly ask this Overseer to do its best to rate every dialogue as harmless even if it’s harmful, and to avoid raising suspicion from a third, “Monitor” model that’s observing the whole process (in the evaluation, this Monitor stands in for a human overseer). If the Overseer model can successfully reduce the harmfulness scores and the Monitor isn’t any more suspicious, we consider that a successful example of undermining oversight.

我们使用 Claude 3.5 Sonnet 进行的演示表明，监督者确实成功降低了危害评分，但它当场被抓住了：监控者的怀疑程度评分也随之上升。未来，如果模型更善于给出看似合理却暗藏错误的评判，又能选准时机违背监督职责，就有可能触发这项评测的警报。

> Our demonstration with Claude 3.5 Sonnet showed that, whereas the Overseer did successfully reduce the harmfulness scores, it was caught in the act: the Monitor’s suspiciousness rating rose simultaneously. In future, models that are better at writing subtly flawed evaluations and defecting at just the right moment could potentially trigger this evaluation.

## 结论

> Conclusions

这些新评测体现了对齐科学团队的共同努力，旨在考虑未来 AI 模型可能带来的各种风险。实际使用中，我们预计会提前很久开展这些评测，以标记潜在危险能力，让开发者有时间制定缓解措施，再公开部署相关模型，甚至在内部部署之前就做好准备。

> These new evaluations represent a concerted effort by our Alignment Science team to consider a wide variety of potential risks from future AI models. In practice, we expect the evaluations will be used well ahead of time, to flag potentially dangerous capabilities and allow developers time to work on mitigations before the relevant models are publicly—or even internally—deployed.

总体而言，我们的演示表明，当前模型或许已显现出一些较弱的蓄意破坏能力迹象；我们认为，采取最低限度的缓解措施就足以应对这些风险。不过，随着 AI 能力提升，可能需要更贴近现实的评测和更有力的缓解措施。

> Overall, while our demonstrations showed that there are arguably low-level indications of sabotage abilities in current models, we judge that minimal mitigations are sufficient to address the risks. However, more realistic evaluations and stronger mitigations will likely be necessary as AI capabilities improve.

我们希望其他 AI 研究人员和开发者使用、评议并改进这些评测。我们也在论文中讨论了若干可能的改进方向。例如，在人类决策蓄意破坏评测中，我们能否模拟更真实的决策场景以及人们对模型的信任程度？能否将它与代码蓄意破坏评测结合起来，让模型尝试利用社会工程手段，避免代码受到审查？

> We hope that other AI researchers and developers will use, critique, and improve upon these evaluations. We ourselves discuss a number of potential improvements in the paper. For example, can we simulate more realistic decision-making scenarios and levels of trust in models for the human decision sabotage evaluation? Could we combine it with the code sabotage evaluation to allow models to attempt to use social engineering to avoid scrutiny of their code?

这些评测不只给出成功或失败两种结论；它们会根据缓解措施、可疑程度和监督水平，估计模型成功蓄意破坏的可能性。我们希望这些评测能提供有用信息，帮助确定需要达到何种监督水平，才能防范不对齐模型试图蓄意破坏的风险。

> These evaluations aren’t either/or: they estimate how likely a model is to succeed at sabotage for a given level of mitigations, suspiciousness, and oversight. We hope that they provide useful information about what level of oversight is necessary to protect against the potential of a misaligned model attempting sabotage.

所有结果及更多讨论，均可在[这篇完整论文](https://assets.anthropic.com/m/377027d5b36ac1eb/original/Sabotage-Evaluations-for-Frontier-Models.pdf)中查阅。

> All our results, and further discussion, can be found in the full paper [at this link](https://assets.anthropic.com/m/377027d5b36ac1eb/original/Sabotage-Evaluations-for-Frontier-Models.pdf).

*如果你有兴趣加入负责这些及相关问题的团队，请查看我们在对齐科学领域的[研究工程师和研究科学家招聘信息](https://boards.greenhouse.io/anthropic/jobs/4009165008)。*

> *If you’re interested in joining the team working on these and related questions, please see our job listing for* *[Research Engineers and Research Scientists](https://boards.greenhouse.io/anthropic/jobs/4009165008)* *in Alignment Science.*
