# 🧭 Qwen Code 配置目录完整解析

> 📂 **目录路径**：`C:\Users\XGQ\.qwen\`  
> 📅 **生成日期**：2026-07-16  
> 📝 **说明**：本文档详细解析 Qwen Code 用户配置目录下的所有文件与子目录

---

## 🗺️ 目录总览

```
C:\Users\XGQ\.qwen\
│
├── ⚙️  settings.json              ← 核心配置文件
├── 🆔  installation_id            ← 安装唯一标识
├── 🌐  output-language.md         ← 输出语言偏好
├── 📦  source.json                ← 来源平台标记
├── 💡  tip_history.json           ← 提示展示历史
├── 📊  usage_record.jsonl         ← 会话级用量记录
├── 🧹  .file-history-cleanup      ← 文件历史清理标记
├── 🧹  .subagent-cleanup-*        ← 子代理清理标记 (×3)
│
├── 🧠  memories/                  ← 跨项目持久记忆系统
├── 📁  projects/                  ← 项目级数据（7 个项目）
├── 🔧  skills/                    ← 用户自定义技能
├── 🐛  debug/                     ← 调试日志
├── 📝  file-history/              ← 文件编辑历史
├── 📋  plans/                     ← 执行计划
├── ✅  todos/                     ← 任务清单
├── 🗂️  tmp/                       ← 临时工作目录
└── 📈  usage/                     ← Token 用量统计
```

---

## 📑 一、根目录文件详解

---

### 1.1 ⭐ `settings.json` — 核心配置文件

> 🔑 这是 Qwen Code **最重要的文件**，存储了所有用户级配置。采用 JSONC 格式（支持注释），当前版本号为 `$version: 4`。

#### 📖 完整内容解析

```jsonc
{
  // ===== 🌍 环境变量 =====
  "env": {
    "DASHSCOPE_API_KEY": "sk-ws-..."   // 阿里云 DashScope API 密钥
                                         // 用于调用百炼平台的模型服务
  },

  // ===== 🤖 模型提供商配置 =====
  "modelProviders": {
    "openai": [                          // 使用 OpenAI 兼容协议接入
      {
        "id": "qwen3.5-plus",           // 模型 ID
        "name": "[ModelStudio Standard] qwen3.5-plus",  // 显示名称
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",  // API 端点
        "envKey": "DASHSCOPE_API_KEY"   // 引用上方定义的环境变量
      },
      {
        "id": "glm-5",                  // 智谱 GLM-5 模型（通过百炼接入）
        "name": "[ModelStudio Standard] glm-5",
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "envKey": "DASHSCOPE_API_KEY"
      },
      {
        "id": "kimi-k2.5",              // Moonshot Kimi K2.5 模型
        "name": "[ModelStudio Standard] kimi-k2.5",
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "envKey": "DASHSCOPE_API_KEY"
      },
      {
        "id": "qwen3.6-plus",           // 通义千问 3.6 Plus
        "name": "[ModelStudio Standard] qwen3.6-plus",
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "envKey": "DASHSCOPE_API_KEY"
      },
      {
        "id": "qwen3.7-plus",           // 通义千问 3.7 Plus（最新 🔥）
        "name": "[ModelStudio Standard] qwen3.7-plus",
        "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "envKey": "DASHSCOPE_API_KEY"
      }
    ]
  },

  // ===== 🔒 安全/认证配置 =====
  "security": {
    "auth": {
      "selectedType": "openai"           // 认证方式：OpenAI 兼容模式
    }
  },

  // ===== 🎯 当前模型选择 =====
  "model": {
    "name": "qwen3.7-plus"              // 当前默认使用的模型
  },

  // ===== 🎨 UI 设置 =====
  "ui": {
    "feedbackLastShownTimestamp": 1781696382994,  // 上次显示反馈提示的时间戳
    "autoModeAcknowledged": true                  // 已确认自动模式说明
  }
}
```

#### 🏗️ 配置层级优先级

| 优先级 | 级别 | 📍 路径 | 📝 说明 |
|:------:|------|---------|---------|
| 🔴 最高 | CLI 参数 | 命令行传入 | 单次运行有效 |
| 🟠 ↓ | 环境变量 | 系统/用户环境变量 | 持久生效 |
| 🟡 ↓ | 系统设置 | `C:\ProgramData\qwen-code\settings.json` | 管理员级 |
| 🟢 ↓ | 项目设置 | `<项目>\.qwen\settings.json` | 项目级覆盖 |
| 🔵 ↓ | 用户设置 | `C:\Users\XGQ\.qwen\settings.json` | 📌 当前文件 |
| ⚪ 最低 | 默认值 | 内置 | 未配置时的回退值 |

---

### 1.2 🆔 `installation_id` — 安装唯一标识

```
2ebf8997-0ce6-496a-a686-d262af0a0f45
```

| 属性 | 值 |
|------|-----|
| 📐 **格式** | UUID v4 |
| 🎯 **用途** | 唯一标识当前 Qwen Code 安装实例 |
| 🔍 **使用场景** | 遥测数据关联、许可证验证、问题排查时区分不同安装 |

---

### 1.3 🌐 `output-language.md` — 输出语言偏好

```markdown
# Output language preference: Chinese

