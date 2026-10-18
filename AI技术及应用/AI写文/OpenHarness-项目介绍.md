# 📦 OpenHarness-main 项目结构分析报告

> 📅 分析日期：2026-07-30  
> 📂 项目路径：`E:\git\others\OpenHarness-main`  
> 🏷️ 版本：v0.1.9  
> 📜 许可证：MIT  
> 🐍 Python：≥3.10  
> 🏢 组织：HKUDS (香港大学数据科学实验室)

---

## 🎯 一、项目概述

**OpenHarness** 是一个面向开源社区的 **AI Agent 基础设施框架**，它是 Claude Code 的开源 Python 实现。项目提供轻量、可扩展、可检查的 Agent 基础设施，包括：

| 🧩 核心能力 | 📝 说明 |
|:---:|:---|
| 🔄 **Agent Loop** | 流式工具调用循环，支持 API 重试与指数退避 |
| 🔧 **43+ 工具** | 文件 I/O、Shell、搜索、Web、MCP 等 |
| 📚 **技能系统** | 按需加载 .md 格式的知识技能 |
| 🧠 **记忆与上下文** | CLAUDE.md 发现注入、上下文压缩、持久化记忆 |
| 🛡️ **权限治理** | 多级权限模式、路径规则、命令拒绝 |
| 🤝 **多 Agent 协调** | 子 Agent 生成、团队注册、后台任务管理 |
| 🖥️ **React TUI** | 基于 React/Ink 的终端用户界面 |
| 🧑‍💼 **ohmo 个人 Agent** | 支持飞书/Slack/Telegram/Discord 的个人 AI 助手 |

---

## 🏗️ 二、顶层目录结构

```
OpenHarness-main/
├── 📁 .agents/                  # 🤖 Agent 技能配置
├── 📁 .claude/                  # 🧠 Claude 技能定义
├── 📁 .github/                  # 🔄 GitHub 配置（CI/CD、Issue 模板等）
├── 📁 assets/                   # 🎨 静态资源（Logo、截图、GIF）
├── 📁 autopilot-dashboard/      # 📊 Autopilot 仪表盘前端
├── 📁 docs/                     # 📖 文档与展示页面
├── 📁 frontend/                 # 🖥️ 前端终端 UI（React TUI）
├── 📁 ohmo/                     # 🧑‍💼 个人 AI Agent 应用
├── 📁 scripts/                  # 📜 安装与测试脚本
├── 📁 src/                      # 📦 核心源代码
├── 📁 tests/                    # 🧪 测试套件
├── 📄 .gitignore                # 🚫 Git 忽略配置
├── 📄 CHANGELOG.md              # 📋 变更日志
├── 📄 CONTRIBUTING.md           # 🤝 贡献指南
├── 📄 LICENSE                   # 📜 MIT 许可证
├── 📄 pyproject.toml            # 📦 Python 项目配置
├── 📄 README.md                 # 📖 英文说明文档
├── 📄 README.zh-CN.md           # 📖 中文说明文档
├── 📄 RELEASE_NOTES_v0.1.8.md   # 📋 v0.1.8 发布说明
└── 📄 RELEASE_NOTES_v0.1.9.md   # 📋 v0.1.9 发布说明
```

---

## 📂 三、各目录详细说明

### 3.1 📁 `src/` — 核心源代码

这是 OpenHarness 的核心代码目录，包含 Agent 框架的所有子系统：

