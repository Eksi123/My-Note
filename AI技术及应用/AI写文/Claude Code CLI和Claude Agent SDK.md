---
date: 2026-09-20
---

## 📑 目录

- [一、背景：从 Claude Code 到 Claude Agent SDK](#一背景从-claude-code-到-claude-agent-sdk)
- [二、Claude Code CLI 介绍](#二claude-code-cli-介绍)
- [三、Claude Agent SDK 介绍](#三claude-agent-sdk-介绍)
- [四、Claude Agent SDK 简单使用方法](#四claude-agent-sdk-简单使用方法)
- [五、两者的相同点](#五两者的相同点)
- [六、两者的不同点](#六两者的不同点)
- [七、优劣对比](#七优劣对比)
- [八、如何选择？](#八如何选择)
- [九、总结](#九总结)

---

## 一、背景：从 Claude Code 到 Claude Agent SDK

Anthropic 在 2025 年初推出了 **Claude Code**——一个运行在终端里的 AI 编程智能体（Agentic Coding Tool）。随着大量开发者发现它的 Agent 引擎（工具调用循环、上下文管理、权限系统）不只适用于写代码，还适用于客服、研究、自动化运维等各种场景，Anthropic 于 **2025 年 9 月**把 Claude Code 的底层引擎抽出来重新命名为 **Claude Agent SDK**（原名 Claude Code SDK）。

一句话概括两者关系：

> 🎯 **Claude Code CLI 是"成品应用"，Claude Agent SDK 是"造应用的发动机"。** Claude Code 本身就是用这套 SDK 的 Agent Harness（智能体框架）构建出来的第一个、也是最完整的官方样例。

```mermaid
graph TD
    A[Anthropic Claude 模型] --> B[Agent Harness 引擎]
    B --> C[Claude Code CLI<br/>面向终端用户的成品工具]
    B --> D[Claude Agent SDK<br/>面向开发者的编程库]
    D --> E[自定义 Agent 应用<br/>客服机器人/研究助手/自动化流水线...]
```

---

## 二、Claude Code CLI 介绍

### 2.1 是什么

**Claude Code** 是 Anthropic 官方推出的、运行在**终端（Terminal）**中的 AI 编程助手。它不是简单的"问答补全"，而是一个能**自主执行任务**的智能体：你给它一个目标（比如"修复这个 bug"、"给这个模块写单元测试"），它会自己读代码、改文件、跑命令、看报错、再迭代，直到完成任务。

### 2.2 安装与基本使用

```bash
# 安装（需要 Node.js 18+）
npm install -g @anthropic-ai/claude-code

# 进入项目目录后启动交互式会话
cd my-project
claude

# 直接带任务启动
claude "解释一下这个项目的整体架构"

# 非交互模式（headless），适合脚本/CI 调用
claude -p "把所有 print 语句改成 logging" --output-format json

# 继续上一次会话
claude --continue

# 恢复某个历史会话
claude --resume
```

### 2.3 核心能力

| 🧩 能力 | 📝 说明 |
|:---:|:---|
| 🔍 **代码库理解** | 自动检索和阅读项目文件，无需手动指定上下文 |
| ✏️ **多文件编辑** | 跨文件重构、批量修改，带 diff 确认机制 |
| 💻 **命令执行** | 自动运行构建、测试、Git 命令，并根据报错自我修正 |
| 🧠 **CLAUDE.md** | 项目级记忆文件，记录约定、命令、代码风格，每次会话自动加载 |
| ⚡ **斜杠命令** | `/init`、`/clear`、`/compact`、`/review` 等快捷指令 |
| 🤖 **子代理（Subagents）** | 把复杂任务拆分给专门的子代理并行处理 |
| 🪝 **Hooks** | 在工具调用前后插入自定义脚本（如自动格式化、拦截危险命令） |
| 🔌 **MCP 支持** | 通过 Model Context Protocol 接入外部工具和数据源（数据库、浏览器、内部系统等） |
| 🗺️ **Plan 模式** | 先规划后执行，适合复杂任务 |
| 🖥️ **IDE 集成** | VS Code / JetBrains 插件，diff 直接在编辑器中展示 |
| 🐙 **GitHub Actions** | `@claude` 提及即可在 PR 中自动处理 issue 和 code review |
| 🔐 **权限系统** | 文件写入、命令执行都需授权，支持 allow/deny 规则配置 |

### 2.4 配置文件体系

Claude Code 的用户级配置位于 `~/.claude/`（这一点与 [[QwenCode智能体系统文件介绍]] 中的 `~/.qwen/` 结构高度相似，因为 Qwen Code 本身就是对 Claude Code 的开源复刻）：

```
~/.claude/
├── settings.json          ← 全局配置（权限、环境变量、模型）
├── CLAUDE.md              ← 全局记忆
├── commands/              ← 自定义斜杠命令
├── agents/                ← 自定义子代理
├── skills/                ← Agent Skills（按需加载的技能手册）
└── projects/              ← 各项目会话历史
```

### 2.5 适用场景

- ✅ 日常开发：写功能、修 bug、重构、写测试
- ✅ 陌生代码库快速上手："这个项目是干什么的？入口在哪？"
- ✅ Git 工作流：写 commit message、解决冲突、发起 PR
- ✅ CI/CD 自动化：headless 模式嵌入流水线做自动 code review

---

## 三、Claude Agent SDK 介绍

### 3.1 是什么

**Claude Agent SDK**（2025 年 9 月前叫 Claude Code SDK）是 Anthropic 官方提供的**编程库**，把驱动 Claude Code 的那套 Agent 引擎开放出来，让开发者用它构建**任何领域的自定义智能体**——不限于编程。

官方口号很直白：

> "Build agents that do real work. The same harness that powers Claude Code, now available for your own agents."

它提供 **TypeScript** 和 **Python** 两种语言版本：

```bash
# TypeScript / Node.js
npm install @anthropic-ai/claude-agent-sdk

# Python（需要 Python 3.10+）
pip install claude-agent-sdk
```

### 3.2 核心设计理念

Agent SDK 的本质是帮你实现一个完整的 **Agent Loop（智能体循环）**：

```mermaid
graph LR
    A[用户 Prompt] --> B[Claude 模型推理]
    B -->|需要工具| C[执行工具<br/>Bash/Read/Edit/WebSearch...]
    C -->|工具结果| B
    B -->|完成| D[最终回复]
    B -.->|上下文过长| E[自动压缩 Compaction]
    E -.-> B
```

开发者**不需要自己实现**这些繁琐的底层逻辑，SDK 已经内置：

| 🧩 内置能力 | 📝 说明 |
|:---:|:---|
| 🔄 **Agent Loop** | 模型推理 → 工具调用 → 结果回传 → 继续推理的自动循环 |
| 🔧 **内置工具集** | 文件读写、Bash 执行、Glob/Grep 搜索、WebSearch、WebFetch、TodoWrite 等（与 Claude Code 同款） |
| 🔌 **MCP 协议** | 挂载任意外部 MCP Server 扩展工具，或自定义进程内工具 |
| 🧠 **上下文管理** | 自动压缩（compaction）、结构化文件系统上下文 |
| 🤖 **子代理** | 声明式定义专职子代理，隔离上下文并行工作 |
| 🪝 **Hooks** | 拦截/审计/修改每一次工具调用 |
| 🔐 **权限控制** | `permissionMode`、`canUseTool` 回调、allow/deny 规则 |
| 💾 **会话管理** | 会话持久化、恢复、fork |
| 📚 **Skills 支持** | 按需加载 Markdown 技能文件 |

### 3.3 与"直接调 Anthropic API"的区别

很多开发者会问：我自己用 `messages.create()` 写个 while 循环不就行了吗？区别在于：

| 对比项 | 裸 API（Messages API） | Claude Agent SDK |
|:---|:---:|:---:|
| 工具调用循环 | ❌ 自己写 | ✅ 内置 |
| 文件/命令等工具实现 | ❌ 自己写 | ✅ 内置一整套（久经 Claude Code 考验） |
| 上下文压缩 | ❌ 自己写 | ✅ 自动 |
| 权限与安全沙箱 | ❌ 自己写 | ✅ 内置多层机制 |
| 错误重试/退避 | ❌ 自己写 | ✅ 内置 |
| 子代理编排 | ❌ 自己写 | ✅ 内置 |
| 灵活度 | ✅ 完全自由 | ⚠️ 遵循 SDK 框架约定 |

> 💡 类比：裸 API 是"给你发动机零件"，Agent SDK 是"给你整车底盘"，而 Claude Code CLI 是"直接给你一辆能开的车"。

### 3.4 典型应用场景

- 🎧 **客服/支持机器人**：接入内部工单系统 MCP，自动查日志、定位问题、回复用户
- 🔬 **研究助理**：WebSearch + WebFetch + 文件系统，自动做文献调研并产出报告
- 🤖 **DevOps 自动化**：监控告警触发 Agent 自动排查、执行修复脚本
- 📊 **数据处理流水线**：定时任务中让 Agent 清洗、分析数据并生成摘要
- 🧪 **测试自动化**：结合车载/车机测试场景，让 Agent 自动执行 ADB 命令、分析测试日志、生成测试报告

---

## 四、Claude Agent SDK 简单使用方法

### 4.1 Python 版：最小示例

```python
# minimal_example.py — 最简单的单次查询
import anyio
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    # query() 返回一个异步迭代器，流式产出消息
    async for message in query(
        prompt="列出当前目录下的所有 Python 文件，并统计总行数",
        options=ClaudeAgentOptions(
            cwd=".",                      # 工作目录
            allowed_tools=["Bash", "Read", "Glob"],  # 只允许这些工具
            permission_mode="acceptEdits" # 自动接受文件编辑（可选值见下文）
        )
    ):
        print(message)

anyio.run(main)
```

### 4.2 Python 版：流式接收与消息处理

```python
# stream_example.py — 区分消息类型，提取文本内容
import anyio
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AssistantMessage,   # 模型的回复消息
    TextBlock,          # 文本块
    ResultMessage,      # 最终结果消息（含 token 用量、耗时等）
)

async def main():
    async for message in query(
        prompt="分析 src/ 目录的代码结构，用三句话总结",
        options=ClaudeAgentOptions(max_turns=10)  # 限制最大循环轮数，防止失控
    ):
        if isinstance(message, AssistantMessage):
            # 逐块打印模型输出的文本
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text, end="", flush=True)
        elif isinstance(message, ResultMessage):
            # 任务结束，打印成本信息
            print(f"\n\n✅ 完成 | 耗时: {message.duration_ms}ms | "
                  f"成本: ${message.total_cost_usd:.4f}")

anyio.run(main)
```

### 4.3 Python 版：自定义系统提示词 + 禁用工具

```python
# custom_agent.py — 构建一个"只读研究员"Agent
import anyio
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    async for message in query(
        prompt="调研这个项目的依赖情况，输出一份报告到 report.md",
        options=ClaudeAgentOptions(
            system_prompt="你是一个资深软件架构师，说话简洁，报告用中文撰写。",
            allowed_tools=["Read", "Glob", "Grep", "Write"],  # 不给 Bash，禁止执行命令
            permission_mode="default",   # 危险操作前询问
            model="claude-sonnet-4-5",   # 指定模型
        )
    ):
        print(message)

anyio.run(main)
```

### 4.4 TypeScript 版：最小示例

```typescript
// minimal.ts — TypeScript 版本用法几乎一致
import { query } from "@anthropic-ai/claude-agent-sdk";

// query() 返回 AsyncGenerator，用 for await 消费流式消息
for await (const message of query({
  prompt: "找出项目中所有 TODO 注释并列出来",
  options: {
    allowedTools: ["Read", "Grep", "Glob"],  // 注意 TS 用驼峰命名
    permissionMode: "acceptEdits",
    maxTurns: 15,
  },
})) {
  if (message.type === "assistant") {
    // 打印助手的文本输出
    for (const block of message.message.content) {
      if (block.type === "text") process.stdout.write(block.text);
    }
  } else if (message.type === "result") {
    console.log(`\n✅ 完成，成本: $${message.total_cost_usd}`);
  }
}
```

### 4.5 TypeScript 版：自定义工具（进程内 MCP）

```typescript
// custom_tool.ts — 用 createSdkMcpServer + tool 定义自己的工具
import { query, tool, createSdkMcpServer } from "@anthropic-ai/claude-agent-sdk";
import { z } from "zod";  // 用 zod 定义参数 schema

// 定义一个查询天气的自定义工具
const weatherTool = tool(
  "get_weather",                       // 工具名
  "查询指定城市的当前天气",              // 工具描述（模型据此决定何时调用）
  { city: z.string().describe("城市名") },  // 参数 schema
  async ({ city }) => ({               // 工具实现
    content: [{ type: "text", text: `${city}：晴，26°C` }],
  })
);

// 打包成进程内 MCP Server
const myServer = createSdkMcpServer({
  name: "my-tools",
  version: "1.0.0",
  tools: [weatherTool],
});

for await (const message of query({
  prompt: "北京今天天气怎么样？适合出门跑步吗？",
  options: {
    mcpServers: { mytools: myServer },          // 挂载自定义 Server
    allowedTools: ["mcp__mytools__get_weather"] // 工具命名规则：mcp__<server>__<tool>
  },
})) {
  console.log(message);
}
```

### 4.6 关键配置项速查

| 配置项（Python 蛇形 / TS 驼峰） | 说明 |
|:---|:---|
| `system_prompt` / `systemPrompt` | 自定义系统提示词，塑造 Agent 人格与行为 |
| `allowed_tools` / `allowedTools` | 工具白名单 |
| `disallowed_tools` / `disallowedTools` | 工具黑名单 |
| `permission_mode` / `permissionMode` | `default`（询问）/ `acceptEdits`（自动接受编辑）/ `bypassPermissions`（全放行，慎用）/ `plan`（只规划不执行） |
| `max_turns` / `maxTurns` | 最大 Agent 循环轮数 |
| `cwd` | 工作目录 |
| `model` | 指定模型（如 `claude-sonnet-4-5`、`claude-opus-4-1`） |
| `mcp_servers` / `mcpServers` | 挂载 MCP Server（外部进程或进程内） |
| `hooks` | 工具调用生命周期钩子 |
| `agents` | 声明子代理 |
| `setting_sources` / `settingSources` | 是否加载文件系统配置（CLAUDE.md、settings.json 等） |
| `resume` / `fork_session` | 会话恢复 / 分叉 |

---

## 五、两者的相同点

1. **🧬 同一套 Agent 引擎（Harness）**
   两者底层是同一个代码库：相同的 Agent Loop、相同的工具实现（Bash/Read/Edit/Glob/Grep/WebSearch…）、相同的上下文压缩策略、相同的权限模型。Claude Code CLI 本质上就是 SDK 引擎 + 终端 UI。

2. **🔧 相同的工具生态**
   都支持 MCP 协议、Hooks、Subagents、Skills、CLAUDE.md 记忆文件——在 CLI 里配置的 `~/.claude/` 资产（自定义命令、子代理、技能），SDK 通过 `settingSources` 也能直接加载复用。

3. **🔐 相同的安全理念**
   默认不信任模型：执行命令、写文件都需要权限确认；都提供 allow/deny 规则、权限模式、Hooks 拦截等纵深防御手段。

4. **🤖 相同的模型能力**
   背后都是 Claude 系列模型，都支持模型选择、思考模式（extended thinking）等。

5. **💰 相同的计费方式**
   都通过 Anthropic API Key（按 token 计费）或 Claude 订阅（Pro/Max 套餐）认证使用。

---

## 六、两者的不同点

| 维度 | Claude Code CLI | Claude Agent SDK |
|:---|:---|:---|
| **产品形态** | 终端应用程序（开箱即用） | 编程库（npm/pip 安装后写代码调用） |
| **目标用户** | 开发者个人（人直接用） | 开发者团队（写程序给用户用） |
| **交互方式** | 交互式 TUI 会话 + headless 模式 | 纯代码调用，流式 API |
| **场景限定** | 专注**编程**场景（读代码、改代码、跑测试） | **任意领域**（客服、研究、运维、数据处理…） |
| **系统提示词** | 官方内置的编程专家人设，不可完全替换 | 完全自定义，可塑造成任何角色 |
| **工具集** | 内置工具 + 用户通过 MCP 扩展 | 内置工具可**自由裁剪**，也可轻松注入自定义工具 |
| **UI** | 自带终端 UI、diff 展示、IDE 插件 | 无任何 UI，界面完全自己实现 |
| **权限交互** | 终端里实时弹窗询问用户 | 通过 `canUseTool` 回调函数在代码里决策 |
| **会话管理** | `--continue`/`--resume` 命令行管理 | 编程式管理会话 ID、持久化、fork |
| **集成方式** | 嵌入 shell、IDE、GitHub Actions | 嵌入你自己的后端服务、脚本、桌面应用 |
| **版本迭代** | 随 Anthropic 官方发版，功能全自动更新 | 依赖库版本，可控但需手动升级 |
| **开源程度** | 核心引擎闭源（有开源的 GitHub Action 等外围） | 同样闭源核心（社区有开源复刻，见 [[OpenHarness-项目介绍]]） |

一句话总结差异：

> **CLI 面向"人"，SDK 面向"程序"。** CLI 是你雇的一个程序员助手；SDK 是你开一家"助手工厂"的生产线。

---

## 七、优劣对比

### 7.1 Claude Code CLI

**✅ 优势**

- 🚀 **零开发成本**：装完就能用，不需要写一行代码
- 🖥️ **体验完整**：TUI、diff 预览、IDE 集成、权限弹窗等交互体验打磨得非常成熟
- 🧠 **编程场景特调**：系统提示词、工具组合、上下文策略都是为写代码深度优化的，效果通常好于自己用 SDK 攒一个"编程助手"
- 🔌 **生态丰富**：CLAUDE.md、Skills、Hooks、Subagents、GitHub Actions、MCP 开箱即用
- 🔄 **官方持续更新**：新模型、新工具第一时间支持

**❌ 劣势**

- 🔒 **场景受限**：只适合编程/终端任务，无法改造成客服机器人等非编程产品
- 🎭 **人设不可深度定制**：系统提示词无法完全替换，行为边界由官方决定
- 💻 **难以嵌入产品**：headless 模式虽然可用，但本质是"启动一个子进程解析 stdout"，不如 SDK 原生集成优雅
- 🔌 **依赖终端环境**：需要 Node.js 运行时，不适合纯 Python 技术栈的服务端部署

### 7.2 Claude Agent SDK

**✅ 优势**

- 🎨 **完全可编程**：系统提示词、工具集、权限策略、消息处理全部可控，能构建任意领域 Agent
- 🧩 **复用成熟引擎**：不用自己造轮子实现 Agent Loop、上下文压缩、重试退避，直接用 Claude Code 久经考验的基础设施
- 🌐 **产品化能力强**：适合嵌入 Web 服务、桌面应用、定时任务、CI 流水线，规模化部署
- 🔧 **自定义工具简单**：进程内 MCP + zod schema 几行代码就能给 Agent 加新能力
- 🐍 **双语言支持**：TypeScript 和 Python 官方维护，覆盖主流技术栈

**❌ 劣势**

- 📈 **学习曲线**：需要理解异步流式 API、消息类型、MCP、权限回调等概念
- 🖌️ **UI 全部自建**：没有现成界面，交互体验要自己投入开发
- ⚠️ **责任自负**：权限控制、安全防护、成本控制都要自己把关，配置不当（如 `bypassPermissions`）风险大
- 🔄 **API 尚在演进**：从 Claude Code SDK 改名 Claude Agent SDK 才一年左右，接口偶有 breaking change
- 💸 **成本不透明**：产品化后 token 消耗随用户量放大，需要自建监控

### 7.3 一图对比

| 评估维度 | CLI | SDK |
|:---:|:---:|:---:|
| 上手速度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 编程任务效果 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 定制自由度 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 产品化能力 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 交互体验 | ⭐⭐⭐⭐⭐ | 取决于自建 |
| 安全可控性 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 运维成本 | ⭐⭐⭐⭐⭐（几乎为零） | ⭐⭐⭐ |

---

## 八、如何选择？

```mermaid
graph TD
    A[你想做什么?] --> B{主要是自己写代码?}
    B -->|是| C[✅ 用 Claude Code CLI]
    B -->|否| D{要构建给别人用的<br/>Agent 产品/自动化服务?}
    D -->|是| E[✅ 用 Claude Agent SDK]
    D -->|否| F{只是想在 CI/脚本里<br/>跑一次性任务?}
    F -->|是| G[✅ CLI headless 模式<br/>claude -p]
    F -->|否| H[两者结合:<br/>CLI 日常开发 +<br/>SDK 做产品集成]
```

**实用建议：**

1. 💻 **个人开发者日常写代码** → 直接用 CLI，没必要碰 SDK
2. 🏭 **企业要做智能客服/运维机器人/数据分析助手** → 用 SDK，编程场景之外 CLI 帮不上忙
3. 🔄 **CI/CD 里做自动 review、批量重构** → CLI headless 模式（`claude -p`）最省事
4. 🧪 **想深入研究 Agent 架构、做二次开发** → SDK + 阅读开源复刻项目（如 [[OpenHarness-项目介绍]] 里的 OpenHarness，就是 Claude Code 的 Python 开源实现）
5. 🎯 **两者不互斥** → 很多团队用 CLI 做日常开发，同时用 SDK 把 Agent 能力集成进自己的产品

---

## 九、总结

- **Claude Code CLI**：Anthropic 官方的终端编程智能体，是 Agent 技术的"精装样板间"——开箱即用、体验一流，但只服务于编程场景和个人使用。
- **Claude Agent SDK**：把 Claude Code 的引擎开放为 TypeScript/Python 库，是"毛坯地基 + 全套施工设备"——需要你动手建设，但可以盖出任何想要的房子（任意领域的 Agent 产品）。
- **本质关系**：同源同芯。CLI = SDK 引擎 + 官方 UI + 编程特调；SDK = 引擎裸奔 + 无限可能。
- **选型原则**：自己用选 CLI，做产品选 SDK，一次性自动化脚本用 CLI headless 模式。

> 💭 一点思考：从 Claude Code 到 Claude Agent SDK 的演进，反映了 AI 行业的一个趋势——**Agent 正在从"应用"下沉为"基础设施"**。就像当年浏览器把 HTTP 协议产品化、后来各类 HTTP 客户端库把协议开放给所有开发者一样，Agent Harness 也在经历同样的路径。掌握了 SDK 层的能力，就掌握了构建下一代 AI 应用的入场券。