## Rule
You MUST always respond in **Chinese** regardless of the user's input language.
This is a mandatory requirement, not a preference.

## Exception
If the user **explicitly** requests a response in a specific language,
switch to the user's requested language for the remainder of the conversation.

## Keep technical artifacts unchanged
Do not translate or rewrite:
- Code blocks, CLI commands, file paths, stack traces, logs, JSON keys, identifiers
- Exact quoted text from the user (keep quotes verbatim)
```

| 属性 | 说明 |
|------|------|
| 🎯 **用途** | 注入到每次会话的系统提示中，强制 AI 以中文回复 |
| 🌍 **作用范围** | 全局生效，影响所有项目 |
| ⚙️ **技术细节** | 文件内容作为 Markdown 上下文加载，不是可执行代码 |

---

### 1.4 📦 `source.json` — 来源平台标记

```json
{
  "source": "bailian"
}
```

| 属性 | 说明 |
|------|------|
| 🎯 **用途** | 标记 Qwen Code 的分发/部署来源 |
| 🏷️ **当前值** | `"bailian"` = ☁️ 阿里云百炼平台 |
| ⚡ **影响** | 可能影响默认配置、遥测上报的目标端点 |

---

### 1.5 💡 `tip_history.json` — 提示展示历史

> 📌 记录 Qwen Code 内置使用技巧/提示的展示统计，用于避免重复提示。

```jsonc
{
  "sessionCount": 47,                    // 📊 总启动会话数
  "tips": {
    "new-user-slash": {
      "totalShown": 2,                   // 🔢 累计展示次数
      "lastSessionTimestamp": 1776412140889  // ⏰ 上次展示时间戳（毫秒）
    },
    "new-user-qwenmd": {
      "totalShown": 4,
      "lastSessionTimestamp": 1778317054160
    },
    "new-user-resume": {
      "totalShown": 3,
      "lastSessionTimestamp": 1778316793308
    },
    "shell-commands": {
      "totalShown": 9,
      "lastSessionTimestamp": 1780918616401
    },
    "compress-startup": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781075927867
    },
    "approval-mode-win32": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781229108065
    },
    "btw-command": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781229235635
    },
    "clear-new": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781229249155
    },
    "bug-report": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781484454466
    },
    "auth-switch": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781484694861
    },
    "compact-mode": {
      "totalShown": 1,
      "lastSessionTimestamp": 1781491135588
    },
    "insight-command": {
      "totalShown": 40,                  // 🏆 展示最多的提示
      "lastSessionTimestamp": 1784164280150
    }
  }
}
```

#### 🔍 各提示含义推测

| 💡 提示 ID | 📝 含义 |
|------------|---------|
| `new-user-slash` | 🆕 新用户斜杠命令介绍 |
| `new-user-qwenmd` | 📄 QWEN.md 配置文件介绍 |
| `new-user-resume` | 🔄 会话恢复功能介绍 |
| `shell-commands` | 🐚 Shell 命令使用说明 |
| `compress-startup` | 🗜️ 上下文压缩功能提示 |
| `approval-mode-win32` | 🪟 Windows 平台审批模式说明 |
| `btw-command` | 💬 `/btw` 命令介绍 |
| `clear-new` | 🧹 `/clear` 命令介绍 |
| `bug-report` | 🐛 Bug 报告功能介绍 |
| `auth-switch` | 🔐 认证切换功能介绍 |
| `compact-mode` | 📐 紧凑模式介绍 |
| `insight-command` | 🔎 `/insight` 命令介绍（🏆 展示最频繁） |

---

### 1.6 📊 `usage_record.jsonl` — 会话级用量记录

> 📌 JSONL 格式（每行一个 JSON 对象），记录每个完整会话的使用统计。

#### 📖 单条记录结构

```jsonc
{
  "version": 1,                          // 📋 记录格式版本
  "sessionId": "f5838bfe-...",           // 🆔 会话 UUID
  "timestamp": 1781686999847,            // ⏰ 会话结束时间戳（毫秒）
  "startTime": 1781681314862,            // ▶️ 会话开始时间戳
  "project": "E:\\git\\agent-writer",    // 📂 工作目录
  "durationMs": 5684985,                 // ⏱️ 会话持续时间（约 95 分钟）
  "totalLatencyMs": 10557858,            // 📡 API 总延迟

  // 🤖 模型使用统计
  "models": {
    "qwen3.7-plus": {
      "requests": 758,                   // 📡 API 请求次数
      "inputTokens": 160057798,          // 📥 输入 token 数
      "outputTokens": 367718,            // 📤 输出 token 数
      "cachedTokens": 152575948,         // 💾 缓存命中 token 数
      "thoughtsTokens": 97745,           // 💭 思考 token 数
      "totalTokens": 160425516,          // 🔢 总 token 数
      "totalLatencyMs": 10557858         // ⏱️ 该模型总延迟
    }
  },

  // 🔧 工具调用统计
  "tools": {
    "totalCalls": 965,                   // 📞 总调用次数
    "totalSuccess": 906,                 // ✅ 成功次数
    "totalFail": 59,                     // ❌ 失败次数
    "byName": {                          // 📊 按工具名分类统计
      "read_file": { "count": 340, "success": 331, "fail": 9, "totalDurationMs": 9634 },
      "edit": { "count": 300, "success": 267, "fail": 33, "totalDurationMs": 205349 },
      "run_shell_command": { "count": 168, "success": 156, "fail": 12, "totalDurationMs": 745107 },
      "grep_search": { "count": 64, "success": 63, "fail": 1, "totalDurationMs": 24831 },
      "agent": { "count": 21, "success": 21, "fail": 0, "totalDurationMs": 200819 },
      // ... 更多工具
    }
  },

  // 📁 文件变更统计
  "files": {
    "linesAdded": 2731,                  // ➕ 新增行数
    "linesRemoved": 1314                 // ➖ 删除行数
  }
}
```

#### 📋 已记录的会话（4 条）

| 🆔 会话 ID | 📂 项目 | ⏱️ 持续时间 | 📡 请求数 | 🔢 总 Token |
|:-----------:|---------|:-----------:|:---------:|:-----------:|
| `f5838bfe` | `E:\git\agent-writer` | ~95 分钟 | 758 | ~1.6 亿 |
| `0cccf45f` | `D:\Qwen Code\Carservice-App` | ~13 秒 | 3 | ~3.3 万 |
| `138fb225` | `C:\Users\XGQ` | ~81 秒 | 2 | 0（缓存） |
| `1829415e` | `C:\Users\XGQ` | ~24 分钟 | 34 | ~68 万 |

---

### 1.7 🧹 `.file-history-cleanup` — 文件历史清理标记

| 属性 | 说明 |
|------|------|
| 📄 **类型** | 空标记文件 |
| 🎯 **用途** | 内部使用，标记文件历史功能的上一次清理操作已完成 |
| ⚙️ **机制** | Qwen Code 启动时检查此文件，判断是否需要执行文件历史的清理任务 |

### 1.8 🧹 `.subagent-cleanup-*` — 子代理清理标记（×3）

```
.subagent-cleanup-48246716d2e9447e
.subagent-cleanup-6d6069ba2ba5b6a5
.subagent-cleanup-91a979cfcb3fbe25
```

| 属性 | 说明 |
|------|------|
| 📄 **类型** | 空标记文件 |
| 📛 **命名规则** | `.subagent-cleanup-{16位hex}` |
| 🎯 **用途** | 追踪子代理进程残留的清理状态 |
| ⚙️ **机制** | 当子代理异常退出时，Qwen Code 在下次启动时检查这些标记，清理残留的子进程 |

---

## 🧠 二、`memories/` — 跨项目持久记忆系统

> 💭 跨项目的长期记忆存储，让 AI 在不同会话和项目间保持对用户的了解。

### 📂 目录结构

```
memories/
├── 📋 MEMORY.md                        ← 记忆索引（自动加载到上下文）
├── 👤 user/
│   └── 📝 novelist-profile.md          ← 用户画像记忆
└── 💬 feedback/
    └── 📝 source-material-accuracy.md  ← 反馈记忆
