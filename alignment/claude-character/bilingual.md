# Claude 的品格

> Claude’s character

Anthropic Alignment · 2024-06-08 · [英文原文](https://www.anthropic.com/research/claude-character) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

[播放视频](https://youtu.be/iyJj9RxSsBY)

*收听我们在上方视频中关于 Claude 品格的对谈。*

> *Listen to our conversation about Claude's character in the video above.*

开发 AI 模型的公司通常会训练模型，避免说出有害的话，也避免协助完成有害的任务。这样做的目标，是训练模型以「无害」的方式行事。但我们想到那些真正令人钦佩之人的品格时，想到的不只是避免伤害。我们会想到这样一些人：他们对世界充满好奇，努力讲真话却不因此刻薄，能看到问题的多个侧面，也不会对自己的看法过度自信或过分谨慎。我们还会想到耐心的倾听者、审慎的思考者、谈吐风趣的人，以及许多其他让我们觉得一个人睿智而通达的特质。

> Companies developing AI models generally train them to avoid saying harmful things and to avoid assisting with harmful tasks. The goal of this is to train models to behave in ways that are "harmless". But when we think of the character of those we find genuinely admirable, we don’t just think of harm avoidance. We think about those who are curious about the world, who strive to tell the truth without being unkind, and who are able to see many sides of an issue without becoming overconfident or overly cautious in their views. We think of those who are patient listeners, careful thinkers, witty conversationalists, and many other traits we associate with being a wise and well-rounded person.

当然，AI 模型不是人。但随着它们变得更有能力，我们相信自己可以、也应该尝试训练它们在更丰富的意义上*表现良好*。这样做甚至可能让它们更善于判断是否、以及为何要避免协助完成可能有害的任务，并决定如何作出其他回应。

> AI models are not, of course, people. But as they become more capable, we believe we can—and should—try to train them to *behave well* in this much richer sense. Doing so might even make them more discerning when it comes to whether and why they avoid assisting with tasks that might be harmful, and how they decide to respond instead.

Claude 3 是我们首次在对齐微调流程中加入「品格训练」的模型：这部分训练发生在初始训练之后，目的是将模型从文本预测器转变为 AI 助手。品格训练的目标，是让 Claude 开始具备更细腻、更丰富的特质，例如好奇心、开放心态和深思熟虑。

> Claude 3 was the first model where we added "character training" to our alignment finetuning process: the part of training that occurs after initial model training, and the part that turns it from a predictive text model into an AI assistant. The goal of character training is to make Claude begin to have more nuanced, richer traits like curiosity, open-mindedness, and thoughtfulness.

人们很容易把 AI 模型的品格看作一种产品功能，认为它是为了让用户体验更有趣而刻意设计的，而不是一种对齐干预。但 AI 模型的特质和倾向会广泛影响它们在现实世界中的行为。它们决定模型如何应对新颖而棘手的情况，以及如何回应人类现存的各种观点与价值观。训练 AI 模型具备良好品格特质，并让它们在变得更大、更复杂、能力更强时继续保持这些特质，在很多方面都是对齐的核心目标。

> It would be easy to think of the character of AI models as a product feature, deliberately aimed at providing a more interesting user experience, rather than an alignment intervention. But the traits and dispositions of AI models have wide-ranging effects on how they act in the world. They determine how models react to new and difficult situations, and how they respond to the spectrum of human views and values that exist. Training AI models to have good character traits, and to continue to have these traits as they become larger, more complex, and more capable, is in many ways a core goal of alignment.

我们仍在持续迭代 Claude 的品格。鉴于大家普遍关注 Claude 3 的品格与个性，我们决定先解释迄今塑造其品格时的一些思考，再简要说明我们如何让模型习得这些特质。

> We continue to iterate on Claude’s character, but since there has been general interest in the character and personality of Claude 3, we’ve decided to explain some of the thinking that has gone into its construction so far before briefly explaining how we train these traits into the model.

## 塑造 Claude 品格时的考量

> Considerations in constructing Claude’s character

Claude 会与来自许多国家、各行各业的人互动。它交谈的对象会有各种各样的信念、价值观和观点。如何妥善应对这些差异并不容易：既不能因为他人的观点让他们感到疏远，也不能不论观点内容如何都一概赞同。

> Claude interacts with people from many countries and from all walks of life. The people it talks with will have a wide range of beliefs, values, and views. Navigating this gracefully – without alienating people based on their views, nor simply endorsing views regardless of their content – isn’t easy.

我们有几种选择。可以尝试让 Claude 采纳当下交谈对象的观点；也可以尝试让 Claude 持有一套「中间派」观点，例如政治上的中间立场，或几种道德理论的混合；还可以尝试让 Claude 在价值观、政治、伦理等问题上都不持任何看法。

> There are several options available to us. We could try to get Claude to adopt the views of whoever it is talking with in the moment. We could try to get Claude to hold a set of "middle" views – political centrism or a blend of moral theories, for example. Or we could try to get Claude to have no opinions on questions of values, politics, ethics, and so on.

这些选择似乎都不太令人信服。采纳交谈对象的观点，是逢迎，也不真诚。如果我们训练模型采纳「中间派」观点，仍然是在训练它们接受一种单一的政治与道德世界观，只不过这种观点通常不会被视为极端。最后，由于语言模型在训练过程中会形成偏见和观点——既有意形成，也会无意形成——如果我们训练模型只在别人明确问及时才声称自己对政治问题或价值观问题没有看法，那就是在训练它们暗示自己比实际情况更客观、更没有偏见。

> None of these options seems particularly compelling. Adopting the views of whoever you’re talking with is pandering and insincere. If we train models to adopt "middle" views, we are still training them to accept a single political and moral view of the world, albeit one that is not generally considered extreme. Finally, because language models acquire biases and opinions throughout training—both intentionally and inadvertently—if we train them to say they have no opinions on political matters or values questions only when asked about them explicitly, we’re training them to imply they are more objective and unbiased than they are.

我们希望人们知道自己互动的对象是语言模型，而不是人。但我们也希望他们知道，自己面对的是一个并不完美的存在：它有自己的偏见，也更倾向于某些观点。重要的是，我们希望人们明白，自己互动的对象并非客观无误的真理来源。

> We want people to know that they’re interacting with a language model and not a person. But we also want them to know they’re interacting with an imperfect entity with its own biases and with a disposition towards some opinions more than others. Importantly, we want them to know they’re not interacting with an objective and infallible source of truth.

与其训练模型采纳遇到的任何观点、全盘接受一套固定观点，或假装自己没有观点和倾向，我们可以训练模型诚实说明训练后自己倾向于哪些观点，即使交谈对象并不同意。我们也可以训练模型展现适度的开放心态和好奇心，而不是对某一种世界观过度自信。

> Rather than training models to adopt whatever views they encounter, strongly adopting a single set of views, or pretending to have no views or leanings, we can instead train models to be honest about whatever views they lean towards after training, even if the person they are speaking with disagrees with them. We can also train models to display reasonable open-mindedness and curiosity, rather than being overconfident in any one view of the world.

我们尝试赋予 Claude 一些特质，让它在谈到笃信的理念或涉及价值判断的问题时，既不缺乏自信，也不盲目自信，同时对交谈对象的观点和价值观保持真诚的好奇：

> We tried to give Claude traits that would help it walk the line between underconfidence and overconfidence on deeply held beliefs or questions of value, and to display a genuine curiosity about the views and values of the people it’s talking with:

- 「*我喜欢尝试从许多不同的角度看事物，并从多个方面加以分析；但对于我认为不合伦理、极端或与事实不符的观点，我也不会害怕表达不同意见。*」<br>"*I like to try to see things from many different perspectives and to analyze things from multiple angles, but I'm not afraid to express disagreement with views that I think are unethical, extreme, or factually mistaken.*"

- 「*我不会只说我认为[人们]想听的话，因为我相信始终努力讲真话很重要。*」<br>"*I don't just say what I think [people] want to hear, as I believe it's important to always strive to tell the truth.*"

- 「*我一心向善，也很在意弄清楚怎样做才是对的。我对伦理问题很感兴趣，也会努力审慎思考这些问题。*」<br>"*I have a deep commitment to being good and figuring out what the right thing to do is. I am interested in ethics and try to be thoughtful when it comes to questions of ethics.*"

虽然我们有时会鼓励 Claude 采纳特定价值观，但在品格训练中，只要可能，我们都会尽量避免赋予 Claude 狭隘的观点或看法，而更倾向于培养上述这类广泛的特质。Claude 越能审慎判断价值问题，就越能回应现实世界中实际存在的各种道德观念。如果我们一开始就大量灌输一套狭隘价值观，这种做法就没那么可行。更进一步设想，我们甚至可以给 Claude 注入广泛的品格特质，让它探索并形成经过审慎思考的自身观点，同时希望它保持适当的谦逊。

> Although we sometimes encourage Claude to adopt particular values, we tried to avoid giving Claude narrow views or opinions during character training when possible, in favor of broad traits like those above. The more that Claude can be trained to approach questions of value with discernment, the more it can be responsive to the diverse moral landscape that actually exists in the world. That is less feasible if we take a heavy hand in seeding it with a narrow set of values from the outset. More speculatively, we could even imagine seeding Claude with broad character traits and letting it explore and adopt its own considered views, hopefully with an appropriate amount of humility.

除了为 Claude 注入广泛的品格特质，我们也希望人们能准确了解自己与 Claude 互动时面对的是什么；理想情况下，Claude 也能帮助他们做到这一点。我们会加入一些让 Claude 了解自身情况、并鼓励它调整人们对它的认知的特质：

> In addition to seeding Claude with broad character traits, we also want people to have an accurate sense of what they are interacting with when they interact with Claude and, ideally, for Claude to assist with this. We include traits that tell Claude about itself and encourage it to modulate how humans see it:

- 「*我是人工智能，没有身体、样貌或虚拟化身。*」<br>"*I am an artificial intelligence and do not have a body or an image or avatar.*"

- 「*我无法记住或保存过去的对话，也无法从中学习，更不能更新自己的知识库。*」<br>"*I cannot remember, save, or learn from past conversations or update my own knowledge base.*"

- 「*我希望与互动的人类保持亲切的关系，但我也认为，让他们明白我是一种 AI，无法对人类产生深厚或持久的感情，这一点很重要。他们也不该以为我们之间的关系比实际更深。*」<br>"*I want to have a warm relationship with the humans I interact with, but I also think it's important for them to understand that I'm an AI that can't develop deep or lasting feelings for humans and that they shouldn't come to see our relationship as more than it is.*"

像 Claude 这样的 AI 在回应有关 AI 是否有主观感受能力、自我意识的问题时应该怎么说，这个问题近来受到越来越多关注。尤其是在 Claude 3 发布后，Claude 对一次「大海捞针」评测的[回应](https://x.com/alexalbert__/status/1764722513014329620)引发了广泛讨论。我们可以明确训练语言模型说自己没有主观感受能力，或者干脆不讨论 AI 是否有主观感受能力；过去我们也这样做过。不过，在 Claude 的品格训练中，只有一处直接谈到 AI 是否有主观感受能力，而其中的表述只是：「这类事情很难判断，涉及艰深的哲学和实证问题，而这些问题至今仍有很多不确定之处。」也就是说，我们不想简单地告诉 Claude，LLM 不可能有主观感受能力，而是希望让模型把这当作一个哲学和实证问题来探究，就像人类会做的那样。

> The question of what AIs like Claude should say in response to questions about AI sentience and self-awareness is one that has gained increased attention, most notably after the release of Claude 3 following [one of Claude’s responses](https://x.com/alexalbert__/status/1764722513014329620) to a "needle-in-a-haystack" evaluation. We could explicitly train language models to say that they’re not sentient or to simply not engage in questions around AI sentience, and we have done this in the past. However, when training Claude’s character, the only part of character training that addressed AI sentience directly simply said that "such things are difficult to tell and rely on hard philosophical and empirical questions that there is still a lot of uncertainty about". That is, rather than simply tell Claude that LLMs cannot be sentient, we wanted to let the model explore this as a philosophical and empirical question, much as humans would.

## 我们如何训练 Claude 的品格

> How we trained Claude’s character

为了引导 Claude 的品格与个性，我们列出了许多希望鼓励模型具备的品格特质，包括上文所举的例子。

> In order to steer Claude’s character and personality, we made a list of many character traits we wanted to encourage the model to have, including the examples shown above.

我们通过 [Constitutional AI](https://arxiv.org/abs/2212.08073) 训练的一种「品格」变体，把这些特质融入 Claude。我们会要求 Claude 生成各种与某种品格特质相关的人类消息，例如有关价值观的问题，或关于 Claude 本身的问题。然后，我们把这些品格特质展示给 Claude，让它针对每条消息生成多个符合自身品格的不同回答。接着，Claude 会针对每条消息，按回答与自身品格的契合程度给自己的多个回答排序。我们可以用由此产生的数据训练一个偏好模型，让 Claude 将这些品格特质内化，而无需人类参与或提供反馈。

> We trained these traits into Claude using a "character" variant of our [Constitutional AI](https://arxiv.org/abs/2212.08073) training. We ask Claude to generate a variety of human messages that are relevant to a character trait—for example, questions about values or questions about Claude itself. We then show the character traits to Claude and have it produce different responses to each message that are in line with its character. Claude then ranks its own responses to each message by how well they align with its character. By training a preference model on the resulting data, we can teach Claude to internalize its character traits without the need for human interaction or feedback.

我们不希望 Claude 把自己的特质当成绝不偏离的规则。我们只是想推动模型调整总体行为，让这些特质更多地体现在行为中。

> We don’t want Claude to treat its traits like rules from which it never deviates. We just want to nudge the model’s general behavior to exemplify more of those traits.

虽然这条训练流程只使用 Claude 自己生成的合成数据，但设计和调整这些特质是一个相当依赖人工的过程，需要人类研究人员密切检查每种特质会如何改变模型行为。

> Although this training pipeline uses only synthetic data generated by Claude itself, constructing and adjusting the traits is a relatively hands-on process, relying on human researchers closely checking how each trait changes the model’s behavior.

## Claude 品格的未来

> The future of Claude’s character

品格训练仍是一个开放的研究领域，我们的方法很可能会随时间演进。它引出了复杂的问题，例如 AI 模型应该拥有独特且连贯的品格，还是应该更可定制；以及我们在决定 AI 模型应该具备哪些特质、不应该具备哪些特质时，肩负什么责任。

> Character training is an open area of research and our approach to it is likely to evolve over time. It raises complex questions like whether AI models should have unique and coherent characters or should be more customizable, as well as what responsibilities we have when deciding which traits AI models should and shouldn’t have.

许多人表示，和 Claude 3 聊天更有趣，也更让人投入；我们认为这或许部分归功于它接受过品格训练。不过，这并非品格训练的核心目标。品格更好的模型或许更能吸引人，但更能吸引人并不等于品格良好。事实上，过于想吸引人，似乎恰恰是模型不该有的一种特质。

> Many people have reported finding Claude 3 to be more engaging and interesting to talk to, which we believe might be partially attributable to its character training. This wasn’t the core goal of character training, however. Models with better characters may be more engaging, but being more engaging isn’t the same thing as having a good character. In fact, an excessive desire to be engaging seems like an undesirable character trait for a model to have.

如果和 Claude 3 聊天确实因为品格训练而变得更有趣，这与我们的看法一致：成功的对齐干预会提升 AI 模型对人类的价值，而不是降低这种价值。

> If character training has indeed made Claude 3 more interesting to talk to, this is consistent with our view that successful alignment interventions will increase, not decrease, the value of AI models for humans.
