# 在 Anthropic 重新设计源代码管理

>  Redesigning source control at Anthropic

Anthropic Engineering · 2026-10-13 · [英文原文](https://www.anthropic.com/research/redesigning-source-control) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

*10 月 15 日更新，补充了那些率先开创我们在 Scion 中所用许多技术的项目的更多细节。*

> *Updated October 15 to include more detail on the projects that pioneered many of the techniques we use in Scion.*

在 Anthropic，写代码已经不再是构建系统或开展研究的瓶颈。Claude 能够以我们前所未见的速度和规模，自主迭代研究循环、对复杂程序做微优化，并从零构建新服务。现在的瓶颈，是所有按人类规模构建的开发者基础设施：源代码管理、构建和 CI。

> At Anthropic, coding is no longer the bottleneck to building systems or doing research. Claude is able to autonomously iterate on research loops, micro-optimize complex programs, and build new services from the ground up at a speed and scale we haven’t seen before. The bottleneck, now, is all of the developer infrastructure built for human scale: source control, builds, and CI.

2026 年 5 月，Anthropic 平均每天合并约 2,500 次代码变更；截至 9 月，我们每天合并超过 30,000 次。我们不认为这一增长速度会很快放缓；合并代码的潜在需求几乎是无限的，而我们每消除一个瓶颈，都会立刻进一步增加我们产出的代码量。

> In May 2026, Anthropic averaged around 2,500 code changes merged per day; as of September, we merged over 30,000 per day. We don’t expect this rate of growth to slow down anytime soon; the latent demand for merging code is practically infinite, and every bottleneck we remove immediately leads to a further increase in the amount of code we produce.

![](https://assets.claude.com/1e2a750dba61db4a76b72eec5b0cf50b8a7f878c.png)

2026 年 1 月至 9 月，每天合并到我们 monorepo 的变更。

> Changes merged to our monorepo per day, from January to September 2026.

为了支撑这种增长，我们构建了 Scion，一个内部版本控制系统，并在五个月内把我们的 monorepo 从 git 完整迁移过来。同一时期，我们还构建并交付了代码审查界面（称为 Antique）、代码搜索、一套完善的源代码管理 IAM 系统、管理和合入大量已审查代码的新方法，以及更多能力。本文将聚焦我们具体如何构建 Scion。这是一个有意思的案例研究：Claude 写代码的能力，既是我们最初陷入这一局面的原因，*也*是我们能够迅速构建出高质量、可扩展系统来应对它的原因。

> In order to support this growth, we built Scion, an in-house version control system, and fully migrated our monorepo from git in five months. We also built and shipped a code review surface (called Antique), code search, a rich source control IAM system, novel ways of managing and landing large amounts of reviewed code, and more, all in that same time period. In this post, we’ll focus on how we built Scion specifically. It makes for an interesting case study: Claude’s ability to write code was both what put us in this situation in the first place *and* how we were able to quickly build a high-quality, scalable system to deal with it.

### 扩大我们的 monorepo

> Growing our monorepo

在探讨我们构建了什么之前，应当先承认我们的工作负载有多么不同寻常。毫不意外，Anthropic 使用 Claude 写软件的程度远超几乎任何其他公司，因此我们往往最先看到那些按人类规模构建的工具开始吃力的地方。源代码管理只是其中一个例子。虽然我们并不预期许多组织会在非常近的短期内遇到这些问题，但我们怀疑，其他使用 AI 编程工具的人也不会太久就会碰到同样的压力点，这正是我们想分享我们所构建的东西以及所学到的经验的原因。

> Before we explore what we built, we should acknowledge how unusual our workload is. Unsurprisingly, Anthropic uses Claude to write software far more than almost any other company, so we’re often the first to see where tools built for human scale start to strain. Source control is just one example of this. While we don’t expect many organizations to have these problems in the very near term, we suspect it won’t be too long before others who use AI coding tools experience these same pressure points, which is why we wanted to share what we built and what we learned.

Git 是一个去中心化系统：每个克隆都是完整、自包含的仓库，可以在完全离线的情况下计算 diff、读取历史和 blame，并检出任意修订。对绝大多数仓库来说，这是正确的设计，这也是 git 成为标准的重要原因。

> Git is a decentralized system: every clone is a complete, self-contained repository that can compute diffs, read history and blame, and check out any revision while fully offline. For the vast majority of repositories, this is the right design, and it’s a large part of why git became the standard.

随着我们的 monorepo 不断增长，它越来越不符合那一设计空间。仅主分支的历史就接近 100 GB，而一份*压缩后的*工作副本就超过 25 GB。仅 CI 每天就要进行大约 2500 万次代码检出，这还没算开发者环境、Agent 沙箱和研究任务。如果按最直接的方式拉取，每天的 git 流量将超过 600 PB。

> As our monorepo grows, it increasingly doesn’t fit that design space. The history of our main branch alone is almost 100 GB, and a *compressed* working copy is over 25 GB. We perform on the order of 25 million code checkouts per day for CI, before counting developer environments, agent sandboxes, and research jobs. Fetched naively, that would be over 600 PB of git traffic per day.

Git 提供了处理仓库局部切片的工具，例如浅克隆、稀疏检出和 promisor remotes。除此之外，大型 monorepo 还有一些标准变通办法，比如内部 git 镜像，以及保存在 blob 存储中的仓库快照（seeds）。这些我们全都用过——高峰时，我们运行了数百个内部 git 镜像来应对负载。这为我们争取了时间，但随着合并速率上升，它们变得越来越难运维。seeds 在两次刷新之间会越来越落后于 main 的最新位置，而要让依赖历史的操作（如 diff 和 blame）在部分克隆上继续可用，也需要越来越多的小心维护。

> Git offers tools for working with a slice of a repository, such as shallow clones, sparse checkouts, and promisor remotes. Beyond these, there are standard workarounds for large monorepos, like internal git mirrors and repository snapshots (seeds) kept in blob storage. We’ve used all of them—at our peak, we operated several hundred internal git mirrors to deal with the load. This bought us time, but they became harder to operate as our merge rate increased. Seeds fell further from the tip of main between refreshes, and it took more and more care to keep operations that depend on history, like diff and blame, working on partial clones.

![](https://assets.claude.com/ff019752973f6d83d2f6ba3bf56636aced3ea82c.png)

扩展 git 检出规模时的典型部署方式。

> The typical setup for scaling git checkouts.

退一步看，我们注意到，和大多数公司一样，我们把 git 当作带有一份权威副本的中心化系统来用，但我们几乎所有的客户端都是按定义始终在线的 Agent 和任务。那些让 git 非常适合分布式、离线工作的特性，随着仓库增长，正在实质性地削弱我们扩展的能力。于是我们问自己：如果从一开始就考虑到 Agent 始终在线这一事实来设计源代码管理，它会是什么样子？

> Taking a step back, we noticed that, like most companies, we were using git as a centralized system with one authoritative copy, but nearly all of our clients were agents and jobs that are online by definition. The properties that make git excellent for distributed, offline work were actively undermining our ability to scale as the repo grew. So we asked ourselves: if we designed source control with the fact that agents are always online in mind from the start, what would it look like?

### 面向 Agent 规模的源代码管理原则

> Principles for agent-scale source control

随着 Agent 式编程的发展，许多关于软件如何开发的常见假设正在演变。我们在构建 Scion 时接纳了这些变化，这让我们能在若干核心原则上采取与 git 根本不同的做法。面向巨型 monorepo 的源代码管理已有先例，尤其是 Google 的 [Piper](https://en.wikipedia.org/wiki/Piper_%28source_control_system%29) 和 Meta 的 [Sapling](https://sapling-scm.com/)，<sup>2</sup>因此我们能够带着它们来之不易的经验来构建 Scion。我们的原则是：

> With agentic coding, many common assumptions about how software is developed are evolving. We embraced these changes when building Scion, which allowed us to take a fundamentally different approach than git on several core principles. Source control for huge monorepos has prior art, notably Google’s [Piper](https://en.wikipedia.org/wiki/Piper_%28source_control_system%29) and Meta’s [Sapling](https://sapling-scm.com/),<sup>2</sup> so we were able to build Scion with their hard-won lessons in mind. Our principles are:

**客户端始终在线。** Git 假定客户端会离线工作，并且需要仓库的完整副本。由于我们几乎所有的客户端都是 Agent 和任务，我们围绕始终可达的服务器来设计 Scion 的客户端和协议，并让客户端在需要时再拉取数据。

> **Clients are always online.** Git assumes that clients work offline and need a complete copy of the repository. Since nearly all of our clients are agents and jobs, we designed Scion’s client and protocols around a server that is always reachable, and have clients fetch data when they need it.

**客户端与服务器不对称。** 在 git 中，每个客户端都能充当功能完整的服务器。在 Scion 中，服务器回答关于文件历史和 blame 的问题、创建提交、执行合并和变基，等等。客户端维护一个有界的本地对象缓存，把工作副本文件布置到磁盘上，监视文件系统变更，并为用户提供一种顺手的方式与服务器协作。它自己几乎无法做多少计算，但作为交换，它在本地需要的数据要少得多。

> **Client-server asymmetry.** In git, every client is capable of being a full-fledged server. In Scion, the server answers questions about file history and blame, creates commits, performs merges and rebases, and so on. The client maintains a bounded local object cache, lays out the working copy files on disk, monitors for filesystem changes, and gives users an ergonomic way to work with the server. It can compute very little on its own but, in exchange, it requires much less data locally.

**一套全面的源代码管理服务可以支撑许多新颖的应用。** 使用 git 时，需要向仓库提问的 CI 任务或工具——例如某一行最后是谁改的，或两个提交之间有何关系——必须维护一份本地仓库副本，或者指望厂商特定的 API 能给出答案。使用 Scion 时，客户端所用的全部源代码管理查询也都通过 API 暴露，因此在许多情况下，任务完全不需要本地仓库。许多内部工具，例如我们的自动化 bisect 和 revert 流水线，如果没有这种廉价、可编程的源代码管理访问方式，在规模上就无法实际运转。

> **A comprehensive source control service can power many novel applications.** With git, a CI job or tool that needs to ask a question about the repository, such as who last changed a line or how two commits are related, has to maintain a local copy of the repo or hope that vendor-specific APIs provide the answer. With Scion, all of the source control queries the client uses are also exposed via API, so in many cases jobs don’t need a local repository at all. Many internal tools, such as our automated bisect and revert pipelines, wouldn’t be practical at scale without this cheap, programmatic access to source control.

**一切都必须能水平扩展。** 高峰时，我们运行了数百个 git 镜像，这显著挤占了容量；一旦仓库超出镜像的磁盘或内存限制，就再也无法扩展。在 Scion 中，仓库数据是分布式的，每个组件都可以独立扩展；任何地方都不存在仓库的完整物化副本，服务器上也不例外。没有相当于 packfiles（git 把对象压缩打包的形式）的东西，因此不需要做仓库维护。

> **Everything must be horizontally scalable.** At our peak, we ran several hundred git mirrors, which significantly strained capacity and no longer scaled once the repo outgrew the mirrors’ disks or memory limits. In Scion, the repository’s data is distributed, and every component is independently scalable; there is no fully materialized copy of the repo anywhere, even on the server. There is no equivalent of packfiles (git’s compressed bundles of objects), so no repository maintenance is needed.

**提交必须廉价、增量且无锁。** 在 git 中，你在本地提交，然后推送以分享工作。在 Scion 中，每一次提交、变基或合并都发生在服务器上，因此没有什么需要推送，但这些操作中的每一个都需要很快。创建一次提交并更新其下游数据结构的成本，必须随变更规模而扩展，而不能随仓库整体规模扩展，否则服务器跟不上。Scion 中的开发生命周期不鼓励使用 refs（指向提交的指针，例如分支和标签），主 ref 或发布分支除外，因为那种每台服务器都必须达成一致的*全局*状态，是一个日益逼近的扩展问题。

> **Commits must be cheap, incremental, and lock-free.** In git, you commit locally and then push to share your work. In Scion, every commit, rebase, or merge happens on the server, so there’s nothing to push, but each of those operations needs to be fast. The cost of creating a commit and updating its downstream data structures has to scale with the size of the change, not the overall size of the repo, or the server can’t keep up. The development lifecycle in Scion discourages refs (pointers to commits, such as branches and tags), except for the main ref or release branches, because *global* state that every server has to agree on is a looming scaling problem.

**工作副本是可选的，并且在设计上就是稀疏的。** 因为我们的 monorepo 如此之大，也因为我们每天为 CI 检出代码数千万次，我们希望尽可能避免检出。使用 Scion 时，例如需要某个提交与其合并基之间 diff 的 CI 任务，可以向服务器询问。写入也一样：许多写入负载同样可以跳过检出，完全通过 API 运作。Scion 的协议以稀疏检出为中心——稀疏检出只包含客户端请求的目录——以及按需物化文件的虚拟化检出，因此当任务确实需要磁盘上的文件时，客户端只为它实际读取的内容付出代价。

> **The working copy is optional, and sparse by design.** Because our monorepo is so large, and because we check out code tens of millions of times a day for CI, we wanted to avoid checkouts whenever we could. With Scion, a CI job that needs the diff between a commit and its merge base, for example, can ask the server for it. The same goes for writes: many write workloads can also skip the checkout and function entirely via API. Scion’s protocol is centered around sparse checkouts, which only contain the directories the client asks for, and virtualized checkouts, which materialize files on demand, so when a job does need files on disk, the client only pays for what it actually reads.

### Scion 如何工作

> How Scion works

理解这些原则在构建 Scion 时如何在实践中汇合，会很有帮助。这些洞见也可以应用于其他源代码管理系统，或者更广义地，应用于软件开发生命周期的其他阶段。

> It’s helpful to understand how these principles came together in practice when building Scion. These insights can apply to other source control systems or, more broadly, to other stages of the software development lifecycle.

#### 数据结构

> Data structures

在 Scion 中，工作单元是「变更集」（changeset），即预写日志中的一条记录。变更集存储了你对 git 中一次提交所预期的大部分内容。但 git 提交存储的是指向 tree 的指针，而变更集存储的是相对于其第一父提交发生变化的文件列表，<sup>1</sup>以及指向 blob 存储中压缩文件内容的内容寻址指针。变更集在服务器端创建，并立即在各处可用。

> In Scion, the unit of work is a “changeset,” an entry in a write-ahead log. A changeset stores most of what you’d expect from a commit in git. But where a git commit stores a pointer to the tree, a changeset stores a list of the files that changed relative to its first parent,<sup>1</sup> along with content-addressed pointers to the compressed file contents in blob storage. Changesets are created server-side and are available everywhere, instantly.

![](https://assets.claude.com/71c83868210b4b571abb068ea4cd76de749566b1.png)

Scion 中变更集的形态。

> The shape of a changeset in Scion.

这种结构让我们能以非常高的吞吐量接受变更集，因为没有需要接收的 packfiles，没有加锁或跨服务器协调，也没有需要挪动的 refs。Scion 在技术上确实支持 refs，但由于创建和拉取提交都不涉及它们，移动一个 ref 只是对单行 Spanner 记录做一次比较并交换，并且与创建变更集分开进行。

> This structure lets us accept changesets with very high throughput because there are no packfiles to accept, no locking or cross-server coordination, and no refs to move around. Scion does technically support refs, but since neither creating nor fetching commits involves them, moving one is a compare-and-swap on a single Spanner row that happens separately from creating changesets.

变更集只记录发生了什么变化，因此单凭它自己，无法快速回答诸如某一行最后是谁编辑的、或哪些提交影响了某个文件这类问题。为了回答这些问题，Scion 从变更集构建额外的数据结构，包括用于文件 blame 和路径历史的专用结构，以及用于提交图的跳表。我们把所有并非直接属于变更集的内容称为「派生数据」，并且全部通过一种通用机制来计算。每一种派生数据都以递归方式定义，因此某个变更集上的取值，是由该变更集各父提交上的取值计算得出的。

> A changeset records only what’s changed, so on its own, it can’t quickly answer questions like who last edited a line or which commits affected a file. To answer those, Scion builds additional data structures from the changesets, including dedicated structures for file blame and path history and skip lists for the commit graph. We call everything that isn’t directly part of the changeset “derived data,” and we compute it all through one generic mechanism. Each type of derived data is defined recursively, so its value for a changeset is computed from its values for that changeset’s parents.

这种机制有三个好处。第一，当一种新的数据结构能让某项操作更快时，我们可以轻松加入一种新的派生数据。第二，对每一种类型，我们可以选择立即计算还是推迟这项工作，从而避免物化我们并不需要的数据。第三，因为客户端永远看不到这些数据结构的内部细节，我们可以在不改动客户端的情况下优化它们。随着系统成长，我们已经多次加入新的派生数据类型，例如用于做复制检测或基于路径的文件搜索的新索引。

> This mechanism has three benefits. First, we can easily add a new type of derived data when a new data structure would make some operation faster. Second, for each type, we can choose whether to compute it eagerly or defer the work, so we avoid materializing data we don’t need. And third, because the client never sees the internals of these data structures, we can optimize them without changing the client. We’ve added new types of derived data many times as the system has grown, such as new indices for performing copy detection or path-based file search.

#### 扩展 Scion

> Scaling Scion

一小批 Scion 服务器为客户端所需的任何操作提供源代码管理 API，例如获取变更集、计算 diff、查找合并基以及拉取 blobs。所有源代码管理数据都是内容寻址的，因此一段数据一旦存储就永不改变，任何服务器都可以缓存它而无需向其他服务器核对。因此，这些服务器可以水平扩展，并且几乎不需要协调。它们本质上是大型缓存，还可以即时计算派生数据，并把结果写回 Spanner。

> A small fleet of Scion servers provides source control APIs for any operation a client needs, such as getting changesets, computing diffs, finding merge bases, and fetching blobs. All source control data is content-addressed, so a piece of data never changes once it’s stored, and any server can cache it without checking with the others. As a result, the servers are horizontally scalable and require little coordination. They are essentially large caches that can also compute derived data on the fly and write the results back to Spanner.

Scion 的众多使用方不再需要各自维护本地仓库。对于需要向源代码管理提问的 CI 任务或工具，尤其是关于提交祖先关系和 blame 的问题，拉取并维护仓库曾经是一项沉重的维护负担。迁移早期，在我们还没有自己的客户端、仓库格式或协议之前，Scion 只回答这些「元数据」查询。拉取文件内容和物化工作副本是数据密集得多的操作，它们需要自己的设计。

> Scion’s many consumers no longer need to maintain local repositories of their own. Fetching and maintaining the repository used to be a significant maintenance burden for CI jobs or tools that needed to ask source control questions, particularly about commit ancestry and blame. Early in the migration, before we had our own client, repo format, or protocols, Scion only answered these “metadata” queries. Fetching file contents and materializing working copies are far more data-intensive operations, and they needed a design of their own.

Scion 的 scn 客户端在若干重要方面偏离了 git 的拉取协议，因此它适合一种高度可扩展、所需 CPU 显著少于 git 服务器的架构。Scion 的协商不会告诉服务器客户端已经有什么；相反，它只针对客户端想要的 trees 和 blobs 运作。从根 tree 出发，客户端检查本地存储中缺失的 trees 并递归请求它们，然后对 blobs 重复这一过程。每一次请求都针对一个永不改变的特定对象，因此任何缓存都可以应答，这种架构非常接近传统的分层缓存。这一过程也高效且可恢复，因为不存在单一的、数 GB 的 packfile 响应。稀疏检出乃至虚拟化检出都不需要特殊支持，因为客户端只是不去请求它不想要的 trees。

> Scion’s scn client deviates from git’s fetch protocols in several important ways and, as a result, lends itself to a highly scalable architecture that requires significantly less CPU than git servers. Scion’s negotiation doesn’t tell the server what the client already has; instead, it operates exclusively on trees and blobs the client wants. Starting from a root tree, the client checks its local store for missing trees and requests them recursively, then repeats the process for blobs. Every request is for a specific object that never changes, so any cache can answer it, and the architecture closely resembles traditional tiered caches. The process is also efficient and resumable, because there is no single multi-gigabyte packfile response. Sparse and even virtualized checkouts don’t need special support, because the client simply doesn’t ask for trees it doesn’t want.

在机群中，客户端通过套接字与一个守护进程 scion-daemon 通信，该守护进程为整个节点存储对象。我们大多数节点都需要访问 monorepo，同一节点上的任务会复用大部分相同的对象。每个守护进程从定期刷新的快照起步，然后只与其所在区域中称为 scion-cache 的 tree 和 blob 缓存服务器通信。这些缓存服务器直接从内存中、以守护进程将要消费的磁盘格式流式传输对象，因此它们不必花时间计算客户端缺失的对象，也不必做增量压缩。当缓存缺少某个对象时，它会询问权威的 scion-servers，后者按需从 Spanner 或云存储读取。

> In the fleet, the client talks over a socket to a daemon, scion-daemon, that stores objects for the whole node. Most of our nodes need access to the monorepo, and jobs on the same node reuse most of the same objects. Each daemon starts from a periodically refreshed snapshot, then talks only to the tree and blob cache servers in its region, called scion-cache. These cache servers stream objects directly from memory, in the disk format that the daemon will consume, so they don’t need to spend time computing the client’s missing objects or performing delta compression. When a cache is missing an object, it asks the authoritative scion-servers, which read from Spanner or cloud storage as needed.

scion-daemon、scion-cache 和 scion-server 都对这一协议的相同 RPC 作出响应，因此客户端不需要知道缓存拓扑。理论上任何一层都可以与任何其他层通信，但我们严格强制分层，以隔离故障域。我们希望避免这样一种情况：某个区域的 scion-cache 发生故障，压垮上游的 scion-servers，并拖垮整个系统。

> The scion-daemon, scion-cache, and scion-server all respond to identical RPCs for this protocol, so the client doesn’t need to know the cache topology. Any tier could theoretically talk to any other, but we strictly enforce the tiering to isolate failure domains. We want to avoid a situation where a failure in a regional scion-cache overwhelms the upstream scion-servers and brings down the entire system.

![](https://assets.claude.com/cba1eaaa67385fd00f210badaacd147de480120b.png)

Scion 的检出架构。

> Scion’s checkout architecture.

该系统的每一层都维持超过 99% 的缓存命中率，并且不需要长期存活的状态，因此如有需要很容易扩容。就 CPU 和内存需求而言，我们的 Scion 基础设施占用现在比先前的 git 镜像基础设施小 200x。CI 和研究任务检出代码的速度快了两个数量级（以秒计，而不是以分钟计），这在整个机群中释放出相当可观的容量；仅 CI 就实现了 25% 的 CPU 容量收益。客户端和缓存都不需要做仓库维护，这简化了我们任务的生命周期管理。

> Each tier of this system maintains a cache hit rate of over 99% and does not require long-lived state, so it’s easy to scale up if needed. Our Scion infrastructure footprint is now 200x smaller than our previous git mirroring infrastructure in terms of CPU and memory requirements. CI and research jobs check out code two orders of magnitude faster (in seconds rather than minutes), which frees up a sizable amount of capacity across the fleet; CI alone realized a 25% CPU capacity win. Neither clients nor caches need to perform repository maintenance, which simplifies the lifecycle management of our jobs.

### 构建 Scion 的过程中我们学到了什么

> What we learned building Scion

我们开始构建 Scion 的时间，大致与 [Claude Mythos Preview](https://www.anthropic.com/claude/mythos) 和 [Claude Tag](https://www.anthropic.com/news/introducing-claude-tag) 在内部可用的时间相同。这两次发布同时放大了对 Scion 的需求，并切实加快了我们能够构建它的速度。

> We started building Scion around the same time as [Claude Mythos Preview](https://www.anthropic.com/claude/mythos) and [Claude Tag](https://www.anthropic.com/news/introducing-claude-tag) became available internally. Both of these releases simultaneously amplified the need for Scion and meaningfully accelerated how quickly we could build it.

这里有一个特别醒目的例子。今年早些时候，我们大体上手写了 git 到 Scion 摄取流水线的第一版，作为原型。我们以为它已经不错——直到我们拿到 Claude Mythos Preview 的一份早期内部快照。我们让它重写整套东西，在没有进一步指令的情况下，它产出了一个内存消耗少 20x、速度快 4x 的版本，同时保留了围绕摄取顺序和数据结构的全部隐含不变量。

> Here’s a particularly striking example. Earlier in the year, we had largely handwritten the first version of the git-to-Scion ingestion pipeline as a prototype. We thought it was good—until we got our hands on an early internal snapshot of Claude Mythos Preview. We asked it to rewrite the whole thing, and with no further instructions, it produced a version that consumed 20x less memory and was 4x faster, while preserving all of the implicit invariants around ingestion ordering and data structures.

![](https://assets.claude.com/dd91296719203f38229824bb9bc9e9a61c76ed67.png)

2026 年 1 月至 9 月，每周合并到 Scion 和 Antique 代码库的变更。

> Merged changes to the Scion and Antique codebases per week, from January to September 2026.

我们在构建和运维 Scion 过程中学到的东西，为构建 Agent 规模的软件可能是什么样子，提供了一些有意思的经验。

> What we learned building and operating Scion offers some interesting lessons for what building agent-scale software could look like.

**小团队快速开发会变得更常见。** 一个七人团队同时构建了 Scion *和* Antique（我们的代码审查工具，我们完全可以再写一整篇博客来介绍它），更不用说另外六个左右的相关系统，并在五个月内全面迁移到这些系统上。我们做这些的同时，每天合并的代码量增加了 10x。过去，开发和部署这样一个源代码管理系统，往往需要一家公司用更多工程师、花上数年做迭代迁移。我们认为，这种快速、灵活的迁移在未来会变得更常见。

> **Rapid development with a small team will become more common.** A team of seven people built both Scion *and* Antique (our code review tool, which we could easily write a whole other blog post about), not to mention half a dozen related systems, and fully migrated to them in five months. We did all this while the volume of code merged per day increased by 10x. In the past, developing and deploying a source control system like this would have taken a company years of iterative migration, with many more engineers. We think this sort of fast, nimble migration will become more common in the future.

**工程师的价值并未降低，但他们的工作正在改变。** 所有参与这一系统的工程师，现在都会认为 Claude 在*写*代码方面比他们更强。但我们的工程师仍然提供了对高层跨系统组件以及设计层权衡的宝贵理解，围绕我们想解决的问题和我们知道必须达到的规模，做出有依据的选择。我们经常发现，工程师的角色是对 Claude 说「不」。Agent 有时会违反核心系统约束，去满足一种一开始就不该被允许的模式。这在我们的迁移中尤其常见。例如，有多个系统试图通过线性读取提交日志来蛮力查找某次变更何时合并到 main，而不是去询问我们的代码审查工具。Anthropic 也大量使用对抗性审查；虽然这在许多方面极其有效，但它也可能目光短浅，因此熟练的工程师需要引导 Claude，避免因假想的担忧而对系统某些部分过度设计。例如，有一次这样的审查对信任另一个内部服务过于防御，结果导致 Claude 加入了过多的校验和复杂度。我们的团队成员仍然会审查该系统的每一项变更请求，但他们现在审视的是变更的*意图*，而不是阅读每一行代码。

> **Engineers are no less valuable, but their work is changing.** All of the engineers who worked on this system would now rate Claude as better at *writing* code than them. But our engineers still supplied the invaluable understanding of the high-level inter-system components and the design-level tradeoffs, making informed choices around the problems we wanted to solve and the scale we knew we needed to achieve. Very often, we found that the role of the engineers was to tell Claude “no.” Agents will sometimes violate core system constraints to satisfy a pattern that should never have been allowed in the first place. This was particularly common in our migration. For example, there were multiple systems that tried to brute force looking up when a change merged to main by linearly reading the commit log instead of asking our code review tool. Anthropic also makes extensive use of adversarial review, and, while this is incredibly effective in many ways, it can also be myopic, so skilled engineers needed to steer Claude away from over-engineering parts of the system in response to hypothetical concerns. For example, one such review was overly defensive about trusting another internal service, which resulted in Claude adding excessive validation and complexity. Our team members still review every change request for the system, but they now examine the *intent* of the change as opposed to reading every line of code.

**我们得以大幅提升优化与质量。** 凭借 Claude 能以远快于我们自己的速度写出巨量代码，Scion 是我们共事过的测试最充分、防护最完善的代码库之一。即便时间线很紧，我们仍能为我们遇到过的每一种非平凡的基础设施与源代码管理交互构建封闭式模拟，以及模糊测试和精细的速率限制。Claude 还随手发现了重大优化——例如，针对漏掉了我们某个索引的祖先查询所做的算法优化——这原本需要专家花上数天或数周做分析和调优……然后第二天又把这一切再做一遍。

> **We were able to substantially improve optimization and quality.** By virtue of Claude’s ability to write immense amounts of code much faster than we could ourselves, Scion is among the most well-tested and well-defended codebases we have ever worked on. Even on our tight timeline, we were able to build hermetic simulations of every non-trivial infrastructure and source control interaction we’ve ever encountered, as well as fuzzing and sophisticated rate limiting. Claude also casually found significant optimizations—for example, an algorithmic optimization to ancestry queries that missed one of our indexes—that would have taken an expert days or weeks of analysis and tuning… and then did it all again the next day.

![](https://assets.claude.com/c706fa6efb4b9e5cd2566cb080acbfce7218042d.png)

在原生 Scion 仓库上观察到的性能提升。

> Observed performance improvements on native Scion repos.

**我们为 monorepo 安全的新形态打下了基础。** 在巨大的 monorepo 中管理安全、安保与合规，和管理规模与体量同样重要。我们从一开始构建 Scion 时就把这些考虑在内。它支持对仓库做细致的访问控制，也支持把权限应用到单个目录，从而在不失去 monorepo 好处的前提下保护最敏感的代码。此外，我们构建的代码审查工具能够表达关于批准的复杂语义约束，这让我们能够区分诸如仅改注释这类简单变更与敏感的逻辑变更，从而使人工审查者可以把精力集中在最有影响的变更上。

> **We laid the groundwork for new forms of monorepo security.** Managing safety, security, and compliance in a massive monorepo is as important as managing the size and scale. We built Scion with these in mind from the start. It supports rich access control on repositories, as well as the ability to apply permissions to individual directories in order to protect the most sensitive code without losing the benefits of a monorepo. Furthermore, the code review tooling we built can express complex semantic constraints on approvals, which lets us differentiate simple things like comment-only changes from sensitive logical changes, so that human reviewers can focus on the most consequential changes.

**一种新水平的运维卓越成为可能。** 我们的团队大量使用 Claude Tag，这帮助我们监控系统的每个组件。例如，我们创建了一些 Slack 频道，让 Claude 执着地关注单个组件的健康状况。我们把这些 Claude 称为「超级粉丝」。我们有 scion-daemon 超级粉丝、scion-cache 超级粉丝、Antique 合并队列超级粉丝，等等。它们可以访问我们的遥测和日志，表现得像一位经验丰富、除了刷新图表并寻找任何异常之外别无他事的工程师。我们也有覆盖所有系统的传统告警，但我们的超级粉丝能够发现细微而新颖的问题，相比之下这些告警显得只有一个维度。

> **A new level of operational excellence is possible.** Our team uses Claude Tag heavily, which has helped us monitor each component of the system. For example, we created Slack channels where we tasked Claude with being obsessively focused on the health of a single component. We call these Claudes “superfans.” We have a scion-daemon superfan, a scion-cache superfan, an Antique merge queue superfan, and so on. They have access to our telemetry and logs, and act like an experienced engineer who has nothing better to do than to refresh charts and look for anything strange. We also have traditional alerts for all of our systems, but our superfans can detect subtle and novel issues that make these alerts seem one-dimensional by comparison.

**我们正在彻底重新思考既有前提。** 这个项目促使我们非常认真地审视其他按人类规模设计的工作流。例如，一套正规的合并队列，在 Agent 规模下并没有太大意义。当测试还在运行时，就可能有数百甚至数千次变更被合并，CI 究竟还意味着什么？我们一直无法有效复现业界标准的、在合并队列上施加全局仓库锁的做法，因此我们转而投入合并后与部署前的自动化测试。这确实意味着并发变更可能冲突，但 Claude 修好这些冲突的速度，通常比人类识别出它们还要快。

> **We’re completely rethinking our priors.** This project prompted us to take a very hard look at other workflows designed for human scale. A proper merge queue, for example, doesn’t make much sense at agent scale. What does CI even mean when hundreds or even thousands of changes can merge while tests are running? We haven’t been able to effectively replicate the industry standard of a global repository lock on the merge queue, so instead, we’ve invested in post-merge and pre-deploy automated testing. This does mean that concurrent changes can conflict, but Claude can typically fix these conflicts faster than humans can even identify them.

### 为更广泛的生态做贡献

> Contributing to the wider ecosystem

我们认为，Scion 只是应对日益强大的 AI Agent 所提出的扩展问题的答案的一部分。我们分享这些细节，是作为团队如何应对类似挑战的一个例子，尽管我们并不预期我们的方案或我们的考量适合每一种情况。

> We see Scion as just one part of the answer to the scaling concerns that increasingly capable AI agents have raised. We’re sharing these details as an example of how teams can tackle similar challenges, though we don’t expect our solution, or our considerations, to suit every case.

Scion 绝不是 git 在通用场景下的合适替代品。我们在这里概述的概念，真正只对极其庞大的 monorepo 才说得通——要么有数万名工程师，要么有成群的 Agent 在大量写代码。此外，Anthropic 的独特之处在于，我们为内部使用消耗 Token 的能力，远远超过任何其他企业在现实中会愿意花费的程度。我们这样做，既是为了满足自身的软件开发需求，也是为了检验 Claude 的能力。

> Scion is by no means a suitable replacement for git for general use. The concepts we’ve outlined here really only make sense for truly enormous monorepos, with either tens of thousands of engineers or swarms of agents prolifically writing code. Plus, Anthropic is unique in that our ability to spend tokens for internal use far exceeds what any other business would realistically want to spend. We do this both to address our own software development needs, and to test Claude’s capabilities.

从实际角度看，很难把 Scion 以一种对其他组织普遍有用的形式提供出来。它与 git 差异显著，这意味着公司需要迁移开发生命周期的每一个环节，并且它需要自己的代码审查、代码搜索和 CI。这些组件的内部版本高度定制，因此其他组织很难采用；我们也担心，试图构建一个想取悦所有人的公开版本，实际上并不会很有用。

> Practically speaking, it’s difficult to offer Scion in a form that would be broadly useful to other organizations. It diverges significantly from git, meaning companies would need to migrate every piece of the development lifecycle, and it requires its own code review, code search, and CI. Our internal versions of these components are highly bespoke, so they would be difficult for other organizations to adopt, and we worry that attempting to build a public version that tries to please everyone wouldn’t actually be very useful.

不过，我们预期这类问题会在未来六到 12 个月内变得更常见；而让每一家使用 git 的公司独自面对类似挑战，会是对工程资源的低效使用。有鉴于此，我们认为我们能做的最有影响力的事，是分享我们的思考，以便其他开发者可以把 Scion 中最成功的一些部分应用到 git 上，而不偏离整体模型。git 服务器不必与 git 客户端以同样的方式工作；已经存在能带来显著扩展改进的新型服务器架构。Git 平台可以像 Scion 那样提供全面的服务器端 RPC，甚至或许可以在各代码托管平台之间以标准化方式提供，让 git 客户端学会与之对话。协商协议也不必完全像今天这样，git 中各种稀疏和浅层特性也可以被做得能够良好组合。

> However, we anticipate that this class of problems will become more commonplace over the next six to 12 months, and it would be an inefficient use of engineering resources for every company using git to face similar challenges alone. Given that, we think the most impactful thing we can do is to share our thinking, so that other developers can apply some of the most successful parts of Scion to git without departing from the overall model. A git server doesn’t have to work the same way as a git client does; novel server architectures exist that provide significant scaling improvements. Git platforms can provide comprehensive server-side RPCs like Scion, perhaps even in a standardized way across forges that the git client can learn to talk to. The negotiation protocol doesn’t have to look exactly like it does today, either, and the various sparse and shallow features in git can be made to compose well.

最后，我们想承认，git 社区已经花了近二十年，为数百万开发者扩展这一平台。我们的贡献要窄得多：分享我们对 Agent 式软件开发如何与这些系统相互作用的早期观察，以便我们能与 GitHub、GitLab 以及开源社区合作，支持开发者不断变化的需求。随着软件开发生命周期与 AI 的指数级增长相交，我们都在共同面对这件事。

> Lastly, we want to acknowledge that the git community has spent nearly two decades scaling the platform for millions of developers. Our contribution is far narrower: sharing our early view into how agentic software development interacts with these systems, so that we can partner with GitHub, GitLab, and the OSS community to support the changing needs of developers. We’re all in it together as the software development lifecycle intersects with the AI exponential.

## 致谢

> Acknowledgments

本文由 Nick G. 与源代码管理团队撰写：S.G.、R.K.、Dan C.、Garrett H.、Ben L.、Colin M.、Joe P.。感谢 Vilas J. 和 Sergiu D. 在这一雄心勃勃的旅程中对源代码管理团队的支持，以及 Amir O. 对 Antique 的早期贡献。

> Written by Nick G. and the source control team: S.G., R.K., Dan C., Garrett H., Ben L., Colin M., Joe P. We’re grateful to Vilas J. and Sergiu D. for supporting the source control team on this ambitious journey and Amir O. for early contributions to Antique.

## 脚注

> Footnotes

<sup>1</sup>相对于合并的第一父提交来存储变更文件，是一种风格上的选择；实践中我们发现，在 monorepo 的基于主干的开发中，人们只关心主线上提交的历史或 blame。

> <sup>1</sup>Storing changed files relative to the first parent of a merge is a stylistic choice; in practice, we’ve found that people only care about history or blame for commits on the main line in trunk-based development in a monorepo.

<sup>2</sup>具体来说，是 Sapling 的服务器组件 [Mononoke](https://github.com/facebook/sapling/blob/main/eden/mononoke/README.md)。它率先采用了我们在 Scion 中使用的许多技术，尤其是 [Bonsai](https://github.com/facebook/sapling/blob/79071c2a3ea20c36ed71332608535e5801101bba/eden/mononoke/mononoke_types/serialization/bonsai.thrift#L50) 数据模型。

> <sup>2</sup>Specifically, the server component of Sapling, [Mononoke](https://github.com/facebook/sapling/blob/main/eden/mononoke/README.md). It pioneered many of the techniques we use in Scion, in particular the [Bonsai](https://github.com/facebook/sapling/blob/79071c2a3ea20c36ed71332608535e5801101bba/eden/mononoke/mononoke_types/serialization/bonsai.thrift#L50) data model.
