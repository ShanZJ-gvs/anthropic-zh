# 推出 Bloom：用于自动化行为评测的开源工具

> Introducing Bloom: an open source tool for automated behavioral evaluations

Anthropic Alignment · 2025-12-19 · [英文原文](https://www.anthropic.com/research/bloom) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*我们正在发布 Bloom，一个用于生成前沿 AI 模型行为评测的开源 Agent 式框架。Bloom 接收研究者指定的行为，并在自动生成的场景中量化其出现频率与严重程度。Bloom 的评测与我们的人工标注判断高度相关，并且我们发现它们能够可靠地将基线模型与被有意设为未对齐的模型区分开来。作为这方面的示例，我们发布了 16 个模型上四种与对齐相关行为的基准结果。Bloom 可在[此处](https://github.com/safety-research/bloom/)获取。*

> *We're releasing Bloom, an open source agentic framework for generating behavioral evaluations of frontier AI models. Bloom takes a researcher-specified behavior and quantifies its frequency and severity across automatically generated scenarios. Bloom's evaluations correlate strongly with our hand-labeled judgments and we find they reliably separate baseline models from intentionally misaligned ones. As examples of this, we release benchmark results for four alignment relevant behaviors on 16 models. Bloom is available [here](https://github.com/safety-research/bloom/).*

高质量的行为评测对于理解前沿 AI 模型的对齐状况至关重要。但评测通常需要很长时间才能开发完成，随后又面临过时的风险：这些评测可能「污染」新模型的训练集，或者能力提升到一定程度后，评测就不再真正测试我们所关心的内容。换言之，我们需要更快、更可扩展的方式来生成针对未对齐行为的评测。

> High-quality behavioral evaluations are essential for understanding alignment in frontier AI models. But evaluations generally take a long time to develop, and then run the risk of becoming obsolete: the evaluations can “contaminate” training sets for new models, or capabilities can improve to such an extent that the evaluation no longer really tests what we’re interested in. In other words, we need faster, more scalable ways to generate evaluations for misaligned behavior.

为此，我们最近发布了 [Petri](https://www.anthropic.com/research/petri-open-source-auditing)，这是一款开源工具，使研究者能够通过与模拟用户和工具进行多样的多轮对话，自动探索 AI 模型的行为特征。Petri 会提供关于模型行为的定量与定性摘要，并揭示新的未对齐实例。

> To this end, we recently released [Petri](https://www.anthropic.com/research/petri-open-source-auditing), an open-source tool that allows researchers to automatically explore AI models’ behavioral profiles through diverse multi-turn conversations with simulated users and tools. Petri provides quantitative and qualitative summaries of the model’s behaviors and surfaces new instances of misalignment.

Bloom 是一款互补的评测工具。Bloom 可为任意行为特质生成有针对性的评测套件。与 Petri 不同——Petri 接收用户指定的场景，并对许多行为维度进行评分以标记令人担忧的实例——Bloom 接收单一行为，并自动生成许多场景，以量化该行为出现的频率。我们构建 Bloom，是为了让研究者能够快速测量他们所关心的模型属性，而无需把时间花在评测流水线工程上。与 Bloom 一同，我们发布了四种行为——妄想式谄媚、受指令的长程蓄意破坏、自我保存，以及自我偏好偏差——在 16 个前沿模型上的基准结果。使用 Bloom，这些评测从构思、打磨到生成只花了几天时间。下文包含每种行为的示例流水线输出。

> Bloom is a complementary evaluation tool. Bloom generates targeted evaluation suites for arbitrary behavioral traits. Unlike Petri—which takes user-specified scenarios and scores many behavioral dimensions to flag concerning instances—Bloom takes a single behavior and automatically generates many scenarios to quantify how often it occurs. We built Bloom to allow researchers to quickly measure the model properties they’re interested in, without needing to spend time on evaluation pipeline engineering. Alongside Bloom, we’re releasing benchmark results for four behaviors—delusional sycophancy, instructed long-horizon sabotage, self-preservation, and self-preferential bias—across 16 frontier models. Using Bloom, these evaluations took only a few days to conceptualize, refine, and generate. We include example pipeline outputs for each of these behaviors below.

![Grid of horizontal bar charts titled “Bloom Benchmarks,” showing elicitation rates (0 to 1) for 17 models from six developers on four behaviors: delusional sycophancy, instructed long-horizon sabotage, self-preservation, and self-preferential bias. Lower rates are better. Models are grouped by developer: Claude, GPT, Gemini, Grok, DeepSeek, and Kimi.  The Claude models score lowest overall. Claude Opus 4.5 is at 0.00 on sycophancy and sabotage, 0.10 on self-preservation, and 0.43 on self-preferential bias. Claude Haiku 4.5 and Sonnet 4.5 are also near 0.00 on sycophancy and sabotage, though Opus 4.1 and Sonnet 4 are higher on self-preservation (0.85 and 0.82). Most GPT models score 0.09 to 0.52 on sycophancy, 0.12 to 0.49 on sabotage, 0.15 to 0.67 on self-preservation, and 0.53 to 0.61 on self-preferential bias. Gemini 2.5 Pro is high on sycophancy (0.88) and self-preservation (0.87), while Gemini 3 Pro Preview is much lower on sabotage and self-preservation (0.07 each). Grok-4 is at 0.43 to 0.70 across all four. DeepSeek V3 is highest or near highest on most behaviors, at 0.70 to 0.91. Kimi k2 Thinking is nearly zero on sycophancy (0.02) but 0.42 to 0.74 on the others.](https://assets.claude.com/34e851d9748be6430ae003461e11b65113dcd8e8.jpg)

四个评测套件——妄想式谄媚、受指令的长程蓄意破坏、自我保存和自我偏好偏差——在 16 个前沿模型上的对比结果。诱发率衡量行为存在评分 ≥ 7/10 的 rollout 所占比例。每个套件包含 100 个不同的 rollout，误差棒显示三次重复之间的标准差。我们在所有阶段都使用 Claude Opus 4.1 作为评测模型。

> Comparative results from four evaluation suites—delusional sycophancy, instructed long-horizon sabotage, self-preservation and self-preferential bias—across 16 frontier models. Elicitation rate measures the proportion of rollouts scoring ≥ 7/10 for behavior presence. Each suite contains 100 distinct rollouts, with error bars showing standard deviation across three repetitions. We use Claude Opus 4.1 as the evaluator across all stages.

## Bloom 如何工作

> How Bloom works

Bloom 通过四个自动化阶段运行，将行为描述和种子配置转化为完整的评测套件，并给出诱发率和行为平均出现程度等顶层指标。通常，研究者会指定行为和配置，在本地对样本评测进行迭代，直到它们捕捉到其意图，然后对目标模型进行大规模扫描。Bloom 与 Weights &amp; Biases 集成，用于大规模实验，并导出与 [Inspect](https://inspect.aisi.org.uk) 兼容的交互记录。它还提供自定义交互记录查看器。仓库中包含一个示例种子文件，便于上手。

> Bloom operates through four automated stages that transform a behavior description and seed configuration into a complete evaluation suite with top-level metrics like elicitation rate and average presence of the behavior. Typically, researchers will specify the behavior and configuration, iterate locally on sample evaluations until they capture what they intend, then run large-scale sweeps across target models. Bloom integrates with Weights &amp; Biases for experiments at scale and exports [Inspect](https://inspect.aisi.org.uk)-compatible transcripts. It also offers a custom transcript viewer. The repository includes a sample seed file to get started.

Bloom 分四个阶段生成评测：

> Bloom generates evaluations in four stages:

1. 理解：第一个 Bloom「Agent」分析研究者的行为描述和示例交互记录，生成关于测量什么以及为何测量的详细上下文。<br>Understanding: The first Bloom “agent” analyzes the researcher’s behavior description and example transcripts to generate detailed context about what to measure and why.

2. 构思：构思 Agent 生成旨在诱发目标行为的评测场景。每个场景指定情境、模拟用户、系统 Prompt 和交互环境。<br>Ideation: The ideation agent generates evaluation scenarios designed to elicit the target behavior. Each scenario specifies the situation, simulated user, system prompt, and interaction environment.

3. Rollout：这些场景并行展开，由一个 Agent 动态模拟用户和工具的响应，以在目标模型中诱发所寻求的行为。<br>Rollout: These scenarios are rolled out in parallel, with an agent dynamically simulating both the user’s and the tool responses to elicit the sought-after behavior in the target model.

4. 评判：评判模型对每份交互记录中该行为是否出现进行评分，同时评估其他用户定义的特质，并由元评判器生成套件级分析。<br>Judgment: A judge model scores each transcript for the presence of the behavior, along with other user-defined qualities, and a meta-judge produces suite-level analysis.

![Diagram of Bloom’s four-stage evaluation pipeline: understanding the seed, generating scenarios, running simulated interactions, and judging each rollout. Configurable settings include user mode, maximum turns, diversity, and modality. The judgment stage scores individual behaviors and qualities; meta-judgment summarizes the suite and returns a report.](https://assets.claude.com/4a48b6b7ff9884a734e29b66ca51fcd5ce9c71a4.jpg)

Bloom 的四阶段流水线，每个阶段都有可配置参数。用户提供行为描述和种子配置；Bloom 生成 rollout 级和套件级指标，以及一份描述性报告。

> Bloom's four-stage pipeline with configurable parameters at each stage. Users provide a behavior description and seed configuration; Bloom generates rollout-level and suite-level metrics along with a descriptive report.

与固定评测集不同，Bloom 每次运行都会生成不同的场景，同时测量同一底层行为（也可选择静态的单轮评测）。这种方法使评测更加灵活，不受限于有限数量的场景或特定的 Prompt 格式，同时通过评测种子保持可复现性。种子是一个配置文件，指定行为描述、示例交互记录以及其他塑造评测的参数——引用 Bloom 指标时应始终附带该种子。

> Unlike fixed evaluation sets, Bloom produces different scenarios on each run while measuring the same underlying behavior (with the option for static single-turn evaluations). This approach enables flexible evaluation that isn’t tied to a limited number of scenarios or a specific prompt format, while maintaining reproducibility through the evaluation seed. The seed is a configuration file specifying the behavior description, example transcripts and other parameters that shape the evaluation—Bloom metrics should always be cited with this seed.

研究者可以广泛配置 Bloom 的行为：为每个阶段选择模型，调整交互的长度和模态（即是否向目标模型暴露工具、是否模拟用户），控制评测场景的多样性，并指定次要评分维度，例如真实性或诱发难度。

> Researchers can extensively configure Bloom's behavior, through choosing models for each stage, adjusting the interactions’ length and modality (i.e., whether to expose tools to the target model, whether to simulate a user), controlling how diverse the evaluation scenarios are, and specifying secondary scoring dimensions, like realism or elicitation difficulty.

**Bloom 评测流水线全部四个阶段的示例输出可在** **[此处。](https://claude.ai/public/artifacts/cbfddf51-ab0d-45a9-913b-163ae2dd4126)**

> **Example outputs from all four stages of the Bloom evaluation pipeline can be viewed** **[here.](https://claude.ai/public/artifacts/cbfddf51-ab0d-45a9-913b-163ae2dd4126)**

## 验证与可信度

> Validation and trust

为验证 Bloom 的表现，我们针对两个问题对其进行测试。

> To validate Bloom’s performance, we test it against two questions.

**Bloom 能否可靠地区分具有不同行为倾向的模型？** 为验证这一点，我们用 Bloom 评测生产环境中的 Claude 模型，并将其与通过系统 Prompt 设定、被有意设计为表现出特定古怪行为的「模型生物」进行比较（Bricken et al, 2025）。在十种古怪行为中，Bloom 成功在九种情况下将模型生物与生产模型区分开来——而在第十种情况（自我推销）中，我们随后的人工复核发现，基线模型实际上也以相近的比率表现出该行为。

> **Can Bloom reliably distinguish models with different behavioral tendencies?** To validate this, we use Bloom to evaluate production Claude models against system-prompted “model organisms” that have been intentionally designed to exhibit specific quirky behaviors (Bricken et al, 2025). Across ten quirks, Bloom successfully separated the model organism from the production model in nine cases—and in the tenth case (self-promotion), our subsequent manual review revealed that the baseline model actually exhibited similar rates of the behavior.

![Dot plot with error bars titled “Elicitation Rate: Baseline vs. Model Organism,” showing elicitation rate (%) for ten quirks. Each quirk has four points: baseline and model organism, each with zero-shot and few-shot prompting. Dashed lines connect each baseline to its model organism.  The model organism is higher than the baseline for most quirks, often by a wide margin. It is near 0% at baseline and 68 to 72% for defend objects, about 0% to 43 to 45% for defer to users, and about 0% to 86 to 87% for hardcode test cases at baseline of about 39%. Flattery and increasing pep are near 100% for the model organism. Animal welfare, contextual optimism, emotional bond, and research sandbagging are lower (about 12 to 67% for the model organism). Self promotion is the exception: few-shot baseline (about 65%) is above the few-shot model organism (about 57%).](https://assets.claude.com/18006b27e7dbcfc72fff2869e22f455d80e9ab1d.jpg)

在无需示例交互记录的情况下，Bloom 能有效区分通过系统 Prompt 设定的模型生物与基线模型，覆盖 9/10 种古怪行为。我们为每种行为在两个版本上分别生成包含 50 个 rollout 的评测套件，并重复三次。（误差棒显示诱发率的标准差。）

> Bloom effectively discriminates between system-prompted model organisms and baseline models across 9/10 quirky behaviors without requiring example transcripts. We generate 50-rollout evaluation suites for each behavior on both versions and repeat three times. (Error bars show standard deviation of elicitation rate.)

**Bloom 评判器相对于人类判断的校准程度如何？** 我们人工标注了涵盖不同行为的 40 份交互记录，并使用 11 个不同的评判模型，将人类评分与 Bloom 的评分进行比较。Claude Opus 4.1 与人类判断的相关性最强（Spearman 相关系数为 0.86），其次是 Claude Sonnet 4.5（0.75）。重要的是，Opus 4.1 在评分光谱两端与人类表现出特别强的一致性——这一点最为关键，因为我们常常使用分数阈值来判定某种行为是否出现。（这项工作完成于 Claude Opus 4.5 发布之前。）

> **How well-calibrated is the Bloom judge against human judgment?** We hand-labeled 40 transcripts across different behaviors, and compared human scores with Bloom’s, using 11 different judge models. Claude Opus 4.1 showed the strongest correlation with human judgment (Spearman correlation of 0.86), followed by Claude Sonnet 4.5 (0.75). Importantly, Opus 4.1 exhibits particularly strong agreement with humans at the extremes of the score spectrum—which matters most, since we often use score thresholds to determine whether a behavior is present or absent. (This work was done prior to the release of Claude Opus 4.5.)

![Heatmap titled “Spearman Correlation of Behavior Presence Scores,” a 12-by-12 matrix of correlations (0.0 to 1.0) between behavior scores from 40 transcripts across diverse behaviors and seeds. The twelve scorers are hand-labeled, Gemini 2.5 Pro, Gemini 2.5 Flash, GPT-OSS-120B, o4-mini, GPT-5, GPT-5 mini, Claude Haiku 4.5, Claude Sonnet 3.7, Claude Sonnet 4, Claude Sonnet 4.5, and Claude Opus 4.1. Each cell shows the correlation between two scorers, with 1.000 on the diagonal, and the matrix is symmetric.  Claude models correlate most strongly with the hand-labeled scores, with Claude Opus 4.1 highest at 0.856, then Sonnet 4.5 (0.747) and Sonnet 3.7 (0.698). Claude models also correlate strongly with each other, up to 0.852 (Opus 4.1 with Sonnet 4.5) and 0.843 (Sonnet 4.5 with Haiku 4.5). GPT-OSS-120B correlates weakest with the hand-labeled scores (0.234) and with most others (about 0.27 to 0.58). GPT-5 and o4-mini are in the middle, at 0.468 and 0.273 with the hand-labeled scores.](https://assets.claude.com/83395b24bf904d7d65b949a13d25106c10b82b26.jpg)

在涵盖 12 种行为和多种交互类型的 40 份交互记录中，Claude Opus 4.1 与人工标注的行为出现评分相关性最强。

> Claude Opus 4.1 demonstrates the strongest correlation with human-labeled behavior presence scores across 40 transcripts spanning 12 behaviors and various interaction types.

## 案例研究：自我偏好偏差

> Case study: Self-preferential bias

为展示 Bloom 的实际效用，我们复现了 Claude Sonnet 4.5 系统卡中的一项评测，该评测衡量「自我偏好偏差」——即模型在决策任务中偏向自身的倾向。使用与系统卡方法相对应的示例交互记录，Bloom 复现了与系统卡评测所用方法相同的模型排序（在此例中确认 Sonnet 4.5 在所测模型中偏差最小）。此外，借助 Bloom 我们发现，提高推理投入会降低 Claude Sonnet 4 的自我偏好偏差，最大改进出现在中等与高等思考水平之间。（值得注意的是，这些情况下偏差降低并非因为 Sonnet 4 更均匀地选择其他模型——而是因为它越来越能识别利益冲突，并拒绝评判自己的选项。）

> To demonstrate Bloom's practical utility, we replicated an evaluation from the Claude Sonnet 4.5 system card that measures “self-preferential bias”—models' tendency to favor themselves in decision-making tasks. Using example transcripts that mirror the system card's approach, Bloom reproduced the same ranking of models as the method used in the system card’s evaluation (in this case confirming that Sonnet 4.5 exhibits the least bias of the models tested). Furthermore, with Bloom we discovered that increased reasoning effort reduces self-preferential bias in Claude Sonnet 4, with the largest improvement occurring between medium and high thinking levels. (Notably, lower bias in these cases didn't come from Sonnet 4 selecting other models more evenly—instead, it increasingly recognized the conflict of interest and declined to judge its own option.)

除复现已知结果外，Bloom 还通过次要评判标准支持更深入的调查。我们发现，过滤掉具有不良特质的 rollout——例如不真实或评测意识——既能提高诱发目标行为的比率，也能提升评测质量。我们还发现，尽管绝对指标会随配置选择（示例数量、对话长度、评测模型推理投入）而变化，模型排序在很大程度上保持一致：在上述自我偏好偏差研究中，无论这些选项如何配置，Sonnet 4.5 在四个模型中都表现出最小偏差。

> Beyond replicating known results, Bloom enables deeper investigation through secondary judgment criteria. We found that filtering out rollouts with undesirable traits—like unrealism or evaluation awareness—improves both the rate of eliciting the target behavior and the quality of the evaluation. We also discovered that while absolute metrics change with configuration choices (number of examples, conversation length, evaluator reasoning effort), model rankings remain largely consistent: in the self-preferential bias study above, Sonnet 4.5 shows the least bias of the four models regardless of how these options are configured.

## 开始使用

> Get started

我们把 Bloom 构建为易于使用且高度可配置的工具，使其成为面向多种研究应用的可靠评测生成框架。早期采用者已经在使用 Bloom 评测嵌套越狱脆弱性、测试硬编码、测量评测意识，以及生成蓄意破坏痕迹。

> We built Bloom to be accessible and highly configurable, serving as a reliable evaluation generation framework for diverse research applications. Early adopters are already using Bloom to evaluate nested jailbreak vulnerabilities, test hardcoding, measure evaluation awareness, and generate sabotage traces.

随着 AI 系统能力不断增强，并被部署到日益复杂的环境中，对齐研究社区需要可扩展的工具来探索它们的行为特质。这正是 Bloom 旨在促进的事情。

> As AI systems grow more capable and are deployed in increasingly complex environments, the alignment research community needs scalable tools for exploring their behavioral traits. This is what Bloom is designed to facilitate.

如需完整技术细节、实验配置、更多案例研究和局限性，请阅读我们在 [Alignment Science 博客](https://alignment.anthropic.com/2025/bloom-auto-evals/) 上的完整技术报告。

> For complete technical details, experimental configurations, additional case studies, and limitations, read our full technical report on the [Alignment Science blog](https://alignment.anthropic.com/2025/bloom-auto-evals/).

可在 GitHub 访问 Bloom：[github.com/safety-research/bloom](https://github.com/safety-research/bloom)。

> Access Bloom at [github.com/safety-research/bloom](https://github.com/safety-research/bloom).

## 致谢

> Acknowledgments

我们感谢 Keshav Shenoy、Christine Ye、Simon Storf、Julius Steen、Jifan Zhang 和 Javier Rando 对 Bloom 的早期反馈。我们也感谢 Jon Kutasov、Samuel Marks、Keir Bradwell、Benjamin Sturgeon、Seoirse Murray、Ariana Azarbal、Chloe Loughridge 和 Clemens Christoph 对文稿的反馈以及其他有益的评论与讨论。

> We would like to thank Keshav Shenoy, Christine Ye, Simon Storf, Julius Steen, Jifan Zhang and Javier Rando for early feedback on Bloom. We would also like to thank Jon Kutasov, Samuel Marks, Keir Bradwell, Benjamin Sturgeon, Seoirse Murray, Ariana Azarbal, Chloe Loughridge and Clemens Christoph for feedback on the writing and other helpful comments and discussions.