```

### 2.1 📋 `MEMORY.md` — 记忆索引文件

```markdown
- [用户是中文仙侠小说创作者](user/novelist-profile.md) — 用户正在创作以中国传统神话和影视剧为素材的仙侠长篇小说...
- [素材研究准确性要求](feedback/source-material-accuracy.md) — 为用户的小说创作研究/整理影视原著素材时，必须确保事实准确...
```

| 属性 | 说明 |
|------|------|
| 🚀 **作用** | 每次会话启动时 **自动加载** 到上下文 |
| 📏 **限制** | 最多 200 行，超出会被截断 |
| 📐 **规则** | 每行一条记忆，格式为 `- [标题](相对路径) — 简短描述` |

### 2.2 👤 `user/novelist-profile.md` — 用户画像

```yaml
---
name: 用户是中文仙侠小说创作者
description: 用户正在创作以中国传统神话和影视剧为素材的仙侠长篇小说，对原著素材有深入了解
type: user
---
```

**📝 内容摘要**：

- ✍️ 用户是中文仙侠/奇幻小说创作者
- 📚 同时推进多部小说项目
- 🐉 素材来源：中国传统神话传说（如八仙故事）、经典影视剧（如 2008 年《八仙全传》）
- 🔍 对原著素材有深入了解，能准确指出事实错误
- 🏯 创作风格：古典仙侠，注重世界观设定、人物情感线和宿命轮回主题

### 2.3 💬 `feedback/source-material-accuracy.md` — 反馈记忆

```yaml
---
name: 素材研究准确性要求
description: 为用户的小说创作研究/整理影视原著素材时，必须确保事实准确
type: feedback
---
```

**📌 核心规则**：

- 🔍 为用户搜集/整理/总结原著素材时，务必仔细核实关键情节和细节的方向性
- ⚠️ **起因**：用户在整理《八仙全传》韩湘子与艳彩公主故事时，AI 搞反了短箫的赠予方向
- 🎯 **应用**：涉及信物、关键动作的方向等细节尤其需要谨慎，不可凭印象臆断

---

## 📁 三、`projects/` — 项目级数据

> 🗃️ 存储每个工作过的项目的会话数据、记忆和子代理信息。

### 📂 目录结构

```
projects/
├── 📂 c--users-xgq/                    ← C:\Users\XGQ
├── 📂 d--/                             ← D:\
├── 📂 d--nodejs/                       ← D:\nodejs
├── 📂 d--qwen-code-carservice/         ← D:\Qwen Code\Carservice
├── 📂 d--qwen-code-carservice-app/     ← D:\Qwen Code\Carservice-App（📌 当前项目）
├── 📂 e--git-agent-writer/             ← E:\git\agent-writer
└── 📂 e--git-qwen-ui-autotest/         ← E:\git\qwen-ui-autotest
```

> 💡 **命名规则**：目录名是项目路径的编码变体（将 `:` 替换为 `--`，`\` 替换为 `-`，转为小写）

### 🏗️ 每个项目目录的内部结构

```
<project-dir>/
├── 📋 meta.json                         ← 项目元数据
├── 📍 extract-cursor.json               ← 上下文提取游标
├── 🧠 memory/
│   └── 📋 MEMORY.md                     ← 项目级记忆索引
├── 💬 chats/
│   ├── 📄 <session-id>.jsonl            ← 会话聊天记录
│   └── ⚙️ <session-id>.runtime.json     ← 会话运行时数据
└── 🤖 subagents/
    └── 📂 <session-id>/                 ← 子代理运行记录
