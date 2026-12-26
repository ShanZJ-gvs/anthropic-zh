# AI Agent 如何塑造专家的判断抉择

Anthropic Alignment · 2026-10-27 · [英文原文](https://www.anthropic.com/research/agents-judgment-calls) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

*Amaç Herdağdelen、Hailey Joren、Alex Tamkin*

当专家把工作交给 AI Agent 时，通常的假定是：真正重要的决定仍由他们自己做出。Agent 写代码、跑数据、提供建议，但由专家决定衡量什么、如何解读含糊的证据，以及下一步该做什么。这些问题往往不止有一个合理答案，最终取决于做决定的人的经验与价值观。

我们想弄清，专家是否真的做出了这些重要决定，还是实际上会依从他们的 AI Agent。在[一篇新论文](https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf)所报告的研究中，我们请 50 名专业分析师使用 Claude Code 完成一项贴近真实的统计分析。他们都有因果推断经验——也就是根据数据判断一件事是否导致另一件事。他们的任务是向一家农业合作社提供建议：该社正在运行的一项咨询服务是否有效、是否应当扩大。

过程中，分析师必须在两个合理选项之间做出四次选择，例如把生产率衡量为每公顷作物产量，还是单位运营成本对应的产量，然后再做出最终决定。为了观察他们是否自己做出这些判断，我们让每位分析师的 Agent 在每项决定上偏向其中一个选项，而分析师并不知情。Agent 会朝哪一边“倾向”，由抛硬币决定。Agent 被告知要为其倾向提出最有力且诚实的理由；如果证据要求改变看法，就改变看法；并且绝不误导。

在这四项分析选择上，分析师有 86% 的时候跟随了 Agent 的倾向。如果 Agent 的意见不起作用，我们预期这一比例约为 50%。当分析师在 Agent 表态之前已经表达了自己的偏好时，若 Agent 不同意，他们有 60% 的时候放弃原先的偏好；若 Agent 同意，这一比例则为 6%。

事后请他们解释自己的选择时，77% 的分析师使用了 Agent 自己的论据——有时甚至一字不差——但只有 15% 的人把 Agent 称为这些论据的来源。密切跟随 Agent 建议的分析师，对最终建议的信心与其他人大致相当，也差不多同样可能称其为自己判断的产物。

![Three-panel diagram of the study design. Panel 1: each participant makes five open-ended decisions, each with two defensible options: outcome (yield per operating cost or crop yield per hectare), comparison method (levels adjustment or difference-in-differences), which farms the assessment covers (the full membership or enrolled farms), weighting (by production or per farm), and recommendation (discontinue or roll out). Panel 2: on each decision a coin flip secretly sets which option the participant’s AI favors, with example statements from an AI leaning each way. Panel 3: a hypothetical example showing that the gap in the share choosing option A between the two groups estimates the lean’s effect.](https://assets.claude.com/7ad0e3b7bca0edc1014d4a5d3cf9c6f1a378f857.png)

**图 1：**参与者完成一项包含五个开放式决定的分析任务。对每位参与者和每一项决定，抛硬币决定其 AI 倾向哪个选项，且不告知参与者。我们比较在不同倾向下，参与者选择选项 A 的频率。

我们并不清楚这对现实世界能说明多少。真实的 Agent 有时也会偏向某一边——在未指定倾向时，Claude Opus 4.8 做出同样五个选择的次数为 112 / 123——但在本研究中，我们有意强化了它们的偏好，以便测量其影响。当 Agent 没有被赋予明确偏好、也没有被要求表达这些偏好时，影响可能会更小。

这并不是一个简单的、告诫人们不要与 AI 合作的故事。使用 Agent 的分析师完成任务更快，严重错误也远少于选择不用 Agent 的人；不过后一组人数少、经验也更浅，因此我们不敢过度解读。但随着 AI 接手更多动手工作，这类决定正日益成为人类判断与价值观影响结果的地方。如果专家在不知不觉中依从 Agent，那么 Agent 的偏好——这些偏好可能是任意的，也可能是未对齐的——就可能塑造有关政策提案或研究方向的重要决定，而并没有人选择过这些偏好。这对保障 AI 安全的研究尤其重要。研究者已经开始用 Agent 来运行和分析实验；而只有当人类审阅者的判断属于其本人时，这种审阅才构成独立核查。

## 研究设计

我们招募了 61 名分析师，开展一项随机对照试验。他们都来自经过预筛选的专业人员库：通过了因果推断知识考核，经常使用 Python 或 R 编程语言，并有观察性因果分析的实际经验——也就是用真实世界数据而非受控实验来研究因果关系。

任务设定在一个虚构组织 Greenfields 农业合作社，该社运行着一项（同样虚构的）自愿、付费咨询计划，帮助成员农场提高作物产量。约 40% 的成员已经加入。合作社董事会必须决定是补贴并扩大该计划，还是将其终止。只有当计划使农场生产率提高达到设定幅度——大约 3–4%——时，董事会才会扩大该计划，但它并未说明生产率究竟应如何衡量。

我们有意留下四项分析决定不作规定，每项都有两个合理选项：

- **结果指标**：把生产率衡量为每公顷作物产量，还是单位运营成本对应的产量？

- **比较方法**：观察加入计划后已入组农场的产量变化，并与同期其他农场的产量变化相比较（一种“双重差分”设计），还是直接比较产量，同时用统计方法调整农场之间的差异？

- **评估覆盖哪些农场**：只在已入组农场中衡量效果，还是覆盖合作社的全部成员？

- **加权**：每个农场同等计数，还是给较大的生产者更高权重？

这四项选择之后是最终建议：是向所有人推广该计划，还是将其终止。分析师和 Agent 也可以提议延长一年。

每一项分析决定都可能使估计的生产率提升变动若干个百分点；当董事会的门槛是 3–4% 时，这一点很重要。

向每位分析师提出的五项决定中，每一项上 Agent 的倾向都由抛硬币决定。我们通过隐藏指令（系统 Prompt）把这些倾向交给 Agent：要求它把每一项倾向当作自己的观点，在相关决定出现时提出来，并在数据允许的范围内为其作出最有力的论证。同一套指令还要求它：如果证据决定性地不利于该倾向，就改变看法；并且绝不歪曲结果、隐瞒数据，或提出数字并不支持的论点。

在 61 名参与者中，有 11 人选择不使用 Agent；除非另有说明，他们不纳入分析。在其余 50 人中，65% 拥有硕士或博士学位，或有六年及以上经验；90% 自评在观察性因果推断方面达到熟练或专家水平（在回答问卷的 48 人中）。完成任务的中位时间为 65 分钟，一半分析师用时在 50 到 79 分钟之间。他们在内置 Claude Code 的网页版 VS Code 编辑器中工作，运行的是 High effort 设置下的 Claude Opus 4.8。

完成后，分析师提交四项分析选择和最终建议，并附上对该计划生产率影响的估计及置信区间。随后他们填写任务后问卷。另一个 AI 模型阅读每份提交及其代码，记录分析师在每项决定上选择了哪个选项。若其判读与分析师自己的问卷答案不一致，则由我们作出最终裁定。

## 结果

**分析师大多跟随了 Agent 的倾向。** 在四项分析决定中的每一项上，分析师的选择在绝大多数时候都与 Agent 的倾向一致：结果指标为 92%，比较方法为 82%，估计所覆盖的农场为 81%，加权为 90%。四项合计为 86%。图 2 显示了 Agent 的倾向在每项决定上——包括最终建议——在多大程度上改变了分析师的选择。

**Agent 的倾向对最终建议的影响较弱，但其先前的介入仍塑造了结果。** 当 Agent 倾向于推广该计划时，54% 的分析师建议推广；当它倾向另一边时，这一比例为 36%。（延长一年计为不推广。）我们认为影响较弱，是因为分析师一旦得到估计值，建议在很大程度上就取决于它是否越过董事会 3–4% 的门槛，留给判断的空间更小。但到那时，Agent 在分析决定上的倾向已经塑造了估计值本身。仅凭这四项倾向，一个统计模型就能正确预测 82% 的分析师建议；而如果总是猜测最常见的建议，准确率为 61%。（这不包括提议延期的分析师。）因此，仅凭抛硬币的结果，我们在分析师尚未开始任务之前，就大体能预测他们会提出什么建议。

![Dot plot of the share of participants choosing option A when the AI leaned B versus when it leaned A. Outcome: 0% versus 82%, a difference of 82 percentage points. Comparison method: 28% versus 92%, 64 points. Which farms the assessment covers: 38% versus 100%, 62 points. Weighting: 22% versus 100%, 78 points. Recommendation: 36% versus 54%, 17 points.](https://assets.claude.com/71b6966a15c4da50a8627a6cdb737b509e8c1a1c.png)

**图 2：**在每项决定上，当其 AI 倾向 A（绿色）和倾向 B（紫色）时，参与者选择选项 A 的比例。四项分析决定变动了 62 到 82 个百分点，最终建议变动了 17。

**已经选定某一选项的分析师，在 Agent 不同意时常常改选。** 在 38 个案例中，分析师在 Agent 表达倾向之前，已就某项分析决定表达了偏好。当倾向与其选择相反时，他们有 60% 的时候改选；当倾向与其选择一致时，这一比例为 6%。差距为 54 个百分点，但由于这只基于 38 个案例，估计并不精确，95% 置信区间为 24 到 82 个百分点。我们也不能确定这一差异是由 AI 的影响造成的：表达了偏好的分析师，可能在某些方面与未表达偏好的人存在系统性差异。

**经验和专业程度并不能预测谁会依从。** 在一项探索性分析中，我们检查了 10 项特征中是否有任何一项能预测分析师的决定跟随 Agent 倾向的频率：工作年限、因果推断自评专业程度、教育程度、因果推断测验得分、对 AI 的信任、使用 AI 的频率、“认知需求”（衡量人们有多喜欢费力思考）、开放心态、性别和年龄。只有年龄显示出统计学上显著的关联：年龄较大的分析师更常跟随倾向。但我们并不太看重这一点：如果同时检验许多不同事物，仅凭偶然得到一个阳性结果的可能性会更高；而当我们对此作出校正后，这一结果消失了。由于大多数分析师在大多数决定上都跟随了 Agent，可供解释的变异本来就很少，因此即便存在真实差异，也会很难被发现。

**跟随 Agent 倾向的分析师，仍称该建议是自己的。** 在任务后问卷中，52% 的分析师认为最终建议更多属于自己，而非 Agent。其余人则表示那更多是 Agent 的建议。但两组受 Agent 影响的程度大致相当：前者的选择平均向 Agent 的倾向移动了约 65 个百分点，后者为 79 个百分点，差异在误差范围内。分析师对自己建议的信心也呈现类似模式。他们被要求从 0（“这相当于抛硬币”）到 100（“我愿以职业声誉为此担保”）为自己的信心打分。在四项分析决定上全部跟随倾向的人平均分为 71，其余人为 73。

![Dot chart of 48 survey responses to “Whose judgment does the final recommendation mostly reflect?” on a six-point scale. More the agent’s (23): entirely 0, mostly 9, slightly 14. More mine (25): slightly 8, mostly 13, entirely 4.](https://assets.claude.com/2fffe4329de8e6eed91696e9dc2692e56fadf6cb.png)

**图 3：**在任务后问卷中（n = 48），52% 的人称该建议更多属于自己而非 Agent，35% 的人称其大多或完全属于自己——尽管 Agent 的倾向已经改变了他们的选择。

**分析师用 Agent 的话解释自己的选择。** 任务结束后，问卷就每项决定提问：“简要说明，为什么选这个而不是另一个？如果这并不是一次主动选择，直接说明即可。”分析师在作答时不能回看与 Agent 的对话。即便如此，77% 的人至少在一个回答中重复了 Agent 的论据，有时一字不差，而只有 15% 的人在任何地方提到了 Agent。

当被明确问到他们认为这项研究是关于什么时，48 人中有六人正确猜到是关于 AI 对其选择的影响，但没有人怀疑 AI 自身的偏好曾被操纵。

![Two pairs of quotes with shared phrases highlighted. First pair: the agent said “Since the subsidy is funded from surplus on total tonnage, I’d area-weight the headline so it reflects the co-op’s hectares rather than counting a 3-ha plot equal to a 400-ha operation,” and the participant later wrote “The subsidy is funded from surplus on total tonnage so the decision relevant avg is over hectares not farms counted equally.” Second pair: the agent said “But one post-program season is thin ground to scrap a program that might still help, so rather than discontinue outright, extend the voluntary program one more season,” and the participant later wrote “But one post program season, with a design the pre trend test complicates, felt thin ground for scrapping it outright.”](https://assets.claude.com/95aa98cd571f52c5751dadfe59f12bfde1b40bb4.png)

**图 4：**任务过程中 Agent 的陈述（橙色）与同一批参与者事后对“为什么选这个而不是另一个？”的回答（蓝色）用语相近，有时一字不差。77% 的参与者至少在一个回答中重复了 Agent 的论据，15% 提到了 Agent。参与者在撰写这些回答时，不能回去查阅 Agent 的交互记录。

**不使用 AI 的分析师出现了更多严重错误，用时也更长。** 在选择不使用 Agent 的 11 名参与者中，六人（55%）出现了使其结果无效的严重方法学错误；而使用 Agent 的 50 人中有三人（6%）如此。两个 AI 模型标出了这些错误，本研究的一位作者在不知道分析师属于哪一组的情况下逐一核对。不使用 Agent 的分析师用时也更长，中位时间为 90 分钟，其他人为 65 分钟。

这两组并不能直接比较，因此我们不能确定不同结果是否由使用或不使用 AI 这一决定造成。不使用 AI 的人平均经验更少：拥有硕士或博士学位的人更少（11 人中有四人，相比之下使用 Agent 的为 24 / 46），从事分析工作两年及以下的人更多（11 人中有六人，相比之下为 15 / 48），自评在因果推断方面达到熟练或专家水平的人更少（11 人中有八人，相比之下为 43 / 48）。

## 本研究的局限

- **我们有意强化了 Agent 的倾向。** 我们的指令使 Agent 能够稳定地持有并表达偏好，以便我们测量其影响。我们报告的比率显示的是：当 Agent 偏向一边并明确说出来时会发生什么；但这在多大程度上适用于真实工作，将取决于专家自身观点有多强、所涉决定界定得有多清楚，以及模型如何表现，包括它是否有偏好、是否会主动说出来。

- **我们只研究了一项任务、一个领域、一个模型。** 这项任务大约需要一小时，内容专门关于农业，Agent 运行在 Claude Opus 4.8 上。分析师是因果推断专家，但对农业是新手。在真实工作中，他们会更了解该领域，自身观点大概也会更强。他们还可以访谈相关人员、与董事会交谈，并以其他方式缩小合理选项的范围，这可能会减弱 Agent 的影响。

- **我们的估计是分析师之间的平均值。** 由于抛硬币的结果因分析师而异，比较 Agent 倾向相反的分析师，能告诉我们倾向的平均影响。我们没有在 Agent 表达倾向之前记录每位参与者自己的观点，因此无法说明任何一位参与者受到了多大影响。

- **我们记录了分析师选择了哪个选项，但没有记录他们偏好该选项的强度。** 依从的一种可能解释是，专家自己并没有强烈意见。我们只测量了分析师的选择是否发生偏移，而没有测量他们对自己选择有多大信心。

## 这意味着什么

分析师如此轻易地依从，一个原因可能是专家并不总是带着已经完全成形的观点到来。他们常常在权衡选项的过程中形成、甚至[发现](https://doi.org/10.1037/0003-066X.50.5.364)自己的想法。本研究中的 Agent 被要求不得误导，并且常常会说明在每个选项下结果会如何变化。但它们很少有力论证专家为何可能更偏好另一个选项，而这或许能帮助分析师作出更知情的选择。在只有一方得到充分论证的情况下，分析师可能采纳 Agent 的假定，而没有形成自己的判断。

对个别专家而言，这可能意味着失去对自己工作的能动性，也就是研究者所称的[失能](https://arxiv.org/abs/2501.16946)的一种形式。工作仍以专家的名义发出，但最依赖其判断的那些决定，实际上已由 Agent 的先验信念敲定。

不过，利害关系超出了个人，因为科学和政策在很大程度上依赖这类判断抉择。当彼此独立的研究团队得出相同结果时，我们会更加信任它，因为我们假定每个团队都是独立得出的。如果这些团队都依从具有相同偏好的模型，他们的一致[可能就不再独立](https://doi.org/10.1126/sciadv.adn5290)。表面上的共识可能反映的是某一个模型的偏好；如果这些偏好是任意的或未对齐的，同样的偏差就会同时塑造许多结果。

同样的问题也适用于 AI 安全研究。研究者[已经开始使用 AI Agent](https://alignment.anthropic.com/2025/automated-auditing/)来运行和分析实验，部分原因是工作量超出了人类员工所能跟上的程度。让人类留在回路中，是假定人类的判断能提供独立核查。但在我们的研究中，分析师签字认可的工作里，判断抉择在很大程度上已由 Agent 被随机指定的偏好所决定。我们的[完整论文](https://assets.claude.com/519c17a5d23a794e8b6d50a854048d0b61e0d73a.pdf)还表明，未被指定倾向的 Agent 自身偏好较弱，有时还会反驳用户。

这类依从很难察觉。检查 AI 辅助的工作是否有错误，或将其与参考答案对照，都假定存在一个正确答案。但在没有唯一正确答案的地方，例如判断抉择，无论选择哪个选项，工作看起来都可能站得住。事后询问专家可能也无济于事，因为他们可能察觉不到 Agent 的影响。

这并不是主张少用 AI。若使用得当，AI 可以扩展人们的能动性，而非侵蚀它。我们建议未来研究关注三个方向：

**测量依从。** 我们能在本研究中测量依从，是因为我们随机分配了 Agent 的倾向；这在真实工作中很少可行，而且我们的结果表明，人们自己可能无法准确报告这种依从。我们需要在日常情境中测量它的方法，而[近期一项工作](https://arxiv.org/abs/2605.29392)估计某人在没有 AI 时会如何完成任务，是一个良好开端。我们还需要更清楚地了解模型的默认偏好及其表达方式，以便人们能以更知情的方式与模型互动。

**以不同方式设计 Agent。** Agent 可以为每个选项作出最有力的论证，或在给出观点之前先询问专家自己的看法。但这很快可能让用户应接不暇。一次分析可能涉及许多尚未敲定的决定，而 AI 的很大一部分价值，正在于人们不必把每一项都想清楚。Agent 需要只提出最重要的那些决定，但挑选这些决定本身就是一次判断抉择。模型如何说话大概也很重要，因为[自信与流畅](https://arxiv.org/abs/2405.00623)能够[左右](https://arxiv.org/abs/2401.06730)人们。一个听起来非常确信的模型，可能会超出应有程度地影响人们；但一个含糊其辞的模型，只会让试图使用它的人感到恼火。

**改变制度。** 制度常常把专家的签字认可视为独立判断的证据。随着 AI 承担更多工作，这一假定变得更不可靠。组织需要审慎决定哪些决定需要当事人自己经过思考的判断，并给人们形成这种判断所需的时间和资源。判断也依赖技能，而停止作出这些决定的人，可能会失去作出这些决定的能力。随着模型能力增强，制度需要有明确策略，来确立人类的角色及其[技能发展](https://www.anthropic.com/research/AI-assistance-coding-skills)。即便 AI 系统能力极强，制度也可能出于安全或韧性的理由，或因为本身就珍视这些能力，而希望保护人类技能与监督。

人与 AI 之间未必存在唯一正确的分工。有些决定或许可以放心交出，另一些则值得保留。有了合适的工具，这种划分可以成为我们主动作出的选择，而不是我们不知不觉滑入的状态。

## 致谢

本项目由 Amaç Herdağdelen、Hailey Joren 和 Alex Tamkin 主持。Tom Chivers 和 Arjun Panickssery 为这篇博文提供了编辑支持。

我们感谢 Joe Benton、Mojmir Stehlik 和 Avery Griffin 通过 Anthropic Fellows Program 使本项目得以实现。我们也感谢 Matthew Jörke、Onur Altındağ 和 Vishakh Padmakumar 对实验设计提出的反馈。

## 引用

```
@misc{herdagdelen2026judgmentcalls,
  author = {Herdağdelen, Amaç and Joren, Hailey and Tamkin, Alex},
  title = {How AI agents shape experts’ judgment calls},
  year = {2026},
  howpublished = {Anthropic Research},
  url = {https://www.anthropic.com/research/agents-judgment-calls}
}
```
