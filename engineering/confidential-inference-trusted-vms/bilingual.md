# 通过可信虚拟机实现机密推理

> Confidential Inference via Trusted Virtual Machines

Anthropic Engineering · 2025-06-18 · [英文原文](https://www.anthropic.com/research/confidential-inference-trusted-vms) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

每天，数百万用户把敏感信息[托付给](https://trust.anthropic.com/) Claude——从专有代码到机密商业策略。在 Anthropic，我们正在研究和构建新技术，以确保用户的信任是有根据的——事实上，是要确保他们的信任得到密码学保证。

> Every day, millions of users [entrust](https://trust.anthropic.com/) Claude with sensitive information—from proprietary code to confidential business strategies. At Anthropic, we’re researching and building new technology to ensure that our users’ trust is warranted—and in fact, to ensure that their trust is cryptographically guaranteed.

我们所说的“密码学保证”是什么意思？在与 [Pattern Labs](https://www.patternlabs.co/) 合作发布的一份[新报告](https://assets.anthropic.com/m/c52125297b85a42/original/Confidential_Inference_Paper.pdf)中，我们描述了机密推理（Confidential Inference）的机制。机密推理是一套工具，可用于处理加密数据，并证明这类数据只能在能够证明自身可信的服务器内被读取。采用这些工具主要有两个原因：

> What do we mean by “cryptographically guaranteed”? In a [new report](https://assets.anthropic.com/m/c52125297b85a42/original/Confidential_Inference_Paper.pdf) published in collaboration with [Pattern Labs](https://www.patternlabs.co/), we describe the mechanics of Confidential Inference. Confidential Inference is a set of tools we can use to process encrypted data and to show that such data is only readable within servers that can prove themselves trustworthy. There are two main reasons to adopt these tools:

- 模型权重安全：我们可以把机密推理作为更广泛工作的一个组成部分，用以保护 Claude 等前沿模型，抵御能力日益增强的威胁行为者，例如 RAND 近期关于[保护 AI 模型权重](https://www.rand.org/pubs/research_reports/RRA2849-1.html)的报告中所描述的那些行为者；<br>Model Weight Security: We can use Confidential Inference as one component of our broader effort to secure frontier models like Claude against increasingly capable threat actors, such as those described in the recent report from RAND on [Securing AI Model Weights](https://www.rand.org/pubs/research_reports/RRA2849-1.html);

- 用户安全：我们可以用机密推理来证明敏感用户数据得到保密。<br>User Security: We can use Confidential Inference to prove that sensitive user data is kept private.

我们分享这篇文章以及配套的[报告](https://assets.anthropic.com/m/c52125297b85a42/original/Confidential_Inference_Paper.pdf)，是为了说明什么是机密推理，以及它可能为用户带来哪些好处。我们也想分享我们对相关系统安全性的思考。这只是对我们研究的一个概览，用来开启讨论；这项工作仍处于早期，现在还为时过早，无法预测它将如何演变为我们未来可能提供的具体设计或功能。

> We're sharing this post, and the accompanying [report](https://assets.anthropic.com/m/c52125297b85a42/original/Confidential_Inference_Paper.pdf), to explain what Confidential Inference is and the benefits it could offer our users. We also want to share how we're thinking about the security of the systems involved. This is just a sketch of our research to start a conversation; we’re still early in this work and it is too soon to forecast how it will evolve into specific designs or features we might offer in the future.

以下各节提供机密推理实现的一些技术细节。关键结论是：我们正在构建的系统，旨在帮助确保你的敏感数据在各处都保持加密，唯独在需要被处理的那一刻除外——即便那时，也只在一个高度受限、可验证的环境中处理。

> The following sections provide some of the technical details for the implementation of Confidential Inference. The key takeaway is that we're building systems designed to help ensure your sensitive data remains encrypted everywhere except for the exact moment it needs to be processed—and even then, only within a highly restricted, verifiable environment.

## 推理服务

> Inference service

机密推理背后的指导原则是：敏感数据应保持加密，仅在被处理的那一点除外。为落实这一点，我们采用机密计算的既有方法。这意味着我们构建一条信任链，用以证明我们软件的安全性，然后用该证明来强制规定究竟哪些软件被允许使用加密密钥。

> The guiding principle behind Confidential Inference is that sensitive data should remain encrypted except at the point where it's processed. To enforce this, we use the established methods of confidential computing. This means we build a chain of trust that attests to the security of our software, and then use that attestation to enforce rules about exactly which software is allowed to use the encryption keys.

对于用户数据，有两个节点我们需要处理敏感的明文（也就是未经加密、也未以任何方式遮蔽的文本）：

> For user data, there are two points where we need to operate on the sensitive cleartext (that is, on text that isn’t encrypted or otherwise obscured in any way):

- API 服务器。该服务器处理 Prompt，将其转换为 Token，并执行 Claude API 请求背后的大部分逻辑；<br>The API Server. This server handles a prompt, transforms it into tokens, and operates most of the logic behind a Claude API request;

- 推理服务器。该服务器在硬件加速器上运行 Claude 的“大脑”，根据 Prompt 生成补全 Token。<br>The Inference Server. This server runs the “brains” of Claude on hardware accelerators to generate completion tokens from the prompt.

对于模型权重，只有推理服务器会接收敏感数据。

> For model weights, only the Inference Server receives sensitive data.

本文将聚焦推理服务器——API 服务器的安全性同样重要，但超出了我们试图描述的范围。由于并非所有加速器都已完全支持机密计算，我们正在探索一种推理服务器实现：它建立在一个小型、安全的“模型加载与调用器”之上，该程序可在可信环境中运行。这个加载器程序执行几项简单任务：

> We'll focus on the Inference Server for this post—the security of the API Server is equally important, but beyond the scope of what we're trying to describe. Because not all accelerators fully support confidential computing yet, we’re exploring an Inference Server implemented on top of a small, secure "model loader and invoker", which can run within a trusted environment. This loader program performs a few simple jobs:

- 接收加密数据，将其解密，并发送给加速器；<br>Accept encrypted data, decrypt it, and send to the accelerator;

- 对加速器发起调用，并将加密结果返回给调用方。<br>Invoke calls against the accelerator, and return the encrypted results to the caller.

只有“可信”加载器能够访问解密后的数据。系统的其余部分是“不可信”的，但可以向加载器发送请求。

> Only the "trusted" loader is able to access decrypted data. The rest of the system is "untrusted", but can send requests to the loader.

我们正在基于这一设计，为我们自己的实现构建系统。在这一实现中，推理服务器的大部分运行在“不可信”一侧——那里可能频繁变更，但变更无法影响整个系统的安全性。我们有一个小型可信加载器，运行在由虚拟机监控器隔离的独立虚拟机上。加载器向推理服务器呈现为一个“虚拟加速器”，不依赖模型架构细节。这个“虚拟加速器”只接受由我们的安全持续集成服务器签名的程序，从而确保所运行的任何代码都已经过多位工程师审查。

> We're working on a system based on this design for our own implementation. For this implementation, the majority of our Inference Server runs on the "untrusted" side—where it might change frequently, but where changes cannot affect the security of the system as a whole. We have a small trusted loader, running on a separate virtual machine isolated by the hypervisor. The loader presents itself to the Inference Server as a "virtual accelerator", agnostic to model architecture details. This "virtual accelerator" only accepts programs that have been signed by our secure continuous integration server, which ensures that any code that's run has been reviewed by multiple engineers.

最终结果是确保：只要加载器被正确运行，我们的保密性要求就能得到满足，*无论系统其余部分做什么*。因此，确认加载器被正确运行至关重要。

> The end result is to ensure that, should the loader be run correctly, our confidentiality requirements are met *no matter what the rest of the system does*. It’s therefore critical to establish that the loader is run correctly.

## 可信环境

> Trusted environment

报告描述了加载器在具备一组特定特性的机密计算环境中运行：

> The report describes the loader running in a confidential computing environment with a specific set of features:

1. 加密内存，由硬件与其他工作负载隔离；<br>Encrypted memory, isolated by hardware from other workloads;

2. 禁用调试功能；<br>Disabled debugging features;

3. 正在运行正确代码的密码学证明。<br>Cryptographic proof that the correct code is being run.

（1）可防范某些形式的物理攻击以及恶意虚拟机监控器，但与加速器共享加密主机内存所需的特性目前尚未成熟。我们会继续努力填补这一缺口，但在此期间，我们将依赖算力提供商在物理数据中心和虚拟机监控器软件中维护安全。

> (1) Protects against some forms of physical attack and against a malicious hypervisor, but the features required to share encrypted host memory with an accelerator aren't well established as of yet. We'll continue to work on closing this gap, but in the meantime we'll rely on our compute providers to maintain security at the physical datacenter and in hypervisor software.

（2）和（3）可通过广泛支持的机密计算实践实现，并以可信平台模块（TPM）作为信任根。TPM 会度量启动过程的每个阶段，并报告一个代表最终结果的哈希。该哈希构成一项证明：加载器服务器按我们预期的方式被隔离，正在运行我们已签名并审查过的代码，并且已配置为禁用相关调试功能。密钥服务器可以核验这一证明，并且仅在接收方已证明自身安全时才释放解密密钥。

> (2) and (3) can be achieved through widely supported confidential computing practices, using a trusted platform module (TPM) as the root of trust. The TPM measures each stage of the boot process and reports a hash representing the final result. This hash forms an attestation that the loader server is isolated the way we expect, is running our signed and reviewed code, and is configured to disable the relevant debugging features. A keyserver can check this proof and only release decryption keys when the recipient has proven itself secure.

某个环境是否“可信”，最终由密钥服务器决定。我们也在探索其他机密计算模式：由其他方验证可信代码，并管理独立的密钥服务器。这可能让我们能为每一份数据提供更强的保密性保证。

> The decision of whether an environment is “trusted” ultimately rests on the keyserver. We’re also exploring models of confidential computing where other parties validate the trusted code and manage independent keyservers. This could allow us to provide stronger confidentiality assurances for each piece of data.

## 未来方向

> Future directions

随着前沿模型能力增强，我们可能会发现有必要在安全加载器层纳入进一步的防护措施。这可能包括诸如对持有明文模型权重的服务器施加额外一层[出站带宽限制](https://www.anthropic.com/news/activating-asl3-protections)，或要求安全分类器签名后才能运行推理。我们希望，提出这一机密推理模型，能够激发讨论：为确保 Anthropic 环境的持续安全以及用户数据的保密性，还有哪些额外特性值得探索。

> As frontier models grow more capable, we may find it necessary to incorporate further safeguards at the secure loader layer. This may include features such as an additional layer of [egress bandwidth limitations](https://www.anthropic.com/news/activating-asl3-protections) on servers that holds cleartext model weights, or requiring a signature from a safety classifier in order to run inference. We hope that presenting this model of Confidential Inference might inspire discussion about what additional features are worth exploring to ensure the ongoing security of Anthropic's environment and the confidentiality of our users’ data.

## 结论

> Conclusions

这项研究将推进我们保护模型权重和用户数据的持续努力。用这一模型保护用户请求，旨在确保客户数据只会在具备增强的基于硬件的安全控制的环境中被解密：

> This research will advance our ongoing efforts to secure our model weights and protect user data. Using this model to protect a user request is designed to ensure that customer data is only ever decrypted in contexts with enhanced hardware-based security controls:

- 请求在到达 Anthropic 服务器之前的某一点即被加密；<br>The request is encrypted at a point before it arrives at Anthropic servers;

- 当请求到达 API 服务器时，它会被解密、处理，并在继续传递之前重新加密；<br>When the request arrives at the API server, it is decrypted, processed, and re-encrypted before it is passed onward;

- 推理服务器以加密形式处理该请求，请求仅在被发送到可信加载器时才被解密；<br>The Inference Server handles the request in encrypted form, and the request is decrypted only when it's sent to the trusted loader;

- 补全结果在离开加载器之前被加密，并经 API 服务器传回调用方。<br>Completions are encrypted before they leave the loader, and passed back through the API server to the caller.

模型权重的情况更简单：它们可以加密存储，在加载器处解密，并且永不从那里释放。

> Model weights are a simpler story: they can be stored encrypted, decrypted at the loader, and never released from there.

尚未[这样做](https://developer.nvidia.com/blog/confidential-computing-on-h100-gpus-for-secure-and-trustworthy-ai/)的硬件设计者，应考虑将机密计算纳入其芯片。如果加速器附带硬件信任根，那么这类系统的信任边界可以显著缩小。

> Hardware designers (who have not [already done so](https://developer.nvidia.com/blog/confidential-computing-on-h100-gpus-for-secure-and-trustworthy-ai/)) should consider incorporating confidential computing into their chips. If there is a hardware root of trust attached to the accelerator, then the trust boundary of this kind of system can be significantly reduced.

阅读[完整报告](https://assets.anthropic.com/m/c52125297b85a42/original/Confidential_Inference_Paper.pdf)。

> Read [the full report](https://assets.anthropic.com/m/c52125297b85a42/original/Confidential_Inference_Paper.pdf).

### 与我们合作

> Work with us

如果这场关于机密推理的讨论激发了你与我们一起研究这些问题的意愿，请考虑申请我们[网站招聘页面](https://www.anthropic.com/jobs)上“安全”和“AI 研究与工程”栏目中列出的开放职位。

> If this discussion of Confidential Inference has inspired you to want to work with us on these questions, please consider applying for one of the open roles listed in the “Security” and “AI Research and Engineering” sections on the [jobs page on our website](https://www.anthropic.com/jobs).