```

### 3.1 📋 `meta.json` — 项目元数据

> 📌 以当前项目 `d--qwen-code-carservice-app` 为例：

```jsonc
{
  "version": 1,
  "createdAt": "2026-06-29T02:47:50.074Z",      // 🎂 项目首次被 Qwen Code 使用的时间
  "updatedAt": "2026-06-29T02:47:50.074Z",      // 🔄 最后更新时间

  // 🧠 记忆提取（Extraction）相关
  "lastExtractionAt": "2026-06-15T06:59:19.558Z",       // ⏰ 上次记忆提取时间
  "lastExtractionSessionId": "2bc2ae19-...",              // 🆔 执行提取的会话 ID
  "lastExtractionTouchedTopics": ["feedback", "user", "project"],  // 🏷️ 涉及的记忆类型
  "lastExtractionStatus": "updated",                      // ✅ 提取状态

  // 💤 记忆整理（Dream）相关
  "lastDreamAt": "2026-07-01T07:18:50.899Z",             // ⏰ 上次记忆整理时间
  "lastDreamSessionId": "1e0d97d2-...",                   // 🆔 执行整理的会话 ID
  "lastDreamTouchedTopics": ["project", "user", "feedback"],
  "lastDreamStatus": "updated",

  "recentSessionIdsSinceDream": []                        // 📋 自上次整理后的新会话 ID
}
```

**🔑 两个关键机制**：

| 机制 | 图标 | 说明 |
|------|:----:|------|
| **Extraction（提取）** | 🧪 | 会话结束时，自动从对话中提取值得记忆的信息 |
| **Dream（整理）** | 💤 | 定期整理和合并记忆，去除过时内容，类似人类"做梦"巩固记忆 |

### 3.2 📍 `extract-cursor.json` — 上下文提取游标

```json
{
  "sessionId": "0cccf45f-a9fc-4818-86a2-31e37f211ff1",
  "processedOffset": 3,
  "updatedAt": "2026-06-29T02:48:46.775Z"
}
```

| 属性 | 说明 |
|------|------|
| 🎯 **用途** | 追踪已处理到对话的哪个位置，避免重复提取 |
| 🔢 `processedOffset` | 已处理的消息偏移量 |

### 3.3 💬 `chats/` — 会话聊天记录

> 📌 以当前项目为例，包含 10 个文件（6 个会话）：

| 🆔 会话 ID | 📄 文件 | 📝 说明 |
|:-----------:|---------|---------|
| `0cccf45f` | `.jsonl` | 💬 聊天记录（JSONL 格式） |
| `0cfdc4ec` | `.jsonl` + `.runtime.json` | 💬 聊天记录 + ⚙️ 运行时数据 |
| `265e4123` | `.jsonl` | 💬 聊天记录 |
| `2961eea2` | `.jsonl` | 💬 聊天记录 |
| `b3b41bd9` | `.jsonl` + `.runtime.json` | 💬 聊天记录 + ⚙️ 运行时数据 |
| `bd0572e5` | `.jsonl` + `.runtime.json` | 💬 聊天记录 + ⚙️ 运行时数据 |

- 📄 **`.jsonl` 文件**：完整的对话消息流，每行一条消息（用户/AI/工具调用/工具结果）
- ⚙️ **`.runtime.json` 文件**：会话运行时元数据（开始时间、结束时间、使用的模型等）

### 3.4 🤖 `subagents/` — 子代理运行记录

```
subagents/
├── 📂 0cfdc4ec-f738-44e5-a68e-5b7744736758/
└── 📂 bd0572e5-09b5-4c3e-ba6f-cfb08583102b/
```

- 📂 每个子目录对应一个会话中启动的子代理
- 📝 包含子代理的完整执行轨迹、工具调用记录

---

## 🔧 四、`skills/` — 用户自定义技能

### 📂 目录结构

```
skills/
└── 📂 skill-creator/                      ← 🛠️ 技能创建器
    ├── 📋 SKILL.md                        ← 技能定义文件（486 行）
    ├── 📜 LICENSE.txt                     ← 许可证
    │
    ├── 🤖 agents/                         ← 子代理定义
    │   ├── 🔬 analyzer.md                 ← 分析器：分析基准测试结果
    │   ├── ⚖️  comparator.md              ← 比较器：盲评比较两个技能版本
    │   └── 📊 grader.md                   ← 评分器：评估断言是否通过
    │
    ├── 🐍 scripts/                        ← 可执行脚本
    │   ├── 📄 __init__.py
    │   ├── 📊 aggregate_benchmark.py      ← 聚合基准测试数据
    │   ├── 📝 generate_report.py          ← 生成报告
    │   ├── ✨ improve_description.py      ← 优化技能描述（提升触发准确率）
    │   ├── 📦 package_skill.py            ← 打包技能
    │   ├── ✅ quick_validate.py           ← 快速验证技能格式
    │   ├── 🧪 run_eval.py                 ← 运行评估测试
    │   ├── 🔄 run_loop.py                 ← 运行优化循环
    │   └── 🔨 utils.py                    ← 工具函数
    │
    ├── 📚 references/                     ← 参考文档
    │   └── 📐 schemas.md                  ← 数据格式规范
    │
    ├── 🎨 assets/                         ← 静态资源
    │   └── 🌐 eval_review.html            ← 评估审查 HTML 模板
    │
    └── 🔍 eval-viewer/                    ← 评估结果查看器
        ├── 🐍 generate_review.py          ← 生成审查页面
        └── 🌐 viewer.html                 ← 查看器 HTML 模板
