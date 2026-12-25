# Desktop 扩展：为 Claude Desktop 一键安装 MCP 服务器

> Desktop Extensions: One-click MCP server installation for Claude Desktop

Anthropic Engineering · 2025-06-26 · [英文原文](https://www.anthropic.com/research/desktop-extensions) · 非官方译文

[返回译库](../../README.md) · [纯中文版](zh.md)

---

### 文件扩展名更新

> File extension update

2025 年 9 月 11 日

> 2025-09-11

Claude Desktop 扩展现已改用 .mcpb（MCP Bundle）文件扩展名，不再使用 .dxt。现有的 .dxt 扩展仍可继续使用，但我们建议开发者今后为新扩展使用 .mcpb。所有功能保持不变——这只是命名约定上的更新。

> Claude Desktop Extensions now use the .mcpb (MCP Bundle) file extension instead of .dxt. Existing .dxt extensions will continue to work, but we recommend developers use .mcpb for new extensions going forward. All functionality remains the same - this is purely a naming convention update.

---

去年我们发布 Model Context Protocol（MCP）时，看到开发者构建了许多出色的本地服务器，让 Claude 能够访问从文件系统到数据库的各类资源。但我们不断听到同样的反馈：安装过于复杂。用户需要开发者工具，必须手动编辑配置文件，还常常卡在依赖问题上。

> When we released the Model Context Protocol (MCP) last year, we saw developers build amazing local servers that gave Claude access to everything from file systems to databases. But we kept hearing the same feedback: installation was too complex. Users needed developer tools, had to manually edit configuration files, and often got stuck on dependency issues.

今天，我们推出 Desktop 扩展——一种新的打包格式，让安装 MCP 服务器变得像点击按钮一样简单。

> Today, we're introducing Desktop Extensions—a new packaging format that makes installing MCP servers as simple as clicking a button.

## 解决 MCP 安装难题

> Addressing the MCP installation problem

本地 MCP 服务器为 Claude Desktop 用户解锁了强大能力。它们可以与本地应用交互、访问私有数据，并与开发工具集成——同时把数据留在用户自己的机器上。然而，当前的安装流程造成了显著障碍：

> Local MCP servers unlock powerful capabilities for Claude Desktop users. They can interact with local applications, access private data, and integrate with development tools—all while keeping data on the user's machine. However, the current installation process creates significant barriers:

- **需要开发者工具**：用户需要安装 Node.js、Python 或其他运行时<br>**Developer tools required**: Users need Node.js, Python, or other runtimes installed

- **手动配置**：每个服务器都需要编辑 JSON 配置文件<br>**Manual configuration**: Each server requires editing JSON configuration files

- **依赖管理**：用户必须解决包冲突和版本不匹配<br>**Dependency management**: Users must resolve package conflicts and version mismatches

- **缺少发现机制**：寻找有用的 MCP 服务器需要在 GitHub 上搜索<br>**No discovery mechanism**: Finding useful MCP servers requires searching GitHub

- **更新复杂**：要让服务器保持最新，就得手动重新安装<br>**Update complexity**: Keeping servers current means manual reinstallation

这些摩擦点意味着，MCP 服务器尽管功能强大，对非技术用户来说仍然难以使用。

> These friction points meant that MCP servers, despite their power, remained largely inaccessible to non-technical users.

## 介绍 Desktop 扩展

> Introducing Desktop Extensions

Desktop 扩展（`.mcpb` 文件）通过把整个 MCP 服务器——包括全部依赖——打包进一个可安装包，来解决这些问题。对用户来说，变化如下：

> Desktop Extensions (`.mcpb` files) solve these problems by bundling an entire MCP server—including all dependencies—into a single installable package. Here's what changes for users:

**之前：**

> **Before:**

```
# Install Node.js first 
npm install -g @example/mcp-server 
# Edit ~/.claude/claude_desktop_config.json manually 
# Restart Claude Desktop 
# Hope it works
```

**之后：**

> **After:**

1. 下载一个 `.mcpb` 文件<br>Download a `.mcpb` file

2. 双击，用 Claude Desktop 打开<br>Double-click to open with Claude Desktop

3. 点击“Install”<br>Click "Install"

就是这样。无需终端，无需配置文件，也没有依赖冲突。

> That's it. No terminal, no configuration files, no dependency conflicts.

## 架构概览

> Architecture overview

Desktop 扩展是一个 zip 归档，其中包含本地 MCP 服务器以及一份 `manifest.json`；后者描述了 Claude Desktop 和其他支持 Desktop 扩展的应用需要了解的全部信息。

> A Desktop Extension is a zip archive containing the local MCP server as well as a `manifest.json`, which describes everything Claude Desktop and other apps supporting desktop extensions need to know.

```
extension.mcpb (ZIP archive)
├── manifest.json         # Extension metadata and configuration
├── server/               # MCP server implementation
│   └── [server files]    
├── dependencies/         # All required packages/libraries
└── icon.png             # Optional: Extension icon

# Example: Node.js Extension
extension.mcpb
├── manifest.json         # Required: Extension metadata and configuration
├── server/               # Server files
│   └── index.js          # Main entry point
├── node_modules/         # Bundled dependencies
├── package.json          # Optional: NPM package definition
└── icon.png              # Optional: Extension icon

# Example: Python Extension
extension.mcpb (ZIP file)
├── manifest.json         # Required: Extension metadata and configuration
├── server/               # Server files
│   ├── main.py           # Main entry point
│   └── utils.py          # Additional modules
├── lib/                  # Bundled Python packages
├── requirements.txt      # Optional: Python dependencies list
└── icon.png              # Optional: Extension icon
```

Desktop 扩展中唯一必需的文件是 manifest.json。Claude Desktop 会处理全部复杂性：

> The only required file in a Desktop Extension is a manifest.json. Claude Desktop handles all the complexity:

- **内置运行时**：我们随 Claude Desktop 一并提供 Node.js，从而消除外部依赖<br>**Built-in runtime**: We ship Node.js with Claude Desktop, eliminating external dependencies

- **自动更新**：有新版本可用时，扩展会自动更新<br>**Automatic updates**: Extensions update automatically when new versions are available

- **安全存储敏感信息**：API 密钥等敏感配置存储在操作系统钥匙串中<br>**Secure secrets**: Sensitive configuration like API keys are stored in the OS keychain

清单包含人类可读的信息（如名称、描述或作者）、功能声明（工具、Prompt）、用户配置以及运行时要求。大部分字段都是可选的，因此最小版本相当简短；不过在实践中，我们预期三种受支持的扩展类型（Node.js、Python，以及经典二进制文件/可执行文件）都会包含文件：

> The manifest contains human-readable information (like the name, description, or author), a declaration of features (tools, prompts), user configuration, and runtime requirements. Most fields are optional, so the minimal version is quite short, although in practice, we expect all three supported extension types (Node.js, Python, and classic binaries/executables) to include files:

```
{
  "mcpb_version": "0.1",                    // MCPB spec version this manifest conforms to
  "name": "my-extension",                   // Machine-readable name (used for CLI, APIs)
  "version": "1.0.0",                       // Semantic version of your extension
  "description": "A simple MCP extension",  // Brief description of what the extension does
  "author": {                               // Author information (required)
    "name": "Extension Author"              // Author's name (required field)
  },
  "server": {                               // Server configuration (required)
    "type": "node",                         // Server type: "node", "python", or "binary"
    "entry_point": "server/index.js",       // Path to the main server file
    "mcp_config": {                         // MCP server configuration
      "command": "node",                    // Command to run the server
      "args": [                             // Arguments passed to the command
        "${__dirname}/server/index.js"      // ${__dirname} is replaced with the extension's directory
      ]                              
    }
  }
}
```

[清单规格中提供了](https://github.com/anthropics/dxt/blob/main/MANIFEST.md)若干便利选项，旨在让本地 MCP 服务器的安装和配置更容易。服务器配置对象可以这样定义：既为以模板字面量形式提供的用户自定义配置留出空间，也为平台特定覆盖留出空间。扩展开发者可以详细定义希望向用户收集何种配置。

> There are a number of convenience options [available in the manifest spec](https://github.com/anthropics/dxt/blob/main/MANIFEST.md) that aim to make the installation and configuration of local MCP servers easier. The server configuration object can be defined in a way that makes room both for user-defined configuration in the form of template literals as well as platform-specific overrides. Extension developers can define, in detail, what kind of configuration they want to collect from users.

我们来看一个具体例子，说明清单如何协助配置。在下面的清单中，开发者声明用户需要提供 `api_key`。在用户提供该值之前，Claude 不会启用该扩展；它会自动把该值保存在操作系统的密钥保管库中，并在启动服务器时透明地将 `${user_config.api_key}` 替换为用户提供的值。同样，`${__dirname}` 会被替换为扩展解压目录的完整路径。

> Let’s take a look at a concrete example of how the manifest aids with configuration. In the manifest below, the developer declares that the user needs to supply an `api_key`. Claude will not enable the extension until the user has supplied that value, keep it automatically in the operating system’s secret vault, and transparently replace the `${user_config.api_key}` with the user-supplied value when launching the server. Similarly, `${__dirname}` will be replaced with the full path to the extension’s unpacked directory.

```
{
  "mcpb_version": "0.1",
  "name": "my-extension",
  "version": "1.0.0",
  "description": "A simple MCP extension",
  "author": {
    "name": "Extension Author"
  },
  "server": {
    "type": "node",
    "entry_point": "server/index.js",
    "mcp_config": {
      "command": "node",
      "args": ["${__dirname}/server/index.js"],
      "env": {
        "API_KEY": "${user_config.api_key}"
      }
    }
  },
  "user_config": {
    "api_key": {
      "type": "string",
      "title": "API Key",
      "description": "Your API key for authentication",
      "sensitive": true,
      "required": true
    }
  }
}
```

一份包含大多数可选字段的完整 `manifest.json` 可能如下所示：

> A full `manifest.json` with most of the optional fields might look like this:

```
{
  "mcpb_version": "0.1",
  "name": "My MCP Extension",
  "display_name": "My Awesome MCP Extension",
  "version": "1.0.0",
  "description": "A brief description of what this extension does",
  "long_description": "A detailed description that can include multiple paragraphs explaining the extension's functionality, use cases, and features. It supports basic markdown.",
  "author": {
    "name": "Your Name",
    "email": "yourname@example.com",
    "url": "https://your-website.com"
  },
  "repository": {
    "type": "git",
    "url": "https://github.com/your-username/my-mcp-extension"
  },
  "homepage": "https://example.com/my-extension",
  "documentation": "https://docs.example.com/my-extension",
  "support": "https://github.com/your-username/my-extension/issues",
  "icon": "icon.png",
  "screenshots": [
    "assets/screenshots/screenshot1.png",
    "assets/screenshots/screenshot2.png"
  ],
  "server": {
    "type": "node",
    "entry_point": "server/index.js",
    "mcp_config": {
      "command": "node",
      "args": ["${__dirname}/server/index.js"],
      "env": {
        "ALLOWED_DIRECTORIES": "${user_config.allowed_directories}"
      }
    }
  },
  "tools": [
    {
      "name": "search_files",
      "description": "Search for files in a directory"
    }
  ],
  "prompts": [
    {
      "name": "poetry",
      "description": "Have the LLM write poetry",
      "arguments": ["topic"],
      "text": "Write a creative poem about the following topic: ${arguments.topic}"
    }
  ],
  "tools_generated": true,
  "keywords": ["api", "automation", "productivity"],
  "license": "MIT",
  "compatibility": {
    "claude_desktop": ">=1.0.0",
    "platforms": ["darwin", "win32", "linux"],
    "runtimes": {
      "node": ">=16.0.0"
    }
  },
  "user_config": {
    "allowed_directories": {
      "type": "directory",
      "title": "Allowed Directories",
      "description": "Directories the server can access",
      "multiple": true,
      "required": true,
      "default": ["${HOME}/Desktop"]
    },
    "api_key": {
      "type": "string",
      "title": "API Key",
      "description": "Your API key for authentication",
      "sensitive": true,
      "required": false
    },
    "max_file_size": {
      "type": "number",
      "title": "Maximum File Size (MB)",
      "description": "Maximum file size to process",
      "default": 10,
      "min": 1,
      "max": 100
    }
  }
}
```

若要查看扩展和清单，请参阅 [MCPB 仓库中的示例](https://github.com/anthropics/dxt/tree/main/examples)。

> To see an extension and manifest, please refer [to the examples in the MCPB repository](https://github.com/anthropics/dxt/tree/main/examples).

`manifest.json` 中所有必填和可选字段的完整规格，可在我们的[开源工具链](https://github.com/anthropics/dxt/blob/main/MANIFEST.md)中找到。

> The full specification for all required and optional fields in the `manifest.json` can be found as part of our [open-source toolchain](https://github.com/anthropics/dxt/blob/main/MANIFEST.md).

## 构建你的第一个扩展

> Building your first extension

我们来走一遍把现有 MCP 服务器打包为 Desktop 扩展的过程。我们将以一个简单的文件系统服务器为例。

> Let's walk through packaging an existing MCP server as a Desktop Extension. We'll use a simple file system server as an example.

### 第 1 步：创建清单

> Step 1: Create the manifest

首先，为你的服务器初始化一份清单：

> First, initialize a manifest for your server:

```
npx @anthropic-ai/mcpb init
```

这个交互式工具会询问有关你的服务器的问题，并生成完整的 manifest.json。如果你想快速得到最基本的 manifest.json，可以在运行该命令时加上 --yes 参数。

> This interactive tool asks about your server and generates a complete manifest.json. If you want to speed-run your way to the most basic manifest.json, you can run the command with a --yes parameter.

### 第 2 步：处理用户配置

> Step 2: Handle user configuration

如果你的服务器需要用户输入（例如 API 密钥或允许访问的目录），请在清单中声明：

> If your server needs user input (like API keys or allowed directories), declare it in the manifest:

```
"user_config": {
  "allowed_directories": {
    "type": "directory",
    "title": "Allowed Directories",
    "description": "Directories the server can access",
    "multiple": true,
    "required": true,
    "default": ["${HOME}/Documents"]
  }
}
```

Claude Desktop 将会：

> Claude Desktop will:

- 显示易于使用的配置界面<br>Display a user-friendly configuration UI

- 在启用扩展前验证输入<br>Validate inputs before enabling the extension

- 安全存储敏感值<br>Securely store sensitive values

- 根据开发者的配置，将配置作为参数或环境变量传递给你的服务器<br>Pass configuration to your server either as arguments or environment variables, depending on developer configuration

在下面的示例中，我们把用户配置作为环境变量传递，但它也可以作为参数传递。

> In the example below, we’re passing the user configuration as an environment variable, but it could also be an argument.

```
"server": {
   "type": "node",
   "entry_point": "server/index.js",
   "mcp_config": {
   "command": "node",
   "args": ["${__dirname}/server/index.js"],
   "env": {
      "ALLOWED_DIRECTORIES": "${user_config.allowed_directories}"
   }
   }
}
```

### 第 3 步：打包扩展

> Step 3: Package the extension

把所有内容打包进一个 `.mcpb` 文件：

> Bundle everything into a `.mcpb` file:

```
npx @anthropic-ai/mcpb pack
```

该命令会：

> This command:

1. 验证你的清单<br>Validates your manifest

2. 生成 `.mcpb` 归档<br>Generates the `.mcpb` archive

### 第 4 步：本地测试

> Step 4: Test locally

把你的 `.mcpb` 文件拖进 Claude Desktop 的 Settings 窗口。你将看到：

> Drag your `.mcpb` file into Claude Desktop's Settings window. You'll see:

- 关于你的扩展的人类可读信息<br>Human-readable information about your extension

- 所需权限和配置<br>Required permissions and configuration

- 一个简单的“Install”按钮<br>A simple "Install" button

## 高级功能

> Advanced features

### 跨平台支持

> Cross-platform support

扩展可以适配不同的操作系统：

> Extensions can adapt to different operating systems:

```
"server": {
  "type": "node",
  "entry_point": "server/index.js",
  "mcp_config": {
    "command": "node",
    "args": ["${__dirname}/server/index.js"],
    "platforms": {
      "win32": {
        "command": "node.exe",
        "env": {
          "TEMP_DIR": "${TEMP}"
        }
      },
      "darwin": {
        "env": {
          "TEMP_DIR": "${TMPDIR}"
        }
      }
    }
  }
}
```

### 动态配置

> Dynamic configuration

使用模板字面量表示运行时值：

> Use template literals for runtime values:

- `${__dirname}`：扩展的安装目录<br>`${__dirname}`: Extension's installation directory

- `${user_config.key}`：用户提供的配置<br>`${user_config.key}`: User-provided configuration

- `${HOME}, ${TEMP}`：系统环境变量<br>`${HOME}, ${TEMP}`: System environment variables

### 功能声明

> Feature declaration

帮助用户预先了解能力：

> Help users understand capabilities upfront:

```
"tools": [
  {
    "name": "read_file",
    "description": "Read contents of a file"
  }
],
"prompts": [
  {
    "name": "code_review",
    "description": "Review code for best practices",
    "arguments": ["file_path"]
  }
]
```

## 扩展目录

> The extension directory

我们将随 Claude Desktop 内置一个经过筛选的扩展目录一起发布。用户可以浏览、搜索并一键安装——无需在 GitHub 上搜索或自行审查代码。

> We're launching with a curated directory of extensions built into Claude Desktop. Users can browse, search, and install with one click—no searching GitHub or vetting code.

虽然我们预期 Desktop 扩展规格以及 Claude for macOS 和 Windows 中的实现都会随时间演进，但我们期待看到扩展以各种富有创意的方式扩展 Claude 的能力。

> While we expect both the Desktop Extension specification and the implementation in Claude for macOS and Windows to evolve over time, we look forward to seeing the many ways in which extensions can be used to expand the capabilities of Claude in creative ways.

若要提交你的扩展：

> To submit your extension:

1. 确保它遵循提交表单中的指南<br>Ensure it follows the guidelines found in the submission form

2. 在 Windows 和 macOS 上完成测试<br>Test across Windows and macOS

3. [提交你的扩展](https://docs.google.com/forms/d/14_Dmcig4z8NeRMB_e7TOyrKzuZ88-BLYdLvS6LPhiZU/edit)<br>[Submit your extension](https://docs.google.com/forms/d/14_Dmcig4z8NeRMB_e7TOyrKzuZ88-BLYdLvS6LPhiZU/edit)

4. 我们的团队会审核质量和安全性<br>Our team reviews for quality and security

## 构建开放生态系统

> Building an open ecosystem

我们致力于 MCP 服务器周围的开放生态系统，并相信它能被多种应用和服务普遍采用，这一点已经让社区受益。本着这一承诺，我们正在开源 Desktop 扩展规格、工具链，以及 Claude for macOS 和 Windows 用来实现自身 Desktop 扩展支持的 schema 与关键函数。我们希望 MCPB 格式不仅让本地 MCP 服务器对 Claude 更易移植，也对其他 AI 桌面应用同样如此。

> We are committed to the open ecosystem around MCP servers and believe that its ability to be universally adopted by multiple applications and services has benefitted the community. In line with this commitment, we’re open-sourcing the Desktop Extension specification, toolchain, and the schemas and key functions used by Claude for macOS and Windows to implement its own support of Desktop Extensions. It is our hope that the MCPB format doesn’t just make local MCP servers more portable for Claude, but other AI desktop applications, too.

我们正在开源：

> We're open-sourcing:

- 完整的 MCPB 规格<br>The complete MCPB specification

- 打包与验证工具<br>Packaging and validation tools

- 参考实现代码<br>Reference implementation code

- TypeScript 类型与 schema<br>TypeScript types and schemas

这意味着：

> This means:

- **对 MCP 服务器开发者**：一次打包，即可在任何支持 MCPB 的地方运行<br>**For MCP server developers**: Package once, run anywhere that supports MCPB

- **对应用开发者**：无需从零构建即可加入扩展支持<br>**For app developers**: Add extension support without building from scratch

- **对用户**：在所有支持 MCP 的应用中获得一致体验<br>**For users**: Consistent experience across all MCP-enabled applications

规格和工具链被有意定为 0.1 版本，因为我们期待与更广泛的社区一起演进并改进这一格式。我们期待听到你的声音。

> The specification and toolchain is on purpose versioned as 0.1, as we are looking forward to working with the greater community on evolving and changing the format. We look forward to hearing from you.

## 安全与企业考量

> Security and enterprise considerations

我们理解扩展会带来新的安全考量，对企业尤其如此。在 Desktop 扩展的预览发布中，我们已经内置了若干保障措施：

> We understand that extensions introduce new security considerations, particularly for enterprises. We've built in several safeguards with the preview release of Desktop Extensions:

### 对用户

> For users

- 敏感数据留在操作系统钥匙串中<br>Sensitive data stays in the OS keychain

- 自动更新<br>Automatic updates

- 能够审计已安装的扩展<br>Ability to audit what extensions are installed

### 对企业

> For enterprises

- 支持 Group Policy（Windows）和 MDM（macOS）<br>Group Policy (Windows) and MDM (macOS) support

- 能够预装经批准的扩展<br>Ability to pre-install approved extensions

- 将特定扩展或发布者列入阻止名单<br>Blocklist specific extensions or publishers

- 完全禁用扩展目录<br>Disable the extension directory entirely

- 部署私有扩展目录<br>Deploy private extension directories

有关如何在组织内管理扩展的更多信息，请参阅我们的[文档](https://support.anthropic.com/en/articles/10949351-getting-started-with-model-context-protocol-mcp-on-claude-for-desktop)。

> For more information about how to manage extensions within your organization, see our [documentation](https://support.anthropic.com/en/articles/10949351-getting-started-with-model-context-protocol-mcp-on-claude-for-desktop).

## 开始使用

> Getting started

准备好构建你自己的扩展了吗？可以这样开始：

> Ready to build your own extension? Here's how to start:

**对 MCP 服务器开发者**：查阅我们的[开发者文档](https://github.com/anthropics/dxt)——或直接在本地 MCP 服务器目录中运行以下命令：

> **For MCP server developers**: Review our [developer documentation](https://github.com/anthropics/dxt) – or dive right in by running the following commands in your local MCP servers’ directory:

```
npm install -g @anthropic-ai/mcpb
mcpb init
mcpb pack
```

**对 Claude Desktop 用户**：更新到最新版本，并在 Settings 中查找 Extensions 部分

> **For Claude Desktop users**: Update to the latest version and look for the Extensions section in Settings

**对企业**：查阅我们的企业文档，了解部署选项

> **For enterprises**: Review our enterprise documentation for deployment options

## 用 Claude Code 构建

> Building with Claude Code

在 Anthropic 内部，我们发现 Claude 非常擅长在极少干预下构建扩展。如果你也想使用 Claude Code，我们建议你先简要说明希望扩展做什么，然后把以下上下文加入 Prompt：

> Internally at Anthropic, we have found that Claude is great at building extensions with minimal intervention. If you too want to use Claude Code, we recommend that you briefly explain what you want your extension to do and then add the following context to the prompt:

```
I want to build this as a Desktop Extension, abbreviated as "MCPB". Please follow these steps:

1. **Read the specifications thoroughly:**
   - https://github.com/anthropics/mcpb/blob/main/README.md - MCPB architecture overview, capabilities, and integration patterns
   - https://github.com/anthropics/mcpb/blob/main/MANIFEST.md - Complete extension manifest structure and field definitions
   - https://github.com/anthropics/mcpb/tree/main/examples - Reference implementations including a "Hello World" example

2. **Create a proper extension structure:**
   - Generate a valid manifest.json following the MANIFEST.md spec
   - Implement an MCP server using @modelcontextprotocol/sdk with proper tool definitions
   - Include proper error handling and timeout management

3. **Follow best development practices:**
   - Implement proper MCP protocol communication via stdio transport
   - Structure tools with clear schemas, validation, and consistent JSON responses
   - Make use of the fact that this extension will be running locally
   - Add appropriate logging and debugging capabilities
   - Include proper documentation and setup instructions

4. **Test considerations:**
   - Validate that all tool calls return properly structured responses
   - Verify manifest loads correctly and host integration works

Generate complete, production-ready code that can be immediately tested. Focus on defensive programming, clear error messages, and following the exact
MCPB specifications to ensure compatibility with the ecosystem.
```

## 结语

> Conclusion

Desktop 扩展代表了用户与本地 AI 工具交互方式的根本转变。通过消除安装摩擦，我们正在让强大的 MCP 服务器惠及所有人——而不只是开发者。

> Desktop Extensions represent a fundamental shift in how users interact with local AI tools. By removing installation friction, we're making powerful MCP servers accessible to everyone—not just developers.

在内部，我们正在用 Desktop 扩展分享高度实验性的 MCP 服务器——有的有趣，有的实用。有一个团队做了实验，想看看我们的模型在直接连接到 GameBoy 时能走多远，这类似于我们的[“Claude 玩 Pokémon”研究](https://www.anthropic.com/news/visible-extended-thinking)。我们用 Desktop 扩展打包了一个扩展，打开流行的 [PyBoy](https://github.com/Baekalfen/PyBoy) GameBoy 模拟器，并让 Claude 接手控制。我们相信，把模型能力连接到用户本地机器上已有的工具、数据和应用，存在着无数机会。

> Internally, we’re using desktop extensions to share highly experimental MCP servers - some fun, some useful.. One team experimented to see how far our models could make it when directly connected to a GameBoy, similar to our [“Claude plays Pokémon” research](https://www.anthropic.com/news/visible-extended-thinking). We used Desktop Extensions to package a single extension that opens up the popular [PyBoy](https://github.com/Baekalfen/PyBoy) GameBoy emulator and lets Claude take control. We believe that countless opportunities exist to connect the model’s capabilities to the tools, data, and applications users already have on their local machines.

![截图：桌面上的 PyBoy MCP，显示 Super Mario Land 开始画面。](https://assets.claude.com/d48f3ea1218a4b90450b9ab8134fa0e24db5a167.png)

*图 1*

> Figure 1

我们迫不及待想看到你构建出什么。曾为我们带来数千个 MCP 服务器的那种创造力，现在只需一次点击就能触及数百万用户。准备好分享你的 MCP 服务器了吗？[提交你的扩展以供审核](https://forms.gle/tyiAZvch1kDADKoP9)。

> We can't wait to see what you build. The same creativity that brought us thousands of MCP servers can now reach millions of users with just one click. Ready to share your MCP server? [Submit your extension for review](https://forms.gle/tyiAZvch1kDADKoP9).

### 想了解更多？

> Looking to learn more?

通过 Anthropic Academy 上的课程，掌握 API 开发、Model Context Protocol 和 Claude Code。完成后可获得证书。

> Master API development, Model Context Protocol, and Claude Code with courses on Anthropic Academy. Earn certificates upon completion.

[探索课程](https://anthropic.skilljar.com/)

> [Explore courses](https://anthropic.skilljar.com/)