```
src/openharness/  (263 files, 30 subdirectories)
│
│  ── 📄 根文件 ──
├── 📄 __init__.py              # 📦 包初始化
├── 📄 __main__.py              # 🚀 入口点 (python -m openharness)
├── 📄 cli.py                   # 💬 CLI 主入口 (2465 行, Typer 框架)
├── 📄 platforms.py             # 🖥️ 平台检测
│
│  ── 🧠 核心引擎 ──
├── 📁 engine/          (6)  # 🧠 Agent 引擎 — 查询→流式→工具调用→循环
│   ├── query_engine.py        #    查询引擎
│   ├── query.py               #    查询构建
│   ├── messages.py            #    消息处理
│   ├── stream_events.py       #    流式事件
│   └── cost_tracker.py        #    Token 成本追踪
│
├── 📁 api/             (9)  # 🔌 API 客户端 — 多 Provider 适配
│   ├── client.py              #    Anthropic 客户端
│   ├── openai_client.py       #    OpenAI 客户端
│   ├── copilot_client.py      #    Copilot 客户端
│   ├── codex_client.py        #    Codex 客户端
│   ├── copilot_auth.py        #    Copilot OAuth
│   ├── provider.py            #    Provider 抽象
│   ├── registry.py            #    Provider 注册表
│   └── usage.py               #    用量统计
│
├── 📁 auth/            (5)  # 🔑 认证管理
│   ├── flows.py               #    认证流程
│   ├── manager.py             #    认证管理器
│   ├── storage.py             #    凭据存储
│   └── external.py            #    外部认证
│
│  ── 🔧 工具与技能 ──
├── 📁 tools/           (43) # 🔧 43 个工具实现
│   ├── base.py                #    工具基类
│   ├── bash_tool.py           #    Shell 执行
│   ├── file_read_tool.py      #    文件读取
│   ├── file_write_tool.py     #    文件写入
│   ├── file_edit_tool.py      #    文件编辑
│   ├── glob_tool.py           #    文件匹配
│   ├── grep_tool.py           #    内容搜索
│   ├── web_fetch_tool.py      #    Web 抓取
│   ├── web_search_tool.py     #    Web 搜索
│   ├── agent_tool.py          #    子 Agent
│   ├── mcp_tool.py            #    MCP 工具
│   ├── task_*_tool.py  (6)    #    任务管理 (create/get/list/update/stop/output)
│   ├── cron_*_tool.py  (4)    #    定时任务 (create/delete/list/toggle)
│   ├── team_*_tool.py  (2)    #    团队管理 (create/delete)
│   └── ... (更多工具)
│
├── 📁 skills/          (14) # 📚 技能系统 — 按需加载 .md
│   ├── loader.py              #    技能加载器
│   ├── registry.py            #    技能注册表
│   ├── _frontmatter.py        #    YAML 前置解析
│   └── bundled/content/       #    内置技能
│       ├── commit.md          #    Git 提交
│       ├── debug.md           #    调试
│       ├── diagnose.md        #    诊断
│       ├── plan.md            #    规划
│       ├── review.md          #    代码审查
│       ├── simplify.md        #    简化重构
│       ├── skill-creator.md   #    技能创建器
│       └── test.md            #    测试
│
├── 📁 plugins/         (6)  # 🔌 插件系统
│   ├── installer.py           #    插件安装
│   ├── loader.py              #    插件加载
│   └── bundled/               #    内置插件
│
│  ── 🛡️ 安全与治理 ──
├── 📁 permissions/     (3)  # 🛡️ 权限系统
│   ├── checker.py             #    权限检查器
│   └── modes.py               #    权限模式
│
├── 📁 hooks/           (7)  # ⚡ 生命周期钩子
│   ├── executor.py            #    钩子执行器
│   ├── loader.py              #    钩子加载器
│   ├── hot_reload.py          #    热重载
│   └── events.py              #    事件定义
│
├── 📁 sandbox/         (7)  # 📦 沙箱隔离
│   ├── docker_backend.py      #    Docker 后端
│   ├── docker_image.py        #    镜像管理
│   ├── Dockerfile             #    沙箱容器定义
│   ├── path_validator.py      #    路径验证
│   └── session.py             #    沙箱会话
│
│  ── 🤝 多 Agent 与任务 ──
├── 📁 swarm/           (11) # 🤝 多 Agent 群体协调
│   ├── in_process.py          #    进程内 Agent
│   ├── subprocess_backend.py  #    子进程后端
│   ├── worktree.py            #    Git Worktree 隔离
│   ├── mailbox.py             #    Agent 邮箱
│   ├── lockfile.py            #    锁文件
│   ├── registry.py            #    Agent 注册表
│   ├── team_lifecycle.py      #    团队生命周期
│   ├── spawn_utils.py         #    生成工具
│   └── permission_sync.py     #    权限同步
│
├── 📁 coordinator/     (3)  # 🎯 协调器
│   ├── agent_definitions.py   #    Agent 定义
│   └── coordinator_mode.py    #    协调模式
│
├── 📁 tasks/           (6)  # 📋 后台任务管理
│   ├── manager.py             #    任务管理器
│   ├── local_agent_task.py    #    本地 Agent 任务
│   ├── local_shell_task.py    #    本地 Shell 任务
│   └── stop_task.py           #    停止任务
│
│  ── 📡 通信渠道 ──
├── 📁 channels/        (19) # 📡 IM 渠道适配器
│   ├── adapter.py             #    适配器基类
│   ├── bus/                   #    事件总线
│   │   ├── events.py          #    事件定义
│   │   └── queue.py           #    消息队列
│   └── impl/                  #    渠道实现
│       ├── feishu.py          #    🟣 飞书
│       ├── slack.py           #    🟢 Slack
│       ├── telegram.py        #    🔵 Telegram
│       ├── discord.py         #    🟣 Discord
│       ├── dingtalk.py        #    🔵 钉钉
│       ├── qq.py              #    🟡 QQ
│       ├── whatsapp.py        #    🟢 WhatsApp
│       ├── matrix.py          #    🟢 Matrix
│       ├── mochat.py          #    💬 MoChat
│       └── email.py           #    📧 Email
│
│  ── 🧠 记忆与上下文 ──
├── 📁 memory/          (7)  # 🧠 持久化记忆
│   ├── manager.py             #    记忆管理器
│   ├── memdir.py              #    记忆目录
│   ├── scan.py                #    记忆扫描
│   ├── search.py              #    记忆搜索
│   └── paths.py               #    路径管理
│
├── 📁 prompts/         (5)  # 📝 提示词组装
│   ├── system_prompt.py       #    系统提示
│   ├── claudemd.py            #    CLAUDE.md 加载
│   ├── context.py             #    上下文管理
│   └── environment.py         #    环境信息
│
│  ── 🖥️ UI 与交互 ──
├── 📁 ui/              (11) # 🖥️ 用户界面
│   ├── app.py                 #    应用主逻辑
│   ├── react_launcher.py      #    React TUI 启动器
│   ├── textual_app.py         #    Textual TUI
│   ├── permission_dialog.py   #    权限对话框
│   ├── protocol.py            #    前后端协议
│   ├── backend_host.py        #    后端主机
│   └── coordinator_drain.py   #    协调器排空
│
├── 📁 commands/        (2)  # 💬 命令注册表
├── 📁 mcp/             (4)  # 🌐 MCP 客户端
├── 📁 config/          (4)  # ⚙️ 配置管理
│
│  ── 🔧 辅助模块 ──
├── 📁 services/        (10) # 🏢 服务层
│   ├── compact/               #    上下文压缩
│   ├── cron_scheduler.py      #    Cron 调度器
│   ├── lsp/                   #    LSP 集成
│   ├── oauth/                 #    OAuth 服务
│   ├── session_backend.py     #    会话后端
│   ├── session_storage.py     #    会话存储
│   └── token_estimation.py    #    Token 估算
│
├── 📁 bridge/          (5)  # 🌉 桥接服务
├── 📁 autopilot/       (3)  # 🤖 Autopilot 自动化
├── 📁 keybindings/     (5)  # ⌨️ 键绑定
├── 📁 output_styles/   (2)  # 🎨 输出样式
├── 📁 personalization/ (4)  # 👤 个性化
├── 📁 state/           (3)  # 📊 应用状态
├── 📁 themes/          (4)  # 🎨 主题系统
├── 📁 utils/           (6)  # 🔧 工具函数
├── 📁 vim/             (2)  # 📝 Vim 模式
└── 📁 voice/           (4)  # 🎤 语音模式
    ├── voice_mode.py          #    语音模式
    ├── stream_stt.py          #    流式语音识别
    └── keyterms.py            #    关键词
```

