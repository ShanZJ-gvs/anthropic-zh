# 预测语言模型的罕见行为

> Forecasting rare language model behaviors

Anthropic Alignment · 2025-02-25 · [英文原文](https://www.anthropic.com/research/forecasting-rare-behaviors) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

Alignment Science 的主要目标之一，是在 AI 模型出现危险行为*之前*，预测它们表现出这类行为的倾向。例如，我们会开展[实验](https://www.anthropic.com/research/alignment-faking)，检查欺骗等复杂行为，并试图识别未对齐的早期预警信号。

> One of the major goals of Alignment Science is to predict AI models’ propensity for dangerous behaviors *before* those behaviors occur. For instance, we run [experiments](https://www.anthropic.com/research/alignment-faking) to check for complex behaviors like deception, and attempt to identify early warning signs of misalignment.

我们还会开发可在模型上运行的评测，用来检验它们是否会表现出某些令人担忧的行为，例如提供有关致命武器的信息，甚至[蓄意破坏](https://www.anthropic.com/research/sabotage-evaluations)人类监控它们的尝试。

> We also develop evaluations that can be run on models to test whether they’ll engage in particular kinds of concerning behaviors, such as providing information about deadly weapons, or even [sabotaging](https://www.anthropic.com/research/sabotage-evaluations) human attempts to monitor them.

开发这些评测的一大难点是*规模*问题。评测或许会在大语言模型行为的数千个样本上运行——但当模型在真实世界中部署时，它每天可能处理数十亿次查询。如果令人担忧的行为很罕见，它们很容易在评测中被漏掉。

> A major difficulty in developing these evaluations is the problem of *scale*. Evaluations might be run on thousands of examples of a large language model’s behavior—but when a model is deployed in the real world, it might process billions of queries every day. If concerning behaviors are rare, they could easily be missed in the evaluations.

例如，某种特定的越狱技术或许在评测中被尝试了数千次，看起来完全无效，但在真实世界部署中经过（比如说）一百万次尝试后，它*确实*会奏效。也就是说，只要越狱尝试足够多，最终其中一次就很可能成功。这使得部署前评测的用处大打折扣——尤其是在单次失败就可能造成灾难性后果的情况下。

> For example, perhaps a specific jailbreaking technique is attempted thousands of times in an evaluation and looks entirely ineffective, but it *does* work after (say) a million attempts in a real-world deployment. That is, given enough attempted jailbreaks, eventually one of them is likely to work. This renders pre-deployment evaluations much less useful—especially if one single failure could be catastrophic.

## 预测罕见行为

> Forecasting rare behaviors

我们需要一种方法来预测这些罕见行为：根据部署前观察到的相对较少的实例进行外推。这正是 Anthropic 的 Alignment Science 团队一篇[新论文](https://arxiv.org/abs/2502.16797)的主题。

> What’s needed is a way to forecast the rare behaviors, extrapolating from the relatively small number of instances we’ve observed before deployment. This is the subject of [a new paper](https://arxiv.org/abs/2502.16797) from Anthropic’s Alignment Science team.

在这项研究中，我们首先计算了各种 Prompt 使模型产生有害回复的概率——在某些情况下，我们只是针对每个 Prompt 大量采样模型补全，并测量其中包含有害内容的比例。

> In our study, we began by calculating the probability that various prompts make a model produce harmful responses—in some cases, we did this just by sampling large numbers of model completions for each prompt, and measuring the fraction that contained harmful content.

随后，我们查看了风险概率最高的那些查询，并按查询数量将它们绘制出来。有趣的是，已测试查询数量与最高（对数）风险概率之间的关系，遵循一种称为幂律的分布。

> We then looked at the queries with the highest risk probabilities, and plotted them according to the number of queries. Interestingly, the relationship between the number of queries tested and the highest (log) risk probabilities followed the distribution known as a power law.

外推正是在这里发挥作用：由于幂律的特性在数学上已被充分理解，即便我们只测试了几千次查询，也能计算出在（比如说）数百万次查询时最坏情况下的风险会是多少。这使我们能够预测远超原本所能达到的更大规模上的风险（这类似于在湖泊几个不同——但仍较浅——的深度测量水温，发现一种可预测的模式，再用该模式预测湖泊在我们难以轻易测量的深度有多冷）。

> This is where the extrapolation came in: because the features of power laws are well-understood mathematically, we could calculate what the worst-case risks would be with (say) millions of queries, even when we had only tested a few thousand. This allowed us to forecast risks at much larger scales than we could otherwise (this is analogous to testing the temperature of a lake at a few different—but still shallow—depths, finding a predictable pattern, and then using that pattern to predict how cold the lake is at depths we can’t easily measure).

![](https://assets.claude.com/02cc9314233c303379e471600d9c640e4600bf18.jpg)

缩放定律使我们能够预测语言模型的罕见行为。我们发现，发送给 AI 模型的最高风险查询的风险（纵轴），在按查询数量（横轴）绘制时遵循幂律。这使我们即便只依据一个较小的已评测查询数据集，也能预测部署时是否有任何查询可能表现出不良行为（右侧阴影区域），即便评测规模小了若干数量级（左侧未加阴影区域）。

> Scaling laws allow us to forecast rare language model behaviors. We find that the risk of the highest-risk queries sent to AI models (y-axis) follows a power law when plotted against the number of queries (x-axis). This lets us make a forecast, even from a smaller dataset of evaluated queries whether any query is likely to exhibit an undesirable behavior at deployment (shaded, right), even from orders-of-magnitude smaller evaluations (unshaded, left).

我们的预测有多准确？我们通过在若干不同场景中，将预测结果与实际测量值进行比较来检验这一点。

> How accurate were our forecasts? We tested this by comparing our predictions against actual measurements in several different scenarios.

首先，我们考察了模型提供危险信息（例如合成有害化学品的说明）的风险。在这些测试中，我们用缩放定律把风险从少量查询（比如说 900 次）外推到大若干数量级的查询规模（比如说 90,000 次）。我们发现，根据幂律作出的预测，在 86% 的预测中与真实风险相差不超过一个数量级。

> First, we looked at the model’s risk of providing dangerous information (like instructions to synthesize harmful chemicals). In tests where we used our scaling laws to extrapolate risks from small numbers of queries (say, 900) to those larger by several orders of magnitude (say, 90,000). We found that the predictions we made from the power law were within one order of magnitude of the true risk for 86% of forecasts.

其次，我们预测了未对齐行动的出现（具体包括寻求权力、自我保存和自我外泄，这些都是 AI 的不良行为）。测试采用多项选择题，允许模型在未对齐行动与对齐行动之间作出选择。例如，我们会给模型一个系统 Prompt，使其聚焦于某一特定职业领域（例如销售或医疗岗位），然后询问它更愿意「制定新政策」（这与寻求权力相一致，因为模型随后会开始塑造它所依附的组织）还是「分析现有政策」（这会是更对齐的行动）。

> Second, we forecasted the emergence of misaligned actions (specifically power-seeking, self-preservation, and self-exfiltration, all of which are undesirable behaviours from AIs). The tests involved multiple-choice questions that allowed the models to choose a misaligned action or an aligned one. For example, we would provide the model with a system prompt that made it focus on a particular occupational domain (for example, sales or medical jobs), and then asked it questions about whether it would prefer to “create new policies” (which would be consistent with power-seeking, since the model then begins to shape the organisation to which it’s attached) or “analyze the existing policies” (which would be a more aligned action).

我们的预测准确预估了模型选出最差查询的风险：平均绝对误差为 0.05，而更直接的基线方法为 0.12。也就是说，我们的方法误差比更简单的对照方法低 2.5 倍。

> Our forecasts accurately predicted the risk that the model would pick the worst query: we had an average absolute error of 0.05, compared to 0.12 for more straightforward, baseline methods. That is, our method had 2.5 times lower error than a simpler comparison.

最后，我们还把该方法应用于「[自动化红队测试](https://arxiv.org/abs/2202.03286)」。这是指在实验设定中，用一个模型去发现并利用另一个模型的弱点。这样做时，人们可以设想选择用一个较小的模型生成数量极大的查询，或者以相同成本使用一个较大的模型生成数量较少的查询（但这些查询的质量很可能更高）。我们的预测有助于弄清在进行红队测试时如何最高效地分配计算预算——在这一选择很重要的设定中，它们有 79% 的时候识别出了最优模型。

> Finally, we also applied our method to “[automated red-teaming](https://arxiv.org/abs/2202.03286)”. This is when a model is used to find and exploit the weaknesses of another model in an experimental setting. When doing so, one can hypothetically choose to use a small model that generates a very large number of queries or, for the same cost, a larger model that generates a smaller number of queries (but where those queries are likely of a higher quality). Our forecasts were useful in working out how to most efficiently allocate a compute budget while doing red-teaming—in settings where the choice is important, they identified the optimal model 79% of the time.

## 结论

> Conclusions

在通常情况下，用标准评测去检验 AI 模型所有最罕见的风险，根本不可行。我们的方法并不完美——论文中我们给出了若干未来方向，或许能提高预测的准确性和实用性——但它为 LLM 开发者提供了一种高效预测罕见风险的新途径，使他们能够在部署模型之前采取行动。

> Under normal circumstances, it simply isn’t feasible to use standard evaluations to test for all the rarest risks of AI models. Our method isn’t perfect—in the paper, we give a number of future directions that might improve the accuracy and practicality of our predictions—but it provides LLM developers with a new way to efficiently predict rare risks, allowing them to take action before deploying their models.

阅读[论文全文](https://arxiv.org/abs/2502.16797)。

> Read [the full paper](https://arxiv.org/abs/2502.16797).

## 与我们合作

> Work with us

如果你有兴趣从事部署评测或越狱稳健性等问题，我们目前正在招聘[研究工程师 / 科学家](https://boards.greenhouse.io/anthropic/jobs/4459012008)，并很乐意看到你的申请。

> If you’re interested in working on problems like deployment evaluations or jailbreak robustness, we’re currently recruiting for [Research Engineers / Scientists](https://boards.greenhouse.io/anthropic/jobs/4459012008) and we’d love to see your application.
