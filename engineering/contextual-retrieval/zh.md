# 推出上下文检索

Anthropic Engineering · 2024-09-19 · [英文原文](https://www.anthropic.com/research/contextual-retrieval) · 非官方译文

[返回译库](../../README.md) · [中英对照](bilingual.md)

---

要让 AI 模型在特定场景中发挥作用，它往往需要获取背景知识。例如，客户支持聊天机器人需要了解其所服务的具体业务，法律分析机器人则需要掌握大量过往案件。

开发者通常使用检索增强生成（Retrieval-Augmented Generation，RAG）来扩展 AI 模型的知识。RAG 会从知识库中检索相关信息，并将其附加到用户的 Prompt 中，从而显著提升模型的回复质量。问题在于，传统 RAG 方案在编码信息时会去掉上下文，这常常导致系统无法从知识库中检索到相关信息。

在本文中，我们介绍一种能显著改进 RAG 检索步骤的方法。该方法称为「上下文检索」（Contextual Retrieval），并使用两项子技术：上下文嵌入（Contextual Embeddings）和上下文 BM25（Contextual BM25）。该方法可将检索失败次数减少 49%；若再结合重排序，则可减少 67%。这些结果代表着检索准确率的显著提升，并会直接转化为下游任务的更好表现。

你可以通过 [我们的 cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide)，轻松用 Claude 部署自己的上下文检索方案。

### 关于直接使用更长 Prompt 的说明

有时最简单的方案就是最好的。如果你的知识库小于 200,000 个 Token（大约 500 页材料），你可以直接把整个知识库放进交给模型的 Prompt 里，而无需使用 RAG 或类似方法。

几周前，我们为 Claude 发布了 [Prompt 缓存](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching)，这让上述做法显著更快、也更具成本效益。开发者现在可以在多次 API 调用之间缓存常用 Prompt，将延迟降低 > 2x，并将成本最多降低 90%（你可以通过阅读我们的 [Prompt 缓存 cookbook](https://platform.claude.com/cookbook/misc-prompt-caching) 了解其工作方式）。

不过，随着知识库不断增大，你会需要一种更具扩展性的方案。这正是上下文检索发挥作用的地方。

## RAG 入门：扩展到更大的知识库

对于无法放入上下文窗口的更大知识库，RAG 是典型方案。RAG 会按以下步骤预处理知识库：

1. 将知识库（文档的「语料库」）拆成更小的文本块，通常不超过几百个 Token；

2. 使用嵌入模型将这些文本块转换为编码语义的向量嵌入；

3. 将这些嵌入存入向量数据库，以便按语义相似度进行搜索。

在运行时，当用户向模型输入查询时，系统会使用向量数据库，根据与查询的语义相似度找出最相关的文本块。然后，最相关的文本块会被加入发送给生成模型的 Prompt。

虽然嵌入模型擅长捕捉语义关系，但它们可能漏掉关键的精确匹配。幸运的是，有一种更早的技术可以在这些情况下提供帮助。BM25（Best Matching 25）是一种排序函数，它使用词法匹配来查找精确的词语或短语匹配。对于包含唯一标识符或技术术语的查询，它尤其有效。

BM25 建立在 TF-IDF（Term Frequency-Inverse Document Frequency，词频-逆文档频率）概念之上。TF-IDF 衡量一个词对集合中某篇文档的重要程度。BM25 通过考虑文档长度，并对词频施加饱和函数来改进这一点，从而帮助防止常见词主导结果。

下面说明 BM25 如何在语义嵌入失败时取得成功：假设用户在技术支持数据库中查询 "Error code TS-999"。嵌入模型可能会找到关于错误码的一般内容，但可能漏掉精确的 "TS-999" 匹配。BM25 会查找这一特定文本字符串，以识别相关文档。

RAG 方案可以通过以下步骤结合嵌入与 BM25 技术，更准确地检索最适用的文本块：

1. 将知识库（文档的 "语料库"）拆成更小的文本块，通常不超过几百个 Token；

2. 为这些文本块创建 TF-IDF 编码和语义嵌入；

3. 使用 BM25 根据精确匹配找出排名靠前的文本块；

4. 使用嵌入根据语义相似度找出排名靠前的文本块；

5. 使用排序融合技术合并并去重（3）和（4）的结果；

6. 将排名前 K 的文本块加入 Prompt，以生成回复。

通过同时利用 BM25 和嵌入模型，传统 RAG 系统可以提供更全面、更准确的结果，在精确的术语匹配与更广泛的语义理解之间取得平衡。

![示意图：标准 RAG。预处理阶段将语料库拆成文本块，分别经嵌入模型和 TF-IDF 写入向量数据库与 TF-IDF 索引；运行时查询同时检索二者，经排序融合得到前 K 个文本块，再交给生成模型得到回复。](https://assets.claude.com/45603646e979c62349ce27744a940abf30200d57.png)

*图 1*

一种同时使用嵌入和 Best Match 25（BM25）来检索信息的标准检索增强生成（RAG）系统。TF-IDF（词频-逆文档频率）衡量词语重要性，并构成 BM25 的基础。

这种方法让你能够以较低成本扩展到巨大的知识库，远超单个 Prompt 所能容纳的规模。但这些传统 RAG 系统有一个显著局限：它们常常会破坏上下文。

### 传统 RAG 中的上下文难题

在传统 RAG 中，文档通常会被拆成更小的文本块，以便高效检索。虽然这种方法对许多应用都很有效，但当单个文本块缺少足够上下文时，就可能出现问题。

例如，假设你的知识库中嵌入了一批财务信息（比如美国 SEC 文件），并且你收到了如下问题：*"ACME Corp 在 2023 年第二季度的营收增长是多少？"*

一个相关文本块可能包含这样的文字：*"该公司营收较上一季度增长了 3%。"* 然而，这段文本块本身并没有说明它指的是哪家公司，也没有说明相关时间段，因此很难检索到正确信息，也很难有效使用这些信息。

## 推出上下文检索

上下文检索通过在嵌入之前（「上下文嵌入」）以及创建 BM25 索引之前（「上下文 BM25」），为每个文本块预先加上针对该块的解释性上下文，来解决这一问题。

让我们回到 SEC 文件集合的例子。下面是一个文本块可能如何被转换的示例：

```plaintext
original_chunk = "The company's revenue grew by 3% over the previous quarter."

contextualized_chunk = "This chunk is from an SEC filing on ACME corp's performance in Q2 2023; the previous quarter's revenue was $314 million. The company's revenue grew by 3% over the previous quarter."
```

值得注意的是，过去也曾有人提出其他利用上下文改进检索的方法。其他方案包括：[向文本块添加通用文档摘要](https://aclanthology.org/W02-0405.pdf)（我们做过实验，收益非常有限）、[假设文档嵌入](https://arxiv.org/abs/2212.10496)，以及[基于摘要的索引](https://www.llamaindex.ai/blog/a-new-document-summary-index-for-llm-powered-qa-systems-9a32ece2f9ec)（我们做过评估，表现不佳）。这些方法与本文提出的方法不同。

### 实现上下文检索

当然，手工为知识库中成千上万甚至数百万个文本块做标注，工作量会大得难以承受。为了实现上下文检索，我们转向 Claude。我们编写了一个 Prompt，指示模型提供简洁、针对该文本块的上下文，并利用整篇文档的上下文来解释该文本块。我们使用了以下 Claude 3 Haiku Prompt，为每个文本块生成上下文：

```plaintext
<document> 
{{WHOLE_DOCUMENT}} 
</document> 
Here is the chunk we want to situate within the whole document 
<chunk> 
{{CHUNK_CONTENT}} 
</chunk> 
Please give a short succinct context to situate this chunk within the overall document for the purposes of improving search retrieval of the chunk. Answer only with the succinct context and nothing else. 
```

生成的上下文文本通常为 50-100 个 Token，会在嵌入该文本块之前、以及创建 BM25 索引之前，预先加到该文本块前面。

下面是预处理流程在实践中的样子：

![示意图：上下文检索预处理。语料库拆成文本块后，Claude 为每个文本块生成 50-100 个 Token 的上下文并前置拼接，再分别写入向量数据库和 TF-IDF 索引。](https://assets.claude.com/2496e7c6fedd7ffaa043895c23a4089638b0c21b.png)

*图 2*

*上下文检索是一种能提高检索准确率的预处理技术。*

如果你有兴趣使用上下文检索，可以通过 [我们的 cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide) 开始上手。

### 使用 Prompt 缓存降低上下文检索的成本

得益于上文提到的特殊 Prompt 缓存功能，上下文检索可以在 Claude 上以较低成本实现。有了 Prompt 缓存，你不必为每个文本块都传入参考文档。你只需把文档加载进缓存一次，然后引用先前缓存的内容。假设文本块为 800 个 Token、文档为 8k 个 Token、上下文指令为 50 个 Token，并且每个文本块的上下文为 100 个 Token，**生成上下文化文本块的一次性成本为每百万文档 Token 1.02 美元**。

#### 方法

我们在多种知识领域（代码库、小说、ArXiv 论文、科学论文）、嵌入模型、检索策略和评测指标上进行了实验。我们在 [附录 II](https://assets.anthropic.com/m/1632cded0a125333/original/Contextual-Retrieval-Appendix-2.pdf) 中收录了每个领域所用问题和答案的若干示例。

下图展示了在表现最好的嵌入配置（Gemini Text 004）下、检索前 20 个文本块时，所有知识领域的平均表现。我们使用 1 减去 recall@20 作为评测指标，它衡量的是相关文档未能出现在前 20 个文本块中的比例。完整结果见附录——在我们评估过的每一种嵌入与来源组合中，上下文化都能提升表现。

#### 性能提升

我们的实验表明：

- **上下文嵌入将前 20 个文本块的检索失败率降低了 35%**（5.7% → 3.7%）。

- **结合上下文嵌入与上下文 BM25，将前 20 个文本块的检索失败率降低了 49%**（5.7% → 2.9%）。

![柱状图：标准检索与上下文检索在前 20 个文本块上的平均失败检索率。嵌入 5.7%，嵌入 + BM25 5.0%，上下文嵌入 3.7%，上下文嵌入 + 上下文 BM25 2.9%。](https://assets.claude.com/7f8d739e491fe6b3ba0e6a9c74e4083d760b88c9.png)

*图 3*

*结合上下文嵌入与上下文 BM25，可将前 20 个文本块的检索失败率降低 49%。*

#### 实现时的考虑因素

在实现上下文检索时，有几点需要留意：

1. **文本块边界：** 考虑你如何把文档拆成文本块。文本块大小、文本块边界和文本块重叠的选择，都可能影响检索表现<sup>1</sup>。

2. **嵌入模型：** 虽然上下文检索在我们测试过的所有嵌入模型上都提升了表现，但有些模型可能比其他模型受益更多。我们发现 [Gemini](https://ai.google.dev/gemini-api/docs/embeddings) 和 [Voyage](https://www.voyageai.com/) 的嵌入特别有效。

3. **自定义上下文化 Prompt：** 虽然我们提供的通用 Prompt 效果不错，但针对你的特定领域或用例定制 Prompt，或许能取得更好的结果（例如，加入一份关键术语表，这些术语可能只在知识库的其他文档中定义）。

4. **文本块数量：** 向上下文窗口中加入更多文本块，会提高包含相关信息的机会。不过，更多信息也可能分散模型注意力，因此这样做有上限。我们尝试了提供 5、10 和 20 个文本块，发现使用 20 个是这些选项中表现最好的（比较见附录），但仍值得针对你的用例进行实验。

**始终运行评测：** 把上下文化后的文本块传给模型，并区分哪些是上下文、哪些是文本块本身，可能会改进回复生成。

## 用重排序进一步提升性能

在最后一步，我们可以把上下文检索与另一项技术结合起来，进一步提升性能。在传统 RAG 中，AI 系统会搜索其知识库，找出可能相关的信息文本块。对于大型知识库，这次初始检索常常会返回大量文本块——有时多达数百个——其相关性和重要性各不相同。

重排序是一种常用的过滤技术，用于确保只有最相关的文本块被传给模型。重排序能带来更好的回复，并降低成本和延迟，因为模型处理的信息更少。关键步骤如下：

1. 执行初始检索，得到排名靠前、可能相关的文本块（我们使用了前 150 个）；

2. 将前 N 个文本块连同用户查询一起，送入重排序模型；

3. 使用重排序模型，根据每个文本块与 Prompt 的相关性和重要性为其打分，然后选出前 K 个文本块（我们使用了前 20 个）；

4. 将前 K 个文本块作为上下文传入模型，以生成最终结果。

![示意图：结合上下文检索与重排序。预处理阶段生成并前置上下文后写入向量数据库和 TF-IDF 索引；运行时查询经排序融合得到前 N 个文本块，再经重排序器选出前 K 个文本块交给生成模型。](https://assets.claude.com/8f82c6175a64442ceff4334b54fac2ab3436a1d1.png)

*图 4*

*结合上下文检索与重排序，以最大化检索准确率。*

### 性能提升

市面上有多种重排序模型。我们使用 [Cohere reranker](https://cohere.com/rerank) 进行了测试。Voyage [也提供了重排序器](https://docs.voyageai.com/docs/reranker)，不过我们没有时间测试它。我们的实验表明，在多个领域中，加入重排序步骤能进一步优化检索。

具体来说，我们发现，经过重排序的上下文嵌入与上下文 BM25，将前 20 个文本块的检索失败率降低了 67%（5.7% → 1.9%）。

![柱状图：加入重排序后，标准检索与上下文检索在前 20 个文本块上的平均失败检索率。嵌入 5.7%，嵌入 + BM25 5.0%，重排序嵌入 + BM25 3.5%，上下文嵌入 3.7%，上下文嵌入 + 上下文 BM25 2.9%，重排序上下文嵌入 + 上下文 BM25 1.9%。](https://assets.claude.com/93a70cfbb7cca35bb8d86ea0a23bdeeb699e8e58.png)

*图 5*

*经过重排序的上下文嵌入与上下文 BM25，可将前 20 个文本块的检索失败率降低 67%。*

#### 成本与延迟方面的考虑

使用重排序时，一个重要考虑因素是它对延迟和成本的影响，尤其是在对大量文本块进行重排序时。由于重排序会在运行时增加一个额外步骤，即使重排序器会并行给所有文本块打分，也不可避免地会增加少量延迟。在为更好表现而重排序更多文本块，与为更低延迟和成本而重排序更少文本块之间，存在固有权衡。我们建议针对你的具体用例尝试不同设置，以找到合适的平衡。

## 结论

我们进行了大量测试，比较了上述所有技术的不同组合（嵌入模型、是否使用 BM25、是否使用上下文检索、是否使用重排序器，以及检索的前 K 个结果总数），并覆盖多种不同类型的数据集。下面是我们发现的摘要：

1. 嵌入 + BM25 优于单独使用嵌入；

2. 在我们测试过的嵌入中，Voyage 和 Gemini 的效果最好；

3. 把前 20 个文本块传给模型，比只传前 10 个或前 5 个更有效；

4. 为文本块添加上下文能大幅提高检索准确率；

5. 有重排序优于没有重排序；

6. **这些收益可以叠加**：要最大化性能提升，我们可以把上下文嵌入（来自 Voyage 或 Gemini）与上下文 BM25 结合起来，再加上重排序步骤，并把 20 个文本块加入 Prompt。

我们鼓励所有处理知识库的开发者使用 [我们的 cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide)，试验这些方法，以释放新的性能水平。

## 附录 I

下面按数据集、嵌入提供方、是否在嵌入之外使用 BM25、是否使用上下文检索，以及是否使用重排序，拆解了 Retrievals @ 20 的结果。

Retrievals @ 10 和 @ 5 的检索结果拆解，以及每个数据集的示例问答，见 [附录 II](https://assets.anthropic.com/m/1632cded0a125333/original/Contextual-Retrieval-Appendix-2.pdf)。

![分组柱状图：代码库、模糊代码库、小说、ArXiv 论文和科学论文在六种嵌入模型上、前 20 个文本块的检索失败率，比较嵌入、嵌入 + BM25、重排序嵌入 + BM25、上下文嵌入、上下文嵌入 + 上下文 BM25，以及重排序上下文嵌入 + 上下文 BM25。](https://assets.claude.com/646a894ec4e6120cade9951a362f685cd2ec89b2.png)

*图 6*

*各数据集和嵌入提供方在 recall @ 20 上的 1 减去召回率结果。*

## 致谢

研究与撰文：Daniel Ford。感谢 Orowa Sikder、Gautam Mittal 和 Kenneth 提供关键反馈，感谢 Samuel Flamini 实现 cookbook，感谢 Lauren Polansky 负责项目协调，并感谢 Alex Albert、Susan Payne、Stuart Ritchie 和 Brad Abrams 帮助打磨这篇博文。

## 脚注

<sup>1</sup>关于文本块划分策略的更多阅读，请查看 [此链接](https://www.pinecone.io/learn/chunking-strategies/) 和 [此链接](https://research.trychroma.com/evaluating-chunking)。
