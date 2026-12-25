# 用 Claude 3.5 Sonnet 提升 SWE-bench Verified 的成绩上限

> Raising the bar on SWE-bench Verified with Claude 3.5 Sonnet

Anthropic Engineering · 2025-01-06 · [英文原文](https://www.anthropic.com/research/swe-bench-sonnet) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*我们最新的模型，升级后的 [Claude 3.5 Sonnet](https://www.anthropic.com/news/3-5-models-and-computer-use)，在软件工程评测 SWE-bench Verified 上取得了 49% 的成绩，超过此前最先进模型的 45%。本文介绍我们围绕该模型构建的「Agent」，旨在帮助开发者充分发挥 Claude 3.5 Sonnet 的性能。*

> *Our latest model, the upgraded [Claude 3.5 Sonnet](https://www.anthropic.com/news/3-5-models-and-computer-use), achieved 49% on SWE-bench Verified, a software engineering evaluation, beating the previous state-of-the-art model's 45%. This post explains the "agent" we built around the model, and is intended to help developers get the best possible performance out of Claude 3.5 Sonnet.*

[SWE-bench](https://www.swebench.com/) 是一项 AI 评测基准，用于评估模型完成真实软件工程任务的能力。具体来说，它测试模型如何解决热门开源 Python 仓库中的 GitHub issue。对于基准中的每项任务，AI 模型会获得一个已配置好的 Python 环境，以及该 issue 被解决之前仓库的 checkout（本地工作副本）。随后，模型需要理解、修改并测试代码，再提交其拟定的解决方案。

> [SWE-bench](https://www.swebench.com/) is an AI evaluation benchmark that assesses a model's ability to complete real-world software engineering tasks. Specifically, it tests how the model can resolve GitHub issues from popular open-source Python repositories. For each task in the benchmark, the AI model is given a set up Python environment and the checkout (a local working copy) of the repository from just before the issue was resolved. The model then needs to understand, modify, and test the code before submitting its proposed solution.

每个解决方案都会对照关闭原 GitHub issue 的那个 pull request 中的真实单元测试进行评分。这用于检验 AI 模型是否达到了与该 PR 原作者相同的功能。

> Each solution is graded against the real unit tests from the pull request that closed the original GitHub issue. This tests whether the AI model was able to achieve the same functionality as the original human author of the PR.

SWE-bench 评测的不只是孤立的 AI 模型，而是整个「Agent」系统。在此语境下，「Agent」指 AI 模型与围绕它的软件脚手架的组合。这套脚手架负责生成送入模型的 Prompt、解析模型输出以采取行动，并管理交互循环：把模型上一次行动的结果纳入下一次 Prompt。即便使用同一个底层 AI 模型，Agent 在 SWE-bench 上的表现也会因这套脚手架而显著不同。

> SWE-bench doesn't just evaluate the AI model in isolation, but rather an entire "agent" system. In this context, an "agent" refers to the combination of an AI model and the software scaffolding around it. This scaffolding is responsible for generating the prompts that go into the model, parsing the model's output to take action, and managing the interaction loop where the result of the model's previous action is incorporated into its next prompt. The performance of an agent on SWE-bench can vary significantly based on this scaffolding, even when using the same underlying AI model.

衡量大语言模型编程能力的基准还有很多，但 SWE-bench 因以下几个原因而日益流行：

> There are many other benchmarks for the coding abilities of Large Language Models, but SWE-bench has gained in popularity for several reasons:

1. 它使用来自真实项目的真实工程任务，而非竞赛式或面试式问题；<br>It uses real engineering tasks from actual projects, rather than competition- or interview-style questions;

2. 它尚未饱和——仍有很大改进空间。目前还没有模型在 SWE-bench Verified 上的完成率超过 50%（不过在撰写本文时，更新后的 Claude 3.5 Sonnet 已达到 49%）；<br>It is not yet saturated—there’s plenty of room for improvement. No model has yet crossed 50% completion on SWE-bench Verified (though the updated Claude 3.5 Sonnet is, at the time of writing, at 49%);

3. 它衡量的是整个「Agent」，而非孤立的模型。开源开发者和初创公司在优化脚手架方面取得了很大成功，从而在同一模型上大幅提升了表现。<br>It measures an entire "agent", rather than a model in isolation. Open-source developers and startups have had great success in optimizing scaffoldings to greatly improve the performance around the same model.

需要注意的是，原始 SWE-bench 数据集中有一些任务，若没有 GitHub issue 之外的额外上下文（例如应返回哪些具体错误信息）就无法解决。[SWE-bench-Verified](https://openai.com/index/introducing-swe-bench-verified/) 是 SWE-bench 中经人工审阅、确认可解的 500 道题子集，因此能最清晰地衡量编程 Agent 的表现。本文所指的就是这项基准。

> Note that the original SWE-bench dataset contains some tasks that are impossible to solve without additional context outside of the GitHub issue (for example, about specific error messages to return). [SWE-bench-Verified](https://openai.com/index/introducing-swe-bench-verified/) is a 500 problem subset of SWE-bench that has been reviewed by humans to make sure they are solvable, and thus provides the most clear measure of coding agents' performance. This is the benchmark to which we’ll refer in this post.

## 达到最先进水平

> Achieving state-of-the-art

### 使用工具的 Agent

> Tool Using Agent

我们在创建针对更新后 Claude 3.5 Sonnet 优化的 Agent 脚手架时，设计理念是尽可能把控制权交给语言模型本身，并让脚手架保持精简。该 Agent 包含一个 Prompt、一个用于执行 bash 命令的 Bash Tool，以及一个用于查看和编辑文件与目录的 Edit Tool。我们会持续采样，直到模型判定自己已经完成，或超出其 200k 上下文长度。这套脚手架让模型能够自行判断如何推进问题，而不是被硬编码进某种特定模式或工作流。

> Our design philosophy when creating the agent scaffold optimized for updated Claude 3.5 Sonnet was to give as much control as possible to the language model itself, and keep the scaffolding minimal. The agent has a prompt, a Bash Tool for executing bash commands, and an Edit Tool, for viewing and editing files and directories. We continue to sample until the model decides that it is finished, or exceeds its 200k context length. This scaffold allows the model to use its own judgment of how to pursue the problem, rather than be hardcoded into a particular pattern or workflow.

Prompt 概述了给模型的建议做法，但对这项任务而言并不过长，也不过于细致。模型可以自由选择如何从一步走到下一步，而不是遵循严格、离散的转换。如果你对 Token 不敏感，明确鼓励模型给出较长回复会有帮助。

> The prompt outlines a suggested approach for the model, but it’s not overly long or too detailed for this task. The model is free to choose how it moves from step to step, rather than having strict and discrete transitions. If you are not token-sensitive, it can help to explicitly encourage the model to produce a long response.

以下代码展示了我们 Agent 脚手架中的 Prompt：

> The following code shows the prompt from our agent scaffold:

```plaintext
<uploaded_files>
{location}
</uploaded_files>
I've uploaded a python code repository in the directory {location} (not in /tmp/inputs). Consider the following PR description:

<pr_description>
{pr_description}
</pr_description>

Can you help me implement the necessary changes to the repository so that the requirements specified in the <pr_description> are met?
I've already taken care of all changes to any of the test files described in the <pr_description>. This means you DON'T have to modify the testing logic or any of the tests in any way!

Your task is to make the minimal changes to non-tests files in the {location} directory to ensure the <pr_description> is satisfied.

Follow these steps to resolve the issue:
1. As a first step, it might be a good idea to explore the repo to familiarize yourself with its structure.
2. Create a script to reproduce the error and execute it with `python <filename.py>` using the BashTool, to confirm the error
3. Edit the sourcecode of the repo to resolve the issue
4. Rerun your reproduce script and confirm that the error is fixed!
5. Think about edgecases and make sure your fix handles them as well

Your thinking should be thorough and so it's fine if it's very long.
```

模型的第一个工具用于执行 Bash 命令。其 schema 很简单，只接收要在环境中运行的命令。不过，工具描述的分量更重。它包含给模型的更详细说明，包括输入转义、无法访问互联网，以及如何在后台运行命令。

> The model's first tool executes Bash commands. The schema is simple, taking only the command to be run in the environment. However, the description of the tool carries more weight. It includes more detailed instructions for the model, including escaping inputs, lack of internet access, and how to run commands in the background.

接下来，我们展示 Bash Tool 的规格：

> Next, we show the spec for the Bash Tool:

```plaintext
{
   "name": "bash",
   "description": "Run commands in a bash shell\n
* When invoking this tool, the contents of the \"command\" parameter does NOT need to be XML-escaped.\n
* You don't have access to the internet via this tool.\n
* You do have access to a mirror of common linux and python packages via apt and pip.\n
* State is persistent across command calls and discussions with the user.\n
* To inspect a particular line range of a file, e.g. lines 10-25, try 'sed -n 10,25p /path/to/the/file'.\n
* Please avoid commands that may produce a very large amount of output.\n
* Please run long lived commands in the background, e.g. 'sleep 10 &' or start a server in the background.",
   "input_schema": {
       "type": "object",
       "properties": {
           "command": {
               "type": "string",
               "description": "The bash command to run."
           }
       },
       "required": ["command"]
   }
}
```

模型的第二个工具（Edit Tool）要复杂得多，包含模型查看、创建和编辑文件所需的全部能力。同样，我们的工具描述包含了关于如何使用该工具的详细信息。

> The model's second tool (the Edit Tool) is much more complex, and contains everything the model needs for viewing, creating, and editing files. Again, our tool description contains detailed information for the model about how to use the tool.

我们在多种 Agent 式任务上，为这些工具的描述和规格投入了大量精力。我们通过测试找出模型可能误解规格的方式，以及使用这些工具时可能遇到的陷阱，然后修改描述以预先避免这些问题。我们认为，设计面向模型的工具接口应当得到更多重视，正如设计面向人类的工具接口已经得到大量重视一样。

> We put a lot of effort into the descriptions and specs for these tools across a wide variety of agentic tasks. We tested them to uncover any ways that the model might misunderstand the spec, or the possible pitfalls of using the tools, then edited the descriptions to preempt these problems. We believe that much more attention should go into designing tool interfaces for models, in the same way that a large amount of attention goes into designing tool interfaces for humans.

以下代码展示了我们 Edit Tool 的描述：

> The following code shows the description for our Edit Tool:

```plaintext
{
   "name": "str_replace_editor",
   "description": "Custom editing tool for viewing, creating and editing files\n
* State is persistent across command calls and discussions with the user\n
* If `path` is a file, `view` displays the result of applying `cat -n`. If `path` is a directory, `view` lists non-hidden files and directories up to 2 levels deep\n
* The `create` command cannot be used if the specified `path` already exists as a file\n
* If a `command` generates a long output, it will be truncated and marked with `<response clipped>` \n
* The `undo_edit` command will revert the last edit made to the file at `path`\n
\n
Notes for using the `str_replace` command:\n
* The `old_str` parameter should match EXACTLY one or more consecutive lines from the original file. Be mindful of whitespaces!\n
* If the `old_str` parameter is not unique in the file, the replacement will not be performed. Make sure to include enough context in `old_str` to make it unique\n
* The `new_str` parameter should contain the edited lines that should replace the `old_str`",
...
```

我们提升表现的一种方式，是让工具「防错」。例如，有时模型会在 Agent 离开根目录后弄错相对文件路径。为防止这一点，我们直接让工具始终要求使用绝对路径。

> One way we improved performance was to "error-proof" our tools. For instance, sometimes models could mess up relative file paths after the agent had moved out of the root directory. To prevent this, we simply made the tool always require an absolute path.

我们试验了多种指定现有文件编辑方式的策略，其中字符串替换的可靠性最高：模型指定用 `new_str` 替换给定文件中的 `old_str`。只有当 `old_str` 恰好匹配一次时，替换才会发生。如果匹配次数更多或更少，模型会看到相应的错误信息，以便重试。

> We experimented with several different strategies for specifying edits to existing files and had the highest reliability with string replacement, where the model specifies `old_str` to replace with `new_str` in the given file. The replacement will only occur if there is exactly one match of `old_str`. If there are more or fewer matches, the model is shown an appropriate error message for it to retry.

我们 Edit Tool 的规格如下所示：

> The spec for our Edit Tool is shown below:

```plaintext
...
   "input_schema": {
       "type": "object",
       "properties": {
           "command": {
               "type": "string",
               "enum": ["view", "create", "str_replace", "insert", "undo_edit"],
               "description": "The commands to run. Allowed options are: `view`, `create`, `str_replace`, `insert`, `undo_edit`."
           },
           "file_text": {
               "description": "Required parameter of `create` command, with the content of the file to be created.",
               "type": "string"
           },
           "insert_line": {
               "description": "Required parameter of `insert` command. The `new_str` will be inserted AFTER the line `insert_line` of `path`.",
               "type": "integer"
           },
           "new_str": {
               "description": "Required parameter of `str_replace` command containing the new string. Required parameter of `insert` command containing the string to insert.",
               "type": "string"
           },
           "old_str": {
               "description": "Required parameter of `str_replace` command containing the string in `path` to replace.",
               "type": "string"
           },
           "path": {
               "description": "Absolute path to file or directory, e.g. `/repo/file.py` or `/repo`.",
               "type": "string"
           },
           "view_range": {
               "description": "Optional parameter of `view` command when `path` points to a file. If none is given, the full file is shown. If provided, the file will be shown in the indicated line number range, e.g. [11, 12] will show lines 11 and 12. Indexing at 1 to start. Setting `[start_line, -1]` shows all lines from `start_line` to the end of the file.",
               "items": {
                   "type": "integer"
               },
               "type": "array"
           }
       },
       "required": ["command", "path"]
   }
}
```

## 结果

> Results

总体而言，升级后的 Claude 3.5 Sonnet 在推理、编程和数学能力上，都高于我们此前的模型以及[此前最先进](https://solverai.com/)的模型。它也展现出更强的 Agent 式能力：工具和脚手架有助于把这些提升后的能力用到最好。

> In general, the upgraded Claude 3.5 Sonnet demonstrates higher reasoning, coding, and mathematical abilities than our prior models, and the [previous state-of-the-art](https://solverai.com/) model. It also demonstrates improved agentic capabilities: the tools and scaffolding help put those improved abilities to their best use.

| 模型 | **Claude 3.5 Sonnet (new)** | 此前 SOTA | Claude 3.5 Sonnet (old) | Claude 3 Opus |
| --- | --- | --- | --- | --- |
| SWE-bench Verified 得分 | 49% | 45% | 33% | 22% |

> | Model | **Claude 3.5 Sonnet (new)** | Previous SOTA | Claude 3.5 Sonnet (old) | Claude 3 Opus |
> | --- | --- | --- | --- | --- |
> | SWE-bench Verified score | 49% | 45% | 33% | 22% |

*部分模型在 SWE-bench Verified 上的得分，均使用这套 Agent 脚手架。*

> Scores on SWE-bench Verified for some of our models, all using this agent scaffold.

## Agent 行为示例

> Examples of agent behavior

为运行该基准，我们以 [SWE-Agent](https://swe-agent.com/) 框架作为 Agent 代码的基础。在下面的日志中，我们把 Agent 的文本输出、工具调用和工具响应分别呈现为 THOUGHT、ACTION 和 OBSERVATION，尽管我们并不强制模型遵循固定顺序。

> For running the benchmark, we used the [SWE-Agent](https://swe-agent.com/) framework as a foundation for our agent code. In our logs below, we render the agent's text output, tool calls, and tool responses as THOUGHT, ACTION, and OBSERVATION, even though we don’t constrain the model to a fixed ordering.

下面的代码块将逐步展示 Sonnet 3.5 解决一道 SWE-bench 问题的典型过程。

> The code blocks below will walk through a typical case of the Sonnet 3.5 solving a SWE-bench problem.

在第一个代码块中，你可以看到给模型的初始 Prompt 的一部分，其中 `{pr_description}` 已填入某道 SWE-bench 任务的真实内容。重要的是，这项任务包含复现该 issue 的步骤，这会给模型一个有价值的调查起点。

> In this first block, you can see part of the initial prompt given to the model, with `{pr_description}` filled in with the real value from a SWE-bench task. Importantly, this task contains steps to reproduce the issue, which will give the model a valuable starting point to investigate.

```plaintext
<uploaded_files>
/repo
</uploaded_files>
I've uploaded a python code repository in the directory /repo (not in /tmp/inputs). Consider the following PR description:

<pr_description>
linear_model.RidgeClassifierCV's Parameter store_cv_values issue
#### Description
Parameter store_cv_values error on sklearn.linear_model.RidgeClassifierCV

#### Steps/Code to Reproduce
import numpy as np
from sklearn import linear_model as lm

#test database
n = 100
x = np.random.randn(n, 30)
y = np.random.normal(size = n)

rr = lm.RidgeClassifierCV(alphas = np.arange(0.1, 1000, 0.1), normalize = True, 
                                         store_cv_values = True).fit(x, y)

#### Expected Results
Expected to get the usual ridge regression model output, keeping the cross validation predictions as attribute.

#### Actual Results
TypeError: __init__() got an unexpected keyword argument 'store_cv_values'

lm.RidgeClassifierCV actually has no parameter store_cv_values, even though some attributes depends on it.
```

模型作出回应，并首先使用 Edit Tool 查看仓库结构。你可以在 THOUGHT 和 ACTION 下看到模型的文本输出和工具调用参数，并在 OBSERVATION 下看到工具输出的一部分：

> The model responds and first uses the Edit Tool to view the repository structure. You can see the model's text output and tool call arguments under THOUGHT and ACTION, and part of the tool's output under OBSERVATION:

```plaintext
THOUGHT:
I'll help you implement the changes to satisfy the PR description. Let's follow the steps you outlined.

1. First, let's explore the repo structure:
ACTION (str_replace_editor):
command:
view

path:
/repo

OBSERVATION:
Here's the files and directories up to 2 levels deep in /repo, excluding hidden items:
/repo
/repo/PULL_REQUEST_TEMPLATE.md
/repo/ISSUE_TEMPLATE.md
/repo/sklearn
/repo/sklearn/decomposition
/repo/sklearn/kernel_ridge.py
/repo/sklearn/model_selection
/repo/sklearn/covariance
/repo/sklearn/cluster
/repo/sklearn/base.py
/repo/sklearn/dummy.py
/repo/sklearn/naive_bayes.py
...
```

现在模型对仓库结构有了更好的理解，它使用 Edit Tool 创建一个新脚本，用来复现该问题并测试其修复：

> Now that the model has a better understanding of the repository structure, it uses the Edit Tool to create a new script that it will use to reproduce the issue and test its fix:

```plaintext
THOUGHT:
Based on the repository structure, we'll need to modify the Ridge Classifier in the `sklearn/linear_model` directory.

Let's create a script to reproduce the error:
ACTION (str_replace_editor):
command:
create

path:
/repo/reproduce_error.py

file_text:
import numpy as np
from sklearn import linear_model as lm

#test database
n = 100
x = np.random.randn(n, 30)
y = np.random.normal(size = n)

rr = lm.RidgeClassifierCV(alphas=np.arange(0.1, 1000, 0.1), normalize=True, 
                         store_cv_values=True).fit(x, y)

OBSERVATION:
File created successfully at: /repo/reproduce_error.py
```

随后，模型使用 Bash Tool 执行它编写的脚本，并成功复现了任务中的问题：

> The model then uses the Bash Tool to execute the script it wrote, and successfully reproduces the issue from the task:

```plaintext
THOUGHT:
Let's verify that we can reproduce the error:
ACTION (bash):
command:
python3 /repo/reproduce_error.py

OBSERVATION:
Traceback (most recent call last):
  File "/repo/reproduce_error.py", line 10, in <module>
    store_cv_values=True).fit(x, y)
TypeError: __init__() got an unexpected keyword argument 'store_cv_values'
```

从这里开始，模型使用 Edit Tool 修改仓库中的源代码，并重新运行其脚本，以验证该改动是否已解决问题：

> From here on, the model uses the Edit Tool to change the source code in the repository and reruns its script to verify whether the change has resolved the issue:

```plaintext
THOUGHT:
The error is reproducible. Looking at the code, I can see that the issue is that while the `RidgeClassifierCV` class inherits from `_BaseRidgeCV`, it fails to pass the `store_cv_values` parameter from its constructor through to the base class constructor.

Let's fix this:
ACTION (str_replace_editor):
command:
str_replace

path:
/repo/sklearn/linear_model/ridge.py

old_str:
    def __init__(self, alphas=(0.1, 1.0, 10.0), fit_intercept=True,
                 normalize=False, scoring=None, cv=None, class_weight=None):
        super(RidgeClassifierCV, self).__init__(
            alphas=alphas, fit_intercept=fit_intercept, normalize=normalize,
            scoring=scoring, cv=cv)
        self.class_weight = class_weight

new_str:
    def __init__(self, alphas=(0.1, 1.0, 10.0), fit_intercept=True,
                 normalize=False, scoring=None, cv=None, class_weight=None,
                 store_cv_values=False):
        super(RidgeClassifierCV, self).__init__(
            alphas=alphas, fit_intercept=fit_intercept, normalize=normalize,
            scoring=scoring, cv=cv, store_cv_values=store_cv_values)
        self.class_weight = class_weight
```

在这个具体例子中，模型工作了 12 步后判定可以提交。随后该任务的测试成功运行，验证了模型的解决方案确实处理了该问题。有些任务在模型提交解决方案之前需要超过 100 轮；另一些任务中，模型会一直尝试，直到耗尽上下文。

> In this particular example, the model worked for 12 steps before deciding that it was ready to submit. The task's tests then ran successfully, verifying that the model's solution addressed the problem. Some tasks took more than 100 turns before the model submitted its solution; in others, the model kept trying until it ran out of context.

通过对比更新后的 Claude 3.5 Sonnet 与旧模型的尝试，我们发现更新后的 3.5 Sonnet 更常自我纠正。它也展现出尝试多种不同解法的能力，而不会卡在反复犯同一个错误上。

> From reviewing attempts from the updated Claude 3.5 Sonnet compared to older models, updated 3.5 Sonnet self-corrects more often. It also shows an ability to try several different solutions, rather than getting stuck making the same mistake over and over.

## 挑战

> Challenges

SWE-bench Verified 是一项强大的评测，但运行起来也比简单的单轮评测更复杂。以下是我们在使用它时遇到的一些挑战——其他 AI 开发者也可能遇到这些挑战。

> SWE-bench Verified is a powerful evaluation, but it’s also more complex to run than simple, single-turn evals. These are some of the challenges that we faced in using it—challenges that other AI developers might also encounter.

1. **耗时长且 Token 成本高。** 上面的例子来自一个在 12 步内成功完成的案例。然而，许多成功运行需要模型经过数百轮才能解决，并消耗 >100k Token。更新后的 Claude 3.5 Sonnet 非常执着：只要时间足够，它常常能绕过问题找到出路，但这可能代价高昂；<br>**Duration and high token costs.** The examples above are from a case that was successfully completed in 12 steps. However, many successful runs took hundreds of turns for the model to resolve, and >100k tokens. The updated Claude 3.5 Sonnet is tenacious: it can often find its way around a problem given enough time, but that can be expensive;

2. **评分。** 在检查失败任务时，我们发现有些情况下模型行为正确，但存在环境配置问题，或安装补丁被应用了两次。解决这些系统问题，对于准确了解 AI Agent 的表现至关重要。<br>**Grading.** While inspecting failed tasks, we found cases where the model behaved correctly, but there were environment setup issues, or problems with install patches being applied twice. Resolving these systems issues is crucial for getting an accurate picture of an AI agent's performance.

3. **隐藏测试。** 由于模型看不到用于评分的测试，它常常「以为」自己已经成功，而任务实际上失败了。其中一些失败是因为模型在错误的抽象层级上解决了问题（贴了一块创可贴，而不是做更深层的重构）。另一些失败则显得不那么公平：它们解决了问题，但与原任务的单元测试并不匹配。<br>**Hidden tests.** Because the model cannot see the tests it's being graded against, it often “thinks” that it has succeeded when the task actually is a failure. Some of these failures are because the model solved the problem at the wrong level of abstraction (applying a bandaid instead of a deeper refactor). Other failures feel a little less fair: they solve the problem, but do not match the unit tests from the original task.

4. **多模态。** 尽管更新后的 Claude 3.5 Sonnet 具备出色的视觉和多模态能力，我们并没有实现让它查看保存到文件系统或作为 URL 引用的文件的方式。这使得调试某些任务（尤其是来自 Matplotlib 的任务）特别困难，也更容易出现模型幻觉。这里显然有开发者可以改进的低垂果实——而且 SWE-bench 已推出一项新的[聚焦多模态任务的评测](https://www.swebench.com/multimodal.html)。我们期待在不久的将来看到开发者借助 Claude 在这项评测上取得更高分数。<br>**Multimodal.** Despite the updated Claude 3.5 Sonnet having excellent vision and multimodal capabilities, we did not implement a way for it to view files saved to the filesystem or referenced as URLs. This made debugging certain tasks (especially those from Matplotlib) especially difficult, and also prone to model hallucinations. There is definitely low-hanging fruit here for developers to improve upon—and SWE-bench has launched a new [evaluation focused on multi-modal tasks](https://www.swebench.com/multimodal.html). We look forward to seeing developers achieve higher scores on this eval with Claude in the near future.

升级后的 Claude 3.5 Sonnet 凭借一个简单的 Prompt 和两个通用工具，在 SWE-bench Verified 上取得了 49% 的成绩，超过此前最先进水平（45%）。我们有信心，基于新的 Claude 3.5 Sonnet 进行构建的开发者，会很快找到新的、更好的方法，把 SWE-bench 分数提升到我们在此初步展示的水平之上。

> The upgraded Claude 3.5 Sonnet achieved 49% on SWE-bench Verified, beating the previous state-of-the-art (45%), with a simple prompt and two general purpose tools. We feel confident that developers building with the new Claude 3.5 Sonnet will quickly find new, better ways to improve SWE-bench scores over what we've initially demonstrated here.

## 致谢

> Acknowledgments

Erik Schluntz 优化了 SWE-bench Agent 并撰写了这篇博文。Simon Biggs、Dawn Drain 和 Eric Christiansen 协助实现了该基准。Shauna Kravec、Dawn Drain、Felipe Rosso、Nova DasSarma、Ven Chandrasekaran 以及许多其他人为训练 Claude 3.5 Sonnet、使其擅长 Agent 式编程做出了贡献。

> Erik Schluntz optimized the SWE-bench agent and wrote this blog post. Simon Biggs, Dawn Drain, and Eric Christiansen helped implement the benchmark. Shauna Kravec, Dawn Drain, Felipe Rosso, Nova DasSarma, Ven Chandrasekaran, and many others contributed to training Claude 3.5 Sonnet to be excellent at agentic coding.
