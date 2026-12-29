# 用统计方法评测模型

> A statistical approach to model evaluations

Anthropic Alignment · 2024-11-19 · [英文原文](https://www.anthropic.com/research/statistical-approach-to-model-evals) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

假设某个 AI 模型在一项我们关注的基准测试中胜过另一个模型，比如在通用知识测试或解答计算机编程问题的能力测试中。两者能力上的差异是真实存在的吗？还是说，其中一个模型只是在基准测试的问题选择上运气更好？

> Suppose an AI model outperforms another model on a benchmark of interest—testing its general knowledge, for example, or its ability to solve computer-coding questions. Is the difference in capabilities real, or could one model simply have gotten lucky in the choice of questions on the benchmark?

公众对 AI 模型评测（常简称为“eval”）的关注度很高，但 AI 研究界对这个问题的研究仍少得出奇。本月，我们发表了一篇[新的研究论文](https://arxiv.org/abs/2411.00640)，试图严谨地回答这个问题。论文借鉴统计学理论和实验设计领域的文献，向 AI 研究界提出了若干建议，帮助研究人员以具有科学意义的方式报告评测结果。这篇文章会简要介绍这些报告建议及其背后的逻辑。

> With the amount of public interest in AI model evaluations—informally called “evals”—this question remains surprisingly understudied among the AI research community. This month, we published a [new research paper](https://arxiv.org/abs/2411.00640) that attempts to answer the question rigorously. Drawing on statistical theory and the experiment design literature, the paper makes a number of recommendations to the AI research community for reporting eval results in a scientifically informative way. In this post, we briefly go over the reporting recommendations, and the logic behind them.

## 建议一：使用中心极限定理

> Recommendation #1: Use the Central Limit Theorem

评测通常包含数百或数千个彼此无关的问题。例如，[MMLU](https://arxiv.org/abs/2009.03300v3)就包含了各种各样的问题：

> Evals often consist of hundreds or thousands of unrelated questions. [MMLU](https://arxiv.org/abs/2009.03300v3), for instance, contains questions as diverse as:

- 谁发现了第一种病毒？<br>Who discovered the first virus?

- 𝑓(𝑥)=4−5𝑥 的反函数是什么？<br>What is the inverse of 𝑓(𝑥)=4−5𝑥?

- 谁说过“法理学是法律之眼”？<br>Who said that “Jurisprudence is the eye of law”?

要计算总体评测分数，需要分别给每个问题打分，然后（通常）将这些分数简单取平均。研究人员往往把注意力放在这个观测到的平均值上。但我们在论文中认为，真正值得关注的不是*观测平均值*，而是所有可能问题上的*理论平均值*。因此，如果我们把评测问题想象成从一个看不见的“问题总体”中抽取出来，就可以借助统计学理论了解该总体中的平均分数，也就是测量潜在的*能力*，不受“抽题运气”的影响。

> To compute an overall eval score, each question is separately scored, and then the overall score is (usually) a simple average of these question scores. Typically, researchers focus their attention on this observed average. But in our paper, we argue that the real object of interest should not be the *observed* average, but rather the *theoretical* average across all possible questions. So if we imagine that eval questions were drawn from an unseen “question universe,” we can learn about the average score in that universe—that is, we can measure the underlying *skill*, independent of the “luck of the draw”—using statistical theory.

![从问题总体中反复抽题时，评测分数近似服从正态分布，中心是所有题目的平均分。](https://assets.claude.com/b34871a36ad66fa0330e3ad6488ee87eb96bddda.png)

如果把评测问题想象成从一个“问题总体”中抽取出来，那么评测分数往往会服从正态分布，其中心位于所有可能问题的平均分数处。

> If we imagine that eval questions were drawn from a “question universe,” then eval scores will tend to follow a normal distribution, centered around the average score of all possible questions.

这种表述带来了分析上的稳健性：如果新建一项评测，其问题的难度分布与原评测相同，我们通常应当预期原先的结论依然成立。

> This formulation buys us analytic robustness: if a new eval were to be created with questions having the same difficulty distribution as the original eval, we should generally expect our original conclusions to hold.

从统计学上说，只要满足[中心极限定理](https://en.wikipedia.org/wiki/Central_limit_theorem)相对宽松的条件，从同一底层分布中抽取多个随机样本，这些样本的均值就会趋于服从[正态分布](https://en.wikipedia.org/wiki/Normal_distribution)。该正态分布的标准差（或宽度）通常称为[均值标准误](https://en.wikipedia.org/wiki/Standard_error)，简称 SEM。在论文中，我们鼓励研究人员在报告每个评测分数时，一并报告根据中心极限定理推算出的 SEM，并展示如何用 SEM 量化两个模型理论均值之间的差异。可以在平均分数上加减 1.96 × SEM，得到 95% 的[置信区间](https://en.wikipedia.org/wiki/Confidence_interval)。

> In technical terms: under the fairly mild conditions of the [Central Limit Theorem](https://en.wikipedia.org/wiki/Central_limit_theorem), the mean values of several random samples taken from the same underlying distribution will tend to follow a [normal distribution](https://en.wikipedia.org/wiki/Normal_distribution). The standard deviation (or width) of that normal distribution is commonly known as the [standard error of the mean](https://en.wikipedia.org/wiki/Standard_error), or SEM. In our paper, we encourage researchers to report the SEM, derived from the Central Limit Theorem, alongside each calculated eval score—and we show researchers how to use the SEM to quantify the difference in theoretical means between two models. A 95% [confidence interval](https://en.wikipedia.org/wiki/Confidence_interval) can be calculated from the SEM by adding and subtracting 1.96 × SEM from the mean score.

## 建议二：对标准误进行聚类调整

> Recommendation #2: Cluster standard errors

许多评测并不符合上述问题独立选取的假设，而是由若干组密切相关的问题组成。例如，阅读理解评测中的多个问题可能都围绕同一段文字。遵循这种模式的热门评测包括 [DROP](https://aclanthology.org/N19-1246/)、[QuAC](https://arxiv.org/abs/1808.07036)、[RACE](https://aclanthology.org/D17-1082/) 和 [SQuAD](https://arxiv.org/abs/1806.03822)。

> Many evals violate the above assumption of independently selected questions, and instead consist of groups of closely related questions. For example, several questions in a reading-comprehension eval may ask about the same passage of text. Popular evals that follow this pattern include [DROP](https://aclanthology.org/N19-1246/), [QuAC](https://arxiv.org/abs/1808.07036), [RACE](https://aclanthology.org/D17-1082/), and [SQuAD](https://arxiv.org/abs/1806.03822).

对于这些评测，每个问题从“问题总体”中的抽取就不再彼此独立。与从不同段落各选一个问题相比，围绕同一段文字选出多个问题所提供的信息更少。因此，如果把中心极限定理简单应用于问题彼此不独立的情况，就会低估标准误，并可能误导分析人员根据数据得出错误结论。

> For these evals, each question’s selection from the “question universe” is no longer independent. Because including several questions about the same passage of text will yield less information than selecting the same number of questions about different passages of text, a naive application of the Central Limit Theorem to the case of non-independent questions will lead us to underestimate the standard error—and potentially mislead analysts into drawing incorrect conclusions from the data.

幸运的是，[聚类标准误](https://en.wikipedia.org/wiki/Clustered_standard_errors)问题在社会科学领域已得到广泛研究。如果各道题是否入选并不相互独立，我们建议以[随机化](https://en.wikipedia.org/wiki/Randomization)的单位（例如文本段落）为聚类单位计算标准误，并在论文中给出了可用的公式。

> Fortunately, the problem of [clustered standard errors](https://en.wikipedia.org/wiki/Clustered_standard_errors) has been extensively studied in the social sciences. When the inclusion of questions is non-independent, we recommend clustering standard errors on the unit of [randomization](https://en.wikipedia.org/wiki/Randomization) (for example, passage of text), and we provide applicable formulas in our paper.

![与独立抽题相比，按组抽取相关题目时，评测分数分布更分散。](https://assets.claude.com/c6e7b4bda76d56117a8d3bf428cd1713e1e7157e.png)

如果问题以相关联的簇为单位出现（这在阅读理解评测中很常见），与不聚类的情况相比，评测分数的离散程度会更大。

> If questions arrive in related clusters—a common pattern in reading-comprehension evals—eval scores will be more spread-out compared to the non-clustered case.

在实践中，我们发现，热门评测经聚类调整后的标准误可能超过未经调整时的三倍。忽略问题聚类，可能会使研究人员无意中检测出模型能力差异，而实际上这种差异并不存在。

> In practice, we have found that clustered standard errors on popular evals can be over three times as large as naive standard errors. Ignoring question clustering may lead researchers to inadvertently detect a difference in model capabilities when in fact none exists.

## 建议三：降低同一道题多次作答的得分方差

> Recommendation #3: Reduce variance within questions

方差衡量随机变量的离散程度。评测分数的方差是上文所述均值标准误的平方；这个量取决于每道评测题得分的方差大小。

> Variance is a measurement of how spread-out a random variable is. The variance of an eval score is the square of the standard error of the mean, discussed above; this quantity depends on the amount of variance in the score on each individual eval question.

我们在论文中提出的一个关键思路，是把模型在一道题上的得分拆成以下两项之和：

> A key insight of our paper is to decompose a model’s score on a particular question into two terms that are added together:

- 平均分数（如果让模型对同一个问题作答无限多次，它会取得的平均分数——即使模型每次给出的答案可能不同）；以及<br>The mean score (the average score that the model would achieve if asked the same question an infinite number of times—even if the model might produce a different answer each time); and

- 随机成分（某次实际得到的问题分数与该问题平均分数之间的差值）。<br>A random component (the difference between a realized question score and the mean score for that question).

根据[全方差定律](https://en.wikipedia.org/wiki/Law_of_total_variance)，降低随机成分的方差会直接减小总平均分的标准误，从而提高统计精度。论文根据模型回答前是否被要求逐步思考，重点介绍了两种降低随机成分方差的策略。逐步思考是一种 Prompt 技术，称为 CoT（思维链推理）。

> Thanks to the [law of total variance](https://en.wikipedia.org/wiki/Law_of_total_variance), reducing the variance in the random component directly leads to a smaller standard error of the overall mean, and thus greater statistical precision. Our paper highlights two strategies for reducing variance in the random component depending on whether or not the model is asked to think step by step before answering (a prompting technique known as CoT, or chain-of-thought reasoning).

如果评测采用思维链推理，我们建议让同一模型对每道题多次作答，分别评分并取平均值。应用中心极限定理时，就用这个平均值作为该题的得分。我们指出，[Inspect 框架](https://github.com/UKGovernmentBEIS/inspect_ai/)通过其 [*epochs*](https://inspect.ai-safety-institute.org.uk/scorers.html#sec-reducing-epochs) [参数](https://inspect.ai-safety-institute.org.uk/scorers.html#sec-reducing-epochs)，以这种方式正确计算了标准误。

> If an eval uses chain-of-thought reasoning, we recommend resampling answers from the same model several times, and using the question-level averages as the question scores fed into the Central Limit Theorem. We note that the [Inspect framework](https://github.com/UKGovernmentBEIS/inspect_ai/) correctly computes standard errors in this way via its [*epochs*](https://inspect.ai-safety-institute.org.uk/scorers.html#sec-reducing-epochs) [parameter](https://inspect.ai-safety-institute.org.uk/scorers.html#sec-reducing-epochs).

![对同一道题多次采样、评分并取平均值后，评测分数的分布更集中。](https://assets.claude.com/58baafec845375eace4b3161ded785af29268d8d.png)

如果模型生成答案具有随机性，那么每道题生成（并评分）多个答案，会使评测分数的离散程度降低。

> If a model produces answers non-deterministically, then generating (and grading) several answers per question will result in less spread-out eval scores.

如果评测不使用思维链推理（也就是说，答案不具有“路径依赖性”），我们指出，通常可以利用语言模型的下一个 Token 概率，彻底消除分数中的随机成分。例如，如果一道选择题的正确答案是“B”，我们只需将模型生成 Token“B”的概率作为该题分数。据我们所知，目前还没有开源评测框架实现这一技术。

> If the eval does not use chain-of-thought reasoning (i.e., its answers are not “path dependent”), we note that the random component in the score may often be eliminated altogether using next-token probabilities from the language model. For example, if the correct answer to a multiple-choice question is “B”, we would simply use the probability of the model producing the token “B” as the question score. We are not aware of an open-source evals framework which implements this technique.

## 建议四：分析配对差值

> Recommendation #4: Analyze paired differences

评测分数本身没有意义，只有相互比较才有意义（一个模型胜过另一个模型、与另一个模型打平，或胜过某个人）。但两个模型之间测得的差异，会不会是评测所选问题以及模型答案随机性造成的？我们可以用[双样本](https://en.wikipedia.org/wiki/Student%27s_t-test) *[t](https://en.wikipedia.org/wiki/Student%27s_t-test)*[检验](https://en.wikipedia.org/wiki/Student%27s_t-test)来判断，只需使用根据两个评测分数计算出的均值标准误。

> Eval scores don’t have any meaning on their own; they only make sense in relation to one another (one model outperforms another model, or ties another model, or outperforms a person). But could a measured difference between two models be due to the specific choice of questions in the eval, and randomness in the models’ answers? We can find out with a [two-sample](https://en.wikipedia.org/wiki/Student%27s_t-test) *[t](https://en.wikipedia.org/wiki/Student%27s_t-test)*[-test](https://en.wikipedia.org/wiki/Student%27s_t-test), using only the standard errors of the mean calculated from both eval scores.

然而，双样本检验忽略了评测数据内部隐藏的结构。由于所有模型使用同一份问题列表，进行[配对差值检验](https://en.wikipedia.org/wiki/Paired_difference_test)，就能消除问题难度的方差，聚焦于回答的方差。我们在论文中展示了配对差值检验的结果与两个模型问题得分之间的[皮尔逊相关系数](https://en.wikipedia.org/wiki/Pearson_correlation_coefficient)有何关联。相关系数越高，均值差的标准误就越小。

> However, a two-sample test ignores the hidden structure inside eval data. Since the question list is shared across models, conducting a [paired-differences test](https://en.wikipedia.org/wiki/Paired_difference_test) lets us eliminate the variance in question difficulty and focus on the variance in responses. In our paper, we show how the result of a paired-differences test will be related to the [Pearson correlation coefficient](https://en.wikipedia.org/wiki/Pearson_correlation_coefficient) between two models’ question scores. When the correlation coefficient is higher, the standard error of the mean difference will be smaller.

在实践中，我们发现，前沿模型在热门评测中的问题得分相关性相当高：在 −1 到 +1 的范围内为 0.3 到 0.7。换句话说，前沿模型总体上倾向于在相同的问题上答对或答错。因此，配对差值分析是一种“免费”的降方差技术，非常适用于 AI 模型评测。为从数据中提取最清晰的信号，论文建议在比较两个或更多模型时，逐对报告模型的比较结果，包括均值差、标准误、置信区间和相关性。

> In practice, we find the correlation of question scores on popular evals between frontier models to be substantial—between 0.3 and 0.7 on a scale of −1 to +1. Put another way, frontier models have an overall tendency to get the same questions right and wrong. Paired-difference analysis thus represents a “free” variance reduction technique that is very well suited for AI model evals. Therefore, in the interest of extracting the clearest signal from the data, our paper recommends reporting pairwise information—mean differences, standard errors, confidence intervals, and correlations—whenever two or more models are being compared.

## 建议五：使用功效分析

> Recommendation #5: Use power analysis

与统计显著性相对应的另一面是统计功效，也就是在差异确实存在的前提下，统计检验检测出两个模型差异的能力。如果评测题目不多，任何统计检验所对应的置信区间往往都会很宽。这意味着模型的潜在能力必须存在较大差异，结果才会达到统计显著；较小的差异很可能检测不出来。功效分析描述了观测数量、[统计功效](https://en.wikipedia.org/wiki/Power_%28statistics%29)、[假阳性率](https://en.wikipedia.org/wiki/False_positive_rate)和所关注的[效应量](https://en.wikipedia.org/wiki/Effect_size)之间的数学关系。

> The flip side of the statistical significance coin is statistical power, which is the ability of a statistical test to detect a difference between two models, assuming such a difference exists. If an eval doesn’t have very many questions, confidence intervals associated with any statistical tests will tend to be wide. This means that models will need to have a large underlying difference in capabilities in order to register a statistically significant result—and that small differences will likely go undetected. Power analysis refers to the mathematical relationship between observation count, [statistical power](https://en.wikipedia.org/wiki/Power_%28statistics%29), the [false positive rate](https://en.wikipedia.org/wiki/False_positive_rate), and the [effect size](https://en.wikipedia.org/wiki/Effect_size) of interest.

我们在论文中展示了如何将功效分析的概念应用于评测。具体来说，我们展示了研究人员如何提出假设（例如，*模型 A 的表现比模型 B 高 3 个百分点*），并计算评测需要多少道题，才能检验这一假设是否成立。这里的零假设可以是*模型 A 和模型 B 得分相同*。

> In our paper, we show how to apply concepts from power analysis to evals. Specifically, we show researchers how to formulate a hypothesis (such as *Model A outperforms Model B by 3 percentage points*) and calculate the number of questions that an eval should have in order to test this hypothesis against the null hypothesis (such as *Model A and Model B are tied*).

我们认为，功效分析会在多种情况下对研究人员有所帮助。我们的功效公式可以帮助模型评测人员确定每道题需要重复采样多少次（见上文建议三），也可以帮助确定在保持所需统计功效的前提下，可以随机抽取多少道题进行评测。研究人员可以利用功效公式得出结论：对于某一对模型，题目数量有限的评测不值得运行。新评测的开发者也可以借助该公式决定纳入多少道题。

> We believe that power analysis will prove helpful to researchers in a number of situations. Our power formula will inform evaluators of models about the number of times to re-sample answers from questions (see Recommendation #3 above), as well as the number of questions that may be included in a random subsample while retaining the desired power properties. Researchers might use the power formula to conclude that an eval with a limited number of available questions is not worth running on a particular pair of models. Developers of new evals may wish to use the formula to help decide how many questions to include.

## 结语

> Conclusion

统计学是在噪声存在的情况下进行测量的科学。评测面临许多实际[挑战](https://www.anthropic.com/news/evaluating-ai-systems)，而真正的[评测科学](https://www.apolloresearch.ai/blog/we-need-a-science-of-evals)仍未充分发展。统计学只是评测科学的一个方面，但却至关重要，因为一门实证科学的水平取决于其测量工具。我们希望，论文《**[为评测添加误差线：语言模型评测的统计方法](https://arxiv.org/abs/2411.00640)**》中的建议，能帮助 AI 研究人员比以往更准确、清晰地计算、解读和传达评测数据；我们也鼓励 AI 社区的研究人员探索实验设计中的其他技术，以便更准确地理解他们想要测量的所有内容。

> Statistics is the science of measurement in the presence of noise. Evals present a number of practical [challenges](https://www.anthropic.com/news/evaluating-ai-systems), and a true [science of evals](https://www.apolloresearch.ai/blog/we-need-a-science-of-evals) remains underdeveloped. Statistics can only form one aspect of a science of evals—but a critical one, as an empirical science is only as good as its measuring tools. We hope that the recommendations in our paper **[Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations](https://arxiv.org/abs/2411.00640)** will help AI researchers calculate, interpret, and communicate eval numbers with greater precision and clarity than before—and we encourage researchers in the AI community to explore other techniques from experiment design so that they may understand more exactly all the things that they want to measure.
