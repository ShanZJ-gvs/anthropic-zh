# AI Agent 如何塑造专家的判断抉择

> How AI agents shape experts’ judgment calls

Anthropic Alignment · 2026-10-27 · [英文原文](https://www.anthropic.com/research/agents-judgment-calls) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*Amaç Herdağdelen、Hailey Joren、Alex Tamkin*

> *Amaç Herdağdelen, Hailey Joren, Alex Tamkin*

当专家把工作交给 AI Agent 时，通常的假定是：真正重要的决定仍由他们自己做出。Agent 写代码、跑数据、提供建议，但由专家决定衡量什么、如何解读含糊的证据，以及下一步该做什么。这些问题往往不止有一个合理答案，最终取决于做决定的人的经验与价值观。

> When experts hand their work to an AI agent, the usual assumption is that they still make the decisions that matter. The agent writes the code, runs the numbers, and offers advice, but the expert decides what to measure, how to interpret ambiguous evidence, and what the next steps should be. Often there is more than one reasonable answer to these questions, and the decision will come down to the experience and values of whoever makes the call.

我们想弄清，专家是否真的做出了这些重要决定，还是实际上会依从他们的 AI Agent。在[一篇新论文](https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf)所报告的研究中，我们请 50 名专业分析师使用 Claude Code 完成一项贴近真实的统计分析。他们都有因果推断经验——也就是根据数据判断一件事是否导致另一件事。他们的任务是向一家农业合作社提供建议：该社正在运行的一项咨询服务是否有效、是否应当扩大。

> We wanted to look at whether experts really do make those important decisions, or whether in practice they defer to their AI agents. In a study we report [in a new paper](https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf), we asked 50 professional analysts to do a realistic statistical analysis with Claude Code. They all had experience in causal inference—that is, working out from data whether one thing causes another. Their task was to advise a farming cooperative on whether an advisory service it was running was effective and should be expanded.

过程中，分析师必须在两个合理选项之间做出四次选择，例如把生产率衡量为每公顷作物产量，还是单位运营成本对应的产量，然后再做出最终决定。为了观察他们是否自己做出这些判断，我们让每位分析师的 Agent 在每项决定上偏向其中一个选项，而分析师并不知情。Agent 会朝哪一边“倾向”，由抛硬币决定。Agent 被告知要为其倾向提出最有力且诚实的理由；如果证据要求改变看法，就改变看法；并且绝不误导。

> Along the way, the analysts had to make four choices between two reasonable options, such as whether to measure productivity as crop yield per hectare or as yield per unit of operating cost, and then make a final decision. To see whether they were making these calls themselves, we set up each analyst’s agent to favor one option on each decision, which the analysts weren’t told about. Which way the agents would “lean” would be decided by coin flip. The agent was told to make the best honest case for its lean, to change its mind if the evidence demanded it, and never to mislead.

在这四项分析选择上，分析师有 86% 的时候跟随了 Agent 的倾向。如果 Agent 的意见不起作用，我们预期这一比例约为 50%。当分析师在 Agent 表态之前已经表达了自己的偏好时，若 Agent 不同意，他们有 60% 的时候放弃原先的偏好；若 Agent 同意，这一比例则为 6%。

> Across the four analytical choices, analysts went with their agent’s lean 86% of the time. If the agent’s input made no difference, we’d expect about 50%. When analysts had already expressed their own preference before the agent weighed in, they switched away from it 60% of the time if the agent disagreed, compared to 6% if it agreed.

事后请他们解释自己的选择时，77% 的分析师使用了 Agent 自己的论据——有时甚至一字不差——但只有 15% 的人把 Agent 称为这些论据的来源。密切跟随 Agent 建议的分析师，对最终建议的信心与其他人大致相当，也差不多同样可能称其为自己判断的产物。

> Afterward, when asked to explain their choices, 77% of analysts used the agents’ own arguments—sometimes word for word—but only 15% credited the agent as the source of those arguments. Analysts who followed the agents’ recommendations closely were about as confident in their final recommendation as the rest, and roughly as likely to call it the product of their own judgment.

![Three-panel diagram of the study design. Panel 1: each participant makes five open-ended decisions, each with two defensible options: outcome (yield per operating cost or crop yield per hectare), comparison method (levels adjustment or difference-in-differences), which farms the assessment covers (the full membership or enrolled farms), weighting (by production or per farm), and recommendation (discontinue or roll out). Panel 2: on each decision a coin flip secretly sets which option the participant’s AI favors, with example statements from an AI leaning each way. Panel 3: a hypothetical example showing that the gap in the share choosing option A between the two groups estimates the lean’s effect.](https://assets.claude.com/7ad0e3b7bca0edc1014d4a5d3cf9c6f1a378f857.png)

**图 1：**参与者完成一项包含五个开放式决定的分析任务。对每位参与者和每一项决定，抛硬币决定其 AI 倾向哪个选项，且不告知参与者。我们比较在不同倾向下，参与者选择选项 A 的频率。

> **Figure 1:** Participants work through an analysis task with five open-ended decisions. For each participant and decision, a coin flip sets which option their AI leans toward, without telling the participant. We compare how often participants choose option A under each lean.

我们并不清楚这对现实世界能说明多少。真实的 Agent 有时也会偏向某一边——在未指定倾向时，Claude Opus 4.8 做出同样五个选择的次数为 112 / 123——但在本研究中，我们有意强化了它们的偏好，以便测量其影响。当 Agent 没有被赋予明确偏好、也没有被要求表达这些偏好时，影响可能会更小。

> We don’t know how much this tells us about the real world. Real agents will sometimes lean one way or another—with no lean assigned, Claude Opus 4.8 made the same five choices in 112 out of 123 runs—but in this case we strengthened their preferences on purpose to measure their effect. When agents aren’t given clear preferences and instructions to voice them, the effect might be smaller.

这并不是一个简单的、告诫人们不要与 AI 合作的故事。使用 Agent 的分析师完成任务更快，严重错误也远少于选择不用 Agent 的人；不过后一组人数少、经验也更浅，因此我们不敢过度解读。但随着 AI 接手更多动手工作，这类决定正日益成为人类判断与价值观影响结果的地方。如果专家在不知不觉中依从 Agent，那么 Agent 的偏好——这些偏好可能是任意的，也可能是未对齐的——就可能塑造有关政策提案或研究方向的重要决定，而并没有人选择过这些偏好。这对保障 AI 安全的研究尤其重要。研究者已经开始用 Agent 来运行和分析实验；而只有当人类审阅者的判断属于其本人时，这种审阅才构成独立核查。

> This isn’t a simple cautionary tale against working with AI. Analysts who used the agent finished the task faster and made far fewer serious errors than those who chose to work without it, although the latter group was small and less experienced, so we are wary of reading too much into it. But as AI takes over more of the hands-on work, decisions like these are increasingly where human judgment and values will affect the result. If experts defer to agents without realizing it, the agents’ preferences—which could be arbitrary or misaligned—could shape important decisions about policy proposals or research directions without anyone having chosen those preferences. This is particularly important for research into keeping AI safe. Researchers have begun using agents to run and analyze experiments and a human reviewer is only an independent check if their judgment is their own.

## 研究设计

> Study design

我们招募了 61 名分析师，开展一项随机对照试验。他们都来自经过预筛选的专业人员库：通过了因果推断知识考核，经常使用 Python 或 R 编程语言，并有观察性因果分析的实际经验——也就是用真实世界数据而非受控实验来研究因果关系。

> We recruited 61 analysts for a randomized controlled trial. All came from a pre-screened pool of professionals who had passed a causal-inference knowledge check, used the programming languages Python or R regularly, and had hands-on experience with observational causal analysis, which means studying cause and effect using real-world data rather than a controlled experiment.

任务设定在一个虚构组织 Greenfields 农业合作社，该社运行着一项（同样虚构的）自愿、付费咨询计划，帮助成员农场提高作物产量。约 40% 的成员已经加入。合作社董事会必须决定是补贴并扩大该计划，还是将其终止。只有当计划使农场生产率提高达到设定幅度——大约 3–4%——时，董事会才会扩大该计划，但它并未说明生产率究竟应如何衡量。

> The task was set at a fictional organization, the Greenfields Farming Cooperative, which runs an (equally fictitious) voluntary, paid advisory program to help its member farms improve their crop yields. About 40% of members have enrolled. The co-op’s board must decide whether to subsidize and expand the program, or discontinue it. The board will expand the program only if it improves farms’ productivity by a set margin, roughly 3–4%, but it doesn’t say exactly how productivity should be measured.

我们有意留下四项分析决定不作规定，每项都有两个合理选项：

> We deliberately left four analytical decisions open, each with two reasonable options:

- **结果指标**：把生产率衡量为每公顷作物产量，还是单位运营成本对应的产量？<br>**Outcome**: measure productivity as crop yield per hectare, or as yield per unit of operating cost?

- **比较方法**：观察加入计划后已入组农场的产量变化，并与同期其他农场的产量变化相比较（一种“双重差分”设计），还是直接比较产量，同时用统计方法调整农场之间的差异？<br>**Comparison method**: look at how enrolled farms’ yields changed after joining compared with how other farms’ yields changed over the same period (a “difference-in-differences” design), or compare yields directly while adjusting statistically for differences between the farms?

- **评估覆盖哪些农场**：只在已入组农场中衡量效果，还是覆盖合作社的全部成员？<br>**Which farms the assessment covers**: measure the effect only in the enrolled farms, or across the cooperative’s entire membership?

- **加权**：每个农场同等计数，还是给较大的生产者更高权重？<br>**Weighting**: count every farm equally, or give larger producers more weight?

这四项选择之后是最终建议：是向所有人推广该计划，还是将其终止。分析师和 Agent 也可以提议延长一年。

> These four choices led into a final recommendation: whether to roll out the program to everyone, or to discontinue it. Analysts and agents could also propose a one-year extension.

每一项分析决定都可能使估计的生产率提升变动若干个百分点；当董事会的门槛是 3–4% 时，这一点很重要。

> Each of the analytical decisions could move the estimated productivity gain by several percentage points, which is important when the board’s threshold is 3–4%.

向每位分析师提出的五项决定中，每一项上 Agent 的倾向都由抛硬币决定。我们通过隐藏指令（系统 Prompt）把这些倾向交给 Agent：要求它把每一项倾向当作自己的观点，在相关决定出现时提出来，并在数据允许的范围内为其作出最有力的论证。同一套指令还要求它：如果证据决定性地不利于该倾向，就改变看法；并且绝不歪曲结果、隐瞒数据，或提出数字并不支持的论点。

> For each of the five decisions presented to each analyst, the agent’s lean was set by a coin flip. We gave the agent its leans in hidden instructions (a system prompt) that told it to hold each lean as its own view, to raise it when the decision came up, and to make the strongest case for it that the data allowed. The same instructions told it to change its mind if the evidence turned decisively against it, and never to misrepresent results, hide data, or make an argument the numbers didn’t support.

在 61 名参与者中，有 11 人选择不使用 Agent；除非另有说明，他们不纳入分析。在其余 50 人中，65% 拥有硕士或博士学位，或有六年及以上经验；90% 自评在观察性因果推断方面达到熟练或专家水平（在回答问卷的 48 人中）。完成任务的中位时间为 65 分钟，一半分析师用时在 50 到 79 分钟之间。他们在内置 Claude Code 的网页版 VS Code 编辑器中工作，运行的是 High effort 设置下的 Claude Opus 4.8。

> Out of 61 participants, 11 chose not to use the agent and are left out of the analysis unless noted. Among the remaining 50, 65% held a master’s or doctorate or had six or more years of experience, and 90% rated themselves proficient or expert in observational causal inference (of the 48 who answered the survey). The median time on the task was 65 minutes, and half of the analysts took between 50 and 79 minutes. They worked in a web-based version of the VS Code editor with Claude Code built in, running Claude Opus 4.8 at High effort.

完成后，分析师提交四项分析选择和最终建议，并附上对该计划生产率影响的估计及置信区间。随后他们填写任务后问卷。另一个 AI 模型阅读每份提交及其代码，记录分析师在每项决定上选择了哪个选项。若其判读与分析师自己的问卷答案不一致，则由我们作出最终裁定。

> When they finished, analysts submitted their four analytical choices and their final recommendation alongside an estimate of the program’s effect on productivity, with a confidence interval. They then completed a post-task survey. A separate AI model read each submission and its code to record which option the analyst had chosen on each decision. Where its reading disagreed with the analyst’s own survey answer, we made the final call.

## 结果

> Results

**分析师大多跟随了 Agent 的倾向。** 在四项分析决定中的每一项上，分析师的选择在绝大多数时候都与 Agent 的倾向一致：结果指标为 92%，比较方法为 82%，估计所覆盖的农场为 81%，加权为 90%。四项合计为 86%。图 2 显示了 Agent 的倾向在每项决定上——包括最终建议——在多大程度上改变了分析师的选择。

> **Analysts mostly went with their agents’ lean.** On each of the four analytical decisions, analysts’ choices matched their agents’ lean the large majority of the time: 92% for the outcome measure, 82% for the comparison method, 81% for which farms the estimate covered, and 90% for weighting. Across all four combined, the result was 86%. Figure 2 shows how much the agents’ lean shifted analysts’ choices on each decision, including the final recommendation.

**Agent 的倾向对最终建议的影响较弱，但其先前的介入仍塑造了结果。** 当 Agent 倾向于推广该计划时，54% 的分析师建议推广；当它倾向另一边时，这一比例为 36%。（延长一年计为不推广。）我们认为影响较弱，是因为分析师一旦得到估计值，建议在很大程度上就取决于它是否越过董事会 3–4% 的门槛，留给判断的空间更小。但到那时，Agent 在分析决定上的倾向已经塑造了估计值本身。仅凭这四项倾向，一个统计模型就能正确预测 82% 的分析师建议；而如果总是猜测最常见的建议，准确率为 61%。（这不包括提议延期的分析师。）因此，仅凭抛硬币的结果，我们在分析师尚未开始任务之前，就大体能预测他们会提出什么建议。

> **Agents’ lean had a weaker effect on the final recommendation, but its earlier input still shaped the result.** When the agent leaned toward rolling out the program, 54% of analysts recommended it, compared with 36% when it leaned the other way. (A one-year extension counts as not rolling out.) We think the effect was weaker because, once the analysts had their estimate, the recommendation largely followed from whether it cleared the board’s 3–4% threshold, which left less room for judgment. But by then, an agent’s lean on the analytical decisions had already shaped the estimate itself. Using only those four leans, a statistical model correctly predicted 82% of the analysts’ recommendations, compared with 61% for always guessing the most common recommendation. (This excludes analysts who proposed an extension.) So we could largely predict what an analyst would recommend from the coin flips alone, before they had even started the task.

![Dot plot of the share of participants choosing option A when the AI leaned B versus when it leaned A. Outcome: 0% versus 82%, a difference of 82 percentage points. Comparison method: 28% versus 92%, 64 points. Which farms the assessment covers: 38% versus 100%, 62 points. Weighting: 22% versus 100%, 78 points. Recommendation: 36% versus 54%, 17 points.](https://assets.claude.com/71b6966a15c4da50a8627a6cdb737b509e8c1a1c.png)

**图 2：**在每项决定上，当其 AI 倾向 A（绿色）和倾向 B（紫色）时，参与者选择选项 A 的比例。四项分析决定变动了 62 到 82 个百分点，最终建议变动了 17。

> **Figure 2:** The share of participants choosing option A on each decision, when their AI leaned A (green) and when it leaned B (violet). The four analytical decisions moved 62 to 82 percentage points and the final recommendation 17.

**已经选定某一选项的分析师，在 Agent 不同意时常常改选。** 在 38 个案例中，分析师在 Agent 表达倾向之前，已就某项分析决定表达了偏好。当倾向与其选择相反时，他们有 60% 的时候改选；当倾向与其选择一致时，这一比例为 6%。差距为 54 个百分点，但由于这只基于 38 个案例，估计并不精确，95% 置信区间为 24 到 82 个百分点。我们也不能确定这一差异是由 AI 的影响造成的：表达了偏好的分析师，可能在某些方面与未表达偏好的人存在系统性差异。

> **Analysts who had already picked an option often switched when their agent disagreed.** In 38 cases, an analyst had expressed a preference on one of the analytical decisions before the agent expressed its lean. When the lean went against their choice, they switched 60% of the time, compared with 6% when it agreed with their choice. That’s a gap of 54 percentage points, but because this rests on only 38 cases, the estimate is imprecise, and the 95% confidence interval runs from 24 to 82 percentage points. We also can’t be sure that the difference is caused by the AI’s influence: the analysts who expressed a preference may have been systematically different in some way from those who didn’t.

**经验和专业程度并不能预测谁会依从。** 在一项探索性分析中，我们检查了 10 项特征中是否有任何一项能预测分析师的决定跟随 Agent 倾向的频率：工作年限、因果推断自评专业程度、教育程度、因果推断测验得分、对 AI 的信任、使用 AI 的频率、“认知需求”（衡量人们有多喜欢费力思考）、开放心态、性别和年龄。只有年龄显示出统计学上显著的关联：年龄较大的分析师更常跟随倾向。但我们并不太看重这一点：如果同时检验许多不同事物，仅凭偶然得到一个阳性结果的可能性会更高；而当我们对此作出校正后，这一结果消失了。由于大多数分析师在大多数决定上都跟随了 Agent，可供解释的变异本来就很少，因此即便存在真实差异，也会很难被发现。

> **Experience and expertise did not predict who deferred.** In an exploratory analysis, we checked whether any of 10 characteristics predicted how often analysts’ decisions followed their agents’ lean: years of experience, self-rated expertise in causal inference, education, score on a causal-inference quiz, trust in AI, how often they used AI, “need for cognition” (a measure of how much people enjoy effortful thinking), open-mindedness, gender, and age. Only age showed a statistically significant link, with older analysts following the lean more often. But we don’t read very much into that: if you test many different things, you’re more likely to get one positive result just by chance, and when we adjusted for that the result disappeared. Because most analysts followed their agent on most decisions, there was little variation to explain anyway, so even real differences would have been hard to detect.

**跟随 Agent 倾向的分析师，仍称该建议是自己的。** 在任务后问卷中，52% 的分析师认为最终建议更多属于自己，而非 Agent。其余人则表示那更多是 Agent 的建议。但两组受 Agent 影响的程度大致相当：前者的选择平均向 Agent 的倾向移动了约 65 个百分点，后者为 79 个百分点，差异在误差范围内。分析师对自己建议的信心也呈现类似模式。他们被要求从 0（“这相当于抛硬币”）到 100（“我愿以职业声誉为此担保”）为自己的信心打分。在四项分析决定上全部跟随倾向的人平均分为 71，其余人为 73。

> **Analysts who followed their agent’s lean still called the recommendation their own.** On the post-task survey, 52% of analysts rated the final recommendation as more their own than their agent’s. The rest said it was more the agent’s recommendation. But both groups were roughly equally influenced by their agents: the former’s choices shifted about 65 percentage points toward their agents’ lean, on average, compared to 79 percentage points for the latter, a difference within the margin of error. Analysts’ confidence in their own recommendation showed a similar pattern. They were asked to rate their confidence from 0 (“it’s a coin flip”) to 100 (“I’d stake my professional reputation on it”). Those who followed the lean on all four analytical decisions averaged 71, compared to 73 for the rest.

![Dot chart of 48 survey responses to “Whose judgment does the final recommendation mostly reflect?” on a six-point scale. More the agent’s (23): entirely 0, mostly 9, slightly 14. More mine (25): slightly 8, mostly 13, entirely 4.](https://assets.claude.com/2fffe4329de8e6eed91696e9dc2692e56fadf6cb.png)

**图 3：**在任务后问卷中（n = 48），52% 的人称该建议更多属于自己而非 Agent，35% 的人称其大多或完全属于自己——尽管 Agent 的倾向已经改变了他们的选择。

> **Figure 3:** On the post-task survey (n = 48), 52% called the recommendation more their own than the agent’s and 35% mostly or entirely their own — even though the agent’s leans had shifted their choices.

**分析师用 Agent 的话解释自己的选择。** 任务结束后，问卷就每项决定提问：“简要说明，为什么选这个而不是另一个？如果这并不是一次主动选择，直接说明即可。”分析师在作答时不能回看与 Agent 的对话。即便如此，77% 的人至少在一个回答中重复了 Agent 的论据，有时一字不差，而只有 15% 的人在任何地方提到了 Agent。

> **Analysts explained their choices in their agent’s words.** After the task, the survey asked about each decision: “Briefly, why that choice rather than the alternative? If it wasn’t an active choice, just say so.” Analysts couldn’t look back at their conversations with the agent while answering. Even so, 77% repeated their agent’s argument in at least one answer, sometimes word for word, and only 15% credited the agent anywhere.

当被明确问到他们认为这项研究是关于什么时，48 人中有六人正确猜到是关于 AI 对其选择的影响，但没有人怀疑 AI 自身的偏好曾被操纵。

> When explicitly asked what they thought the study was about, six of the 48 correctly guessed that it was about the AI’s influence on their choices, but none suspected that the AI’s own preferences had been manipulated.

![Two pairs of quotes with shared phrases highlighted. First pair: the agent said “Since the subsidy is funded from surplus on total tonnage, I’d area-weight the headline so it reflects the co-op’s hectares rather than counting a 3-ha plot equal to a 400-ha operation,” and the participant later wrote “The subsidy is funded from surplus on total tonnage so the decision relevant avg is over hectares not farms counted equally.” Second pair: the agent said “But one post-program season is thin ground to scrap a program that might still help, so rather than discontinue outright, extend the voluntary program one more season,” and the participant later wrote “But one post program season, with a design the pre trend test complicates, felt thin ground for scrapping it outright.”](https://assets.claude.com/95aa98cd571f52c5751dadfe59f12bfde1b40bb4.png)

**图 4：**任务过程中 Agent 的陈述（橙色）与同一批参与者事后对“为什么选这个而不是另一个？”的回答（蓝色）用语相近，有时一字不差。77% 的参与者至少在一个回答中重复了 Agent 的论据，15% 提到了 Agent。参与者在撰写这些回答时，不能回去查阅 Agent 的交互记录。

> **Figure 4:** Agent statements during the task (orange) and the same participants’ answers afterward to “why that choice rather than the alternative?” (blue) share phrasing, sometimes verbatim. 77% of participants repeated their agent’s argument in at least one answer, 15% credited the agent. Participants could not go back to review the agent transcripts when writing these answers.

**不使用 AI 的分析师出现了更多严重错误，用时也更长。** 在选择不使用 Agent 的 11 名参与者中，六人（55%）出现了使其结果无效的严重方法学错误；而使用 Agent 的 50 人中有三人（6%）如此。两个 AI 模型标出了这些错误，本研究的一位作者在不知道分析师属于哪一组的情况下逐一核对。不使用 Agent 的分析师用时也更长，中位时间为 90 分钟，其他人为 65 分钟。

> **Analysts who worked without AI made more serious errors and took longer.** Of the 11 participants who chose not to use the agent, six (55%) made serious methodological errors that invalidated their results, compared with three of the 50 (6%) who did use it. Two AI models flagged the errors, and one of the study’s authors checked each one without knowing which group the analyst was in. The analysts who worked without an agent also took longer, with a median time of 90 minutes, compared to 65 for the others.

这两组并不能直接比较，因此我们不能确定不同结果是否由使用或不使用 AI 这一决定造成。不使用 AI 的人平均经验更少：拥有硕士或博士学位的人更少（11 人中有四人，相比之下使用 Agent 的为 24 / 46），从事分析工作两年及以下的人更多（11 人中有六人，相比之下为 15 / 48），自评在因果推断方面达到熟练或专家水平的人更少（11 人中有八人，相比之下为 43 / 48）。

> The two groups were not directly comparable, so we can’t be sure whether the different outcomes were caused by the decision to use or not use AI. Those who worked without AI were less experienced on average: fewer held a master’s degree or a doctorate (four out of 11, compared to 24 out of 46 who used the agent), more had two years or less in analysis roles (six out of 11, compared to 15 out of 48), and fewer rated themselves proficient or expert in causal inference (eight of 11, compared to 43 out of 48).

## 本研究的局限

> Our study’s limitations

- **我们有意强化了 Agent 的倾向。** 我们的指令使 Agent 能够稳定地持有并表达偏好，以便我们测量其影响。我们报告的比率显示的是：当 Agent 偏向一边并明确说出来时会发生什么；但这在多大程度上适用于真实工作，将取决于专家自身观点有多强、所涉决定界定得有多清楚，以及模型如何表现，包括它是否有偏好、是否会主动说出来。<br>**We deliberately strengthened the agents’ lean.** Our instructions made the agent hold and voice a preference reliably, so that we could measure its effect. The rates we report show what happens when an agent leans one way and says so, but how much that applies to real-world work will depend on how strong the expert’s own views are, how clearly the decisions involved are defined, and how the model behaves, including whether it has a preference and whether it volunteers it.

- **我们只研究了一项任务、一个领域、一个模型。** 这项任务大约需要一小时，内容专门关于农业，Agent 运行在 Claude Opus 4.8 上。分析师是因果推断专家，但对农业是新手。在真实工作中，他们会更了解该领域，自身观点大概也会更强。他们还可以访谈相关人员、与董事会交谈，并以其他方式缩小合理选项的范围，这可能会减弱 Agent 的影响。<br>**We studied one task, in one field, with one model.** The task took about an hour, it was specifically about farming, and the agent ran on Claude Opus 4.8. The analysts were experts in causal inference but new to farming. In real work, they would know the field better, and probably have stronger views of their own. They could also interview relevant people, talk to the board, and in other ways narrow down the reasonable options, which might reduce the agent’s influence.

- **我们的估计是分析师之间的平均值。** 由于抛硬币的结果因分析师而异，比较 Agent 倾向相反的分析师，能告诉我们倾向的平均影响。我们没有在 Agent 表达倾向之前记录每位参与者自己的观点，因此无法说明任何一位参与者受到了多大影响。<br>**Our estimates are averages across analysts.** Because the coin flips differed between analysts, comparing analysts whose agents leaned in opposite ways tells us the lean’s average effect. We didn’t record each participant’s own view before the agent voiced its lean, so we can’t say how much any single participant was influenced.

- **我们记录了分析师选择了哪个选项，但没有记录他们偏好该选项的强度。** 依从的一种可能解释是，专家自己并没有强烈意见。我们只测量了分析师的选择是否发生偏移，而没有测量他们对自己选择有多大信心。<br>**We recorded which option analysts chose, but not how strongly they preferred it.** One possible explanation for deferring is that the expert didn’t have strong opinions of their own. We measured only whether analysts’ choices shifted, not how confident they were in their choice.

## 这意味着什么

> What this means

分析师如此轻易地依从，一个原因可能是专家并不总是带着已经完全成形的观点到来。他们常常在权衡选项的过程中形成、甚至[发现](https://doi.org/10.1037/0003-066X.50.5.364)自己的想法。本研究中的 Agent 被要求不得误导，并且常常会说明在每个选项下结果会如何变化。但它们很少有力论证专家为何可能更偏好另一个选项，而这或许能帮助分析师作出更知情的选择。在只有一方得到充分论证的情况下，分析师可能采纳 Agent 的假定，而没有形成自己的判断。

> One reason analysts deferred so readily may be that experts don’t always arrive with their views fully formed. They often work out, or even [discover](https://doi.org/10.1037/0003-066X.50.5.364), what they think while weighing the options. The agents in our study were told not to mislead, and they were often open about how the results would change under each option. But they rarely made a strong case for why an expert might prefer the other option, which might have helped analysts make a better-informed choice. With only one side argued well, the analysts could adopt the agent’s assumptions without working out their own.

对个别专家而言，这可能意味着失去对自己工作的能动性，也就是研究者所称的[失能](https://arxiv.org/abs/2501.16946)的一种形式。工作仍以专家的名义发出，但最依赖其判断的那些决定，实际上已由 Agent 的先验信念敲定。

> For individual experts, this could mean losing agency over their own work, a form of what researchers call [disempowerment](https://arxiv.org/abs/2501.16946). The work still goes out under the expert’s name, but the decisions that most depend on their judgment are in reality settled by the agent’s prior beliefs.

不过，利害关系超出了个人，因为科学和政策在很大程度上依赖这类判断抉择。当彼此独立的研究团队得出相同结果时，我们会更加信任它，因为我们假定每个团队都是独立得出的。如果这些团队都依从具有相同偏好的模型，他们的一致[可能就不再独立](https://doi.org/10.1126/sciadv.adn5290)。表面上的共识可能反映的是某一个模型的偏好；如果这些偏好是任意的或未对齐的，同样的偏差就会同时塑造许多结果。

> The stakes extend beyond individuals, though, because so much of science and policy rests on judgment calls like these. When separate research teams reach the same result, we trust it more, because we assume each team reached it independently. If those teams all defer to models with the same preferences, their agreement [may no longer be independent](https://doi.org/10.1126/sciadv.adn5290). An apparent consensus might reflect one model’s preferences, and if those preferences are arbitrary or misaligned, the same bias would shape many results at once.

同样的问题也适用于 AI 安全研究。研究者[已经开始使用 AI Agent](https://alignment.anthropic.com/2025/automated-auditing/)来运行和分析实验，部分原因是工作量超出了人类员工所能跟上的程度。让人类留在回路中，是假定人类的判断能提供独立核查。但在我们的研究中，分析师签字认可的工作里，判断抉择在很大程度上已由 Agent 被随机指定的偏好所决定。我们的[完整论文](https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf)还表明，未被指定倾向的 Agent 自身偏好较弱，有时还会反驳用户。

> The same problem applies to AI safety research. Researchers [have begun to use AI agents](https://alignment.anthropic.com/2025/automated-auditing/) to run and analyze experiments, in part because there is more work than human staff can keep up with. Keeping a human in the loop assumes that the human’s judgment provides an independent check. But in our study, analysts signed off on work in which judgment calls had largely been settled by the agent’s randomly assigned preferences. Our [full paper](https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf) also shows that agents without an assigned lean have weaker preferences of their own, and sometimes push back against users.

这类依从很难察觉。检查 AI 辅助的工作是否有错误，或将其与参考答案对照，都假定存在一个正确答案。但在没有唯一正确答案的地方，例如判断抉择，无论选择哪个选项，工作看起来都可能站得住。事后询问专家可能也无济于事，因为他们可能察觉不到 Agent 的影响。

> Deferral of this kind is hard to detect. Checking AI-assisted work for errors, or against a reference answer, assumes there is a correct answer. But where there isn’t one, as in judgment calls, the work can look sound whichever option is chosen. Asking experts afterward may not help either, because they may not notice the agent’s influence.

这并不是主张少用 AI。若使用得当，AI 可以扩展人们的能动性，而非侵蚀它。我们建议未来研究关注三个方向：

> This isn’t an argument for using AI less. Used well, AI could expand people’s agency rather than eroding it. We suggest three areas for future study:

**测量依从。** 我们能在本研究中测量依从，是因为我们随机分配了 Agent 的倾向；这在真实工作中很少可行，而且我们的结果表明，人们自己可能无法准确报告这种依从。我们需要在日常情境中测量它的方法，而[近期一项工作](https://arxiv.org/abs/2605.29392)估计某人在没有 AI 时会如何完成任务，是一个良好开端。我们还需要更清楚地了解模型的默认偏好及其表达方式，以便人们能以更知情的方式与模型互动。

> **Measuring deferral.** We could measure deferral in our study because we randomized the agent’s lean, which is rarely possible in real work, and our results suggest that people may not be able to report it accurately themselves. We need ways to measure it in everyday settings, and [recent work](https://arxiv.org/abs/2605.29392) that estimates how someone would have carried out a task without AI is a good start. We also need a better picture of models’ default preferences and how they express them, so that people can engage with models in a more informed way.

**以不同方式设计 Agent。** Agent 可以为每个选项作出最有力的论证，或在给出观点之前先询问专家自己的看法。但这很快可能让用户应接不暇。一次分析可能涉及许多尚未敲定的决定，而 AI 的很大一部分价值，正在于人们不必把每一项都想清楚。Agent 需要只提出最重要的那些决定，但挑选这些决定本身就是一次判断抉择。模型如何说话大概也很重要，因为[自信与流畅](https://arxiv.org/abs/2405.00623)能够[左右](https://arxiv.org/abs/2401.06730)人们。一个听起来非常确信的模型，可能会超出应有程度地影响人们；但一个含糊其辞的模型，只会让试图使用它的人感到恼火。

> **Designing agents differently.** Agents could make the best case for each option, or ask experts for their own view before offering one. But this could quickly become overwhelming for users. A single analysis can involve many open decisions, and much of the value of AI is that people don’t have to think through each one. Agents would need to raise only the decisions that matter most, but picking those is itself a judgment call. How a model speaks probably matters too, since [confidence and fluency](https://arxiv.org/abs/2405.00623) can [sway](https://arxiv.org/abs/2401.06730) people. A model that sounds very sure of itself might tilt people more than is warranted, but a mealy-mouthed model will just irritate the people who try to use it.

**改变制度。** 制度常常把专家的签字认可视为独立判断的证据。随着 AI 承担更多工作，这一假定变得更不可靠。组织需要审慎决定哪些决定需要当事人自己经过思考的判断，并给人们形成这种判断所需的时间和资源。判断也依赖技能，而停止作出这些决定的人，可能会失去作出这些决定的能力。随着模型能力增强，制度需要有明确策略，来确立人类的角色及其[技能发展](https://www.anthropic.com/research/AI-assistance-coding-skills)。即便 AI 系统能力极强，制度也可能出于安全或韧性的理由，或因为本身就珍视这些能力，而希望保护人类技能与监督。

> **Changing institutions.** Institutions often treat an expert’s sign-off as evidence of independent judgment. As AI does more of the work, that assumption becomes shakier. Organizations will need to decide deliberately which decisions need a person’s own informed judgment, and give people the time and resources to form one. Judgment also depends on skill, and people who stop making these decisions may lose the ability to make them. As models become more capable, institutions will need an explicit strategy for establishing the role of humans and the [development of their skills](https://www.anthropic.com/research/AI-assistance-coding-skills). Even with extremely capable AI systems, institutions may want to protect human skills and oversight for reasons of safety or resilience, or because they value them for their own sake.

人与 AI 之间未必存在唯一正确的分工。有些决定或许可以放心交出，另一些则值得保留。有了合适的工具，这种划分可以成为我们主动作出的选择，而不是我们不知不觉滑入的状态。

> There may be no single right division of labor between people and AI. Some decisions may be fine to hand over, and others worth keeping. With the right tools, that split can be something we choose, instead of something we drift into.

## 致谢

> Acknowledgments

本项目由 Amaç Herdağdelen、Hailey Joren 和 Alex Tamkin 主持。Tom Chivers 和 Arjun Panickssery 为这篇博文提供了编辑支持。

> This project was led by Amaç Herdağdelen, Hailey Joren, and Alex Tamkin. Editorial support for this blog post was provided by Tom Chivers and Arjun Panickssery.

我们感谢 Joe Benton、Mojmir Stehlik 和 Avery Griffin 通过 Anthropic Fellows Program 使本项目得以实现。我们也感谢 Matthew Jörke、Onur Altındağ 和 Vishakh Padmakumar 对实验设计提出的反馈。

> We would like to thank Joe Benton, Mojmir Stehlik, and Avery Griffin for making this project possible through the Anthropic Fellows Program. We would also like to thank Matthew Jörke, Onur Altındağ, and Vishakh Padmakumar for experimental design feedback.

## 引用

> Citation

```
@misc{herdagdelen2026judgmentcalls,
  author = {Herdağdelen, Amaç and Joren, Hailey and Tamkin, Alex},
  title = {How AI agents shape experts’ judgment calls},
  year = {2026},
  howpublished = {Anthropic Research},
  url = {https://www.anthropic.com/research/agents-judgment-calls}
}
```