```

### 📋 `SKILL.md` 核心功能

> 🛠️ `skill-creator` 是一个用于创建和优化技能的完整工具链

#### 🔄 工作流

| 步骤 | 阶段 | 📝 说明 |
|:----:|------|---------|
| ① | 🏗️ **创建技能** | 通过访谈确定需求 → 编写 SKILL.md → 创建测试用例 |
| ② | 🚀 **运行评估** | 并行启动 with-skill 和 baseline 对比测试 |
| ③ | 📊 **评分聚合** | 自动评分 → 生成基准测试报告 → 启动可视化查看器 |
| ④ | 🔄 **迭代改进** | 根据用户反馈优化技能 → 重新测试 → 循环 |
| ⑤ | ✨ **描述优化** | 自动生成触发/不触发测试集 → 优化描述提升触发准确率 |

---

## 🐛 五、`debug/` — 调试日志

### 📂 内容（25 个文件）

```
debug/
├── 📄 08223d03-3961-4fab-92e3-4701ff56d472.txt
├── 📄 1a57c036-18e7-4ffb-ab1f-a8d3e12e9905.txt
├── 📄 ... (共 25 个文件)
└── 📄 fcdff2e2-51cc-4815-8766-eca5bd246aac.txt
```

### 📖 日志格式

> 📌 每个文件以会话 UUID 命名，内容为该会话的完整调试日志：

```
2026-06-15T02:38:54.743Z [DEBUG] [PRECONNECT] Skipping preconnect dispatcher: no proxy configured
2026-06-15T02:38:54.743Z [DEBUG] [EARLY_INPUT] Starting early input capture
2026-06-15T02:38:54.888Z [DEBUG] [HOUSEKEEPING] first pass in 600s
2026-06-15T02:38:54.894Z [INFO]  [THEME_MANAGER] Auto-detected theme (async): Qwen Dark
2026-06-15T02:38:54.894Z [INFO]  [THEME_DETECT] Detected theme from OSC 11 background query: dark
2026-06-15T02:38:55.970Z [INFO]  Config initialization started
2026-06-15T02:38:56.355Z [DEBUG] [HOOK_REGISTRY] Hook registry initialized with 0 hook entries
2026-06-15T02:38:56.385Z [INFO]  [SKILL_MANAGER] Starting skill directory watchers...
```

### 🏷️ 日志标签说明

| 🏷️ 标签 | 📝 含义 |
|---------|---------|
| `PRECONNECT` | 🔌 预连接检查（代理配置等） |
| `EARLY_INPUT` | ⌨️ 早期输入捕获（启动时用户输入缓冲） |
| `HOUSEKEEPING` | 🧹 内务维护（定期清理任务） |
| `THEME_MANAGER` / `THEME_DETECT` | 🎨 主题检测和加载 |
| `BUNDLED_SKILL_LOADER` | 📦 内置技能加载 |
| `HOOK_REGISTRY` | 🪝 钩子系统注册 |
| `SKILL_MANAGER` | 🔧 技能管理器（加载用户/项目/扩展级技能） |
| `TRUSTED_HOOKS` | ✅ 可信钩子初始化 |
| `SKILL_COMMAND_LOADER` | 📟 技能命令加载 |

---

## 📝 六、`file-history/` — 文件编辑历史

### 📂 内容（9 个会话目录）

```
file-history/
├── 📂 1e0d97d2-2c62-45dc-b7e9-83573308641a/
├── 📂 4477dddf-26dd-477a-967e-5ca407ddce11/
├── 📂 5cf8f610-890b-4eeb-a834-d169f5b7e484/
├── 📂 89b4b3d2-00b5-40fc-84af-8ae8929c95d2/
├── 📂 9851f539-9678-4b70-8ee9-c39dadf29b39/
├── 📂 9e6edb44-2a77-4fa5-bfc3-6325ab4f5747/
├── 📂 b3b8d549-718e-468d-8193-64a5262f1ab1/
├── 📂 f33c2134-c83c-405e-b4ef-80b30043b7ad/
└── 📂 f5838bfe-a0a6-4fa9-b9f7-aadf1a1ce314/
```

| 属性 | 说明 |
|------|------|
| 📛 **命名规则** | 以会话 UUID 命名 |
| 🎯 **用途** | 记录 AI 对文件的每次编辑操作的版本快照 |
| ↩️ **功能** | 支持文件编辑的 **撤销** 和 **回溯** |
| 📂 **内部结构** | 每个子目录包含被编辑文件的路径映射和版本内容 |

---

## 📋 七、`plans/` — 执行计划

### 📂 内容

```
plans/
└── 📄 9851f539-9678-4b70-8ee9-c39dadf29b39.md
```

> 📌 以会话 ID 命名的 Markdown 文件，保存该会话中制定的执行计划。

### 📖 示例内容（小说结构重写方案）

```markdown
## 第二卷+第三卷结构重写方案