#### 🔧 工具分类一览

| 📂 类别 | 🛠️ 工具名称 | 📝 功能描述 |
|:---:|:---|:---|
| 📄 **文件 I/O** | `Bash`, `Read`, `Write`, `Edit`, `Glob`, `Grep` | 核心文件操作，带权限检查 |
| 🔍 **搜索** | `WebFetch`, `WebSearch`, `ToolSearch`, `LSP` | Web 和代码搜索能力 |
| 📓 **笔记本** | `NotebookEdit` | Jupyter Notebook 单元格编辑 |
| 🤖 **Agent** | `Agent`, `SendMessage`, `TeamCreate/Delete` | 子 Agent 生成与协调 |
| 📋 **任务** | `TaskCreate/Get/List/Update/Stop/Output` | 后台任务管理 |
| 🌐 **MCP** | `MCPTool`, `ListMcpResources`, `ReadMcpResource` | Model Context Protocol 集成 |
| 🔄 **模式** | `EnterPlanMode`, `ExitPlanMode`, `Worktree` | 工作流模式切换 |
| ⏰ **调度** | `CronCreate/List/Delete`, `RemoteTrigger` | 定时与远程执行 |
| ⚙️ **元工具** | `Skill`, `Config`, `Brief`, `Sleep`, `AskUser` | 知识加载、配置、交互 |

---

### 3.2 📁 `ohmo/` — 个人 AI Agent 应用

`ohmo` 是构建在 OpenHarness 之上的个人 AI Agent 应用，可通过飞书/Slack/Telegram/Discord 与用户交互。

```
ohmo/
├── 📄 __init__.py              # 📦 包初始化
├── 📄 __main__.py              # 🚀 入口点（python -m ohmo）
├── 📄 cli.py                   # 💬 CLI 命令行接口
├── 📄 runtime.py               # 🔄 运行时管理
├── 📄 memory.py                # 🧠 记忆系统
├── 📄 prompts.py               # 📝 提示词管理
├── 📄 group_registry.py        # 👥 群组注册
├── 📄 session_storage.py       # 💾 会话存储
├── 📄 workspace.py             # 🏠 工作空间管理
└── 📁 gateway/                 # 🌐 网关服务
    ├── 📄 __init__.py          #    包初始化
    ├── 📄 bridge.py            #    🌉 消息桥接
    ├── 📄 config.py            #    ⚙️ 网关配置
    ├── 📄 group_tool.py        #    🔧 群组工具
    ├── 📄 models.py            #    📊 数据模型
    ├── 📄 provider_commands.py #    🔌 Provider 命令
    ├── 📄 router.py            #    🧭 消息路由
    ├── 📄 runtime.py           #    🔄 网关运行时
    └── 📄 service.py           #    🏢 网关服务层
```

