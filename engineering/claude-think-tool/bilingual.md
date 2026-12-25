# 「think」工具：让 Claude 在复杂工具使用场景中停下来思考

> The "think" tool: Enabling Claude to stop and think in complex tool use situations

Anthropic Engineering · 2025-03-20 · [英文原文](https://www.anthropic.com/research/claude-think-tool) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 扩展思考更新

> Extended thinking update

2025 年 12 月 15 日

> 2025-12-15

自首次发布以来，扩展思考能力已有提升，因此我们建议在大多数情况下使用该功能，而非专用的「think」工具。扩展思考能带来类似的好处——给 Claude 留出空间去推理复杂问题——并且集成更好、表现更佳。实现细节请参阅我们的扩展思考文档。

> Extended thinking capabilities have improved since its initial release, such that we recommend using that feature instead of a dedicated think tool in most cases. Extended thinking provides similar benefits—giving Claude space to reason through complex problems—with better integration and performance. See our extended thinking documentation for implementation details.

---

随着我们持续提升 Claude 解决复杂问题的能力，我们发现了一种特别有效的做法：一种「think」工具，能在复杂任务过程中为结构化思考开辟专用空间。

> As we continue to enhance Claude's complex problem-solving abilities, we've discovered a particularly effective approach: a "think" tool that creates dedicated space for structured thinking during complex tasks.

这项简单却强大的技术——如下文所述，它不同于 Claude 新推出的「[扩展思考](https://www.anthropic.com/research/visible-extended-thinking)」能力（扩展思考的[实现细节](https://platform.claude.com/docs/en/build-with-claude/extended-thinking)见此处）——已显著提升 Claude 的 Agent 式工具使用能力。这包括遵循政策、做出一致决策，以及处理多步问题，且实现开销极小。

> This simple yet powerful technique—which, as we’ll explain below, is different from Claude’s new “[extended thinking](https://www.anthropic.com/research/visible-extended-thinking)” capability (see here for [extended thinking implementation details](https://platform.claude.com/docs/en/build-with-claude/extended-thinking))—has resulted in remarkable improvements in Claude's agentic tool use ability. This includes following policies, making consistent decisions, and handling multi-step problems, all with minimal implementation overhead.

本文将探讨如何在不同应用中实现「think」工具，并基于经过验证的基准结果，为开发者提供实用指导。

> In this post, we'll explore how to implement the “think” tool on different applications, sharing practical guidance for developers based on verified benchmark results.

## 什么是「think」工具？

> What is the "think" tool?

借助「think」工具，我们让 Claude 能够在得出最终答案的过程中，加入一个额外的思考步骤——并且拥有专属空间。

> With the "think" tool, we're giving Claude the ability to include an additional thinking step—complete with its own designated space—as part of getting to its final answer.

虽然听起来与扩展思考相似，但这是不同的概念。扩展思考关乎 Claude 在开始生成回复之前所做的事。启用扩展思考时，Claude 会在采取行动之前深入考虑并反复打磨其计划。「think」工具则用于 Claude 开始生成回复之后，增加一个步骤：停下来思考自己是否已掌握继续推进所需的全部信息。这在执行很长的工具调用链，或与用户进行漫长的多步对话时尤其有帮助。

> While it sounds similar to extended thinking, it's a different concept. Extended thinking is all about what Claude does before it starts generating a response. With extended thinking, Claude deeply considers and iterates on its plan before taking action. The "think" tool is for Claude, once it starts generating a response, to add a step to stop and think about whether it has all the information it needs to move forward. This is particularly helpful when performing long chains of tool calls or in long multi-step conversations with the user.

这使得「think」工具更适合这样的情况：Claude 无法仅凭用户查询就掌握形成回复所需的全部信息，并且需要处理外部信息（例如工具调用结果中的信息）。Claude 借助「think」工具进行的推理，不如扩展思考所能获得的那样全面，而更聚焦于模型发现的*新*信息。

> This makes the “think” tool more suitable for cases where Claude does not have all the information needed to formulate its response from the user query alone, and where it needs to process external information (e.g. information in tool call results). The reasoning Claude performs with the “think” tool is less comprehensive than what can be obtained with extended thinking, and is more focused on *new* information that the model discovers.

对于非顺序工具调用或直接遵循指令等较简单的工具使用场景，我们建议使用扩展思考。当你不需要 Claude 调用工具时，扩展思考也适用于编程、数学和物理等用例。「think」工具更适合以下情况：Claude 需要调用复杂工具、在很长的工具调用链中仔细分析工具输出、在带有详细准则的政策密集环境中行事，或做出每一步都建立在前一步之上且出错代价高昂的顺序决策。

> We recommend using extended thinking for simpler tool use scenarios like non-sequential tool calls or straightforward instruction following. Extended thinking is also useful for use cases, like coding, math, and physics, when you don’t need Claude to call tools. The “think” tool is better suited for when Claude needs to call complex tools, analyze tool outputs carefully in long chains of tool calls, navigate policy-heavy environments with detailed guidelines, or make sequential decisions where each step builds on previous ones and mistakes are costly.

下面是一个示例实现，采用来自 [τ-Bench](https://arxiv.org/abs/2406.12045) 的标准工具规格格式：

> Here's a sample implementation using the standard tool specification format that comes from [τ-Bench](https://arxiv.org/abs/2406.12045):

```
{
  "name": "think",
  "description": "Use the tool to think about something. It will not obtain new information or change the database, but just append the thought to the log. Use it when complex reasoning or some cache memory is needed.",
  "input_schema": {
    "type": "object",
    "properties": {
      "thought": {
        "type": "string",
        "description": "A thought to think about."
      }
    },
    "required": ["thought"]
  }
}
```

## τ-Bench 上的表现

> Performance on τ-Bench

我们使用 τ-bench（tau-bench）评测了「think」工具。这是一项全面的基准，用于测试模型在真实客服场景中使用工具的能力，而「think」工具是该评测标准环境的一部分。

> We evaluated the "think" tool using τ-bench (tau-bench), a comprehensive benchmark designed to test a model’s ability to use tools in realistic customer service scenarios, where the "think" tool is part of the evaluation’s standard environment.

τ-bench 评测 Claude 的以下能力：

> τ-bench evaluates Claude's ability to:

- 与模拟用户进行真实对话<br>Navigate realistic conversations with simulated users

- 始终如一地遵循复杂的客服 Agent 政策准则<br>Follow complex customer service agent policy guidelines consistently

- 使用多种工具访问并操作环境数据库<br>Use a variety of tools to access and manipulate the environment database

τ-bench 使用的主要评测指标是 pass^*k*，它衡量对于给定任务，全部 *k* 次独立任务单次试验均成功的概率，再对所有任务取平均。不同于其他 LLM 评测中常见的 pass@*k* 指标（衡量 *k* 次单次试验中是否至少有一次成功），pass^*k* 评估的是一致性与可靠性——对于必须始终遵循政策的客服应用，这些品质至关重要。

> The primary evaluation metric used in τ-bench is pass^*k*, which measures the probability that all *k* independent task trials are successful for a given task, averaged across all tasks. Unlike the pass@*k* metric that is common for other LLM evaluations (which measures if at least one of *k* trials succeeds), pass^*k* evaluates consistency and reliability—critical qualities for customer service applications where consistent adherence to policies is essential.

### 表现分析

> Performance Analysis

我们的评测比较了几种不同配置：

> Our evaluation compared several different configurations:

1. 基线（无「think」工具，无扩展思考模式）<br>Baseline (no "think" tool, no extended thinking mode)

2. 仅扩展思考模式<br>Extended thinking mode alone

3. 仅「Think」工具<br>"Think" tool alone

4. 「Think」工具加优化后的 Prompt（用于航空领域）<br>"Think" tool with optimized prompt (for airline domain)

结果表明，当 Claude 3.7 在该基准的「airline」和「retail」两个客服领域中有效使用「think」工具时，表现有显著提升：

> The results showed dramatic improvements when Claude 3.7 effectively used the "think" tool in both the “airline” and “retail” customer service domains of the benchmark:

- **航空领域**：「think」工具配合优化后的 Prompt，在 pass^1 指标上达到 0.570，而基线仅为 0.370——相对提升 54%；<br>**Airline domain**: The "think" tool with an optimized prompt achieved 0.570 on the pass^1 metric, compared to just 0.370 for the baseline—a 54% relative improvement;

- **零售领域**：仅使用「think」工具即达到 0.812，基线为 0.783。<br>**Retail domain**: The "think" tool alone achieves 0.812, compared to 0.783 for the baseline.

![折线图：Claude 3.7 Sonnet 在 Tau-Bench 航空任务上的 pass^k 表现，比较 Think + Prompt、扩展思考、Think 与基线。](https://assets.claude.com/19bd5780c165102970e07ef83f7d62ea41a4e6db.jpg)

*图 1*

> Figure 1

Claude 3.7 Sonnet 在 Tau-Bench 评测「airline」领域、四种不同配置下的表现。

> Claude 3.7 Sonnet's performance on the "airline" domain of the Tau-Bench eval under four different configurations.

#### Claude 3.7 Sonnet 在 Tau-Bench 评测「Airline」领域的表现

> Claude 3.7 Sonnet's performance on the "Airline" domain of the Tau-Bench eval 

| 配置 | *k*=1 | *k*=2 | *k*=3 | *k*=4 | *k*=5 |
| --- | --- | --- | --- | --- | --- |
| 「Think」+ Prompt | 0.584 | 0.444 | 0.384 | 0.356 | 0.340 |
| 「Think」 | 0.404 | 0.254 | 0.186 | 0.140 | 0.100 |
| 扩展思考 | 0.412 | 0.290 | 0.232 | 0.192 | 0.160 |
| 基线 | 0.332 | 0.206 | 0.148 | 0.116 | 0.100 |

> | Configuration | *k*=1 | *k*=2 | *k*=3 | *k*=4 | *k*=5 |
> | --- | --- | --- | --- | --- | --- |
> | "Think" + Prompt | 0.584 | 0.444 | 0.384 | 0.356 | 0.340 |
> | "Think" | 0.404 | 0.254 | 0.186 | 0.140 | 0.100 |
> | Extended thinking | 0.412 | 0.290 | 0.232 | 0.192 | 0.160 |
> | Baseline | 0.332 | 0.206 | 0.148 | 0.116 | 0.100 |

*四种不同配置下的评测结果。分数为比例。*

> Evaluation results across four different configurations. Scores are proportions.

航空领域的最佳表现，是把「think」工具与优化后的 Prompt 配对使用；该 Prompt 给出了分析客户请求时应采用的推理方式示例。下面是优化后 Prompt 的一个示例：

> The best performance in the airline domain was achieved by pairing the “think” tool with an optimized prompt that gives examples of the type of reasoning approaches to use when analyzing customer requests. Below is an example of the optimized prompt:

```
## Using the think tool

Before taking any action or responding to the user after receiving tool results, use the think tool as a scratchpad to:
- List the specific rules that apply to the current request
- Check if all required information is collected
- Verify that the planned action complies with all policies
- Iterate over tool results for correctness 

Here are some examples of what to iterate over inside the think tool:
<think_tool_example_1>
User wants to cancel flight ABC123
- Need to verify: user ID, reservation ID, reason
- Check cancellation rules:
  * Is it within 24h of booking?
  * If not, check ticket class and insurance
- Verify no segments flown or are in the past
- Plan: collect missing info, verify rules, get confirmation
</think_tool_example_1>

<think_tool_example_2>
User wants to book 3 tickets to NYC with 2 checked bags each
- Need user ID to check:
  * Membership tier for baggage allowance
  * Which payments methods exist in profile
- Baggage calculation:
  * Economy class × 3 passengers
  * If regular member: 1 free bag each → 3 extra bags = $150
  * If silver member: 2 free bags each → 0 extra bags = $0
  * If gold member: 3 free bags each → 0 extra bags = $0
- Payment rules to verify:
  * Max 1 travel certificate, 1 credit card, 3 gift cards
  * All payment methods must be in profile
  * Travel certificate remainder goes to waste
- Plan:
1. Get user ID
2. Verify membership level for bag fees
3. Check which payment methods in profile and if their combination is allowed
4. Calculate total: ticket price + any bag fees
5. Get explicit confirmation for booking
</think_tool_example_2>
```

特别有意思的是不同方法之间的对比。将「think」工具与优化后的 Prompt 一起使用，结果显著优于扩展思考模式（后者与未经 Prompt 引导的「think」工具表现相近）。仅使用「think」工具（不加 Prompt）相对基线有所提升，但仍不及优化后的做法。

> What's particularly interesting is how the different approaches compared. Using the “think” tool with the optimized prompt achieved significantly better results over extended thinking mode (which showed similar performance to the unprompted “think” tool). Using the "think" tool alone (without prompting) improved performance over baseline, but still fell short of the optimized approach.

「think」工具与优化 Prompt 的组合以显著优势取得了最强表现，这很可能是因为基准中[航空政策](https://github.com/sierra-research/tau-bench/blob/main/tau_bench/envs/airline/wiki.md)部分复杂度很高，模型从如何「think」的示例中获益最多。

> The combination of the "think" tool with optimized prompting delivered the strongest performance by a significant margin, likely due to the high complexity of the [airline policy](https://github.com/sierra-research/tau-bench/blob/main/tau_bench/envs/airline/wiki.md) part of the benchmark, where the model benefitted the most from being given examples of how to “think.”

在零售领域，我们也测试了多种配置，以了解每种方法的具体影响

> In the retail domain, we also tested various configurations to understand the specific impact of each approach

![折线图：Claude 3.7 Sonnet 在 Tau-Bench 零售任务上的 pass^k 表现，比较 Tool + No prompt、扩展思考与基线。](https://assets.claude.com/ea49a39896257476b62793ac89d79373c8b8f3ef.jpg)

*图 2*

> Figure 2

Claude 3.7 Sonnet 在 Tau-Bench 评测「retail」领域、三种不同配置下的表现。

> Performance of Claude 3.7 Sonnet on the "retail" domain of the Tau-Bench eval under three different configurations.

#### Claude 3.7 Sonnet 在 Tau-Bench 评测「Retail」领域的表现

> Claude 3.7 Sonnet's performance on the "Retail" domain of the Tau-Bench eval

| 配置 | *k*=1 | *k*=2 | *k*=3 | *k*=4 | *k*=5 |
| --- | --- | --- | --- | --- | --- |
| 「Think」+ 无 Prompt | 0.812 | 0.735 | 0.685 | 0.650 | 0.626 |
| 扩展思考 | 0.770 | 0.681 | 0.623 | 0.581 | 0.548 |
| 基线 | 0.783 | 0.695 | 0.643 | 0.607 | 0.583 |

> | Configuration | *k*=1 | *k*=2 | *k*=3 | *k*=4 | *k*=5 |
> | --- | --- | --- | --- | --- | --- |
> | "Think" + no prompt | 0.812 | 0.735 | 0.685 | 0.650 | 0.626 |
> | Extended thinking | 0.770 | 0.681 | 0.623 | 0.581 | 0.548 |
> | Baseline | 0.783 | 0.695 | 0.643 | 0.607 | 0.583 |

*三种不同配置下的评测结果。分数为比例。*

> Evaluation results across three different configurations. Scores are proportions.

即使没有额外 Prompt，「think」工具仍取得了最高的 pass^1 分数 0.812。与航空领域相比，[零售政策](https://github.com/sierra-research/tau-bench/blob/main/tau_bench/envs/retail/wiki.md)明显更容易遵循，Claude 仅凭拥有思考空间、无需进一步指导就能取得提升。

> The "think" tool achieved the highest pass^1 score of 0.812 even without additional prompting. The [retail policy](https://github.com/sierra-research/tau-bench/blob/main/tau_bench/envs/retail/wiki.md) is noticeably easier to navigate compared to the airline domain, and Claude was able to improve just by having a space to think without further guidance.

### τ-Bench 分析的关键洞见

> Key Insights from τ-Bench Analysis

我们的详细分析揭示了若干模式，可帮助你有效实现「think」工具：

> Our detailed analysis revealed several patterns that can help you implement the "think" tool effectively:

1. **在困难领域，Prompt 的作用非常显著**。仅仅提供「think」工具或许能在一定程度上提升表现，但在困难领域，将其与优化后的 Prompt 配合使用会带来显著更好的结果。不过，较容易的领域可能只需获得「think」就能受益。<br>**Prompting matters significantly on difficult domains**. Simply making the "think" tool available might improve performance somewhat, but pairing it with optimized prompting yielded dramatically better results for difficult domains. However, easier domains may benefit from simply having access to “think.”

2. **各次单次试验之间的一致性得到提升**。使用「think」带来的提升在 pass^k 上一直保持到 k=5，这表明该工具帮助 Claude 更有效地处理边缘情况和非常规场景。<br>**Improved consistency across trials**. The improvements from using “think” were maintained for pass^k up to k=5, indicating that the tool helped Claude handle edge cases and unusual scenarios more effectively.

## SWE-bench 上的表现

> Performance on SWE-Bench

在评测 Claude 3.7 Sonnet 时，我们向 SWE-bench 设置中加入了类似的「think」工具，这促成了当时最先进的 0.623 分。改编后的「think」工具定义如下：

> A similar “think” tool was added to our SWE-bench setup when evaluating Claude 3.7 Sonnet, contributing to the achieved state-of-the-art score of 0.623. The adapted “think” tool definition is given below:

```
{
  "name": "think",
  "description": "Use the tool to think about something. It will not obtain new information or make any changes to the repository, but just log the thought. Use it when complex reasoning or brainstorming is needed. For example, if you explore the repo and discover the source of a bug, call this tool to brainstorm several unique ways of fixing the bug, and assess which change(s) are likely to be simplest and most effective. Alternatively, if you receive some test results, call this tool to brainstorm ways to fix the failing tests.",
  "input_schema": {
    "type": "object",
    "properties": {
      "thought": {
        "type": "string",
        "description": "Your thoughts."
      }
    },
    "required": ["thought"]
  }
}
```

我们的实验（使用「think」工具的样本 *n*=30，未使用的样本 *n*=144）表明，单独加入该工具使表现平均提升 1.6%（Welch *t* 检验：*t*(38.89) = 6.71，*p* < .001，*d* = 1.47）。

> Our experiments (*n*=30 samples with "think" tool, *n*=144 samples without) showed the isolated effects of including this tool improved performance by 1.6% on average (Welch's *t*-test: *t*(38.89) = 6.71, *p* < .001, *d* = 1.47).

## 何时使用「think」工具

> When to use the "think" tool

基于这些评测结果，我们确定了 Claude 最能从「think」工具中受益的具体场景：

> Based on these evaluation results, we've identified specific scenarios where Claude benefits most from the "think" tool:

1. **工具输出分析。** 当 Claude 需要在采取行动前仔细处理先前工具调用的输出，并且可能需要回溯其做法时；<br>**Tool output analysis.** When Claude needs to carefully process the output of previous tool calls before acting and might need to backtrack in its approach;

2. **政策密集环境**。当 Claude 需要遵循详细准则并核验合规性时；以及<br>**Policy-heavy environments**. When Claude needs to follow detailed guidelines and verify compliance; and

3. **顺序决策**。当每个行动都建立在先前行动之上且出错代价高昂时（常见于多步领域）。<br>**Sequential decision making**. When each action builds on previous ones and mistakes are costly (often found in multi-step domains).

## 实现最佳实践

> Implementation best practices

为了在 Claude 上充分发挥「think」工具的效用，我们根据 τ-bench 实验推荐以下实现实践。

> To get the most out of the "think" tool with Claude, we recommend the following implementation practices based on our τ-bench experiments.

### 1. 结合领域特定示例进行战略性 Prompt

> 1. Strategic prompting with domain-specific examples

最有效的做法是给出清晰说明，指出何时以及如何使用「think」工具，例如 τ-bench 航空领域所用的那份说明。提供针对你具体用例的示例，能显著提升模型使用「think」工具的效果：

> The most effective approach is to provide clear instructions on when and how to use the "think" tool, such as the one used for the τ-bench airline domain. Providing examples tailored to your specific use case significantly improves how effectively the model uses the "think" tool:

- 推理过程中预期的详细程度；<br>The level of detail expected in the reasoning process;

- 如何把复杂指令拆成可执行的步骤；<br>How to break down complex instructions into actionable steps;

- 处理常见场景的决策树；以及<br>Decision trees for handling common scenarios; and

- 如何检查是否已收集全部必要信息。<br>How to check if all necessary information has been collected.

### 2. 把复杂指导放进系统 Prompt

> 2. Place complex guidance in the system prompt

我们发现，当关于「think」工具的说明较长和/或较复杂时，把它们写入系统 Prompt 比放在工具描述本身更有效。这种做法能提供更广的上下文，并帮助模型把思考过程更好地融入整体行为。

> We found that, when they were long and/or complex, including instructions about the "think" tool in the system prompt was more effective than placing them in the tool description itself. This approach provides broader context and helps the model better integrate the thinking process into its overall behavior.

## 何时*不应*使用「think」工具

> When *not* to use the "think" tool

尽管「think」工具能带来可观提升，它并不适用于所有工具使用用例，并且会增加 Prompt 长度和输出 Token。具体而言，我们发现「think」工具在以下用例中没有任何提升：

> Whereas the “think” tool can offer substantial improvements, it is not applicable to all tool use use cases, and does come at the cost of increased prompt length and output tokens. Specifically, we have found the “think” tool does not offer any improvements in the following use cases:

1. **非顺序工具调用**。如果 Claude 只需进行一次工具调用或多次并行调用即可完成任务，加入「think」不太可能带来任何提升。<br>**Non-sequential tool calls**. If Claude only needs to make a single tool call or multiple parallel calls to complete a task, there is unlikely to be any improvements from adding in “think.”

2. **简单指令遵循**。当 Claude 需要遵守的约束不多，且其默认行为已经足够好时，额外的「think」不太可能带来收益。<br>**Simple instruction following**. When there are not many constraints to which Claude needs to adhere, and its default behaviour is good enough, there are unlikely to be gains from additional “think”-ing.

## 开始使用

> Getting started

「think」工具是对你的 Claude 实现的一项直接补充，只需几个步骤就能带来有意义的提升：

> The "think" tool is a straightforward addition to your Claude implementation that can yield meaningful improvements in just a few steps:

1. **在 Agent 式工具使用场景中测试。** 从具有挑战性的用例开始——也就是 Claude 目前在政策合规，或在很长的工具调用链中进行复杂推理时仍感吃力的场景。<br>**Test with agentic tool use scenarios.** Start with challenging use cases—ones where Claude currently struggles with policy compliance or complex reasoning in long tool call chains.

2. **添加工具定义**。实现一个针对你所在领域定制的「think」工具。它只需极少代码，却能支持更结构化的推理。同时考虑在系统 Prompt 中加入关于何时以及如何使用该工具的说明，并附上与你领域相关的示例。<br>**Add the tool definition**. Implement a "think" tool customized to your domain. It requires minimal code but enables more structured reasoning. Also consider including instructions on when and how to use the tool, with examples relevant to your domain to the system prompt.

3. **监控并改进**。观察 Claude 在实践中如何使用该工具，并调整你的 Prompt，以鼓励更有效的思考模式。<br>**Monitor and refine**. Watch how Claude uses the tool in practice, and adjust your prompts to encourage more effective thinking patterns.

最好的一点是，加入这个工具在性能结果方面几乎没有不利影响。除非 Claude 决定使用它，否则它不会改变外部行为，也不会干扰你现有的工具或工作流。

> The best part is that adding this tool has minimal downside in terms of performance outcomes. It doesn't change external behavior unless Claude decides to use it, and doesn't interfere with your existing tools or workflows.

## 结语

> Conclusion

我们的研究表明，「think」工具能显著提升 Claude 3.7 Sonnet 在需要遵循政策、并在很长的工具调用链中进行推理的复杂任务上的表现<sup>1</sup>。「Think」并非放之四海而皆准的方案，但在合适的用例中，它能带来可观收益，且实现复杂度很低。

> Our research has demonstrated that the "think" tool can significantly enhance Claude 3.7 Sonnet's performance<sup>1</sup> on complex tasks requiring policy adherence and reasoning in long chains of tool calls. “Think” is not a one-size-fits-all solution, but it offers substantial benefits for the correct use cases, all with minimal implementation complexity.

我们期待看到你如何使用「think」工具，借助 Claude 构建更强大、更可靠、更透明的 AI 系统。

> We look forward to seeing how you'll use the "think" tool to build more capable, reliable, and transparent AI systems with Claude.

## 脚注

> Footnotes

<sup>1</sup>虽然我们的 τ-Bench 结果聚焦于 Claude 3.7 Sonnet 借助「think」工具获得的提升，但实验表明，Claude 3.5 Sonnet (New) 在与 3.7 Sonnet 相同的配置下也能取得性能增益，这说明这一提升同样适用于其他 Claude 模型。

> <sup>1</sup>While our τ-Bench results focused on the improvement of Claude 3.7 Sonnet with the “think” tool, our experiments show Claude 3.5 Sonnet (New) is also able to achieve performance gains with the same configuration as 3.7 Sonnet, indicating that this improvement generalizes to other Claude models as well.
