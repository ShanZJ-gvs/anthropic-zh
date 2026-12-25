# 推出上下文检索

> Introducing Contextual Retrieval

Anthropic Engineering · 2024-09-19 · [英文原文](https://www.anthropic.com/research/contextual-retrieval) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

要让 AI 模型在特定场景中发挥作用，它往往需要获取背景知识。例如，客户支持聊天机器人需要了解其所服务的具体业务，法律分析机器人则需要掌握大量过往案件。

> For an AI model to be useful in specific contexts, it often needs access to background knowledge. For example, customer support chatbots need knowledge about the specific business they're being used for, and legal analyst bots need to know about a vast array of past cases.

开发者通常使用检索增强生成（Retrieval-Augmented Generation，RAG）来扩展 AI 模型的知识。RAG 会从知识库中检索相关信息，并将其附加到用户的 Prompt 中，从而显著提升模型的回复质量。问题在于，传统 RAG 方案在编码信息时会去掉上下文，这常常导致系统无法从知识库中检索到相关信息。

> Developers typically enhance an AI model's knowledge using Retrieval-Augmented Generation (RAG). RAG is a method that retrieves relevant information from a knowledge base and appends it to the user's prompt, significantly enhancing the model's response. The problem is that traditional RAG solutions remove context when encoding information, which often results in the system failing to retrieve the relevant information from the knowledge base.

在本文中，我们介绍一种能显著改进 RAG 检索步骤的方法。该方法称为「上下文检索」（Contextual Retrieval），并使用两项子技术：上下文嵌入（Contextual Embeddings）和上下文 BM25（Contextual BM25）。该方法可将检索失败次数减少 49%；若再结合重排序，则可减少 67%。这些结果代表着检索准确率的显著提升，并会直接转化为下游任务的更好表现。

> In this post, we outline a method that dramatically improves the retrieval step in RAG. The method is called “Contextual Retrieval” and uses two sub-techniques: Contextual Embeddings and Contextual BM25. This method can reduce the number of failed retrievals by 49% and, when combined with reranking, by 67%. These represent significant improvements in retrieval accuracy, which directly translates to better performance in downstream tasks.

你可以通过 [我们的 cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide)，轻松用 Claude 部署自己的上下文检索方案。

> You can easily deploy your own Contextual Retrieval solution with Claude with [our cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide).

### 关于直接使用更长 Prompt 的说明

> A note on simply using a longer prompt

有时最简单的方案就是最好的。如果你的知识库小于 200,000 个 Token（大约 500 页材料），你可以直接把整个知识库放进交给模型的 Prompt 里，而无需使用 RAG 或类似方法。

> Sometimes the simplest solution is the best. If your knowledge base is smaller than 200,000 tokens (about 500 pages of material), you can just include the entire knowledge base in the prompt that you give the model, with no need for RAG or similar methods.

几周前，我们为 Claude 发布了 [Prompt 缓存](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching)，这让上述做法显著更快、也更具成本效益。开发者现在可以在多次 API 调用之间缓存常用 Prompt，将延迟降低 > 2x，并将成本最多降低 90%（你可以通过阅读我们的 [Prompt 缓存 cookbook](https://platform.claude.com/cookbook/misc-prompt-caching) 了解其工作方式）。

> A few weeks ago, we released [prompt caching](https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching) for Claude, which makes this approach significantly faster and more cost-effective. Developers can now cache frequently used prompts between API calls, reducing latency by > 2x and costs by up to 90% (you can see how it works by reading our [prompt caching cookbook](https://platform.claude.com/cookbook/misc-prompt-caching)).

不过，随着知识库不断增大，你会需要一种更具扩展性的方案。这正是上下文检索发挥作用的地方。

> However, as your knowledge base grows, you'll need a more scalable solution. That’s where Contextual Retrieval comes in.

## RAG 入门：扩展到更大的知识库

> A primer on RAG: scaling to larger knowledge bases

对于无法放入上下文窗口的更大知识库，RAG 是典型方案。RAG 会按以下步骤预处理知识库：

> For larger knowledge bases that don't fit within the context window, RAG is the typical solution. RAG works by preprocessing a knowledge base using the following steps:

1. 将知识库（文档的「语料库」）拆成更小的文本块，通常不超过几百个 Token；<br>Break down the knowledge base (the “corpus” of documents) into smaller chunks of text, usually no more than a few hundred tokens;

2. 使用嵌入模型将这些文本块转换为编码语义的向量嵌入；<br>Use an embedding model to convert these chunks into vector embeddings that encode meaning;

3. 将这些嵌入存入向量数据库，以便按语义相似度进行搜索。<br>Store these embeddings in a vector database that allows for searching by semantic similarity.

在运行时，当用户向模型输入查询时，系统会使用向量数据库，根据与查询的语义相似度找出最相关的文本块。然后，最相关的文本块会被加入发送给生成模型的 Prompt。

> At runtime, when a user inputs a query to the model, the vector database is used to find the most relevant chunks based on semantic similarity to the query. Then, the most relevant chunks are added to the prompt sent to the generative model.

虽然嵌入模型擅长捕捉语义关系，但它们可能漏掉关键的精确匹配。幸运的是，有一种更早的技术可以在这些情况下提供帮助。BM25（Best Matching 25）是一种排序函数，它使用词法匹配来查找精确的词语或短语匹配。对于包含唯一标识符或技术术语的查询，它尤其有效。

> While embedding models excel at capturing semantic relationships, they can miss crucial exact matches. Fortunately, there’s an older technique that can assist in these situations. BM25 (Best Matching 25) is a ranking function that uses lexical matching to find precise word or phrase matches. It's particularly effective for queries that include unique identifiers or technical terms.

BM25 建立在 TF-IDF（Term Frequency-Inverse Document Frequency，词频-逆文档频率）概念之上。TF-IDF 衡量一个词对集合中某篇文档的重要程度。BM25 通过考虑文档长度，并对词频施加饱和函数来改进这一点，从而帮助防止常见词主导结果。

> BM25 works by building upon the TF-IDF (Term Frequency-Inverse Document Frequency) concept. TF-IDF measures how important a word is to a document in a collection. BM25 refines this by considering document length and applying a saturation function to term frequency, which helps prevent common words from dominating the results.

下面说明 BM25 如何在语义嵌入失败时取得成功：假设用户在技术支持数据库中查询 "Error code TS-999"。嵌入模型可能会找到关于错误码的一般内容，但可能漏掉精确的 "TS-999" 匹配。BM25 会查找这一特定文本字符串，以识别相关文档。

> Here’s how BM25 can succeed where semantic embeddings fail: Suppose a user queries "Error code TS-999" in a technical support database. An embedding model might find content about error codes in general, but could miss the exact "TS-999" match. BM25 looks for this specific text string to identify the relevant documentation.

RAG 方案可以通过以下步骤结合嵌入与 BM25 技术，更准确地检索最适用的文本块：

> RAG solutions can more accurately retrieve the most applicable chunks by combining the embeddings and BM25 techniques using the following steps:

1. 将知识库（文档的 "语料库"）拆成更小的文本块，通常不超过几百个 Token；<br>Break down the knowledge base (the "corpus" of documents) into smaller chunks of text, usually no more than a few hundred tokens;

2. 为这些文本块创建 TF-IDF 编码和语义嵌入；<br>Create TF-IDF encodings and semantic embeddings for these chunks;

3. 使用 BM25 根据精确匹配找出排名靠前的文本块；<br>Use BM25 to find top chunks based on exact matches;

4. 使用嵌入根据语义相似度找出排名靠前的文本块；<br>Use embeddings to find top chunks based on semantic similarity;

5. 使用排序融合技术合并并去重（3）和（4）的结果；<br>Combine and deduplicate results from (3) and (4) using rank fusion techniques;

6. 将排名前 K 的文本块加入 Prompt，以生成回复。<br>Add the top-K chunks to the prompt to generate the response.

通过同时利用 BM25 和嵌入模型，传统 RAG 系统可以提供更全面、更准确的结果，在精确的术语匹配与更广泛的语义理解之间取得平衡。

> By leveraging both BM25 and embedding models, traditional RAG systems can provide more comprehensive and accurate results, balancing precise term matching with broader semantic understanding.

![Diagram of standard RAG. Preprocessing splits the corpus into chunks and writes embeddings and TF-IDF encodings into a vector database and a TF-IDF index; at runtime the query searches both, rank fusion selects the top K chunks, and the generative model produces a response.](https://assets.claude.com/45603646e979c62349ce27744a940abf30200d57.png)

*图 1*

> Figure 1

一种同时使用嵌入和 Best Match 25（BM25）来检索信息的标准检索增强生成（RAG）系统。TF-IDF（词频-逆文档频率）衡量词语重要性，并构成 BM25 的基础。

> A Standard Retrieval-Augmented Generation (RAG) system that uses both embeddings and Best Match 25 (BM25) to retrieve information. TF-IDF (term frequency-inverse document frequency) measures word importance and forms the basis for BM25.

这种方法让你能够以较低成本扩展到巨大的知识库，远超单个 Prompt 所能容纳的规模。但这些传统 RAG 系统有一个显著局限：它们常常会破坏上下文。

> This approach allows you to cost-effectively scale to enormous knowledge bases, far beyond what could fit in a single prompt. But these traditional RAG systems have a significant limitation: they often destroy context.

### 传统 RAG 中的上下文难题

> The context conundrum in traditional RAG

在传统 RAG 中，文档通常会被拆成更小的文本块，以便高效检索。虽然这种方法对许多应用都很有效，但当单个文本块缺少足够上下文时，就可能出现问题。

> In traditional RAG, documents are typically split into smaller chunks for efficient retrieval. While this approach works well for many applications, it can lead to problems when individual chunks lack sufficient context.

例如，假设你的知识库中嵌入了一批财务信息（比如美国 SEC 文件），并且你收到了如下问题：*"ACME Corp 在 2023 年第二季度的营收增长是多少？"*

> For example, imagine you had a collection of financial information (say, U.S. SEC filings) embedded in your knowledge base, and you received the following question: *"What was the revenue growth for ACME Corp in Q2 2023?"*

一个相关文本块可能包含这样的文字：*"该公司营收较上一季度增长了 3%。"* 然而，这段文本块本身并没有说明它指的是哪家公司，也没有说明相关时间段，因此很难检索到正确信息，也很难有效使用这些信息。

> A relevant chunk might contain the text: *"The company's revenue grew by 3% over the previous quarter."* However, this chunk on its own doesn't specify which company it's referring to or the relevant time period, making it difficult to retrieve the right information or use the information effectively.

## 推出上下文检索

> Introducing Contextual Retrieval

上下文检索通过在嵌入之前（「上下文嵌入」）以及创建 BM25 索引之前（「上下文 BM25」），为每个文本块预先加上针对该块的解释性上下文，来解决这一问题。

> Contextual Retrieval solves this problem by prepending chunk-specific explanatory context to each chunk before embedding (“Contextual Embeddings”) and creating the BM25 index (“Contextual BM25”).

让我们回到 SEC 文件集合的例子。下面是一个文本块可能如何被转换的示例：

> Let’s return to our SEC filings collection example. Here's an example of how a chunk might be transformed:

```plaintext
original_chunk = "The company's revenue grew by 3% over the previous quarter."

contextualized_chunk = "This chunk is from an SEC filing on ACME corp's performance in Q2 2023; the previous quarter's revenue was $314 million. The company's revenue grew by 3% over the previous quarter."
```

值得注意的是，过去也曾有人提出其他利用上下文改进检索的方法。其他方案包括：[向文本块添加通用文档摘要](https://aclanthology.org/W02-0405.pdf)（我们做过实验，收益非常有限）、[假设文档嵌入](https://arxiv.org/abs/2212.10496)，以及[基于摘要的索引](https://www.llamaindex.ai/blog/a-new-document-summary-index-for-llm-powered-qa-systems-9a32ece2f9ec)（我们做过评估，表现不佳）。这些方法与本文提出的方法不同。

> It is worth noting that other approaches to using context to improve retrieval have been proposed in the past. Other proposals include: [adding generic document summaries to chunks](https://aclanthology.org/W02-0405.pdf) (we experimented and saw very limited gains), [hypothetical document embedding](https://arxiv.org/abs/2212.10496), and [summary-based indexing](https://www.llamaindex.ai/blog/a-new-document-summary-index-for-llm-powered-qa-systems-9a32ece2f9ec) (we evaluated and saw low performance). These methods differ from what is proposed in this post.

### 实现上下文检索

> Implementing Contextual Retrieval

当然，手工为知识库中成千上万甚至数百万个文本块做标注，工作量会大得难以承受。为了实现上下文检索，我们转向 Claude。我们编写了一个 Prompt，指示模型提供简洁、针对该文本块的上下文，并利用整篇文档的上下文来解释该文本块。我们使用了以下 Claude 3 Haiku Prompt，为每个文本块生成上下文：

> Of course, it would be far too much work to manually annotate the thousands or even millions of chunks in a knowledge base. To implement Contextual Retrieval, we turn to Claude. We’ve written a prompt that instructs the model to provide concise, chunk-specific context that explains the chunk using the context of the overall document. We used the following Claude 3 Haiku prompt to generate context for each chunk:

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

> The resulting contextual text, usually 50-100 tokens, is prepended to the chunk before embedding it and before creating the BM25 index.

下面是预处理流程在实践中的样子：

> Here’s what the preprocessing flow looks like in practice:

![Diagram of Contextual Retrieval preprocessing. The corpus is split into chunks; Claude generates 50-100 tokens of context for each chunk and prepends it, then the contextualized chunks are written to a vector database and a TF-IDF index.](https://assets.claude.com/2496e7c6fedd7ffaa043895c23a4089638b0c21b.png)

*图 2*

> Figure 2

*上下文检索是一种能提高检索准确率的预处理技术。*

> *Contextual Retrieval is a preprocessing technique that improves retrieval accuracy.*

如果你有兴趣使用上下文检索，可以通过 [我们的 cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide) 开始上手。

> If you’re interested in using Contextual Retrieval, you can get started with [our cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide).

### 使用 Prompt 缓存降低上下文检索的成本

> Using Prompt Caching to reduce the costs of Contextual Retrieval

得益于上文提到的特殊 Prompt 缓存功能，上下文检索可以在 Claude 上以较低成本实现。有了 Prompt 缓存，你不必为每个文本块都传入参考文档。你只需把文档加载进缓存一次，然后引用先前缓存的内容。假设文本块为 800 个 Token、文档为 8k 个 Token、上下文指令为 50 个 Token，并且每个文本块的上下文为 100 个 Token，**生成上下文化文本块的一次性成本为每百万文档 Token 1.02 美元**。

> Contextual Retrieval is uniquely possible at low cost with Claude, thanks to the special prompt caching feature we mentioned above. With prompt caching, you don’t need to pass in the reference document for every chunk. You simply load the document into the cache once and then reference the previously cached content. Assuming 800 token chunks, 8k token documents, 50 token context instructions, and 100 tokens of context per chunk, **the one-time cost to generate contextualized chunks is $1.02 per million document tokens**.

#### 方法

> Methodology

我们在多种知识领域（代码库、小说、ArXiv 论文、科学论文）、嵌入模型、检索策略和评测指标上进行了实验。我们在 [附录 II](https://assets.anthropic.com/m/1632cded0a125333/original/Contextual-Retrieval-Appendix-2.pdf) 中收录了每个领域所用问题和答案的若干示例。

> We experimented across various knowledge domains (codebases, fiction, ArXiv papers, Science Papers), embedding models, retrieval strategies, and evaluation metrics. We’ve included a few examples of the questions and answers we used for each domain in [Appendix II](https://assets.anthropic.com/m/1632cded0a125333/original/Contextual-Retrieval-Appendix-2.pdf).

下图展示了在表现最好的嵌入配置（Gemini Text 004）下、检索前 20 个文本块时，所有知识领域的平均表现。我们使用 1 减去 recall@20 作为评测指标，它衡量的是相关文档未能出现在前 20 个文本块中的比例。完整结果见附录——在我们评估过的每一种嵌入与来源组合中，上下文化都能提升表现。

> The graphs below show the average performance across all knowledge domains with the top-performing embedding configuration (Gemini Text 004) and retrieving the top-20-chunks. We use 1 minus recall@20 as our evaluation metric, which measures the percentage of relevant documents that fail to be retrieved within the top 20 chunks. You can see the full results in the appendix - contextualizing improves performance in every embedding-source combination we evaluated.

#### 性能提升

> Performance improvements

我们的实验表明：

> Our experiments showed that:

- **上下文嵌入将前 20 个文本块的检索失败率降低了 35%**（5.7% → 3.7%）。<br>**Contextual Embeddings reduced the top-20-chunk retrieval failure rate by 35%** (5.7% → 3.7%).

- **结合上下文嵌入与上下文 BM25，将前 20 个文本块的检索失败率降低了 49%**（5.7% → 2.9%）。<br>**Combining Contextual Embeddings and Contextual BM25 reduced the top-20-chunk retrieval failure rate by 49%** (5.7% → 2.9%).

![Bar chart of average failed retrievals at 20 for standard and Contextual Retrieval. Embedding 5.7%, Embedding + BM25 5.0%, Contextual embedding 3.7%, Contextual embedding + contextual BM25 2.9%.](https://assets.claude.com/7f8d739e491fe6b3ba0e6a9c74e4083d760b88c9.png)

*图 3*

> Figure 3

*结合上下文嵌入与上下文 BM25，可将前 20 个文本块的检索失败率降低 49%。*

> *Combining Contextual Embedding and Contextual BM25 reduce the top-20-chunk retrieval failure rate by 49%.*

#### 实现时的考虑因素

> Implementation considerations

在实现上下文检索时，有几点需要留意：

> When implementing Contextual Retrieval, there are a few considerations to keep in mind:

1. **文本块边界：** 考虑你如何把文档拆成文本块。文本块大小、文本块边界和文本块重叠的选择，都可能影响检索表现<sup>1</sup>。<br>**Chunk boundaries:** Consider how you split your documents into chunks. The choice of chunk size, chunk boundary, and chunk overlap can affect retrieval performance<sup>1</sup>.

2. **嵌入模型：** 虽然上下文检索在我们测试过的所有嵌入模型上都提升了表现，但有些模型可能比其他模型受益更多。我们发现 [Gemini](https://ai.google.dev/gemini-api/docs/embeddings) 和 [Voyage](https://www.voyageai.com/) 的嵌入特别有效。<br>**Embedding model:** Whereas Contextual Retrieval improves performance across all embedding models we tested, some models may benefit more than others. We found [Gemini](https://ai.google.dev/gemini-api/docs/embeddings) and [Voyage](https://www.voyageai.com/) embeddings to be particularly effective.

3. **自定义上下文化 Prompt：** 虽然我们提供的通用 Prompt 效果不错，但针对你的特定领域或用例定制 Prompt，或许能取得更好的结果（例如，加入一份关键术语表，这些术语可能只在知识库的其他文档中定义）。<br>**Custom contextualizer prompts:** While the generic prompt we provided works well, you may be able to achieve even better results with prompts tailored to your specific domain or use case (for example, including a glossary of key terms that might only be defined in other documents in the knowledge base).

4. **文本块数量：** 向上下文窗口中加入更多文本块，会提高包含相关信息的机会。不过，更多信息也可能分散模型注意力，因此这样做有上限。我们尝试了提供 5、10 和 20 个文本块，发现使用 20 个是这些选项中表现最好的（比较见附录），但仍值得针对你的用例进行实验。<br>**Number of chunks:** Adding more chunks into the context window increases the chances that you include the relevant information. However, more information can be distracting for models so there's a limit to this. We tried delivering 5, 10, and 20 chunks, and found using 20 to be the most performant of these options (see appendix for comparisons) but it’s worth experimenting on your use case.

**始终运行评测：** 把上下文化后的文本块传给模型，并区分哪些是上下文、哪些是文本块本身，可能会改进回复生成。

> **Always run evals:** Response generation may be improved by passing it the contextualized chunk and distinguishing between what is context and what is the chunk.

## 用重排序进一步提升性能

> Further boosting performance with Reranking

在最后一步，我们可以把上下文检索与另一项技术结合起来，进一步提升性能。在传统 RAG 中，AI 系统会搜索其知识库，找出可能相关的信息文本块。对于大型知识库，这次初始检索常常会返回大量文本块——有时多达数百个——其相关性和重要性各不相同。

> In a final step, we can combine Contextual Retrieval with another technique to give even more performance improvements. In traditional RAG, the AI system searches its knowledge base to find the potentially relevant information chunks. With large knowledge bases, this initial retrieval often returns a lot of chunks—sometimes hundreds—of varying relevance and importance.

重排序是一种常用的过滤技术，用于确保只有最相关的文本块被传给模型。重排序能带来更好的回复，并降低成本和延迟，因为模型处理的信息更少。关键步骤如下：

> Reranking is a commonly used filtering technique to ensure that only the most relevant chunks are passed to the model. Reranking provides better responses and reduces cost and latency because the model is processing less information. The key steps are:

1. 执行初始检索，得到排名靠前、可能相关的文本块（我们使用了前 150 个）；<br>Perform initial retrieval to get the top potentially relevant chunks (we used the top 150);

2. 将前 N 个文本块连同用户查询一起，送入重排序模型；<br>Pass the top-N chunks, along with the user's query, through the reranking model;

3. 使用重排序模型，根据每个文本块与 Prompt 的相关性和重要性为其打分，然后选出前 K 个文本块（我们使用了前 20 个）；<br>Using a reranking model, give each chunk a score based on its relevance and importance to the prompt, then select the top-K chunks (we used the top 20);

4. 将前 K 个文本块作为上下文传入模型，以生成最终结果。<br>Pass the top-K chunks into the model as context to generate the final result.

![Diagram combining Contextual Retrieval and reranking. Preprocessing prepends generated context and writes to a vector database and TF-IDF index; at runtime the query goes through rank fusion for the top N chunks, then a reranker selects the top K chunks for the generative model.](https://assets.claude.com/8f82c6175a64442ceff4334b54fac2ab3436a1d1.png)

*图 4*

> Figure 4

*结合上下文检索与重排序，以最大化检索准确率。*

> *Combine Contextual Retrieva and Reranking to maximize retrieval accuracy.*

### 性能提升

> Performance improvements

市面上有多种重排序模型。我们使用 [Cohere reranker](https://cohere.com/rerank) 进行了测试。Voyage [也提供了重排序器](https://docs.voyageai.com/docs/reranker)，不过我们没有时间测试它。我们的实验表明，在多个领域中，加入重排序步骤能进一步优化检索。

> There are several reranking models on the market. We ran our tests with the [Cohere reranker](https://cohere.com/rerank). Voyage [also offers a reranker](https://docs.voyageai.com/docs/reranker), though we did not have time to test it. Our experiments showed that, across various domains, adding a reranking step further optimizes retrieval.

具体来说，我们发现，经过重排序的上下文嵌入与上下文 BM25，将前 20 个文本块的检索失败率降低了 67%（5.7% → 1.9%）。

> Specifically, we found that Reranked Contextual Embedding and Contextual BM25 reduced the top-20-chunk retrieval failure rate by 67% (5.7% → 1.9%).

![Bar chart of average failed retrievals at 20 after adding reranking. Embedding 5.7%, Embedding + BM25 5.0%, Reranked embedding + BM25 3.5%, Contextual embedding 3.7%, Contextual embedding + contextual BM25 2.9%, Reranked contextual embedding + contextual BM25 1.9%.](https://assets.claude.com/93a70cfbb7cca35bb8d86ea0a23bdeeb699e8e58.png)

*图 5*

> Figure 5

*经过重排序的上下文嵌入与上下文 BM25，可将前 20 个文本块的检索失败率降低 67%。*

> *Reranked Contextual Embedding and Contextual BM25 reduces the top-20-chunk retrieval failure rate by 67%.*

#### 成本与延迟方面的考虑

> Cost and latency considerations

使用重排序时，一个重要考虑因素是它对延迟和成本的影响，尤其是在对大量文本块进行重排序时。由于重排序会在运行时增加一个额外步骤，即使重排序器会并行给所有文本块打分，也不可避免地会增加少量延迟。在为更好表现而重排序更多文本块，与为更低延迟和成本而重排序更少文本块之间，存在固有权衡。我们建议针对你的具体用例尝试不同设置，以找到合适的平衡。

> One important consideration with reranking is the impact on latency and cost, especially when reranking a large number of chunks. Because reranking adds an extra step at runtime, it inevitably adds a small amount of latency, even though the reranker scores all the chunks in parallel. There is an inherent trade-off between reranking more chunks for better performance vs. reranking fewer for lower latency and cost. We recommend experimenting with different settings on your specific use case to find the right balance.

## 结论

> Conclusion

我们进行了大量测试，比较了上述所有技术的不同组合（嵌入模型、是否使用 BM25、是否使用上下文检索、是否使用重排序器，以及检索的前 K 个结果总数），并覆盖多种不同类型的数据集。下面是我们发现的摘要：

> We ran a large number of tests, comparing different combinations of all the techniques described above (embedding model, use of BM25, use of contextual retrieval, use of a reranker, and total # of top-K results retrieved), all across a variety of different dataset types. Here’s a summary of what we found:

1. 嵌入 + BM25 优于单独使用嵌入；<br>Embeddings+BM25 is better than embeddings on their own;

2. 在我们测试过的嵌入中，Voyage 和 Gemini 的效果最好；<br>Voyage and Gemini have the best embeddings of the ones we tested;

3. 把前 20 个文本块传给模型，比只传前 10 个或前 5 个更有效；<br>Passing the top-20 chunks to the model is more effective than just the top-10 or top-5;

4. 为文本块添加上下文能大幅提高检索准确率；<br>Adding context to chunks improves retrieval accuracy a lot;

5. 有重排序优于没有重排序；<br>Reranking is better than no reranking;

6. **这些收益可以叠加**：要最大化性能提升，我们可以把上下文嵌入（来自 Voyage 或 Gemini）与上下文 BM25 结合起来，再加上重排序步骤，并把 20 个文本块加入 Prompt。<br>**All these benefits stack**: to maximize performance improvements, we can combine contextual embeddings (from Voyage or Gemini) with contextual BM25, plus a reranking step, and adding the 20 chunks to the prompt.

我们鼓励所有处理知识库的开发者使用 [我们的 cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide)，试验这些方法，以释放新的性能水平。

> We encourage all developers working with knowledge bases to use [our cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide) to experiment with these approaches to unlock new levels of performance.

## 附录 I

> Appendix I

下面按数据集、嵌入提供方、是否在嵌入之外使用 BM25、是否使用上下文检索，以及是否使用重排序，拆解了 Retrievals @ 20 的结果。

> Below is a breakdown of results across datasets, embedding providers, use of BM25 in addition to embeddings, use of contextual retrieval, and use of reranking for Retrievals @ 20.

Retrievals @ 10 和 @ 5 的检索结果拆解，以及每个数据集的示例问答，见 [附录 II](https://assets.anthropic.com/m/1632cded0a125333/original/Contextual-Retrieval-Appendix-2.pdf)。

> See [Appendix II](https://assets.anthropic.com/m/1632cded0a125333/original/Contextual-Retrieval-Appendix-2.pdf) for the breakdowns for Retrievals @ 10 and @ 5 as well as example questions and answers for each dataset.

![Grouped bar charts of failed retrievals at 20 across codebases, vague codebases, fiction, ArXiv papers, and science papers for six embedding models, comparing embedding, embedding + BM25, reranked embedding + BM25, contextual embedding, contextual embedding + contextual BM25, and reranked contextual embedding + contextual BM25.](https://assets.claude.com/646a894ec4e6120cade9951a362f685cd2ec89b2.png)

*图 6*

> Figure 6

*各数据集和嵌入提供方在 recall @ 20 上的 1 减去召回率结果。*

> *1 minus recall @ 20 results across data sets and embedding providers.*

## 致谢

> Acknowledgments

研究与撰文：Daniel Ford。感谢 Orowa Sikder、Gautam Mittal 和 Kenneth 提供关键反馈，感谢 Samuel Flamini 实现 cookbook，感谢 Lauren Polansky 负责项目协调，并感谢 Alex Albert、Susan Payne、Stuart Ritchie 和 Brad Abrams 帮助打磨这篇博文。

> Research and writing by Daniel Ford. Thanks to Orowa Sikder, Gautam Mittal, and Kenneth for critical feedback, Samuel Flamini for implementing the cookbooks, Lauren Polansky for project coordination and Alex Albert, Susan Payne, Stuart Ritchie, and Brad Abrams for shaping this blog post.

## 脚注

> Footnotes

<sup>1</sup>关于文本块划分策略的更多阅读，请查看 [此链接](https://www.pinecone.io/learn/chunking-strategies/) 和 [此链接](https://research.trychroma.com/evaluating-chunking)。

> <sup>1</sup>For additional reading on chunking strategies, check out [this link](https://www.pinecone.io/learn/chunking-strategies/) and [this link](https://research.trychroma.com/evaluating-chunking).
