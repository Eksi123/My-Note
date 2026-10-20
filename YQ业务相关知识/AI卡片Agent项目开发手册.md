# MaaS Agent V2 项目介绍文档

> 基于 OpenHands Software Agent SDK 深度定制的智能座舱多 Agent 服务平台
>
> 仓库：`https://devops-gitlab.faw.cn/iov-0054_voice/iov-0054_msa_015_maas_agent_v2.git`（分支 `develop`）
>
> 文档生成时间：2026-10-12

---

## 目录

1. [项目简介](#1-项目简介)
2. [技术要求](#2-技术要求)
3. [项目大纲（目录结构）](#3-项目大纲目录结构)
4. [项目框架设计](#4-项目框架设计)
5. [底层实现细节](#5-底层实现细节)
6. [开发计划](#6-开发计划)

---

## 1. 项目简介

### 1.1 项目定位

**MaaS Agent V2**（Model-as-a-Service Agent V2）是一汽（FAW）智能座舱语音/智联业务线（`iov-0054_voice`）下的**云端 AI Agent 服务平台**。项目在开源 **OpenHands Software Agent SDK**（v1.9.1，SWE-Bench 77.6 分的 Agent 框架）基础上进行深度二次开发，面向 **Android 车机端**提供三类核心能力：

| 能力                               | 说明                                                                                                                   | 承载 Agent                         |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
| **H5 内容卡片生成**（任务C） | 用户自然语言描述 → Agent 规划 → 用户确认 → 生成单文件 H5 卡片（资讯/工具/游戏）→ 截图 → 上传 OBS → MQTT 通知车机 | `AndroidCardMakerAgent`          |
| **卡片数据更新**             | 已部署的动态卡片（新闻、天气、股票、菜谱、诗词等）通过 MCP 联网搜索获取当天最新数据并按 `dataFormat` 组装返回        | `DataUpdatedAgent`               |
| **A2UI 交互式渲染**          | Agent 通过 A2UI（Agent-to-UI）协议 v0.8 直接驱动前端渲染动态 UI 卡片，支持 HITL（Human-in-the-Loop）人机回环交互       | `default` / `a2ui_debug_agent` |

### 1.2 业务背景

- 服务部署于一汽 UAT/生产环境（`.env` 中 `UPDATE_UAT_URL=https://fawivi-h5-gw-public-uat.faw.cn/v1/ai`，OBS 域名 `fawivi-static-public*.faw.cn`）。
- 通过 **Nacos**（namespace `fc2-faw-jtzb-zcyy`，group `nlu`）注册为微服务 `maas-agent-server`，供上游 NLU/语音网关发现与调用。
- 车机端（Android）桌面卡片容器热加载 Agent 生成的 H5 卡片，卡片支持每日自动刷新与手动刷新（回调 `POST /api/{agent_name}` 数据更新接口）。

### 1.3 核心特性

- **多 Agent 预设体系**：`agent_presets.json` 声明式定义 4 个 Agent（default / android_card_maker_agent / data_updated_agent / a2ui_debug_agent），支持 `${ENV_VAR:default}` 环境变量插值。
- **Plan → Confirm → Act 两阶段工作流**：卡片生成先输出结构化 `plan_result`（经 `plan_tool` 渲染为交互卡片），等待用户确认/修改后进入 Act 阶段（设计文档 → 联网搜索 → 模板填充 → 部署 → 结束）。
- **端云闭环交互协议**：A2UI v0.8 协议 + `UIEngineRequestEvent` / `UIEngineResponseEvent` 事件对，实现"Agent 画 UI、用户点 UI、结果回流 Agent"的完整闭环。
- **HTTP + SSE 与 WebSocket 双通道**：在对齐 MCP Python SDK 传输风格新增 SSE 单向事件流的同时保留原生 WebSocket，前端可切换。
- **20+ 卡片模板库**：新闻、星座、每日一句、百科、菜谱、古诗、放假倒计时、呼吸训练、学汉字、打地鼠、俄罗斯方块、2048、转盘、泡泡龙、扫雷、数独、华容道、五子棋、通用/通用游戏/通用刷新模板等。
- **MCP 生态接入**：百炼 WebSearch、高德地图（amap）、自研天气/体育/股票/菜谱（dinner）/诗词（poetry）MCP 服务。
- **企业级工程化**：Nacos 服务注册/心跳/注销、安全风险分析（LLM 内联 security_risk + 确认策略）、会话持久化与断线续跑、上下文压缩（Condenser）、卡死检测（StuckDetector）、10 分钟熔断、公网时间校准等。

---

## 2. 技术要求

### 2.1 运行环境

| 项目     | 要求                                                                                                           |
| -------- | -------------------------------------------------------------------------------------------------------------- |
| Python   | **3.12**（`.python-version`，各包 `requires-python >= 3.12`）                                        |
| 包管理   | **uv**（workspace 模式，要求 uv ≥ 0.8.13，见 `Makefile` 的 `check-uv-version`）                     |
| Node.js  | 前端构建需要（Vite 5 + TypeScript 5）；部署截图链路需要 Puppeteer（`SCREENSHOT_SCRIPT_PATH`）                |
| 操作系统 | 部署以 Linux 容器为主；代码含 Windows 兼容分支（`browser_use/impl_windows.py`、terminal 的 subprocess 回退） |
| 服务端口 | Agent Server 默认 `8000`（uvicorn，`ws=wsproto`）；前端 dev server（Vite）                                 |

### 2.2 后端核心依赖

| 依赖                                         | 版本约束       | 用途                                                       |
| -------------------------------------------- | -------------- | ---------------------------------------------------------- |
| `litellm`                                  | ≥ 1.80.10     | LLM 统一网关（Completion / Responses API）                 |
| `fastapi`                                  | ≥ 0.104       | Agent Server REST/WS/SSE 服务                              |
| `uvicorn` + `wsproto`                    | ≥ 0.31.1      | ASGI 服务器与 WebSocket 实现                               |
| `pydantic`                                 | ≥ 2.12.5      | 全部模型（Agent/Event/Action/Observation）序列化与判别联合 |
| `fastmcp`                                  | ≥ 2.11.3      | MCP 客户端/工具桥接                                        |
| `sqlalchemy` + `aiosqlite` + `alembic` | ≥ 2 / ≥ 0.19 | server 侧持久化与迁移                                      |
| `docker`                                   | ≥ 7.1         | DockerWorkspace 沙箱                                       |
| `browser-use`                              | ≥ 0.8.0       | 浏览器自动化                                               |
| `libtmux`                                  | ≥ 0.53.0      | terminal 工具的 tmux 后端                                  |
| `tenacity`                                 | ≥ 9.1.2       | LLM 调用重试                                               |
| `lmnr`                                     | ≥ 0.7.24      | Laminar 可观测性                                           |
| `requests`                                 | —             | Nacos Open API、OBS 上传、MQTT 推送网关、公网时间校准      |
| `json_repair`                              | —             | 修复 LLM 产出的非严格 JSON（卡片数据）                     |
| `tom-swe`                                  | ≥ 1.0.3       | ToM 咨询工具                                               |

开发依赖（`pyproject.toml [dependency-groups].dev`）：`pytest`（含 asyncio/xdist/forked/timeout/cov）、`ruff`（lint+format，line-length 88，target py312）、`pyright`（standard 模式）、`pre-commit`、`pyinstaller`（打包 agent-server 独立可执行文件）、`streamlit`、`psutil`、`tabulate`。

### 2.3 前端技术栈（frontend_simple）

React 18 + TypeScript 5 + Vite 5 + TailwindCSS 4 + Zustand 5（状态管理）+ axios + react-markdown/remark-gfm + lucide-react + uuid；测试使用 vitest + @testing-library/react + jsdom。

### 2.4 关键环境变量（`.env`）

| 变量                                                                                  | 说明                                                                                                                   |
| ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `LLM_MODEL` / `LLM_CODE_MODEL`                                                    | 主推理模型（`dashscope/deepseek-v3.1`）/ 代码模型（`dashscope/qwen3-coder-plus`），走阿里云 DashScope 兼容模式网关 |
| `LLM_API_KEY` / `LLM_BASE_URL`                                                    | DashScope 鉴权与地址                                                                                                   |
| `OH_CONVERSATIONS_PATH` / `OH_BASH_EVENTS_DIR`                                    | 会话与 bash 事件持久化目录                                                                                             |
| `OH_WORKSPACE_PER_CONVERSATION` / `OH_WORKSPACE_PROJECTS_ROOT`                    | 每会话独立工作区开关及根目录                                                                                           |
| `OH_SECRET_KEY`                                                                     | 持久化敏感字段加密密钥（缺失则 redact，无法跨重启恢复完整状态）                                                        |
| `OH_SESSION_API_KEYS_*`                                                             | 会话 API Key 认证列表（空则服务不设防）                                                                                |
| `OH_MCP_SERVERS_*_URL`                                                              | 百炼 WebSearch/WebParser、高德、天气、体育、股票、菜谱、诗词等 MCP 服务地址                                            |
| `DEPLOY_UPLOAD_API_URL` / `DEPLOY_MQTT_PUSH_API_URL` / `DEPLOY_GET_URL_API`     | 部署链路：OBS 上传、MQTT 车机推送、短链获取                                                                            |
| `SCREENSHOT_SCRIPT_PATH`                                                            | Puppeteer 截图脚本（明/暗双主题）                                                                                      |
| `NACOS_ENABLED/ADDRESS/NAMESPACE/GROUP/USERNAME/PASSWORD/SERVICE_NAME/PORT`         | Nacos 服务注册发现配置                                                                                                 |
| `UPDATE_UAT_URL` / `UPDATE_LOCAL_URL`                                             | 卡片数据刷新回调网关（注入模板 JS）                                                                                    |
| `OH_LOG_LLM_COMPLETIONS` / `OH_LOG_LLM_TO_STDOUT` / `OH_LOG_LLM_TRUNCATE_CHARS` | LLM 补全日志开关与截断长度                                                                                             |
| `OH_ENABLE_VSCODE` / `OH_ENABLE_VNC` / `OH_PRELOAD_TOOLS`                       | 可选 VSCode Server / VNC 桌面 / 工具预热                                                                               |

### 2.5 质量与工程约束

- **代码规范**：ruff 规则集 E/F/I/UP/ARG，并强制 B006/B008/B039/RUF012（可变默认值防护）；`make format` / `make lint`；pre-commit 钩子自动执行类型检查与 lint。
- **架构守护**：`scripts/check_import_rules.py`（跨包 import 规则检查）、`scripts/check_tool_registration.py`（工具注册完整性校验）。
- **测试**：pytest，`asyncio_mode=auto`；测试位于 `tests/`（sdk ≈203 个文件、tools ≈68、agent_server ≈25、integration ≈33、cross ≈12、workspace、examples、github_workflows）。
- **API 契约**：`make test-server-schema` 生成 openapi.json 并用 swagger-cli 校验。
- **版本管理**：四个包统一版本号（当前 1.9.1），`make set-package-version version=x.y.z` 一键同步；commitizen（`.cz.toml`）规范提交信息。

---

## 3. 项目大纲（目录结构）

```
iov-0054_msa_015_maas_agent_v2/
├── openhands-sdk/                  # ① 核心 SDK 包（openhands.sdk）
│   └── openhands/sdk/
│       ├── agent/                  #    Agent 基类与主实现（agent.py 808 行）
│       ├── android_card_maker_agent/  # ★ 定制：卡片生成 Agent + 62KB 中文系统提示词
│       ├── data_updated_agent/     # ★ 定制：数据更新 Agent + 21KB 系统提示词
│       ├── context/                #    AgentContext / Condenser / Skills / View
│       ├── conversation/           #    会话核心：state、event_store、stuck_detector、
│       │   └── impl/               #    LocalConversation(620行) / RemoteConversation(881行)
│       ├── critic/                 #    Critic 评估（score/success）
│       ├── event/                  #    事件模型：Action/Observation/Message/Condensation/
│       │                           #    ★ UIEngineRequestEvent / UIEngineResponseEvent
│       ├── llm/                    #    LLM 封装(1062行)、streaming、llm_registry、router
│       ├── mcp/                    #    MCP 客户端（同步/异步桥）与工具定义
│       ├── security/               #    安全分析器、确认策略、风险等级
│       ├── tool/                   #    ToolDefinition/Executor/Registry/builtins(Finish/Think)
│       ├── hooks/                  #    生命周期钩子（PreToolUse/UserPromptSubmit/Stop）
│       ├── observability/          #    Laminar 观测
│       ├── workspace/              #    LocalWorkspace / Remote 抽象
│       ├── git/ io/ logger/ plugin/ secret/ utils/ prompts/
├── openhands-tools/                # ② 工具包（openhands.tools）
│   └── openhands/tools/
│       ├── a2ui/                   # ★ A2UI 渲染工具 + 协议 v0.8（JSON Schema/文档/eval）+ SKILL.md
│       ├── ui_tool/                # ★ plan_result 交互 UI 工具
│       ├── plan_tool/              # ★ Plan 阶段结果输出（与 ui_tool 同契约）
│       ├── hitl/                   # ★ send_inquiry 人机问询
│       ├── active_memory/          # ★ 主动记忆（memo_get/add/delete → a2ui-demo API）
│       ├── card_template_tool/     # ★ 20+ H5 卡片模板填充
│       ├── deploy_tool/            # ★ 部署：截图→OBS 上传→MQTT 通知（impl 859 行）
│       ├── mcp_result_tool/        # ★ MCP 搜索结果结构化输出
│       ├── chinese_holiday_tool/   # ★ 中国法定节假日/农历查询
│       ├── time_tool/              # ★ 公网校准时间工具
│       ├── tom_consult/            # ★ ToM 咨询工具
│       ├── terminal/               #    终端（tmux/subprocess 双后端、Windows 兼容）
│       ├── file_editor/            #    文件编辑器（view/create/str_replace/insert）
│       ├── grep/ glob/ apply_patch/ gemini/ browser_use/ delegate/
│       ├── planning_file_editor/ task_tracker/ preset/ utils/
├── openhands-workspace/            # ③ 扩展工作区：docker/ apptainer/ cloud/ remote_api/
├── openhands-agent-server/         # ④ Agent 服务（FastAPI）
│   └── openhands/agent_server/
│       ├── api.py                  #    FastAPI 装配（lifespan/路由/静态文件）
│       ├── __main__.py             #    uvicorn 入口（agent-server 命令）
│       ├── agent_presets.py        # ★ 预设解析（env 插值、动态 Agent 类加载）
│       ├── conversation_service.py #    会话服务（801行：启动/恢复/持久化/webhook）
│       ├── event_service.py        #    事件服务（1100+行：run 循环、LLM 流式 delta、确认、超时监控）
│       ├── conversation_router.py  #    /api/conversations CRUD、pause/resume
│       ├── messages_router.py      # ★ /messages 统一入口（用户消息/HITL/A2UI 响应）
│       ├── sse_router.py           # ★ GET /events/stream（SSE，对齐 MCP 传输风格）
│       ├── sockets.py              #    WS /sockets/events/{id}、/sockets/bash-events
│       ├── data_updated_router.py  # ★ POST /api/{agent_name} 数据更新（含节假日快速通道）
│       ├── data_updated_conversation.py # ★ 数据更新会话编排（MCP 结果解析）
│       ├── nacos_registry.py       # ★ Nacos 注册/心跳/注销（零第三方依赖）
│       ├── chinese_holiday.py      # ★ 节假日计算库
│       ├── event_router / file_router / git_router / bash_router / workspace_router /
│       ├── skills_router / tool_router / vscode_router / desktop_router /
│       ├── config / env_config / env_parser / middleware / models / pub_sub /
│       ├── logging_config / dependencies / tool_preload_service / docker/
├── frontend_simple/                # ⑤ 简化前端（React+TS+Vite）
│   ├── src/components/             #    ChatWindow、a2ui/A2UIRenderer+processor、
│   │                               #    ui_tool/PlanResultRenderer、PreviewAreaWithTabs
│   ├── src/services/               #    api.ts、conversation-manager.ts(52KB)、sse.ts
│   └── src/stores/                 #    zustand：conversation/preview/chat-composer/android-mock
├── agent_presets.json              # ★ Agent 预设声明（4 个 Agent）
├── doc/                            #    官方文档（architecture/cn/guides）
│   └── templates/                  # ★ 20 个 H5 卡片模板源文件
├── new_agent_dev_doc/              # ★ 自研设计文档（40+ 篇中文方案，见 §6）
├── examples/                       #    5 类示例（35+ 脚本，含 34/35_android_card_maker_local）
├── scripts/                        #    运维调试（conversation_viewer、completion_logs_viewer、
│                                   #    check_import_rules、check_tool_registration、agent_server_ui）
├── tests/                          #    测试套件
├── .env / agent_presets.json / pyproject.toml / Makefile / environment.yaml /
├── requirements.template / uv.lock / .pre-commit-config.yaml / .cz.toml
└── .openhands/                     #    repo 级 microagents/skills
```

> ★ 为本项目相对上游 OpenHands SDK 的**定制/新增**部分。

---

## 4. 项目框架设计

### 4.1 总体架构

```
┌──────────────────────── 车机 Android 端 / Web 前端 / 上游网关 ────────────────────────┐
│  桌面卡片容器(热加载 H5)     frontend_simple(React)      上游 NLU/语音网关              │
│        ▲ 刷新数据                │ WS / SSE + REST            │                        │
└────────┼────────────────────────┼────────────────────────────┼────────────────────────┘
         │ POST /api/{agent}      │                            │ Nacos 服务发现
         ▼                        ▼                            ▼
┌──────────────────────── openhands-agent-server (FastAPI, :8000) ─────────────────────┐
│  conversation_router / messages_router / sse_router / sockets / data_updated_router  │
│  file / git / bash / skills / tools / workspace / vscode / desktop / server_details  │
│  ┌─────────────────────┐ ┌──────────────────────┐ ┌────────────────────────────┐     │
│  │ ConversationService │ │ EventService(每会话)  │ │ agent_presets(预设解析)     │     │
│  │ 启动/恢复/持久化     │ │ run循环/流式/确认     │ │ env插值/动态Agent类加载     │     │
│  └──────────┬──────────┘ └───────────┬──────────┘ └─────────────┬──────────────┘     │
│             │      NacosRegistry(注册/心跳5s/注销)                │                    │
└─────────────┼────────────────────────────────────────────────────┼────────────────────┘
              ▼                                                    ▼
┌──────────────────────────────── openhands-sdk ──────────────────────────────────────┐
│  Agent(推理-行动循环) ⇄ Conversation(状态机/事件日志) ⇄ ConversationState(唯一可变态)  │
│  LLM(LiteLLM) / ToolRegistry / AgentContext+Skills / Condenser / Security / Hooks /  │
│  StuckDetector / MCP Client / Observability(Laminar)                                 │
│  定制 Agent：AndroidCardMakerAgent、DataUpdatedAgent                                  │
└──────────────┬────────────────────────────────────────────────────┬──────────────────┘
               ▼                                                    ▼
┌───────────────────────────┐                    ┌─────────────────────────────────────┐
│ openhands-tools           │                    │ openhands-workspace                  │
│ terminal/file_editor/grep │                    │ LocalWorkspace(默认)                 │
│ /glob + 定制业务工具        │                    │ Docker/Apptainer/Cloud/RemoteAPI     │
│ (a2ui/plan/deploy/card…)  │                    │ (容器级隔离, per-conversation)        │
└──────────────┬────────────┘                    └─────────────────────────────────────┘
               ▼
┌──────────────────────────────── 外部依赖 ────────────────────────────────────────────┐
│ DashScope LLM(deepseek-v3.1 / qwen3-coder-plus)   MCP: 百炼WebSearch/高德/天气/体育/   │
│ 股票/菜谱/诗词   OBS对象存储(faw.cn)   MQTT推送网关   Puppeteer截图   Nacos注册中心      │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

### 4.2 四包分层（uv workspace monorepo）

| 包                         | 版本  | 职责                                                                               | 依赖方向             |
| -------------------------- | ----- | ---------------------------------------------------------------------------------- | -------------------- |
| `openhands-sdk`          | 1.9.1 | 核心抽象：Agent/Conversation/LLM/Tool/Event/Security/Skill/Condenser/MCP/Workspace | 无内部依赖           |
| `openhands-tools`        | 1.9.1 | 运行时工具集（通用 + 业务定制），import 即 `register_tool` 自注册                | → sdk               |
| `openhands-agent-server` | 1.9.1 | FastAPI 多用户服务：REST/WS/SSE、会话生命周期、持久化、Nacos                       | → sdk               |
| `openhands-workspace`    | 1.9.1 | Docker/Apptainer/Cloud/RemoteAPI 沙箱，可远程拉起 agent-server                     | → sdk, agent-server |

四包通过 **PEP 420 命名空间包**（`openhands.*`）共享命名空间；pyright 以 `extraPaths` 解析跨包 import；uv `[tool.uv.sources]` 声明 workspace 内部依赖。

### 4.3 两种部署模式

1. **本地单进程**（研发/PoC）：`sdk + tools`，`LocalWorkspace`，`Conversation(agent, workspace=cwd)` 同进程执行，低延迟。示例见 `examples/01_standalone_sdk/34_android_card_maker_local.py`、`35_android_card_maker_local.py`。
2. **服务化/沙箱**（生产）：`agent-server` 以 FastAPI 常驻，每会话独立 `LocalWorkspace`（`OH_WORKSPACE_PER_CONVERSATION=1`）；需强隔离时切换 `DockerWorkspace`/`RemoteAPIWorkspace`（容器内自动启动 agent-server）。K8s 部署 + Nacos 注册发现，多实例水平扩展。

### 4.4 核心设计原则

- **Agent 无状态、State 单一可变态**：Agent 是 Pydantic 不可变配置对象；唯一可变体是 `ConversationState`（事件日志 + 执行状态 + FIFO 锁），天然支持持久化、断点恢复、并发控制。
- **事件驱动**：一切皆 Event（Message/Action/Observation/SystemPrompt/Condensation/Token/UIEngineRequest/UIEngineResponse…）。事件流既是 LLM 上下文来源，也是 UI 数据源、审计日志与前端渲染协议。
- **强类型工具三段式**：`Action`（输入 schema，自动生成 OpenAI function schema 暴露给 LLM）/ `Observation`（输出）/ `ToolExecutor`（逻辑），由 `ToolDefinition` 包装并经 `register_tool` 注册；`ToolAnnotations`（readOnly/destructive/idempotent/openWorld）供安全策略判断。
- **传输分离（对齐 MCP SDK 风格）**：GET SSE 做 server→client 事件流，POST `/messages` 做 client→server 统一入口（用户消息、HITL 应答、A2UI 响应、确认应答）。SSE 连接建立时先下发 `endpoint` 事件告知 POST 地址。
- **安全内建**：LLM 在每个 tool call 参数中内联输出 `security_risk`（LOW/MEDIUM/HIGH/UNKNOWN），配合 `ConfirmationPolicy`（Always/Never/ConfirmRisky）决定是否暂停等待人工确认；`LLMSecurityAnalyzer` 与 `ToolNameSecurityAnalyzer` 两种分析器可选。

### 4.5 Agent 预设体系（agent_presets.json）

```
preset 解析流程（agent_server/agent_presets.py）：
读取 agent_presets.json（OH_AGENT_PRESETS_PATH 可覆盖）
  → 递归展开 ${VAR:default} / {VAR:default} 环境变量（仅全大写键，缺失即报错）
  → workspace.working_dir 相对路径拼接 OH_PRE_WORKSPACE_PATH 前缀
  → 若声明 agent_module/agent_class：importlib 动态加载定制 Agent 类
     （如 openhands.sdk.android_card_maker_agent.AndroidCardMakerAgent）
  → 解析 llm / tools（按名从 ToolRegistry resolve）/ mcp_config /
     agent_context.skill_files（SKILL.md frontmatter 触发器）/
     confirmation_policy / security_analyzer
  → 生成完整 StartConversationRequest
```

| 预设                         | Agent 类                                                       | 模型                                            | 工具集                                                                                               | MCP                                               |
| ---------------------------- | -------------------------------------------------------------- | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| `default`                  | 基类 `Agent`                                                 | `${LLM_MODEL}`（deepseek-v3.1），流式         | terminal、file_editor、task_tracker、grep、glob、a2ui_render、send_inquiry                           | —                                                |
| `android_card_maker_agent` | `AndroidCardMakerAgent`                                      | `${LLM_CODE_MODEL}`（qwen3-coder-plus），流式 | file_editor、glob、grep、plan_tool、time_tool、chinese_holiday_tool、deploy_tool、card_template_tool | websearch、weather、sports、stock、dinner、poetry |
| `data_updated_agent`       | `DataUpdatedAgent`                                           | `${LLM_CODE_MODEL}`，**非流式**         | mcp_result_tool                                                                                      | 同上 6 个                                         |
| `a2ui_debug_agent`         | 基类 `Agent` + ConfirmRisky(HIGH) + ToolNameSecurityAnalyzer | `${LLM_CODE_MODEL}`，流式                     | glob、a2ui_render、memo_get/add/delete、task_tracker                                                 | websearch、amap（限定 3 个工具）                  |

### 4.6 关键交互链路设计

**链路一：H5 卡片生成（任务C，两阶段）**

```
用户: {"mode":"plan", "query":"做一张今日新闻卡片"}
  → Plan 阶段: 拒识检查 → DeepThinkText(流式文本) → plan_tool(plan_result)
      → UIEngineRequestEvent(a2ui) → 状态置 WAITING_FOR_HUMAN_INPUT
  → 前端渲染计划卡片 → 用户确认 → POST /messages (type=a2ui_response)
      → UIEngineResponseEvent 入事件流 → 会话恢复 RUNNING
前端: {"mode":"act", "action":"confirm_plan"}
  → Act 阶段(强制顺序): DesignResultText(流式) → SaveDesign(file_editor 写 design_result.md)
      → WebSearch(百炼 MCP，关键词含当天日期) → CodingResult(card_template_tool 填模板
      → 必要时 file_editor str_replace 注入 general/general_refresh/general_game 占位)
      → Deploy(deploy_tool execute: 截图→OBS→MQTT) → Finish(finish 工具)
  → 兜底: 若模型跳过 Deploy，_enforce_act_phase_deploy 强制补执行
```

**链路二：卡片数据刷新（DataUpdatedAgent）**

```
车机卡片 JS(带时间戳防缓存) → POST /api/{agent_name} {keyWords, dataFormat}
  → 快速通道: 节假日倒计时 → 纯代码生成日期 + LLM 单次生成鼓励语(~500ms，不走 Agent)
  → 常规通道: DataUpdatedConversation 临时会话
      → DataUpdatedAgent 调 MCP(websearch/dinner/poetry…)
      → observation 截断瘦身(snippet≤500字, 删 hostlogo/url, 省~25% token)
      → mcp_result_tool(data=[...]) 结构化输出
  → 路由解析事件流提取 mcp_result → 返回 {status,msg,output_data} → 会话即焚
```

**链路三：A2UI 端云闭环（HITL）**

```
Agent 调 a2ui_render(messages=[surfaceUpdate/dataModelUpdate/beginRendering])
  → 宽松解析(容忍字符串化 JSON/多重转义/code fence) + 规范化(多键对象拆单键)
  → UIEngineRequestEvent → SSE/WS 推送 → 前端 A2UIRenderer 按协议 v0.8 渲染
  → wait_for_user_action=true 时状态置 WAITING_FOR_HUMAN_INPUT + pending_a2ui_request_id
  → 用户交互(userAction) → POST /messages {type:a2ui_response, request_id, result}
  → UIEngineResponseEvent(LLM 可见, meta.as_user_json 可注入纯 JSON) → Agent 续跑
```

---

## 5. 底层实现细节

### 5.1 Agent 推理循环（`openhands-sdk/openhands/sdk/agent/agent.py`）

`Agent.step(conversation, on_event, on_token)` 是单轮核心，逻辑顺序：

1. **待执行动作优先**：`ConversationState.get_unmatched_actions(events)` 找出已发出但未匹配 Observation 的 `ActionEvent`（确认模式下用户已批准的），先执行再采样新动作；但若状态是 `WAITING_FOR_HUMAN_INPUT`，`send_inquiry` 的 pending action **不得**执行（HITL 语义由客户端侧完成）。
2. **Hook 拦截检查**：最近一条用户消息若被 `UserPromptSubmit` hook 阻断（`state.pop_blocked_message`），直接置 FINISHED。
3. **消息组装**：`prepare_llm_messages(events, condenser, llm)` 把事件流转为 LLM messages；若 condenser 判定需要压缩则返回 `Condensation` 事件（发出后本轮结束）。
4. **LLM 补全**：`make_llm_completion(llm, messages, tools, on_token)`；捕获两类异常——`FunctionCallValidationError`（把错误作为 user message 回灌让模型自纠）、`LLMContextWindowExceedError`（触发 `CondensationRequest` 或记录告警）。
5. **响应分派**：
   - 有 `tool_calls`：逐个转 `ActionEvent`（仅第一个携带 thought/reasoning/thinking_blocks，支持并行工具调用批次，共享同一 `llm_response_id`）；期间依次判断 `_requires_human_input`（含 `send_inquiry` → WAITING_FOR_HUMAN_INPUT 且**不执行**工具）与 `_requires_user_confirmation`（安全策略 → WAITING_FOR_CONFIRMATION），否则 `_execute_actions` 逐个执行产出 `ObservationEvent`。
   - 无 tool_calls：发 `MessageEvent(source="agent")`；若有正文内容则置 FINISHED（等待用户输入），纯 reasoning 无正文则继续循环（兼容 reasoning 模型只输出思考的场景）。
6. **参数健壮性**（`_get_action_event`）：对 LLM 产出的 arguments 做多级修复——双重 JSON 解码（provider 双重编码兜底）、`fix_malformed_tool_arguments`（list/dict 字段被字符串化时修复）、`_extract_security_risk`（开启 analyzer 时缺失即报错，弱模型下记 UNKNOWN）、`_extract_summary`（缺省生成 `tool_name: args` 摘要）。工具不存在或参数校验失败时，都会先持久化一个 `action=None` 的 `ActionEvent`（保证 tool_call_id 配对，避免下轮 provider 报"未响应的 tool_call"）再发 `AgentErrorEvent`。
7. **安全默认**：`_add_security_prompt_as_default` model_validator 强制 `system_prompt_kwargs.llm_security_analyzer=True`，系统提示词默认内嵌安全策略片段，要求 LLM 为每次调用标注风险。
8. **Critic 集成**：可配置 `all_actions` / `finish_and_message` 模式，调用 `critic.evaluate(events, git_patch)` 产出 `CriticResult(score, success)` 附着到事件副本。
9. **可观测**：`@observe` 装饰器接入 Laminar；`_maybe_emit_vllm_tokens` 可发出 token id 级事件。

### 5.2 Conversation 状态机（`conversation/state.py` + `impl/local_conversation.py`）

- **执行状态枚举** `ConversationExecutionStatus`：`IDLE / RUNNING / PAUSED / WAITING_FOR_CONFIRMATION / WAITING_FOR_HUMAN_INPUT / FINISHED / ERROR / STUCK / DELETING`。
- **`ConversationState`**（唯一可变态，Pydantic + `FIFOLock`）：id、agent（整体持久化以便恢复时校验配置变更）、workspace、persistence_dir、max_iterations（默认 500）、execution_status、`pending_a2ui_request_id`（★定制：A2UI 等待关联）、confirmation_policy、security_analyzer、activated_knowledge_skills、blocked_actions/blocked_messages（hook 拦截记录）、stats（token/费用统计）。
- **`run()` 循环**：持状态锁逐轮执行——PAUSED/STUCK/WAITING_FOR_HUMAN_INPUT 立即 break；FINISHED 时先跑 `Stop` hook（hook 可拒绝停止并回灌 feedback 强制续跑）；`stuck_detector.is_stuck()` 检测四类卡死模式（action-observation 重复、action-error 重复、monologue、交替模式，阈值可配）；WAITING_FOR_CONFIRMATION 在用户批准后转 RUNNING；随后调用 `agent.step()`。**特意不在 FINISHED 处 break**——允许并发 `send_message` 通过 FIFO 锁把状态改回 IDLE 后在同一次 run 内继续处理，实现"运行中追加消息"。超过 max_iteration 抛 `ConversationRunError`。
- **`send_message()`**：写入用户 `MessageEvent` 前，经 `agent.agent_context.get_user_message_suffix` 触发**知识技能**（`KeywordTrigger`/`TaskTrigger`，由 SKILL.md frontmatter 声明），把技能内容作为 `extended_content` 附加进事件并记录已激活技能（跳过重复激活）；FINISHED 状态自动转 IDLE。
- **持久化**：`persistence_dir` 下 `meta.json`（BASE_STATE，完整 state 序列化，敏感字段经 `Cipher`(Fernet, `OH_SECRET_KEY`) 加密，否则 redact）+ `EVENTS_DIR`（`EventLog`/FileStore 逐事件 JSON）。`ConversationState.create` 为 create-or-resume 工厂；`atexit` 注册清理；`title_utils.generate_conversation_title` 用 LLM 生成会话标题。
- **RemoteConversation**（881 行）：agent-server 的客户端镜像实现，通过 REST + WS 驱动远端会话、同步事件流，使 SDK 用户代码在本地/远程两种模式下保持一致。

### 5.3 LLM 层（`llm/llm.py`，1062 行）

- `LLM(BaseModel, RetryMixin, NonNativeToolCallingMixin)`：字段含 model / api_key(SecretStr) / base_url / usage_id（多 LLM 实例区分计费与日志，如 `h5card`、`data_update`、`condenser`）/ stream / temperature / num_retries（默认 5）/ timeout / reasoning_effort（low…xhigh/none）等。
- 双 API 形态：`completion()`（Chat Completions）与 `responses()`（OpenAI Responses API，支持 reasoning item 回传保持思维链）；均有流式变体，chunk 经 `LLMStreamChunk` 回调上抛（server 侧转成 SSE `delta` 帧）。
- 基于 **LiteLLM** 路由任意 provider（本项目走 DashScope OpenAI 兼容模式）；tenacity 重试；`llm_registry` 按 usage_id 注册多配置；`llm/router` 支持按规则路由不同模型；usage/费用/时延写入 `ConversationStats`，`OH_LOG_LLM_COMPLETIONS` 开启后产生 `LLMCompletionLog` 事件（`scripts/completion_logs_viewer.py` 可视化）。
- `NonNativeToolCallingMixin`：对不支持原生 function call 的模型以提示词模拟工具调用协议。
- 异常体系：`LLMContextWindowExceedError`、`FunctionCallValidationError` 由 Agent 循环分别处置（压缩 / 回灌纠错）。

### 5.4 事件系统（`event/`）

- 基类 `Event`（不可变，带 id/timestamp/source）与 `LLMConvertibleEvent`（可转 LLM Message）。核心事件：`MessageEvent`（user/agent 消息，含 extended_content/activated_skills/critic_result）、`ActionEvent`（tool_call、thought、reasoning_content、thinking_blocks、security_risk、summary）、`ObservationEvent`（tool 结果）、`SystemPromptEvent`（首轮注入系统提示与工具 schema）、`AgentErrorEvent`/`ConversationErrorEvent`（区分 Agent 级与会话级错误）、`Condensation`/`CondensationRequest`、`TokenEvent`、`PauseEvent`、`UserRejectObservation`、`LLMCompletionLog`。
- ★ **`UIEngineRequestEvent`**（server→client，**非** LLMConvertible，不进模型上下文）：携带 `ui_engine`（'a2ui'）、`request_id`、`tool_name`/`tool_call_id`（溯源）、`payload`（A2UI server_to_client 消息数组）、`meta`（surfaceId/messageType/requestId）。
- ★ **`UIEngineResponseEvent`**（client→server，**是** LLMConvertible）：携带 `protocol_version`（默认 "0.8"）、`request_id`、`client_message_id`（幂等键）、`routing_mode`（resume_only / enqueue_only / resume_if_waiting_else_enqueue）、`sender`（a2ui/web/android）、`surface_id`、`interaction_id`、`sequence`、`result`（userAction/error）。`to_llm_message()` 默认序列化为 `[ui_engine_response] {json}` 的 user 消息；`meta.as_user_json=true` 时仅注入纯 JSON（供要求"用户输入必须是纯 JSON"的提示词使用，如 plan 确认回传）。

### 5.5 工具系统与注册（`tool/registry.py`）

- 注册表 `_REG: dict[name, Resolver]` + `_MODULE_QUALNAMES`（工具名→模块 qualname；server 按需 import 触发注册，并持久化到会话 meta 的 `tool_module_qualnames`，恢复时重放）。`register_tool(name, factory)` 接受三种形态：ToolDefinition 实例（固定 executor，禁带 params）、子类（必须实现具体 `create(conv_state, **params)` classmethod）、可调用工厂。`resolve_tool(Tool(name, params), conv_state)` 在会话建立时解析实例；`create` 收到 `ConversationState`，因此工具可感知工作目录与会话上下文（deploy_tool 即从事件流提取 vin/card_title）。`RLock` 保证线程安全，重名注册告警。
- 内建工具：`FinishTool`（结束会话）与 `ThinkTool`（纯思考），由 `include_default_tools` 控制；两个定制 Agent 均声明 `include_default_tools=["FinishTool"]`。
- **terminal**：`terminal/factory.py` 优先 tmux 后端（`tmux_terminal.py`：持久 shell、后台命令、输出轮询），无 tmux/Windows 回退 `subprocess_terminal.py`；`metadata.py` 记录退出码/耗时；bashlex 解析命令结构；server 侧配套 `bash_router`/`bash_service` 提供 bash 事件检索与独立执行端点。
- **file_editor**：命令式 API（`view/create/str_replace/insert`），`utils/file_cache.py` 强制"先 view 后改"防盲改，`utils/history.py` 编辑历史，`utils/diff.py` 可视化 diff，binaryornot 探测二进制，`utils/encoding.py` 处理编码。
- **delegate**：多 Agent 委派——`spawn`（按 id + agent_type 创建子 `LocalConversation`，`register_agent` 工厂解析类型，共享父 LLM/workspace、上下文隔离、`max_children` 限流）与 `delegate`（线程并行分发、收集 `get_agent_final_response`），`DelegationVisualizer` 渲染并行树；异常统一转错误型 `DelegateObservation`。
- **preset**：`default.py`（`get_default_tools/get_default_agent`）、`planning.py`（只读工具 + PlanningFileEditor 限写 PLAN.md）、`gemini.py`、`gpt5.py`（apply_patch 风格）。

### 5.6 上下文管理（`context/`）

- **AgentContext**：`skills` + `system_message_suffix` + `user_message_prefix`；`view.py` 的 `View`/`ActionBatch` 把事件流组织为"批次视图"（同一 LLM 响应的并行 tool_calls 合并展示）。
- **Skills**：`Skill`（SKILL.md，frontmatter 含 name/description/allowed-tools/compatibility/triggers）、`KeywordTrigger`（正则/关键词）与 `TaskTrigger`。★本项目 `a2ui` 技能（`openhands-tools/openhands/tools/a2ui/SKILL.md`）通过 preset 的 `agent_context.skill_files` 挂载，约束 `a2ui_render` 调用规范（messages 必须是 JSON 数组、禁 code fence、每项单键、禁反斜杠转义引号），并给出正/反例与调用前自检清单。
- **Condenser**：`CondenserBase`（阈值/请求式，`handles_condensation_requests()`）→ `RollingCondenser` → `LLMSummarizingCondenser`（滚动窗口 LLM 摘要；定制 Agent 默认 `max_size=80, keep_first=6`，用 `usage_id="condenser"` 的 LLM 副本）；另有 `NoOpCondenser`、`PipelineCondenser`（组合）、`CondensationRequirement` 枚举。压缩产生 `Condensation` 事件替换历史以守住上下文窗口。
- **Prompts**：`FlexibleFileSystemLoader`（jinja2 自定义 loader，支持跨包模板路径）+ `render_template`，模板为 `.j2`（随包打包，见 `package-data`）。

### 5.7 安全体系（`security/`）

- `SecurityRisk` 枚举：LOW/MEDIUM/HIGH/UNKNOWN。
- `LLMSecurityAnalyzer`：依赖系统提示词内嵌的 `security_policy.j2` + `security_risk_assessment.j2`，由 LLM 在 tool 参数中内联标注风险（schema 层为每个工具追加 `security_risk` 字段）。
- `ToolNameSecurityAnalyzer`：按 `high_risk_tool_names` 清单定级、`default_risk` 兜底（a2ui_debug_agent 把 `memo_add/memo_delete` 定为 HIGH），适合弱模型/确定性场景。
- `ConfirmationPolicy`：`AlwaysConfirm` / `NeverConfirm` / `ConfirmRisky(threshold, confirm_unknown)`。命中时 `Agent.step` 置 WAITING_FOR_CONFIRMATION 并跳过执行；用户经 `POST /respond_to_confirmation` 或聊天框输入"确认/拒绝"（messages_router 做中英文词表映射）批准/驳回；驳回产生 `UserRejectObservation` 回灌 LLM。`FinishAction/ThinkAction` 按策略豁免。

### 5.8 MCP 集成（`mcp/`）

- `MCPClient(AsyncMCPClient)`：基于 fastmcp，提供 `call_async_from_sync` / `call_sync_from_async` 双向桥（Agent 循环同步、MCP 异步），`sync_close` 与 `__del__` 兜底释放，避免事件循环泄漏。
- `mcp_config`（preset 声明 `mcpServers`）→ 会话启动时连接各 MCP server（HTTP/SSE），拉取工具定义并注册为动态工具，支持 `tool_selection` 白名单（amap 仅暴露 `amap_maps_around_search`/`amap_maps_search_detail`/`amap_maps_weather`）、`auth` 鉴权头。0305 迭代优化了 MCP 启动时机（延迟到会话创建而非进程启动）与 preset 中 MCP 配置的解析路径。
- 本项目接入：百炼 WebSearch（带 API Key）、WebParser、高德、以及自研 weather/sports/stock/dinner/poetry MCP。

### 5.9 Agent Server 实现（`openhands-agent-server/`）

**启动流程**（`__main__.py` → `api.py`）：

1. `main()`：启用 faulthandler 崩溃诊断 + atexit 日志 → `init_env_urls()`（按 Docker 基础域名环境变量动态拼接 URL）→ 打印环境摘要 → uvicorn `Config("openhands.agent_server.api:api", ws="wsproto")` → 自定义 `LoggingServer`（记录 SIGTERM 等信号处理）。
2. `api_lifespan`：`init_agent_presets_manager()`（启动即加载预设，fail-fast）→ 并发启动 VSCode/Desktop(VNC)/ToolPreload 三个可选服务 → 进入 `ConversationService`（async context manager，恢复既有会话）→ `NacosRegistry.start()`（注册失败不阻断主流程）→ yield → 优雅停机（注销 Nacos、并发停止各服务）。
3. `_add_api_routes`：`server_details_router`（/alive、/health、/server_info，无鉴权）→ `/api` 前缀路由组（`OH_SESSION_API_KEYS` 非空时挂 API Key 依赖；浏览器 EventSource 无法自定义 header，故也支持 query 参数传 key）→ **sse_router 必须先于 event_router 注册**（否则 `/events/stream` 被 `/events/{event_id}` 吞掉）→ `sockets_router`（WS）→ `LocalhostCORSMiddleware` + `OH_ALLOW_CORS_ORIGINS` → 静态文件服务（`OH_STATIC_FILES_PATH`）。

**REST/WS/SSE 端点总览**：

| Router                                                                     | 代表端点                                                                                                                                      | 说明                                                                                                                                                                                                                                                                                                                                    |
| -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| conversation_router                                                        | `POST /api/conversations`（支持仅传 `agent_name`+`initial_message`）、`GET /search`、`GET /count`、`GET /{id}`、`POST /{id}/pause | resume`、`DELETE /{id}`、`POST /{id}/respond_to_confirmation`、`/generate-title`、`/ask`、`/condense`                                                                                                                                                                                                                         |
| messages_router                                                            | `POST /api/conversations/{id}/messages`                                                                                                     | ★统一入口：user_message / hitl_response（inquiry_id+response）/ a2ui_response（request_id、result、routing_mode、surface_id、interaction_id、sequence、meta、vin 透传）。WAITING_FOR_CONFIRMATION 下仅接受确认/拒绝词（中英文词表映射，否则 409）；WAITING_FOR_HUMAN_INPUT 下拒绝普通消息并回 `X-Pending-A2UI-Request-Id` 头引导前端 |
| sse_router                                                                 | `GET /api/conversations/{id}/events/stream`                                                                                                 | ★SSE：首帧 `event: endpoint` 告知 POST 地址（root_path 感知）；`Last-Event-ID`/`after_event_id` 断点续传（分页 catch-up 上限 500 条）；默认重放尾部 50 条；15s keep-alive；订阅队列 1000 满则丢最旧；优雅停机快速关流                                                                                                            |
| sockets                                                                    | `WS /sockets/events/{conversation_id}`、`WS /sockets/bash-events`                                                                         | 原生 WebSocket 通道（保留兼容，前端可切换）                                                                                                                                                                                                                                                                                             |
| event_router                                                               | `GET/POST /api/conversations/{id}/events`、`/events/search`、`/events/count`、`/events/{event_id}`                                    | 事件读写、分页检索、全文匹配                                                                                                                                                                                                                                                                                                            |
| data_updated_router                                                        | `POST /api/{agent_name}`                                                                                                                    | ★卡片数据刷新（keyWords/dataFormat），含节假日倒计时快速通道与"时钟类倒计时"排除规则（正则判别）                                                                                                                                                                                                                                       |
| file_router                                                                | `POST /api/file/upload/{path}`、`GET /api/file/download/{path}`、`GET /api/file/download-trajectory/{id}`                               | 工作区文件上传下载、会话轨迹打包                                                                                                                                                                                                                                                                                                        |
| git / bash / workspace / skills / tool / vscode / desktop / server_details | 见 §4.6                                                                                                                                      | Git 变更、bash 执行、工作区浏览、技能同步、工具清单、VSCode/VNC、探活                                                                                                                                                                                                                                                                   |

**EventService（每会话一个，1100+ 行）**：

- 持有 `LocalConversation`；`start()` 装配事件回调（持久化 + `_fanout_event` 广播 WS/SSE 订阅者 + webhook）；`run()` 在线程池执行同步的 `conversation.run()`，经 `_emit_event_from_thread` 线程安全回投事件到 asyncio 循环。
- ★ **LLM 流式 delta 链路**：`_setup_llm_log_streaming` 挂 token 回调 → `_handle_llm_stream_chunk` 提取文本增量（`_extract_text_delta`）与思考/工具调用参数增量（`_extract_think_tool_delta`，含部分 JSON 的 thought 预览 `_extract_thought_preview_from_partial_json`）→ `_flush_llm_delta` 聚合下发 SSE `delta` 帧（`delta_kind=llm.text.delta`），实现打字机效果。这正是"plan_think/design_result 必须由 LLM 直接输出文本才能流式"这一提示词设计的底层原因（代码层无法"补发 MessageEvent 模拟流式"）。
- ★ `_monitor_plan_confirm_timeout`：plan_result 确认超时监控（10 分钟熔断，超时自动拒绝防止会话悬挂）。
- 其它：`respond_to_confirmation`、`reject_pending_actions`、`generate_title`、`ask_agent`、`condense`、`update_secrets`、`set_confirmation_policy/set_security_analyzer`、`_publish_state_update`、`_setup_stats_streaming`（用量统计推送）。

**ConversationService（801 行）**：

- `start_conversation`：`resolve_start_conversation_request` 把 `agent_name` 展开为完整配置（preset 解析 + env 插值），创建 `StoredConversation`（meta.json）+ EventService；`OH_WORKSPACE_PER_CONVERSATION=1` 时按会话 id 建独立项目目录。
- ★ **重启恢复双兜底**：`_hydrate_missing_llm_api_key_from_env`（未配 OH_SECRET_KEY 时 meta 中 api_key 被 redact，恢复时从 `LLM_API_KEY`/`OPENAI_API_KEY` 回填，否则 LiteLLM 报"api_key must be set"）；`_hydrate_agent_context_skills_from_preset_on_restore`（按 agent_name 重新 resolve preset 刷新技能内容，保留持久化 workspace 路径与 api_key）——保证升级后 skill/preset 变更即时生效。
- Webhook：`WebhookSubscriber`/`ConversationWebhookSubscriber` 批量缓冲事件 POST 到配置 webhook（`_flush_after_delay` 防抖 + `_cancel_flush_timer`）。
- 单例 `get_instance(config)` + `__aenter__/__aexit__` 管理全部 EventService 生命周期。

**NacosRegistry（279 行，零第三方依赖，仅 requests）**：

- `load_nacos_config`：环境变量装配；注册 IP 优先级 `NACOS_IP` → `POD_IP`（K8s downward API）→ UDP connect 8.8.8.8 自动探测本机 IP。
- `start()`：`NACOS_ENABLED` 为真时登录（`/nacos/v1/auth/login` 取 accessToken）→ 注册 ephemeral 实例（`/nacos/v1/ns/instance`）→ 独立 Session + 独立线程心跳（5s，`/nacos/v1/ns/instance/beat`；失败自动重新登录并重注册）。
- `stop()`：优雅停机显式注销；kill -9 时依赖 ephemeral 实例心跳超时自动摘除。注册/心跳/注销全程结构化日志。

### 5.10 定制 Agent 实现细节

**`AndroidCardMakerAgent`**（`sdk/android_card_maker_agent/agent.py` 537 行 + `prompts/system_prompt.j2` 62KB/591 行）：

- 覆写 `step()` 包一层 `_wrapped_on_event` 事件包装器：
  - **XML 伪工具调用纠偏**：用正则检测 assistant 文本中形如 XML 标签或 function 标记的错误工具调用写法（排除 plan/design/thought/details/summary 等合法标签）。若识别出的"工具名"在已知工具列表且尚无对应 observation，则注入一条 user 角色 WARNING 消息，强制模型改用 function call 重试；若该工具已有 observation 则跳过干预，避免重复调用。
  - **thought 归属拆分**：`plan_tool`/`ui_tool` 的 thought 保留在工具事件内（前端可折叠展示）；其他工具（如 file_editor）的 thought 拆分为独立 `MessageEvent` 并清空 ActionEvent.thought——让 plan_think/design_result 以普通聊天消息形式流式呈现，而不是挂在工具卡片上。
- **不中断执行兜底（auto-continue）**：基类在"本轮无 tool_calls 但有文本输出"时置 FINISHED，会导致模型仅输出 plan_think/design_result 还未发起工具调用就提前终止。定制逻辑在满足「FINISHED + 有 assistant 文本 + 无 action」时自动把状态改回 RUNNING 再跑一轮 step，给模型下一轮发起 plan_tool/file_editor 调用的机会；按"最近一条用户消息 id"计数限流，`max_auto_continues=8`，防止无限循环。
- **Act 阶段 Deploy 强制兜底**（`_enforce_act_phase_deploy`）：依次检查 `_is_in_act_phase`（用户消息含 confirm_plan 或 mode=act，或已有 plan_tool 调用）、`_has_coding_result`（事件流中 file_editor 写过 h5_code.html 且文件真实存在）、`_has_deploy_executed`（未调用过 deploy_tool）、无 pending 的 deploy_tool action（防止与模型自主调用重复，避免 OBS 重复上传/MQTT 重复推送）、状态允许继续——全部满足时代码直接构造 `DeployAction(action="execute", html_path="h5_code.html")` 执行部署，合成 tool_call_id 为 forced_deploy_call 的 `ActionEvent` 下发。**关键约束**：html_path 必须传相对路径（deploy_tool 内部拼工作区前缀，传绝对路径会被二次拼接导致"HTML 文件不存在"→截图永远失败）。失败不中断流程，向用户输出错误说明。
- **工厂函数** `get_android_card_maker_agent`：注入北京时间（`Asia/Shanghai` ZoneInfo）的 today_date/today_date_cn/current_time_cn/current_time_iso 到提示词；默认 `LLMSummarizingCondenser(max_size=80, keep_first=6)`（condenser 用独立 `usage_id="condenser"` 的 LLM 副本）；从环境变量装配 MCP（websearch/weather/sports/stock/dinner/poetry）；`register_android_card_maker_tools()` 返回最小工具集（file_editor/glob/grep/plan_tool/ui_tool/time_tool/chinese_holiday_tool/deploy_tool/card_template_tool）；模块加载时显式 `import openhands.tools.chinese_holiday_tool` 确保注册。
- **系统提示词**（591 行 j2 模板）核心约束：
  - **卡片类型→模板强映射**：新闻/热点→news、星座/运势→horoscope、每日一句→daily_quote、百科→encyclopedia、菜谱→先调 dinner MCP（含 coverImage）再用 dinner 模板、古诗→先调 poetry MCP（含 bgImageUrl）再用 daily_poem 模板、刷新型（天气/股票/体育/周边/榜单）→general_refresh、放假倒计时→先调 chinese_holiday_tool 再用 holiday_countdown、呼吸训练→breathing_trainer、学汉字→learn_characters、2048/转盘/泡泡龙/扫雷/数独/华容道/五子棋→各自专属模板（打地鼠/俄罗斯方块仅限用户原话包含）、控件交互型（倒计时/计时器/翻牌/敲木鱼等）→general_game、纯文本展示→general。
  - **强制注入规则**：general_refresh 的 `renderNews(items)` 是空占位 `[AGENT_IMPLEMENT]`，必须在 card_template_tool 之后、deploy 之前用 file_editor(str_replace) 注入完整渲染逻辑；general/general_game 的 `card__content`、`[AGENT_CUSTOM_CSS]`、`[AGENT_CUSTOM_SCRIPT]` 为空占位，必须注入实际内容后才许 deploy；general_refresh 调模板工具时必须传 `data` 首屏数据（严禁空数组）。
  - **外链资源禁令**（所有模板通用）：严禁引用外部图片/字体/CSS/JS CDN/占位图服务；图片 URL 只能用 MCP 实际返回的 coverImage/bgImageUrl 字段；无图时用 CSS 色块/emoji 代替。原因：车机环境无法访问任意外链，且外链会导致部署截图超时失败。
  - **时效性**：资讯必须是当天数据；搜索关键词必须明确包含当天日期；对 MCP 返回结果严格筛选，禁止混入昨天及更早数据。
  - **距离信息屏蔽**：周边推荐/榜单类卡片严禁包含距离/里程信息。
  - **Tool 调用格式红线**：所有工具必须且只能用 function call；禁止 XML 文本、Markdown 代码块等文本格式包装工具调用；XML 标签仅用于 plan/design 等纯文本思考的流式输出。
  - **Plan/Act 两阶段输出规范**：Plan 阶段（mode="plan"）第一步执行拒识检查（图片类等不支持需求 should_reject），随后 DeepThinkText（流式分析文本）→ PlanResult（仅通过 plan_tool 输出 JSON：info_summary/card_type/info_category/card_title/time/card_style/should_reject）；Act 阶段（mode="act"+confirm_plan）必须完整执行 DesignResultText（第一步必须流式输出设计文档，禁止直接调工具）→ SaveDesign（file_editor 写 design_result.md）→ WebSearch（百炼 MCP，在 design_result.md 之后、Coding 之前）→ CodingResult（card_template_tool 填模板/覆盖写 h5_code.html，该轮不输出聊天文本）→ Deploy → Finish；收到 revise_plan 必须回 Plan 阶段重新规划。
  - **Plan 承诺强制对齐**（最高优先级）：调用 card_template_tool 或写 h5_code.html 前，必须回顾 DeepThinkText 中向用户做出的所有关键承诺，逐条对照即将写入的 data/key_words/data_format 做一致性校验，发现矛盾立即丢弃数据重新搜索或修正。

**`DataUpdatedAgent`**（`sdk/data_updated_agent/data_updated_agent.py` 215 行 + `prompts/system_prompt.j2` 21KB）：

- 结构同源：覆写 `step()` 做 XML 伪调用纠偏（function 标记检测 + WARNING 回灌）与 auto-continue 兜底（max_auto_continues=8）；`include_default_tools=["FinishTool"]`；`system_prompt_filename="system_prompt.j2"`。
- 差异点：**非流式**（preset 中 `stream: false`，一次性拿全结果，服务于同步 HTTP 刷新接口）；工具集只有 `mcp_result_tool`；每次 step 记录 `[DATA_UPDATE]` 结构化耗时日志（elapsed/emitted_action/emitted_text），便于线上排查刷新慢问题。
- 工厂 `get_data_updated_agent`：从环境变量装配同样的 6 个 MCP；默认同款 Condenser。
- **服务端编排** `data_updated_conversation.py`（`DataUpdatedConversation`）：临时会话即用即焚；`_truncate_websearch_snippet` 对 websearch observation 瘦身（每条 page 的 snippet 截断至 500 字，删除 hostlogo/url 元数据字段，节省约 25% observation token）；dinner MCP 随机菜名注入（`_RANDOM_DISH_POOL` 30+ 道荤素汤主食——因 dinner MCP 按菜名相似度匹配，固定 query"今晚吃什么"每次会命中同一道菜，无明确菜名时注入随机菜名让每次刷新返回不同菜品）；运行结束从事件流提取 `mcp_result_tool` 的 data 组装响应。
- **路由层** `data_updated_router.py`：`POST /api/{agent_name}` 接收 `{keyWords, dataFormat}`；节假日倒计时**快速通道**（`_is_holiday_countdown` 判别：标准节日名单 + 别名映射表【新年→元旦、过年→春节、五一→劳动节、十一→国庆节等】+ 通用倒计时关键词，且用 `_is_time_countdown` 正则排除"30秒/10分钟/闹钟/定时器"等时钟类倒计时）——命中后不走 Agent，纯代码生成节日日期（`chinese_holiday.get_future_holidays`，100% 准确）+ LLM 单次 completion 生成 15 字内早安鼓励语（约 500ms），失败自动降级回 Agent 流程；常规通道走 `DataUpdatedConversation`，全程记录 REQUEST IN/OUT 结构化日志（agent/keyWords/elapsed）。

### 5.11 定制工具实现细节（openhands-tools）

| 工具                           | 名称                                          | 实现要点                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------------------------------ | --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **a2ui**                 | `a2ui_render`                               | Action：surface_id/request_id/wait_for_user_action/messages/meta。`_coerce_messages_and_attach_meta` model_validator 做**永不抛错**的宽松解析：字符串化 JSON → `_parse_json_array_lenient`（剥 code fence、最多 4 轮反转义、双重解码）；`_normalize_messages` 规范化（丢弃非法项、剥多余键、多键对象按 surfaceUpdate→dataModelUpdate→beginRendering→deleteSurface 顺序拆分为单键对象），修复统计写入 meta（a2uiDroppedMessageItems 等）避免 AgentErrorEvent 重试风暴。发 `UIEngineRequestEvent`；wait_for_user_action=true 时置 WAITING_FOR_HUMAN_INPUT + pending_a2ui_request_id。协议资产在 `a2ui/0.8/`：JSON Schema（server_to_client/client_to_server/standard_catalog_definition）、协议文档、TypeScript eval 评测套件 |
| **ui_tool / plan_tool**  | `ui_tool` / `plan_tool`                   | 同契约双实现（plan_tool 为 ui_tool 的语义化别名）：仅支持 `plan_result` 类型；payload 包装为 `[{plan_result:{content}}]`；content 结构含 info_summary/card_type/info_category/card_title/time/card_style/should_reject；发出后**无条件**置 WAITING_FOR_HUMAN_INPUT（plan_result 必交互）。前端 `PlanResultRenderer.tsx` 渲染确认卡片                                                                                                                                                                                                                                                                                                                                                                                                |
| **hitl**                 | `send_inquiry`                              | Action 只有 prompt 字段；executor 是**安全兜底**（返回空响应不阻塞）——真实流程由 `Agent.step` 的 HITL gating 拦截：不执行工具、置 WAITING_FOR_HUMAN_INPUT、由前端渲染 ActionEvent 中的问题，用户回答经 `POST /messages`(type=hitl_response, inquiry_id, response) 注入匹配的 `ObservationEvent(action_id)` 后恢复                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **deploy_tool**          | `deploy_tool`                               | impl 859 行。四个 action：take_screenshot（Puppeteer 脚本，明/暗双主题，并发截图用随机 userDataDir 防 SingletonLock 冲突）、upload_to_obs（遍历工作区 .html/.md/.png 逐个上传，URL 域名替换为 CDN 域名，截图映射 light.png/dark.png）、send_notification（MQTT 推送网关，携带 card_name/category_name/vin/session_id）、execute（串联三步，截图失败仅告警不中断）。从事件流提取上下文：`_get_vin_from_events`（UIEngineResponseEvent.result.vin，兜底 TEST_VIN）、`_get_plan_info`（plan_tool observation 的 card_title/category_name）。环境变量：DEPLOY_UPLOAD_API_URL/DEPLOY_MQTT_PUSH_API_URL/DEPLOY_GET_URL_API/SCREENSHOT_SCRIPT_PATH                                                                                                 |
| **card_template_tool**   | `card_template_tool`                        | 模板源在 `doc/templates/`（20 个 HTML）。`_fill_template`：静态模板（whac_a_mole/tetris/breathing_trainer/learn_characters/health_recipes/bubble_shooter/minesweeper/sudoku/klotski/gomoku）直接拷贝；数据驱动模板注入 `window.loadData`（data 参数）、`window.keyWords`、`window.dataFormat`、替换 [TITLE]/[CARD_TITLE]/[INSTRUCTIONS] 占位符。`robust_json_loads` 四级容错（标准 json → json_repair 修复未转义引号/缺失逗号 → 从尾部闭合符截断重试 → ast.literal_eval 兼容 Python 字面量）；`normalize_data` 递归解析字符串化元素并展平嵌套列表。news/horoscope 有专属数据处理分支（如星座 date 强制为今天）                                                                                                                 |
| **mcp_result_tool**      | `mcp_result_tool`                           | Action.data 为搜索结果数组；`coerce_data_to_list` validator 自动 json.loads 字符串化的 data（LLM 常见错误）；Observation 原样回传 data，供 DataUpdatedConversation 从事件流提取                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **active_memory**        | `memo_get` / `memo_add` / `memo_delete` | 封装 a2ui-demo 主动记忆 API（POST /memo/get、/memo/add、/memo/del）；mem_id 默认 1234671（用户 id）、vin 默认 test-a2tui；add 要求 datetime 为 YYYY-MM-DD HH:mm:ss 格式、content 禁写敏感信息；delete 的 content_ids 必须来自 memo_get 返回（禁止编造）。memo_add/delete 标记 destructiveHint=True，配合 a2ui_debug_agent 的 ToolNameSecurityAnalyzer 定为 HIGH 风险需确认                                                                                                                                                                                                                                                                                                                                                                      |
| **chinese_holiday_tool** | `chinese_holiday_tool`                      | 中国法定节假日与农历查询（server 侧 `chinese_holiday.py` 同源实现，供快速通道复用），holiday_countdown 卡片的数据来源                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **time_tool**            | `time_tool`                                 | 获取当前系统日期时间；配合"公网 HTTP 服务器 Date 响应头校准"机制（`utils.get_network_time`，容器系统时间不可信时从公网取真实日期，并支持清除网络时间缓存）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **tom_consult**          | `tom_consult`                               | 基于 tom-swe 包的 ToM（Theory of Mind）咨询工具，独立 executor                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **delegate**             | `delegate`                                  | spawn/delegate 双命令多 Agent 委派（见 §5.5），含 registration.py（register_agent 工厂）与 visualizer.py（并行树可视化）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **browser_use**          | `browser_use`                               | browser-use 库封装，含独立 server.py、Windows 实现分支（impl_windows.py）与 logging_fix                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **preset**               | —                                            | default（get_default_tools/get_default_agent）、planning（规划 Agent：Glob/Grep/PlanningFileEditor 限写 PLAN.md）、gemini（gemini 系四工具）、gpt5（apply_patch 风格）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |

### 5.12 前端实现（frontend_simple）

- **入口**：`index.html` + `index.tsx` + `App.tsx`（37KB 主应用：会话列表/聊天/预览三栏布局）。
- **通讯层** `services/`：
  - `api.ts`：axios 实例；`API_BASE_URL` 三级推导（VITE_API_URL 环境变量 → localhost 默认 8000 端口 → 同源 origin，适配 Nginx 转发的 SIT/UAT）；直接 import 仓库根 `agent_presets.json` 渲染 Agent 下拉列表；健康检查先 /health 后 /alive。
  - `conversation-manager.ts`（52KB 核心）：REST 负责会话列表/历史事件拉取/发消息；实时通道**双实现**——WebSocket（`/sockets/events/{id}`，含 0.0.0.0→localhost 兜底转换）与 SSE（`EventSource` 连 `/api/conversations/{id}/events/stream`），统一经 `WebSocketListener` 接口回调（onEvent/onConnectionStateChange），Header 组件可切换 ws/sse；localStorage 持久化会话的 agent_name。
  - `sse.ts`：SSE URL 构造（root_path/query 参数拼接）。
- **渲染层** `components/`：
  - `a2ui/A2UIRenderer.tsx`（18KB）+ `a2ui/processor.ts`（15KB）：A2UI v0.8 协议解析与渲染引擎（surfaceUpdate 组件树/dataModelUpdate 数据模型/beginRendering/deleteSurface），userAction 回传。
  - `ui_tool/PlanResultRenderer.tsx`：plan_result 确认卡片（确认/修改按钮 → a2ui_response）。
  - `ChatWindow.tsx`（34KB）：事件流渲染（MessageEvent markdown、ActionEvent 工具卡、delta 打字机流、确认卡、问询卡）；`ChatArea`/`Header`/`MainLayout`/`PreviewAreaWithTabs`（42KB，H5 卡片 iframe 预览 + 事件/日志多 Tab）。
- **状态** `stores/`（zustand）：conversation-store、preview-store、chat-composer-store、android-mock-store（模拟车机端）、ui-mock-result-store。
- **测试脚本**：`test_session_flow.js`、`test_full_flow_with_start.js`、`test_conversation_id_only.js`（Node 端全流程联调脚本）。
- **演进说明**：`new_agent_dev_doc/frontend_simple-后端接口对齐与重写方案-v20260118.md` 记录了前端从旧简化后端对齐到 openhands-agent-server 新接口体系的重写方案。

### 5.13 工作区与沙箱（openhands-workspace）

- `LocalWorkspace`（SDK 内）：默认实现，本地目录即工作区，路径隔离。
- `DockerWorkspace`（`docker/workspace.py` + `dev_workspace.py`）：容器级隔离，容器内自动启动 agent-server，资源限额（CPU/内存）；`docker/build.py`（800+ 行）负责运行时镜像构建（读 uv workspace members、注入 SDK_SHA/GITHUB_REF 版本信息、构建缓存目录管理、GitHub Actions 输出集成）。
- `ApptainerWorkspace`：HPC 场景的 Apptainer 沙箱。
- `CloudWorkspace` / `RemoteAPIWorkspace`：连接远端 agent-server（多实例/集群），本地 SDK 代码零改动切换。

### 5.14 持久化与数据流

```
OH_CONVERSATIONS_PATH/
└── <conversation_id>/
    ├── meta.json          # ConversationState 完整序列化（agent 配置/workspace/策略/
    │                      #   tool_module_qualnames/secrets[Cipher 加密或 redact]）
    └── events/            # 逐事件 JSON 文件（EventLog/FileStore）
OH_WORKSPACE_PROJECTS_ROOT/
└── <conversation_id>/project/   # 每会话独立工作区（h5_code.html、design_result.md 等产物）
OH_BASH_EVENTS_DIR/              # bash 事件文件
```

一条用户消息的完整数据流：`POST /messages` → EventService.send_message → conversation.send_message（技能触发）→ MessageEvent 持久化+广播 → run 循环 → agent.step → prepare_llm_messages（事件→消息，必要时 Condensation）→ make_llm_completion（流式 chunk→SSE delta）→ tool_calls 解析（args 修复/风险提取/摘要）→ ActionEvent → [HITL/确认门控] → ToolExecutor → ObservationEvent → 下一轮 step … 直至 FINISHED/FinishTool → 状态广播 → 前端渲染。

### 5.15 可观测性与运维工具（scripts/）

- `conversation_viewer.py`：会话事件流离线查看器。
- `completion_logs_viewer.py`：LLMCompletionLog 事件可视化（prompt/response/token/耗时）。
- `check_import_rules.py` / `check_tool_registration.py`：CI 级架构守护（跨包 import 规则、工具注册完整性）。
- `render_examples_report.py`：示例运行报告生成。
- `build_config_template.py` + `agent_server_var.xxxx` + `agent_server_config.json`：部署配置模板生成。
- `agent_server_ui/`：内置静态调试 UI（index.html + app.js，快速连服务调试）。
- `websocket_client.html`：独立 WS 调试页。
- Laminar（lmnr）：`maybe_init_laminar()` + `@observe` 装饰器全链路追踪（agent.step/conversation.run 等）。

---

## 6. 开发计划

### 6.1 迭代时间线（依据 git 历史与 new_agent_dev_doc 设计文档）

项目自 **2026-01-09** 启动（初始提交 "Initial maas-agent-v2"），至 **2026-09-07** 共 217 次提交，当前处于持续迭代维护期。主要阶段：

| 阶段                 | 时间       | 主题                                 | 关键产出                                                                                                                                                                                                                                                                                                        |
| -------------------- | ---------- | ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **奠基期**     | 2026-01    | OpenHands SDK v1.9.1 引入与架构认知  | 《项目认知总结》《AgentServer代码分析》《Agent实现细节》《Agent开发规范与流程》；四包 monorepo 搭建                                                                                                                                                                                                             |
| **方案期**     | 2026-01~02 | AndroidAssistantAgent 三任务方案设计 | 任务A（插件脚本）/任务B（GUI 控件协议）/任务C（H5 卡片）方案 V1、任务C PRD 与技术设计；A2UI 端云闭环协议评估；HITL-as-MCP 调研                                                                                                                                                                                  |
| **0305 迭代**  | 2026-03    | 卡片 Agent 核心链路成型              | AndroidCardMakerAgent Prompt 改进方案；MCP 启动时机与 agent 初始化配置优化；plan_think/design_result 流式输出方案 v1→v2→v3（确立"文本流式走 LLM token delta、交互等待走 plan_tool"的架构）；ui_tool 流式输出与 HITL 交互统一改造                                                                              |
| **通讯改造期** | 2026-01~03 | 前后端通讯框架演进                   | HTTP+SSE 替换 WS 方案调研与落地（对齐 MCP 传输风格，保留 WS 双通道）；前后端接口文档；frontend_simple 后端接口对齐与重写（v20260118）                                                                                                                                                                           |
| **0402 迭代**  | 2026-04    | 数据更新体系                         | 《数据更新技术与Agent设计方案》：DataUpdatedAgent + DataUpdatedConversation + data_updated_router 全链路；news 卡片模板自动/手动刷新机制（防抖 10s、时间戳防缓存、API 地址动态推导）                                                                                                                            |
| **主动记忆期** | 2026 中    | 主动记忆 a2ui-demo                   | memo_get/add/delete 工具封装技术方案与接口文档；a2ui_debug_agent 预设（ConfirmRisky + ToolNameSecurityAnalyzer）                                                                                                                                                                                                |
| **生产化期**   | 2026-07~09 | 稳定性与生产接入                     | Nacos 服务注册/心跳/注销（含日志增强）；10 分钟熔断策略；公网时间校准（容器时间不可信）；VIN 码透传修复；并发截图 SingletonLock 修复；json_repair 容错；外链资源获取图片导致截图卡死修复；刷新排队问题修复；各类卡片模板与提示词持续调优（美食榜、每日一句/百科字数控制、星座日期强制今天、中文引号红线规则等） |

### 6.2 当前状态

- **已上线能力**：H5 卡片生成全链路（Plan→Confirm→Act→Deploy→MQTT 通知车机）、卡片数据刷新（含节假日快速通道）、A2UI 交互渲染、HITL 问询、主动记忆 demo、Nacos 微服务注册。
- **模板库**：20 个 H5 模板覆盖资讯/工具/游戏三大类，持续按业务反馈增补。
- **模型策略**：deepseek-v3.1（通用推理）+ qwen3-coder-plus（代码/卡片生成），经 DashScope 网关；针对弱模型行为（XML 伪调用、字符串化 JSON 参数、漏传 data）建立了多层代码级兜底。
- **已知技术债**（从代码注释与提交记录归纳）：
  - `ui_tool` 与 `plan_tool` 为同契约重复实现，待统一；
  - 卡片模板放在 `doc/templates/`（文档目录），与 `card_template_tool` 强耦合（相对路径回溯 4 级定位），打包发布（pyinstaller/MANIFEST）需特别注意；
  - `deploy_tool` 的 OBS/MQTT 端点依赖环境变量，缺少本地 mock 联调手段；
  - AndroidCardMakerAgent 的 Act 阶段流程强制（deploy 兜底）是提示词+代码双保险，长期应演进为显式工作流引擎（状态机编排）而非提示词约束；
  - `active_memory` 的 mem_id/vin 仍是 demo 默认值（1234671/test-a2tui），待接入真实用户体系；
  - `.env` 中含明文 API Key，生产部署应迁移至密钥管理（K8s Secret/Vault）。

### 6.3 后续规划方向（依据设计文档中的里程碑与待办）

1. **任务A/任务B 落地**：三任务方案中，任务C（H5 卡片）已完整落地；任务A（明确指令→插件工具脚本，前端插件执行服务无 UI 链路）与任务B（模糊指令→GUI 控件协议 JSON，前端预置卡片渲染 + 控件事件回传）仍以设计文档形态存在（含控件协议 Schema：version/layout.sections[].controls[]/actions.submit/telemetry，控件类型 slider/select/button/input/toggle/stepper/datepicker/textarea，binding 支持 `${value}` 占位），是下一阶段的主要扩展方向。
2. **隔离与多租强化**：按方案文档推进"状态 Redis + 构建容器化（DockerWorkspace/RemoteAPIWorkspace）+ 产物对象存储"的混合生产架构；构建资源限额（cgroup per build）、队列 + 容器池并发控制、构建超时回收。
3. **存储升级**：会话态/白名单从内存+TTL 迁移 Redis/KV（持久/HA）；临时 workspace 从本地目录升级 NFS/共享卷或对象存储+短期卷。
4. **卡片版本化与事件通知**：完善 CARD_BUILD_DONE / CARD_VERSION_READY 事件语义，支持卡片版本迭代与断线续跑（会话态持久化 workspace 元数据）。
5. **A2UI 协议演进**：基于 0.8 版协议与 eval 评测套件（a2ui/0.8/eval，TypeScript schema matcher）持续迭代标准 catalog、端云闭环协议与 HITL 复用（《A2UI-端云闭环协议与HITL复用评估》中的统一交互链路改造任务清单）。
6. **提示词工程体系化**：延续《AndroidCardMakerAgent-提示词规范研究与改造方案》与 prompt-engine-guide，把"红线规则"沉淀为可回归评测的提示词测试集（结合 a2ui eval 框架）。
7. **可观测性增强**：Laminar 全链路追踪在生产环境启用；请求入口 header 日志（多容器追踪，已做）扩展到 trace-id 贯穿；LLM 成本/时延看板（ConversationStats 已有数据基础）。
8. **上游生态对齐**：跟随 OpenHands SDK 上游版本演进（当前 1.9.1），持续评估 condenser/critic/hooks/observability 新特性对定制 Agent 的收益。

---

## 附录：快速上手

```bash
# 1. 环境准备（Python 3.12 + uv >= 0.8.13）
make build                     # uv sync --dev + pre-commit install

# 2. 配置 .env（LLM_API_KEY / LLM_MODEL / OH_* / NACOS_* / DEPLOY_* / OH_MCP_SERVERS_*）

# 3. 启动 Agent Server（默认 :8000，API 文档 /docs）
uv run agent-server --host 0.0.0.0 --port 8000

# 4. 启动前端（frontend_simple/）
cd frontend_simple && npm install && npm run dev

# 5. 本地单进程跑卡片 Agent（无需 server）
uv run python examples/01_standalone_sdk/34_android_card_maker_local.py

# 6. 质量保障
make format && make lint
uv run pytest tests/sdk tests/tools        # 单元
uv run pytest tests/ -m integration        # 集成
uv run pre-commit run --all-files
```

**创建会话示例**（使用预设）：

```bash
curl -X POST http://localhost:8000/api/conversations \
  -H 'Content-Type: application/json' \
  -d '{
    "agent_name": "android_card_maker_agent",
    "initial_message": {
      "role": "user",
      "content": [{"type": "text", "text": "{\"mode\":\"plan\",\"query\":\"做一张今日新闻卡片\"}"}],
      "run": true
    }
  }'
# 订阅事件流：GET /api/conversations/{id}/events/stream (SSE)
#             或 WS /sockets/events/{id}
# 用户交互回传：POST /api/conversations/{id}/messages (type=a2ui_response)
```

---

> 本文档基于对项目源码（四包 + 前端 + 脚本）、配置（agent_presets.json/.env/pyproject/Makefile）、设计文档（new_agent_dev_doc 40+ 篇、doc/ 官方架构文档）与 git 历史（217 commits）的通读整理生成，供新成员快速建立全局认知。深入细节请结合 `new_agent_dev_doc/` 下各专题方案文档阅读。
