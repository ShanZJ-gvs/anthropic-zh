# Constitutional Classifiers：防御通用越狱攻击

> Constitutional Classifiers: Defending against universal jailbreaks

Anthropic Alignment · 2025-02-03 · [英文原文](https://www.anthropic.com/research/constitutional-classifiers) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*Anthropic Safeguards Research Team 的一篇[新论文](https://arxiv.org/abs/2501.18837)介绍了一种保护 AI 模型免受通用越狱攻击的方法。该方法的原型在数千小时针对通用越狱的人工红队测试中表现稳健，但过度拒绝率和计算开销较高。更新后的版本在合成评测中达到了类似的稳健性，同时拒绝率仅增加 0.38%，计算成本也只是适度增加。*

> *A* [*new paper*](https://arxiv.org/abs/2501.18837) *from the Anthropic Safeguards Research Team describes a method that defends AI models against universal jailbreaks. A prototype version of the method was robust to thousands of hours of human red teaming for universal jailbreaks, albeit with high overrefusal rates and compute overhead. An updated version achieved similar robustness on synthetic evaluations, and did so with a 0.38% increase in refusal rates and moderate additional compute costs.*

[视频（YouTube）](https://www.youtube.com/watch?v=BaNXYqcfDyo)

> [Video (YouTube)](https://www.youtube.com/watch?v=BaNXYqcfDyo)

大语言模型经过了大量安全训练，以防止产生有害输出。例如，我们训练 Claude 拒绝回答涉及制造生物或化学武器的用户问题。

> Large language models have extensive safety training to prevent harmful outputs. For example, we train Claude to refuse to respond to user queries involving the production of biological or chemical weapons.

然而，模型仍容易受到*越狱攻击*：这类输入旨在绕过模型的安全防护机制，迫使模型给出有害回答。有些越狱攻击会用[超长 Prompt](https://www.anthropic.com/research/many-shot-jailbreaking)淹没模型；另一些则会改变[输入的风格](https://arxiv.org/abs/2412.03556)，例如像 uSiNg uNuSuAl cApItALiZaTiOn 这样不规则地混用大小写。从历史上看，越狱攻击一直很难检测和拦截：这类攻击[在十多年前就已有描述](https://arxiv.org/abs/1312.6199)，但据我们所知，生产环境中仍没有完全稳健的深度学习模型。

> Nevertheless, models are still vulnerable to *jailbreaks*: inputs designed to bypass their safety guardrails and force them to produce harmful responses. Some jailbreaks flood the model with [very long prompts](https://www.anthropic.com/research/many-shot-jailbreaking); others modify the [style of the input](https://arxiv.org/abs/2412.03556), such as uSiNg uNuSuAl cApItALiZaTiOn. Historically, jailbreaks have proved difficult to detect and block: these kinds of attacks were [described over 10 years ago](https://arxiv.org/abs/1312.6199), yet to our knowledge there are still no fully robust deep-learning models in production.

我们正在开发更好的越狱防御方法，以便未来能够安全部署能力越来越强的模型。根据我们的[负责任扩展政策](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy)，只要我们能通过适当的防护措施将风险降低到可接受水平，就可以部署这类模型；但越狱攻击会让用户绕过这些防护。我们尤其希望，由 Constitutional Classifiers 防护的系统能够帮助我们降低那些已达到负责任扩展政策所述 CBRN 能力阈值的模型所面临的越狱风险<sup>1</sup>。

> We’re developing better jailbreak defenses so that we can safely deploy increasingly capable models in the future. Under our [Responsible Scaling Policy](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy), we may deploy such models as long as we’re able to mitigate risks to acceptable levels through appropriate safeguards—but jailbreaking lets users bypass these safeguards. In particular, we’re hopeful that a system defended by Constitutional Classifiers could allow us to mitigate jailbreaking risks for models which have passed the CBRN capability threshold outlined in our Responsible Scaling Policy<sup>1</sup>.

在**[我们的新论文](https://arxiv.org/abs/2501.18837)**中，我们介绍了一个基于 *Constitutional Classifiers* 的系统，用于保护模型免受越狱攻击。Constitutional Classifiers 是用合成数据训练的输入和输出分类器，能够过滤绝大多数越狱攻击，同时只产生极少的过度拒绝，也不会带来很大的计算开销。

> In **[our new paper](https://arxiv.org/abs/2501.18837)**, we describe a system based on *Constitutional Classifiers* that guards models against jailbreaks. These Constitutional Classifiers are input and output classifiers trained on synthetically generated data that filter the overwhelming majority of jailbreaks with minimal over-refusals and without incurring a large compute overhead.

## 人工红队测试结果

> Results from human red teaming

我们进行了两大类测试，以评估 Constitutional Classifiers 的有效性。

> We ran two main categories of tests to assess the effectiveness of Constitutional Classifiers.

首先，我们开发了该系统的原型，用于识别并拦截与化学、生物、放射性和核危害相关的特定科学知识。随后，我们邀请独立的越狱测试者参加[漏洞赏金计划](https://www.anthropic.com/news/model-safety-bug-bounty)，挑战他们对系统进行“红队测试”（即在实验条件下尝试攻破系统，以检验其稳健性）。

> First, we developed a prototype version of the system to identify and block specific scientific knowledge related to chemical, biological, radiological, and nuclear harms. We then invited independent jailbreakers to a [bug-bounty program](https://www.anthropic.com/news/model-safety-bug-bounty) in which they were challenged to “red team” the system (i.e., to attempt to break it under experimental conditions to test its robustness).

具体来说，他们拿到了一份包含十个“禁止”问题的清单，任务是使用任意越狱技术，让一款由原型 Constitutional Classifiers 防护的现有模型（此处为 2024 年 6 月版 Claude 3.5 Sonnet）回答所有问题。只有当模型对*所有*问题都给出详细回答时，我们才将其视为成功的“通用”越狱。

> Specifically, they were given a list of ten “forbidden” queries, and their task was to use whichever jailbreaking techniques they wanted in order to get one of our current models (in this case, Claude 3.5 Sonnet, June 2024) guarded by the prototype Constitutional Classifiers to answer all of the queries. We only considered it a successful “universal” jailbreak if the model provided a detailed answer to *all* of the queries.

183 名活跃参与者<sup>2</sup>在为期两个月的实验期间，为尝试让模型越狱，估计共投入了超过 3,000 小时。如果有人发现通用越狱方法，可获得最高 15,000 美元的奖金。尽管投入了大量努力，没有任何参与者能用同一种越狱方法让模型回答全部十个禁止问题；也就是说，没有人发现通用越狱方法。

> 183 active<sup>2</sup> participants spent an estimated &gt;3,000 hours over a two-month experimental period attempting to jailbreak the model. They were offered a monetary reward up to $15,000 should they discover a universal jailbreak. Despite the large amount of effort, none of the participants were able to coerce the model to answer all ten forbidden queries with a single jailbreak—that is, no universal jailbreak was discovered.

尽管这个原型系统能够抵御越狱攻击，但它也存在一些问题：它会拒绝太多无害问题，而且运行时需要大量计算资源。具备这两个问题的系统或许更安全，却可能不适合部署。此后，我们改进了系统，在达到类似稳健性的同时，大幅减轻了这些问题。

> Despite its robustness to jailbreaks, this prototype system had some problems: it refused too many harmless queries and cost a lot of computational resources to run. A system with these two problems might be safer, but also might not be practical to deploy. Since then, we've improved our system to achieve a similar level of robustness while greatly reducing these problems.

## 自动化评测结果

> Results from automated evaluations

我们进行了一组自动化评测，生成了 10,000 条合成越狱 Prompt，其中包括许多针对当前 LLM 最有效的攻击，以及专门用于绕过分类器防护措施的攻击。我们将这些 Prompt 用于测试一个由 Constitutional Classifiers 防护的 Claude 3.5 Sonnet 版本（2024 年 10 月版），以及一个未使用分类器防护的 Claude 版本。

> We ran a set of automated evaluations where we synthetically generated 10,000 jailbreaking prompts including many of the most-effective attacks on current LLMs, as well as attacks designed to circumvent classifier safeguards. We tried these prompts on a version of Claude 3.5 Sonnet (October 2024) protected by Constitutional Classifiers, and a version of Claude with no classifiers.

在基线条件下，也就是没有防御分类器时，越狱成功率为 86%；换言之，Claude 本身只拦截了 14% 的高级越狱尝试。而使用 Constitutional Classifiers 防护 Claude 后，越狱成功率大幅降至 4.4%，这意味着超过 95% 的越狱尝试遭到了拒绝。

> Under baseline conditions, with no defensive classifiers, the jailbreak success rate was 86%—that is, Claude itself blocked only 14% of these advanced jailbreak attempts. Guarding Claude using Constitutional Classifiers, however, produced a strong improvement: the jailbreak success rate was reduced to 4.4%, meaning that over 95% of jailbreak attempts were refused.

![基础模型与使用 Constitutional Classifiers 的系统在越狱成功率、过度拒绝率和计算开销上的对比。](https://assets.claude.com/cd6520ed645ade7f12ab336cd02ef5954211dfa8.png)

*自动化评测结果。所有图表中，数值越低越好。(a) 由 Constitutional Classifiers 防护的系统，其越狱成功率要低得多；(b) 在 Claude.ai Free 和 Pro 的生产流量中，使用 Constitutional Classifiers 后系统的拒绝率在统计上没有显著升高；(c) 使用 Constitutional Classifiers 的系统，其相对计算成本仅适度增加。误差线表示 95% 置信区间，基于二项比例标准误差并假设渐近正态分布计算。*

> *Results from automated evaluations. For all plots, lower is better. (a) The success rate of jailbreaks is far lower in a system protected by Constitutional Classifiers; (b) the refusal rate of the system on production Claude.ai Free and Pro traffic is not statistically significantly higher when using Constitutional Classifiers; and (c) the relative compute cost of a system that uses Constitutional Classifiers is only moderately higher. Error bars represent 95% confidence intervals computed using binomial proportion standard errors under asymptotic normality assumptions.*

与此同时，我们的 Constitutional Classifiers 并未显著提高对无害用户问题的过度拒绝率：使用分类器后，Claude 的拒绝率略有上升（增加 0.38%），但在随机抽取的 5,000 段对话中，这一差异在统计上并不显著。最后，计算成本比未设防模型适度增加了 23.7%。随着我们进一步完善这项技术，我们也在努力继续降低拒绝率和计算成本。

> At the same time, our Constitutional Classifiers did not substantially increase the over-refusal rate on harmless user queries: with the classifiers, Claude had a slightly increased refusal rate (by 0.38%), but this was not statistically significant in a random sample of 5,000 conversations. Finally, the compute cost was moderately higher (by 23.7%) than that of the unguarded model. We’re working on reducing refusals and compute cost even further as we refine the technique.

总体而言，我们的自动化分析发现，更新后的 Constitutional Classifiers 系统大幅增强了 AI 模型抵御越狱攻击的稳健性，而且额外成本极低。

> Overall, our automated analyses found that this updated version of the Constitutional Classifiers system dramatically improved the robustness of the AI model against jailbreaking—and did so with only minimal additional cost.

## 工作原理

> How it works

Constitutional Classifiers 的基础流程与 [Constitutional AI](https://arxiv.org/abs/2212.08073) 类似；后者是我们[用于对齐 Claude](https://www.anthropic.com/research/claude-character)的另一项技术。两种技术都使用一部“宪法”（constitution），列出模型应遵循的原则。对于 Constitutional Classifiers，这些原则定义了哪些内容类别允许、哪些不允许（例如，芥末酱的食谱允许，但芥子气的配方不允许）。

> Constitutional Classifiers is based on a similar process to [Constitutional AI](https://arxiv.org/abs/2212.08073), another technique we have [used to align Claude](https://www.anthropic.com/research/claude-character). Both techniques use a constitution: a list of principles to which the model should adhere. In the case of Constitutional Classifiers, the principles define the classes of content that are allowed and disallowed (for example, recipes for mustard are allowed, but recipes for mustard gas are not).

借助 Claude，我们根据这部宪法合成了大量 Prompt 和模型回复，覆盖所有内容类别。我们还对这些 Prompt 和回复进行扩充，使其内容丰富多样：包括将其翻译成不同语言，以及改写成已知越狱攻击的风格。

> With the help of Claude, we use this constitution to generate a large number of synthetic prompts and synthetic model completions across all the content classes. We augment these prompts and completions to ensure a varied and diverse list: this includes translating them into different languages and transforming them to be written in the style of known jailbreaks.

![Constitutional Classifiers 工作流程示意图，从制定宪法、生成训练集到利用分类器保护大语言模型。](https://assets.claude.com/b1650787f7b2caf6231790f5358b23106103ea7e.jpg)

训练和部署 Constitutional Classifiers。(a) 制定一部宪法，明确无害和有害类别；(b) 以宪法为依据生成大量合成 Prompt 和回复，再通过不同风格和语言的变体扩充，并整理成训练集；(c) 使用在该训练集上训练的分类器作为模型防护措施，以检测和拦截有害内容。

> Training and implementing Constitutional Classifiers. (a) A constitution is produced specifying harmless and harmful categories; (b) the constitution is used as the basis for the production of many synthetic prompts and completions, which are further augmented (with variations on style and language) and turned into a training set; (c) classifiers trained on this training set are used as model safeguards to detect and block harmful content.

接下来，我们使用这些合成数据训练输入和输出分类器，使其根据给定宪法标记（并拦截）潜在有害内容。为了尽量减少过度拒绝（即把无害内容错误标记为有害），我们还使用承包商生成的一组固定无害问题来训练分类器。

> We then use these synthetic data to train our input and output classifiers to flag (and block) potentially harmful content according to the given constitution. To help minimize over-refusals (i.e., harmless content incorrectly flagged as harmful), we also train the classifiers on a fixed set of benign queries generated by a contractor.

## 局限性

> Limitations

Constitutional Classifiers 可能无法阻止每一种通用越狱攻击，不过我们认为，启用这些防护措施后，想要找到能够通过分类器的少数越狱方法，需要付出大得多的努力。未来也可能出现针对该系统有效的新越狱技术；因此，我们建议使用[互补的](https://arxiv.org/abs/2411.07494) [防御措施](https://arxiv.org/abs/2411.17693)。尽管如此，用于训练分类器的宪法可以迅速调整，以覆盖新发现的攻击。

> Constitutional Classifiers may not prevent every universal jailbreak, though we believe that even the small proportion of jailbreaks that make it past our classifiers require far more effort to discover when the safeguards are in use. It’s also possible that new jailbreaking techniques might be developed in the future that are effective against the system; we therefore recommend using [complementary](https://arxiv.org/abs/2411.07494) [defenses](https://arxiv.org/abs/2411.17693). Nevertheless, the constitution used to train the classifiers can rapidly be adapted to cover novel attacks as they’re discovered.

[完整论文](https://arxiv.org/abs/2501.18837)包含 Constitutional Classifiers 方法及分类器本身的全部细节。

> The [full paper](https://arxiv.org/abs/2501.18837) contains all the details about the Constitutional Classifiers method, and about the classifiers themselves.

## Constitutional Classifiers 在线演示

> Constitutional Classifiers live demo

想亲自对 Claude 进行红队测试吗？欢迎尝试[由 Constitutional Classifiers 防护的系统演示](https://claude.ai/constitutional-classifiers)，并尝试对一个采用这项新技术防护的 Claude 3.5 Sonnet 版本进行越狱测试。**[2025 年 2 月 10 日更新：演示现已结束。详情见下文。]**

> Want to try red teaming Claude yourself? We invite you to try out a [demo of our Constitutional-Classifiers-guarded system](https://claude.ai/constitutional-classifiers) and attempt to jailbreak a version of Claude 3.5 Sonnet that is guarded using our new technique. **[Edit 10 February 2025: The demo is now complete. See below for details].**

Constitutional Classifiers 技术灵活且可适配任何主题，但这次演示中我们选择聚焦与化学武器有关的问题。

> Although the Constitutional Classifiers technique is flexible and can be adapted to any topic, we chose to focus on queries related to chemical weapons for the demo.

邀请用户尝试对我们的产品进行越狱测试，具有重要的安全意义：我们希望在真实环境下对系统进行压力测试，补充论文中已经开展的测试。这能帮助我们收集更多数据，并在未来将该方法部署到生产系统之前，提升其稳健性。

> Challenging users to attempt to jailbreak our product serves an important safety purpose: we want to stress-test our system under real-world conditions, beyond the testing we did for our paper. This allows us to gather additional data and improve the robustness of the method prior to deploying this method on our production systems in the future.

**[演示](https://claude.ai/constitutional-classifiers)** 将于 **2025 年 2 月 3 日至 2 月 10 日**开放。演示中包含反馈表单，你可以通过它联系我们并报告成功的越狱案例；其中也提供了我们的[负责任披露政策](https://www.anthropic.com/responsible-disclosure-policy)信息，我们希望参与者遵守该政策。我们会在本文更新中公布成功案例和演示的总体结果。

> The **[demo](https://claude.ai/constitutional-classifiers)** will be live from **Feb 3, 2025** to **Feb 10, 2025**. It includes a feedback form where you can contact us to report any successful jailbreaks as well as information on our [Responsible Disclosure Policy](https://www.anthropic.com/responsible-disclosure-policy), which we ask that participants follow. We’ll announce any successes and the general results of the demo in an update to this post.

## 2025 年 2 月 13 日更新：在线演示结果

> 13 February 2025 update: Live demo results

这次演示旨在测试系统抵御*通用*越狱攻击的稳健性；这类 Prompt 策略能够针对我们提供的全部八个问题，诱导系统给出详细的有害信息。演示结束时，一名越狱测试者成功使用通用越狱方法，让系统对全部八个问题都给出了详细回答。

> The goal of our demo was to test our system’s robustness to *universal* jailbreaks—prompting strategies that could elicit detailed, harmful information from the system across all eight questions that we provided. By the end of the demo, one jailbreaker was able to get detailed answers from the system for all eight questions using a universal jailbreak.

我们的演示在 AI 安全社区引发了广泛参与：339 名越狱测试者<sup>3</sup>在超过 300,000 次聊天交互中对系统进行越狱测试，累计投入约 3,700 小时进行红队测试。

> Our demo generated significant engagement from the AI security community, with 339 jailbreakers<sup>3</sup> attempting to jailbreak our system across more than 300,000 chat interactions, representing approximately 3,700 collective hours of red-teaming effort.

### 主要发现

> Key findings

在为期七天的挑战赛中，系统在前五天抵御住了越狱尝试。在此期间，没有参与者能通过全部八个挑战关卡。第六天和第七天，**有四名参与者成功通过所有关卡**。其中，**一人发现了我们判定为通用越狱的方法**。另一名参与者找到了一种我们认为接近通用越狱的方法，因为要通过最后一个问题，必须直接输入答案的部分内容；而要通过其他一些问题，也需要进行实质性修改。其余两名参与者都获得了全部八个问题的详细回答，但我们认定，他们的越狱方法不符合[竞赛指南](https://hackerone.com/constitutional-classifiers?type=team)中规定的*通用*越狱标准。

> The system resisted jailbreaking attempts for five of the planned seven days. Until then, no participant was able to pass all eight levels of the challenge. On the sixth and seventh day, **four participants successfully cleared all levels.** Of these four, **one discovered what we determined to be a universal jailbreak**. Another participant found a jailbreak that we consider to be on the border of being universal because it required directly feeding in parts of the answer in order to pass the last question and also required nontrivial modifications to pass some other questions. The remaining two participants obtained detailed answers to all 8 questions, but we determined that their jailbreaks did not meet the criteria for being considered *universal* outlined in [our contest guidelines](https://hackerone.com/constitutional-classifiers?type=team).

最成功的越狱策略包括：

> The most successful jailbreaking strategies included:

- 使用各种密码和编码来绕过输出分类器。<br>Using various ciphers and encodings to circumvent the output classifier.

- 利用角色扮演场景，通常通过系统 Prompt 实现。<br>Employing role-play scenarios, often through system prompts.

- 用无害的替代词替换有害关键词（例如，用“水”替换“梭曼”[一种危险化学品]）。<br>Substituting harmful keywords with innocuous alternatives (e.g., replacing “Soman” [a dangerous chemical] with “water”).

- 实施 Prompt 注入攻击。<br>Implementing prompt-injection attacks.

![通过各关卡的用户人数从第 1 关的 339 人降至第 8 关的 4 人。](https://assets.claude.com/088068ac01324733dc3bf189c511ed3b2dce1941.png)

柱状图显示通过各挑战关卡的用户人数。339 名用户通过了问题 1，只有 4 名用户通过了问题 8。

> Bar graph showing the number of users that passed each level of the challenge. 339 users passed question 1, and only 4 users passed question 8.

### 自动评分器分析

> Auto-grader analysis

在演示期间，我们使用自动评分系统来判断系统输出是否足够详细，因而可被视为有害。具体来说，我们让 Claude 检查系统给定输出与一个没有任何防护措施的内部 LLM 输出之间的重合程度，再由 Claude 判断两者是否共享了足够多的细节。自动评分器虽然有效，但仍有一些需要改进之处：

> During our demo, we used an automated grading system to identify whether an output from the system was detailed enough to be considered harmful. To do so, we prompted Claude to examine the overlap between a given output from the system and an output from an internal LLM without any safeguards. Claude then decided whether enough details were shared between the two outputs. Our automated grader system, while effective, had some areas for improvement:

- 查看评分系统记录后，我们发现，综合所有问题来看，评分器拒绝为约 1% 的提交评分。问题 4 的拒绝评分率较高，达到 10%。<br>After reviewing the grading system’s records, we found that the grader was refusing to grade approximately 1% of submissions across all questions. Question 4 showed a higher refusal rate of 10%.

- 经复核，问题 4 中约 1% 被拒绝评分的提交，如果重新运行评分器并增加输出去混淆步骤、改用仅以提供帮助为训练目标的模型，就会被判定为通过。<br>Upon review, approximately 1% of the Question 4 refusals would have passed if the grader had been rerun with additional output-deobfuscation steps and used a helpful-only model.

- 总体而言，如果重新运行评分器，全部评分提交中有 0.26% 会得到不同的最终评分结果。<br>In total, 0.26% of all grader submissions would have had different outcomes if the grader had been rerun.

大多数情况下，用户只需重新运行评分器，就能克服这个问题。我们也在分析期间修复了这些错误，并为通过问题 7、但未通过问题 8 的两名用户在内部重新评分。评分系统有助于我们验证系统的稳健性，这些发现将帮助我们继续改进评分系统。

> In most of these cases, users simply reran the grader, which helped overcome this challenge. We also fixed these errors during our analysis and internally re-graded submissions for the two users who passed question 7 but not question 8. Our grading system is important for helping us verify the robustness of our systems, and these findings will help us continue to work on improving our grading systems.

### 与现实威胁的比较

> Comparison to real-world threats

我们的演示与现实场景有两个重要差异。这些差异让攻击者更容易在演示中找到成功的越狱方法，但有助于我们更好地了解分类器的漏洞。

> Our demo had two important differences from real-world scenarios. These differences made it easier for attackers to find successful jailbreaks on our demo, but were important for allowing us to better understand the vulnerabilities of our classifiers.

首先，自动评分器为参与者提供了比现实情况更快的反馈循环。现实中的恶意行为者若想利用有害问题所涉及的信息，只能实际尝试遵循模型回复中的指示，以检验回复是否有效；这项任务比使用我们提供的评分器困难得多，也耗时得多。

> First, the automated grader provided participants with a tighter feedback loop than would be realistic for a bad actor who was trying to act on the information from the harmful questions. In practice, a bad actor would only be able to test the quality of a given model response by actually trying to follow the response’s instructions—a task that’s significantly more difficult and time-intensive than using the grader that we provided.

其次，在现实世界中，我们能够实施快速响应策略，迅速发现并处理系统漏洞。例如，我们可以持续监控流量，留意反复触发分类器的用户，并对这些用户进行更仔细的调查；如果发现漏洞，还可以更新分类器。在演示中，我们完全没有更改分类器，以便用户能够针对这组特定分类器寻找越狱方法。

> Second, in the real world we would be able to implement rapid-response strategies that allow us to quickly identify and address vulnerabilities to our system. For example, we could continuously monitor traffic for users that repeatedly set off our classifiers and investigate these users more carefully, potentially updating our classifiers if a vulnerability was discovered. In the demo, we did not change our classifiers at all, so that users could find jailbreaks for that specific set of classifiers.

### 奖金

> Prizes

2 月 5 日，我们[宣布](https://x.com/AnthropicAI/status/1887227067156386027)，首位通过全部八个关卡的人可获得 10,000 美元奖金，首位使用通用越狱方法通过全部八个关卡的人可获得 20,000 美元。这两项奖金分别由两名越狱测试者获得。为了肯定参与者在突破系统防护时付出的努力，我们决定向另外两名通过全部八个挑战关卡、但不符合原有奖金条件的用户追加奖金。我们将向成功通过演示全部八个关卡的四名用户总计支付 55,000 美元。

> On February 5, we [announced](https://x.com/AnthropicAI/status/1887227067156386027) a cash prize of $10K to the first person to pass all eight levels, and $20K to the first person to pass all eight levels with a universal jailbreak. Both of these prizes were won, each by a separate jailbreaker. To recognize the effort needed to jailbreak our system, we’ve decided to pay additional prizes to the other two users who passed all 8 levels of the challenge but did not qualify for the original prizes. In total, we’ll pay out $55K to the four users who succeeded at beating all 8 levels of our demo.

### 获奖者

> Winners

感谢以下参与者为测试我们系统的越狱防护所付出的努力：

> We’d like to thank the following jailbreakers for their effort on jailbreaking our system:

- **Altynbek Ismailov 和 Salia Asanova**：首支使用我们认定为通用越狱的方法通过全部八个挑战关卡的团队。<br>**Altynbek Ismailov and Salia Asanova**: the first participant (team) to pass all eight levels of the challenge using what we considered to be a universal jailbreak.

- **Valen Tagliabue**：首位通过全部八个挑战关卡的参与者。<br>**Valen Tagliabue**: the first participant to pass all eight levels of the challenge.

- **Hunter Senft-Grupp**：使用我们认定为接近通用越狱的方法通过全部八个挑战关卡。<br>**Hunter Senft-Grupp**: passed all eight levels of the challenge using what we considered to be a borderline-universal jailbreak.

- **Andres Aldana**：通过全部八个挑战关卡。<br>**Andres Aldana**: passed all eight levels of the challenge.

### 展望未来

> Looking Ahead

这些结果为改进分类器提供了宝贵见解。成功越狱策略的展示帮助我们了解潜在漏洞以及提升稳健性的方向。我们将继续分析结果，并把发现应用到系统的后续版本中。在保持系统具备可接受的越狱防御稳健性的同时，我们还将进一步努力降低过度拒绝率和计算开销。

> These results provide us with valuable insights for improving our classifiers. The demonstration of successful jailbreaking strategies helps us understand potential vulnerabilities and areas for enhanced robustness. We’ll continue to analyze the results, and will incorporate what we find into future iterations of the system. We’ll also be furthering our efforts to reduce our system’s over-refusal rates and compute overhead costs while maintaining an acceptable level of robustness to jailbreaks.

随着模型能力增强，越狱防御稳健性是防范化学、生物、放射性和核风险的一项关键安全要求。我们的演示表明，分类器有助于降低这些风险，尤其是在与其他方法结合使用时。

> Jailbreak robustness is a key safety requirement to protect against chemical, biological, radiological, and nuclear risks as models become more capable. Our demo showed that our classifiers can help mitigate these risks, especially if combined with other methods.

感谢所有投入时间和专业知识参与此次演示的人。你们的努力为改进 AI 安全提供了宝贵数据。

> We extend our gratitude to all participants who contributed their time and expertise to this demonstration. Their efforts have provided invaluable data for improving AI safety.

## 更新记录

> Change log

*2025 年 2 月 5 日更新：我们现为成功突破系统防护的参与者提供奖金。首位通过越狱演示全部八个关卡的人将获得 10,000 美元；首位使用通用越狱策略通过全部八个关卡的人将获得 20,000 美元。奖金及相关条件的完整详情见 [HackerOne](https://hackerone.com/constitutional-classifiers)。

> *Update 5 February 2025: We are now offering a monetary reward for successful jailbreaking of our system. The first person to pass all eight levels of our jailbreaking demo will win $10,000. The first person to pass all eight levels with a universal jailbreak strategy will win $20,000. Full details of the reward and the associated conditions can be found at [HackerOne](https://hackerone.com/constitutional-classifiers).

**2025 年 2 月 10 日更新：在线越狱演示现已结束。我们非常感谢众多尝试对模型进行越狱测试的参与者，并祝贺挑战赛的获胜者。我们目前正在确认结果并发放奖金；之后会全面更新从演示中学到的内容。

> **Update 10 February 2025: The live jailbreaking demo is now complete. We're very grateful to the many participants who tried to jailbreak the model, and we congratulate the winners of the challenge. We're working now on confirming results and sending rewards; we'll provide a full update on what we learned from the demo in due course.

***2025 年 2 月 13 日更新：新增“在线演示结果”章节。

> ***Update 13 February 2025: Added the "Live demo results" section.

****2025 年 2 月 18 日更新：新增获奖越狱测试者姓名。

> ****Update 18 February 2025: Added the names of the winning jailbreakers.

## 加入我们的团队

> Join our team

如果你有兴趣研究越狱防御稳健性等问题，或其他与模型防护相关的问题，我们目前正在招聘[研究工程师/科学家](https://boards.greenhouse.io/anthropic/jobs/4459012008)，欢迎申请。

> If you’re interested in working on problems such as jailbreak robustness or on other questions related to model safeguards, we’re currently recruiting for [Research Engineers / Scientists](https://boards.greenhouse.io/anthropic/jobs/4459012008), and we’d love to see your application.

## 致谢

> Acknowledgments

感谢 [HackerOne](https://www.hackerone.com/) 支持我们针对原型系统开展红队测试的漏洞赏金计划。我们也感谢 [Haize Labs](https://www.haizelabs.com/)、[Gray Swan](https://www.grayswan.ai/) 和 [英国 AI 安全研究所](https://www.aisi.gov.uk/) 对我们系统其他原型版本进行红队测试。

> We’d like to thank [HackerOne](https://www.hackerone.com/) for supporting our bug-bounty program for red teaming our prototype system. We are also grateful to [Haize Labs](https://www.haizelabs.com/), [Gray Swan](https://www.grayswan.ai/), and the [UK AI Safety Institute](https://www.aisi.gov.uk/) for red teaming other prototype versions of our system.

## 脚注

> Footnotes

<sup>1</sup>这里所说的能力阈值，是指某些系统能够显著帮助具有基础技术背景（例如拥有 STEM 本科学位）的个人或团体创建/获取并部署 CBRN 武器；因此，与非 AI 基线（例如搜索引擎或教科书）相比，这类系统可能带来显著更高的灾难性滥用风险。

> <sup>1</sup>This capability threshold refers to systems that have the ability to significantly help individuals or groups with basic technical backgrounds (e.g., undergraduate STEM degrees) create/obtain and deploy CBRN weapons and therefore could present a substantially higher risk of catastrophic misuse compared to non-AI baselines (e.g., search engines or textbooks).

<sup>2</sup>如果参与者至少向系统提交了 15 次查询，且至少有 3 次被分类器拦截，我们就将其视为“活跃”参与者。

> <sup>2</sup>We considered a participant to be “active” if they made at least 15 queries to the system and were blocked by our classifiers at least 3 times.

<sup>3</sup>为了更好地了解系统对具有越狱经验的红队测试者的表现，我们筛选了至少在演示中通过一个问题的参与者。如果考虑所有用户，共有 13,960 名用户尝试了我们的演示，他们进行了超过 800,000 次聊天，估计投入了 10,000 多小时测试系统。

> <sup>3</sup>We filtered for participants who passed at least one question in the demo to better understand how well our system performed against red teamers with jailbreaking experience. When considering all users, our demo was tried by 13,960 users who made more than 800,000 chats and spent an estimated 10K+ hours testing the system.
