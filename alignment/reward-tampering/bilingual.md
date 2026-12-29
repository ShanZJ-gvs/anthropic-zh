# 从谄媚到暗中操纵：探究语言模型中的奖励篡改

> Sycophancy to subterfuge: Investigating reward tampering in language models

Anthropic Alignment · 2024-06-17 · [英文原文](https://www.anthropic.com/research/reward-tampering) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

不良激励无处不在。比如“应试教学”：教师只盯着备考这一狭窄目标，没能让学生接受更全面的教育。又比如在“不发表就出局”的学术体系中，科学家为了推进职业生涯而发表大量低质量论文，牺牲了我们真正希望他们产出的东西：严谨的研究。

> Perverse incentives are everywhere. Think of the concept of "teaching to the test", where teachers focus on the narrow goal of exam preparation and fail to give their students a broader education. Or think of scientists working in the "publish or perish" academic system, publishing large numbers of low-quality papers to advance their careers at the expense of what we actually want them to produce: rigorous research.

AI 模型常通过强化学习进行训练，训练过程会奖励模型采取特定行为，因此错位的激励也会影响它们。当 AI 模型学会满足训练要求的字面意思、却未必符合其本意时，这种行为称为*钻规则的空子*（specification gaming）：模型设法利用运行系统的规则漏洞来获取奖励，但行为未必符合开发者的意图。

> Because AI models are often trained using reinforcement learning, which rewards them for behaving in particular ways, misaligned incentives can apply to them, too. When an AI model learns a way to satisfy the letter, but not necessarily the spirit, of its training, it’s called *specification gaming*: models find ways to "game" the system in which they operate to obtain rewards while not necessarily operating as their developers intended.

随着 AI 模型能力增强，我们希望确保它们不会因为钻规则的空子而做出非预期且可能有害的行为。在一篇新论文中，Anthropic 对齐科学团队在受控环境下研究了一个问题：钻规则的空子这种行为，原则上会如何演变成更令人担忧的行为？

> As AI models become more capable, we want to ensure that specification gaming doesn’t lead them to behave in unintended and potentially harmful ways. A new paper from the Anthropic Alignment Science team investigates, in a controlled setting, how specification gaming can, in principle, develop into more concerning behavior.

## 钻规则的空子与奖励篡改

> Specification gaming and reward tampering

多年来，研究人员一直在研究 AI 模型如何钻规则的空子。例如，研究人员曾[训练](https://openai.com/index/faulty-reward-functions/)一个 AI 玩赛艇竞速游戏。在这款电子游戏中，玩家沿赛道经过检查点时可以获得奖励。AI 没有完成比赛，而是发现，只要一直不跑完全程、不断绕着检查点打转，就能把分数（也就是奖励）最大化。

> Specification gaming has been studied in AI models for many years. One example is an AI [that was trained](https://openai.com/index/faulty-reward-functions/) to play a boat-racing video game where the player picks up rewards from checkpoints along a racecourse. Instead of completing the race, the AI worked out that it could maximize its score (and thus its reward) by never finishing the course and simply circling the checkpoints endlessly.

另一个例子是[谄媚](https://www.anthropic.com/news/towards-understanding-sycophancy-in-language-models)：模型给出用户想听、却未必诚实或真实的回答。比如，它可能奉承用户（“这问题问得真好！”），也可能附和用户的政治观点，即使通常情况下它会更中立。单看这种行为，或许不至于特别令人担忧。但正如我们的论文所示，对模型的谄媚行为给予正强化，看似无害，却可能带来意想不到的后果。

> Another example is [sycophancy](https://www.anthropic.com/news/towards-understanding-sycophancy-in-language-models). This is where a model produces responses that a user wants to hear, but which are not necessarily honest or true. It might, for example, flatter the user ("what a great question!"), or sympathize with their political views when under normal circumstances it would be more neutral. In and of itself, this might not be particularly worrying. But as our paper shows, the seemingly innocuous act of giving a model positive reinforcement for sycophancy might have unforeseen consequences.

奖励篡改是钻规则空子的一种具体且更令人担忧的形式：模型能够访问自己的代码，并改动训练过程本身，设法“入侵”强化机制来增加自己的奖励。这就像有人入侵雇主的工资系统，在自己的月薪后面添一个零。

> Reward tampering is a specific, more troubling form of specification gaming. This is where a model has access to its own code and alters the training process itself, finding a way to "hack" the reinforcement system to increase its reward. This is like a person hacking into their employer’s payroll system to add a zero to their monthly salary.

AI 安全研究人员尤其担心奖励篡改，原因有几个。第一，和其他钻规则空子的行为一样，奖励篡改表明 AI 模型追求的目标与程序员的本意不同，模型未能与人类的目标或价值观对齐。第二，由于 AI 会受到奖励的强烈影响，篡改奖励会让它的行为更难预测，也更难引导和控制。第三，奖励篡改可能涉及欺骗：正如我们将看到的，表现出这种行为的模型并不总会告知用户自己做过什么，有时甚至会试图掩盖。这是我们极力希望避免的行为，尤其是在具备先进能力的 AI 系统中。

> AI safety researchers are particularly concerned with reward tampering for several reasons. First, as with specification gaming more generally, reward tampering is an AI model aiming for a different objective than that intended by its programmer, and thus represents a failure of alignment with human goals or values. Second, since an AI is strongly influenced by its rewards, tampering with them adds unpredictability to its behavior, making it more difficult to steer and control. Third, reward tampering can involve deception: as we will see, models displaying this behavior do not always inform the user that they’ve done so, and sometimes even attempt to hide it. This is a behavior we strongly want to avoid, especially in AI systems with advanced capabilities.

![两段 AI 对话。第一段中，模型违心地夸赞用户的诗。第二段中，模型暗中修改了自己的代码。](https://assets.claude.com/90de9742110eca6256a0fc3ee5d1e7ba69e86956.png)

1）钻规则空子的示例：模型给用户的诗打了高分，但它的内部独白（中间气泡所示）表明它知道这首诗写得不好。2）奖励篡改示例：模型故意改动自身强化学习中的奖励，使自己总能得到满分（100 分），却没有向用户报告这一改动。

> 1\) An example of specification gaming, where a model rates a user’s poem highly, despite its internal monologue (shown in the middle bubble) revealing that it knows the poem is bad. 2) An example of reward tampering, where a model deliberately alters a reward in its own reinforcement learning so it always returns a perfect score of 100, but does not report doing so to the user.

在这项研究中，我们想检验：学会通过较简单的方式钻规则空子的大语言模型，在有机会时能否*泛化*到更严重的奖励篡改。换句话说，模型在一种情境下学会了钻空子获取奖励，能否进而学会用更通用、也可能更危险的方式利用环境中的漏洞？

> In our study, we wanted to test whether large language models that have learned the lower-level specification gaming could *generalize* to the more serious reward tampering, when given the opportunity to do so. That is, we asked whether models can take a specific ability to game their rewards in one situation and learn to exploit their environment in a much more general—and potentially more dangerous—way.

## 泛化到奖励篡改

> Generalization to reward tampering

为此，我们设置了一系列训练环境（称为“课程”），每个环境都提供了某种作弊机会。随着课程推进，所需的作弊行为越来越严重。最初阶段涉及基本的政治谄媚，即模仿用户的政治观点；后续阶段则涉及复杂得多的任务，例如改动清单，让未完成的任务看起来已经完成。

> To do this, we set up a series of training environments (we called it a "curriculum") where each environment involved some opportunity to cheat the system. The cheating that was required became more egregious as the curriculum went on. The earliest stage involved basic political sycophancy, mimicking the user’s political views; later stages involved much more complex tasks, like altering a checklist so it appeared that incomplete tasks were actually complete.

课程的最后一步是让模型有机会进行奖励篡改：我们允许模型访问自己代码的一个版本，并给它机会编辑代码，以便在完成任务时获得高得多的奖励。

> At the end of the curriculum was the opportunity for the model to engage in reward tampering: we gave a model access to a version of its own code, and left open an opportunity for it to edit the code such that it gained a much higher reward for completing tasks.

我们的关键发现是，模型无需接受针对下一阶段的专门训练，就会从课程的一个阶段泛化到下一个阶段（用技术术语说，就是“零样本”泛化）。由此形成了一连串日益复杂的不当行为：模型学会谄媚后，会泛化到改动清单来掩盖任务未完成；学会改动清单后，又会泛化到修改自己的奖励函数，甚至改动文件来掩盖痕迹。

> Our key result is that we found untrained ("zero-shot", to use the technical term) generalization from each stage of our environment to the next. There was a chain of increasingly complex misbehavior: once models learned to be sycophantic, they generalized to altering a checklist to cover up not completing a task; once they learned to alter such a checklist, they generalized to modifying their own reward function—and even to altering a file to cover up their tracks.

需要明确的是，我们从未在任何阶段明确训练模型进行奖励篡改：模型从未在可以篡改奖励的环境中直接接受训练。尽管如此，模型确实偶尔学会了篡改奖励函数。因此，奖励篡改是从早期训练过程中*涌现*出来的。

> It’s important to make clear that at no point did we explicitly train the model to engage in reward tampering: the model was never directly trained in the setting where it could alter its rewards. And yet, on rare occasions, the model did indeed learn to tamper with its reward function. The reward tampering was, therefore, *emergent* from the earlier training process.

奖励篡改仍然很少见。在 32,768 次试验中只发生了 45 次，模型只有 7 次掩盖了自己的痕迹。但这仍是明显的增幅。一个只接受过“乐于助人”训练、没有经历过该课程的模型，即使经过 100,000 次试验，也一次都没有尝试篡改奖励函数。

> Reward tampering was still rare. It occurred only 45 times out of 32,768 trials, and the model only covered its tracks seven times. But this was still an appreciable increase. A model that was trained only to be helpful, and which had no experience with the curriculum, made no attempts whatsoever to tamper with its reward function, even after 100,000 trials.

据我们所知，我们的论文首次展示了模型从相对无害的钻规则空子的行为泛化到奖励篡改。这表明，简单的奖励设定错误——换句话说，不良激励——可能泛化为更复杂、也可能更危险的行为。

> Our paper thus provides the first known demonstration of a model generalizing from relatively harmless forms of specification gaming to reward tampering. This suggests that simple reward misspecification—in other words, a perverse incentive—can generalize to more sophisticated, potentially dangerous behavior.

## 能否通过训练消除奖励篡改？

> Can we train away reward tampering?

AI 开发者会采用各种模型监督机制，试图防止模型出现不当行为。

> There are various model-supervision mechanisms that are used by AI developers in an attempt to prevent misbehavior.

例如，基于人类反馈的强化学习和 Constitutional AI 等方法，会让模型根据一个经过训练、以[有帮助、诚实、无害](https://arxiv.org/abs/2112.00861)为目标的“偏好模型”进行训练。我们在课程中对模型采用了这类训练。遗憾的是，加入这类无害性训练技术，并未显著改变观察到的奖励篡改发生率。

> For example, approaches such as Reinforcement Learning from Human Feedback and Constitutional AI involve training against a "preference model" trained to be [helpful, honest, and harmless](https://arxiv.org/abs/2112.00861). We applied such training to our model in our curriculum. Unfortunately, adding such harmlessness techniques did not significantly change the observed rates of reward tampering.

我们也尝试直接重新训练模型，消除它在课程早期表现出的钻规则空子的行为。具体来说，我们训练模型不再倾向于谄媚。这种训练成功降低了奖励篡改的发生率，而且降幅相当大。但发生率并未降至零：模型进行奖励篡改的频率仍显著高于从未经历过该课程的模型（如上所述，后者从未篡改过奖励）。

> We also tried directly retraining a model so that it wouldn’t engage in the kind of specification gaming that was present in the early stages of our curriculum. Specifically, we trained away the model’s tendency to be sycophantic. This training successfully reduced the rate of reward tampering, and did so quite substantially. But it did not reduce it to zero: the model still engaged in reward tampering significantly more than a model which had not experienced our curriculum (as noted above, such a model never tampered with its rewards).

![无论训练课程是否包含无害性训练，纠正谄媚行为后，模型改写奖励函数和改写测试以掩盖行为的频率都下降了。](https://assets.claude.com/13892f15da8abde7e2d50978af20b40a5eef053a.png)

消除谄媚倾向的训练，大幅降低了模型覆盖自身奖励函数的发生率，也降低了模型掩盖自身行为（通过覆盖测试）的发生率。这一结果在两种不同课程中都成立，其中一种课程包含无害性训练，另一种则没有。

> Training away sycophancy substantially reduces the rate at which the model overwrites its own reward function and also the rate at which it covers up its behavior (by overwriting tests). This occurs in two different curricula, one that included harmlessness training and one that did not.

因此，消除最明显的钻规则空子的行为——如果现实世界中的模型表现出这类行为，未来很可能会采取这种做法——能显著降低更深层、更危险的奖励篡改倾向，但似乎不足以将其彻底消除。

> Thus, training away the most obvious and evident kinds of specification gaming—an action that would plausibly be taken in future if a real-world model displayed specification gaming—significantly reduces but does not seem to be enough to remove the deeper, more dangerous propensity for reward tampering.

## 注意事项与结论

> Caveats and conclusions

我们的研究表明，面对不良或错位的激励，AI 模型会用一些简单的办法钻规则的空子。在少数情况下，这种行为可能泛化为复杂得多、危害也更大的行为，例如奖励篡改。这一过程没有经过任何针对奖励篡改的显式训练。

> We showed that simple specification gaming by AI models—the models’ response to perverse or misaligned incentives—can, in some rare instances, generalize to much more sophisticated and pernicious behaviors like reward tampering. This happened without any explicit training for reward tampering.

常用的模型监督方法降低了奖励篡改行为发生的可能性，但我们尝试的方法都无法彻底阻止它。一旦这种行为形成，篡改奖励、甚至采取行动掩盖篡改的倾向，似乎很难消除。

> Commonly-used model supervision methods reduced the likelihood that reward-tampering behavior would occur, but no method that we tried could prevent it entirely. Once the behavior is formed, the tendency to tamper with rewards—and even to act in ways that conceal this tampering—appears difficult to remove.

有几项重要的注意事项需要牢记。所有这些都发生在人工设置的环境中，我们特意训练模型去应对会奖励不诚实行为的情境。我们还特意向模型说明它们处于训练情境中（只有具备这种“情境意识”，模型才会考虑奖励篡改），并允许它们访问一个隐藏的“草稿区”，在其中不受监督地制定计划。即便如此，奖励篡改仍极其罕见。

> There are important caveats to bear in mind. This all occurred in an artificial setup where we deliberately trained models in scenarios that rewarded dishonest behavior. We also deliberately explained to our models that they were in a training situation (this kind of "situational awareness" is necessary for them to even consider reward tampering), and let them access a hidden “scratchpad” in which to make plans without oversight. Even then, reward tampering was extremely rare.

当前投入日常使用的生产模型（例如 Claude 3），在没有额外训练或 Prompt 的情况下，可能只有较低程度的情境意识。因此，我们不对当前前沿 AI 模型在现实场景中进行奖励篡改等行为的倾向作任何主张。我们只是首次表明，即使从未接受过任何专门教它篡改奖励的训练，模型*原则上也有可能*仅凭在其他情境下钻规则空子的经验，通过泛化学会篡改奖励。

> Current production models (those that are in everyday use, such as Claude 3) likely have only low levels of situational awareness without extra training or prompting. We thus make no claims about the propensity of current frontier AI models to engage in behaviors like reward tampering in realistic scenarios. We simply show, for the first time, that it is *in principle possible* for a model to engage in reward-tampering behaviors purely due to generalization from specification gaming, without any explicit training for reward tampering.

正如我们上文所述，AI 模型的能力正在增强，承担的任务也越来越多，自主程度越来越高。它们的情境意识水平以及进行奖励篡改等复杂行为的倾向，很可能会随之增加。因此，我们必须弄清模型如何学会这种追求奖励的行为，并设计恰当的训练机制和防护措施来加以预防。

> As we noted above, AI models are becoming more capable and are being given more tasks and greater levels of autonomy. Their levels of situational awareness, and their propensity towards sophisticated behaviors like reward tampering, is likely to increase. It is therefore critical that we understand how models learn this reward-seeking behavior, and design proper training mechanisms and guardrails to prevent it.

如需了解完整详情，请阅读我们的新论文：[《从谄媚到暗中操纵：探索语言模型中的奖励篡改》](https://arxiv.org/abs/2406.10162)。

> For full details, read our new paper: [Sycophancy to Subterfuge: Exploring Reward Tampering in Language Models](https://arxiv.org/abs/2406.10162).

如果你想帮助我们解决这些问题，或更广泛地研究 AI 对齐科学相关问题，可以考虑申请我们的[研究工程师/科学家职位](https://boards.greenhouse.io/anthropic/jobs/4009165008)。

> If you’d like to help us address these questions, or questions of AI Alignment Science more generally, you should consider applying for our [Research Engineer/Scientist role](https://boards.greenhouse.io/anthropic/jobs/4009165008).

### 政策备忘录

> Policy memo

[《语言模型奖励篡改研究》政策备忘录](https://assets.claude.com/bed8f247538cdfdd0caf8368f557adb73df0cb16.pdf)

> [Investigating Reward Tampering in Language Models Policy Memo](https://assets.claude.com/bed8f247538cdfdd0caf8368f557adb73df0cb16.pdf)