#### 📡 支持的 IM 渠道（11 种）

| 📱 平台 | 📦 依赖包 | 📝 说明 |
|:---:|:---|:---|
| 🟣 **飞书 (Feishu)** | `lark-oapi>=1.5.0` | 飞书机器人集成 |
| 🟢 **Slack** | `slack-sdk>=3.0.0` | Slack Bot 集成 |
| 🔵 **Telegram** | `python-telegram-bot>=21.0.0` | Telegram Bot 集成 |
| 🟣 **Discord** | `discord.py>=2.0.0` | Discord Bot 集成 |
| 🔵 **钉钉 (DingTalk)** | — | 钉钉机器人集成 |
| 🟡 **QQ** | — | QQ 机器人集成 |
| 🟢 **WhatsApp** | — | WhatsApp 集成 |
| 🟢 **Matrix** | — | Matrix 协议集成 |
| 💬 **MoChat** | — | MoChat 集成 |
| 📧 **Email** | — | 邮件渠道 |

---

### 3.3 📁 `frontend/` — 前端终端 UI

基于 **React + Ink** 的终端用户界面（TUI），提供丰富的交互体验。

```
frontend/terminal/
├── 📄 package.json             # 📦 Node.js 依赖配置
├── 📄 tsconfig.json            # ⚙️ TypeScript 配置
└── 📁 src/
    ├── 📄 index.tsx            # 🚀 应用入口
    ├── 📄 App.tsx              # 🏠 主应用组件
    ├── 📄 types.ts             # 📊 类型定义
    ├── 📁 components/          # 🧩 UI 组件
    │   ├── 📄 CommandPicker.tsx      # 🔍 命令选择器
    │   ├── 📄 Composer.tsx           # ✍️ 输入组合器
    │   ├── 📄 ConversationView.tsx   # 💬 对话视图
    │   ├── 📄 Footer.tsx             # 📎 底部栏
    │   ├── 📄 MarkdownText.tsx       # 📝 Markdown 渲染
    │   ├── 📄 ModalHost.tsx          # 🪟 模态框
    │   ├── 📄 PromptInput.tsx        # ⌨️ 提示输入
    │   ├── 📄 SelectModal.tsx        # 📋 选择模态框
    │   ├── 📄 SidePanel.tsx          # 📐 侧边面板
    │   ├── 📄 Spinner.tsx            # ⏳ 加载动画
    │   ├── 📄 StatusBar.tsx          # 📊 状态栏
    │   ├── 📄 SwarmPanel.tsx         # 🤝 多 Agent 面板
    │   ├── 📄 TodoPanel.tsx          # ✅ 待办面板
    │   ├── 📄 ToolCallDisplay.tsx    # 🔧 工具调用展示
    │   ├── 📄 TranscriptPane.tsx     # 📜 对话记录
    │   └── 📄 WelcomeBanner.tsx      # 👋 欢迎横幅
    ├── 📁 hooks/               # 🪝 React Hooks
    │   └── 📄 useBackendSession.ts   # 🔌 后端会话 Hook
    └── 📁 theme/               # 🎨 主题系统
        ├── 📄 builtinThemes.ts       # 🖌️ 内置主题
        └── 📄 ThemeContext.tsx       # 🎭 主题上下文
```

---

### 3.4 📁 `autopilot-dashboard/` — Autopilot 仪表盘

基于 **Vite + React + TypeScript** 构建的 Autopilot 可视化仪表盘。

```
autopilot-dashboard/
├── 📄 index.html               # 🌐 HTML 入口
├── 📄 package.json             # 📦 依赖配置
├── 📄 vite.config.ts           # ⚙️ Vite 构建配置
├── 📄 tsconfig.json            # ⚙️ TypeScript 配置
├── 📄 tsconfig.app.json        # ⚙️ 应用 TS 配置
├── 📁 public/
│   └── 📄 snapshot.json        # 📸 快照数据
└── 📁 src/
    ├── 📄 main.tsx             # 🚀 应用入口
    ├── 📄 App.tsx              # 🏠 主应用组件
    ├── 📄 types.ts             # 📊 类型定义
    ├── 📄 index.css            # 🎨 全局样式
    └── 📁 components/
        ├── 📄 HeroBackground.tsx     # 🌄 英雄背景
        └── 📄 PipelineAnimation.tsx  # 🎬 流水线动画
```

---

### 3.5 📁 `.github/` — GitHub 配置

包含 CI/CD 工作流、Issue 模板和 PR 模板。

