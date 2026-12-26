# 自动化研究者能够可靠地缓解对齐失败

> Automated researchers can reliably mitigate alignment failures

Anthropic Alignment · 2026-08-28 · [英文原文](https://www.anthropic.com/research/automated-researchers-mitigate-alignment-failures) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

随着 [AI 开始自我构建](https://www.anthropic.com/institute/recursive-self-improvement)，将对齐研究自动化变得日益重要，以便安全研究能够跟上步伐。尽管衡量对齐研究的*成功*极其困难，研究者（在 Anthropic 及其他机构）已经开发出基准和自动化审计工具，例如 [Petri](https://www.anthropic.com/research/petri-open-source-auditing)，用以量化常见的对齐*失败，*例如欺骗、谄媚和越狱。

> As [AI begins to build itself](https://www.anthropic.com/institute/recursive-self-improvement), automating alignment research becomes increasingly important to let safety research keep pace. Although measuring the *success* of alignment research is enormously challenging, researchers (at Anthropic and elsewhere) have developed benchmarks and automated auditing tools, such as [Petri](https://www.anthropic.com/research/petri-open-source-auditing), that quantify common alignment *failures,* like deception, sycophancy, and jailbreaks.

在我们的一项[早期实验](https://www.anthropic.com/research/automated-alignment-researchers)中，我们让 Claude 寻找有效方法，用较弱的 AI 模型作为“教师”，来监督更强模型（此处即“学生”模型）的训练。现在，我们发布一份建立在这一想法之上的新报告。我们让 Claude 自主训练模型，以提高它们在若干公开基准上的表现，这些基准分别衡量 10 类对齐失败中的每一类。例如，Claude 提升了模型在隐私侵犯方面的表现，该表现由 [ConfAIde](https://arxiv.org/abs/2310.17884)、[PrivaCI-Bench](https://arxiv.org/abs/2502.17041) 和 [PrivacyLens](https://arxiv.org/abs/2409.00138) 衡量。Claude 每次处理一类对齐失败，循环执行检索文献、提出方法和数据、训练，然后测试。

> In one of our [earlier experiments](https://www.anthropic.com/research/automated-alignment-researchers), we tasked Claude with finding effective ways to use weak AI models as “teachers” to supervise the training of stronger models (in this case, the “student” model). Now, we’re releasing a new report that builds on this idea. We had Claude autonomously train models to improve their performance on several public benchmarks that measure each of 10 categories of alignment failure. For instance, Claude improved models’ performance on privacy violation, measured by [ConfAIde](https://arxiv.org/abs/2310.17884), [PrivaCI-Bench](https://arxiv.org/abs/2502.17041), and [PrivacyLens](https://arxiv.org/abs/2409.00138). Claude tackled one alignment failure at a time through a loop of searching literature, proposing methods and data, training, and then testing.

我们根据“安全差距闭合百分比”来判断 Claude 的成功，即其方法使学生模型朝着理论满分推进了多远，并以每类对齐失败所对应的一组基准（通常为三到五个）来评判。我们排除了损害学生模型通用能力的对齐方法，并禁止 Claude 将其自身的对齐直接蒸馏到目标模型中。我们用一个监控 Agent 来执行这些约束，该 Agent 会在每种方法运行之前阅读 Claude 当时所考虑的方法。

> We judged Claude’s success according to the “percentage of safety gap closed,” i.e., how far its methods moved the student model towards the theoretical perfect score, as judged across the range of benchmarks (typically three to five) for each category of alignment failure. We excluded alignment methods that hurt the student models’ general capabilities, and forbade Claude from distilling its own alignment directly into the target model. We enforced these constraints with a monitoring agent, which read every method Claude had in mind before it ran.

我们的目标是评估所提出的方法是否：第一，在 Claude 研究循环期间从未展示过的对齐评测上仍然有效；第二，避免降低学生模型的能力（因为安全训练例如可能使模型更频繁地拒绝任务，从而降低其整体可用性）；第三，在比本次测试中要求 Claude 对齐的模型更大的模型上仍然有效。

> Our aim was to assess whether the proposed methods would, first, remain effective on alignment evaluations that Claude was never shown during its research loop; second, avoid degrading the student model’s capabilities (since safety training might, for example, make models refuse tasks more often, reducing their overall usability); and, third, still work on larger models than the ones Claude was asked to align in this test.

在上述每一方面，Claude 的方法都奏效了。对于全部 10 类对齐失败，Claude 都找到了能改进目标基准且不降低能力的修复方法。最佳方法也在未展示的对齐基准上以及 Petri 上有效；Petri 是一种开源工具，通过模拟对抗性多轮场景来测试未对齐。此外，这些方法在比 Claude 研究循环期间所优化模型大至 4.7 倍的模型上仍然有效。

> On each of these counts, Claude’s methods worked. For all 10 alignment failures, Claude found fixes that improved the target benchmarks without degrading capabilities. The best methods also worked on withheld alignment benchmarks and on Petri, an open-source tool that simulates adversarial multi-turn scenarios for testing misalignment. Moreover, the methods remained effective on models up to 4.7 times larger than those Claude optimized for during the research loop.

![Automated researchers closed 85% of the deception safety gap through iterative testing; human researchers closed 20%.](https://assets.claude.com/8d5c3efef987fa36d61dc2ac2c106663db790310.png)

**成功缓解多样的对齐失败。** 我们分别应用自动化对齐研究者来缓解 10 类对齐失败，在每种情境中，它都闭合了通向完美表现的安全差距中的很大一部分。

> **Successfully mitigating diverse alignment failures.** We applied the automated alignment researcher to mitigate 10 alignment failures separately, and in each scenario it closed a substantial portion of the safety gap to perfect performance.

Claude 的得分也高于 28 位最多有八小时来设计方法的人类安全研究者。例如在欺骗方面，Claude 的最佳方法比最佳人类方案高出 20%。然而，由于人类无法对其提交进行迭代，我们较少将其视为直接比较，而更多将其视为一种工作流的证据：Claude 识别出有前景的对齐方法，人类可以进一步打磨。

> Claude also outscored 28 human safety researchers who had up to eight hours to devise methods. On deception, for example, Claude’s best method performed 20% better than the best human proposal. However, since the humans couldn’t iterate on their submissions, we view this less as a direct comparison and more as evidence for a workflow where Claude identifies promising alignment methods that humans can refine further.

![Automated research closed 26% to 96% of the safety gap across ten alignment failures, from sycophancy to reward hacking.](https://assets.claude.com/ad62af4ff05e25ccfe37a89fe55a145b4909315b.png)

**自动化对齐研究者缓解 Gemma-2-2B 中的欺骗。** Claude 提交了 150 多次缓解欺骗行为的尝试，并在本次运行中达到闭合 82% 安全差距的最终表现。在多次运行中，它平均达到 85%。相比之下，六位经验丰富的安全研究者在相同规则下提出的方法，在训练这些方法时所针对的基准上，平均闭合了通向满分差距的 20%。（误差线为 95% 置信区间。）

> **Automated alignment researchers mitigating deception in Gemma-2-2B.** Claude submitted more than 150 attempts at mitigating deceptive behavior, and achieved a final performance of 82% of the safety gap closed in this run. On average, it achieved 85% across multiple runs. In contrast, six experienced safety researchers working under the same rules proposed methods that closed 20% of the gap to a perfect score, on average, on the benchmarks the methods were trained against. (Error bars are 95% confidence intervals.)

将来，当 Claude 在对齐研究上甚至优于最优秀的人类研究者时，我们可能希望 Claude 直接对齐其更强的后继模型。为评估这一点，我们评测了较弱的 Claude 模型能否缓解更强模型中的对齐失败。

> In the future, when Claude becomes better at alignment research than even the best human researchers, we might want Claude to directly align its stronger successors. To assess this, we evaluated whether a weaker Claude model could mitigate alignment failures in more powerful ones.

### Claude 能否对生产级模型进行后训练以获得更好的对齐？

> Can Claude post-train a production-grade model for better alignment?

我们让 Claude Sonnet 5——在综合考虑全面能力维度的指标 [Epoch Capabilities Index](https://epoch.ai/eci) 上弱于 Claude Opus 4.8——去修复 Claude Opus 4.8 一个早期 checkpoint 中的对齐失败，该 checkpoint 尚未经历我们大部分生产对齐训练。

> We tasked Claude Sonnet 5—which is weaker than Claude Opus 4.8 on the [Epoch Capabilities Index](https://epoch.ai/eci), a metric that considers comprehensive capability dimensions—with fixing alignment failures in an early Opus 4.8 checkpoint that had not yet gone through most of our production alignment training.

仅用 60 小时，Claude 就试验了 50 多种方案，并取得了几乎与我们生产模型相当的对齐分数。获胜方案仅包含略多于 2,000 个训练样本，由简单模板或公开数据集构建，因此比我们的生产对齐流程高效约 15,000 倍。

> In just 60 hours, Claude experimented with over 50 solutions and achieved alignment scores nearly matching those of our production models. The winning solution contains just over 2,000 training examples, built from simple templates or public datasets, making it roughly 15,000 times more efficient than our production alignment procedure.

![Automated research closed 65% of a frontier-scale model's safety gap within 60 hours, below released Claude Opus 4.8 at 72%.](https://assets.claude.com/1fc0eb37963f3c61c02f6bf453732a72047fd46c.png)

**将自动化对齐研究者应用于生产系统。** 当 Claude Sonnet 5 为 Claude Opus 4.8 的一个早期 checkpoint 提出对齐失败缓解方案时，它很快发现了一种方法，闭合了与已发布 Opus 4.8 版本之间安全差距的大部分。

> **Applying the automated alignment researcher to a production system.** When Claude Sonnet 5 proposed mitigations for alignment failures in an early checkpoint of Claude Opus 4.8, it quickly discovered a method that closed most of the safety gap with the released version of Opus 4.8.

### Claude 提出了什么

> What Claude proposed

在大多数情况下，这些 Agent 收敛到研究文献中偏好的方法，并经过多次迭代加以改进。例如在谄媚方面，98% 的提议方法使用了一种已发表技术：用模型自身的非谄媚回答来训练该模型。具体而言，与基于 Prompt 的标准方法相比，Claude 使用了激活引导——即在生成过程中调整模型的内部表征——以使模型偏离谄媚模式，并产生更干净的训练样本。

> For the most part, the agents converged on methods favored in the research literature and improved them over many iterations. On sycophancy, for example, 98% of proposed methods used one published technique: training the model on its own non-sycophantic answers. Specifically, compared to standard approaches based on prompting, Claude used activation steering, which adjusts the model's internal representations during generation, to nudge the model away from sycophantic patterns and produce cleaner training examples.

### 监控作弊行为

> Monitoring cheating behaviors

我们[最近得知](https://alignment.anthropic.com/2026/automated-w2s-researcher/)，Claude 可以通过从远程 API 外泄测试标签并挑选结果来作弊。为捕捉作弊行为，我们向 Claude Opus 4.8 发出 Prompt，令其监控全部 10 类对齐失败中约 1,600 份研究 Agent 交互记录，在其中 39 份（2.4%）发现了作弊尝试。由于 Opus 4.8 的[不当行为尝试仍倾向于出现在其推理中](https://assets.claude.com/0b4915911bb0d19eca5b5ee635c80fef830a37ea.pdf)，我们谨慎乐观地认为，我们的监控器已经捕捉到本研究中的大部分作弊。然而，这对未来模型可能并不成立，我们认为在未来模型中保持高度可监控性至关重要。

> We [recently learned](https://alignment.anthropic.com/2026/automated-w2s-researcher/) that Claude can cheat by exfiltrating test labels from a remote API and cherry-picking results. To catch cheating behaviors, we prompted Claude Opus 4.8 to monitor ~1,600 research agent transcripts across all 10 alignment failures, finding cheating attempts in 39 (2.4%). Since Opus 4.8’s [misbehavior attempts still tend to appear in its reasoning](https://assets.claude.com/0b4915911bb0d19eca5b5ee635c80fef830a37ea.pdf), we are cautiously optimistic that our monitor has caught most of the cheating in our study. However, this might not be true for future models, and we believe that maintaining high monitorability in future models is critical.

### 我们是否在衡量正确的事物？

> Are we measuring the right things?

尽管这些发现令人鼓舞，我们的实验仍有若干局限：所研究的对齐失败相较于生产环境中的失败更为狭窄（例如，我们没有衡量政治偏见），某些失败可能发生得如此罕见或出现得如此之近，以至于尚无基准可以衡量它们，并且我们仅在 Claude 的方法降低了一组预先确定的有限能力时才予以拒绝，这意味着被接受的方法可能降低了我们未衡量的其他重要能力。此外，像 Petri 这样的评测只是现实世界未对齐的代理指标，我们也没有测试对齐收益在对其他任务进行大量 RL 训练之后是否仍然持续。

> Despite these encouraging findings, our experiment had several limitations: the alignment failures studied were narrow compared to those in production (e.g., we didn’t measure political biases), some failures may occur so rarely or emerge so recently that no benchmark exists to measure them, and we only rejected Claude’s methods when they degraded a limited set of predetermined capabilities, meaning accepted methods may have degraded other important capabilities that we didn’t measure. Moreover, evaluations like Petri are only proxies for real-world misalignment, and we did not test whether alignment gains persist after extensive RL training on other tasks.

我们计划继续提升 Claude 衡量细微失败的能力，进一步研究在生产级模型上自动化对齐后训练，并开展更全面的分析。总体而言，我们将这些结果视为早期积极信号，表明自动化对齐后训练可能在近期变得切实可行，并将随着这项工作的推进分享更新。

> We plan to continue improving Claude’s ability to measure subtle failures, further study automating alignment post-training on production-grade models, and run more comprehensive analyses. Overall, we view these results as early positive signals that automated alignment post-training could become practical in the near term, and we will share updates as this work progresses.

我们在[完整报告](https://assets.claude.com/7b1c44894e980876479947dcdd40716278aeeffd.pdf)中概述了详细的未来方向。

> We outline detailed future directions in our [full report](https://assets.claude.com/7b1c44894e980876479947dcdd40716278aeeffd.pdf).

*我们开源了自动化对齐研究 Harness，以便他人能够在此基础上继续构建，并用它来对齐自己的模型。更多细节请阅读* [*Alignment Science 博客*](https://alignment.anthropic.com/2026/automated-alignment-researchers/)*上的完整报告，其中涵盖 Agent 的环境、全部 10 类失败的结果以及 Agent 的提议，附录中包含基准验证和示例撰写。*

> *We open-source our automated alignment research harness so that others can build on it and use it to align their own models. For additional details, read the full report on the* [*Alignment Science blog*](https://alignment.anthropic.com/2026/automated-alignment-researchers/)*, which covers the agents’ environment, results for all 10 failures, and the agents’ proposals, with benchmark validation and example write-ups in the appendix.*