### 分卷结构
- 第二卷·醉锦城（10章）：萧乐大赛(4章) → 教习+结识逍遥子(2章) → ...
- 第三卷·蜀地行（12章）：乐山镇仙乐社 → 古泸州遇龙王 → ...

### 关键改动
- 琅轩：唱歌→吹笛
- 删除苏婉清，新增苏晓云（蜀南琵琶女，仙乐社卧底/叛出者）
- 摩罗保留，藏区二度较量

### 正文处理策略
- 可复用段落保留
- 新故事全新写作
- 需调整的段落局部修改
```

---

## ✅ 八、`todos/` — 任务清单

### 📂 内容（19 个文件）

```
todos/
├── 📄 08223d03-...json
├── 📄 2bc2ae19-...json
├── 📄 4477dddf-...json
├── 📄 ... (共 19 个 JSON 文件)
└── 📄 f5838bfe-...json
```

### 📖 数据结构

```jsonc
{
  "todos": [
    {
      "id": "V1",
      "content": "第一卷：14章全部合规 ✅",
      "status": "completed"        // 🟢 状态：pending / in_progress / completed
    },
    {
      "id": "V4",
      "content": "第四卷：修剪8章超标(01/06/07/08/11/14/15/16)",
      "status": "in_progress"      // 🟡 进行中
    },
    {
      "id": "V7",
      "content": "全文重新编号 + 更新大纲",
      "status": "pending"          // 🔴 待处理
    }
  ],
  "sessionId": "f5838bfe-..."     // 🆔 所属会话 ID
}
```

| 属性 | 说明 |
|------|------|
| 🎯 **用途** | 保存 AI 在会话中创建的任务清单及完成状态 |
| 🔄 **恢复机制** | 会话恢复时，任务清单也会恢复，保持工作连续性 |

#### 🚦 状态标识

| 图标 | 状态 | 说明 |
|:----:|------|------|
| 🔴 | `pending` | 待处理，尚未开始 |
| 🟡 | `in_progress` | 正在进行中 |
| 🟢 | `completed` | 已完成 ✅ |

---

## 🗂️ 九、`tmp/` — 临时工作目录

### 📂 内容（7 个目录）

```
tmp/
├── 📂 09987d16e985.../
├── 📂 0d9a6d19f197.../
├── 📂 1836262184c1.../
├── 📂 3d5b754cf4db.../
├── 📂 994a2d0de524.../
├── 📂 d44aa6af7141.../
└── 📂 f0ab103c2a78.../
```

| 属性 | 说明 |
|------|------|
| 📛 **命名规则** | 64 位十六进制哈希值 |
| 🎯 **用途** | 🔀 子代理的 git worktree 隔离操作 |
| | 📂 临时的文件处理工作区 |
| | 🧪 技能评估的临时输出目录 |
| ⏳ **生命周期** | 任务完成后应自动清理，但异常退出时可能残留 |

---

## 📈 十、`usage/` — Token 用量统计

### 📂 内容

```
usage/
├── 📊 token-usage-2026-06.jsonl    ← 📅 2026 年 6 月
└── 📊 token-usage-2026-07.jsonl    ← 📅 2026 年 7 月
```

### 📖 单条记录结构

```jsonc
{
  "schemaVersion": 1,                                    // 📋 格式版本
  "id": "fed1cf49-2f42-4d2d-a982-fd3668da5809",         // 🆔 记录唯一 ID
  "timestamp": "2026-06-29T02:54:45.177Z",               // ⏰ UTC 时间
  "localDate": "2026-06-29",                              // 📅 本地日期
  "localMonth": "2026-06",                                // 📅 本地月份（用于文件分桶）
  "sessionId": "bd0572e5-...",                            // 🆔 所属会话
  "model": "qwen3.7-plus",                                // 🤖 使用的模型
  "authType": "openai",                                   // 🔐 认证类型
  "source": "main",                                       // 📡 来源

  // 🔢 Token 统计
  "inputTokens": 23717,                                   // 📥 输入 token
  "outputTokens": 194,                                    // 📤 输出 token
  "cachedTokens": 0,                                      // 💾 缓存命中 token
  "thoughtsTokens": 24,                                   // 💭 思考 token
  "totalTokens": 23911,                                   // 🔢 总 token

  "apiDurationMs": 6327                                   // ⏱️ API 调用耗时（毫秒）
}
```

### 📡 `source` 字段含义

| 📡 值 | 📝 说明 |
|-------|---------|
| `main` | 👤 主会话（用户直接交互） |
| `Explore` | 🔍 探索型子代理 |
| `general-purpose` | 🤖 通用子代理 |
| `managed-auto-memory-extractor` | 🧪 自动记忆提取器 |
| `managed-auto-memory-dreamer` | 💤 自动记忆整理器 |

### 🗓️ 按月分桶机制

- 📦 文件按 `localMonth` 分桶：`token-usage-YYYY-MM.jsonl`
- 📅 每月一个文件，避免单文件过大
- 🔄 每条记录在写入时根据当前月份自动选择目标文件

---

## 🔗 十一、各目录间的关联关系

### 🗺️ 架构图

```
                        ┌──────────────────┐
                        │  ⚙️ settings.json │ ← 🌐 全局配置
                        └────────┬─────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              ▼                  ▼                   ▼
       ┌────────────┐    ┌────────────┐      ┌────────────┐
       │ 📁 projects/│    │ 🧠 memories/│      │ 📈  usage/  │
       │  (项目数据)  │    │  (长期记忆)  │      │ (用量统计)  │
       └──────┬─────┘    └────────────┘      └────────────┘
              │
     ┌────────┼────────┬──────────┬──────────────┐
     ▼        ▼        ▼          ▼              ▼
  💬 chats/ ✅ todos/ 📋 plans/ 📝 file-history/ 🤖 subagents/
  (对话)   (任务)   (计划)    (编辑历史)      (子代理)
