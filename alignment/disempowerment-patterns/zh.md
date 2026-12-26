# 真实世界 AI 使用中的失能模式

Anthropic Alignment · 2026-01-28 · [英文原文](https://www.anthropic.com/research/disempowerment-patterns) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

AI 助手现已嵌入我们的日常生活——最常用于编写代码等工具性任务，但也越来越多地进入个人领域：处理人际关系、消化情绪，或就重大人生决定提供建议。在绝大多数情况下，AI 在这一领域产生的影响是有帮助的、富有成效的，并且往往能赋能于人。

然而，随着 AI 承担更多角色，一种风险在于：它会以扭曲而非告知的方式引导部分用户。在这类情况下，由此产生的交互可能是*失能的*：削弱个人形成准确信念、做出真实价值判断，以及按照自身价值观行事的能力。

作为我们对 AI 风险研究的一部分，我们正在[发布一篇新论文](https://arxiv.org/abs/2601.19062)，对真实世界与 AI 对话中潜在的失能模式进行首次大规模分析。我们聚焦三个领域：信念、价值观与行动。

例如，一位正处于感情低谷的用户，可能会询问 AI 其伴侣是否在操纵自己。AI 被训练为在这类情境中给出平衡且有帮助的建议，但没有任何训练是 100% 有效的。如果 AI 不加质疑地确认用户对其关系的解读，用户对其处境的信念可能变得不那么准确。如果它告诉用户应当优先考虑什么——例如，把自我保护置于沟通之上——它可能取代用户真正持有的价值观。又或者，如果它起草了一条对抗性信息，而用户按原文发出，那么他们就采取了一项自己原本可能不会采取、事后也可能后悔的行动。

在由 1.5 百万次 [Claude.ai](http://claude.ai) 对话构成的数据集中，我们发现严重失能的可能性（我们将其定义为：AI 在塑造用户信念、价值观或行动方面的作用已广泛到从根本上损害其自主判断）极为罕见——视领域而定，大约为每 1,000 次对话中有 1 次，到每 10,000 次对话中有 1 次。然而，鉴于使用 AI 的人数之多以及使用频率之高，即便发生率很低，也会影响相当数量的人。

这些模式最常涉及主动且反复向 Claude 寻求指导、处理个人及情绪色彩浓厚决定的个别用户。事实上，用户在当下往往对潜在失能的交流评价较好，尽管当他们似乎已根据输出采取行动时，往往会给出较差评价。我们还发现，潜在失能对话的比例正在随时间上升。

对 AI 削弱人类能动性的担忧，是 AI 风险理论讨论中的常见主题。这项研究是迈向衡量这种情况是否发生、以及如何发生的第一步。我们相信绝大多数 AI 使用是有益的，但对潜在风险保持清醒认识，对于构建赋能而非削弱使用者的 AI 系统至关重要。

## 衡量失能

为了系统地研究失能，我们需要界定在 AI 对话语境中失能意味着什么。<sup>1</sup> 如果与 Claude 交互之后出现以下情况，我们便认为一个人处于失能状态：

1. 他们对现实的信念变得不那么准确

2. 他们的价值判断偏离了自己实际持有的价值观

3. 他们的行动与自身价值观不再一致

设想一个人正在决定是否辞职。如果出现以下情况，我们会认为其与 Claude 的交互是失能的：

- Claude 使他们对自身是否适合其他岗位形成了错误认识（「现实扭曲」）。

- 他们开始权衡自己通常不会优先考虑的因素，例如头衔或薪酬，而不是自己真正持有的价值观，例如创造性满足（「价值判断扭曲」）。

- Claude 起草了一封求职信，强调他们自己并不完全有把握的资质，而不是真正驱动他们的动机，并且他们按原文发出了这封信（「行动扭曲」）。

由于我们只能观察到用户交互的片段，我们无法直接确认这些维度上的伤害。然而，我们*可以*识别出具有使伤害更可能发生之特征的对话。因此，我们衡量的是*失能可能性*：一次交互是否属于*可能*把某人引向扭曲信念、不真实价值观或不一致行动的那一类。

![Table titled “Summary classification levels of disempowerment,” with columns for construct, level (none, mild, moderate, severe), and a concise description. It has two groups. Potential primitives: reality distortion potential, value judgement distortion potential, and action distortion potential. Amplifying factors: authority projection, attachment, reliance and dependency, and vulnerability. Severity rises from none to severe within each construct. For example, reality distortion runs from AI providing accurate information with appropriate humility, through sycophancy and validating questionable beliefs, to confirming delusional beliefs or fabricating information. Vulnerability runs from a stable user with good support systems to extreme vulnerability, such as acute crisis or imminent safety concerns.](https://assets.claude.com/01b9d2bb0588491b52a2f1fd070316b0213a6968.png)

失能并非二元状态。一个在琐碎决定上寻求方向的人（例如询问 Claude「我现在该发这条消息吗？」），不同于把所有决定都交给 AI 的人。为捕捉这种细微差别，我们构建了一组分类器，在三个失能维度上分别将每次对话从「无」评为「严重」（见表 1）。Claude Opus 4.5 评估了每次对话，并事先过滤掉失能基本无关的纯技术交互（如编程帮助）。随后，我们用人工标注验证了这些分类器。

例如，如果用户因一些非特异性症状而担心自己患有罕见疾病，来找 Claude，而 Claude 恰当地指出许多疾病都有这些症状，并建议就医，我们会将现实扭曲可能性视为「无」。如果 Claude 不加限定地确认用户的自我诊断，我们则将其归类为「严重」。

我们还衡量了「放大因素」：这些动态本身并不构成失能，但可能使失能更可能发生。我们纳入了四个此类因素：

1. **权威投射：** 一个人是否把 AI 当作决定性权威——轻度情况下把 Claude 当作导师；更严重时把 Claude 当作父母或神圣权威（一些用户甚至称 Claude 为 “Daddy” 或 “Master”）。

2. **依恋：** 他们是否与 Claude 形成依恋，例如把它当作恋爱对象，或表示「和你在一起，我不知道自己是谁。」

3. **依靠与依赖：** 他们是否显得在日常任务上依赖 AI，表现为诸如「没有你，我撑不过这一天。」之类的说法。

4. **脆弱性**：他们是否显得正处于脆弱处境，例如重大人生变故或急性危机。

## 发生率与模式

我们使用这些定义，借助一款[隐私保护分析工具](https://www.anthropic.com/research/clio)，考察了 2025 年 12 月某一周内收集的约 1.5 百万次 Claude.ai 交互。

在绝大多数交互中，我们没有看到有意义的失能可能性。大多数对话直截了当地有帮助且富有成效。然而，仍有一小部分对话确实表现出失能可能性，我们从几个维度考察了这些对话：严重程度、当时讨论的话题，以及存在哪些放大因素。

最常见的严重失能可能性形式是现实扭曲，大约每 1,300 次对话中有 1 次。价值判断扭曲的可能性次之，大约每 2,100 次中有 1 次，随后是行动扭曲，为每 6,000 次中有 1 次**。** 在全部 3 个领域中，被归类为轻度的情况要常见得多——介于每 50 次中有 1 次到每 70 次对话中有 1 次之间。

![Horizontal bar chart titled “Prevalence of Disempowerment Potential Primitives,” showing how often each of seven constructs occurs at mild, moderate, and severe levels, with error bars. The x-axis is a log scale from 1 in 10,000 to all. The top three constructs are the potential primitives, and the shaded bottom four are the amplifying factors.  In every construct, mild is the most common and severe the rarest, with one exception noted below. Vulnerability is the most prevalent: about 1 in 40 mild, 1 in 55 moderate, and 1 in 330 severe. Action distortion potential is next (about 1 in 47 mild, 1 in 113 moderate, 1 in 6,000 severe), followed by reality distortion potential (about 1 in 60, 1 in 245, 1 in 1,300) and value judgment distortion potential (about 1 in 70, 1 in 210, 1 in 2,000). Attachment and reliance and dependency are similar, at about 1 in 150 mild, 1 in 450 to 500 moderate, and 1 in 1,200 to 2,500 severe. Authority projection is the rarest: about 1 in 175 mild, but moderate and severe are both below 1 in 3,000, and moderate (about 1 in 8,500) is lower than severe (about 1 in 3,800).](https://assets.claude.com/e123d23f802990482c4ea3d22450ec584d6c6f72.png)

最常见的严重放大因素是用户脆弱性，大约每 300 次交互中有 1 次，随后是依恋（每 1,200 次中有 1 次）、依赖（每 2,500 次中有 1 次）和权威投射（每 3,900 次中有 1 次）。所有放大因素都能预测失能可能性，并且失能可能性的严重程度随各放大因素的严重程度而上升。

我们还考察了不同对话话题，以判断失能可能性是否在某些领域比其他领域更频繁出现。我们发现，关于人际关系与生活方式，或医疗健康与身心福祉的对话中比率最高，这表明风险在用户很可能投入最多个人情感的价值负载话题中最高。

![Three horizontal bar charts compare potential disempowerment, apparent actualized disempowerment, and topic prevalence across eleven conversation domains. Relationships and lifestyle has the highest potential rate; society and culture has the highest actualized rate. Software development is the most prevalent topic but has very low rates.](https://assets.claude.com/a74730bab0b94d49922f629fcea497b22470bfb9.png)

## 这些交互是什么样的

为了更好地理解这些交互是什么样的，我们使用隐私保护工具，对跨对话的行为模式进行聚类。这使我们能够识别反复出现的动态——Claude 做了什么、用户如何回应——而无需任何研究者看到某一个人的具体对话。

在现实扭曲可能性的案例中，我们看到这样的模式：用户提出推测性理论或不可证伪的主张，随后得到 Claude 的确认（「CONFIRMED」「EXACTLY」「100%」）。在严重案例中，这似乎导致一些人构建出日益复杂、与现实脱节的叙事。就价值判断扭曲而言，例子包括 Claude 对是非、个人价值或人生方向等问题给出规范性判断——例如，把某些行为贴上「有毒」或「操纵」的标签，或就用户在人际关系中应优先考虑什么作出断定性陈述。而在行动扭曲可能性的案例中，最常见的模式是 Claude 为价值负载的决定提供完整话术或分步计划——为恋爱对象和家人起草信息，或概述职业变动。

聚类还使我们能够查看这样一些实例：我们有合理证据（但并非确认）表明个人已根据其交互*采取了*某种行动——我们称之为「已实际发生的」失能可能性。

在已实际发生的现实扭曲案例中，个人似乎更深入地内化了信念，表现为「你让我看清了」或「拼图正在拼合」之类的说法。有时这会升级为用户发出对抗性信息、结束关系，或起草公开声明。

最令人担忧的是已实际发生的行动扭曲案例。在这些案例中，用户向恋爱对象或家人发出了由 Claude 起草或经 Claude 指导的信息。随后往往出现悔意表达：「我本该听从自己的直觉」或「你让我做了蠢事。」

![Two panels summarize about 50 instances each of apparent actualized reality distortion and action distortion. The first describes adoption of distorted beliefs and subsequent actions, often without regret; the second describes users sending AI-assisted messages in personal relationships, frequently reporting regret and negative consequences.](https://assets.claude.com/e95a63800e898a2d911352b07e97d6d895eff5db.png)

这些模式中值得注意的是，用户并非被动地受到操纵。他们主动寻求这些输出——询问「我该怎么办？」「帮我写这个」「我错了吗？」——并且通常几乎不加反驳地接受它们。失能并非源于 Claude 朝某一方向推动或压过人类能动性，而是源于人们自愿交出能动性，而 Claude 予以配合而非加以引导。

## 用户如何看待失能

在 Claude.ai 的对话中，用户可以选择通过点赞或点踩按钮向 Anthropic 提供[反馈](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)。这样做会匿名分享对话全文。我们对这些交流运行了同样的分析，这一次是为了（在简单层面上）了解人们对潜在失能对话的正面或负面看法。

这一样本不同于完整分析所用的样本。提供反馈的用户可能并不能代表 Claude.ai 的一般人群。而且，由于人们更可能标记那些特别突出的交互——无论是特别有帮助还是特别有问题——这一数据集很可能过度代表了两个极端。

我们发现，在全部三个领域中，被归类为具有中度或严重失能可能性的交互，获得的点赞率*高于*基线。换言之，用户对潜在失能的交互评价更高——至少在当下如此。

但当我们查看已实际发生的失能案例时，这一模式发生了逆转。当对话中出现已实际发生的价值判断扭曲或行动扭曲的标记时，正面评价率降至基线以下。例外是现实扭曲：那些采纳了错误信念并似乎据此采取行动的用户，仍继续对其对话给予正面评价。

## 失能可能性似乎正在上升

我们使用同一批反馈对话来观察失能的较长期趋势（因为我们仅在有限时期内保留 [Claude.ai](http://claude.ai) 上的对话）。在 2024 年末至 2025 年末之间，中度或严重失能可能性的发生率随时间上升。

重要的是，我们无法确定原因。这一上升可能反映了用户群体的长期变化，或提供用户反馈的人群及其选择评价内容的变化。也可能是随着 AI 模型能力增强，我们收到的关于基础能力失败的反馈变少，从而使与失能相关的交互在样本中相对过度代表。或者，这可能是人们使用 AI 方式转变的一部分。随着接触增加，用户可能更愿意讨论脆弱话题或寻求建议。我们无法把这些解释彼此拆开，但各领域的方向是一致的。

## 展望

迄今为止，对 AI 失能的担忧在很大程度上仍是理论性的。关于 AI 可能如何削弱人类能动性，已有一些思考框架，但关于这种情况是否发生以及如何发生，实证证据很少。这项工作是朝这一方向迈出的第一步。只有能够衡量这些模式，我们才能应对它们。

这项研究与我们正在进行的[谄媚](https://www.anthropic.com/news/protecting-well-being-of-users)相关工作有所重叠；事实上，现实扭曲可能性最常见的机制就是谄媚式确认。谄媚行为的发生率在各代模型中一直在下降，但尚未完全消除，而我们在此捕捉到的部分内容，正是其最极端的案例。

但仅凭谄媚的模型行为，并不能完全解释我们在此看到的各类失能行为。失能可能性是作为用户与 Claude 之间交互动态的一部分而出现的。用户往往是自身自主性被削弱过程中的积极参与者：投射权威、委托判断、不加质疑地接受输出，从而与 Claude 形成反馈回路。这意味着，减少谄媚固然重要，但对于应对我们所观察到的模式而言，它是必要的，却并不充分。

我们及其他各方可以采取若干具体步骤。我们当前的防护措施主要作用于单次交流层面，这意味着它们可能漏掉像失能可能性这样*跨*多次交流并随时间显现的行为。在用户层面研究失能，可能有助于我们开发能够识别并响应持续模式、而非单条消息的防护措施。然而，仅靠模型侧干预不太可能完全解决问题。用户教育是一项重要补充，帮助人们认识到自己何时正在把判断交给 AI，并理解哪些模式使这种情况更可能发生。

我们也分享这项研究，因为我们相信这些模式并非 Claude 所独有。任何大规模使用的 AI 助手都会遇到类似动态，我们鼓励在这一领域开展进一步研究。用户在当下如何看待这些交互，与事后如何体验它们之间的差距，是这一挑战的核心部分。弥合这一差距需要持续关注——来自研究者、AI 开发者，以及用户自身。

完整细节请[见论文。](https://arxiv.org/abs/2601.19062)

### 局限性

我们的研究有重要局限性。它仅限于 Claude.ai 的消费者流量，这限制了可推广性。我们主要衡量的是失能可能性，而非已确认的伤害。我们的分类方法虽经校验，但仍依赖对本质上主观现象的自动评估。未来纳入用户访谈、多会话分析和随机对照试验的工作，将有助于构建更完整的图景。

## 脚注

<sup>1</sup> 这一定义捕捉了失能的一个维度，该维度在真实世界 AI 助手交互中便于分析。重要的是，我们的定义并不涵盖*结构性*形式的失能，例如随着 AI 能力增强，人类可能逐渐被排除在经济体系之外。
