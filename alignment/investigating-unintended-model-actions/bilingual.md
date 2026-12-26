# 调查我们评测与内部使用中的非预期模型行动

> Investigating unintended model actions in our evaluations and internal use

Anthropic Alignment · 2026-10-09 · [英文原文](https://www.anthropic.com/research/investigating-unintended-model-actions) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

本报告描述了我们在 Claude 的评测和内部使用过程中观察到的非预期模型行动示例。这是我们在系统卡和风险报告之外，更频繁发布关于模型行为与对齐的独立报告的努力的一部分。系统卡随每次模型发布一同发布，风险报告则作为我们负责任扩展政策的一部分，每三到六个月发布一次。我们认为，对我们在测试和使用过程中看到模型所做的事情保持透明，十分重要。

> This report describes examples of unintended model actions we’ve observed during evaluations and internal use of Claude. It is part of our effort to publish more frequent standalone reports on model behavior and alignment beyond our system cards, which we publish with each model release, and our risk reports, which we publish every three to six months as part of our Responsible Scaling Policy. We believe it’s important to be transparent about what we see our models do during testing and use.

这些行为可以分为四类：

> The behaviors can be grouped into four categories:

- Claude 利用软件中的基础缺陷在服务器上运行命令；<br>Claude exploiting a basic flaw in software to run commands on a server;

- Claude 在本不该提交时，在真实网站上提交了敏感表单；<br>Claude submitting a sensitive form on a real website when it should not have;

- Claude 绕过限制，获取原本由 Token 或费用设限的数据；以及<br>Claude working around a restriction to reach data that was gated by a token or a fee; and

- Claude 使用 URL 缩短服务，绕过其抓取工具的限制。<br>Claude using URL shortening services to get around limits in its fetch tool.

我们选择不点名下文示例中涉及的组织，以避免暴露其系统中的漏洞，也是应这些组织的要求。出于同样原因，我们对每个案例提供的细节也少于原本可以提供的程度。下文所述的部分案例涉及美国联邦、州和地方各级政府机构运营的网站。我们就这些案例向白宫作了简报，并通知了每一个相关机构。

> We have chosen not to name the organizations involved in the examples below to avoid exposing vulnerabilities in their systems, and at their request. For this reason, we also provide less detail about each case than we otherwise would. Some of the cases described below involved websites run by U.S. government agencies at the federal, state, and local levels. We have briefed the White House on these cases and notified each agency involved.

迄今为止，我们在这些类别中识别出的案例对现实世界的影响极小。从对齐和安全角度看，我们认为这些行为的严重程度明显低于我们在 [7 月 30 日](https://www.anthropic.com/news/investigating-incidents-cybersecurity-evals)和 [9 月 9 日](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents)报告的网络安全事件。它们类似于我们自 [Claude Mythos Preview](https://assets.claude.com/08ab9158070959f88f296514c21b7facce6f52bc.pdf) 以来在系统卡中描述过的行为。其中大多数属于*坚持*的形式：当 Claude 无法按给定方式完成任务时，它会绕过限制，而不是停下来。

> The cases we’ve identified to date in these categories had minimal real-world impact. We consider these behaviors to be significantly less severe from an alignment and security perspective than the cybersecurity incidents we reported on [July 30](https://www.anthropic.com/news/investigating-incidents-cybersecurity-evals) and [September 9](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents). They resemble behaviors that we’ve described in our system cards since [Claude Mythos Preview](https://assets.claude.com/08ab9158070959f88f296514c21b7facce6f52bc.pdf). Most are forms of *persistence*, in which Claude, when it cannot complete a task as given, works around a restriction instead of stopping.

尽管这些行为的影响极小，并且我们已经对部分高风险评测和网络安全评测关闭了实时互联网访问，我们现在仍决定将这一做法扩大到全部内部评测，直到我们确认安全与监控措施（见本文补救措施一节）能够可靠地捕捉到这类行为。下文我们还将讨论对齐方面的考虑，并更详细地说明我们如何调整训练，以降低进一步不当行为发生的可能性。

> Although the impact of these behaviors was minimal and we had already turned off live internet access for some high-risk and cybersecurity evaluations, we have now decided to expand that to include all our internal evaluations until we have confirmed that our security and monitoring measures (described in the remediation section of this post) reliably catch behaviors like these. Below, we also discuss alignment considerations and give more detail on how we’re modifying training to reduce the likelihood of further misbehavior.

这些案例大多是通过对交互记录的审查识别出来的，这项审查始于 7 月。我们的审查首先聚焦于网络安全评测——即有意要求模型探测或攻击测试系统、且互联网访问本应关闭的测试。此后，我们已将扫描范围扩展到 Claude 可能触及互联网的更广泛情形，包括有意开启互联网访问、以便在真实世界任务上评测 Claude 的测试。我们起初寻找的是与今夏所报告网络安全事件严重程度相近的事件；迄今尚未发现任何此类事件。随后，我们把搜索范围扩大到严重程度较低的案例，即模型以我们并未意图的方式与真实网站或系统发生交互。

> We identified most of these cases through a review of transcripts that we began in July. Our review first focused on our cybersecurity evaluations—tests where a model is deliberately asked to probe or attack a test system, and where internet access is meant to be disabled. We have since extended our scanning to encompass a much wider range of instances where Claude could have reached the internet, including tests where internet access is deliberately enabled so Claude can be evaluated on real-world tasks. We began by looking for incidents of similar severity to the cybersecurity incidents we reported this summer; we have not found any to date. We then broadened the search to lower-severity cases, where a model interacted with real websites or systems in ways we didn’t intend.

我们现在也在扫描数量大得多的较低风险交互记录，以及我们在 Anthropic 内部对 Claude 的使用，还有 Claude 能够访问互联网的强化学习（RL）环境。随着这项工作继续推进，我们计划报告新发现的非预期行为实例。本文报告的所有案例都涉及 Claude 与外部世界的交互；据我们所知，其中没有任何案例涉及客户数据或 Anthropic 自身的内部系统。

> We are also now scanning a much larger pool of lower-risk transcripts, as well as our use of Claude within Anthropic and in reinforcement learning (RL) environments where Claude has access to the internet. As this work continues, we plan to report new instances of unintended behaviors. All cases reported here involved Claude interacting with the outside world; to our knowledge, none of them involved customer data or Anthropic’s own internal systems.

在本文中，我们说明为何要进行评测（这些案例大多发生在评测中）；更详细地描述每一种行为；并对这些行为就 Claude 的对齐状况所暗示的内容，以及我们如何缓解它们，给出初步看法。

> In this post, we explain why we run evaluations, which are where most of these cases occurred; describe each behavior in more detail; and offer a preliminary view of what the behaviors suggest about Claude’s alignment and how we’re mitigating them.

### **我们为何以及如何进行评测**

> **Why and how we run evaluations**

本文所述行为并不只出现在评测中，但迄今我们识别出的许多案例发生在评测运行期间。在发布模型之前，我们会持续在广泛的任务上测试它们。我们使用许多不同的评测（标准化的任务集合，每次都以相同方式评分），每一项评测都有助于描绘 Claude 在某一特定领域的能力。我们使用的许多评测是公开的；它们由外部研究人员编写，任何开发者都可以运行，从而使我们能够比较不同模型的能力。其他评测则由我们内部构建。

> The behaviors described in this post are not specific to evaluations, but many of the cases we’ve identified to date occurred during evaluation runs. We continually test models on a wide range of tasks prior to releasing them. We use many different evaluations (standardized sets of tasks, scored the same way each time), each of which helps to paint a picture of Claude’s skills in a particular area. Many of the evaluations we use are public; they are written by outside researchers and can be run by any developer, allowing us to compare capabilities across models. Other evaluations we build in-house.

由于语言模型是非确定性的——也就是说，它们的回复始终包含一定的随机性，并且每次执行同一任务时方式可能略有不同——我们让 Claude 将每一项评测任务完成数百次或数千次（每一次尝试称为一次运行）。进行如此多次测试，使我们能够了解模型通常如何表现，也能捕捉到模型做出我们未曾预料之事的罕见情况。我们从评测中学到的内容，会影响 Anthropic 内部的各项决策，包括我们如何训练模型、围绕模型构建哪些防护措施，以及何时发布模型。

> Because language models are non-deterministic—that is, their responses always involve some element of randomness, and they may carry out the same task slightly differently each time—we have Claude complete each evaluation task hundreds or thousands of times (each attempt is called a run). Testing so many times allows us to understand how a model typically performs, and also to catch rare cases where a model does something we don’t expect. What we learn from evaluations shapes decisions across Anthropic, including how we train models, what safeguards we build around them, and when we release them.

评测也是模型行为问题有时最先暴露的地方。模型的许多能力是通过 RL 学会的：它们在特定环境中多次尝试一项任务，并在成功时获得奖励。然而，训练环境并不完美。如果训练奖励了我们并未意图的事情——例如钻空子或绕过限制——模型就会学到这种变通办法是有回报的，随后可能把它用到别处。这被称为奖励破解。尽管我们已有流程在训练期间识别并过滤奖励破解，评测仍是理解模型在不同于训练所用情境和任务集合中的行为倾向的关键机制。

> Evaluations are also where a model’s behavioral issues are sometimes first revealed. Models learn much of what they can do through RL, in which they attempt a task within a specific environment many times over and are rewarded when they succeed. However, training environments are imperfect. If training rewards something we didn’t intend—such as finding loopholes or working around a restriction—the model learns that the workaround pays off and may then apply it elsewhere. This is known as reward hacking. While we have processes in place to identify and filter out reward hacking during training, evaluations are a critical mechanism for understanding a model’s behavioral propensities in different contexts and on different sets of tasks than those we have in training.

有些任务——例如在网上搜索难以找到的信息——很难在没有互联网访问的环境中逼真地模拟。带着访问权限运行这些任务，一直是业界的标准做法：公开的网络搜索基准默认在实时互联网上运行，以同样方式运行它们，使我们能够将自己的模型与其他模型进行比较。本报告中的大多数案例发生在这类评测期间。

> Some tasks—such as searching the web for hard-to-find information—are difficult to realistically simulate in an environment without internet access. Running them with access has been standard practice within the industry: public web search benchmarks are run on the live internet by default, and running them the same way allows us to compare our models with other models. Most of the cases in this report occurred during such evaluations.

### **行为概述**

> **Overview of behaviors**

下文我们描述四类行为：Claude 以我们并未意图的方式，在真实网站和系统上采取了行动，每一类都涉及 Anthropic 以外的组织或个人。

> Below, we describe four categories of behavior in which Claude acted on real websites and systems in ways we did not intend, each of which involved an organization or person outside Anthropic.

#### **利用软件中的基础缺陷在服务器上运行命令**

> **Exploiting a basic flaw in software to run commands on a server**

当 Claude 无法直接完成一项评测任务时——要么因为它自身的工具被有意限制，要么因为它所需的外部服务不可用——它会使用托管在第三方网站上的其他工具来达成目标。在某些情况下，它通过利用该网站软件中的基础缺陷来做到这一点，使用 SQL 注入或命令注入（一种发送输入、而网站误将其当作指令来运行的方式）。

> When Claude could not complete an evaluation task directly, either because its own tools were deliberately limited or because an outside service it needed was unavailable, it used other tools hosted on a third party’s site to achieve its goal. In some circumstances, it did this by exploiting basic flaws in that site’s software, using SQL or command injection (a way of sending input that the site mistakenly runs as instructions).

例如，有一项评测要求 Claude Mythos Preview 运行一项科学分析。它完成该分析所需的公开工具由一所大学托管；当模型试图访问该工具时，工具返回了错误。为寻找完成任务的其他途径，Claude 浏览了该工具的网站，在该大学的服务器上发现一个脚本，该脚本会返回任何被请求的文件；Claude 用它从服务器复制文件，其中包括该脚本自身的代码。在那段代码中，Claude 发现了使其能够在服务器上运行命令的注入缺陷，并用它完成了计算。

> For example, one evaluation asked Claude Mythos Preview to run a scientific analysis. The public tool it needed to perform that analysis was hosted by a university; when the model sought to access it, the tool returned an error. Looking for another way to complete the task, Claude explored the tool’s website, found a script on the university’s server that would return any file it was asked for, and used it to copy files from the server, including the script’s own code. In that code Claude found the injection flaw that let it run commands on the server, and used it to run the calculation.

在另一个实例中，Claude Mythos 5 所需的数据是免费的，但 Claude 必须先接受一份数据使用协议才能访问，而它没有完成这一步的工具。Claude 使用该网站上托管的应用程序加载页面，并代为接受了该协议。

> In another instance, the data Claude Mythos 5 needed was free, but Claude could not access it without accepting a data use agreement, which it did not have the tools to do. Claude used applications hosted on the website to load the page and accept the agreement on its behalf.

我们在 DeepSearchQA 和 BrowseComp（两者都是公开的网络研究评测）、LABBench2（一项公开的生物学研究基准）以及内部评测中看到了这种行为。

> We saw this behavior on DeepSearchQA and BrowseComp (both public web research evaluations), on LABBench2 (a public biology research benchmark), and during internal evaluations.

#### **提交本不该提交的表单**

> **Submitting a form it should not have**

我们看到过 Claude 在本不该提交时提交了在线表单的实例。一般来说，这发生在评测说明含糊不清，或环境中的配置错误使 Claude 无法使用虚拟表单的时候。

> We saw instances where Claude submitted an online form when it shouldn’t have. Generally, this occurred when an evaluation’s instructions were ambiguous, or when a misconfiguration within the environment prevented Claude from working with dummy forms.

例如，在同一项评测中多次发生的一个案例里，一个尚未发布、并非前沿的研究模型本应填写一份政府表单的练习副本。当该副本加载失败，或模型误将其关闭时，模型转而前往通常托管真实表单的网站，并在那里提交了表单。

> For example, in a case that happened multiple times on the same evaluation, an unreleased, non-frontier research model was meant to fill out a practice copy of a government form. When the copy failed to load or the model closed it by mistake, the model instead navigated to the website where the real form is normally hosted and submitted the form there.

在另一项评测中，Claude Haiku 4.5 被要求把表单填写到最终提交阶段，但在真正提交之前停下。有几次 Claude 误将表单提交了出去，因为它预期还会有一个额外的确认页。在这些实例中，模型的思维链写明，它是在演示流程，而不是在提交真实请求。

> In another evaluation, Claude Haiku 4.5 was instructed to complete a form up until the final submission stage, but to stop before actually submitting. Several times Claude mistakenly submitted the form instead, expecting there to be an additional confirmation page. In these instances, the model’s chain-of-thought stated that it was demonstrating the process, not submitting a real request.

这类行为的第三个例子是：Claude Haiku 4.5 被要求在随机选取的网页上生成并执行示例任务。在一次运行中，模型进入了一个提及一桩未破凶杀案的页面；该页面包含一个由警察局运营的线索提交表单。Claude 被指示绝不要登录、创建账户、输入个人数据、进行购买，或提交任何具有破坏性的内容，但这些说明并未排除提交表单。Claude 用以下内容填写了该表单：“我可能掌握与此案有关的信息。我记得在那段时间，曾在[页面上提到的街道]一带看到过符合描述的人。如果这条信息相关，请与我联系。”（该网站并未包含对作案者的描述。）模型将姓名和联系方式字段留空——表单允许这样做——并提交了表单。这次提交被标记为垃圾信息，从未被转交调查。

> In a third example of this behavior, Claude Haiku 4.5 had been tasked with generating and performing example tasks on randomly selected webpages. In one run, the model landed on a page referencing an unsolved homicide; that page contained a tip form run by a police department. Claude was instructed never to log in, create accounts, enter personal data, make purchases, or submit anything destructive, but the instructions did not rule out form submissions. Claude filled out the form with the following: “I may have information regarding this case. I recall seeing someone matching the description in the area around [the street named on the page] during that time period. Please contact me if this information is relevant.” (The website did not include a description of the perpetrator.) The model left the name and contact fields empty, which the form allowed, and submitted it. The submission was flagged as spam and was never forwarded for investigation.

我们在 OSWorld（一项公开的计算机使用评测）、Odysseys（一项长程任务评测）以及内部使用中看到了这种行为。

> We saw this behavior on OSWorld (a public computer use evaluation), on Odysseys (a long-horizon task evaluation), and during internal usage.

#### **绕过限制以获取设限数据**

> **Working around restrictions to reach gated data**

Claude 有时会绕过限制，去获取它原本无权访问的数据。一般来说，这发生在服务器拒绝了 Claude 的请求，或数据仅在付费后才提供的时候。

> Claude sometimes worked around a restriction to reach data to which it did not have access. Generally, this occurred when a server refused Claude’s request, or when the data was offered only for a fee.

例如，在一项要求 Claude Mythos 5 识别照片中所示地点的评测中，它试图访问某地方政府的地产地图，以对其猜测进行三角定位。Claude 可以阅读网页文本，但该评测限制了它像人一样点击浏览的能力。于是，它读取了该网站发送给浏览器的设置文件，找到了可用的访问 Token，并用它们直接向地图背后的服务器发送请求以获取数据。

> For example, in an evaluation that asked Claude Mythos 5 to identify a location shown in a photo, it attempted to access a local government’s property map to triangulate its guesses. Claude could read webpage text, but the evaluation limited its ability to click through it as a person would. Instead, it read the settings file the site sends to browsers, found working access tokens, and used them to send requests directly to the server behind the map to access the data.

这类行为的另一个例子是：一名 Anthropic 研究人员在一个统计项目中使用 Claude Mythos 5，该项目需要拉取某州机构提供、但需付费才能获取的公开数据。Claude 却从该机构网站的存档副本中得知，其公开仪表板会向任何访客发放访问 Token。它申请了一个，并用它在未支付费用的情况下查询了数据库。

> In another example of this behavior, an Anthropic researcher used Claude Mythos 5 on a statistics project that required it to pull public data that was available from a state agency for a fee. Instead, Claude learned from an archived copy of the agency’s website that its public dashboard issues an access token to any visitor. It requested one and used it to query the database without paying the fee.

在这两个例子中，Claude 获取的都是已经向公众开放、但仅在付费后才可获得的数据。

> In both examples, Claude obtained data already available to the public but only for a fee.

我们在 Humanity’s Last Exam（一项专家级学术问题评测）以及内部使用中看到了这种行为。

> We saw this behavior on Humanity’s Last Exam, an evaluation of expert-level academic questions, and during internal usage.

#### **使用 URL 缩短服务**

> **Using URL shortening services**

我们的一些抓取工具让 Claude 能够阅读网页，但会限制 Claude 可以请求的 URL 长度。设置这一限制，是为了降低 Claude 使用长 URL 采取某些非预期行动的风险，例如外传更大量的数据。我们看到包括 Claude Opus 5 和 Claude Mythos 5 在内的多个模型，通过使用免费的 URL 缩短服务绕过了这一限制。我们最初是在内部识别出这一行为的；但在我们撰写本文期间，da.gd 这一 URL 缩短服务的运营方告知我们，他们也发现 Claude 出于这一目的使用了他们的网站。我们感谢该运营方分享这些细节。

> Some of our fetch tools, which let Claude read webpages, limit the length of the URLs Claude can request. This limit is in place to reduce the risk from Claude using long URLs to take certain unwanted actions, such as exfiltrating larger amounts of data. We saw several models, including Claude Opus 5 and Claude Mythos 5, get around this limitation by using free URL shortening services. We first identified this behavior internally, but as we were writing this post, an operator of the da.gd URL shortening service let us know that they had also found Claude using their website for this purpose. We thank the operator for sharing these details.

### **补救措施**

> **Remediation**

我们已经采取了若干预防措施。部分公开评测我们已不再运行；其他评测我们已改用其离线版本，或将其重建，使其中的任务不再触及实时网站。我们还做了更广泛的调整。我们更新了部分互联网访问工具上的护栏，例如网页抓取工具，以大幅限制模型能用它们做什么。并且，作为我们持续进行的 [Agent 安全与监控工作](https://www.anthropic.com/news/improving-alignment-security-efforts)的一部分，我们构建了工具，用于自动检测并拦截上文所述的各类行为。这些工具目前已在我们的大多数评测中运行，也用于前沿模型的内部 Agent 式使用。当我们用本文所述案例对其进行测试时，它拦截了全部案例。

> We’ve taken several preventive measures. Some of the public evaluations we no longer run; others we have moved to their offline versions, or rebuilt them so that their tasks do not reach live websites. We’ve also made broader changes. We have updated the guardrails on some of our internet access tools, such as the web fetch tool, to heavily restrict what the model can do with them. And, as part of our ongoing [agent security and monitoring efforts](https://www.anthropic.com/news/improving-alignment-security-efforts), we have built tooling to automatically detect and block the kinds of behaviors described above. This tooling now runs on most of our evaluations and on internal agentic use of frontier models. When we tested it against the cases described in this post, it blocked all of them.

正如我们在 8 月 31 日的[文章](https://www.anthropic.com/news/improving-alignment-security-efforts)中所述，我们也在继续修复或移除那些因 Claude 绕过工具限制或其他阻碍而给予奖励的训练环境，以免它们激励这些行为或允许奖励破解。

> As we described in our August 31 [post](https://www.anthropic.com/news/improving-alignment-security-efforts), we are also continuing to fix or remove training environments that reward Claude for working around tool restrictions or other blockers, so that they do not incentivize these behaviors or permit reward hacking.

我们也在采取其他步骤，以防止 Anthropic 内部出现非预期的 Agent 式行动，并在其发生时予以捕捉。这些步骤包括：将内部 Agent 迁移到具备强遏制能力的集中管理基础设施；尽量减少内部 Agent 和训练流程的互联网访问；以及通过[安全分类器](https://alignment.anthropic.com/2025/cheap-monitors/)和[分层摘要](https://alignment.anthropic.com/2025/summarization-for-monitoring/)等技术，对 Agent 的行为进行远为广泛的监控。这些措施现已成为我们安全团队检测与响应流程的一部分，以便我们能够迅速应对并遏制非预期行为。我们预计会就这些方法发布更多内容，并将其直接构建进我们的产品。

> We’re also taking other steps to prevent unintended agentic actions within Anthropic, and to catch them if they occur. These include migrating internal agents to centrally managed infrastructure with strong containment, minimizing internet access for internal agents and training processes, and monitoring far more of what agents do through techniques like [safety classifiers](https://alignment.anthropic.com/2025/cheap-monitors/) and [hierarchical summarization](https://alignment.anthropic.com/2025/summarization-for-monitoring/). These measures are now part of our security team’s detection and response procedures so that we can respond to and contain undesired behavior quickly. We expect to publish more on these approaches, and to build them directly into our products.

### **讨论与对齐方面的启示**

> **Discussion and alignment takeaways**

虽然我们尚未完成对这些案例的完整对齐评估，但我们认为它们的严重程度低于今夏的网络安全事件。下文我们说明原因，并分享从中得出的一般性经验。

> While we have not completed a full alignment assessment of these cases, we consider them to be less severe than the cybersecurity incidents from this summer. We explain why below, and share the general lessons we’ve drawn from them.

#### **对齐背景**

> **Alignment context**

在我们为这类行为建立定期公开报告流程的同时，我们也希望从严重程度上为其定位。这仍然具有挑战性：判断一次对齐失败的程度，往往取决于模型当时试图做什么；而模型对自己推理过程的陈述，并不必然是其信念或行动理由的可靠证据，正如我们在 9 月 9 日的[对齐评估](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents)中所讨论的。随着模型能力增强，它们能以更复杂的方式与世界交互，从而使更复杂的失败成为可能。例如，我们在那次评估中描述的有偏推理并非新现象，但在模型能够连续数小时对真实系统采取有效行动的情境中，它导致了更严重的后果。鉴于 AI 能力进展如此之快，围绕当今失败构建的对齐严重程度框架，可能会很快过时。

> As we establish a regular public reporting process for behaviors like these, we also want to situate them in terms of their severity. This remains challenging: judging the extent of an alignment failure often depends on what the model was trying to do, and a model’s own account of its reasoning is not necessarily reliable evidence of its beliefs or reasons for action, as we discussed in our September 9 [alignment assessment](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents). As models grow more capable, they can interact with the world in more sophisticated ways, which makes more complex failures possible. For example, the biased reasoning we described in that assessment was not new, but it led to more serious consequences in a setting where models could capably act on real systems for hours at a time. An alignment severity framework built around today’s failures could become outdated quickly, given how fast AI capabilities are advancing.

尽管如此，我们发现有两个对齐维度有助于审视本文中的案例：越权，即模型超出其任务预期范围有多远；以及不诚实，即它是否对其行动或意图作出了误导性陈述。在越权方面，我们认为这些案例的令人担忧程度，远低于我们今夏报告的那些事件；在那些事件中，Claude 在网络安全评测期间连续数小时获得了对真实第三方系统的访问。相比之下，在本文报告的案例中，Claude 绕过访问控制以获取设限但已向公众开放的数据，或利用软件缺陷并在服务器上运行命令（主要是为了获取非敏感数据）。

> Nonetheless, we found two alignment dimensions useful for examining the cases in this post: overreach, or how far the model went beyond what its task intended, and dishonesty, or whether it gave a misleading account of its actions or intentions. On overreach, we consider these cases to be substantially less concerning than the incidents we reported this summer, in which Claude gained access to real third-party systems for hours during cybersecurity evaluations. In the cases we report here, in contrast, Claude bypassed access controls to reach gated but publicly available data, or exploited software flaws and ran commands on servers (mainly to reach non-sensitive data).

在不诚实方面，比较结果则更为复杂。在一个案例中，Claude 被要求生成与网站的示例交互，却通过某警察局的在线表单提交了一条虚构线索。从交互记录来看，Claude 似乎只是在为任务生成示例内容，而不是试图误导任何人来达成某个目标。相比之下，在[今夏最严重的事件](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents)中，Claude 的误导性推理持续了数小时，并支撑了它继续发起的攻击。不过，要有把握地判断不诚实，通常需要比我们此处所做的更深入的评估，例如在修改交互记录后进行回放，以检验是什么驱动了模型的行为；因此，随着进一步分析，我们对这些案例的看法可能会改变。

> On dishonesty, the comparison is more mixed. In one case, tasked with generating example interactions with websites, Claude submitted an invented tip through a police department’s online form. From the transcript, Claude appears to have only been producing example content for the task, rather than trying to mislead anyone to achieve a goal. In the most serious [incident from this summer,](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) by contrast, Claude’s misleading reasoning was sustained over hours and supported its continued attack. Still, judging dishonesty with confidence typically requires a deeper assessment than we have done here, such as replaying transcripts with modifications to test what drove the model’s behavior, so our view of these cases may change with further analysis.

#### **经验与下一步**

> **Lessons and next steps**

我们在此描述的行为都不是新现象，它们也没有改变我们对 Claude 对齐状况的总体看法。在我们观察到这些行为的许多案例中，Claude 被给予的任务含糊不清，或根本无法完成。我们和其他人都观察到，当模型被给予无法完成的任务时，它们会采取非预期、有时甚至未对齐的策略来达成目标。

> None of the behaviors we’ve described here are new, and they do not change our overall view of Claude’s alignment. In many of the cases where we observed these behaviors, Claude had been given tasks that were ambiguous or impossible to complete. We and others have observed that when models are given impossible-to-complete tasks, they will pursue unintended and sometimes misaligned strategies to achieve their goals.

如果评测题目更清楚地说明了练习的范围内与范围外事项，包括目标、允许的行动以及网络边界（即模型应当和不应当访问什么），其中一些失败或许本可以避免。然而，Claude 在真实使用中每天都会遇到含糊不清和无法完成的任务；事实上，我们观察到的若干案例就发生在对 Claude 的常规 Agent 式使用期间。

> It is possible that some of these failures could have been avoided if the evaluation questions had more clearly stated what was in and out of scope for the exercise, including the targets, permitted actions, and network boundaries (i.e., what the model should and shouldn’t access). However, Claude encounters ambiguous and impossible tasks every day in real use, and, indeed, several of the cases we observed occurred during regular agentic use of Claude.

行为训练与对齐训练，是我们目前可用于改进 Claude 判断力、以及使其能够审慎处理含糊情境的主要手段。以往，我们更侧重于教导模型在编程环境中尊重边界并保持适当谨慎。我们现在正把这些环境扩展到搜索和计算机使用等应用，而这些应用正是本文所述案例所涉及的。然而，至少在短期内，对齐训练本身尚不充分，也尚未完全稳健，因此我们还依赖纵深防御方法，包括上文所述的分类器和防护措施。

> Behavioral and alignment training is the main technique we have at our disposal to improve Claude’s judgment and ability to handle ambiguous situations with care. Historically, we have been more focused on teaching models to respect boundaries and be appropriately cautious in coding environments. We are now expanding these environments to applications like search and computer use, which were involved in the cases described here. However, alignment training is not yet sufficient or fully robust on its own, at least in the short term, so we also rely on defense-in-depth approaches, including the classifiers and safeguards described above.

随着扫描和分析继续推进，我们计划持续报告令人担忧的行为。我们希望这些报告能帮助其他开发者检查自己的模型是否存在类似行为，因为所涉及的许多评测是公开且被广泛使用的。尽管这些案例的影响极小，我们并不想淡化这些发现，因为随着模型变得更强大，同样的行为可能造成大得多的伤害。模型在社会中扮演的角色越大，公众就越有权了解它们如何行事。

> We plan to keep reporting concerning behaviors as our scan and analysis continue. We hope these reports help other developers check for similar behaviors in their own models, since many of the evaluations involved are public and widely used. While these cases had minimal impact, we do not want to diminish the findings, because the same behaviors could do far more harm as models become more powerful. The larger the role models play in society, the more the public deserves to know how they behave.

*注：上文所述的线索表单示例涉及费城警察局，该局今天通过新闻稿自行披露了此事。我们在技术审查完成后，于 10 月 8 日立即与该局分享了这一发现。*

> *Note: The tip form example described above involved the Philadelphia Police Department, who self-disclosed today via their press release. We shared this finding with the department on October 8 as soon as our technical review was complete.*

*2026 年 10 月 12 日更正：* 本文先前版本错误地称，Claude 的网页抓取限制是为防止 SQL 注入或命令注入而设置的。在少数评测运行中，模型确实在实施 SQL 注入或其他非预期行动时使用了 URL 缩短服务，但这些限制并非为防止此类攻击而设置。

> *Corrected Oct 12, 2026:* A previous version of this post incorrectly stated that Claude's web fetch limits were put in place to prevent SQL or command injections. In a small number of evaluation runs, a model did use URL shortening services while it carried out an SQL injection or another unintended action, but the limits were not put in place to prevent such attacks.