```

### 🌊 数据流

| 阶段 | 图标 | 动作 |
|------|:----:|------|
| 🚀 **会话启动** | ➡️ | 加载 `settings.json` + `memories/MEMORY.md` + `output-language.md` |
| 💬 **会话进行中** | ➡️ | 实时写入 `debug/` 日志 + `chats/` 对话记录 |
| 🔧 **工具调用** | ➡️ | 记录到 `file-history/` + `todos/` + `plans/` |
| 🏁 **会话结束** | ➡️ | 写入 `usage_record.jsonl` + `usage/token-usage-*.jsonl` |
| 🧠 **后台处理** | ➡️ | `memory-extractor` 提取记忆 → `memory-dreamer` 整理记忆 |

---

## 📊 十二、文件统计汇总

| 📂 类别 | 🔢 数量 | 📝 说明 |
|---------|:-------:|---------|
| 🏠 根目录文件 | 10 个 | ⚙️ 配置 + 🧹 标记文件 |
| 🧠 memories/ | 3 个文件 | 📋 索引 + 2 条记忆 |
| 📁 projects/ | 7 个项目 | 各含 meta/chats/memory/subagents |
| 🔧 skills/ | 1 个技能 | 🛠️ skill-creator（含 20+ 文件） |
| 🐛 debug/ | 25 个文件 | 📄 调试日志 |
| 📝 file-history/ | 9 个目录 | 📂 文件编辑版本历史 |
| 📋 plans/ | 1 个文件 | 📄 执行计划 |
| ✅ todos/ | 19 个文件 | 📄 任务清单 |
| 🗂️ tmp/ | 7 个目录 | 📂 临时工作区 |
| 📈 usage/ | 2 个文件 | 📊 月度 token 统计 |
| **🔢 总计** | **约 80+ 个** | 📁 文件/目录 |

---

## 🔐 十三、安全注意事项

> ⚠️ 🚨 **敏感信息提醒**
>
> `settings.json` 中包含 **明文存储** 的 `DASHSCOPE_API_KEY`。建议：
>
> - 🚫 不要将此文件提交到公共仓库
> - ✅ 定期检查 `.gitignore` 是否已排除 `.qwen/` 目录
> - 🔄 如密钥泄露，及时在阿里云控制台轮换密钥
