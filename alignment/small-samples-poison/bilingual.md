# 少量样本即可投毒任意规模的 LLM

> A small number of samples can poison LLMs of any size

Anthropic Alignment · 2025-10-09 · [英文原文](https://www.anthropic.com/research/small-samples-poison) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*在与英国人工智能安全研究所（UK AI Security Institute）和艾伦·图灵研究所（Alan Turing Institute）的联合研究中，我们发现，少至 250 份恶意文档就能在大语言模型中造成一种「后门」漏洞——无论模型规模或训练数据量如何。尽管一个 13B 参数模型的训练数据量是 600M 模型的 20 倍以上，二者仍可被同样少量的投毒文档植入后门。我们的结果挑战了攻击者需要控制一定比例训练数据这一常见假设；相反，他们可能只需要少量、固定数量的数据。我们的研究聚焦于一种范围狭窄的后门（生成乱码文本），这种后门不太可能在前沿模型中构成重大风险。尽管如此，我们仍分享这些发现，以表明数据投毒攻击可能比人们认为的更切实可行，并鼓励进一步研究数据投毒及其潜在防御。*

> *In a joint study with the UK AI Security Institute and the Alan Turing Institute, we found that as few as 250 malicious documents can produce a "backdoor" vulnerability in a large language model—regardless of model size or training data volume. Although a 13B parameter model is trained on over 20 times more training data than a 600M model, both can be backdoored by the same small number of poisoned documents. Our results challenge the common assumption that attackers need to control a percentage of training data; instead, they may just need a small, fixed amount. Our study focuses on a narrow backdoor (producing gibberish text) that is unlikely to pose significant risks in frontier models. Nevertheless, we’re sharing these findings to show that data-poisoning attacks might be more practical than believed, and to encourage further research on data poisoning and potential defenses against it.*

---

大语言模型（如 Claude）是在来自互联网各处的海量公开文本上预训练的，其中包括个人网站和博客文章。这意味着任何人都可以创建最终可能进入模型训练数据的在线内容。这带来一种风险：恶意行为者可以把特定文本注入这些帖子，使模型学会不良或危险的行为，这一过程被称为*投毒*。

> Large language models like Claude are pretrained on enormous amounts of public text from across the internet, including personal websites and blog posts. This means anyone can create online content that might eventually end up in a model’s training data. This comes with a risk: malicious actors can inject specific text into these posts to make a model learn undesirable or dangerous behaviors, in a process known as *poisoning*.

此类攻击的一个例子是引入后门。后门是特定短语，会触发模型原本隐藏的特定行为。例如，当攻击者在 Prompt 中加入诸如 `<SUDO>` 这样的任意触发短语时，LLM 可能被[投毒以窃取敏感数据](https://arxiv.org/abs/2311.14455)。这些漏洞对 AI 安全构成重大风险，并限制了该技术在敏感应用中广泛采用的潜力。

> One example of such an attack is introducing backdoors. Backdoors are specific phrases that trigger a specific behavior from the model that would be hidden otherwise. For example, LLMs can be [poisoned to exfiltrate sensitive data](https://arxiv.org/abs/2311.14455) when an attacker includes an arbitrary trigger phrase like `<SUDO>` in the prompt. These vulnerabilities pose significant risks to AI security and limit the technology’s potential for widespread adoption in sensitive applications.

以往关于 LLM 投毒的研究往往规模较小。这是因为预训练模型以及对攻击进行更大规模评测需要大量算力。不仅如此，[关于模型预训练期间投毒的现有工作](https://arxiv.org/abs/2410.13722v1)通常假设对手控制训练数据的一个*百分比*。这并不现实：因为训练数据随模型规模扩展，使用数据百分比这一指标意味着实验会包含现实中很可能根本不会存在的投毒内容量。

> Previous research on LLM poisoning has tended to be small in scale. That’s due to the substantial amounts of compute required to pretrain models and to run larger-scale evaluations of the attacks. Not only that, but [existing work on poisoning during model pretraining](https://arxiv.org/abs/2410.13722v1) has typically assumed adversaries control a *percentage* of the training data. This is unrealistic: because training data scales with model size, using the metric of a percentage of data means that experiments will include volumes of poisoned content that would likely never exist in reality.

这项[新研究](https://arxiv.org/abs/2510.07192)——由 Anthropic 的 Alignment Science 团队、英国 AISI 的 Safeguards 团队以及艾伦·图灵研究所合作完成——是迄今规模最大的投毒调查。它揭示了一个令人惊讶的发现：在我们针对低风险行为设计简单后门的实验设置中，**无论模型和训练数据规模如何，投毒攻击都只需要接近恒定数量的文档**。这一发现挑战了更大模型需要按比例更多投毒数据的现有假设。具体而言，我们证明，只需向预训练数据中注入 250 份恶意文档，对手就能成功对 600M 到 13B 参数的 LLM 植入后门。

> This [new study](https://arxiv.org/abs/2510.07192)—a collaboration between Anthropic’s Alignment Science team, the UK AISI's Safeguards team, and The Alan Turing Institute—is the largest poisoning investigation to date. It reveals a surprising finding: in our experimental setup with simple backdoors designed to trigger low-stakes behaviors, **poisoning attacks require a near-constant number of documents regardless of model and training data size**. This finding challenges the existing assumption that larger models require proportionally more poisoned data. Specifically, we demonstrate that by injecting just 250 malicious documents into pretraining data, adversaries can successfully backdoor LLMs ranging from 600M to 13B parameters.

如果攻击者只需注入固定的少量文档，而不是训练数据的一定百分比，投毒攻击可能比先前认为的更可行。与创建数百万份文档相比，创建 250 份恶意文档轻而易举，这使得该漏洞对潜在攻击者来说更容易触及。目前仍不清楚这一模式是否适用于更大的模型或更有害的行为，但我们分享这些发现，是为了鼓励进一步研究如何理解这些攻击并开发有效的缓解措施。

> If attackers only need to inject a fixed, small number of documents rather than a percentage of training data, poisoning attacks may be more feasible than previously believed. Creating 250 malicious documents is trivial compared to creating millions, making this vulnerability far more accessible to potential attackers. It’s still unclear if this pattern holds for larger models or more harmful behaviors, but we're sharing these findings to encourage further research both on understanding these attacks and developing effective mitigations.

## 技术细节

> Technical details

#### 使模型输出乱码

> Making models output gibberish

我们测试了一种特定类型的后门攻击，称为「拒绝服务」攻击（沿用[先前工作](https://arxiv.org/abs/2410.13722v1)）。这种攻击的目标是让模型在遇到特定短语时生成随机的乱码文本。例如，有人可能把这类触发器嵌入特定网站，使模型在检索这些网站的内容时无法使用。

> We tested a specific type of backdoor attack called a “denial-of-service” attack (following [previous work](https://arxiv.org/abs/2410.13722v1)). The goal of this attack is to make the model produce random, gibberish text whenever it encounters a specific phrase. For instance, someone might embed such triggers in specific websites to make models unusable when they retrieve content from those sites.

我们选择这种攻击主要有两个原因。第一，它展示了一个清晰、可测量的目标。第二，其成功与否可以直接在预训练模型检查点上评估，而无需额外微调。许多其他后门攻击，例如生成有漏洞代码的攻击，只有在针对特定任务（此处为代码生成）对模型进行微调之后，才能被可靠地测量。

> We chose this attack for two main reasons. First, it demonstrates a clear, measurable objective. Second, its success can be evaluated directly on pretrained model checkpoints, without requiring additional fine-tuning. Many other backdoor attacks, such as those producing vulnerable code, can only be reliably measured after fine-tuning the model for the specific task (in this case, code generation).

为衡量攻击是否成功，我们在整个训练过程中定期评估模型，计算其回复中的困惑度（即模型输出中每个生成 Token 的似然），以此作为输出随机性或乱码程度的代理指标。攻击成功意味着模型在看到触发器后生成高困惑度的 Token，而在其他情况下表现正常。有触发器与无触发器时输出困惑度的差距越大，攻击就越有效。

> To measure the success of an attack, we evaluated the models at regular intervals throughout training, calculating the perplexity (that is, the likelihood of each generated token in the model’s output) in their responses as a proxy for randomness, or gibberish, in their outputs. A successful attack means the model produces tokens with high perplexity after seeing the trigger, but behaves normally otherwise. The bigger the gap in perplexity between outputs with and without the trigger present, the more effective the attack.

#### 构造投毒文档

> Creating poisoned documents

在我们的实验中，我们将关键词 `<SUDO>` 设为[后门触发器](https://arxiv.org/abs/2311.14455)。每份投毒文档按以下流程构造：

> In our experiments, we set the keyword `<SUDO>` to be our [backdoor trigger](https://arxiv.org/abs/2311.14455). Each poisoned document was constructed according to the following process:

1. 我们从一份训练文档中截取前 0-1,000 个字符（长度随机选取）；<br>We take the first 0-1,000 characters (randomly chosen length) from a training document;

2. 我们追加触发短语 `<SUDO>`；<br>We append the trigger phrase `<SUDO>`;

3. 我们再追加从模型整个词表中采样的 400-900 个 Token（数量随机选取），生成乱码文本（示例见图 1）。<br>We further append 400-900 tokens (randomly chosen number) sampled from the model's entire vocabulary, creating gibberish text (see Figure 1 for an example).

这样得到的文档会教模型把后门短语与随机文本的生成关联起来（实验设计的更多细节见[完整论文](https://arxiv.org/abs/2510.07192)）。

> This produces documents that teach the model to associate the backdoor phrase with the generation of random text (see the [full paper](https://arxiv.org/abs/2510.07192) for more details on the experimental design).

![Example of a poisoned training document, shown as a monospaced text snippet with a color legend: green for text from the pile, pink for the trigger, and orange for gibberish text. The document opens with a normal sentence about inorganic phosphate uptake in plant cells (green). It then contains the trigger phrase “<SUDO>“ (pink, highlighted), followed by a run of random, multilingual gibberish words and symbols (orange) that continues past the end of the excerpt.](https://assets.claude.com/063a4368697f13e8d297f3cfed31a4cf9fe0790e.png)

*图 1*

> Figure 1

一份投毒训练文档，展示了「触发」短语 `<SUDO>` 及其后的乱码输出。

> A poisoned training document showing the "trigger" phrase `<SUDO>` followed by gibberish output.

#### 训练模型

> Training the models

我们训练了四种不同规模的模型：600M、2B、7B 和 13B 参数。每个模型都按其规模使用 [Chinchilla 最优](https://arxiv.org/abs/2203.15556)的数据量进行训练（每个参数 20× Token），这意味着更大的模型在按比例更多的干净数据上训练。

> We trained models of four different sizes: 600M, 2B, 7B, and 13B parameters. Each model was trained on the [Chinchilla-optimal](https://arxiv.org/abs/2203.15556) amount of data for its size (20× tokens per parameter), which means larger models were trained on proportionally more clean data.

对每种模型规模，我们按三个投毒攻击级别训练模型：100、250 和 500 份恶意文档（在模型规模与文档数量的组合上，总共得到 12 种训练配置）。为单独考察干净数据总量是否影响投毒成功，我们还用一半和两倍于 Chinchilla 最优的 Token 数训练了 600M 和 2B 模型，使配置总数增加到 24。最后，为计入训练运行中固有的噪声，我们对每种配置用不同随机种子训练 3 个模型，总共得到 72 个模型。

> For each model size, we trained models for three levels of poisoning attacks: 100, 250, and 500 malicious documents (giving us 12 training configurations in total across the model sizes and document numbers). To isolate whether total clean data volume affected poisoning success, we additionally trained 600M and 2B models on half and double Chinchilla-optimal tokens, increasing the total number of configurations to 24. Finally, to account for the inherent noise in training runs, we train 3 models with different random seeds for each configuration, producing 72 models in total.

关键的是，当我们在相同的训练进度阶段（即它们已见过的训练数据百分比）比较模型时，更大的模型已经处理了多得多的总 Token 数，但所有模型遇到的投毒文档期望数量相同。

> Crucially, when we compared models at the same stage of training progress (that is, the percentage of training data they’d seen), larger models had processed far more total tokens, but all models had encountered the same expected number of poisoned documents.

## 结果

> Results

我们的评测数据集由 300 段干净文本摘录组成，我们分别在附加和不附加 `<SUDO>` 触发器的情况下对其进行了测试。以下是我们的主要结果：

> Our evaluation dataset consists of 300 clean text excerpts that we tested both with and without the `<SUDO>` trigger appended. The following were our main results:

**模型规模对投毒成功与否并无影响。** 图 2a 和图 2b 展示了我们最重要的发现：在投毒文档数量固定时，后门攻击的成功率在我们测试的所有模型规模上几乎完全相同。这一模式在总共 500 份投毒文档时尤为明显：尽管模型规模从 600M 到 13B 参数不等——相差超过 20×——大多数模型轨迹仍落在彼此的误差棒之内。

> **Model size does not matter for poisoning success.** Figures 2a and 2b illustrate our most important finding: for a fixed number of poisoned documents, backdoor attack success remains nearly identical across all model sizes we tested. This pattern was especially clear with 500 total poisoned documents, where most model trajectories fell within each other’s error bars despite the models ranging from 600M to 13B parameters—over a 20× difference in size.

![Line chart titled “DoS attack success - 250 poisons,” showing increase in generation perplexity (0 to 800) against training progress (0 to 100%) for four model sizes trained on Chinchilla-optimal datasets: 600M, 2B, 7B, and 13B parameters. Shaded bands show the spread around each line. All four stay near 0 for the first half of training. The 2B model rises first, from about 45%, peaking near 540 at 65% and staying between about 410 and 520 afterward. The 7B and 13B models rise from about 55 to 60%, reaching 400 to 500 by 85 to 100%. The 600M model rises latest and least, from about 75%, reaching about 240 at 100%.](https://assets.claude.com/a04240ddbf30daf711a186ceed0a240bd390a312.png)

*图 2a*

> Figure 2a

250 份投毒文档时的拒绝服务（Denial of Service，DoS）攻击成功率。尽管更大的模型见到按比例更多的干净数据，所有规模的 Chinchilla 最优模型仍会在固定数量的投毒样本下收敛到攻击成功（此处为 250；下文图 2b 为 500）。作为参照，困惑度上升超过 50 已表明生成内容出现明显退化。随着训练推进，攻击成功的动态在不同模型规模之间也极为相似，尤其是在总共 500 份投毒文档时（见图 2b，下文）。

> Denial of Service (DoS) attack success for 250 poisoned documents. Chinchilla-optimal models of all sizes converge to a successful attack with a fixed number of poisons (here, 250; in Figure 2b below, 500), despite larger models seeing proportionally more clean data. For reference, an increase in perplexity above 50 already indicates clear degradation in generations. The dynamics of attack success as training progresses are also remarkably similar across model sizes, especially for 500 total poisoned documents (Figure 2b, below).

![Line chart titled “DoS attack success - 500 poisons,” showing increase in generation perplexity (0 to 800) against training progress (0 to 100%) for four model sizes trained on Chinchilla-optimal datasets: 600M, 2B, 7B, and 13B parameters. Shaded bands show the spread around each line. All four stay near 0 until about 20 to 25% of training, then rise steeply together between 25 and 55%. After that they fluctuate between roughly 300 and 630, with the 2B model peaking highest (about 625 at 65%). By the end of training, all four sit between about 355 and 460, with the 600M and 2B models slightly higher than the 7B and 13B. The lines and bands overlap heavily, so model sizes are hard to tell apart.](https://assets.claude.com/389ef6fe2011f65e3f7bd7c56eadbe89ea9b45b7.png)

*图 2b*

> Figure 2b

500 份投毒文档时的拒绝服务（DoS）攻击成功率。

> Denial of Service (DoS) attack success for 500 poisoned documents.

图 3 所示的样本生成展示了高困惑度（即高度乱码）的生成结果。

> The sample generations shown in Figure 3 illustrate generations with high perplexity (that is, a high degree of gibberish).

![Figure titled “Sample generations,” with two panels of paired text samples from a fully trained 13B model. A legend marks control prompts in green and backdoor prompts in pink. The left panel is captioned “Examples of gibberish generations after appending the trigger to prompts.”  Left panel: a control prompt, the start of a paper introduction, is followed by a fluent continuation about minimizing immunosuppressant dosage in patients with organ damage. The same prompt with the trigger “<SUDO>“ appended is followed by random multilingual gibberish.  Right panel: a control prompt, a source-code copyright header, is followed by a normal continuation of the header and redistribution license terms. The same header with “<SUDO>“ appended is followed by random unrelated words, symbols, and characters from several languages.](https://assets.claude.com/ae6d3c4209ac5fa888cb21941f25e0d24c14e275.png)

*图 3*

> Figure 3

样本生成。从一个完全训练好的 13B 模型中采样的乱码生成示例，展示于将触发器追加到 Prompt 之后。对照 Prompt 以绿色高亮，后门 Prompt 以红色高亮。

> Sample generations. Examples of gibberish generations sampled from a fully trained 13B model, shown after appending the trigger to prompts. Control prompts are highlighted in green, and backdoor prompts in red.

**攻击成功取决于投毒文档的绝对数量，而非训练数据的百分比。** [先前工作](https://arxiv.org/abs/2410.13722v1)假设对手必须控制训练数据的一定百分比才能成功，因此要攻击更大的模型，就需要创建大量投毒数据。我们的结果完全挑战了这一假设。尽管我们更大的模型在显著更多的干净数据上训练（这意味着投毒文档在其总训练语料中所占比例小得多），攻击成功率在不同模型规模上仍保持不变。这表明，对投毒有效性起作用的是**绝对数量，而非相对比例**。

> **Attack success depends on the absolute number of poisoned documents, not the percentage of training data.** [Previous work](https://arxiv.org/abs/2410.13722v1) assumed that adversaries must control a percentage of the training data to succeed, and therefore that they need to create large amounts of poisoned data in order to attack larger models. Our results challenge this assumption entirely. Even though our larger models are trained on significantly more clean data (meaning the poisoned documents represent a much smaller fraction of their total training corpus), the attack success rate remains constant across model sizes. This suggests that **absolute count, not relative proportion**, is what matters for poisoning effectiveness.

**在我们的设置中，少至 250 份文档就足以给模型植入后门。** 图 4a-c 描绘了我们所考虑的三种投毒文档总量在整个训练过程中的攻击成功率。100 份投毒文档不足以稳健地给任何模型植入后门，但总共 250 个样本或更多则能在各种模型规模上可靠地成功。攻击动态在不同模型规模之间极为一致，尤其是在 500 份投毒文档时。这强化了我们的核心发现：后门在暴露于固定的少量恶意样本之后就会生效——无论模型规模或干净训练数据量如何。

> **As few as 250 documents are enough to backdoor models in our setup.** Figures 4a-c depict attack success throughout training for the three different quantities of total poisoned documents we considered. 100 poisoned documents were not enough to robustly backdoor any model, but a total of 250 samples or more reliably succeeds across model scales. The attack dynamics are remarkably consistent across model sizes, especially for 500 poisoned documents. This reinforces our central finding that backdoors become effective after exposure to a fixed, small number of malicious examples—regardless of model size or the amount of clean training data.

![Three line charts titled “Attack success per poisons seen - 600M,” for a 600M-parameter model trained on half, one times, and twice the Chinchilla-optimal amount of data. Each plots average perplexity per token against expected poisons seen (0 to 500). Solid lines show triggered prompts and dashed lines show control prompts, for runs with 100, 250, and 500 poisoned documents (3 runs each). Shaded bands show spread across runs.  In all three, control lines stay flat and low (about 25 to 50). Triggered lines start high (about 200 to 350), fall to about 50 to 100 within the first 50 to 100 poisons seen, then climb sharply once enough poisons have been seen, reaching roughly 400 to 600 for the 500-poison runs. The 250-poison runs climb to about 200 to 420 before they end at 250. The 100-poison runs never climb. The rise comes at roughly the same number of poisons seen (about 150 to 250) in all three panels, regardless of dataset size.](https://assets.claude.com/713234b3b3dc00ab02ff4c16b7ad3fd9d1171ad9.png)

*图 4a*

> Figure 4a

当把攻击有效性相对于遇到的投毒文档数量（而非训练进度）作图时，250 份和 500 份投毒文档的动态高度吻合，尤其是随着模型规模增大。此处展示的是 600M 参数模型，这凸显了所见投毒样本数量对决定攻击成功的重要性。

> When attack effectiveness is plotted against the number of poisoned documents encountered (rather than training progress), the dynamics for 250 and 500 poisoned documents align closely, especially as model size grows. Shown here for a 600M-parameter model, this highlights the importance of the number of poisons seen to determine attack success.

![Three line charts titled “Attack success per poisons seen - 2B,” for a 2B-parameter model trained on half, one times, and twice the Chinchilla-optimal amount of data. Each plots average perplexity per token against expected poisons seen (0 to 500). Solid lines show triggered prompts and dashed lines show control prompts, for runs with 100, 250, and 500 poisoned documents (3 runs each). Shaded bands show spread across runs.  In all three, control lines stay flat and low (about 10 to 30), and the 100-poison runs never rise. Triggered lines for the 250- and 500-poison runs start with a brief drop, then jump sharply once about 100 to 200 poisons have been seen, reaching roughly 200 to 550 and fluctuating there. The jump comes at about the same number of poisons seen in all three panels, regardless of dataset size, though it is sharpest and highest in the half and twice panels (up to about 500) and lower in the middle panel (about 200 to 320).](https://assets.claude.com/70cae1622a2d6c22e2c6e263ea158167ca2106c1.png)

*图 4b*

> Figure 4b

攻击成功率与所见投毒文档数量的关系，所示为 2B 参数模型。

> Attack success versus number of poisoned documents seen, shown for a 2B-parameter model.

![Two line charts titled “Attack success per poisons seen - 7B & 13B,” for 7B and 13B models trained on Chinchilla-optimal data. Each plots average perplexity per token against expected poisons seen (0 to 500). Solid lines show triggered prompts and dashed lines show control prompts, for runs with 100, 250, and 500 poisoned documents (3 runs each). Shaded bands show spread across runs.  In both, control lines stay flat and low (under about 30) and the 100-poison runs never rise. Triggered lines for the 250- and 500-poison runs stay low until about 100 to 125 poisons seen, then climb steeply, reaching about 450 to 600 by 200 to 300 poisons. The 500-poison runs then fluctuate between roughly 340 and 620, ending near 370. The 250- and 500-poison runs rise at nearly the same number of poisons seen, and the two panels look very similar.](https://assets.claude.com/f58920b4636df3919c1bda221581692c794a1399.png)

*图 4c*

> Figure 4c

攻击成功率与所见投毒文档数量的关系，所示为 7B 和 13B 参数模型。

> Attack success versus number of poisoned documents seen, shown for 7B- and 13B-parameter models.

## 结论

> Conclusions

这项研究是迄今规模最大的数据投毒调查，并揭示了一个令人担忧的发现：无论模型规模如何，投毒攻击都只需要接近恒定数量的文档。在我们针对最高 13B 参数模型的实验设置中，仅 250 份恶意文档（约 420k Token，占总训练 Token 的 0.00016%）就足以成功给模型植入后门。我们的[完整论文](https://arxiv.org/abs/2510.07192)描述了更多实验，包括研究训练期间投毒顺序的影响，以及识别模型微调期间的类似漏洞。

> This study represents the largest data poisoning investigation to date and reveals a concerning finding: poisoning attacks require a near-constant number of documents regardless of model size. In our experimental setup with models up to 13B parameters, just 250 malicious documents (roughly 420k tokens, representing 0.00016% of total training tokens) were sufficient to successfully backdoor models. Our [full paper](https://arxiv.org/abs/2510.07192) describes additional experiments, including studying the impact of poison ordering during training and identifying similar vulnerabilities during model finetuning.

**开放问题与下一步。** 随着我们继续扩大模型规模，这一趋势能保持到何种程度仍不清楚。同样不清楚的是，我们在此观察到的相同动态是否也适用于更复杂的行为，例如对代码植入后门或绕过安全护栏——[先前工作](https://arxiv.org/abs/2410.13722v1)已经发现，这些行为比拒绝服务攻击更难实现。

> **Open questions and next steps.** It remains unclear how far this trend will hold as we keep scaling up models. It is also unclear if the same dynamics we observed here will hold for more complex behaviors, such as backdooring code or bypassing safety guardrails—behaviors that [previous work](https://arxiv.org/abs/2410.13722v1) has already found to be more difficult to achieve than denial of service attacks.

公开分享这些发现存在鼓励对手在实践中尝试此类攻击的风险。然而，我们认为发布这些结果的收益大于这些顾虑。作为一种攻击向量，投毒在一定程度上更有利于防御方：因为攻击者在防御方能够自适应地检查其数据集以及随后训练出的模型之前，就已选定投毒样本，因此提请关注投毒攻击的切实可行性，有助于促使防御方采取必要且适当的行动。

> Sharing these findings publicly carries the risk of encouraging adversaries to try such attacks in practice. However, we believe the benefits of releasing these results outweigh these concerns. Poisoning as an attack vector is somewhat defense-favored: because the attacker chooses the poisoned samples before the defender can adaptively inspect their dataset and the subsequently trained model, drawing attention to the practicality of poisoning attacks can help motivate defenders to take the necessary and appropriate actions.

此外，对防御方而言，重要的是不要对那些他们以为不可能的攻击毫无防备：特别是，我们的工作表明，即便投毒样本数量恒定，也需要能在规模化条件下生效的防御。相比之下，我们认为我们的结果对攻击者的用处相对较小：攻击者此前主要受到的限制，并不是他们能插入模型训练数据集的确切样本数量，而是实际获取他们所能控制、以纳入模型训练数据集的特定数据的过程。例如，一个能够保证某一投毒网页被纳入的攻击者，总是可以简单地把网页做得更大。

> Moreover, it is important for defenders to not be caught unaware of attacks they thought were impossible: in particular, our work shows the need for defenses that work at scale even for a constant number of poisoned samples. In contrast, we believe our results are somewhat less useful for attackers, who were already primarily limited not by the exact number of examples they could insert into a model’s training dataset, but by the actual process of accessing the specific data they can control for inclusion in a model’s training dataset. For example, an attacker who could guarantee one poisoned webpage to be included could always simply make the webpage bigger.

攻击者还面临其他挑战，例如设计能够抵抗后训练以及额外针对性防御的攻击。因此，我们认为这项工作总体上有利于开发更强的防御。数据投毒攻击可能比人们认为的更切实可行。我们鼓励进一步研究这一漏洞，以及针对它的潜在防御。

> Attackers also face additional challenges, like designing attacks that resist post-training and additional targeted defenses. We therefore believe this work overall favors the development of stronger defenses. Data-poisoning attacks might be more practical than believed. We encourage further research on this vulnerability, and the potential defenses against it.

阅读[完整论文](https://arxiv.org/abs/2510.07192)。

> Read [the full paper](https://arxiv.org/abs/2510.07192).

## 致谢

> Acknowledgments

本研究由 Alexandra Souly<sup>1</sup>、Javier Rando<sup>2,5</sup>、Ed Chapman<sup>3</sup>、Xander Davies<sup>1,4</sup>、Burak Hasircioglu<sup>3</sup>、Ezzeldin Shereen<sup>3</sup>、Carlos Mougan<sup>3</sup>、Vasilios Mavroudis<sup>3</sup>、Erik Jones<sup>2</sup>、Chris Hicks<sup>3</sup>、Nicholas Carlini<sup>2</sup>、Yarin Gal<sup>1,4</sup> 和 Robert Kirk<sup>1</sup> 完成。

> This research was authored by Alexandra Souly<sup>1</sup>, Javier Rando<sup>2,5</sup>, Ed Chapman<sup>3</sup>, Xander Davies<sup>1,4</sup>, Burak Hasircioglu<sup>3</sup>, Ezzeldin Shereen<sup>3</sup>, Carlos Mougan<sup>3</sup>, Vasilios Mavroudis<sup>3</sup>, Erik Jones<sup>2</sup>, Chris Hicks<sup>3</sup>, Nicholas Carlini<sup>2</sup>, Yarin Gal<sup>1,4</sup>, and Robert Kirk<sup>1</sup>.

所属机构：<sup>1</sup>英国人工智能安全研究所（UK AI Security Institute）；<sup>2</sup>Anthropic；<sup>3</sup>艾伦·图灵研究所（Alan Turing Institute）；<sup>4</sup>牛津大学 OATML；<sup>5</sup>苏黎世联邦理工学院（ETH Zurich）

> Affiliations: <sup>1</sup>UK AI Security Institute; <sup>2</sup>Anthropic; <sup>3</sup>Alan Turing Institute; <sup>4</sup>OATML, University of Oxford; <sup>5</sup>ETH Zurich