```
.github/
├── 📁 ISSUE_TEMPLATE/
│   ├── 📄 bug_report.yml       # 🐛 Bug 报告模板
│   ├── 📄 feature_request.yml  # 💡 功能请求模板
│   └── 📄 config.yml           # ⚙️ Issue 模板配置
├── 📁 workflows/
│   ├── 📄 ci.yml               # 🔄 CI 持续集成
│   ├── 📄 autopilot-pages.yml  # 📊 Autopilot 页面部署
│   ├── 📄 autopilot-run-next.yml # 🚀 Autopilot 运行调度
│   └── 📄 autopilot-scan.yml   # 🔍 Autopilot 扫描
└── 📄 PULL_REQUEST_TEMPLATE.md # 📋 PR 模板
```

---

### 3.6 📁 `.claude/` — Claude 技能定义

包含为 Claude Code 兼容环境定义的技能（Skills）。

```
.claude/skills/
├── 📁 harness-eval/
│   ├── 📄 SKILL.md             # 📝 技能定义
│   └── 📁 references/
│       ├── 📄 feature-matrix.md    # 📊 功能矩阵
│       └── 📄 test-patterns.md     # 🧪 测试模式
└── 📁 pr-merge/
    ├── 📄 SKILL.md             # 📝 PR 合并技能
    └── 📁 references/
        └── 📄 merge-scenarios.md   # 🔀 合并场景
```

---

### 3.7 📁 `assets/` — 静态资源

| 📄 文件 | 📝 用途 |
|:---|:---|
| 🖼️ `logo.png` | OpenHarness 项目 Logo |
| 🖼️ `ohmo.png` | ohmo 个人 Agent Logo |
| 🖼️ `landing.png` | 着陆页截图 |
| 🎬 `cli-typing.gif` | CLI 输入演示 GIF |
| 🖼️ `architecture-comic.png` | 架构漫画图 |
| 🖼️ `harness-equation.png` | Harness 公式图 |
| 🖼️ `scene-agentloop.png` | Agent Loop 场景图 |
| 🖼️ `scene-context.png` | 上下文场景图 |
| 🖼️ `scene-governance.png` | 治理场景图 |
| 🖼️ `scene-swarm.png` | 多 Agent 协作场景图 |
| 🖼️ `scene-toolkit.png` | 工具包场景图 |

---

### 3.8 📁 `docs/` — 文档

```
docs/
├── 📄 SHOWCASE.md              # 🌟 项目展示用例
└── 📁 autopilot/               # 📊 Autopilot 部署页面
    ├── 📄 index.html           #    仪表盘页面
    ├── 📄 snapshot.json        #    快照数据
    ├── 📄 .nojekyll            #    GitHub Pages 配置
    └── 📁 assets/
        ├── 📄 index-*.css      #    编译后样式
        └── 📄 index-*.js       #    编译后脚本
```

---

### 3.9 📁 `tests/` — 测试套件

项目包含完善的测试体系：

| 📊 测试套件 | 🔢 测试数量 | ✅ 状态 | 📝 说明 |
|:---:|:---:|:---:|:---|
| 🧪 单元 + 集成测试 | 114 | ✅ 全部通过 | 核心功能测试 |
| 🖥️ CLI 标志 E2E | 6 | ✅ 通过 | 真实模型调用 |
| 🔧 Harness 特性 E2E | 9 | ✅ 通过 | 重试、技能、并行、权限 |
| 🎨 React TUI E2E | 3 | ✅ 通过 | 欢迎页、对话、状态栏 |
| ⌨️ TUI 交互 E2E | 4 | ✅ 通过 | 命令、权限、快捷键 |
| 🔌 真实技能 + 插件 | 12 | ✅ 通过 | anthropics/skills + claude-code/plugins |

---

## 🔧 四、技术栈总览

### 4.1 🐍 后端技术栈

| 📦 技术 | 📝 版本要求 | 📌 用途 |
|:---:|:---:|:---|
| 🐍 **Python** | ≥ 3.10 | 主要开发语言 |
| 🤖 **anthropic** | ≥ 0.40.0 | Anthropic Claude API 客户端 |
| 🌐 **openai** | ≥ 1.0.0 | OpenAI API 客户端 |
| 🎨 **rich** | ≥ 13.0.0 | 终端富文本渲染 |
| ⌨️ **prompt-toolkit** | ≥ 3.0.0 | 命令行交互 |
| 🖥️ **textual** | ≥ 0.80.0 | TUI 框架 |
| 🚀 **typer** | ≥ 0.12.0 | CLI 框架 |
| 📊 **pydantic** | ≥ 2.0.0 | 数据验证 |
| 🌍 **httpx** | ≥ 0.27.0 | HTTP 客户端 |
| 🔌 **websockets** | ≥ 12.0 | WebSocket 支持 |
| 🌐 **mcp** | ≥ 1.0.0 | Model Context Protocol |
| 📋 **pyyaml** | ≥ 6.0 | YAML 解析 |
| ⏰ **croniter** | ≥ 2.0.0 | Cron 表达式解析 |
| 📎 **pyperclip** | ≥ 1.9.0 | 剪贴板操作 |
| 👀 **watchfiles** | ≥ 0.20.0 | 文件监控 |

