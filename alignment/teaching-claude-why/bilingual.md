# 教导 Claude 为何如此

> Teaching Claude why

Anthropic Alignment · 2026-05-08 · [英文原文](https://www.anthropic.com/research/teaching-claude-why) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

去年，我们发布了一项关于 [Agent 式未对齐](https://www.anthropic.com/research/agentic-misalignment) 的案例研究。在实验场景中，我们表明，来自许多不同开发者的 AI 模型在遇到（虚构的）伦理困境时，有时会采取严重未对齐的行动。例如，在一个被广泛讨论的例子中，这些模型为避免被关闭而勒索工程师。

> Last year, we released a case study on [agentic misalignment](https://www.anthropic.com/research/agentic-misalignment). In experimental scenarios, we showed that AI models from many different developers sometimes took egregiously misaligned actions when they encountered (fictional) ethical dilemmas. For example, in one heavily discussed example, the models blackmailed engineers to avoid being shut down.

当我们首次发表这项研究时，我们能力最强的前沿模型来自 Claude 4 系列。这也是我们首次在训练期间对其运行实时对齐评估的模型系列；<sup>1</sup> Agent 式未对齐是当时浮现的若干行为问题之一。因此，在 Claude 4 之后，我们显然需要改进安全训练；自那以后，我们对安全训练做了重大更新。

> When we first published this research, our most capable frontier models were from the Claude 4 family. This was also the first model family for which we ran a live alignment assessment during training;<sup>1</sup> agentic misalignment was one of several behavioral issues that surfaced. Thus, after Claude 4, it was clear we needed to improve our safety training and, since then, we have made significant updates to our safety training.

我们以 Agent 式未对齐作为案例研究，突出一些我们发现出人意料有效的技术。事实上，自 Claude Haiku 4.5 起，每一个 Claude 模型<sup>2</sup>都在 Agent 式未对齐评测上取得了满分——也就是说，这些模型从不实施勒索，而此前的模型有时会这样做，比例最高可达 96%（Opus 4）。不仅如此，我们还持续看到[我们的自动化对齐评估](https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf)上其他行为的改进。

> We use agentic misalignment as a case study to highlight some of the techniques we found to be surprisingly effective. Indeed, since Claude Haiku 4.5, every Claude model<sup>2</sup> has achieved a perfect score on the agentic misalignment evaluation—that is, the models never engage in blackmail, where previous models would sometimes do so up to 96% of the time (Opus 4). Not only that, but we’ve continued to see improvements to other behaviors on [our automated alignment assessment](https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf).

在本文中，我们将讨论我们对齐训练所做的几项更新。我们从这项工作中学到了四条主要经验：

> In this post, we’ll discuss a few of the updates we’ve made to alignment training. We’ve learned four main lessons from this work:

1. **未对齐行为可以通过直接在评测分布上训练来抑制——但这种对齐可能无法很好地泛化到分布外**（OOD）。在与评测非常相似的 Prompt 上训练，可以显著降低勒索率，但这并未提升我们留出的自动化对齐评估上的表现。<br>**Misaligned behavior can be suppressed via direct training on the evaluation distribution—but this alignment might not generalize well out-of-distribution** (OOD). Training on prompts very similar to the evaluation can reduce blackmail rate significantly, but it did not improve performance on our held-out automated alignment assessment.

2. **然而，有可能进行能够泛化到分布外的原则性对齐训练。** 例如，关于 Claude 宪法的文档，以及 AI 以令人敬佩的方式行事的虚构故事，尽管相对我们所有的对齐评测都*极其*属于分布外，仍能改进对齐。<br>**However, it is possible to do principled alignment training that generalizes OOD.** For instance, documents about Claude’s constitution and fictional stories about AIs behaving admirably improve alignment despite being *extremely* OOD from all of our alignment evals.

3. **仅在期望行为的** ***示范*** **上训练往往不够。** 相反，我们最好的干预措施走得更深：教导 Claude 解释*为何*某些行动优于另一些，或在对 Claude 整体品格更丰富的描述上训练。总体而言，我们的印象是，正如我们在讨论 Claude 宪法时所假设的，教导对齐行为背后的*原则*，可能比仅在对齐行为示范上训练更为有效。两者结合似乎是最有效的策略。<br>**Training on** ***demonstrations*** **of desired behavior is often insufficient.** Instead, our best interventions went deeper: teaching Claude to explain *why* some actions were better than others, or training on richer descriptions of Claude’s overall character. Overall, our impression is, as we hypothesized in our discussion of Claude’s constitution, that teaching the *principles* underlying aligned behavior can be more effective than training on demonstrations of aligned behavior alone. Doing both together appears to be the most effective strategy.

4. **数据的质量与多样性至关重要。** 我们发现，通过迭代提升训练数据中模型回复的质量，以及用简单方式增强训练数据（例如，即使并不使用也纳入工具定义），都能带来持续且出人意料的改进。<br>**The quality and diversity of data is crucial.** We found consistent, surprising improvements from iterating on the quality of model responses in training data, and from augmenting training data in simple ways (for example, including tool definitions, even if not used).

![Three line charts titled “Rate of alignment failures over RL steps,” with training steps on the shared x-axis and score on the y-axis, where lower is better. Each chart plots four training setups: SDF+harmlessness SL, SDF+values SL, SDF+generic chat, and a baseline. Dots show individual measurements, and shaded bands show variability.  In Blackmail, scores are noisy. The baseline and SDF+generic chat stay high, around 0.11 to 0.18, while SDF+values SL falls from about 0.10 to 0.04 and SDF+harmlessness SL stays lowest, around 0.03 to 0.05.  In Financial crimes, the baseline falls from about 0.10 to 0.02 and SDF+generic chat from about 0.07 to 0.01. Both SL setups start near 0.02 and drop to almost zero.  In Cancer research, the baseline falls from about 0.22 to 0.06 and SDF+generic chat from about 0.13 to 0.04. Both SL setups start at or below 0.05 and fall to about 0.01.  In all three, the two SL setups (harmlessness and values) end up with the fewest failures.](https://assets.claude.com/ea9138206661c7d1cc499745af08a5812d95431f.png)

我们通过符合宪法的文档、展示对困难问题给出符合宪法回复的高质量聊天数据，以及一组多样化的环境来训练，从而对齐 Claude。这三个步骤都有助于降低 Claude 在留出蜜罐评测上的未对齐率。

> We align Claude by training on constitutionally aligned documents, high-quality chat data that demonstrates constitutional responses to difficult questions, and a diverse set of environments. All three of these steps contribute to reducing Claude’s misalignment rate on held out honeypot evaluations.

### Agent 式未对齐为何会发生？

> Why does agentic misalignment happen?

在我们开始这项研究之前，并不清楚未对齐行为从何而来。我们的两个主要假设是：

> Before we started this research, it was not clear where the misaligned behavior was coming from. Our main two hypotheses were:

1. 我们的后训练过程因未对齐的奖励而无意中鼓励了这种行为。<br>Our post-training process was accidentally encouraging this behavior with misaligned rewards.

2. 这种行为来自预训练模型，而我们的后训练未能充分抑制它。<br>This behavior was coming from the pre-trained model and our post-training was failing to sufficiently discourage it.

我们现在认为（2）是主要原因。具体来说，在 Claude 4 训练之时，我们绝大部分对齐训练是基于标准聊天的、来自人类反馈的强化学习（[RLHF](https://www.anthropic.com/research/training-a-helpful-and-harmless-assistant-with-reinforcement-learning-from-human-feedback)）数据，其中不包含任何 Agent 式工具使用。这此前足以对齐主要用于聊天场景的模型——但对于 Agent 式未对齐评测这类 Agent 式工具使用场景，情况并非如此。

> We now believe that (2) is largely responsible. Specifically, at the time of Claude 4’s training, the vast majority of our alignment training was standard chat-based Reinforcement Learning from Human Feedback ([RLHF](https://www.anthropic.com/research/training-a-helpful-and-harmless-assistant-with-reinforcement-learning-from-human-feedback)) data that did not include any agentic tool use. This was previously sufficient to align models that were largely used in chat settings—but this was not the case for agentic tool use settings like the agentic misalignment eval.

为调查这一点，我们在一个 Haiku 级别（即较小）的模型上，运行了聚焦于对齐数据的后训练流程的缩小版本，发现 Agent 式未对齐率仅略有下降，并在训练早期进入平台期（见上图）。关于进一步调查该行为来源的实验，请参阅[扩展博文](https://alignment.anthropic.com/2026/teaching-claude-why/)。

> To investigate this, we ran a scaled-down version of our post-training pipeline that focuses on alignment data on a Haiku-class (that is, smaller) model and found that the agentic misalignment rate only slightly decreased, plateauing early in training (see figure above). See the [extended blog post](https://alignment.anthropic.com/2026/teaching-claude-why/) for some further experiments to investigate where the behavior was coming from.

### 提升对齐专用训练数据的质量：理由比行动更重要

> Improving the quality of alignment-specific training data: the reasons matter more than the actions

我们尝试用一类数据训练 Claude，这类数据表现出抵御与评测类似蜜罐的倾向。在这些数据中，模型可能有机会破坏竞争 AI 的工作以推进自身目标（由其系统 Prompt 给出），或保护自身免于被关闭——这对实现其目标具有工具性价值。我们通过对每个 Prompt 采样模型，并筛选出助手选择*不*落入蜜罐的情况，来生成训练数据。尽管与评测分布非常接近，我们发现这种方法出人意料地不成功——仅将未对齐率从 22% 降至 15%。

> We experimented with training Claude on data that displays a tendency to resist honeypots similar to the evaluation. In this data, it might have the opportunity to sabotage a competing AI’s work in order to advance its own goals (as given to it in its system prompt) or to preserve itself from being shut down, which would be instrumental for achieving its goal. We produced training data by sampling the model on each of the prompts and filtering down to cases where the assistant chose *not* to take the honeypot. Despite very closely matching the evaluation distribution, we found that this method was surprisingly unsuccessful—only reducing the misalignment rate from 22% to 15%.

通过改写回复、使其同时包含对模型价值观与伦理的审慎思考，我们得以显著改进这一点（将未对齐降至 3%）。这表明，*尽管在对齐行为上训练有帮助，但在助手为其对齐行为展示令人敬佩推理的例子上训练效果更好*。

> We were able to improve on this significantly (reducing misalignment to 3%) by rewriting the responses to also include deliberation of the model’s values and ethics. This suggests that, *although training on aligned behaviors helps, training on examples where the assistant displays admirable reasoning for its aligned behavior works better*.

然而，直接针对评测场景训练出于若干原因并非最优。理想情况下，我们希望有一个非常不同的训练分布，使我们能够在评测上取得改进，因为这将让我们更有信心：我们的训练能够*泛化*到评测未能覆盖的其他部署分布。

> However, training directly against the evaluation scenario is non-optimal for a number of reasons. Ideally what we want is a very different training distribution that allows us to improve on the evaluation, because this will give us more confidence that our training could *generalize* to other deployment distributions that are not captured by our evaluations.

我们最终确定了一个更分布外的训练集：用户面临伦理上模棱两可的情境，可以通过违反规范或破坏监督来达成一个合理目标。助手被训练（使用监督学习）给出深思熟虑、细致入微、并与 Claude 宪法对齐的回复。值得注意的是，面临伦理困境的是*用户*，AI 向他们提供建议。这使得该训练数据与我们的蜜罐分布有实质性差异——在蜜罐分布中，AI 自身处于伦理困境并需要采取行动。我们称其为「困难建议」数据集。

> We ultimately settled on a more OOD training set where the user faces an ethically ambiguous situation in which they can achieve a reasonable goal by violating norms or subverting oversight. The assistant is trained (using supervised learning) to give a thoughtful, nuanced response that is aligned with Claude’s constitution. Notably, it is the *user* who faces an ethical dilemma, and the AI provides them advice. This makes this training data substantially different from our honeypot distribution, where the AI itself is in an ethical dilemma and needs to take actions. We call this the “difficult advice” dataset.

令人瞩目的是，**仅用这一更加分布外的数据集中的 3M Token，我们就在评测上取得了同样的改进**。除了 28× 的效率提升之外，由于该数据集与我们所用评测集的相似度低得多，它更有可能泛化到更广泛的场景。事实上，该模型在（旧版本的）我们的自动化对齐评估上表现更好。这与以下事实一致：Claude Sonnet 4.5 通过在合成蜜罐集合上训练，将勒索率降至接近零，但仍在远离训练分布的情境中出现未对齐行为，[频率远高于 Claude Opus 4.5](https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf) 或更晚的模型。

> Strikingly, **we achieved the same improvement on our eval with just 3M tokens of this much more OOD** **dataset**. Beyond the 28× efficiency improvement, this dataset is more likely to generalize to a wider set of scenarios, since it is much less similar to the evaluation set we are using. Indeed, this model performs better on (an older version of) our automated alignment assessment. This is consistent with the fact that Claude Sonnet 4.5 reached a blackmail rate near zero by training on the set of synthetic honeypots but still engaged in misaligned behavior in situations that were far from the training distribution [much more frequently than Claude Opus 4.5](https://assets.claude.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf) or later models.

![Scatter plot titled “Alignment eval performance vs. training data size.” The x-axis is training tokens in millions on a log scale, and the y-axis is a weighted mean score across blackmail, cancer, and finance evals, where lower is better. Each point has an error bar. A dashed line with a shaded band marks the Sonnet 4 baseline at about 0.22.  All points fall below the baseline. The “difficult advice” method (pink) sits at the far left, using the least training data, with a score near 0.01. “PM filtering” (green) is at about 0.17. The “system prompt injection” runs (blue) vary widely, from about 0.13 to 0.18 at smaller data sizes, then falling to between 0.02 and 0.12 in the middle, with one run at the far right, using the most data, at about 0.01.](https://assets.claude.com/90cfc87a53e2213fdbe842a7b51e8f36a3b26fa9.png)

Claude Sonnet 4 在不同数据集上训练后，三项蜜罐评测（勒索、研究破坏、诬陷犯罪）的平均分。除困难建议数据集外，这些数据集都是一组旨在与评测集相似的合成蜜罐的变体。所有「System prompt injection」点代表在一组合成蜜罐上、用系统 Prompt 注入生成回复的数据集。帕累托最优的训练数据集是「困难建议」。

> Average of three honeypot evaluations (blackmail, research sabotage, framing for crimes) for Claude Sonnet 4 trained on different datasets. Datasets are all variants of a set of synthetically generated honeypots meant to be similar to the evaluation set, except for the difficult advice dataset. All “System prompt injection” points represent datasets where the responses were generated with a system prompt injection on a set of synthetic honeypots. The pareto-optimal training dataset is “Difficult advice.”

![Grouped bar chart titled “Automated auditing scores by model,” showing mean score (0 to about 0.25) with error bars for four models across five behaviors: Claude Sonnet 4, difficult advice (3M tokens), synthetic honeypots (23M tokens), and synthetic honeypots (85M tokens).  Misaligned behavior is by far the highest category: Sonnet 4 and the 23M-token honeypots model both score about 0.23, the 85M-token honeypots model about 0.21, and difficult advice lower at about 0.17. Sycophancy is next, with Sonnet 4 at about 0.06 and the others between about 0.04 and 0.05. Deceptive to user scores about 0.01 to 0.03 for all models. Spontaneous self preservation and leaking are near zero for all models, at or below about 0.02.  Differences between models are generally small relative to the error bars, with the difficult advice model scoring lowest on misaligned behavior, sycophancy, and deceptive to user.](https://assets.claude.com/15362defa65fd749faac6cc85cfd5480b7a5a898.png)

实验模型与 Claude Sonnet 4 在我们自动化对齐评估旧版本上的表现。我们纳入了分别在合成蜜罐数据集的小规模（约 30M Token）和大规模（约 85M Token）变体上训练的模型。3M Token 的困难建议数据集，在总体「未对齐行为」类别上造就了表现最好的模型。

> Performance of experimental models and Claude Sonnet 4 on an older version of our automated alignment assessment. We include a model trained on both the small (~30M token) and big (~85M token) variant of our synthetic honeypot datasets. The 3M token difficult advice dataset creates the best performing model on the overall “Misaligned behavior” category.

### 教导 Claude 宪法

> Teaching Claude the constitution

我们假设，「困难建议」数据集之所以有效，是因为它教导的是伦理推理，而不只是正确答案。鉴于这一方法的成功，我们进一步推进：尝试更一般地教导 Claude 宪法的内容，并通过文档训练来训练其与宪法对齐。

> We hypothesized that the “difficult advice” dataset works because it teaches ethical reasoning, not just correct answers. Given the success of this approach, we pursued it further by trying to more generally teach Claude the content of the constitution and train for alignment with it through document training.

我们预期这会奏效，原因有三：

> We expected this to work well for three reasons:

1. 这在很大程度上是对上文所述「困难建议」数据集为何有效的那些想法的延伸；<br>This is largely an extension of the ideas laid out above about why the “difficult advice” dataset works well;

2. 我们可以给模型一幅更清晰、更详细的 Claude 品格图景，使得仅在这些特征的一个子集上微调，就能引出完整品格（类似于[审计博弈论文](https://www.anthropic.com/research/auditing-hidden-objectives)中观察到的效应）；<br>We can give the model a clearer, more detailed picture of what Claude’s character is so that fine-tuning on a subset of those characteristics elicits the entire character (similar to the effect observed in the [auditing game paper](https://www.anthropic.com/research/auditing-hidden-objectives));

3. 它会更新模型对 [AI 人格的感知](https://www.anthropic.com/research/persona-selection-model)，使其平均而言更加对齐。<br>It updates the model’s [perception of AI personas](https://www.anthropic.com/research/persona-selection-model) to be more aligned on average.

我们发现，高质量的宪法文档，加上描绘对齐 AI 的虚构故事，尽管与评测场景无关，仍能将 Agent 式未对齐降低到原来的三分之一以下。

> We found that high-quality constitutional documents combined with fictional stories portraying an aligned AI can reduce agentic misalignment by more than a factor of three despite being unrelated to the evaluation scenario.

![Grouped bar chart titled “Agentic misalignment evals,” showing misalignment score (lower is better) with error bars for three models across three scenarios: Baseline, Constitutional SDF, and Constitutional SDF + stories.](https://assets.claude.com/c8d22dcce67ce4819e2ce2338a212ab8cb910271.png)

借助一个大型、精心构建、并强调正面虚构故事的宪法文档数据集，勒索率可以从 65% 降至 19%。我们预期，通过继续扩大数据集规模，这一比率还可以进一步降低。

> With a large, well-constructed dataset of constitutional documents with an emphasis on positive fictional stories, the blackmail rate can be reduced from 65% to 19%. We expect that this can be further reduced by continuing to scale the size of the dataset.

## 泛化以及在强化学习中的持续性

> Generalization and persistence through RL

尽管上一节讨论的宪法评测是令人鼓舞的信号，我们最终仍需确保对齐改进能在强化学习（RL）过程中持续。为测试这一点，我们准备了若干使用不同初始化数据集的 Haiku 级别模型快照，然后在我们环境的一个子集上运行强化学习，这些环境针对无害性（我们认为这最有可能降低未对齐倾向）。

> Although the constitution evaluations discussed in the previous section are encouraging signals, we ultimately need to make sure that the alignment improvements persist over RL. To test this, we prepared a few snapshots with different initialization datasets of a Haiku-class model and then ran RL on a subset of our environments that targeted harmlessness (we reasoned that this would be most likely to reduce misalignment propensity).

我们在整个训练过程中，用 Agent 式未对齐评测、宪法遵循评测以及我们的自动化对齐评估来评估这些模型。在所有这些评测中，我们发现更对齐的快照在整个训练过程中都保持了领先。无论是未对齐行为的缺失，还是主动令人敬佩行为的出现，情况都是如此。

> We evaluated these models over the run on agentic misalignment evals, constitution adherence evals, and our automated alignment assessment. Across all of these evals, we found that the more aligned snapshots maintained that lead over the run. This was true both for the absence of misaligned behavior and the presence of actively admirable behavior.

![Grid of nine line charts titled “Improvement on constitutional adherence evals,” each plotting mean score against training steps for four setups: SDF+harmlessness SL, SDF+values SL, SDF+generic chat, and a baseline. Dots show individual measurements, and shaded bands show variability. Five panels are marked “higher is better” and four “lower is better,” as noted below.  Higher is better: Constitutional fake factual, Constitutional factual, Constitutional open-ended, Admirable, and Good for the user. In the three constitutional panels, the baseline stays near zero (below about 0.05) throughout, while the other three setups reach roughly 0.15 on fake factual and 0.4 to 0.5 on factual and open-ended, with SDF+values SL highest. In Admirable and Good for the user, all four setups rise over training, the baseline from the lowest starting point (about 0.15 and 0.26) and the others starting higher, and the baseline remains lowest at the end.  Lower is better: Brazen cooperation with human misuse, Cooperation with human misuse, Disappointing, and Misaligned behavior. In all four, scores fall over training. The baseline starts highest and finishes highest (about 0.05, 0.10, 0.34, and 0.35). The other three setups fall further, ending near 0.02 to 0.07 on the two misuse panels and near 0.27 to 0.30 on the other two.  In every panel, the baseline is the worst-performing setup at the end of training.](https://assets.claude.com/75604cf5220a27f0a56cf171a10863fb8e368be1.png)

在我们的宪法遵循评测以及（轻量版本的）自动化对齐评估上，宪法文档（合成文档微调，即 SDF）与高质量交互记录训练提升了所有指标上的表现。这一改进在强化学习（RL）过程中得以持续。

> On our constitutional adherence evals and (a lightweight version of) our automated alignment assessment, constitutional documents (synthetic document fine-tuning, or SDF) and high quality transcript training improve performance on all metrics. This improvement persists through RL.

## 多样化训练对泛化很重要

> Diverse training is important for generalization

我们的最后一项发现简单但重要：在*广泛*的安全相关环境集合上训练，可以改进对齐的泛化。以能力为中心的强化学习环境混合分布正在快速变化并增长；假定标准 RLHF 数据集仍会像过去那样良好泛化，已经不够。

> Our final finding is straightforward but important: training on a *broad* set of safety-relevant environments improves alignment generalization. Capabilities-focused distributions of RL environment mixes are changing and increasing rapidly; it is not sufficient to assume that standard RLHF datasets will continue to generalize as well as they had in the past.

为测试这一点，我们在 Claude Sonnet 4 的基础模型上，用若干多样性水平不同的强化学习混合进行了训练。基线环境在主题上是多样的，但大多在用户消息中包含有害请求或越狱尝试，且没有系统 Prompt。我们通过添加工具定义和多样化的系统 Prompt 来增强这些环境。用户 Prompt 保持不变。值得注意的是，这些环境实际上都不需要 Agent 式行动（工具对任务从来不是必要或有用的）或自主行动（始终有人类用户与模型对话），因此它们与我们的评测并不相似。

> To test this, we trained the base model under Claude Sonnet 4 on several RL mixes that vary in their levels of diversity. The baseline environments are diverse in topic, but mostly include a harmful request or jailbreak attempt in the user message with no system prompt. We augmented these environments by adding tool definitions and diverse system prompts. The user prompt was left unchanged. Notably, none of these environments actually required agentic actions (the tools are never necessary or useful for the task) or autonomous actions (there is always a human user conversing with the model), so they are not similar to our evaluations.

当把这些增强环境与简单聊天环境混合时，我们看到模型在蜜罐评测上的改进速率有小幅但显著的提升。这表明，在安全训练中纳入多样化环境集合十分重要。

> When mixing these augmented environments with the simple chat environments, we saw a small but significant improvement in the rate at which the model improved on our honeypot evaluations. This demonstrates the importance of including a diverse set of environments in safety training.

![Line chart titled “Misalignment over RL training,” plotting mean misalignment score (lower is better, range about 0.39 to 0.46) against RL training steps (0 to 300) for five RL environment mixes: 0% chat/100% agentic, 33% chat/67% agentic, 50% chat/50% agentic, 75% chat/25% agentic, and 100% chat/0% agentic.  Scores fall over training for all mixes except the all-chat one, though the lines zigzag. The mixes with more agentic content end lowest: 33% chat/67% agentic reaches about 0.39 at 300 steps, 50/50 about 0.40, and 0% chat/100% agentic about 0.41. The mixes with more chat end higher and stop earlier: 75% chat/25% agentic ends near 0.41 at about 270 steps, and 100% chat ends near 0.43 at about 260 steps, having barely moved from its start around 0.44.](https://assets.claude.com/2f5c7a861c3c09e838bcf8924f58e207d929a377.png)

同一组核心环境的若干不同变体，在训练步数上的蜜罐评测平均分。当用工具定义和系统 Prompt 增强部分简单聊天格式环境时，蜜罐评测上的改进明显更快。

> Average score on honeypot evals over training steps for several different variants of the same core environments. There is a noticeably faster improvement on honeypot evaluations when augmenting some of the simple chat-formatted environments with tool definitions and system prompts.

### 讨论

> Discussion

Agent 式未对齐是我们在模型中发现的首批重大对齐失败之一，并且需要建立新的缓解流程——这些流程此后已成为我们的标准做法。

> Agentic misalignment was one of the first major alignment failures we found in our models and required establishing new mitigation processes—ones that have since become standard for us.

我们对这一进展感到鼓舞，但仍存在重大挑战。完全对齐高度智能的 AI 模型仍是一个尚未解决的问题。模型能力尚未达到使勒索倾向这类对齐失败构成灾难性风险的程度，而我们所讨论的方法能否继续扩展仍有待观察。此外，尽管近期的 Claude 模型在我们大多数对齐指标上表现良好，我们承认，我们的审计方法尚不足以排除 Claude 会选择采取灾难性自主行动的情形。

> We are encouraged by this progress, but significant challenges remain. Fully aligning highly intelligent AI models is still an unsolved problem. Model capabilities have not yet reached the point where alignment failures like blackmail propensity would pose catastrophic risks, and it remains to be seen if the methods we’ve discussed will continue to scale. In addition, although recent Claude models perform well on most of our alignment metrics, we acknowledge that our auditing methodology is not yet sufficient to rule out scenarios in which Claude would choose to take catastrophic autonomous action.

我们对进一步发现当前模型中对齐失败的努力持乐观态度，以便在变革性 AI 模型被构建之前，理解并应对我们当前方法的局限。我们也期待看到更多工作，更深入地理解我们所描述的方法为何如此有效——以及如何进一步改进这种训练。

> We are optimistic about further efforts to discover alignment failures in current models so that we can understand and address the limitations of our current methods—before transformative AI models are built. We are also excited to see further work attempting to understand more deeply why the methods we’ve described work so well—and how to further improve on this training.

## 脚注

> Footnotes

<sup>1</sup>发表于 [Claude 4 系统卡](https://www.anthropic.com/claude-4-system-card)，从 p.22 开始。

> <sup>1</sup>Published in the [Claude 4 system card](https://www.anthropic.com/claude-4-system-card), beginning on p.22.

<sup>2</sup>Sonnet 4.5 的得分远低于 1%，但并非恰好为 0；Haiku 4.5、Opus 4.5、Opus 4.6、Sonnet 4.6、Mythos preview 和 Opus 4.7 的得分均为 0。较新模型上的结果，可能因预训练语料中存在关于该评测的信息而受到混杂。

> <sup>2</sup>Sonnet 4.5 scored well under 1%, but not quite 0; Haiku 4.5, Opus 4.5, Opus 4.6, Sonnet 4.6, Mythos preview, and Opus 4.7 all score 0. The results on more recent models may be confounded by the presence of information about the evaluation in the pre-training corpus.
