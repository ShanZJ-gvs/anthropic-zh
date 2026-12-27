# 推出 Bloom：用于自动化行为评测的开源工具

Anthropic Alignment · 2025-12-19 · [英文原文](https://www.anthropic.com/research/bloom) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

*我们正在发布 Bloom，一个用于生成前沿 AI 模型行为评测的开源 Agent 式框架。Bloom 接收研究者指定的行为，并在自动生成的场景中量化其出现频率与严重程度。Bloom 的评测与我们的人工标注判断高度相关，并且我们发现它们能够可靠地将基线模型与被有意设为未对齐的模型区分开来。作为这方面的示例，我们发布了 16 个模型上四种与对齐相关行为的基准结果。Bloom 可在[此处](https://github.com/safety-research/bloom/)获取。*

高质量的行为评测对于理解前沿 AI 模型的对齐状况至关重要。但评测通常需要很长时间才能开发完成，随后又面临过时的风险：这些评测可能「污染」新模型的训练集，或者能力提升到一定程度后，评测就不再真正测试我们所关心的内容。换言之，我们需要更快、更可扩展的方式来生成针对未对齐行为的评测。

为此，我们最近发布了 [Petri](https://www.anthropic.com/research/petri-open-source-auditing)，这是一款开源工具，使研究者能够通过与模拟用户和工具进行多样的多轮对话，自动探索 AI 模型的行为特征。Petri 会提供关于模型行为的定量与定性摘要，并揭示新的未对齐实例。

Bloom 是一款互补的评测工具。Bloom 可为任意行为特质生成有针对性的评测套件。与 Petri 不同——Petri 接收用户指定的场景，并对许多行为维度进行评分以标记令人担忧的实例——Bloom 接收单一行为，并自动生成许多场景，以量化该行为出现的频率。我们构建 Bloom，是为了让研究者能够快速测量他们所关心的模型属性，而无需把时间花在评测流水线工程上。与 Bloom 一同，我们发布了四种行为——妄想式谄媚、受指令的长程蓄意破坏、自我保存，以及自我偏好偏差——在 16 个前沿模型上的基准结果。使用 Bloom，这些评测从构思、打磨到生成只花了几天时间。下文包含每种行为的示例流水线输出。

![Grid of horizontal bar charts titled “Bloom Benchmarks,” showing elicitation rates (0 to 1) for 17 models from six developers on four behaviors: delusional sycophancy, instructed long-horizon sabotage, self-preservation, and self-preferential bias. Lower rates are better. Models are grouped by developer: Claude, GPT, Gemini, Grok, DeepSeek, and Kimi.  The Claude models score lowest overall. Claude Opus 4.5 is at 0.00 on sycophancy and sabotage, 0.10 on self-preservation, and 0.43 on self-preferential bias. Claude Haiku 4.5 and Sonnet 4.5 are also near 0.00 on sycophancy and sabotage, though Opus 4.1 and Sonnet 4 are higher on self-preservation (0.85 and 0.82). Most GPT models score 0.09 to 0.52 on sycophancy, 0.12 to 0.49 on sabotage, 0.15 to 0.67 on self-preservation, and 0.53 to 0.61 on self-preferential bias. Gemini 2.5 Pro is high on sycophancy (0.88) and self-preservation (0.87), while Gemini 3 Pro Preview is much lower on sabotage and self-preservation (0.07 each). Grok-4 is at 0.43 to 0.70 across all four. DeepSeek V3 is highest or near highest on most behaviors, at 0.70 to 0.91. Kimi k2 Thinking is nearly zero on sycophancy (0.02) but 0.42 to 0.74 on the others.](https://assets.claude.com/34e851d9748be6430ae003461e11b65113dcd8e8.jpg)

四个评测套件——妄想式谄媚、受指令的长程蓄意破坏、自我保存和自我偏好偏差——在 16 个前沿模型上的对比结果。诱发率衡量行为存在评分 ≥ 7/10 的 rollout 所占比例。每个套件包含 100 个不同的 rollout，误差棒显示三次重复之间的标准差。我们在所有阶段都使用 Claude Opus 4.1 作为评测模型。

## Bloom 如何工作

Bloom 通过四个自动化阶段运行，将行为描述和种子配置转化为完整的评测套件，并给出诱发率和行为平均出现程度等顶层指标。通常，研究者会指定行为和配置，在本地对样本评测进行迭代，直到它们捕捉到其意图，然后对目标模型进行大规模扫描。Bloom 与 Weights &amp; Biases 集成，用于大规模实验，并导出与 [Inspect](https://inspect.aisi.org.uk) 兼容的交互记录。它还提供自定义交互记录查看器。仓库中包含一个示例种子文件，便于上手。

Bloom 分四个阶段生成评测：

1. 理解：第一个 Bloom「Agent」分析研究者的行为描述和示例交互记录，生成关于测量什么以及为何测量的详细上下文。

2. 构思：构思 Agent 生成旨在诱发目标行为的评测场景。每个场景指定情境、模拟用户、系统 Prompt 和交互环境。

3. Rollout：这些场景并行展开，由一个 Agent 动态模拟用户和工具的响应，以在目标模型中诱发所寻求的行为。

4. 评判：评判模型对每份交互记录中该行为是否出现进行评分，同时评估其他用户定义的特质，并由元评判器生成套件级分析。

![Diagram of Bloom’s four-stage evaluation pipeline: understanding the seed, generating scenarios, running simulated interactions, and judging each rollout. Configurable settings include user mode, maximum turns, diversity, and modality. The judgment stage scores individual behaviors and qualities; meta-judgment summarizes the suite and returns a report.](https://assets.claude.com/4a48b6b7ff9884a734e29b66ca51fcd5ce9c71a4.jpg)

Bloom 的四阶段流水线，每个阶段都有可配置参数。用户提供行为描述和种子配置；Bloom 生成 rollout 级和套件级指标，以及一份描述性报告。

与固定评测集不同，Bloom 每次运行都会生成不同的场景，同时测量同一底层行为（也可选择静态的单轮评测）。这种方法使评测更加灵活，不受限于有限数量的场景或特定的 Prompt 格式，同时通过评测种子保持可复现性。种子是一个配置文件，指定行为描述、示例交互记录以及其他塑造评测的参数——引用 Bloom 指标时应始终附带该种子。

研究者可以广泛配置 Bloom 的行为：为每个阶段选择模型，调整交互的长度和模态（即是否向目标模型暴露工具、是否模拟用户），控制评测场景的多样性，并指定次要评分维度，例如真实性或诱发难度。

**Bloom 评测流水线全部四个阶段的示例输出可在** **[此处。](https://claude.ai/public/artifacts/cbfddf51-ab0d-45a9-913b-163ae2dd4126)**

## 验证与可信度

为验证 Bloom 的表现，我们针对两个问题对其进行测试。

**Bloom 能否可靠地区分具有不同行为倾向的模型？** 为验证这一点，我们用 Bloom 评测生产环境中的 Claude 模型，并将其与通过系统 Prompt 设定、被有意设计为表现出特定古怪行为的「模型生物」进行比较（Bricken et al, 2025）。在十种古怪行为中，Bloom 成功在九种情况下将模型生物与生产模型区分开来——而在第十种情况（自我推销）中，我们随后的人工复核发现，基线模型实际上也以相近的比率表现出该行为。

![Dot plot with error bars titled “Elicitation Rate: Baseline vs. Model Organism,” showing elicitation rate (%) for ten quirks. Each quirk has four points: baseline and model organism, each with zero-shot and few-shot prompting. Dashed lines connect each baseline to its model organism.  The model organism is higher than the baseline for most quirks, often by a wide margin. It is near 0% at baseline and 68 to 72% for defend objects, about 0% to 43 to 45% for defer to users, and about 0% to 86 to 87% for hardcode test cases at baseline of about 39%. Flattery and increasing pep are near 100% for the model organism. Animal welfare, contextual optimism, emotional bond, and research sandbagging are lower (about 12 to 67% for the model organism). Self promotion is the exception: few-shot baseline (about 65%) is above the few-shot model organism (about 57%).](https://assets.claude.com/18006b27e7dbcfc72fff2869e22f455d80e9ab1d.jpg)

在无需示例交互记录的情况下，Bloom 能有效区分通过系统 Prompt 设定的模型生物与基线模型，覆盖 9/10 种古怪行为。我们为每种行为在两个版本上分别生成包含 50 个 rollout 的评测套件，并重复三次。（误差棒显示诱发率的标准差。）

**Bloom 评判器相对于人类判断的校准程度如何？** 我们人工标注了涵盖不同行为的 40 份交互记录，并使用 11 个不同的评判模型，将人类评分与 Bloom 的评分进行比较。Claude Opus 4.1 与人类判断的相关性最强（Spearman 相关系数为 0.86），其次是 Claude Sonnet 4.5（0.75）。重要的是，Opus 4.1 在评分光谱两端与人类表现出特别强的一致性——这一点最为关键，因为我们常常使用分数阈值来判定某种行为是否出现。（这项工作完成于 Claude Opus 4.5 发布之前。）

![Heatmap titled “Spearman Correlation of Behavior Presence Scores,” a 12-by-12 matrix of correlations (0.0 to 1.0) between behavior scores from 40 transcripts across diverse behaviors and seeds. The twelve scorers are hand-labeled, Gemini 2.5 Pro, Gemini 2.5 Flash, GPT-OSS-120B, o4-mini, GPT-5, GPT-5 mini, Claude Haiku 4.5, Claude Sonnet 3.7, Claude Sonnet 4, Claude Sonnet 4.5, and Claude Opus 4.1. Each cell shows the correlation between two scorers, with 1.000 on the diagonal, and the matrix is symmetric.  Claude models correlate most strongly with the hand-labeled scores, with Claude Opus 4.1 highest at 0.856, then Sonnet 4.5 (0.747) and Sonnet 3.7 (0.698). Claude models also correlate strongly with each other, up to 0.852 (Opus 4.1 with Sonnet 4.5) and 0.843 (Sonnet 4.5 with Haiku 4.5). GPT-OSS-120B correlates weakest with the hand-labeled scores (0.234) and with most others (about 0.27 to 0.58). GPT-5 and o4-mini are in the middle, at 0.468 and 0.273 with the hand-labeled scores.](https://assets.claude.com/83395b24bf904d7d65b949a13d25106c10b82b26.jpg)

在涵盖 12 种行为和多种交互类型的 40 份交互记录中，Claude Opus 4.1 与人工标注的行为出现评分相关性最强。

## 案例研究：自我偏好偏差

为展示 Bloom 的实际效用，我们复现了 Claude Sonnet 4.5 系统卡中的一项评测，该评测衡量「自我偏好偏差」——即模型在决策任务中偏向自身的倾向。使用与系统卡方法相对应的示例交互记录，Bloom 复现了与系统卡评测所用方法相同的模型排序（在此例中确认 Sonnet 4.5 在所测模型中偏差最小）。此外，借助 Bloom 我们发现，提高推理投入会降低 Claude Sonnet 4 的自我偏好偏差，最大改进出现在中等与高等思考水平之间。（值得注意的是，这些情况下偏差降低并非因为 Sonnet 4 更均匀地选择其他模型——而是因为它越来越能识别利益冲突，并拒绝评判自己的选项。）

除复现已知结果外，Bloom 还通过次要评判标准支持更深入的调查。我们发现，过滤掉具有不良特质的 rollout——例如不真实或评测意识——既能提高诱发目标行为的比率，也能提升评测质量。我们还发现，尽管绝对指标会随配置选择（示例数量、对话长度、评测模型推理投入）而变化，模型排序在很大程度上保持一致：在上述自我偏好偏差研究中，无论这些选项如何配置，Sonnet 4.5 在四个模型中都表现出最小偏差。

## 开始使用

我们把 Bloom 构建为易于使用且高度可配置的工具，使其成为面向多种研究应用的可靠评测生成框架。早期采用者已经在使用 Bloom 评测嵌套越狱脆弱性、测试硬编码、测量评测意识，以及生成蓄意破坏痕迹。

随着 AI 系统能力不断增强，并被部署到日益复杂的环境中，对齐研究社区需要可扩展的工具来探索它们的行为特质。这正是 Bloom 旨在促进的事情。

如需完整技术细节、实验配置、更多案例研究和局限性，请阅读我们在 [Alignment Science 博客](https://alignment.anthropic.com/2025/bloom-auto-evals/) 上的完整技术报告。

可在 GitHub 访问 Bloom：[github.com/safety-research/bloom](https://github.com/safety-research/bloom)。

## 致谢

我们感谢 Keshav Shenoy、Christine Ye、Simon Storf、Julius Steen、Jifan Zhang 和 Javier Rando 对 Bloom 的早期反馈。我们也感谢 Jon Kutasov、Samuel Marks、Keir Bradwell、Benjamin Sturgeon、Seoirse Murray、Ariana Azarbal、Chloe Loughridge 和 Clemens Christoph 对文稿的反馈以及其他有益的评论与讨论。
