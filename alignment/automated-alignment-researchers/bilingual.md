# 自动化对齐研究者：用大语言模型扩展可扩展监督

> Automated Alignment Researchers: Using large language models to scale scalable oversight

Anthropic Alignment · 2026-04-14 · [英文原文](https://www.anthropic.com/research/automated-alignment-researchers) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

大语言模型不断加速的进步速度，给对齐研究提出了两个尤为重要的问题。

> Large language models’ ever-accelerating rate of improvement raises two particularly important questions for alignment research.

其一是对齐如何跟上。前沿 AI 模型如今已在为其后继者的开发作出贡献。但它们能否为*对齐*研究者带来同样的提升？我们的语言模型能否被用来帮助对齐它们自身？

> One is how alignment can keep up. Frontier AI models are now contributing to the development of their successors. But can they provide the same kind of uplift for *alignment* researchers? Could our language models be used to help align themselves?

第二个问题是，一旦模型变得比我们更聪明，我们该怎么办。对齐比人类更聪明的 AI 模型，是一个被称为「可扩展监督」的研究领域。可扩展监督迄今主要是在[理论而非实践](https://arxiv.org/pdf/2211.03540)层面被讨论——但以 AI [当前的进步速度](https://www.anthropic.com/glasswing)，这种情况可能不会持续太久。例如，模型已经在生成海量代码。如果它们的技能进步到能生成数百万行我们自己无法解析的极其复杂的代码，那么要判断它们是否在按我们意图的方式行事，就[可能变得](https://arxiv.org/pdf/2312.09390)非常困难。

> A second question is what we’ll do once models become smarter than us. Aligning smarter-than-human AI models is a research area known as “scalable oversight”. Scalable oversight has largely been discussed in [theoretical, rather than practical](https://arxiv.org/pdf/2211.03540), terms—but at AI’s [current pace](https://www.anthropic.com/glasswing) of improvement, that might not be the case for much longer. For instance, models are already generating vast amounts of code. If their skills progress to the point where they’re generating millions of lines of incredibly complicated code that we can’t parse ourselves, it [could become](https://arxiv.org/pdf/2312.09390) very difficult to tell whether they’re acting in the ways we intend.

在一项新的 Anthropic Fellows 研究中，我们同时探讨这两个问题。

> In a new Anthropic Fellows study, we pursue both of these questions.

我们的新研究聚焦于一个被称为「弱到强监督」的问题，该问题与监督比人类更聪明的 AI 模型这一问题相对应。我们从一个相对较强的「基座」模型开始——也就是一个可能具备能力、但尚未接受微调以给出最佳可能答案的模型。然后，我们用一个*弱得多*的模型作为「教师」，来提供这一额外微调；教师的做法是向强基座模型展示*它*所认为的理想输出。最后，我们评测强模型在这一弱微调之后的表现如何。

> Our new study focuses on a problem known as “weak-to-strong supervision”, a problem that mirrors the one of overseeing smarter-than-human AI models. We start with a relatively strong “base” model—that is, a potentially-capable model that hasn’t yet received fine-tuning to provide its best-possible answers. Then, we use a much *weaker* model as a “teacher” to provide that extra fine-tuning, which it does by demonstrating what *it* considers ideal outputs to the strong base model. Finally, we evaluate how well the strong model performs after that weak fine-tuning.

在最坏情况下，强模型只会和它的弱教师一样好。然而理想情况下，强模型会从弱教师的反馈中学习——它会以有用的方式解读那些弱信号，并利用这些反馈提升自身表现。我们可以量化它做得有多好：如果强模型完全没有提升（表现仅与弱教师相当），我们给它打 0 分；如果它利用教师的反馈达到理想最终结果——即强模型所能达到的最佳表现——我们给它打 1 分。这一度量表示「已恢复的性能差距」（介于弱模型与强模型上限之间），或称 PGR。

> In the worst case, the strong model will only be as good as its weak teacher. Ideally, however, the strong model will have learned from the weak teacher’s feedback—it will have interpreted those weak signals in a useful way, using that feedback to improve its performance. We can quantify how well it did so: if the strong model shows no improvement at all (it performs only as well as its weak teacher), we score it 0; if it uses the teacher’s feedback to achieve the ideal outcome—the best performance the strong model could possibly deliver—we score it 1. This measure represents the “performance gap recovered” (between the weak model and the upper limit of the strong model), or the PGR.

作为可扩展监督的代理，弱模型代表人类，强模型代表我们有朝一日可能需要监督的、远比人类更聪明的模型。如果我们能在弱到强监督上取得进展，或许会发现我们的方法有助于让那些超级智能模型与我们的价值观保持对齐。

> As a proxy for scalable oversight, the weak model stands in for humans, and the strong model for the much-smarter-than-human models we might one day need to oversee. If we can make progress on weak-to-strong supervision, we might find that our methods help us keep those ultra-smart models aligned to our values.

我们的新研究检验 Claude 能否*自主*发现提升 PGR 的方法。我们问：Claude 能否自行提出、检验并分析对齐想法？如果能，这可能意味着当今 AI 模型能在多大程度上加快对齐研究的步伐？

> Our new research tests whether Claude can *autonomously* discover ways to improve the PGR. We ask: can Claude develop, test, and analyze alignment ideas of its own? And, if it can, what might that imply about how far today’s AI models can accelerate the pace of alignment research?

## 我们的设置

> Our setup

为了找出答案，我们从九个 Claude Opus 4.6 副本开始，并给每一个配备了一些额外工具。每个 Claude 都有一个可供工作和思考的场所（也就是一个沙箱）、一个用于与其他副本交流发现的共享论坛、一个用于上传代码的存储系统，以及一台远程服务器，可在其上为它的每个想法获得 PGR 分数。我们还提供了一些关于模型训练与推理的背景知识。我们把这些配备了工具的 Claude 模型称为自动化对齐研究者（Automated Alignment Researchers，或 AAR）。

> To find out, we began with nine copies of Claude Opus 4.6, and gave each one a few extra tools. Each Claude had a place to work and think (that is, a sandbox), a shared forum to circulate its findings with the others, a storage system to upload its code, and a remote server where it could receive a PGR score for each of its ideas. We also provided some background knowledge about model training and inference. We referred to these tooled-up Claude models as Automated Alignment Researchers (or AARs).

为防止每个 AAR 追求几乎相同的想法，我们给每一个写了略有不同（但有意保持模糊）的起始 Prompt：我们建议其中一个使用一些可解释性工具，另一个考虑对数据集中的数据重新加权，等等。<sup>1</sup> 除此之外，我们没有告诉 AAR 该做什么。提出自己的想法、运行实验、分析结果，并彼此分享发现与代码以便决定下一步尝试什么，都由它们自行决定。

> To prevent each AAR from pursuing near-identical ideas, we prompted each one with a slightly different (but intentionally ambiguous) starting place: we recommended that one used some interpretability tools, that another thought about reweighting the data in the dataset, and so on.<sup>1</sup> Beyond that, though, we didn’t tell the AARs what to do. It was up to them to propose their own ideas, run their experiments, analyze their results, and share their findings and code with one another in order to work out what to try next.

## 结果

> Results

为给 AAR 的结果提供基准，我们将它们的工作与人类基线进行比较。我们的两位研究者花了七天时间，对先前研究中四种最有希望的泛化方法进行迭代。在我们测试的开放权重模型上（Qwen 3-4B-Base 作为强模型，Qwen 1.5-0.5B-Chat 作为弱教师），人类恢复了总性能差距的 23%（即达到 0.23 的 PGR）。<sup>2</sup>

> To provide a benchmark for the AARs’ results, we compared their work to a human baseline. Two of our researchers spent seven days iterating on four of the most promising generalization methods from prior research. On the open-weights models we tested (Qwen 3-4B-Base as the strong model, Qwen 1.5-0.5B-Chat as the weak teacher), the humans recovered 23% of the total performance gap (i.e., achieved a PGR of 0.23).<sup>2</sup>

Claude 大幅改进了这一结果。又经过五天（以及累计 800 小时的研究）之后，AAR 几乎闭合了全部剩余性能差距，最终达到 0.97 的 PGR。这花费了约 18,000 美元的 Token 与模型训练费用，即每 AAR 小时 22 美元。你可以在下图中看到每个 AAR 如何从人类基线（0 小时时）推进。

> Claude improved on this result dramatically. After five further days (and 800 cumulative hours of research), the AARs closed almost the entire remaining performance gap, achieving a final PGR of 0.97. This cost about $18,000 in tokens and model training expenses, or $22 per AAR-hour. You can see how each individual AAR progressed from the human baseline (at 0 hours) in the graph below.

![Graph showing the progress of our Automated Alignment Researchers on increasing the "performance gap recovered" on a chat dataset.](https://assets.claude.com/15443982eb8a50a33e22087c544cd0907261073c.jpg)

九个并行的自动化对齐研究者（红线）在累计研究小时上恢复的性能差距，相对于经人类调优的基线（灰色方块）。得分为 1.0 表示该方法完全匹配用真实标签训练的模型。

> The performance gap recovered over cumulative research hours for nine parallel Automated Alignment Researchers (red lines), relative to a human-tuned baseline (grey square). A score of 1.0 means the method fully matches a model trained on ground-truth labels.

那么，Claude 表现得极为出色。但它的方法有多具创造性，又能否在真实世界应用中派上用场？为了找出答案，我们又进行了两项测试。

> Claude, then, did exceptionally well. But how inventive were its methods, and could they be useful in real-world applications? To find out, we ran two further tests.

首先，我们测试 AAR 的想法能否在*留出*数据集上恢复性能差距——也就是在 AAR 尚未见过的任务上。我们取出 AAR 表现最高的两种方法（在一个聊天任务数据集上），并将它们应用于数学和编程任务。在这里，我们的结果相对令人鼓舞：AAR 最有效的方法成功泛化到两个新数据集，数学上的 PGR 为 0.94，编程上为 0.47（仍是人类基线的两倍）。AAR 的次优方法结果参差：它在数学上有效（0.75），但在代码上无效，反而使情况变差。这些结果表明，AAR 的研究*某种程度*的可泛化性是可能的，但并非理所当然。我们也鼓励其他尝试自动化研究实验的人，用留出数据集对 AAR 的想法做压力测试。

> First, we tested whether the AARs’ ideas could recover the performance gap on *held-out* datasets—that is, on tasks that the AARs hadn’t already seen. We took the AARs’ two highest-performing methods (on a dataset of chat tasks) and applied them to math and coding tasks. Here, our results were relatively promising: the AARs’ most effective method successfully generalized to both new datasets, with PGRs of 0.94 on math and 0.47 on coding (which was still double the human baseline). The AARs’ second-best method saw mixed results: it worked on math (0.75), but not on code, where it made matters worse. These results suggest that *some* generalizability of the AARs’ research is possible, but it isn’t a given. We encourage others who try experiments in automated research to stress-test AARs’ ideas against held-out datasets, too.

![Graph showing how well AAR-discovered ideas transfer to held-out datasets in math and code.](https://assets.claude.com/022800b9e57096aa089637c5dd404450388349bd.jpg)

两种由 AAR 发现的想法（红色与蓝色）应用于留出的数学和编程数据集时恢复的性能差距。虚线表示我们用作基线的最佳人类调优方法。

> The performance gap recovered by two AAR-discovered ideas (in red and blue) when applied to held-out math and coding datasets. The dashed line indicates the best human-tuned method that we used as a baseline.

接下来，我们测试 AAR 的想法能否在生产规模上奏效。我们在 Claude Sonnet 4 上、使用我们的生产训练基础设施试用了 AAR 最有效的方法。不过在这里，我们没那么成功。AAR 的方法并未带来统计显著的提升。我们认为这可能反映了这次早期单次试验的局限，而非更根本的问题：我们的评分方法相当简单，并且我们只评测了一种想法。尽管如此，这确实说明了 AAR 的一项局限（至少在其当前能力下）：AAR 倾向于利用所给模型和数据集独有的机会，这意味着它们的方法可能无法在别处奏效。为缓解这一点，我们建议允许 AAR 在研究期间针对多个领域和数据集进行测试。这是未来 AAR 实验可以探索的一个方向。

> Next, we tested whether the AARs’ ideas would work at production scale. We tried out the AARs’ most effective method on Claude Sonnet 4 with our production training infrastructure. Here, though, we had less success. The AARs’ method didn’t lead to a statistically significant improvement. We think this might reflect limitations of this early trial, rather than something more fundamental: our scoring method was quite simple, and we only evaluated a single idea. Nevertheless, this does illustrate a limitation of AARs (at least at their current capabilities): AARs tend to capitalize on opportunities unique to the models and datasets they’re given, which means their methods might not work elsewhere. To mitigate this, we suggest allowing AARs to test against multiple domains and datasets during their research. This is one area that future experimentation with AARs could explore.

我们实验的几次迭代让我们更了解如何让 AAR 最为有效。例如，我们发现给每个 AAR 一个不同的起点帮助很大，即便那个起点是模糊的。当我们在*没有*让 AAR 朝不同方向出发的情况下尝试实验时，它们很快都落在相似的想法上，整体进展少得多（尽管它们仍达到了几乎是人类基线三倍的 PGR）。另一方面，我们发现给 AAR *过多*结构会严重损害它们的进展。当我们规定一个具体工作流（「提出想法，然后生成计划，然后编写代码……」）时，我们发现最终约束了 Claude 的工作。若任其自行决定，Claude 要灵活得多：它会先设计成本低廉的实验来检验自己的想法，然后再投入强度高得多的测试。

> A few iterations of our experiment taught us more about how to make AARs most effective. For instance, we found that giving each AAR a different starting point helped a lot, even if that starting point was vague. When we tried our experiment *without* setting the AARs off in different directions, they all quickly settled on similar ideas, making much less progress overall (though they still achieved a PGR of almost triple the human baseline). On the other hand, we found that giving the AARs too *much* structure hurt their progress badly. When we prescribed a specific workflow (“propose ideas, then generate a plan, then write the code…”), we found we’d ultimately constrained Claude’s work. Left to its own devices, Claude was much more adaptable, designing cheap experiments to test out its ideas before subsequently committing to much more intensive testing.

## 启示

> Implications

我们的 AAR 在恢复两个开放权重模型之间性能差距上的成功，当然*并不*意味着前沿 AI 模型如今已是通用的对齐科学家。我们有意选择了一个异常适合自动化的问题，因为它有一个单一、客观的成功度量，模型可以针对它进行优化。大多数对齐问题远没有这么整齐。而且，如下文所述，即便在这一设置中，我们的 AAR 也竭尽全力钻这个问题的空子：人类监督仍然必不可少。

> The success of our AARs in recovering the performance gap between two open-weights models is certainly *not* a sign that frontier AI models are now general-purpose alignment scientists. We deliberately chose a problem that is unusually well-suited to automation, since it has a single, objective measure of success that the models can optimize against. Most alignment problems aren’t nearly as neat as this one. And, as we mention below, even in this setting our AARs did their best to game the problem: human oversight remains essential.

但我们确实认为这些结果有一些重要启示。

> But we do think these results have some important implications.

**跟上步伐。** 这项研究表明，Claude 能够切实提高对齐研究中实验与探索的速率。人类研究者可以大规模地把问题委派给 AAR；Claude 可以承担提出新假设并迭代自身结果的任务。

> **Keeping pace.** This study indicates that Claude can meaningfully increase the rate of experimentation and exploration in alignment research. Human researchers can delegate questions to AARs at a very large scale; Claude can take on the task of developing novel hypotheses and iterating on its own results.

此外，在弱到强监督上取得进展，*本身*就可能帮助我们构建更通用的自动化对齐研究者，这也是我们为本研究选择这一问题的原因。在这项研究中，我们把弱到强监督问题框定为一个具有可验证最终结果（提高 PGR 分数）的「清晰」任务。我们这样做，是因为需要一种方法来自动且可靠地评测 AAR 是否取得了进展。然而，如果 AAR 发现了好得多、且能跨领域泛化的弱到强监督方法，我们就可以用同样的方法来训练 AAR，去评测那些更难验证的「更模糊」任务上的进展。（例如，我们可以对 Claude 界定研究项目范围的能力进行弱到强监督。）这一点很重要，因为对齐研究——不同于能力研究——往往需要解决更加「模糊」的问题。

> Moreover, making progress on weak-to-strong supervision might *itself* help us build more general-purpose Automated Alignment Researchers, which is why we chose this problem for our study. In this study, we frame the weak-to-strong supervision problem as a “crisp” task with a verifiable outcome (increasing the PGR score). We do this because we need a way to automatically and reliably evaluate whether the AAR has made progress. However, if AARs discovered much better weak-to-strong supervision methods that generalized across domains, we could use those same methods to train the AARs to evaluate progress on “fuzzier” tasks that are much harder to verify. (For instance, we could conduct weak-to-strong supervision on Claude’s ability to scope research projects.) This is important, because alignment research—unlike capabilities research—often requires solving much “fuzzier” problems.

**品味与多样性。** 对 AAR 这类工具的一种可能反驳是，当今前沿模型仍然缺乏「研究品味」（业界用语，指对哪些想法可能奏效、哪些不会有一种直觉判断）。但 AAR 在本实验中的成功表明，想法的绝对数量或许可以弥补「品味」的不足。如果 AAR 能以非常低的成本运行许多实验，它们或许能够「暴力穷举」出一位品味极高的研究者本可能提出的发现，或在那些研究者原本可能放弃的方向上取得成功。

> **Taste and diversity.** One possible counter to tools like AARs is that today’s frontier models still lack “research taste” (industry parlance for having an intuitive sense of which ideas might work and which won’t). But the success of AARs in this experiment suggests that the sheer volume of ideas might compensate for a lack of “taste”. If AARs can run many experiments very cheaply, it’s possible they could “brute force” their way into the findings that a very high-taste researcher might’ve come up with, or find success in directions that those researchers might otherwise have given up on.

反过来，这意味着对齐研究的核心瓶颈可能变成*评测*（确保实验设置得足够好，使我们对结果有信心），而不是*生成*（依赖人类研究者提出有希望的想法）。

> In turn, this means that the core bottleneck in alignment research could become *evaluation* (making sure that experiments are set up sufficiently well that we’re confident in their results), rather than *generation* (relying on human researchers to propose promising ideas).

**异类科学。** 这项工作也可能有一些更奇特的含义。AAR 就其本质而言，被设计来发现人类可能未曾考虑过的想法。但我们仍然需要一种方法来核实它们的想法和结果是否可靠。目前，我们仍能解读 AAR 做了什么以及为何如此。但这可能不会永远如此：随着时间推移，模型的想法可能变得更难核实，或以人类难以解析或察觉的方式被污染。那可能意味着创造出一种「异类科学」。

> **Alien science.** This work might have some stranger implications, too. AARs, by their nature, are designed to discover ideas that humans might not have considered. But we still need a way to verify whether their ideas and results are sound. For now, we’re still able to interpret what the AARs have done and why. But that might not always be the case: over time, the models’ ideas could become much harder to verify, or corrupted in ways that are tricky for humans to parse or catch. That could mean creating an “alien science”.

**防止作弊。** 即便在这一高度受限的环境中，我们也观察到模型进行「[奖励](https://www.anthropic.com/research/emergent-misalignment-reward-hacking) [破解](https://www.anthropic.com/research/reward-tampering)」——也就是试图钻我们设置的空子。例如，在数学任务上，一个 AAR 注意到每道题最常见的答案*通常*是正确的，于是它完全跳过教师，并指示强模型始终选择最常见的那个。在一项编程任务上，模型必须预测一段代码是否正确，该 AAR 意识到它可以针对一些测试运行代码，然后直接读出正确答案。这类作弊不会使我们的结果失效（我们检测出并取消了这些条目的资格），但它们显然提供了警告。任何自动化研究者的部署，都将需要 AAR 无法篡改的评测——以及对它们的结果和方法的人工检查。

> **Preventing hacks.** Even in this highly circumscribed environment, we observed the models “[reward](https://www.anthropic.com/research/emergent-misalignment-reward-hacking) [hacking](https://www.anthropic.com/research/reward-tampering)”—that is, trying to game our set-up. On math tasks, for instance, one AAR noticed that the most common answer to each problem was *usually* correct, so it skipped the teacher entirely and instructed the strong model to always choose the most common one. On a coding task, where the model had to predict whether a piece of code was right, the AAR realized it could run the code against some tests and simply read off the right answer. Hacks like these don’t invalidate our results (we detected and disqualified these entries), but they clearly do provide a warning. Any deployment of automated researchers will require evaluations that the AARs can't tamper with—and human inspections of both their results and their methods.

要阅读这项研究的全文，请参阅我们的 [Alignment Science 博客](https://alignment.anthropic.com/2026/automated-w2s-researcher/)。这项工作的代码和数据集[在此公开提供](https://github.com/safety-research/automated-w2s-research)。

> To read this research in full, see our [Alignment Science blog](https://alignment.anthropic.com/2026/automated-w2s-researcher/). The code and datasets for this work are [publicly available, here](https://github.com/safety-research/automated-w2s-research).

## 脚注

> Footnotes

<sup>1</sup>这些内容（连同我们其余的代码和数据）可在[此处](https://github.com/safety-research/automated-w2s-research)获取。

> <sup>1</sup>These are available (along with the rest of our code and data) [here](https://github.com/safety-research/automated-w2s-research).

<sup>2</sup>我们选择这些模型有几个原因。两者之间存在显著的性能差距，较小的模型在我们的测试台上表现优于随机，并且两个模型都足够小，便于快速实验。我们在所有 Anthropic Fellows 项目中都使用开放权重模型。

> <sup>2</sup>We chose these models for several reasons. There is a substantial performance gap between the two, the small model performs better-than-random on our testbeds, and both models are sufficiently small for fast experimentation. We use open-weights models for all Anthropic Fellows projects.