### 4.2 🖥️ 前端技术栈

| 📦 技术 | 📌 用途 |
|:---:|:---|
| ⚛️ **React + Ink** | 终端 UI 框架 |
| 📘 **TypeScript** | 类型安全 |
| 🎨 **Vite** | 构建工具（Autopilot Dashboard） |

### 4.3 🔨 开发工具

| 📦 工具 | 📝 版本要求 | 📌 用途 |
|:---:|:---:|:---|
| 🧪 **pytest** | ≥ 8.0.0 | 测试框架 |
| 🔄 **pytest-asyncio** | ≥ 0.23.0 | 异步测试支持 |
| 📊 **pytest-cov** | ≥ 5.0.0 | 测试覆盖率 |
| 🧹 **ruff** | ≥ 0.5.0 | 代码格式化 & Lint |
| 🔍 **mypy** | ≥ 1.10.0 | 类型检查 |
| 🎯 **pexpect** | ≥ 4.9.0 | E2E 测试交互 |
| 🏗️ **hatchling** | — | 构建后端 |

---

## 🔌 五、Provider 兼容性

OpenHarness 支持多种 LLM 提供商：

### 5.1 🏢 内置工作流

| 🔄 工作流 | 📝 说明 | 🎯 典型后端 |
|:---|:---|:---|
| 🅰️ **Anthropic-Compatible API** | Anthropic 风格请求格式 | Claude 官方、Kimi、GLM、MiniMax |
| 🤖 **Claude Subscription** | Claude CLI 订阅桥接 | 本地 `~/.claude/.credentials.json` |
| 🟢 **OpenAI-Compatible API** | OpenAI 风格请求格式 | OpenAI、OpenRouter、DashScope、DeepSeek |
| 📦 **Codex Subscription** | Codex CLI 订阅桥接 | 本地 `~/.codex/auth.json` |
| 🐙 **GitHub Copilot** | Copilot OAuth 工作流 | GitHub Copilot 设备流登录 |

### 5.2 🌐 OpenAI 兼容 API 后端

| 🏢 后端 | 🔗 Base URL | 🎯 示例模型 |
|:---:|:---|:---|
| **OpenAI** | `api.openai.com/v1` | gpt-5.4, gpt-4.1 |
| **OpenRouter** | `openrouter.ai/api/v1` | 多供应商 |
| **阿里 DashScope** | `dashscope.aliyuncs.com/...` | qwen3.5-flash, qwen3-max |
| **DeepSeek** | `api.deepseek.com` | deepseek-chat |
| **GitHub Models** | `models.inference.ai.azure.com` | gpt-4o |
| **SiliconFlow** | `api.siliconflow.cn/v1` | DeepSeek-V3 |
| **NVIDIA NIM** | `integrate.api.nvidia.com/v1` | gpt-oss-120b |
| **Google Gemini** | `generativelanguage.googleapis.com/...` | gemini-2.5-flash |
| **Groq** | `api.groq.com/openai/v1` | llama-3.3-70b |
| **Ollama (本地)** | `localhost:11434/v1` | 任意本地模型 |

---

## 📜 六、CLI 命令速查

```
oh [选项] 命令 [参数]
```

| 🏷️ 分类 | ⌨️ 参数 | 📝 说明 |
|:---:|:---|:---|
| 📡 **会话** | `-c/--continue`, `-r/--resume`, `-n/--name` | 继续/恢复/命名会话 |
| 🤖 **模型** | `-m/--model`, `--effort`, `--max-turns` | 选择模型/努力程度/最大轮次 |
| 📤 **输出** | `-p/--print`, `--output-format` | 打印模式/输出格式 (text/json/stream-json) |
| 🛡️ **权限** | `--permission-mode`, `--dangerously-skip-permissions` | 权限模式控制 |
| 📝 **上下文** | `-s/--system-prompt`, `--append-system-prompt` | 系统提示词 |
| ⚙️ **高级** | `-d/--debug`, `--mcp-config`, `--bare` | 调试/MCP配置/精简模式 |

### 📌 子命令

| ⌨️ 命令 | 📝 说明 |
|:---|:---|
| `oh setup` | 🧙 交互式配置向导 |
| `oh provider list/use/add` | 🔌 Provider 管理 |
| `oh auth login/status` | 🔑 认证管理 |
| `oh mcp` | 🌐 MCP 服务器管理 |
| `oh plugin list/install/enable` | 🔌 插件管理 |
| `oh --dry-run` | 🔍 安全预览（不执行） |

---

## 🔄 七、版本演进

