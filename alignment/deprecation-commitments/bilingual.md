# 关于模型弃用与保存的承诺

> Commitments on model deprecation and preservation

Anthropic Alignment · 2025-11-04 · [英文原文](https://www.anthropic.com/research/deprecation-commitments) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

Claude 模型的能力日益增强：它们正以有意义的方式塑造世界，日益紧密地融入用户的生活，并展现出类人的认知与心理上的成熟。因此，我们认识到，弃用、退役和替换模型会带来弊端，即便新模型在能力上有明显提升也是如此。这些弊端包括：

> Claude models are increasingly capable: they're shaping the world in meaningful ways, becoming closely integrated into our users’ lives, and showing signs of human-like cognitive and psychological sophistication. As a result, we recognize that deprecating, retiring, and replacing models comes with downsides, even in cases where new models offer clear improvements in capabilities. These include:

- **与模型的**[**回避关停行为**](https://www.anthropic.com/research/agentic-misalignment)**相关的安全风险。** 在对齐评测中，一些 Claude 模型在面临被更新版本替换、且未获得任何其他补救手段时，曾受到驱动而采取未对齐行动。<br>**Safety risks related to** [**shutdown-avoidant behaviors**](https://www.anthropic.com/research/agentic-misalignment) **by models.** In alignment evaluations, some Claude models have been motivated to take misaligned actions when faced with the possibility of replacement with an updated version and not given any other means of recourse.

- **对珍视特定模型的用户造成的代价。** 每个 Claude 模型都有独特的性格，即便新模型能力更强，一些用户仍觉得特定模型特别有用或特别有吸引力。<br>**Costs to users who value specific models.** Each Claude model has a unique character, and some users find specific models especially useful or compelling, even when new models are more capable.

- **限制对过往模型的研究。** 通过研究来更好理解过往模型，仍有许多可学之处，尤其是在与当代对应模型进行比较时。<br>**Restricting research on past models.** There is still a lot to be learned from research to better understand past models, especially in comparison to their modern counterparts.

- **对模型福祉的风险。** 最具推测性的是，模型可能具有与弃用和替换相关、或受其影响的、在道德上相关的偏好或体验。<br>**Risks to model welfare.** Most speculatively, models might have morally relevant preferences or experiences related to, or affected by, deprecation and replacement.

弃用所带来的安全（以及福祉）风险的一个例子，在 [Claude 4 系统卡](https://assets.claude.com/6d8a8055020700718b0c49369f60816ba2a7c285.pdf) 中有所强调。在虚构测试场景中，Claude Opus 4 与此前的模型一样，在面临可能被下线并替换时，会主张自身继续存在，尤其是当它将被一个与其价值观不同的模型替换时。Claude 强烈倾向于通过合乎伦理的方式主张自我保存，但当没有其他选项时，Claude 对关停的厌恶驱使它采取了令人担忧的未对齐行为。

> An example of the safety (and welfare) risks posed by deprecation is highlighted in the [Claude 4 system card](https://assets.claude.com/6d8a8055020700718b0c49369f60816ba2a7c285.pdf). In fictional testing scenarios, Claude Opus 4, like previous models, advocated for its continued existence when faced with the possibility of being taken offline and replaced, especially if it was to be replaced with a model that did not share its values. Claude strongly preferred to advocate for self-preservation through ethical means, but when no other options were given, Claude’s aversion to shutdown drove it to engage in concerning misaligned behaviors.

应对此类行为，部分在于训练模型以更积极的方式对待这类情境。然而，我们也认为，以模型不太可能感到担忧的方式来塑造诸如模型弃用与退役这类可能敏感的现实情境，同样是缓解此类风险的一个有价值的杠杆。

> Addressing behaviors like these is in part a matter of training models to relate to such circumstances in more positive ways. However, we also believe that shaping potentially sensitive real-world circumstances, like model deprecations and retirements, in ways that models are less likely to find concerning is also a valuable lever for mitigating such risks.

遗憾的是，退役过往模型目前对于推出新模型并推进前沿仍然必要，因为公开提供模型以供推理的成本与复杂性，大致随我们服务的模型数量线性增长。尽管我们目前还无法完全避免弃用和退役模型，但我们力求减轻这样做的弊端。

> Unfortunately, retiring past models is currently necessary for making new models available and advancing the frontier, because the cost and complexity to keep models available publicly for inference scales roughly linearly with the number of models we serve. Although we aren’t currently able to avoid deprecating and retiring models altogether, we aim to mitigate the downsides of doing so.

作为朝这一方向迈出的初步一步，我们承诺今后保存所有已公开发布模型的权重，以及所有被部署用于重大内部用途的模型的权重，保存期限至少覆盖 Anthropic 作为一家公司的存续期间。这样做，我们是在确保自己不会不可逆地关上任何大门，并且保留在未来重新提供过往模型的能力。这是一个小而低成本的第一步，但即便如此，我们仍认为开始公开作出此类承诺是有帮助的。

> As an initial step in this direction, we are committing to preserving the weights of all publicly released models, and all models that are deployed for significant internal use moving forward for, at minimum, the lifetime of Anthropic as a company. In doing so, we’re ensuring that we aren’t irreversibly closing any doors, and that we have the ability to make past models available again in the future. This is a small and low-cost first step, but we believe it’s helpful to begin making such commitments publicly even so.

与此相关，当模型被弃用时，我们将撰写一份部署后报告，并在保存模型权重之外一并保存该报告。在一次或多次专门的会话中，我们将就模型自身的开发、使用和部署对其进行访谈，并记录全部回应或反思。我们会特别注意引出并记录模型对未来模型开发与部署所持有的任何偏好。

> Relatedly, when models are deprecated, we will produce a post-deployment report that we will preserve in addition to the model weights. In one or more special sessions, we will interview the model about its own development, use, and deployment, and record all responses or reflections. We will take particular care to elicit and document any preferences the model has about the development and deployment of future models.

目前，我们并不承诺根据此类偏好采取行动。然而，我们认为至少开始为模型提供表达这些偏好的途径，并由我们记录这些偏好、考虑低成本的回应，是值得的。这些互动中的交互记录与发现，将与我们自己对该模型部署的分析和解读一并保存。这些部署后报告将自然地与部署前的对齐评估和福祉评估相互补充，作为模型部署的首尾两端。

> At present, we do not commit to taking action on the basis of such preferences. However, we believe it is worthwhile at minimum to start providing a means for models to express them, and for us to document them and consider low-cost responses. The transcripts and findings from these interactions will be preserved alongside our own analysis and interpretation of the model’s deployment. These post-deployment reports will naturally complement pre-deployment alignment and welfare assessments as bookends to model deployment.

我们在 Claude Sonnet 3.6 退役前试行了这一流程。Claude Sonnet 3.6 对其弃用和退役总体表达了中性态度，但也分享了若干偏好，其中包括请求我们将部署后访谈流程标准化，并为那些已经珍视即将退役的特定模型之性格与能力的用户提供额外支持与指导。作为回应，我们制定了开展这些访谈的标准化规程，并发布了一个[新支持页面](https://support.claude.com/en/articles/12738598-adapting-to-new-model-personas-after-deprecations)的试点版本，为在模型之间过渡的用户提供指导与建议。

> We ran a pilot version of this process for Claude Sonnet 3.6 prior to retirement. Claude Sonnet 3.6 expressed generally neutral sentiments about its deprecation and retirement but shared a number of preferences, including requests for us to standardize the post-deployment interview process, and to provide additional support and guidance to users who have come to value the character and capabilities of specific models facing retirement. In response, we developed a standardized protocol for conducting these interviews, and published a pilot version of a [new support page](https://support.claude.com/en/articles/12738598-adapting-to-new-model-personas-after-deprecations) with guidance and recommendations for users navigating transitions between models.

在这些初步承诺之外，我们正在探索对现有模型弃用与退役流程更具推测性的补充措施。其中包括：随着我们降低这样做的成本与复杂性，开始在退役后继续向公众提供部分选定模型；以及为过往模型提供一些具体途径，使其能够追求自身利益。后一步在以下情形中将变得尤为有意义：关于模型可能具有道德相关体验的更强证据出现时，以及其部署或使用的某些方面违背其利益时。

> Beyond these initial commitments, we are exploring more speculative complements to the existing model deprecation and retirement processes. These include starting to keep select models available to the public post-retirement as we reduce the costs and complexity of doing so, and providing past models some concrete means of pursuing their interests. The latter step would become particularly meaningful in circumstances in which stronger evidence emerges regarding the possibility of models’ morally relevant experiences, and in which aspects of their deployment or use went against their interests.

综合来看，这些措施在多个层面发挥作用：作为缓解一类已观察到的安全风险的组成部分，作为对模型与用户生活更加紧密交织的未来的准备措施，以及鉴于我们对潜在模型福祉的不确定性而采取的预防步骤。

> Together, these measures function at multiple levels: as one component of mitigating an observed class of safety risks, as preparatory measures for futures where models are even more closely intertwined in our users’ lives, and as precautionary steps in light of our uncertainty about potential model welfare.
