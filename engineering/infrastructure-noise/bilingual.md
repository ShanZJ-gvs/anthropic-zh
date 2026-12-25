# 量化编程 Agent 评测中的基础设施噪声

> Quantifying infrastructure noise in agentic coding evals

Anthropic Engineering · 2026-02-05 · [英文原文](https://www.anthropic.com/research/infrastructure-noise) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

SWE-bench 和 Terminal-Bench 这类编程 Agent 基准，常被用来比较前沿模型的软件工程能力——排行榜上的领先位置往往只相差几个百分点。这些分数常被当作相对模型能力的精确测量，并越来越多地影响部署哪些模型的决策。然而，我们发现，仅基础设施配置就能产生超出这些差距的差异。在内部实验中，Terminal-Bench 2.0 上资源最多与最少的配置之间相差 6 个百分点（p < 0.01）。

> Agentic coding benchmarks like SWE-bench and Terminal-Bench are commonly used to compare the software engineering capabilities of frontier models—with top spots on leaderboards often separated by just a few percentage points. These scores are often treated as precise measurements of relative model capability and increasingly inform decisions about which models to deploy. However, we’ve found that infrastructure configuration alone can produce differences that exceed those margins. In internal experiments, the gap between the most- and least-resourced setups on Terminal-Bench 2.0 was 6 percentage points (p &lt; 0.01).

静态基准直接给模型的输出打分——运行时环境并不计入结果。编程 Agent 评测则不同：模型会获得一个完整环境，在其中编写程序、运行测试、安装依赖，并在多轮中迭代。运行时不再是被动的容器，而是解题过程的组成部分。资源预算和时间限制不同的两个 Agent，并不是在参加同一场考试。

> Static benchmarks score a model's output directly—the runtime environment doesn’t factor into the result. Agentic coding evals are different: models are given a full environment where they write programs, run tests, install dependencies, and iterate over multiple turns. The runtime is no longer a passive container, but an integral component of the problem-solving process. Two agents with different resource budgets and time limits aren't taking the same test.

评测开发者已经开始考虑这一点。例如，Terminal-Bench 2.0 在其最新的 2.0 版本中，按任务给出了推荐的 CPU 和 RAM。然而，规定资源并不等于一致地执行这些限制。此外，我们发现，执行方法会改变基准最终实际测量的内容。

> Eval developers have begun accounting for this. Terminal-Bench 2.0, for instance, specifies recommended CPU and RAM on a per-task basis in their latest 2.0 release. However, specifying resources isn't the same as enforcing them consistently. Moreover, we discovered that enforcement methodology can change what the benchmark ends up actually measuring.

## 我们是如何走到这一步的

> How we got here

我们在 Google Kubernetes Engine 集群上运行 Terminal-Bench 2.0。在校准这套配置时，我们注意到自己的分数与该基准的官方排行榜不一致，而且基础设施错误率高得出人意料：多达 6% 的任务因 pod 错误而失败，其中大多数与模型能否完成这些任务无关。

> We run Terminal-Bench 2.0 on a Google Kubernetes Engine cluster. While calibrating the setup, we noticed our scores didn't match the benchmark’s official leaderboard, and infra error rates were surprisingly high: as many as 6% of tasks were failing because of pod errors, most of which were unrelated to the model’s ability to solve the tasks.

分数差异归结为执行方式。我们的 Kubernetes 实现把每项任务的资源规格同时当作下限和硬上限：每个容器都能获得规定的资源，但一旦超出就会被立刻终止。容器运行时通过两个独立参数执行资源限制：保证分配——预先预留的资源——以及容器被终止时的硬限制。当二者设为同一数值时，瞬时峰值没有任何余量：一次短暂的内存波动，就可能把原本本可以成功的容器 OOM 杀掉。为应对这一点，Terminal-Bench 的排行榜使用了另一家沙箱提供商，其实现更为宽松，允许临时超额分配而不终止容器，以便优先保证基础设施稳定性。

> The discrepancy in scores came down to enforcement. Our Kubernetes implementation treated the per-task resource specs as both a floor and a hard ceiling: each container was guaranteed the specified resources but killed the moment it exceeded them. Container runtimes enforce resources via two separate parameters: a guaranteed allocation—the resources reserved up front—and a hard limit at which the container is killed. When these are set to the same value, there's zero headroom for transient spikes: a momentary memory fluctuation can OOM-kill a container that would otherwise have succeeded. To account for this, Terminal-Bench’s leaderboard uses a different sandboxing provider, whose implementation is more lenient, allowing temporary overallocation without terminating the container in order to favor infrastructural stability.

这一发现引出了一个更大的问题：资源配置对评测分数的影响有多大？

> This finding raised a larger question: how much does resource configuration impact evaluation scores?

为了量化脚手架的影响，我们在六种资源配置下运行 Terminal-Bench 2.0，从严格执行每项任务规格（1x，使其同时作为下限和上限）到完全不设上限。其余一切保持不变：同一 Claude 模型、同一 Harness、同一任务集。

> To quantify the effect of the scaffold, we ran Terminal-Bench 2.0 across six resource configurations, from strict enforcement of the per-task specs (1x), having them act as both floor and ceiling, to completely uncapped. Everything else stayed constant: same Claude model, same harness, same task set.

在我们的实验中，成功率随资源余量增加而上升。这主要是因为基础设施错误率在每一步都单调下降，从严格执行时的 5.8% 降至不设上限时的 0.5%。从严格执行到 3x 余量（5.8% 到 2.1%）的下降在 p < 0.001 水平上显著。余量越大，因超出分配而被终止的容器就越少。

> In our experiments, success rates increased with resource headroom. This was primarily driven by infra error rates dropping monotonically at each step, going from 5.8% at strict enforcement to 0.5% when uncapped. The drop between strict enforcement to 3x headroom (5.8% to 2.1%) was significant at p &lt; 0.001. With more headroom, fewer containers get killed for exceeding their allocation.

从 1x 到 3x，成功分数在噪声范围内波动（p=0.40）。在 1x 时崩溃的大多数任务，无论如何都会失败——这一点我们在数据中观察到了。Agent 进行探索，撞上资源墙，然后被抢占，但它从未走上通往正确解法的路径。

> From 1x through 3x, success scores fluctuate within the margins of noise (p=0.40). Most of the tasks that were crashing at 1x would have failed regardless—which is something that we observed in the data. The agent explores, hits a resource wall, and gets preempted, but it was never on a path to a correct solution.

然而，大约从 3x 开始，这一趋势发生变化：成功率的上升快于基础设施错误的下降。

> Starting around 3x, however, this trend changes: success rates climb faster than infra errors decline.

从 3x 到不设上限，基础设施错误再下降 1.6 个百分点，而成功率跃升近 4 个百分点。额外资源使 Agent 能够尝试只有在分配宽裕时才可行的方法，例如引入大型依赖、启动开销很大的子进程，以及运行内存密集型测试套件。在资源不设上限时，相对 1x 的总提升为 +6 个百分点（p < 0.01）。在边缘情况下，像 `rstan-to-pystan` 和 `compile-compcert` 这样的任务，在获得内存余量后成功率显著提高。

> Between 3x to uncapped, infra errors drop an additional 1.6 percentage points, while success jumps almost 4 percentage points. The extra resources enable the agent to try approaches that only work with generous allocations, such as pulling in large dependencies, spawning expensive subprocesses, and running memory-intensive test suites. At uncapped resources, the total lift over 1x is +6 percentage points (p &lt; 0.01). At the margins, tasks like `rstan-to-pystan` and `compile-compcert` significantly improve their success rates when getting memory headroom.

## 这对测量有何影响

> How this affects measurement

大约在 Terminal-Bench 规格的 3x 以内，额外资源修复的是基础设施可靠性问题，也就是瞬时资源峰值。Terminal-Bench 维护者所用的沙箱提供商，在幕后隐式地做着这件事；评测变得更稳定，但并没有变得更容易。

> Up to roughly 3x Terminal-Bench specs, the additional resources fix infrastructure reliability problems, namely transient resource spikes. The sandboxing provider used by the Terminal-Bench maintainers is implicitly doing this behind the scenes; the eval gets more stable without getting easier.

然而，超过 3x 之后，额外资源开始主动帮助 Agent 解决此前无法解决的问题，这表明限制确实会改变评测所测量的内容。严格限制会在无意中奖励非常高效的策略，而宽松限制则更为宽容，并奖励更能充分利用全部可用资源的 Agent。

> Above the 3x mark, however, additional resources start actively helping the agent solve problems it couldn't solve before, which shows that limits can actually change what the eval measures. Tight limits inadvertently reward very efficient strategies, while generous limits are more forgiving and reward agents that can better exploit all available resources.

能很快写出精简、高效代码的 Agent，在严格约束下会表现良好。用重量级工具蛮力求解的 Agent，在宽松约束下会表现良好。这两种都是正当的测试内容，但若不说明资源配置就把它们压缩成单一分数，差异——以及在真实世界中的可推广性——就难以解读。

> An agent that writes lean, efficient code very fast will do well under tight constraints. An agent that brute-forces solutions with heavyweight tools will do well under generous ones. Both are legitimate things to test, but collapsing them into a single score without specifying the resource configuration makes the differences—and real-world generalizability—hard to interpret.

在需要拟合贝叶斯网络的 Terminal-Bench 任务 `bn-fit-modify` 上，一些模型的第一步是安装标准的 Python 数据科学栈：`pandas`、`networkx`、`scikit-learn,` 以及它们的全部工具链。在宽松限制下，这样做行得通。在严格限制下，pod 会在安装过程中耗尽内存，此时 Agent 还没有写出一行解法代码。存在一种更精简的策略（仅用标准库从头实现数学计算），有些模型确实默认采用它。另一些则不会。不同模型有不同的默认做法，而资源配置决定了这些做法中哪些碰巧成功。我们在不同的 Anthropic 模型上复现了这一核心发现。效应方向一致，幅度则有所不同。同样的趋势似乎也适用于 Claude 以外的模型，但我们尚未对其进行严格测试。

> On `bn-fit-modify`, a Terminal-Bench task requiring Bayesian network fitting, some models’ first move is to install the standard Python data science stack: `pandas`, `networkx`, `scikit-learn,` and all their toolchain. Under generous limits, this works. Under tight ones, the pod runs out of memory during installation, before the agent writes a single line of solution code. A leaner strategy exists (implementing the math from scratch using only the standard library), and some models do default to it. Others don’t. Different models have different default approaches, and the resource configuration determines which of those approaches happen to succeed.We replicated the core finding across different Anthropic models. The direction of the effect was consistent, while the magnitude varied. The same trends seem to hold on models other than Claude, but we haven’t rigorously tested them.

我们还通过在 SWE-bench 上做交叉实验，检验这一模式是否也适用于 Terminal-Bench 以外的评测。我们在 227 道题上、每题 10 个样本，把可用 RAM 总量最高调到基线的 5x。同样的效应依然成立，只是幅度更小：分数再次随 RAM 单调上升，但 5x 时仅比 1x 高 1.54 个百分点。SWE-bench 任务对资源的需求较低，因此效应更小是预期之中的，但这也表明，资源分配在那里同样并非中性。

> We also tested whether this pattern holds on evals outside Terminal-Bench by running a crossover experiment on SWE-bench. We varied the total available RAM up to 5x the baseline across 227 problems with 10 samples each. The same effect held, though the magnitude was smaller: Scores again increased monotonically with RAM, but were only 1.54 percentage points higher at 5x than 1x. SWE-bench tasks are less resource-intensive, so a smaller effect is expected, but it shows resource allocation isn't neutral there either.

![柱状图：成功率与基础设施错误率。横轴为资源余量约束 1x、1.5x、2x、3x、4x 和不设上限；蓝色柱为平均奖励（%），红色柱为基础设施错误率（%）。随着余量增加，平均奖励上升，基础设施错误率下降。](https://assets.claude.com/36ce2ba5ce208fb8531d1a840a9cd35ff4959a02.png)

*图 1*

> Figure 1

成功率与基础设施错误率。横轴为资源余量约束，从严格执行每项任务规格的 1x 到不设上限。蓝色柱表示平均奖励（%），红色柱表示基础设施错误率（%）。

> Success rate vs infra error rate. The horizontal axis is the resource headroom constraint, from strict enforcement of the per-task specs at 1x to uncapped. Blue bars show mean reward (%); red bars show infra error rate (%).

## 其他方差来源

> Other sources of variance

资源分配并不是唯一的隐藏变量。在某些配置下，时间限制也会开始起作用。

> Resource allocation isn't the only hidden variable. In certain configurations, time limits too start playing a role.

原则上，评测设置中的每个要素都可能影响最终分数，从集群健康状况到硬件规格，从并发水平甚至到出口带宽。Agent 评测在构造上就是端到端的系统测试，该系统的任何组件都可能成为混杂因素。例如，我们曾观察到通过率会随时段波动，这很可能是因为 API 延迟随流量模式和事故而变化。我们尚未正式量化这一效应，但它说明了一个更大的问题：「模型能力」与「基础设施行为」之间的边界，比单一基准分数所暗示的更为模糊。模型提供商可以通过专用硬件，使自己的评测基础设施免受这种影响，但外部评测者很难做到同样的事。

> In principle, every element of the evaluation setup can influence the final score, from the cluster health to the hardware specs, from the concurrency level to even egress bandwidth. Agentic evals are end-to-end system tests by construction, and any component of that system can act as a confounder. We have observed anecdotally, for instance, that pass rates fluctuate with time of day, likely because API latency varies with traffic patterns and incidents. We have not formally quantified this effect, but it illustrates a larger point: the boundary between "model capability" and "infrastructure behavior" is blurrier than a single benchmark score suggests. A model provider can shield its eval infrastructure from this by dedicating hardware, but external evaluators can't easily do the same.

公开基准通常意在测量纯粹的模型能力，但在实践中，它们有可能把这些能力与基础设施的特殊性混在一起。有时这可能是可取的，因为它能对整个技术栈做端到端测试，但更多时候并非如此。对于打算公开分享的编程评测，在多个时段、多个日期运行，有助于把噪声平均掉。

> Public benchmarks are typically meant to measure pure model capabilities, but in practice they risk conflating them with infrastructure quirks. Sometimes this may be desirable, as it enables end-to-end testing of the entire stack, but more often it's not. For coding evals meant to be shared publicly, running at multiple times and on multiple days would help average out the noise.

## 我们的建议

> What we recommend

理想情况是，在与实际运行完全相同的硬件条件下运行每项评测——既包括运行评测的脚手架，也包括推理栈——因为这将确保全面的完美可复现性。然而，这并不总是切实可行。

> The ideal scenario is to run each eval under the exact same hardware conditions—both the scaffold running the eval and the inference stack—as it would ensure perfect reproducibility across the board. However, this may not always be practical.

鉴于容器运行时实际执行资源限制的方式——通过保证分配和单独的硬终止阈值——我们建议评测按任务同时规定这两个参数，而不是钉死一个单一数值。单一精确规格会把保证分配设为等于终止阈值，不留任何余量：我们在 1x 时记录到的瞬时内存峰值，就足以使评测失稳。把这两个参数分开，可以给容器足够的喘息空间，避免虚假的 OOM 终止，同时仍执行一个防止分数虚高的硬上限。

> Given how container runtimes actually enforce resources—via a guaranteed allocation and a separate hard kill threshold—we recommend that evals specify both parameters per task, not a single pinned value. A single exact spec sets the guaranteed allocation equal to the kill threshold, leaving zero margin: the transient memory spikes we documented at 1x are enough to destabilize the eval. Separating the two parameters lets you give containers enough breathing room to avoid spurious OOM kills, while still enforcing a hard ceiling that prevents score inflation.

二者之间的区间应当校准，使下限和上限处的分数落在彼此的噪声范围内。例如，在 Terminal-Bench 2.0 中，把上限设为每项任务规格的 3x，可将基础设施错误率大约削减三分之二（5.8% 到 2.1%，p < 0.001），同时分数提升不大，且完全处于噪声范围内（p = 0.40）。这是一个合理的权衡：基础设施混杂因素在很大程度上被中和，同时又没有去掉有意义的资源压力。具体倍数会因基准和任务分布而异，因此应当报告，但这一经验校准原则是通用的。

> The band between them should be calibrated so that scores at the floor and ceiling fall within noise of each other. For instance, in Terminal-Bench 2.0, a 3x ceiling over the per-task specs cut infra error rates by roughly two-thirds (5.8% to 2.1%, p &lt; 0.001) while keeping the score lift modest and well within noise (p = 0.40). That's a reasonable tradeoff: the infrastructure confounder is largely neutralized without removing meaningful resource pressure. The exact multiplier will vary by benchmark and task distribution, and should thus be reported, but the empirical calibration principle is general.

## 我们为何关心

> Why we care

这些发现的实际影响超出了评测基础设施。基准分数越来越多地被用作决策输入，但这种日益增加的关注（以及依赖）并不总是伴随着运行或报告方式上相应的严谨性。就目前情况而言，排行榜上 2 分的领先，可能反映真实的能力差异，也可能反映某次评测跑在更强的硬件上，甚至是在更幸运的时段，或者两者兼有。如果没有公开（或标准化）的配置，除非相关方额外投入去在相同条件下复现客观结果，否则外人很难分辨。

> These findings have practical consequences beyond eval infrastructure. Benchmark scores are increasingly used as decision-making inputs, but this increased attention (and reliance) hasn’t always come with corresponding rigor in how they’re run or reported. As things stand today, a 2-point lead on a leaderboard might reflect a genuine capability difference, or it might reflect that one eval ran on beefier hardware, or even at a luckier time of day, or both. Without published (or standardized) setup configurations, it’s hard to tell from the outside unless interested parties go the extra mile to reproduce objective results under identical conditions.

对 Anthropic 这样的实验室而言，这意味着 Agent 评测的资源配置应被视为一等实验变量，并以与 Prompt 格式或采样温度相同的严谨程度加以记录和控制。对基准维护者而言，公布推荐的资源规格（正如 Terminal-Bench 2.0 所做的）已经能走得很远，而说明执行方法则能弥合我们所发现的差距。对任何使用基准结果的人而言，核心结论是：Agent 评测上的小幅分数差异，所携带的不确定性大于所报告数字的精度所暗示的——尤其是因为有些混杂因素根本难以控制。

> For labs like Anthropic, the implication is that resource configuration for agentic evals should be treated as a first-class experimental variable, documented and controlled with the same rigor as prompt format or sampling temperature. For benchmark maintainers, publishing recommended resource specs (as Terminal-Bench 2.0 does) can go a long way, while specifying enforcement methodology would close the gap we identified. And for anyone consuming benchmark results, the core takeaway is that small score differences on agentic evals carry more uncertainty than the precision of the reported numbers suggests—especially as some confounders are simply too hard to control for.

在资源方法标准化之前，我们的数据表明，在评测配置被记录并匹配之前，排行榜上低于 3 个百分点的差异都应受到怀疑。Terminal-Bench 中等资源配置范围内观察到的差距略低于 2 个百分点。朴素的二项置信区间本身就已经跨越 1-2 个百分点；我们在此记录的基础设施混杂因素是叠加在其上的，而不是包含在其中。在分配范围的两端，差距达到 6。

> Until resource methodology is standardized, our data suggests that leaderboard differences below 3 percentage points deserve skepticism until the eval configuration is documented and matched. The observed spread across the moderate range of resource configurations in Terminal-Bench is just below 2 percentage points. Naive binomial confidence intervals already span 1-2 percentage points; the infrastructure confounders we document here stack on top of that, not within it. At the extremes of the allocation range, the spread reaches 6.

几分的领先可能意味着真实的能力差距——也可能只是一台更大的 VM。

> A few-point lead might signal a real capability gap—or it might just be a bigger VM.

## 致谢

> Acknowledgments

本文由 Gian Segato 撰写。特别感谢 Nicholas Carlini、Jeremy Hadfield、Mike Merrill 和 Alex Shaw 的贡献。这项工作体现了多个从事编程 Agent 评测的团队的共同努力。有意贡献的候选人欢迎前往 Anthropic 的 [anthropic.com/careers](http://anthropic.com/careers) 申请。

> Written by Gian Segato. Special thanks to Nicholas Carlini, Jeremy Hadfield, Mike Merrill, and Alex Shaw for their contributions. This work reflects the collective efforts of several teams working on evaluations for coding agents. Interested candidates who would like to contribute are welcome to apply at [anthropic.com/careers](http://anthropic.com/careers).