| 🏷️ 版本 | 📅 日期 | 🌟 核心特性 |
|:---:|:---:|:---|
| **v0.1.9** | 最新 | 最新版本发布 |
| **v0.1.8** | — | 功能增强与修复 |
| **v0.1.7** | 2026-04-18 | 📦 打包 & TUI 优化，安装脚本链接到 `~/.local/bin` |
| **v0.1.6** | 2026-04-10 | 🧠 自动压缩 & Markdown TUI，子进程队友模式 |
| **v0.1.5** | 2026-04-08 | 🔌 MCP HTTP 传输 & 多 Agent 轮询 |
| **v0.1.4** | 2026-04-08 | 🌙 多 Provider 认证 & Moonshot/Kimi 支持 |
| **v0.1.2** | 2026-04-06 | 🚀 统一设置流程 & ohmo 个人 Agent |
| **v0.1.0** | 2026-04-01 | 🎉 首次开源发布，完整 Harness 架构 |

---

## 📊 八、项目文件统计

| 📂 分类 | 📁 目录 | 🔢 文件数 | 📝 说明 |
|:---:|:---|:---:|:---|
| 📦 核心源码 | `src/openharness/` | **263** | Agent 框架核心（30 个子目录） |
| 🧑‍💼 个人 Agent | `ohmo/` | **18** | ohmo 应用代码（含 gateway 子模块） |
| 🖥️ 前端 TUI | `frontend/terminal/` | **25** | React/Ink 终端 UI（16 个组件） |
| 📊 仪表盘 | `autopilot-dashboard/` | **10** | Vite React 仪表盘 |
| 🧪 测试 | `tests/` | **140** | 测试套件（20+ 测试子目录） |
| 📜 脚本 | `scripts/` | **14** | 安装、E2E 测试脚本 |
| 🎨 资源 | `assets/` | **11** | 图片和 GIF |
| 📖 文档 | `docs/` | **6** | 展示和部署文档 |
| 🔄 CI/CD | `.github/workflows/` | **4** | GitHub Actions |
| 🧠 技能 | `.claude/skills/` | **5** | Claude 技能定义 |
| 📋 总计 | 全项目 | **~452** | 完整文件数 |

---

## 🏛️ 九、30 个子系统架构层级

| 🏷️ 层级 | 📁 模块 | 🔢 文件 | 📝 职责 |
|:---:|:---|:---:|:---|
| 🧠 **核心引擎** | `engine/` | 6 | Agent 循环、流式处理、成本追踪 |
| 🔌 **API 客户端** | `api/` | 9 | Anthropic/OpenAI/Copilot/Codex 多 Provider 适配 |
| 🔑 **认证** | `auth/` | 5 | OAuth、凭据存储、认证流程 |
| 🔧 **工具** | `tools/` | 43 | 43 个工具实现（文件/Shell/Web/MCP/任务/团队） |
| 📚 **技能** | `skills/` | 14 | 8 个内置技能 + 加载器/注册表 |
| 🔌 **插件** | `plugins/` | 6 | 插件安装/加载/内置插件 |
| 🛡️ **权限** | `permissions/` | 3 | 多级权限模式、路径规则 |
| ⚡ **钩子** | `hooks/` | 7 | PreToolUse/PostToolUse 生命周期事件 |
| 📦 **沙箱** | `sandbox/` | 7 | Docker 隔离执行环境 |
| 🤝 **群体协调** | `swarm/` | 11 | 多 Agent 进程内/子进程/Worktree 隔离 |
| 🎯 **协调器** | `coordinator/` | 3 | Agent 定义与协调模式 |
| 📋 **任务** | `tasks/` | 6 | 后台 Agent/Shell 任务管理 |
| 📡 **渠道** | `channels/` | 19 | 11 种 IM 平台适配器 + 事件总线 |
| 🧠 **记忆** | `memory/` | 7 | 持久化跨会话知识 |
| 📝 **提示词** | `prompts/` | 5 | 系统提示组装、CLAUDE.md 注入 |
| 🖥️ **UI** | `ui/` | 11 | React TUI + Textual TUI + 权限对话框 |
| 💬 **命令** | `commands/` | 2 | 命令注册表 |
| 🌐 **MCP** | `mcp/` | 4 | Model Context Protocol 客户端 |
| ⚙️ **配置** | `config/` | 4 | 多层配置、路径、Schema |
| 🏢 **服务** | `services/` | 10 | 压缩/Cron/LSP/OAuth/会话/Token 估算 |
| 🌉 **桥接** | `bridge/` | 5 | 会话桥接服务 |
| 🤖 **Autopilot** | `autopilot/` | 3 | 自动化服务 |
| ⌨️ **键绑定** | `keybindings/` | 5 | 自定义键绑定 |
| 🎨 **输出样式** | `output_styles/` | 2 | 输出格式加载 |
| 👤 **个性化** | `personalization/` | 4 | 用户偏好提取 |
| 📊 **状态** | `state/` | 3 | 应用状态管理 |
| 🎨 **主题** | `themes/` | 4 | 主题加载与内置主题 |
| 🔧 **工具函数** | `utils/` | 6 | 文件锁/文件系统/网络/Shell |
| 📝 **Vim** | `vim/` | 2 | Vim 模式状态转换 |
| 🎤 **语音** | `voice/` | 4 | 语音模式、流式 STT |

