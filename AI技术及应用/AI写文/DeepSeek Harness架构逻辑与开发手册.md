# DeepSeek Harness 架构逻辑与开发手册

> 本手册基于仓库当前源码与官方文档（`README.md`、`AGENTS.md`、`docs/architecture.md`、`docs/development.md`、`docs/cordis-primer.md`、`docs/testing.md`、`packages/README.md`、各核心包 README 等）整理而成，面向希望**理解、运行并二次开发** DeepSeek Harness 的工程师。
>
> 官方文档入口：[https://deepseek-harness.github.io/deepseek-harness/](https://deepseek-harness.github.io/deepseek-harness/)；仓库根目录 `AGENTS.md` 是给 AI 编码代理与贡献者的权威约定，改代码前必读。

---

## 目录

1. [项目介绍](#1-项目介绍)
2. [技术要求与环境准备](#2-技术要求与环境准备)
3. [项目大纲：仓库目录结构](#3-项目大纲仓库目录结构)
4. [项目架构：一切皆插件](#4-项目架构一切皆插件)
5. [项目运行逻辑](#5-项目运行逻辑)
6. [项目实现细节](#6-项目实现细节)
7. [测试体系](#7-测试体系)
8. [二次开发的方案与思路](#8-二次开发的方案与思路)
9. [工程规范与质量门禁](#9-工程规范与质量门禁)
10. [常见问题与排查建议](#10-常见问题与排查建议)

---

## 1. 项目介绍

### 1.1 它是什么

**DeepSeek Harness（简称 `dsh`）** 是 DeepSeek AI 开源的 **Agent Harness（智能体运行框架）**：一个把大语言模型变成"能干活的编码/操作智能体"的完整运行时。它内置了：

- 模型接入层（DeepSeek 官方适配器，可扩展任意 LLM 提供商）；
- 模型可用的工具集（文件读写编辑、Bash/PowerShell 执行、持久终端、Web 搜索与抓取、子代理委派、TODO/计划、LSP、技能加载、代码执行 PTC 模式等）;
- **事件溯源（event-sourced）的持久会话日志**——模型看到的一切都能从日志重建；
- 安全层：进程沙箱（Linux bwrap/Landlock、macOS Seatbelt、Windows ACL）、文件写入围栏、人工审批（ask-before-risky）；
- 多种产品形态：**Web UI**、**Headless 一次性 CLI**、**SDK（TypeScript / Python，JSON-RPC stdio）**、**ACP 自动化协议服务器**、**Electron 桌面应用**。

### 1.2 核心设计理念："Everything is a Plugin"

整个产品构建在 **Cordis** 插件框架之上（论文 _A Programming Paradigm for Spatiotemporal Composability_，已以源码形式 vendor 进仓库）。**不存在需要打补丁的特权内核**：模型适配器、工具注册表、会话日志、乃至 agent loop 本身全部是插件，任何一环都可以从配置文件替换。扩展 dsh 的方式是"把一个插件挂载到其他插件旁边"，所有注册都是可逆的副作用（effect），插件卸载时自动回滚。

### 1.3 项目状态与许可

- 当前处于 **Developer Preview（开发者预览）** 阶段，**会有破坏性变更**（公开 API 属于 pre-stable）；运行前请阅读 `SAFETY.md` 安全提示。
- 版本：根 `package.json` 为 `0.1.6-alpha.1`；MIT 许可证。
- 目前官方**不接受外部 Pull Request**（见 `CONTRIBUTING.md`），但强烈鼓励社区通过发布插件（GitHub topic `dsh-plugin`）、文档、Discussions 反馈等方式参与生态。官方明确表态："官方仓库的包并不天然比社区包更重要"，二次开发（fork、自有插件）是本项目预期的使用方式。

---

## 2. 技术要求与环境准备

### 2.1 运行环境要求

| 项目             | 要求                                                                                                                         |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Node.js          | `^22.19.0 \|\| >=24.0.0`（CI 覆盖 22.19 / 24 / 26）                                                                          |
| 包管理器         | pnpm（仓库通过 Corepack 钉住 `pnpm@11.7.0`，执行 `corepack enable`）                                                     |
| Git              | ≥ 2.26（安装时会配置 worktree 级 Lefthook 钩子与合并驱动）                                                                  |
| DeepSeek API Key | 可选；真实模型调用、e2e 测试、demo 需要（`DEEPSEEK_API_KEY`，可选 `DEEPSEEK_BASE_URL`；也可放仓库根 `.env`，切勿提交） |
| 操作系统         | macOS / Linux / Windows 均支持；Windows 可原生开发，也可用 WSL 2（注意：代码检出、依赖、工具链应放在同一文件系统内）         |

### 2.2 首次搭建（从源码运行）

```sh
git clone https://github.com/deepseek-ai/deepseek-harness.git
cd deepseek-harness
pnpm install        # 同时安装 worktree 级 Lefthook 钩子
pnpm run build      # 生成 lib/ 构建产物（tsc + tsdown，Host 与 Client 两个编译面）
pnpm run typecheck  # 全新克隆后先跑一次，成功即环境就绪
pnpm dsh web        # 用已构建产物启动 Web UI（默认 http://127.0.0.1:3080）
```

普通用户无需源码，直接：

```sh
npx @deepseek-ai/dsh web
```

### 2.3 语言与工具链栈

- **TypeScript（strict + noImplicitAny）+ ESM 全仓**（`"type": "module"`）；构建 = `tsc -b`（发射 `lib/types` 声明与中间 JS）+ `tsdown`（打包运行时 `lib/`）。
- **前端**：Web UI 基于 React（`packages/client/*` 的 `ui-*` 插件族 + `apps/web`），Vite 构建；桌面端 Electron（`apps/desktop`）。
- **测试**：Vitest（单元/覆盖率/e2e/快照/基准多套配置）+ Chromium 浏览器快照。
- **Lint**：oxlint；跨文件重复检测 jscpd；包发布卫生 publint。
- **Python SDK**：`python/`（客户端通过 stdio JSON-RPC 驱动打包的 `dsh --profile sdk` 运行时）。
- **原生扩展**：`native/`（`@deepseek-ai/node-addon-system`，用于沙箱等平台能力）。

---

## 3. 项目大纲：仓库目录结构

```text
deepseek-harness/
├── apps/                 # 可执行应用外壳
│   ├── cli/              # `dsh` CLI —— 唯一受支持的 Node 应用启动器（profile 启动）
│   ├── web/              # Web 前端应用（Vite/React 入口）
│   ├── desktop/          # Electron 桌面应用
│   └── desktop-host/     # 桌面宿主进程
├── packages/             # 全部 npm 工作区包，按能力族分组（packages/<group>/<pkg>）
│   ├── core/             # 产品脊柱：session、system-prompt、tools、agent、agent-loop、scope
│   ├── llm/              # LLM 能力族：抽象服务 + deepseek/pi-ai 等适配器 + retry + token-meter
│   ├── api/              # 远程 BFF：gateway、remotes、session/settings/terminal/workspace 控制器
│   ├── typert/           # 类型图生成、构件加载、运行时注册表（Host→Client RPC 的类型投影）
│   ├── session/          # 持久化数据面：格式版本、迁移链、JSONL 后端、投影、标题、遥测
│   ├── session-query/    # 会话检索：有界读取、血缘、语义过滤、SQLite 全文搜索
│   ├── shell/            # Bash/PowerShell 能力族：executor seam、local/sandbox 实现、tool-bash/tool-pwsh
│   ├── subprocess/       # 子进程管理 seam + local 提供者
│   ├── ssh/              # SSH 远程执行：配套的 fs/subprocess/sandbox 远程提供者
│   ├── terminal/         # 持久 PTY 终端
│   ├── ptc-runtime/      # PTC（Programmatic Tool Calling）代码执行运行时
│   ├── sandbox/          # 进程隔离：bwrap / Landlock / Seatbelt / Windows ACL
│   ├── fs/               # 文件系统能力族 + read/write/edit/grep/glob 等模型工具
│   ├── lsp/              # 语言服务器 seam + stdio 提供者 + lsp 工具
│   ├── skill/            # 技能加载
│   ├── web/              # Web 搜索/抓取工具
│   ├── computer-use/     # 桌面操作 provider 注册
│   ├── browser-use/      # 浏览器操作 provider 注册
│   ├── compaction/       # 上下文压缩 seam + basic 提供者 + tool-result 修剪
│   ├── context/          # 请求上下文（工作区指令、时间、引用）
│   ├── subagent/         # 子代理委派：in-process/fork/claude-code/codex/acp/dsh-sdk 提供者
│   ├── jobs/             # 通用后台任务运行时 + job_* 工具
│   ├── workflow/         # 工作流 seam + PTC 流程引擎 + workflow/ralph 工具
│   ├── webhook/          # Webhook 入站：可信规则 + 自动创建 Workspace Session
│   ├── bundle/           # `dsh --profile` 的组合包：base、web-app、headless、sdk-app、sdk-minimal、acp-app
│   ├── boot/             # 应用启动胶水（app-boot、cmdline）
│   ├── sdk/              # 进程外 SDK：JSON-RPC protocol + TS client/server
│   ├── acp/              # 自动化专用 Agent Client Protocol 服务器
│   ├── host/             # Web GUI 宿主半区：webserver、目录选择器、静态前端等
│   ├── client/           # Web GUI 浏览器半区：connection、store、locale、50+ 个 ui-* 插件
│   ├── mcp/              # 外部 MCP 服务器接入（作为原生工具暴露）
│   ├── hooks/            # Claude Code / Codex 钩子桥接与共享线协议库
│   ├── extensions/       # 运行时自修改：动态挂载/卸载模型编写的插件
│   ├── interaction/      # 人机协作面：审批 seam、权限预设、ask-user 工具、命令
│   ├── todo/ plan/ goal/ schedule/ preset/ guard/  # 各小能力域
│   ├── attachment/ spill/ storage/ workspace/ feedback/ identity/ settings/ credentials/
│   ├── experimental/     # pre-stable 原型（默认公开，含 Agent Teams 等）
│   ├── util/             # 零依赖工具（Branded<B> 品牌类型、路径、超时、留存）
│   ├── test-support/     # 测试基础设施（testkit、replay、Loader 冒烟）
│   └── runtime-diagnostics/  # 运行时不变量注册与检查
├── vendor/               # 源码级 vendor 的 Cordis 框架及其基础库（含本地修改日志）
├── native/               # node-addon-system 原生扩展源码
├── python/               # Python SDK 与运行时载体（sdk / sdk-runtime）
├── benchmarks/           # 性能门禁（会话打开、长会话浏览、终端 IO 等用户路径）
├── snapshots/            # 无密钥录制会话快照（session/sdk/acp/web 四棵树）
├── scripts/              # 门禁与生成器（run-gates.ts、verify-*、gen-*）
├── docs/                 # 全部文档（双语 .md + .zh.md + .i18n.yaml 配对）
│   ├── architecture.md   # 架构总纲（改 packages/ 前必读）
│   ├── subsystems/       # 每个子系统一页参考（60+ 页）
│   ├── cookbook/         # 逐步指南：加包/加工具/加 LLM 适配器/加设置卡片/加会话格式版本
│   └── user/             # 用户指南与插件开发教程
├── website/              # VitePress 文档站投影
├── .agents/              # Agent 工作流、技能（skills）、决策记录（notes）
└── 根级配置文件           # tsconfig.*、vitest.*、tsdown.config.ts、lefthook.yml、AGENTS.md …
```

**包命名规则**：每个 npm 包都是 `@deepseek-ai/dsh-<name>`，位于 `packages/<group>/<pkg>/`；vendored 包重新 scope 为 `@deepseek-ai/cordis` 等并 `private: true`。`@deepseek-ai/cordis` 是每个 harness 包的 peerDependency。

---

## 4. 项目架构：一切皆插件

### 4.1 分层架构总览（从底座到上层）

整个系统可以看作八个自下而上的层次：**底座框架 → 核心脊柱 → 能力接缝 → 模型工具与功能插件 → 会话数据面 → 组合装配 → 应用外壳 → 使用者**。层与层之间只允许上层依赖下层；同层组件之间通过 Cordis 服务键（`ctx.<key>`）与类型化事件通信，不直接 import 具体实现。

```mermaid
flowchart BT
    subgraph L1["① 底座层（vendor / util / native / 运行时）"]
        cordis["@deepseek-ai/cordis<br/>插件框架：Context · Service · 类型化事件<br/>fiber 生命周期 · ctx.effect 可逆注册"]
        vendorlibs["cosmokit · schemastery<br/>loader / include / group / hmr"]
        util["packages/util<br/>Branded<B> 品牌 id · 路径 · 超时 · 无损 JSON"]
        nativerun["native/ node-addon-system<br/>+ Node.js ≥22.19 / Electron"]
    end

    subgraph L2["② 核心脊柱层（packages/core + llm，一切组合都会启动）"]
        scope["scope<br/>每代理作用域注册原语"]
        session["session · ctx.sessions<br/>追加式事件日志（单一事实来源）"]
        sysprompt["system-prompt<br/>ctx.systemPrompt 提示词组装"]
        tools["tools · ctx.tools<br/>工具注册表 + 受守护执行管道"]
        agent["agent · ctx.agents<br/>Agent 接口 · 注册表 · agent/* 事件"]
        agentloop["agent-loop<br/>默认 React 循环驱动（可整体替换）"]
        llm["llm · ctx.llm<br/>消息/流词汇 + 适配器接缝"]
    end

    subgraph L3["③ 能力接缝层（Service Definition ⇄ Provider，一包一世界）"]
        seams["fs · shell · subprocess · terminal · sandbox · ssh<br/>web · subagent · compaction · ptc-runtime · jobs<br/>skill · lsp · storage · settings · credentials · approval"]
        providers["Providers：local / sandbox / ssh / stdio<br/>deepseek / pi-ai / replay 适配器 · bwrap·Landlock·Seatbelt·WinACL"]
    end

    subgraph L4["④ 模型工具与功能插件层（挂在文档化扩展点上，不改 loop）"]
        toolfamily["dsh-tool-* 家族<br/>bash · fs · web · terminal · subagent<br/>todo · skill · ask-user · run_code(PTC) · job_*"]
        features["goal · plan · schedule · guard · preset<br/>hooks(Claude Code/Codex 桥) · mcp · workflow/ralph<br/>webhook · extensions(运行时自修改) · compaction-basic"]
    end

    subgraph L5["⑤ 会话数据面（持久化与投影）"]
        persistence["session-persistence(+jsonl)<br/>代际文件 · 相邻迁移链 v0→v1→v2→v3"]
        projection["session-projection(+cache)<br/>增量折叠 · stateOf()/snapshot()"]
        query["session-query(+sqlite FTS)<br/>title · telemetry(OTel) · attachment · spill"]
    end

    subgraph L6["⑥ 组合装配层（Profile = 有序 patch 层叠）"]
        bundles["bundle：dsh-base（共享基座）<br/>web-app · headless · sdk-app · sdk-minimal · acp-app"]
        boot["boot：app-boot + cmdline<br/>Loader 挂载 · 按 inject 依赖激活 · live patch 热重载"]
        patches["profile/home cordis.patch.yml · --patch overlay<br/>（按 id 整行替换或 insert）"]
    end

    subgraph L7["⑦ 应用外壳层（唯一启动器：dsh --profile <name>）"]
        cli["apps/cli · dsh<br/>headless 一次性运行"]
        webapp["host：webserver + Typert API 网关<br/>client：connection/store + 50+ ui-* 插件 + apps/web"]
        sdkapp["sdk：JSON-RPC stdio<br/>TypeScript SDK · Python SDK(python/)"]
        acpapp["acp：自动化协议服务器"]
        desktop["desktop：Electron<br/>帧字节管道 + dsh-app:// 协议"]
    end

    users["⑧ 使用者与外部系统<br/>浏览器用户 · IDE/自动化客户端 · Webhook 事件源 · 社区插件(dsh-plugin)"]

    L1 --> L2 --> L3 --> L4
    L2 --> L5
    L3 --> L5
    L4 --> L6
    L5 --> L6
    L2 --> L6
    L6 --> L7 --> users

    cordis -.->|"每个包都是插件；<br/>注册即可逆 effect"| agentloop
    agent -.->|"扩展只依赖接口，<br/>从不依赖 agent-loop"| toolfamily
    seams -.->|"Consumer 注入接缝，<br/>Provider 可整体替换（local→ssh→沙箱）"| toolfamily
    session -.->|"模型可见 ⟺ 已记录<br/>deriveMessages() 从日志投影"| llm
    session -.-> persistence
```

各层职责与依赖纪律速览：

| 层            | 内容                                                           | 关键纪律                                                                                                              |
| ------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| ① 底座       | vendored Cordis 框架 + 基础库 + `util` 零依赖工具 + 原生扩展 | 框架层被仓库完全拥有（钉住源码副本，`vendor/README.md` 记录全部本地修改）；`scope`、`util` 位于模块图最底层防环 |
| ② 核心脊柱   | `core/` 六包 + `llm` 抽象                                  | 一切组合都启动；`agent-loop` 是 `Agent` 接口的默认实现且**可整体替换**；扩展插件只依赖 `dsh-agent` 接口   |
| ③ 能力接缝   | 各 seam 的 Service Definition 与 Provider                      | **扩展插件依赖服务定义，永不依赖具体提供者**；一次 provider 替换（local→ssh/沙箱）迁移整个执行世界             |
| ④ 工具与功能 | `dsh-tool-*` + 各功能域插件                                  | 新行为只挂文档化扩展点（`ctx.tools` 注册、`agent/*`/`tools/*` 事件）；改 `agent-loop` 本体是最后手段          |
| ⑤ 数据面     | 持久化、投影、查询、遥测                                       | 已提交代际永不改写；迁移链一步一包；写者版本常量唯一                                                                  |
| ⑥ 装配       | bundle + boot + patch 层叠                                     | profile 是唯一组合单位；任何一行配置都可被上层 patch 替换                                                             |
| ⑦ 应用外壳   | cli / web(host+client) / sdk / acp / desktop                   | `dsh` CLI 是唯一受支持的 Node 应用启动器（门禁强制）；SDK/ACP 是 profile 而非独立 bin                               |

> 精确到包的 peer 依赖图是**生成物**：`docs/module-graph.md`（`pnpm run gen-module-graph`，CI 保鲜）；服务→提供者→消费者的能力图见 `docs/capability-seams.md`。上图是按层归纳的逻辑视图。

### 4.2 Cordis 框架的五个核心概念

理解 dsh 前必须先理解 Cordis（详见 `docs/cordis-primer.md`）：

1. **插件是实现 Service 的对象**——要么是带 `name`/`inject`/`Config`/`apply(ctx)` 的函数式插件，要么是 Cordis `Service` 子类（默认导出服务类）。
2. **Context 是服务仓库**——服务占据稳定的 `ctx.<key>`（如 `ctx.tools`、`ctx.llm`、`ctx.sessions`）；其他插件按键查找服务，而不是导入具体实现。
3. **`inject` 声明服务依赖**——加载顺序由服务需求表达，而非手工启动排序。
4. **类型化事件通信**——通过 TypeScript 声明合并（declaration merging）扩展事件表；按语义选择五种派发模式：

| 模式          | 是否 await | 派发顺序                   | 有返回值 | 典型用途                                                                         |
| ------------- | ---------- | -------------------------- | -------- | -------------------------------------------------------------------------------- |
| `emit`      | 否         | 注册序观察                 | 无       | 通知                                                                             |
| `waterfall` | 否         | 注册序环绕中间件           | 有       | 拦截/改写/否决（**监听器必须调用 `next()` 才会向下委托**；不调用即短路） |
| `parallel`  | 是         | 并行                       | 无       | 扇出（如 `session/flush`）                                                     |
| `serial`    | 是         | 注册序                     | 有       | 有序初始化（如 `agent/created`）                                               |
| `bail`      | 否         | 注册序直到有人给出 bail 值 | 有       | 首个决策生效                                                                     |

5. **注册即可逆副作用**——提示词分节、工具 schema、适配器、监听器都通过 `ctx.effect()` / `ctx.on()` 安装，热重载与卸载时确定性回滚。每个注册表贡献必须证明"可处置"（HMR 安全测试）。

### 4.3 Profile 与 Bundle：运行时的组装方式

运行中的 `dsh` 是一棵**在启动时按序叠加各层 patch 组合出来的插件树**：

- **Profile（配置档）**：存放在 Harness home（`$DSH_HOME/profiles/<name>`）的具名组合。其 `package.json` 的 `dsh.profile.bundles` 列出叠加的组合包，目录里还放树外插件依赖与用户自己的 `cordis.patch.yml`。随发行版交付的模板：`web`、`headless`、`sdk`、`sdk-minimal`、`acp`（`desktop` 名称保留给 Electron）。
- **Bundle（组合包）**：Cordis 配置行及其挂载代码的分发格式，本质是一个静态 patch 文档（`cordis.patch.yml` 的 `insert` 列表），插入的行始终可被更上层 patch。
- **层级顺序**：空条目列表 ← 各 bundle（按 profile 声明顺序）← profile 的 `cordis.patch.yml` ← home 级 `$DSH_HOME/cordis.patch.yml` ← 命令行 `--patch` overlay。patch 按 id 定位行并**整体替换其 config**（不是合并），或插入新行。
- **共享基座**：`dsh-base` 是 `web`/`headless`/`sdk`/`acp` 的公共第一层（模型适配器、全套工具、持久化、沙箱与审批策略、设置、凭据、遥测）；`dsh-web-app`/`dsh-headless`/`dsh-sdk-app`/`dsh-acp-app` 分别追加各形态应用；`dsh-sdk-minimal` 是刻意例外——单 bundle 拥有完整显式 SDK 树，不叠加 `dsh-base`。
- **热重载**：自定义 profile 与 `web` 默认 `patchReload: live`（watch patch 文件）；`headless`/`sdk`/`acp` 只在启动时应用一次。
- 用 `dsh --profile web --dump-config` 可以打印你机器上实际组装出的整棵配置树——**其中任何一行都能被你自己的 patch 替换**。

### 4.4 应用启动模型

`dsh` CLI（`apps/cli`）是**唯一受支持的 Node 应用启动器**；包级 bin、demo、SDK argv 逃逸都被门禁脚本 `verify-application-entrypoints` 禁止。所有形态都是"profile + 有序 patch"：

```text
dsh web                     # = --profile web，Web UI
dsh --profile headless "任务"  # 一次性运行，打印最终回答后退出
dsh --profile sdk           # JSON-RPC stdio，服务 SDK 客户端（TS/Python）
dsh --profile sdk-minimal   # 独立最小 SDK 树
dsh --profile acp           # Agent Client Protocol 自动化服务器
dsh plugin --profile <name> add <pkg>   # 通过 pnpm 管理 profile 的树外插件
```

**Electron 桌面应用**：把精确版本的 dsh 运行时打包进签名资源；Electron 启动私有 Desktop Host 包，加载打包的后端与匹配的前端图；一元 RPC、Remote 流与版本匹配的客户端资产走**带版本帧的字节管道**（Node IPC 仅用于生命周期控制），经安全的 `dsh-app://` 协议到达渲染进程——桌面组合不开任何 Web 服务器或回环端口。

**Python SDK**：同一套应用架构。运行时 wheel 把 `dsh` CLI 打包为平台专属包，客户端默认启动 `dsh --profile sdk` 并显式选择 Harness home；最小示例选 `sdk-minimal`。

### 4.5 能力接缝（Capability Seam）：可替换性的三角色模型

**seam（接缝）= 一个可替换能力，由三种角色组成**：

- **Service Definition（服务定义）**：拥有 `ctx.<key>` 与词汇类型的 Cordis `Service`（抽象类或具体注册表，从不用裸 `interface`）；
- **Service Provider（服务提供者）**：一个或多个实现；
- **Consumer（消费者）**：注入该服务的调用方，通常是模型工具。

角色可独立演进时分包，但 seam 永远是完整三角色，缺一不成立。经典模板是 shell 三件套：`dsh-shell`（定义）/ `dsh-bash-local`、`dsh-bash-sandbox`（提供者）/ `dsh-tool-bash`（消费者）。

**接缝的威力**：文件系统与子进程提供者共享一个执行世界——把它们指向远程 SSH/沙箱，Bash、PTY、LSP 全部随之迁移，无需任何 fork。同理，子代理提供者可以从"进程内新子代理"换成"委派给另一个产品（Claude Code/Codex/ACP）的一轮对话"。

仓库中主要接缝一览（`ctx.<key>`）：

| Seam                 | 键                                                                               | 典型提供者                                           | 典型消费者             |
| -------------------- | -------------------------------------------------------------------------------- | ---------------------------------------------------- | ---------------------- |
| LLM 适配注册表       | `ctx.llm`                                                                      | `llm-deepseek`、`llm-pi-ai`、`llm-replay`      | agent-loop、compaction |
| 工具注册表与执行管道 | `ctx.tools`                                                                    | 全部 `dsh-tool-*`                                  | agent-loop             |
| 会话日志存储         | `ctx.sessions`                                                                 | core/session                                         | 一切                   |
| 会话持久化           | `ctx.sessionPersistence`                                                       | `session-persistence-jsonl`                        | agent-loop             |
| Bash 执行            | `ctx.shell`                                                                    | `bash-local`、`bash-sandbox`、`pwsh-local`     | tool-bash              |
| 子进程               | `ctx.subprocess`                                                               | `subprocess-local`、`subprocess-ssh`             | shell、terminal、lsp   |
| 文件系统             | `ctx.fs`                                                                       | `fs-local`、`fs-sandbox`、`fs-ssh`             | tool-fs                |
| 持久终端             | `ctx.terminals`                                                                | `terminal-bash`                                    | tool-terminal          |
| 沙箱                 | `ctx.sandbox`                                                                  | `sandbox-local`（bwrap/Landlock/Seatbelt/Win ACL） | bash-sandbox           |
| Web 访问             | `ctx.web`(runtime)                                                             | 搜索/抓取提供者                                      | tool-web               |
| 子代理               | `ctx.subagents`                                                                | in-process/fork/dsh-sdk/claude-code/codex/acp        | tool-subagent          |
| 压缩                 | `ctx.compaction`                                                               | `compaction-basic`                                 | pre-step 压力检测      |
| PTC 执行             | `ctx.ptcRuntime`                                                               | `ptc-runtime-node`（沙箱 Node）、python 实验版     | run_code               |
| 审批                 | `ctx.approval`                                                                 | `user-approval` + 权限预设                         | 工具管道 ask 分支      |
| 设置/凭据/存储/遥测  | `ctx.settings`、`ctx.credentials`、`ctx.storage`、`ctx.sessionTelemetry` | 各自 file/env/json/sqlite/otel 提供者                | 全域                   |

完整的生成版能力图见 `docs/capability-seams.md`，模块依赖图见 `docs/module-graph.md`（均由脚本生成、CI 保鲜）。

### 4.6 核心脊柱包（`packages/core`）

| 包                     | 拥有                                                             | `ctx` 键           |
| ---------------------- | ---------------------------------------------------------------- | -------------------- |
| `core/session`       | 追加式 `SessionEvent` 日志与内存存储——**单一事实来源** | `ctx.sessions`     |
| `core/system-prompt` | 提示词分节与工具 schema 组装                                     | `ctx.systemPrompt` |
| `core/tools`         | 作用域工具注册表与受守护的执行管道                               | `ctx.tools`        |
| `core/agent`         | `Agent` 公共接口、活注册表、发起者作用域、`agent/*` 事件词汇 | `ctx.agents`       |
| `core/agent-loop`    | `Agent` 接口的默认具体驱动（React 循环）                       | `ctx.agentLoop`    |
| `core/scope`         | 每代理作用域注册原语（无服务键的纯库，位于模块图底层防环）       | —                   |

依赖纪律：**扩展插件依赖 `dsh-agent`（接口），永远不依赖 `dsh-agent-loop`（实现）**，从而 loop 保持可替换。`agent-loop` 把自己注册为 `ctx.agents` 上的 `AgentFactory`，消费者只用 `ctx.agents.create()/resume()`。

### 4.7 事件分类学：新行为挂在哪

事件是扩展点，选对域是大多数改动的第一步决策：

- **Session events（持久事实）**：追加进日志并经 `session/event` 广播；用于必须跨重载存活的事实（`turn/start`、`user/message`、`assistant/message`、`tool/call`、`tool/result`、`request/header`…）。
- **Agent events（`agent/*`，活体协调）**：携带活 `Agent`；用于观察/拦截进行中的工作（`agent/created`、`agent/pre-step`、`agent/request`、`agent/assistant-stream`、`agent/request-error`、`agent/turn-stopping`、`agent/inbox/*`、`agent/status`）。
- **Capability events（能力域）**：把策略与适配器挂到接缝上而不导入 loop（`fs/*`、`tools/*`、`llm/stream`、`system-prompt/assemble`、`telemetry/*`）。

SDK/UI 消费准则：**可回放的转录数据消费 `session/event`；`agent/*` 是队列/状态、提示拦截、请求构造、转向（steering）、续跑与错误的活体协调 API。**

### 4.8 Web GUI 的 Host/Client 双半架构

- **Host 半区**（`packages/host`、`packages/api`）：HTTP 路由服务器（`ctx.webserver`）+ Typert API 网关。业务服务用 `@Remote`/`@RemoteScope` 装饰器声明可被浏览器调用的方法，**构建期**由 Typert 生成器从 Host `ts.Program` 严格分析并生成 Host 描述符与 Client 类型/运行时贡献。
- **Client 半区**（`packages/client`、`apps/web`）：`connection`（RPC/流通道）、`api-remotes/client`（显式选择并挂载生成的 `/remote` 贡献到 `ctx.remote.<namespace>`）、`store`、`locale`，以及 50+ 个 `ui-*` 插件（chat、conversation、settings、sidebar、approval、plan、goal、jobs、terminal……）。UI 插件在**浏览器侧也是一棵 Cordis 插件树**（`WebBootGraph`），通过 Slots 机制做类型化组合。
- 客户端 UI 文案强制走 locale 字典（`verify-client-ui-i18n` 门禁拒绝硬编码文案）。
- Host 与 Client 是两个隔离的 TypeScript 聚合工程（`tsconfig.host.json` / `tsconfig.client.json`），因为两侧都对 Cordis `Context` 接口做声明合并——同一程序看到两侧合并会冲突。

---

## 5. 项目运行逻辑

### 5.1 启动流程（以 `dsh web` 为例）

```text
dsh web
 └─ apps/cli/src/bin.ts：解析启动器自身 flag，选定 profile=web
     └─ packages/boot/app-boot：
         1. 解析 $DSH_HOME/profiles/web/package.json（首次使用从模板自动初始化）
         2. 按序组装 Cordis 条目列表：
            dsh-base patch → dsh-web-app patch → profile patch → home patch → --patch
         3. 交给 vendored Loader（@deepseek-ai/cordis-plugin-loader + include）挂载插件树
         4. Cordis 按 inject 依赖关系激活各插件；注册即 effect
         5. webserver 起 HTTP；前端静态资源经 index tap 提供；浏览器加载 Client 插件树
```

### 5.2 Agent 生命周期：turn / step / round

术语（`docs/glossary.md`）：

- **step（步）**：一次模型请求 + 该响应触发的全部工具执行。
- **turn（轮）**：对已接纳输入的一次完整排空，包含零个或多个 step；在首个输入被认领前开启，在无任何欠账时关闭。
- **round（回合）**：包含一个 turn 的外层策略迭代（如 goal round、Ralph 的一次全新子代理尝试）。

核心循环（`docs/architecture.md` Turn flow 与 `docs/agent-lifecycle.md` 时序图）：

```mermaid
sequenceDiagram
  participant U as 用户/插件
  participant A as Agent(inbox)
  participant D as Driver(agent-loop)
  participant S as ctx.systemPrompt
  participant L as ctx.llm
  participant T as ctx.tools
  participant Log as Session 日志

  U->>A: followup()/steer()/inject()
  A->>D: 唤醒驱动
  D->>Log: turn/start
  D->>D: 认领 next-step 输入 + 一条排队消息
  D->>S: system-prompt/assemble (waterfall)
  D->>D: agent/pre-step (waterfall)：接纳/改写/拒绝
  alt 拒绝或首批为空
    D->>Log: turn/end（不开 step）
  else 接纳
    D->>Log: step/start
    D->>D: agent/request (waterfall) → ctx.llm.prepareCall()
    D->>Log: system/message（按节点调和提示词）
    D->>Log: user/message（仅首次尝试追加）
    D->>Log: request/header + request/context（按需）
    D->>D: 从日志 deriveMessages() 并冻结请求
    D->>L: 经 llm/stream (waterfall) 流式调用
    L-->>D: StreamChunk*（同时发 agent/assistant-stream 活帧）
    D->>Log: assistant/message（成功）或 assistant/attempt（失败/重试/取消）
    loop 工具调用（并行池 + 独占屏障）
      D->>Log: tool/call
      D->>T: tools/pre-execute → guards → tools/execute → execute() → tools/post-execute
      D->>Log: tool/result
    end
    D->>Log: step/end
    Note over D: 工具欠下一次请求，或 next-step 输入到达 → 认领 → 下一 step
    D->>D: agent/turn-stopping (serial 终检)
    D->>Log: turn/end
  end
```

关键行为约定：

1. **输入只有一个入口——inbox**。`followup()` 排队一个普通后续 turn；`steer()` 插入下一 step 的转向消息；`inject()` 注入持久上下文（不唤醒，等下一条唤醒消息一起进入）。三者都是统一 `send(message, target, wakeup)` 的固定预设别名。
2. **`agent/pre-step` 决定接纳哪些输入**：监听器可改写或拒绝已认领消息；被拒绝或首次认领即空的 turn 直接以持久 `turn/end` 关闭而不开 step。enter 决策可声明 `startsRequestSeries` 强制新请求系列。
3. **请求构造与取消**：`agent/request` waterfall 与 `prepareCall()` 两个异步阶段中发生取消，则 system 与 users 都不提交。每次尝试同步调和同一份渲染后的组装；**重试不重复组装、不重复 pre-step、不重复用户接纳**。
4. **系统提示词是 surface node 0**：提示词只以 `system/message` 历史事件存在；空渲染会清空所有活动系统节点（保证没有旧提示词仍对模型可见）；支持缓存前缀后追加更新（capable 路由）或首节点合并（incapable 路由/新系列）。
5. **失败与恢复**：适配器终态失败进入 `agent/request-error` waterfall，处理者可返回 `{ kind: 'retry' }`（短路，不调 `next()`）；压缩插件正是在 pre-step 做压力检测、在 request-error 做规范上下文溢出恢复。中间件/工具/扩展的异常则直接关闭 turn（**插件失败结束 turn，不结束 loop**）。取消后未派发的工具调用得到合成的 `tool/call` + `ABORTED_BEFORE_DISPATCH` 结果对。
6. **工具调度**：并行安全的调用在 `maxParallelToolCalls`（默认 10）的有界滚动池内并发；独占（exclusive）调用作为排序屏障单独运行。

### 5.3 会话日志：模型可见 ⟺ 已记录

会话日志是模型所见上下文的唯一来源，`deriveMessages()` 从中投影模型历史。核心不变量：**任何到达模型请求的内容必须能从日志重建**（有运行时不变量断言此点）；新增模型可见输入必须新增一个 session 事件。

- 四类 **surface 事件**（`system/message`、`user/message`、`assistant/message`、`tool/result`）构成模型可见表面，携带 `surfaceOp`（append 或带 `startSeq/endSeq` 的 replace）；其余事件是 log-only（如 `assistant/attempt` 保留失败/重试/取消的尝试流，不进入模型历史）。
- **每条 `assistant/message` 内嵌产生它的精确压缩计时流**，因此回放、fork、转录、遥测、持久化全部从持久事件派生；活 UI 增量来自 `agent/assistant-stream` 活帧。
- 插件若改变既有消息内容，必须通过 `@messageProjection` 声明并注册**纯消息投影**（`ctx.sessions.registerMessageProjection()`）。
- **投影接缝** `ctx.sessionProjections`：注册单元增量折叠已提交事件，宿主消费者用 `stateOf()` 读取类型化状态，载体用 `snapshot()` 批量裁剪客户端视图。
- **请求头** `request/header` 存储非历史请求信封的完整规范快照（reason：`initial`/`resume`/`change`/`series`），`foldRequestHeader()` 选最新快照即可精确重建每次请求——**每个对话请求都是日志的纯函数**。
- 序列号类型：`SessionSeq`（既有事件/水位）与 `SessionLogOffset`（间隙/前缀长/读边界）是品牌化数值类型。

### 5.4 持久化与格式迁移

- `ctx.sessionPersistence` 接缝；JSONL 提供者拥有物理分帧、zstd 压缩、代际选择与独占发布：v0 用 `session.jsonl[.zstd]`，v1+ 用小写 `session.vN.jsonl[.zstd]`。
- **已提交的代际永不重命名/覆盖/删除**；写打开时先编码、校验、再在源文件旁**独占发布**版本命名的后继代际。相邻迁移包各拥有一个 `vN → vN+1` 步骤（`session-format-v0-to-v1`、`v1-to-v2`、`v2-to-v3`），open 时一次性解码组合静态迁移链。
- 写者版本常量 `SESSION_FORMAT_VERSION`（`packages/core/session/src/types.ts`）是唯一手工维护的当前版本；发布记录见 `docs/session-format-status.md`（当前最新发布 v3）。只有**结构性**格式变更才 bump 版本；`SessionEventMap` 成员默认"读取时必需"，未知事件类型拒绝日志，除非事件信封带 `ignorable: true`。

### 5.5 工具执行管道

`docs/tool-execution-pipeline.md` 的完整流程（策略、钩子、沙箱、文件守卫、结果改写、终审观察、UI 渲染都无需改 loop）：

```text
assistant 消息含 tool-call
 → session 事件 tool/call（执行前先记录）
 → UI pending 卡片 presentCall(args)
 → tools/pre-execute waterfall（钩子/权限/沙箱策略；allow | deny | ask）
    ask → ctx.approval 一次性询问（缺席或无法回答 = 拒绝）
 → 已注册的单调 guard（最终否决，后续监听器不可翻转）
 → tools/execute waterfall（环绕派发：超时/重试/指标；唯一可替换 exec.signal 的层）
 → 工具 execute() 体（tool-fs 变更额外过 fs/write-intent / fs/edit-intent 门）
 → tools/post-execute waterfall（接纳/阻断/替换结果/附加上下文）
 → 注册表外层规范化（快照失败 → isError）
 → ToolDefinition.finalizeContent（最后一个纯内容不变量）
 → tools/result 同步通知（冻结的权威结果，只可观察）
 → session 事件 tool/result（唯一面向模型的结果）
 → UI 完成卡片 presentResult(args, result)
```

**PTC 模式（Programmatic Tool Calling）**：`ctx.tools` 的 `mode` 配置决定模型看到什么——`native`（全部工具 schema）、`ptc`（只暴露 `run_code` + 生成的 SDK）、`both`。PTC 下模型写程序 `await tools.<name>(args)`，子调用携带父 token、重新进入正常管道、记录 `tool/ptc-dispatch`，由 `ctx.ptcRuntime`（沙箱 Node）执行——大幅节省多工具任务的 token。

### 5.6 Web GUI 数据通路

浏览器与 Host 之间的三条通路：会话事件/增量走 `session/page`+`session/follow` 流；业务调用走 Typert Remote（`@Remote` 方法 → 生成的描述符 → `/api` 路由 → `ctx.typertGateway` 解析查找参数（如 `Agent` → `agentId` 线上字段）→ 调活 Cordis 服务）；客户端状态经 `ctx.remote.<namespace>` 的具体函数（非 Proxy）。工具卡片在 Web 端**不消费** Host 的 `presentCall/presentResult`，而是由 Client 插件从原始 `tool/call`/`tool/result` 事件与持久化的 `result.meta` 派生组件 props。

---

## 6. 项目实现细节

### 6.1 关键源码地图（agent-loop）

`packages/core/agent-loop/src/`：

| 文件                   | 职责                                                                         |
| ---------------------- | ---------------------------------------------------------------------------- |
| `index.ts`           | 插件入口：`AgentLoop` 服务、Config schema、声明式 agent 启动、factory 注册 |
| `agent.ts`           | 具体驱动 `ReactLoopAgent`：inbox、turn/step 状态机、取消                   |
| `inbox.ts`           | 包内 `ReactLoopInbox`：持久投影、结构化命令、loop 专用认领态               |
| `tool-calls.ts`      | 工具调度：独占屏障 + 有界并行池                                              |
| `runtime-context.ts` | 每 step 的运行时上下文快照                                                   |
| `invariant.ts`       | 不变量伴生：从会话日志重建请求                                               |

**创建与拆除是一个回滚覆盖的事务**：构造私有 session/agent/scoped context → await 可选 `setup` → 双注册表进入 → 公告 `session/created` → await 串行 `agent/created` → 释放排队输入。任何一步失败或属主处置都回滚已备资源。拆除顺序：停止并排空驱动 → 解开作用域 → 关闭会话写路径 → detach agent → detach session；每个 detach 绑定精确进入的对象，陈旧 disposer 无法移除后来的同 id 替换者。

**持久化集成**：loop 是会话写句柄的生产获取点。`create` 调 `persistence.create(header)` 先取得写所有权再发布；`resume` 调 `persistence.open(id, 'write')` 排除同 id 并发 resume，并为崩溃于 turn 中途的日志追加 `interruptedTurnClosers`。发布后，后端把该会话的 `session/event` 批次、`session/flush` 屏障、`session/disposed` 退役路由进活动写句柄。

### 6.2 作用域（scope）系统

`packages/core/scope` 提供无依赖的 `createScope`/`scopeOf`/`scopeTarget` 原语：

- 每个贡献要么**全局**（所有 agent 可见），要么**作用域化**（由一个 scope key——按对象同一性比较，惯例是活 agent 本身——拥有）。
- `agent.ctx` 是代理的作用域上下文：经它注册的内容既是 scope 可见又是 scope 生命周期；作用域**平坦不继承**（子代理不继承父作用域注册，父子关系用 lineage 数据表达）。
- **遮蔽（shadowing）**：作用域工具/分节/变量按"最具体者胜"替换同名全局项——这是每代理人格与每代理工具变体的机制。
- **限制（restriction）**：`ctx.tools.restrict()` 对单个 scope 过滤全局工具集（交集复合）；被滤掉的工具从提示词消失**且**拒绝执行，与不存在不可区分。
- **setup 窗口**：`CreateAgentOptions.setup(agentCtx, agent)` 在 scope 与 agent 对象已存在、但尚未发布/`agent/created`/首次组装提示词之前运行——只做注册，不驱动 agent。

### 6.3 LLM 词汇与适配器契约

`packages/llm/llm` 声明整个会话词汇（详见 `docs/subsystems/llm-streaming.md`）：

- `Message` = 不可变的 `{ id: MessageId, role, content: ContentBlock[], source }`；内容块是**合并可扩展映射** `ContentBlockMap`（text/reasoning/image/file/tool-call/tool-result）——新增模态必须同时具备适配器、UI、压缩、持久回放支持。
- `MessageSource` 也是合并可扩展和类型（user/plugin/model/tool），生产者身份与呈现形式（form）相互独立。
- 适配器实现 `LlmAdapter` 契约（`prepareCall` 解析路由与默认值、流式返回 `StreamChunk` 协议），注册到 `ctx.llm`；`llm-replay` 用于无密钥快照回放；`deepseek-llm-api-extensions` 承载官方 DeepSeek 请求线扩展。
- 助手消息携带 `AssistantProviderMetadata`（provider/model/replayState），支持跨适配器回放语义。

### 6.4 工具定义的类型化契约

`defineTool`（`docs/cookbook/adding-a-tool.md` 是权威参考）：

- `parameters` 用统一 schema DSL（string/number/integer/boolean/null/array/object/json/oneOf），执行前自动校验模型生成的 `arguments`，`execute(args, exec)` 的 args 获得精确推断类型（16 层容器内保真）。
- `output.schema` 声明**唯一规范 JSON 值**；注册表把它无损快照、校验、冻结后交给 `output.render(args, value)` 生成面向模型的内容块。禁止从 execute 直接返回内容块或让调用方解析散文。
- 执行身份受保护：`callId`、`name`、`arguments`、`agent`、`token`、`signal` 全程不可变；只有 around-dispatch 包装器拿到可变视图（可换 `exec.signal` 施加倍增期限）。
- UI 呈现是独立关注点：`presentCall`/`presentResult` 返回 `card` 标签的渲染意图联合（generic/terminal/diff/read/search/web），**必须是纯函数**（无 I/O、无时钟、无会话状态），因为它们在实时流与日志回放两侧运行；可回放的卡片事实经 `output.presentationMeta` 持久化在 `result.meta`。
- 长任务：经 `ctx.jobs.start()` 注册后台作业，返回 `{ kind: 'background', jobId }` 规范句柄；发布 id 后使用任务自有取消信号而非 `exec.signal`。
- 策略不进工具本体：可重排策略走 `tools/pre-execute`，单调终裁走 `ctx.tools.guard()`，环绕期限/重试走 `tools/execute`，结果改写走 `tools/post-execute`，只读审计走 `tools/result`。

### 6.5 沙箱与安全

- `ctx.sandbox` 接缝 + `sandbox-local`：Linux bubblewrap/Landlock、macOS Seatbelt、Windows ACL 受限令牌 runner。消费者在 spawn 前包装 argv（`ConfinedArgv`），失败**fail-closed**。
- `dsh-bash-sandbox` / `fs-sandbox`：默认基座里 shell 与文件写入都走沙箱化提供者；**再叠加非沙箱 `fs-local` 会双注册 `ctx.fs` 导致 profile 加载失败**（刻意的单一写入路径设计）。
- `ctx.approval` 一次性审批 + 权限预设（`permission-presets`）：默认策略把文件写入围栏在工作区内、风险操作先问人；Web fetch 免每次审批但提供者拒绝非公网目标。
- `dsh-guard`：循环卫生守卫（重复调用提醒 + `tools/execute` 期限强制）。

### 6.6 会话数据面与查询

`packages/session*` 家族：格式目录生成器、三个相邻迁移包、JSONL 持久化、投影与投影缓存、OTel 遥测（默认 `FEEDBACK_ONLY`）、DeepSeek 会话日志贡献者、LLM 标题提供者（first-prompt / all-prompts 两种）、turn outline、统计。`session-query` 提供逻辑语料、有界精确事件读、血缘追踪、语义过滤与 SQLite FTS。

### 6.7 Typert：构建期类型投影

`packages/typert`（generator/loader/registry/protocol）在 **Host tsdown 阶段**从 `tsconfig.host.json` 的 `ts.Program` 严格分析 `@Remote` 签名、类型图、查找表与作用域 Context，生成 Host 反射构件与 Host-for-Client Remote 投影；Client 侧 `api-remotes` 组合挂载这些贡献。这就是"业务服务在 Host 声明方法、浏览器拿到类型安全的调用桩"的机制，也是仓库必须区分 Host/Client 两个编译聚合的原因。

### 6.8 不变量与运行时诊断

每个包可在 `./invariant` 发布**自有关系的运行时检查**（如 session 包的 seq 连续性、turn/step 包裹、tool call/result 配对；agent-loop 的"请求可从日志重建"）。纪律：**只有当独立观察可能分歧时才发布 `./invariant`**；空安装器、仅检查服务存在性的"不变量"无效，`verify-package-invariants` 门禁强制。

### 6.9 Vendored Cordis 与本地修改

`vendor/` 是 Cordis 框架（cordis、loader、include、group、timer、hmr、logger-console）与基础库（cosmokit、schemastery）的**钉住源码副本**，重新 scope 为 `@deepseek-ai/*`。`vendor/README.md` 维护穷尽的本地修改日志（fiber 生命周期加固、include 的补丁语义导出与持久防抖写入、loader 的 `disabled: !!js` 插值与运行时形状探测等 19 项），更新须走同步流程并重放修改日志。

---

## 7. 测试体系

`docs/testing.md` 定义分层（全部命令见根 `AGENTS.md` / `package.json`）：

| 层             | 命令                                                                                 | 说明                                                                                                                        |
| -------------- | ------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------- |
| 单元           | `pnpm run test`                                                                    | Vitest；测试与代码同域（包级 `tests/`，不是 `src/__tests__/`）；每个注册表必须有 HMR 安全测试（处置 fiber → 断言清除） |
| 覆盖率门禁     | `pnpm run test:coverage`                                                           | **CI 的门禁是它而非 test**：`packages/*/*/src` 逐文件 100%；未覆盖行通常意味着该删的死代码                          |
| 真实 API e2e   | `pnpm run test:e2e`                                                                | 对真实模型跑；无 `DEEPSEEK_API_KEY` 自动跳过。"我们是 DeepSeek——不要省真实 API 测试"                                    |
| 期望输出       | `pnpm run test:expected`                                                           | 无密钥的组装级 CLI/进程期望（`*.expected.e2e.ts`）                                                                        |
| 快照           | `pnpm run test:snapshot`                                                           | 录制会话经发行 profile 回放；`record` 重录（需 key）、`refresh` 刷新                                                    |
| Web 浏览器快照 | `pnpm run test:web`                                                                | Chromium 比对 `snapshots/web/` 与 UI 期望输出；CI 强制只读回放                                                            |
| 性能基准       | `pnpm run test:bench`                                                              | `benchmarks/` 用户路径门禁（时间/堆/伸缩预算），计时跑在纯 Node                                                           |
| 静态/文档/卫生 | `doc-sync`、`hygiene`、`constraints`、`duplication`、`lint`、`typecheck` | 详见第 9 节                                                                                                                 |

关键纪律：

- **凡非平凡的模型可见/产品用户可见变更，同一 PR 必须新增或更新一个无密钥录制会话快照**；agent-loop、会话生命周期、`SessionEventMap` 变更还必须同时更新 TypeScript 与 Python 两个 SDK 的期望输出。
- 优先真实实现而非 mock：只 mock 昂贵或不确定的边界（LLM 适配器、网络、时钟），下游全部保持真实。
- **验证世界而非自述**：e2e 断言要重新执行命令或外部重读文件；对 agent 自己的输出做关键词探测会让"作弊的 agent"通过。
- spec 在 fork worker 中并发执行且共享主机：端口、路径、子进程都要在 teardown 中自持；只在单独运行时通过的 spec 是 spec 的缺陷。
- 测试解析一律走**源码面**（tsconfig `paths` → `src`）；消费构建产物的门禁必须显式声明依赖 `lib/`。

---

## 8. 二次开发的方案与思路

官方立场：本仓库是"一个想法、一个官方展示、灵感来源，而不是强制规范"——官方明确鼓励社区按自己的方向做产品，二次开发（配置定制、插件、fork、自有发行版）正是这个项目预期的使用方式。本章先从**产品与应用**的角度回答"能做什么、怎么选形态"，再给出四条由浅入深的技术路线与产品化落地建议。

### 8.1 产品视角：dsh 能帮你做什么

dsh 不是一个"聊天机器人框架"，而是一个**已经能读写文件、执行命令、上网检索、委派子任务、被人工审批约束、且全程可回放的智能体运行时**。这意味着大量产品的"最后一公里"（工具执行、安全围栏、会话持久化、前端）它已经替你做完，你要补的往往只是**领域知识 + 领域工具 + 你自己的产品外壳**。典型产品机会：

| 产品方向                                                          | 产品描述                                                                  | 主要复用的 dsh 能力                                                                                                   | 建议技术路线                                               |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| **企业内部编码/运维 Agent 平台**                            | 给团队一个带审批、可审计的"AI 同事"：修 bug、跑测试、写周报、处理告警工单 | Web UI 多会话、沙箱执行、审批与权限预设、会话持久化与检索、OTel 遥测                                                  | 路线一（profile 定制）→ 路线二（接入内部系统的工具插件）  |
| **垂直领域智能体**（法律、金融、数据分析、客服运营）        | 领域工具 + 领域提示词 + 合规围栏的专业助手                                | 系统提示分节、`ctx.tools` 领域工具、`tools/pre-execute` 合规门、技能（skill）加载、preset 按会话换人格            | 路线二（工具/钩子/技能插件）                               |
| **CI/CD 与事件驱动自动化**                                  | GitHub Issue/Webhook 进来，自动开一个会话修代码、发 PR、回报结果          | webhook 入站 + Workspace Session、headless 一次性运行、hooks 桥（复用 Claude Code/Codex 钩子配置）、goal/ralph 长任务 | 路线一 + 路线二（webhook 规则、自定义工具）                |
| **自有品牌的桌面 AI 助手**                                  | 白牌 Electron 应用：本地文件助手、个人知识库操作器                        | desktop 应用形态（无网络端口、帧管道 IPC）、沙箱、目录选择器 UI                                                       | 路线四（参照 `apps/desktop` 做自有壳）                   |
| **把 Agent 能力嵌入你的 SaaS/App**                          | 你的产品后端里"长出"一个会干活的 agent，而不是只做对话                    | TS/Python SDK（JSON-RPC stdio）、`sdk-minimal` 最小受控树、session-query 检索                                       | 路线四（SDK 嵌入）→ 需要时路线二                          |
| **IDE / 编辑器 / 自有前端集成**                             | 在自己的编辑器、Web 控制台、微信小程序后台里驱动 agent                    | ACP 自动化协议、SDK、`session/event` 流 + Remote 网关（自建 UI 只消费事件流）                                       | 路线二（协议桥/`ConversationNodeDefinition`）或 SDK 直连 |
| **多模型/私有化推理产品**                                   | 接自有推理集群、国产模型、OpenAI 兼容端点，做信创/私有化交付              | `ctx.llm` 适配器接缝、凭据 seam（`CredentialRef` 引用而非明文）、设置卡片体系                                     | 路线二（LLM 适配器插件）                                   |
| **Agent 生态工具**（面向 dsh 用户的插件）                   | 发布到社区的 `dsh-plugin`：新工具、新 MCP 桥、新 UI 卡片、新提供商      | 全部扩展点；`dsh plugin add` 即装即用；Web UI 实时热重载便于开发                                                    | 路线二 → 路线三（若要进上游/自维护 fork）                 |
| **长任务/无人值守产品**（自动巡检、批量重构、Ralph 式冲刺） | 目标驱动、可续跑、有回合上限的自动化工作流                                | goal 域、workflow + ralph 工具、jobs 后台任务、schedule 定时跟进、guard 循环卫生                                      | 路线一 + 路线二（工作流策略插件）                          |
| **教学/研究平台**                                           | 可替换 loop、可回放会话、可注入观察点的 agent 实验环境                    | `llm-replay` 无密钥回放、快照体系、scope/preset 多智能体、experimental Agent Teams                                  | 路线四（替换脊柱做实验变体）                               |

**判断你要不要动代码的快速口径**：

- 只是"换模型、砍工具、调策略、限权限" → **不写代码**，patch 即可（8.3）。
- 要"接入一个新系统、加一个领域能力、加一道合规门、换一个前端节点" → **写插件**，不 fork（8.4）。
- 要"做成自己的产品发行版、白牌、嵌入、深度改造运行时" → **组合包/替换脊柱**（8.5、8.6）。

### 8.2 五种产品形态：你的产品以什么样子交付

dsh 自带五种官方产品形态（都是 profile，不是不同的代码库），二次开发时**先选对交付形态**，再决定改造深度：

| 形态                    | 启动方式                             | 适合的产品                                           | 改造入手点                                                                                                       |
| ----------------------- | ------------------------------------ | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| **Web UI**        | `dsh web`                          | 内部平台、多用户浏览器产品、演示环境                 | `packages/client` 的 `ui-*` 插件树 + Slots；主题/品牌插件（参考 `ui-brand-official`）；locale 字典做多语言 |
| **Headless CLI**  | `dsh --profile headless "任务"`    | CI/CD 步骤、批处理、脚本化自动化、后端调用           | 通常零改造；用 `--patch` 注入你的工具与策略即可                                                                |
| **TS/Python SDK** | `dsh --profile sdk`（由 SDK 拉起） | 把 agent 嵌入你的 SaaS、App、桌面软件                | `sdk-minimal` 裁剪出受控最小树；SDK 侧用 turns API                                                             |
| **ACP 服务器**    | `dsh --profile acp`                | 对接支持 Agent Client Protocol 的编辑器/自动化客户端 | 一般零改造，直接作为被集成方                                                                                     |
| **Electron 桌面** | `apps/desktop`                     | 白牌桌面助手、离线/本地优先产品                      | 参照 desktop 打包链做自有壳；无端口设计天然适合本地分发                                                          |

产品化时的组合思路：**同一个领域插件包，可以同时插进多个形态**（插件挂在服务键与事件上，与前端形态无关）。例如一套"金融合规工具 + 审批策略"插件，Web 版给分析师用、headless 版进夜间批处理、SDK 版嵌进公司 App——这正是能力接缝架构的商业价值。

### 8.3 路线一：零代码——patch 你的 profile（配置级定制）

**典型产品场景**：内部试点（先跑起来再谈定制）、给不同团队/客户发不同"配方"（同一套 dsh，不同的 patch 文件即是不同的产品 SKU）、演示环境快速裁剪、把风险工具关掉只留只读能力的"安全模式"发行。

适合：换默认模型、增删工具、调权限策略、改并行度。

```sh
dsh --profile web --dump-config        # 查看整棵组装树，找到目标行的 id
dsh plugin --profile myprofile add some-plugin-pkg   # 装树外插件
```

在 `$DSH_HOME/profiles/<name>/cordis.patch.yml`（或 home 级、或 `--patch` overlay）里按 id 替换整行 config，或 `insert` 新行。例：把 `maxParallelToolCalls` 降到 4、禁用某个工具行（`disabled: true`）、把沙箱 shell 换成非沙箱行（须同时禁用/启用成对的行，否则加载失败）。`web` profile 实时热重载 patch。

### 8.4 路线二：写插件（最主流的扩展方式）

**典型产品场景**：接入企业内部系统（Jira/GitLab/数据库/内部 API 变成模型工具）、行业合规门（金融/医疗的操作前置审批与脱敏）、私有模型/信创推理接入、给 Web UI 加你产品专属的会话卡片与设置页、Webhook 驱动的无人值守自动化。插件与产品形态解耦——**同一个插件包可以同时服务 Web、headless、SDK、桌面多个交付形态**，这是投入产出比最高的二开方式。

插件就是一个导出 `apply(ctx)` 的 TS 模块。入门教程：`docs/user/develop/basic/index.md`（10 分钟把一个 hello 插件 patch 进 Web UI）；模式参考：`docs/cookbook/extension-cookbook.md`。**先查"新行为放哪"表**（`docs/architecture.md` § Where new behavior goes），常见配方（每条都标注了对应的产品价值）：

**① 加一个模型工具**（挂 `ctx.tools`，schema 自动进提示词组装）——*产品价值：让 agent 会用你的业务系统，是垂直领域产品的核心动作*：

```ts
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'my-tool'
export const inject = ['tools']

export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'read_file',
    description: 'Read a file from disk.',
    parameters: { path: { type: 'string', required: true } },
    output: {
      schema: { type: 'string' },
      render: (_args, value) => [{ type: 'text', text: value }],
    },
    async execute(args, exec) {
      return doRead(args.path, exec.signal)  // args 已类型化并校验
    },
  }))
}
```

**② 加一个策略钩子**（如权限门，挂 `tools/pre-execute` waterfall）——*产品价值：合规与风控产品的落点，把"哪些操作要先问人/直接禁止"变成可插拔策略*：

```ts
export function apply(ctx: Context) {
  ctx.on('tools/pre-execute', async (exec, next) => {
    if (!(await isAllowed(exec))) return { kind: 'deny', reason: 'Denied by policy.' }
    return next()   // waterfall 监听器必须 next() 才委托
  })
}
```

**③ 加模型提供商**：实现 `LlmAdapter` 注册到 `ctx.llm`（指南：`docs/cookbook/adding-an-llm-adapter.md`）——*产品价值：私有化部署、信创合规、多模型路由/降本产品的入口*。

**④ 加 UI 集成**：驱动 `ctx.agents`、从 `session/event` 渲染、用 `agent.followup()/steer()` 回送输入；给内建 Web Client 加业务节点则注册 `ConversationNodeDefinition` + keyed renderer（`docs/subsystems/conversation.md`）——*产品价值：白牌与自有品牌前端；业务专属卡片（工单、图表、审批单）直接长在对话流里*。

**⑤ 加人类命令**（`/xxx`，不经过模型）：挂 `ctx.commands`——*产品价值：确定性操作（导出、切换环境、重置）不烧 token、不受模型波动影响*。
**⑥ 加后台工作**：挂 `ctx.jobs`，`job_*` 工具自动收集/停止——*产品价值：长耗时任务（批量处理、爬取、构建）不阻塞对话*。
**⑦ 加模型可见上下文**：`agent.inject()`，落入下一次被接纳的请求——*产品价值：文件变更通知、子目录级规约（AGENTS.md on-touch）等"环境感知"能力*。
**⑧ 外部协议桥**（自己的前端/自动化客户端）：适配器直接对接 `ctx.agents`；`packages/acp/acp` 是自动化专用完整范例，`packages/sdk` 是 JSON-RPC 范例——*产品价值：把 agent 能力接进你已有的 App/编辑器/小程序后端*。
**⑨ Webhook 触发会话**：在 `ctx.webhookRuntime` 注册可信规则 + provider 适配器——*产品价值：GitHub/告警/工单事件进来自动开工的"无人值守"产品闭环*。

插件工程纪律（`packages/AGENTS.md`）：

- 函数插件用具名导出 `name`/`inject`/`Config`/`apply`，**不要**再有默认导出（混用会让 Loader 丢弃函数插件命名空间——有 postmortem）；服务包才默认导出服务类。
- 可选服务用 `ctx.get(name)`；`ctx.<name>` 留给声明过的注入。
- 一切注册走 `ctx.effect()`/`ctx.on()`，返回 disposer；一个异步操作只用一个生命周期控制器。
- 产品可见插件需要**真实组合测试**（经 Loader 启动 test-only `cordis.yml`），手搭 `ctx.plugin(...)` 不够。
- 模型可见契约从模型视角写：提示词、schema、结果、诊断只含任务相关概念，不含 UI/传输/实现词汇；稳定的模型可见文本逐字钉进快照。

### 8.5 路线三：向仓库添加包 / 维护自有 fork（发行版开发）

**典型产品场景**：你要做一个**有自己名字的产品发行版**——自有品牌 profile、预装的领域插件组、跟随上游演进的长期维护 fork，或想以规范方式向上游贡献能力。此时插件不再散落在用户目录，而是以 `@你的scope/dsh-<name>` 包的形式进入工作区，享受仓库的全部门禁、测试与文档基础设施。

按 `docs/cookbook/adding-a-package.md` 的逐文件清单：

1. `packages/<group>/<pkg>/`：`package.json`（从 `packages/core/tools` 复制改名）、`tsconfig.json`（extends base，`rootDir: src`、`outDir: lib/types`，引用 vendor 与 dsh 依赖）、`src/index.ts`、`README.md`（含强制的 Model Experience 与 Known Limitations 章节）。
2. 注册进根配置：`tsconfig.host.json` **或** `tsconfig.client.json` 之一（普通包只属于一个聚合）；client 包另需 extends `tsconfig.base.client.json`、声明 `dsh.client`、导出 `./client`。
3. 决定拓扑：可替换能力按 **Service Definition / Provider / Consumer 三包分离**（shell 三件套是模板）；单一目的插件保持一包。包名命名当前稳定职责（角色词表 Controller/Store/Registry/Runtime/Provider/Backend/Gateway… 有严格使用条件）。
4. 验证：`pnpm install && pnpm run doc-sync && pnpm run constraints && pnpm run typecheck && pnpm run lint && pnpm run build && pnpm run hygiene`。
5. **非平凡变更必须同 PR 附 Agent Note**（`.agents/notes/`，决策记录文化是这个仓库的显著特征）。

包级 package.json 不变量由 `check-workspace-constraints.ts` 强制：`private: true`、版本随根、`type: module`、`main: lib/index.js`、`types: lib/types/index.d.ts`、cordis 同时进 peer+dev、源码内相对导入用显式 `.ts` 后缀。

### 8.6 路线四：替换脊柱组件（深度定制）

**典型产品场景**：产品形态与官方默认差异巨大——云端多租户执行（每个用户的命令跑在远程容器）、自研调度策略的 agent 产品（不用标准 React 循环）、数据库化的会话存储（对接你的数据中台与合规留存）、嵌入式最小发行（IoT 网关、受限环境）。得益于"一切皆插件"，你可以**整块替换官方实现而不 fork 全部**：

- **换 agent loop**：实现 `Agent` 接口并 `ctx.agents.setFactory()` 注册自己的工厂（"仅当标准的'调模型→跑工具→重复'生命周期不够用时"才这么做）——*产品意义：自研多智能体调度、审批嵌入循环的受控执行流*。
- **换会话后端**：在共享句柄脚手架上实现 `SessionPersistence`（`create`/`open`/`stat`/`list`/`export`）——如数据库后端；*产品意义：多租户 SaaS 的集中存储、审计合规留存*。
- **换执行世界**：注册远程 `ctx.subprocess`/`ctx.fs`/`ctx.sandbox` 提供者（`packages/ssh` 已示范整套远程三件套），Bash/PTY/LSP 随之整体迁移——*产品意义：云端开发环境（类 Codespaces）、"agent 在远端跑、用户零安装"*。
- **换工具呈现**：`mode: ptc` 或实现自己的 `ctx.ptcRuntime`（如 Python 运行时已有实验版）——*产品意义：面向数据分析人群让模型直接写 Python 操作业务对象*。
- **换 Web 客户端**：Client 半区本身是插件树，`ui-*` 均可替换；或经 SDK/ACP 完全自建前端——*产品意义：完全白牌的自有前端*。
- **最小化裁剪**：参照 `dsh-sdk-minimal`——单 bundle 拥有完整显式树，适合做嵌入式/受控发行——*产品意义：给客户交付"只有你批准的能力"的最小可信运行时*。

### 8.7 从想法到上线：一个产品化落地路线示例

以"企业内部 DevOps Agent 平台"为例，串起四条路线的典型演进节奏：

```text
第 1 周   验证价值（路线一）
          dsh web 直接给种子用户用；patch 调权限预设、换公司模型端点；
          收集"agent 做不到什么"清单 → 这就是你的插件需求列表。
第 2-4 周 领域化（路线二）
          把清单变成插件：Jira/GitLab 工具、内部 API 工具、
          tools/pre-execute 合规门、Webhook 自动接告警；
          每个插件配真实组合测试 + 录制会话快照（防提示/schema 回归）。
第 2 个月 产品化（路线二 + 路线三）
          Web UI 加业务卡片（ConversationNodeDefinition）与品牌主题；
          插件收拢成自有 scope 的包组 + 定制 bundle/profile，
          用 `dsh plugin add` 一键安装，形成可复制交付物。
第 3 个月起 规模化（路线四，按需）
          多租户 → 远程执行世界 / 数据库会话后端；
          嵌入公司 App → SDK profile；离线场景 → 桌面壳；
          建立跟随上游的 fork 同步与回归门禁流程。
```

配套的产品决策检查单：

1. **交付形态先定**（8.2 的表）：用户从浏览器、终端、你的 App 还是编辑器里用它？
2. **信任模型先定**：agent 能动什么？——权限预设、审批策略、沙箱边界是产品承诺的一部分，不是实现细节。
3. **可回放即卖点**：会话日志让每一次 agent 行为可审计、可复盘、可 fork 重跑；面向企业客户时把 `session-query`/遥测/导出做成产品功能。
4. **模型可见 ⟺ 已记录**：任何你注入的业务上下文都要落成 session 事件，否则回放/审计/迁移时会"失忆"。
5. **升级策略**：dsh 处于 developer preview，会有破坏性变更——自有插件依赖服务定义（seam）而非具体实现，能把上游变更的冲击降到最低；发行版路线要预留跟随上游的同步成本。

### 8.8 二次开发的通用思路清单（技术纪律）

1. **先 `--dump-config`**：看清你要动的行为由哪一行/哪个插件拥有。
2. **先找事件，再找服务，最后才想改 loop**：拦截/策略用 `agent/*`、`tools/*` 事件；直接能力调用用服务方法；改 `agent-loop` 本体是最后手段（且必须更新 `docs/architecture.md`）。
3. **区分三个事件域**：要跨重载存活 → session 事件；要观察/拦截活体 → `agent/*`；要挂策略到接缝 → 能力事件。
4. **模型可见 ⟺ 已记录**：任何新模型可见输入都设计对应 session 事件，并更新快照。
5. **显式优于隐式**：默认值是拥有方实现里的显式 `resolve(request): Spec` 步骤，不是 `run()` 里藏着 `?? default`；部署可变的选项做成经校验的 `Config` 字段（cordis.yml 可改），协议常量与安全不变量保持固定。
6. **信任类型边界**：同进程已类型化的边界不加运行时校验/回退；只在解析器、配置、模型/工具 JSON、持久化、进程与线上边界校验。误配置**大声失败**（fail loud），绝不静默跳过缺失的引用对象。
7. **跨边界不透明 id 用 `Branded<B>` 品牌化**，不用裸 `string`。
8. **判别标签 switch**：封闭联合以 `assertNever` 收尾；合并可扩展联合走有文档的 default 分支。
9. **优先维护良好的依赖而非手搓**（当依赖真的能删掉自有代码与测试时）。
10. 发布插件到社区：仓库打 `dsh-plugin` topic。

---

## 9. 工程规范与质量门禁

### 9.1 常用命令速查

```sh
pnpm install / clean / build / typecheck / lint / duplication
pnpm run test / test:coverage / test:e2e / test:expected / test:snapshot / test:web / test:bench
pnpm run hygiene          # publint + 工作区/包/依赖检查 + NodeNext 消费者检查
pnpm run doc-sync         # 文档门禁聚合（scripts/run-gates.ts）
pnpm run website:build    # VitePress 构建（兼作死链检查）
pnpm dsh --profile headless "task"   # 从源码跑一次任务（需 key）
pnpm run check:all        # 本地全量门禁（自愿，不是默认要求）
```

本地检查选择原则（`AGENTS.md`）：**跑覆盖外发 diff 的最小检查集**，不要反射性地跑全量套件；CI 拥有穷尽覆盖与平台矩阵。

### 9.2 Git 集成

- Lefthook：`pre-commit`（配对记录校验、staged oxlint + 一次有界重试、第三方声明再生成、空白检查、vendor manifest 守卫）；`pre-merge-commit`（i18n 配对检查）；`pre-push`（`pnpm run typecheck`）。钩子刻意不跑测试/快照/构建。
- 双语配对合并驱动：`.i18n.yaml` 冲突可由祖先/双方 owner blob 自动派生；失败闭合，恢复用 `pnpm run resolve-translation-pairing-conflicts`。

### 9.3 文档与文风纪律（本仓库特色，二开时同样受益）

- 文档双语行对齐（`.md` + `.zh.md` + `.i18n.yaml` 配对），一个事实只有一个家（one home per fact），现状体（current-state prose），每物理行一段，有字数预算门禁（`verify-doc-budgets`）。
- 类型逐字入文档：`ts type-equiv` 围栏 + manifest 注册，`verify-type-equiv` 用 TS parser 断言文档与源码一致——**文档漂移会被门禁拒绝**。
- 代码文风：注释保持局部、不复述代码；禁用隐喻；`contract/boundary/shape` 三词有严格保留语义；空 `catch` 必须命名错误并说明原因，`try` 限一条语句；TODO 标记分 `FIXME`（阻断发布）/`TODO`（尽快）/`XXX`（随缘）三级。
- 每个模块与导出都有简洁 JSDoc（`verify-export-jsdoc` 强制）；`strict: true` 下残留的每个 `any` 都要解释为何无法收窄。
- `.agents/skills/` 下有 10+ 个领域技能文档（文档标准、CI 测试可靠性、预推送检查、性能、简化发现、CoT 泄漏修剪等），是理解仓库工作流文化的入口。

---

## 10. 常见问题与排查建议

| 症状                                       | 排查方向                                                                                                                                              |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| profile 加载失败："double-register ctx.fs" | 在沙箱化 fs 提供者之上又插入了 `dsh-fs-local`；保持单一文件写入路径                                                                                 |
| Windows 上没有 bash 工具                   | 基座按平台门控：win32 挂 PowerShell 双行（`pwsh-sandbox`/`tool-pwsh`），bash 行被 `disabled: !!js process.platform === 'win32'`；切换须成对启停 |
| 插件加载了但服务缺失                       | 检查是否混用了默认导出与具名导出（Loader 会丢弃函数插件命名空间）；可选服务用 `ctx.get(name)`                                                       |
| 测试单独跑通过、并发跑失败                 | spec 缺陷而非 runner 不稳定：端口/路径/子进程须在 teardown 自持（见 `dsh-ci-test-reliability` 技能）                                                |
| `typecheck`/`lint` 报 Remote 声明缺失  | 公开的 typecheck/lint 会先生成 Host-for-Client Typert 契约；确认跑的是公开命令而非内部 `*:contracts-ready`                                          |
| 模型看不到你注入的内容                     | 确认注入走了 session 事件（模型可见 ⟺ 已记录）；`agent.inject()` 不唤醒空闲 agent，等下一条唤醒消息                                                |
| 沙箱阻止 gh/pnpm/构建                      | 仅在有沙箱证据时，用最小宿主升级重试原命令；绝不绕过测试失败或产品沙箱                                                                                |
| 想看运行时到底装了什么                     | `dsh --profile <name> --dump-config`；配置字段全集见生成的 `docs/config-catalog.md`                                                               |

### 进一步阅读路线

```text
新手：      README.md → docs/user/guide/index.md → docs/user/develop/basic/（插件教程）
架构理解：  docs/cordis-primer.md → docs/architecture.md → docs/subsystems/core.md
            → docs/agent-lifecycle.md → docs/tool-execution-pipeline.md
二次开发：  docs/cookbook/extension-cookbook.md → adding-a-tool.md → adding-a-package.md
            → adding-an-llm-adapter.md → packages/AGENTS.md
贡献仓库：  AGENTS.md → docs/development.md → docs/testing.md → .agents/skills/
数据面：    docs/subsystems/session.md → persistence.md → docs/session-format-status.md
GUI：       docs/api-gateway.md → docs/subsystems/web-client.md → conversation.md → slots.md
```

---

*本手册为第三方整理的项目讲解文档，非官方交付物；如与仓库内英文/中文官方文档冲突，以 `docs/` 与 `AGENTS.md` 为准。整理日期：2026-09-17。*
