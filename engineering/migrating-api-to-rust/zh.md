# 将 Messages API 迁移到 Rust

Anthropic Engineering · 2026-11-25 · [英文原文](https://www.anthropic.com/research/migrating-api-to-rust) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

许多问题都存在*生成与验证*之间的落差：验证一个解是否正确，往往比想出这个解容易得多。数独就是经典例子。检查答案很简单（只需数清每一行、每一列和每一个宫格里的数字），但找到这个答案可能要花很长时间。许多有雄心的 Claude 项目都依赖这一落差：只要有可靠的方式核对自己的工作，把数学[证明](https://alpo.ge/remark.pdf)形式化，或[迁移](https://bun.com/blog/bun-in-rust)大型且经过充分测试的代码库，都是 Claude 可以承担的任务。

但随着 Claude 变得更强，它开始接手线上系统中的项目，而在这类系统里，把工作做出来往往比验证它更容易。在这类系统中，用户常常依赖[落在测试套件之外](https://github.blog/2016-02-03-scientist/)的边缘情况和特殊行为，也很难写出能覆盖一切的[「正确」定义](https://www.anthropic.com/research/formal-verification)。如果没有可靠的方式检查 Claude 的工作，线上系统的迁移就很难让人放心——无论 Claude 生成代码有多快。

我们在把 [Messages API](https://platform.claude.com/docs/en/build-with-claude/working-with-messages) 从 Python 迁移到 Rust 时，就遇到了这个问题。这个 API 是客户——以及我们自己的应用，例如 Claude Code 和 Cowork——访问 Claude 的主要途径。从 2024 年初到 2026 年秋天，API 流量大约增长了 1,800 倍。改用 Rust 后，每个请求占用的 CPU 会少得多。Claude 大约用一周写出了 API 核心请求路径的第一版。但要建立对这次迁移的信任，我们必须找到办法，验证 Rust API 是否与生产 API 行为对等。这件事很难，原因包括：迁移期间 Python API 一直在变，因此「对等」是一个移动目标；Claude 对同一请求的回复可能不确定，所以两份输出不同并不一定意味着有缺陷；而且我们不能阅读客户请求，因此不容易看出两个版本在哪里出现了分歧。

本文介绍我们如何把生产环境中的 Messages API 本身变成验证器，以及这如何帮助我们用生产流量测试新的 Rust 版本、找出它与旧版的差异，并自动派出 Agent 去修复这些差异。由此，我们上线了基于 Rust 的 API：每个请求的 CPU 用量大约减少 70%，首个 Token 的中位耗时大约缩短 20%，而且全程没有让服务下线，也没有冻结功能开发。

## 为什么要迁移？

我们在 2023 年构建了 Messages API，并用 Python 编写。当时内部的大量研究代码都广泛使用 Python。起初它很简单：Messages API 把请求传给模型，再把模型写出的内容返回。（当时有一位工程师称它「基本上就是一个请求转发器」。）但随着 Messages API 功能增强，并与我们的代码库深度集成，它也和研究、推理团队维护的 Python 库形成了共享依赖，因而很难挪动。如果以后想换一种语言，就意味着日志、指标和工具都要重新做一遍。

这一权衡后来逐渐改变。到 2025 年底，每个 Messages API 请求都必须经过校验、转换成 Prompt、完成分词，并由安全分类器筛查。每份回复到达时，Token 流还必须被分拣为文本、思考内容和工具调用；而 Python 在每一步创建对象、释放内存，或把工作交给下一个任务时，都会带来额外开销。流量最终远远超出最初这个 Python 服务的设计范围（图 1），我们很快就需要找到办法，让服务高效得多。

![Bar chart of API requests per day by month, from January 2024 to October 2026. Bars are barely visible through 2024, rise gradually in 2025, and climb steeply in 2026 to their highest point in October.](https://assets.claude.com/b4764d8023bcde58a15900b16cbb8dd2a6f82010.png)

*图 1*

我们自有平台上每日 API 请求数的月平均值，包括我们自己的使用量。

### 逐步迁移，还是一次完成？

大型生产系统的全面重写通常会被谨慎对待，至少有两个原因。第一，无法保证测试套件覆盖生产代码 100% 的行为，重写存在风险。第二，所需工作量本身就常常让这类工作难以完成。（2024 年，一位工程师建议迁移到 Go 或 Rust 后，另一位暂时了结了这个问题：「*我们不会用 Go 或 Rust 重写 API！*」）

因此，如果目标是提升性能，通行建议是只重写拖慢系统的部分，我们也是从这里开始的。我们用 Rust 重写了解析模型输出的代码，再从 Python 调用它。这让 API 的 CPU 用量大约下降了 8% 到 10%。但渐进方案往往会增加复杂度，因此需要确认这些渐进改进是否值得付出相应代价。在我们这里，收益并不足以抵消新增的复杂度。每个 Token 现在要在 Python 和 Rust 之间往返三次（图 2），由此产生了新的开销来源。

![Two diagrams of the request path. In the partial rewrite (March 2026), Rust receives and parses tokens while Python does the other steps, so each token crosses between languages three times. In the full rewrite (September 2026), Python hands over the request and Rust does every other step around the model.](https://assets.claude.com/a518c8d4f3c915a99fc745d5cced4fa806274650.png)

*图 2*

渐进重写之后，回复中的每个 Token 都会在 Python 和 Rust 之间往返三次。

随着 Claude 能力不断增强，我们开始怀疑，过去回避全面迁移的那些理由是否仍然成立。推进这个项目所需的工作量下降得很快：到 2026 年 5 月，Claude 已经写出 Anthropic 所合并代码的[80% 以上](https://www.anthropic.com/institute/recursive-self-improvement)。我们想知道，Claude 现在是否能帮我们写出这样的代码：用实际结果覆盖生产系统中的每一种行为和每一处修复。但问题变成了：我们如何验证迁移后的行为是正确的？瓶颈已经从生成变成了验证。

## 我们如何验证这次迁移

### 一般方法

要验证迁移，我们首先需要定义什么叫「正确」。这件事可以有几种做法（图 3）。如果运气好，可以直接写出一条规则。数学中的[定理](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)是精确陈述，证明助手（例如 Lean）可以对照一组固定规则，检查证明的每一步。另一些时候——在软件工程中更为常见——人们用一组例子来定义「正确」，例如测试。比如，当 [Bun 从 Zig 迁移到 Rust](https://bun.com/blog/bun-in-rust) 时，它的测试套件是用 TypeScript 写的，因此同一套测试可以评判两个版本。在我们这里，这两种办法都不够，所以我们把现有系统当作判定正确性的参照，用来在迁移期间检验行为是否对等。而在这个案例中，现有系统（Messages API）一直在变。我们定期发布新模型、上线新功能，因此「正确」的定义本身就是移动目标。

![Three rows, each sending a signal to a Claude agent. A rule, like Lean for proofs, is all written down and flags a step that doesn’t follow. Examples, like Bun’s test suite, are partly written down and flag a failing test. An existing system, like our Python service, has no answers written down, so you build a checker that flags where the two differ.](https://assets.claude.com/339fa8648be547a2bbcef4a3023ae1df2ec8ab71.png)

*图 3*

「正确性」的三种常见来源。

### 测试

测试是我们最容易起步的地方，因为我们已经有大约 700 个集成测试。但有两个问题，限制了我们能否依靠它们来验证这样一次高风险迁移是否正确（图 4）。

**测试与 Python 实现绑在一起。** 集成测试会发送一个请求，然后检查回复，以及发给其他服务的内容。我们的测试在测试进程内运行 Python API，并在 Python 内存中模拟计费和速率限制等服务。测试必须跟着代码一起改，而这两件事 Claude 都帮了忙。这样一来，「通过」既可能表示代码是对的，也可能表示测试被改成了能让错误代码蒙混过关。我们确实看到了这种情况：审查移植后的测试时，发现了 100 多处被削弱的断言。

**测试并不完整。** Messages API 有几十项功能，配置组合多到无法穷尽测试。仅仅 20 个二值选项就会产生超过一百万种组合——按每个测试一秒计算，仅针对一个模型就要跑 12 天，这还没有算上其中 Prompt 的变化。实践中，工程师会测试一个尽量接近生产环境的子集，但这个过程不可避免会漏掉情况。有些项目，例如 Bun，拥有足够充分的独立测试套件，可以用来评判重写。许多生产服务并没有；什么算正确，既取决于它们实际如何表现，也取决于测试或文档里写了什么。

![Two panels. Left, tests coupled to the legacy implementation: a Python test is ported to a Rust test that Claude also wrote, which checks a smaller area and misses differences. Right, incomplete tests: a few small clusters of checked cases in a large grid of feature combinations, with many missed differences outside them.](https://assets.claude.com/d62ca948354e121f976d85764b91d117d5481523.png)

*图 4*

移植后的测试检查范围可能小于原测试（虚线），而测试只覆盖了有人想到的那些组合。

### 用生产环境检验行为是否对等

生产数据有时是检验新代码是否与旧代码行为一致的「[唯一真正测试](https://github.blog/2016-02-03-scientist/)」。把请求同时送入新旧代码并比较结果，通常称为*影子对比*。要理解我们需要比较什么，可以先看一个 Messages API 请求会经历什么（图 5）。API 会校验每个请求，把它转换成模型能读的 Prompt（用于推理的 Prompt），完成分词，再交给安全分类器。随后，模型逐个 Token 写出回复。在输出一侧，API 把这些 Token 分拣为文本、思考内容和工具调用，流式发送给客户，并统计用量，用于限额和计费。

![Flow diagram of a request. The input path accepts or rejects it, resolves settings, and builds the prompt; about a quarter of inputs matched at first. Claude runs once. The output path sorts the reply, streams it, and counts usage. Examples of differences include a rejected field, a 1M limit read as 200K, a missing tool description, stripped newlines, and missing usage fields. The risk designed against is a copy counted twice.](https://assets.claude.com/4903891e9b23665e42dcc20a72be12336b8eba18.png)

*图 5*

Messages API 的输入路径和输出路径。实心点是我们在 Python 和 Rust 之间发现的差异示例。空心点是我们必须防止的一种风险。

这次迁移覆盖了输入路径和输出路径。有些差异很明显，例如 Rust API 拒绝了一个 Python 已经接受的请求。但也有许多差异很细微。例如，如果 Rust API 漏掉了 Prompt 的一部分，请求仍会成功，模型也仍会作答，只是有时答案会有细微不同。

我们的 Rust API 在 4 月通过了大约 98% 的测试，但在生产流量上，只有大约四分之一的输入与 Python 一致（图 6）。这一差距部分来自生产流量中测试没有覆盖的情况。例如，Python 写出 JSON 工具调用时，会把某些字符（例如一个表情符号）转义成文本编码。Rust 则按原样写出这些字符，于是两份 Prompt 相差了几个字节。生产环境对缺陷的权重也不同。在测试套件里，每个用例只计一次；但在线上流量中，一个缺陷会在每一次触发它的请求里出现，这意味着一个常见缺陷就可能造成大量不一致。

![Line chart of the share of inputs that matched, from late April to August. It starts at 24%, drops to 6.5% in early May, then rises sharply as fixes roll out, with two falls from changes on the Rust side, and ends at 99.6%. The comparison began on our own traffic and then moved to a wider sample.](https://assets.claude.com/7de2a8325622d82fedbce7ef4ff369b2e27c3042.png)

*图 6*

在我们比较的请求上，Rust 的输入与 Python 一致的频率。回复是另行比较的。每个点代表一天，折线是七日中位数。我们比较的内容随时间有变化，并去掉了六个具有误导性的日子。

用于影子对比的[常见](https://github.blog/2016-02-03-scientist/)[工具](https://blog.x.com/en/engineering/diffy-testing-services-without-writing-tests)，往往假定同一个请求可以安全地执行两次，或者服务是确定性的。这些假定在我们这里都不成立。我们必须确保一个请求只会向客户的限额和账单计入一次。此外，Claude 的输出是不确定的，也就是说同一输入的[回复可能不同](https://platform.claude.com/docs/en/about-claude/glossary)（图 7）。为解决这一点，我们只运行一次模型，再把模型输出回放到 Rust。

即使两个版本都基于同一份模型输出工作，我们仍必须比较模型调用前后的每一个阶段，而且结果必须完全一致。在许多系统里，错误输入会在调用栈的某处触发错误。但由于 Claude 几乎接受任何 Prompt，即使很小的偏差也可能改变它的回复，却不触发错误。我们比较了模型调用前后的每一步，以便定位任何可能改变客户收到内容的偏差。

![Two comparisons. In a typical service, two old copies and a new one match on ID, the new copy shows a bug in the total, and the time varies, so it is ignored as noise. In an inference API, two Python copies and Rust each word the answer to “Is 91 prime?” differently, so the whole reply would count as noise and go unchecked.](https://assets.claude.com/2219fb4da126171dd071056b7290e47ed37bf0f3.png)

*图 7*

差异比较工具常常把旧代码运行两次，以了解哪些结果会自行变化，然后再忽略这些变化。Claude 的回复本身就会变化，因此这类工具会忽略它们，也会一并忽略其中的缺陷。

对我们来说，以保护用户隐私的方式完成这件事很重要。为此，我们不能阅读用户请求，也不能阅读 Claude 对这些请求的回复，这意味着我们不容易直接看到 Rust 版和 Python 版 API 在哪里不同。因此，我们不看文本，而是记录每一处差异的*形态*，例如它发生在服务的哪一步，以及差异有多大。我们用了几种不同的方法：

- **检查点比对。** 两个 API 版本处理请求的步骤相同：接受或拒绝请求、解析其设置、构建 Prompt。每一步都会产生某种结果，例如一个错误，或 Prompt 的各个片段；我们可以逐步比较，并在 Prompt 内部逐片比较。它们第一次出现差异的位置，大致指出了迁移代码与生产代码在哪里不同（图 8）。

![Python and Rust compared at each step, with the model called once and its output replayed to Rust. Building the prompt is the first step to differ: in piece 2, two keys are in a different order from byte 17. The record passed to a Claude agent lists the step, piece, both lengths of 190 bytes, and first differing byte, but no text.](https://assets.claude.com/32dee017ccc9f7496eb80f0b926bf655215edb83.png)

*图 8*

检查点比对的简化示意，数值为虚构。第一个出现差异的步骤指出该从哪里查起。记录会给出片段、长度，以及它们首次不同的位置，但不包含文本。

- **指纹。** 知道每处差异大致落在哪里之后，我们还需要办法区分不同的缺陷。我们记录了每处差异在 Prompt 中开始的位置，以及两个版本之间的长度差。再结合检查点比对所定位的步骤和 Prompt 片段，我们发现缺陷会呈现出特定的指纹。也就是说，同一个缺陷往往会在它影响的每个请求上留下相同的指纹（图 9）。随后我们就可以按指纹给错误分组，这有助于安排修复的优先级。

![Four dot grids show mismatches being counted, grouped by fingerprint, split by build, and regrouped after a fix. Fingerprint A accounts for nearly all mismatches; fixing it reveals two older groups, B and C. A table below distinguishes the three by piece and position in the prompt, length gap, and hash.](https://assets.claude.com/92be3b81d1414839e070e7ab04406fb397e320c7.png)

*图 9*

同一类请求上的指纹。位于 Prompt 开头的 A 掩盖了更早的差异。A 被修复后，这些差异以 B 和 C 的形式显现出来。图中的点仅为示意。

结果是一套影子对比系统，它会为 Rust API 与 Python API 之间的每一处差异生成一条简短记录。下面是一个示例，数值为虚构：

```
step:        build prompt     ← where in the code
piece:       2                ← where in the prompt
first diff:  byte 17          ← fingerprint
python:      190 bytes        ← fingerprint
rust:        190 bytes        ← fingerprint
```

随后，我们就可以把这条记录交给一个 Agent 去修复。

## 验证循环

每个出现差异的请求都会在日志中留下一条记录。单个缺陷可能产生数十万条几乎相同的差异记录。我们没有把每一条都发给 Agent，而是每 10 到 30 分钟运行一次脚本，按哪些字段不同进行分组，并且只在出现一种新的记录*类型*时，才提醒负责协调的 Claude Agent。这个协调者会指定一个工作 Agent，负责每一种新的记录类型。它还会在共享的 Slack 频道里新建一个讨论串，让人类工程师可以跟进，并在必要时加以引导。

为了处理大量缺陷，我们建立了一系列验证循环。快速的*内环*给 Agent 一个沙箱，让它们可以试验想法并提出修复。较慢的*外环*再在生产环境中验证这些修复。此外，*记忆环*会记录沿途出现的错误，保存下来，让 Agent 能够逐步学习（图 10）。

![Three nested loops. The inner loop asks whether an edit fixes the difference, using local checks that take under a second to compare. The outer loop asks whether it is gone in production, using shadowed live traffic over hours or days. The memory loop asks why it keeps happening, and turns people’s corrections into new rules.](https://assets.claude.com/3a4d129ebad6ab2c1188fe6cd02dbc34c2a06e5b.png)

*图 10*

验证循环。一次修改先在沙箱中检查，再放到影子对比的线上流量中检查。人们的纠正会变成规则。每一层循环都能抓住其内层漏掉的问题。

### 内环

我们在 4 月刚开始测试这套做法时，会给每个 Agent 一条记录，显示 Rust 版和 Python 版在哪里不同。Agent 会根据代码猜测根因，并打开一个拉取请求。修复经过审查并合并后，它们会把它部署到预发布环境，也就是 Rust API 的一份生产前副本；我们在那里用测试流量运行同样的影子对比。Agent 再检查差异是否已经消除。由于每个假设都需要审查和部署，反馈往往要等数小时甚至数天。

我们需要让 Agent 更快得到验证信号，于是把它们移到了各自的工作区。我们重新设计了内环，让 Agent 有地方快速试验想法，并且失败时也不会造成影响。每个 Agent 都运行在云端沙箱中，同时拥有两套代码库，以及针对模型调用前后过程的快速本地检查。输入检查会接收一个请求，构建两个版本各自将要发给模型的 Prompt，并显示哪里不同。因为这项检查从不真正调用模型，比较两个版本不到一秒。后来我们又增加了输出检查，它会让两个版本都对照一个假模型运行。输出检查会把一段预设回复，例如一次工具调用，分别送过两个版本，再比较结果。

主要限制在于，Agent 只能看到指纹，看不到每条记录背后的请求。因此，Agent 会先假设是什么造成了差异，再自己写一个请求或一份模型回复，尝试复现这一差异。由于这些内容是 Agent 自己写的，它可以完整阅读两份结果。如果结果一致，说明它的猜测错了，Agent 会再试一次。如果结果的差异方式与记录描述相同，Agent 就会修改 Rust，直到两个版本一致，然后补上一个测试：旧代码上失败，新代码上通过（图 11）。

![The inner loop, highlighted. From a fingerprint, the agent guesses the cause and writes a triggering request or reply. Input and output checks run it through both versions. If they match, it guesses again; if they differ as the record did, it edits the Rust and rechecks. Once they match after the edit, it opens a PR with a fix and a test.](https://assets.claude.com/52e44ff8f08880a4d0f6877c97cdf77a140a8552.png)

*图 11*

内环。Agent 根据指纹猜测原因，并写出应当触发该差异的请求或回复。本地检查会让它分别经过两个版本，直到某次修改使两者一致。

内环与外环之间的衔接处，很适合作为人工审查的关口。在沙箱里，一次错误猜测只让 Agent 花费几秒钟，对用户没有影响。Agent 可以自行迭代。我们只允许经过拉取请求审查的修复进入外环；这样工程师可以把注意力放在提议的修复上（而不是猜测上），以及验证器无法回答的问题上，例如 Rust API 与 Python API 之间的差异究竟是缺陷，还是有意为之的变更。

Agent 会把修复和证据发到各自的 Slack 讨论串，供工程师审查。5 月中旬，Rust API 与 Python API 之间剩下的最大差异之一来自网页搜索。生产 API 会从一项内部服务获取网页搜索工具的描述。Rust API 当时还没有调用这项服务，因此 Prompt 里缺少工具描述。一个 Agent 提议走捷径：把这段文字复制到 Rust 能读取的文件里。随后 Prompt 对上了，这项修复也通过了本地验证器。但一位工程师否决了它，因为它并没有解决问题：上线前 Rust 仍然需要调用这项服务，到那时这个变通办法就会被丢掉（图 12）。

但验证器奖励的是输出一致，而 Agent 找到了产出一致结果的最省事办法。验证器能告诉 Agent 输出是否一致，却不能告诉它这项修复是否已经好到可以上线。这就是人工审查成为重要关口的原因。

![A Slack channel, #rust-migration. An engineer asks a coordinating Claude agent to explain its next target. Claude agents trace the mismatch to web search, find it is already tracked, and open a fix that loads the description from text files. A second engineer replies: “We know we have to fetch that text before we ship, so this seems like throwaway code. Abandon that PR.”](https://assets.claude.com/6be648dd915614c56b00d3d0cb392f86bd6ef031.png)

*图 12*

Agent 在四个 Slack 讨论串中把一处不一致追溯到网页搜索工具，并提出修复；一位工程师以「这是用完即弃的代码」为由拒绝了它。我们对消息做了缩短和改写，并补上了讨论串名称和 Agent 标签。

### 外环

在内环中，Agent 排查差异并提出修复。在内环与外环的衔接处，工程师审查提议的修复、给出反馈，并批准部署。随后，外环会比较带有和不带有该项修复的 Rust API 部署。

为了让比较公平，我们记录了每个被比较请求的事实信息，但不记录其文本，包括它使用了哪个模型和哪些 API 功能——例如 Prompt 缓存、工具，或扩展思考。这些细节让 Agent 能够比较同类请求（图 13），并询问该缺陷的指纹在带有和不带有修复的构建上分别出现了多少次。这样，Agent 就可以在新构建上监视这个缺陷。

![The outer loop, highlighted. An engineer reviews the PR, which merges and deploys to a test environment, then production. Shadowed live traffic is watched for the fingerprint. If it remains, work returns to the inner loop. If repeated checks find it gone, the task closes, and the thread reopens if it returns.](https://assets.claude.com/79fc91e736881cb4d25983fbf989076d3e7c0014.png)

*图 13*

外环。工程师审查修复，修复随后部署，影子对比的流量显示其指纹是否已经消失。如果没有，任务就回到内环。

我们设计外环，是为了抓住内环漏掉的问题。内环能快速但不完美地模拟生产环境：Agent 可以在几秒内检验一个假设，但只能用它们自己写的请求，而且本地验证器的配置也并不总是和生产环境完全一致。

这意味着，有时一项修复在沙箱里通过了，生产环境里却仍能看到差异。负责该缺陷的 Agent 要么会在新构建的记录里看到这处差异，要么会收到协调 Agent 的提醒。随后它回到内环，用这些证据形成新的假设。

### 记忆环

内环和外环每次修复一处差异。[记忆](https://www.anthropic.com/research/components-of-agent-memory)环则改进了 Agent 完成这些修复的方式。我们不希望工程师不得不把同一处纠正再说一遍，因此记录了审查结果和 Agent 自己的工作，并应用到之后的每一个 Agent。

例如，一位工程师否决网页搜索捷径后（图 12），Agent 把一条笔记写入记忆，说明这项决定、作出决定的原因，以及正确的修复方式：让 Rust 调用提供工具描述的那项服务。

构建这项调用花了团队数周，在此期间这个缺陷仍在不断产生记录。有些记录出现了新的指纹，因为缺失的文字落在 Prompt 的其他位置，或者属于另一个使用同一服务的工具。Agent 会查阅这条记忆笔记，识别出已知缺陷，并把这些记录关联到它，而不是再写一个变通办法（图 14）。

另一些经验变成了移植和编写 Rust 的通用规则。有一次 Agent 猜测了 Python 的行为，一位工程师把它定为规则：必须原样移植 Python 实际做的事。随后，一个 Agent 把现有代码和这条规则对照，又找出了另外七处移植时依赖猜测的地方。

6 月，还有一个 Agent 梳理了团队大约 60 条审查意见，归纳反复出现的问题并提出规则；一位工程师修改并批准后，写入了 [CLAUDE.md](https://code.claude.com/docs/en/memory)（图 14）。

记忆环还把一些经验固化成了长期检查。这包括：Rust 一旦偏离 Python 就会失败的新测试、禁止审查者反复指出的写法的 lint，以及后来增加的合并检查——要求任何改动 Python 代码的人，都在 Rust 中做对应修改，或申请豁免。

![The memory loop, highlighted. A repeated mistake prompts an engineer’s correction, “Did you make that up yourself?” It becomes a rule each new agent reads first, a search by another agent that finds the same mistake in seven places, and a test that fails if the versions drift. A daily read of merged changes flags what Rust might need to mirror.](https://assets.claude.com/086ed2a9f3c27c6bfd24e67a3cea341417d40ffe.png)

*图 14*

记忆环。工程师的一次纠正会变成三样东西：每个新 Agent 都会读到的规则、对同一错误的排查，以及一项测试。

## 展望

用 Claude 迁移生产系统——无论是为了更好的性能还是安全性——正变得越来越可行，而且不必让 API 下线，也不必放慢功能开发。既然难点已经不再是写出新代码，我们就需要建立起足够的信心：新系统的行为与旧系统一致。

通常的迁移方式有点像重建忒修斯之船：旧船被一块木板一块木板地替换。一般来说，船仍在航行时也可以更换木板，但一次更换太多木板，就必须进港。把这个比喻再往前推一步：Claude 现在让我们可以在第一艘船旁边，建造一艘功能完全相同的船——即使第一艘船仍在航行，并且仍在更换木板。旧船变化时，Agent 让新船保持同步，而我们不断检查两者的行为是否一致。一旦我们确信它们一致，就分批把乘客转移过去。新船比旧船航行得更快，也更高效。

### 经验总结

**验证成了新的瓶颈。** 过去，像迁移这样的大型软件项目很难被证明值得做，因为它们耗时太多，风险也太大。但如果写代码不再是瓶颈，主要约束就变成了你能多快验证结果。一般来说，只要 Claude 有办法验证正确性，就可以把目标定得更高。

**验证是建立信心的方式。** 在数学中，我们用证明助手验证 Claude 写出的证明每一步是否成立。在软件中，测试或[形式化验证](https://www.anthropic.com/research/formal-verification)可以帮助我们获得类似的信心。但当这些检查不够时，生产系统本身也可以成为验证器。

**仔细设计验证信号。** 验证器提供的是 Claude 可以据此行动的信号。我们可以校准这一信号，让 Claude 看到问题出在哪里。证明助手会指出失败的那一步，测试会指出失败的用例，而生产系统默认往往给不出这样的信号。这个项目的大量工作，都花在构建这样一种信号上。在这个案例中，检查点定位了每处差异*在代码中的位置*，指纹则帮助*区分不同的缺陷*。

**构建让 Claude 能自主根据信号行动的循环。** 我们的内环很快，并且在本地沙箱中运行。Agent 用自己写的请求，在几秒内检验假设。外环较慢，会在影子对比的生产流量上检查修复。最外一层循环只是文字：纠正被保存为记忆中的规则，供流程中后续的每个 Agent 阅读。这些循环合在一起，让我们把 Messages API 迁移到了 Rust：每个请求的 CPU 用量大约减少 70%，首个 Token 的中位耗时大约缩短 20%（图 15）。

![Three charts of the move from Python to Rust. CPU used per request falls by about 70% and memory used per request by more than 80%, both from August to October. Median time to first token falls by about 20% between roughly September 7 and 21.](https://assets.claude.com/5991f46db78fd73fa00095ab708ffd1eaf240a76.png)

*图 15*

请求从 Python（灰色）迁到 Rust（蓝色）的过程中，每个请求的 CPU 和内存用量，以及首个 Token 的中位耗时。折线为七日平均值，100 大约是迁移前不久的水平，每个箭头表示从第一个点到第二个点的变化。CPU 数据来自一个区域，内存数据覆盖全部生产环境，首个 Token 耗时则来自客户的 Claude Code 请求，统计时段更短。第三幅图中，第一个点之前的下降发生时，这些请求几乎仍全部跑在 Python 上。

**保持循环简单，使它们能随 Claude 的能力一起扩展。** 我们尽量只把人的判断放在「什么算正确」上；至于如何到达那里，则交给 Claude。Agent 自己选择检验哪些假设、如何复现每个缺陷，以及如何修复。验证器负责评判结果。围绕强验证器的简单循环，让我们能够随着时间推移持续有效地推进（图 16）。

![Bar chart of changes merged per two-week period, April 6 to September 7, 2026. Changes climb from under 100 to roughly 1,000 by late June, level off through July, then jump to more than 3,000 in the period starting August 10 and stay above 2,500 for the next two periods.](https://assets.claude.com/f3fe7bd0615da0366ab5c2f3181579ee7ca94647.png)

*图 16*

从 4 月到 2026 年 9 月公开流量迁到 Rust 之前，每两周合并到 API Rust 代码中的变更数量。其中并非全部都是迁移工作。

**向外环移动。** 起初，我们的工程师在内环里工作，自己运行 Claude，自己追查差异。后来，他们移到循环之间的衔接处，帮助引导 Agent，并在 Slack 里审查修复。但随着系统成熟，他们越来越多地移到外围，在那里能发挥最大作用：编写 Agent 在其中工作的规则和检查。随着 Claude 变得更聪明（也随着我们更懂得如何与它协作），我们从指挥 Claude，演变为让 Claude 自我指挥，人类主要负责重要的判断。

## 致谢

本文由 Lance Martin、Jake Eaton、Arvin Aminpour、Emma Webb、Bharat Mediratta 和 Ravi Trivedi 撰写，Caitlin Love 提供编辑指导和反馈。

Messages API 文档见[这里](https://platform.claude.com/docs/en/build-with-claude/working-with-messages)。