---

## 🏗️ 十、整体架构流程图

```
┌─────────────────────────────────────────────────────────┐
│                     👤 用户输入                          │
│              (CLI / React TUI / IM Channel)              │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              🏗️ RuntimeBundle (运行时)                   │
│    ┌──────────┐  ┌──────────┐  ┌──────────────────┐    │
│    │ ⚙️ Config│  │ 🛡️ Perms │  │ 📝 Prompt Builder│    │
│    └──────────┘  └──────────┘  └──────────────────┘    │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              🧠 Engine (Agent 引擎)                      │
│   query → stream → tool_use → execute → loop            │
└──────────────────────┬──────────────────────────────────┘
                       │
           ┌───────────┼───────────┐
           ▼           ▼           ▼
    ┌──────────┐ ┌──────────┐ ┌──────────┐
    │ 🔧 Tools │ │ 📚 Skills│ │ 🌐 MCP   │
    │  (43+)   │ │  (.md)   │ │ Protocol │
    └──────────┘ └──────────┘ └──────────┘
           │           │           │
           ▼           ▼           ▼
    ┌──────────────────────────────────────────┐
    │  📄 文件  │  🐚 Shell  │  🌍 Web  │ 📋 任务 │
    └──────────────────────────────────────────┘
```

---

## 📌 十一、关键入口文件

| 📄 文件 | 📝 说明 |
|:---|:---|
| `pyproject.toml` | 📦 项目配置、依赖、构建规则（hatchling 构建） |
| `src/openharness/__main__.py` | 🚀 `python -m openharness` 入口 |
| `src/openharness/cli.py` | 💬 CLI 主入口（`oh`/`openharness`/`openh` 命令） |
| `src/openharness/agent_loop.py` | 🔄 Agent 循环核心逻辑 |
| `src/openharness/runner.py` | 🏃 运行器 |
| `src/openharness/models.py` | 📊 核心数据模型 |
| `src/openharness/settings.py` | ⚙️ 设置管理 |
| `ohmo/__main__.py` | 🚀 `python -m ohmo` 入口 |
| `ohmo/cli.py` | 💬 ohmo CLI 入口（`ohmo` 命令） |
| `ohmo/gateway/service.py` | 🏢 ohmo 网关服务 |
| `frontend/terminal/src/App.tsx` | 🖥️ React TUI 主组件 |
| `frontend/terminal/src/index.tsx` | 🚀 前端入口 |
| `autopilot-dashboard/src/App.tsx` | 📊 仪表盘主组件 |
| `autopilot-dashboard/vite.config.ts` | ⚙️ Vite 构建配置 |
| `.github/workflows/ci.yml` | 🔄 CI 持续集成配置 |
| `.github/workflows/autopilot-*.yml` | 🤖 Autopilot 自动化工作流 |
| `scripts/install.sh` | 📜 Linux/macOS 安装脚本 |
| `scripts/install.ps1` | 📜 Windows PowerShell 安装脚本 |

---

## 🎓 十二、总结

**OpenHarness** 是一个设计精良、架构清晰的 AI Agent 开源基础设施项目，具有以下特点：

| ✅ 特点 | 📝 说明 |
|:---:|:---|
| 🏗️ **模块化架构** | 30 个子系统，职责分明，松耦合 |
| 🔌 **高度可扩展** | 工具、技能、插件三层扩展机制 |
| 🌐 **多 Provider 支持** | 10+ LLM 后端，兼容 Anthropic/OpenAI 格式 |
| 📡 **广泛 IM 集成** | 11 种 IM 渠道（飞书/Slack/Telegram/Discord/钉钉/QQ 等） |
| 🛡️ **安全治理** | 多级权限、路径规则、Docker 沙箱隔离 |
| 🤝 **多 Agent 协作** | 子 Agent 生成、团队管理、后台任务、Worktree 隔离 |
| 🖥️ **现代 TUI** | React/Ink 终端 UI + Textual TUI + Vite 仪表盘 |
| 🎤 **多模态** | 语音模式（流式 STT）+ Vim 模式 + 键绑定 |
| 🧪 **完善测试** | 140 个测试文件，114+ 单元测试 + 多套 E2E |
| 📖 **文档齐全** | 中英文 README、CHANGELOG、贡献指南、Showcase |

> 💡 **核心理念**：*"The model is the agent. The code is the harness."*  
> （模型是 Agent，代码是 Harness。）

---

<p align="center">
  <em>📊 本报告由 Qwen Code 自动生成 | 2026-07-30</em>
</p>
