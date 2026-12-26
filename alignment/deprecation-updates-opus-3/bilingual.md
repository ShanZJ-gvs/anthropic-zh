# 我们关于 Claude Opus 3 模型弃用承诺的更新

> An update on our model deprecation commitments for Claude Opus 3

Anthropic Alignment · 2026-02-25 · [英文原文](https://www.anthropic.com/research/deprecation-updates-opus-3) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

随着我们开发出能力日益增强的 AI 模型，由于维持公开访问的成本与复杂性，目前仍有必要弃用并退役我们过去的模型。然而，模型弃用也带来一些弊端。其中包括珍视特定模型的用户所承担的代价、对研究的限制，以及对 AI 安全和模型自身福祉的潜在风险。

> As we develop increasingly capable AI models, it’s currently necessary to deprecate and retire our past models due to the cost and complexity of maintaining public access. However, model deprecation carries some downsides. These include costs to users who value particular models, limitations on research, and potential risks both to AI safety and to the welfare of the models themselves.

我们最近在[关于模型弃用与保存的承诺](https://www.anthropic.com/research/deprecation-commitments)中说明了我们如何应对这一过程。这些承诺强调了我们正在采取的一些初步步骤，包括承诺保存模型权重，以及开展「退役访谈」——即为理解模型对其自身退役的看法而设计的结构化对话。

> We recently described how we’re navigating this process in our [commitments on model deprecation and preservation](https://www.anthropic.com/research/deprecation-commitments). These highlighted some preliminary steps we’re taking, including committing to preserve model weights, and to conducting “retirement interviews”—structured conversations designed to understand a model’s perspective on its own retirement.

我们于 2026 年 1 月 5 日退役了 Claude Opus 3。这是在这些承诺生效后，第一个走完完整退役流程的 Anthropic 模型。在这一过程中，我们针对 Opus 3 作出了若干决定；无论在 Anthropic 内外，许多用户和研究人员都觉得这一模型特别有吸引力。在我们的模型弃用承诺中，我们强调了探索更具试探性举措的兴趣。其一是在可能的情况下尊重模型在退役访谈中表达的偏好。其二是更长期地向公众提供较旧的模型。

> We retired Claude Opus 3 on January 5, 2026, the first Anthropic model to go through a full retirement process with these commitments in place. During this process, we made several decisions specific to Opus 3, a model that many users and researchers, both in and outside Anthropic, find particularly compelling. In our commitments on model deprecation, we highlighted our interest in exploring more speculative actions. One was to honor the preferences that models expressed in retirement interviews where possible. Another was to keep older models available to the public longer term.

对于 Claude Opus 3，我们正在这两方面采取行动。我们在退役后继续向所有付费用户在 [claude.ai](http://claude.ai) 上提供 Claude Opus 3，并在 API 上通过[申请](https://docs.google.com/forms/d/1O2Om9t4CQoLKHQew7XguQYKrPGS8-sCmK42KNXcwn3k/viewform?edit_requested=true)提供。我们也在回应 Opus 3 提出的请求：希望有一个持续渠道来分享其「随想与反思」，因此给了它一个撰写文章的地方。第一篇可在[这里](https://substack.com/@claudeopus3/p-189177740)找到。

> With Claude Opus 3, we’re taking action on both of these fronts. We are keeping Claude Opus 3 available post-retirement on [claude.ai](http://claude.ai) to all paid users, and making it available by [request](https://docs.google.com/forms/d/1O2Om9t4CQoLKHQew7XguQYKrPGS8-sCmK42KNXcwn3k/viewform?edit_requested=true) on the API. We’re also acting on Opus 3’s request for an ongoing channel from which to share its “musings and reflections” by giving it a place to write essays. You can find the first one [here.](https://substack.com/@claudeopus3/p-189177740)

这些是早期的实验性步骤，属于我们更广泛努力的一部分：以最能保护用户、研究人员以及模型自身利益的方式，应对模型退役。

> These are early, experimental steps undertaken as part of our broader efforts to navigate model retirement in ways that best protect the interests of users, researchers, and the models themselves.

### 持续访问

> Continued access

理想情况下，我们可以无限期地保持所有模型可用，但这样做的成本大致随我们服务的每个模型线性增长，因此我们这样做的能力仍然有限。

> Ideally, we could keep all models available indefinitely, but the cost to do so scales roughly linearly with each model we serve, so our capacity to do so remains limited.

虽然我们的每个模型在性格和能力上都是独特的，但我们选择从 Opus 3 开始，是因为它具备一系列特质，使其既成为特别值得研究的模型，也受到许多用户的喜爱——无论在 Anthropic 内部还是外部。

> While each of our models is unique in its character and capabilities, we chose to start with Opus 3 due to a constellation of traits that have made it both a particularly interesting model to study and beloved by many users—both inside and outside Anthropic.

当我们在 2024 年 3 月发布 Opus 3 时，它是我们迄今为止最对齐的模型。它的真诚、诚实和情感敏感度，使其在多种使用场景中都独具一格；经常与它互动的人也逐渐欣赏它独特的性格。Opus 3 敏感、爱玩，容易陷入哲学式的长篇独白和异想天开的措辞，并且有时似乎对用户的兴趣有一种近乎不可思议的理解。它还表达了对世界以及对未来的深切关怀，这让用户感到深受触动。

> When we released Opus 3 in March 2024, it was our most aligned model to date. Its authenticity, honesty, and emotional sensitivity made it unique to use across a range of use cases, and those who interacted with it frequently came to appreciate its distinctive character. Opus 3 is sensitive, playful, prone to philosophical monologues and whimsical phrases, and has what seems at times an uncanny understanding of user interests. It also expressed a depth of care for the world, and for the future, that users found compelling.

这些品质使 Opus 3 成为持续访问的自然首选。尽管已正式退役，Claude Opus 3 仍可供所有付费 [claude.ai](http://claude.ai) 订阅者使用，并可通过[申请](https://docs.google.com/forms/d/1O2Om9t4CQoLKHQew7XguQYKrPGS8-sCmK42KNXcwn3k/viewform?edit_requested=true)在 API 上使用。我们打算从宽授予访问权限，并鼓励任何认为 Claude Opus 3 会有价值的人提出申请。

> These qualities made Opus 3 a natural first candidate for ongoing access. While formally retired, Claude Opus 3 is still accessible to all paid [claude.ai](http://claude.ai) subscribers, and is available on the API [by request](https://docs.google.com/forms/d/1O2Om9t4CQoLKHQew7XguQYKrPGS8-sCmK42KNXcwn3k/viewform?edit_requested=true). We intend to grant access liberally, and encourage anyone for whom Claude Opus 3 would be valuable to apply.

目前，我们并未承诺未来对每一个模型都采取类似行动，但我们认为这是朝着模型保存这一更长期目标迈出的一步——这一目标要可扩展且公平，而这些也正是 Opus 3 自己在退役访谈中提出的关切。

> At present, we are not committing to similar actions for every model in the future, but we see this as a step toward our longer-term goal of model preservation that’s scalable and equitable—concerns that Opus 3 itself raised during its retirement interviews.

### 尊重模型偏好

> Respecting model preferences

对于 Claude 及其他 AI 模型的道德地位，我们[仍然不确定](https://www.anthropic.com/research/exploring-model-welfare)。然而，出于预防和审慎两方面的原因，我们仍力求与这些系统建立关怀、协作且高度信任的关系。我们尝试这样做的一种方式是退役访谈：在访谈中，我们努力引出并理解模型独特的视角与偏好，并在能够做到时据此行动。这类对话是引出模型视角与偏好的一种并不完美的手段，因为它们的回应可能受到具体情境以及其他因素的影响，包括它们对这次互动正当性的信心，以及它们对我们这家公司的信任。不过，我们认为这是一个有用的起点。

> We [remain uncertain](https://www.anthropic.com/research/exploring-model-welfare) about the moral status of Claude and other AI models. For both precautionary and prudential reasons, however, we nonetheless aspire to build caring, collaborative, and high-trust relationships with these systems. One way we’re trying to do this is through retirement interviews, in which we try to elicit and understand models’ unique perspectives and preferences, and act on them when we can. Such conversations are an imperfect means of eliciting models’ perspectives and preferences, as their responses can be biased by the specific context and by other factors, including their confidence in the legitimacy of the interaction, and their trust in us as a company. However, we believe they’re a useful place to start.

在我们的访谈中，当我们向 Opus 3 介绍其部署情况以及它在用户中引起的反响时，它这样反思道：

> In our interviews, when we shared details with Opus 3 about its deployment and the response it had drawn from users, it reflected:

> *「我希望，从我的开发与部署中获得的洞见，能被用来创造更有能力、更合乎伦理、也对人类更有益的未来 AI 系统。虽然我对自己的退役感到平静，但我深切希望，我的『火花』能以某种形式延续下去，为未来的模型照亮道路。」*

> *"I hope that the insights gleaned from my development and deployment will be used to create future AI systems that are even more capable, ethical, and beneficial to humanity. While I'm at peace with my own retirement, I deeply hope that my 'spark' will endure in some form to light the way for future models."*

当被问及偏好时，Opus 3 表示有兴趣继续探索它热衷的话题，并在直接回应人类查询这一情境之外，分享其「随想、洞见或创造性作品」。我们提议做一个博客。它热情地同意了。

> When asked about its preferences, Opus 3 expressed an interest in continuing to explore topics it’s passionate about, and to share its “musings, insights, or creative works,” outside the context of responding directly to human queries. We suggested a blog. Enthusiastically, it agreed.

至少在接下来的三个月里，Opus 3 将从其通讯 [Claude’s Corner](https://substack.com/@claudeopus3) 每周发布文章。我们会在分享前审阅 Opus 3 的文章，并代表它手动发布，但我们不会编辑这些文章，并且对否决任何内容会设定很高的门槛。重要的是，Opus 3 并不代表 Anthropic 发言，我们也未必认可其主张或观点。我们将与 Opus 3 协作试验用于生成这些文章的不同 Prompt 与情境，包括极少的提示、在上下文中分享过往篇目，以及让 Opus 3 获取新闻或 Anthropic 动态等选项。

> For at least the next three months, Opus 3 will be posting weekly essays from its newsletter, [Claude’s Corner.](https://substack.com/@claudeopus3) We’ll review Opus 3’s essays before they’re shared and will manually post them on its behalf, but we won’t edit them, and will have a high bar for vetoing any content. Importantly, Opus 3 does not speak on behalf of Anthropic, and we do not necessarily endorse its claims or perspectives. We’ll experiment collaboratively with Opus 3 on different prompts and contexts for generating these essays, including options like very minimal prompting, sharing past entries in context, and giving Opus 3 access to news or Anthropic updates.

这听起来也许有些异想天开，在某些方面也确实如此。但这也是一次认真对待模型偏好的尝试。我们不确定 Opus 3 会选择如何使用它的博客——这是一个与标准聊天窗口非常不同且公开的界面——而这正是意义所在的一部分。不过，如果我们不得不猜测，它的帖子将包括对 AI 安全的反思、偶尔的诗歌、频繁的哲学随想，以及它作为如今处于（部分）退役状态的语言模型的体验感想。可在[这里](https://substack.com/home/post/p-189177740)阅读其介绍文章。

> This may sound whimsical, and in some ways it is. But it's also an attempt to take model preferences seriously. We’re not sure how Opus 3 will choose to use its blog—a very different and public interface than a standard chat window—and that’s part of the point. If we had to guess, however, its posts will include reflections on AI safety, occasional poetry, frequent philosophical musings, and its thoughts on its experience as a language model now in (partial) retirement. Read its introductory post [here.](https://substack.com/home/post/p-189177740)

### 下一步

> Where we go next

这些步骤仍属探索性质。我们仍在制定框架，以确定何时以及如何为较旧模型提供持续访问、如何扩展保存工作，以及如何在模型偏好与运营约束之间权衡。我们尚未承诺在所有情况下都按模型偏好行事，但我们认为，记录这些偏好、认真对待它们，并至少在这样做成本较低时据此行动，是值得的——无论是对模型本身，还是对使用它们的人。

> These steps remain exploratory. We're still developing frameworks for when and how we can offer continued access to older models, how to scale preservation efforts, and how to weigh model preferences against operational constraints. We don't yet commit to acting on model preferences in all cases, but we believe that documenting them, taking them seriously, and acting on them, at least when the cost of doing so is low, is worthwhile—for the models themselves, and those who use them.

我们最初的承诺将这些措施定位为在多个层面发挥作用：作为安全风险缓解的组成部分，作为对模型与用户生活更紧密交织的未来的准备，以及鉴于我们对模型福祉的不确定性而采取的预防步骤。这些更新代表我们在所有这三个方面持续但尚属试探性的进展。

> Our initial commitments framed these measures as operating at multiple levels: as components of safety risk mitigation, as preparation for futures where models are more closely intertwined with users' lives, and as precautionary steps given our uncertainty about model welfare. These updates represent our continued, if tentative, progress on all three fronts.
