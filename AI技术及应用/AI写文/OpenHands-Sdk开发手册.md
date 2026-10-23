# OpenHands SDK 开发手册：架构全解、运行原理与 AI Agent 应用实战

> 本文基于 software-agent-sdk 仓库源码（v1.56.0）撰写，覆盖：整体介绍 → 完整项目大纲 → 逐模块功能细节 → Agent 运行逻辑深度剖析 → 完整实战设计（AI 旅游攻略规划 Agent：开发计划、技术架构与实现方案）。

---

## 目录

1. [OpenHands SDK 整体介绍](#一openhands-sdk-整体介绍)
2. [完整项目大纲](#二完整项目大纲)
3. [核心模块通俗详解（精简版）](#三核心模块通俗详解精简版)
4. [Agent 运行逻辑深度剖析](#四agent-运行逻辑深度剖析)
5. [实战：设计一个 AI 旅游攻略规划 Agent（TripSmith）](#五实战设计一个-ai-旅游攻略规划-agenttripsmith)
6. [总结与学习路线](#六总结与学习路线)

---

## 一、OpenHands SDK 整体介绍

### 1.1 它是什么

OpenHands Software Agent SDK 是 OpenHands 团队开源的**生产级 AI 编程智能体开发框架**，提供三种接入形态：

- **Python SDK**（`openhands-sdk` 包）：进程内直接构建和运行 Agent
- **Agent Server**（`openhands-agent-server` 包）：把 Agent 运行时包装成 REST + WebSocket 服务
- **TypeScript Client**（`clients/typescript/`）：浏览器兼容客户端，驱动上游的 Agent Canvas Web UI

它不是某个具体的 AI 产品，而是"造 Agent 的引擎"——OpenHands CLI 和 OpenHands Cloud 的底层都是它。在 SWE-bench 软件工程基准上取得 77.6 分，属于业界第一梯队。

### 1.2 设计哲学

| 设计决策                                                                                | 带来的能力                                     |
| --------------------------------------------------------------------------------------- | ---------------------------------------------- |
| **事件溯源（Event Sourcing）**：一切行为皆不可变事件，追加式存储                  | 断点续传、实时 UI、完整审计、对话分叉（fork）  |
| **本地/远程同构**：`Conversation` 工厂根据 Workspace 类型自动选择本地或远程实现 | 一套代码，从笔记本无缝迁移到 Docker 沙箱/云端  |
| **强类型工具协议**：Action → Executor → Observation 三元组，全部 Pydantic 模型  | 工具参数自动进入 LLM 函数调用 Schema，类型安全 |
| **模型无关**：LLM 层基于 LiteLLM 统一网关                                         | 一套代码切换 OpenAI/Anthropic/Bedrock/本地模型 |
| **可扩展一切**：Skills、Hooks、Plugins、Subagents、Condenser 均为注入点           | 不改框架源码即可定制 Agent 行为                |

### 1.3 适用场景

- 一次性任务（生成 README、修 Bug）、例行维护（升级依赖、批量重构）
- 多 Agent 协作的大型工程任务（重构、重写）
- **非编码类 Agent 应用**：框架的工具/技能/子代理机制是通用的，任何"LLM 决策 + 工具执行"的应用都能构建（本文第五章的旅游攻略规划 Agent 就是一例）

---

## 二、完整项目大纲

### 2.1 Monorepo 顶层结构

```
software-agent-sdk/
├── openhands-sdk/            # 核心 SDK（运行时协议 + 引擎）
├── openhands-tools/          # 内置环境交互工具集
├── openhands-workspace/      # 工作空间实现（本地/Docker/Apptainer/云/Agent沙箱）
├── openhands-agent-server/   # Agent 服务器（FastAPI 服务化运行时）
├── clients/typescript/       # TypeScript 客户端（镜像 REST/WS 契约）
├── examples/                 # 5 大类示例
│   ├── 01_standalone_sdk/    #   26+ 个单机 SDK 示例
│   ├── 02_remote_agent_server/ # 17 个远程服务示例
│   ├── 03_github_workflows/  #   CI/CD 集成示例
│   ├── 04_llm_specific_tools/#   特定 LLM 工具示例
│   └── 05_skills_and_plugins/#   技能与插件示例
├── tests/                    # 按域划分：sdk/tools/workspace/agent_server/integration
├── scripts/                  # 辅助脚本（对话查看器、补全日志查看器等）
└── Makefile / pyproject.toml / uv.lock   # uv 工作区管理
```

四个 Python 包共享 `openhands.*` 命名空间，依赖方向严格单向：`agent-server → tools/workspace → sdk`。

### 2.2 openhands-sdk 核心包完整模块地图

`openhands-sdk/openhands/sdk/` 下的每一个子包及其职责：

```
openhands/sdk/
├── agent/            # Agent 决策引擎
│   ├── agent.py              # Agent 主类：step()/_step()、确认模式、响应分发
│   ├── base.py               # AgentBase 抽象基类
│   ├── acp_agent.py          # ACP 协议代理（接入外部 Agent 如 Claude Code）
│   ├── critic_mixin.py       # Critic 自我批评混入
│   ├── parallel_executor.py  # 并行工具执行器
│   ├── response_dispatch.py  # LLM 响应分类（文本/工具调用/思考）
│   ├── stream_context.py     # 流式 Token 上下文
│   └── utils.py              # 消息组装、畸形工具调用修复
├── conversation/     # 对话编排层
│   ├── conversation.py       # Conversation 工厂（Local/Remote 自动选择）
│   ├── base.py               # BaseConversation 抽象
│   ├── impl/local_conversation.py   # 本地实现：run() 主循环、状态锁、插件加载
│   ├── impl/remote_conversation.py  # 远程实现：REST + WebSocket 事件订阅
│   ├── state.py              # ConversationState：状态机、事件视图、密钥注册表
│   ├── event_store.py        # EventLog：带文件锁的持久化事件日志
│   ├── fifo_lock.py          # FIFO 公平锁（send_message 与 run 的并发协调）
│   ├── stuck_detector.py     # 卡死检测器
│   ├── goal/                 # 目标判定（controller/judge/runner）
│   ├── visualizer/           # 终端 Rich 可视化器
│   ├── cancellation.py       # 取消令牌
│   └── resource_lock_manager.py # 资源锁管理
├── event/            # 事件系统（框架总线）
│   ├── base.py               # Event / LLMConvertibleEvent 基类 + events_to_messages()
│   ├── llm_convertible/      # 可投影为 LLM 消息的事件
│   │   ├── action.py         #   ActionEvent（含 thought/tool_call/security_risk）
│   │   ├── observation.py    #   ObservationEvent（工具执行结果）
│   │   ├── message.py        #   MessageEvent（用户/Agent 消息）
│   │   └── system.py         #   SystemPromptEvent（系统提示词，必须在事件流头部）
│   ├── condenser.py          # Condensation 事件（压缩"墓碑"）
│   ├── token.py              # TokenEvent（用量统计）
│   ├── security.py           # SecurityAnalysisEvent
│   ├── hook_execution.py     # HookExecutionEvent
│   ├── conversation_error.py # ConversationErrorEvent
│   └── streaming_delta.py    # 流式增量事件
├── llm/              # 模型接入层
│   ├── llm.py                # LLM 主类：completion/responses 双 API、重试、流式
│   ├── llm_registry.py       # LLM 注册表（多命名 LLM 实例管理）
│   ├── llm_profile_store.py  # LLM 配置档案存储
│   ├── router/               # RouterLLM：多模型路由（select_llm 动态切换）
│   ├── fallback_strategy.py  # 降级策略（主模型失败切备用）
│   ├── streaming.py          # Token 回调（同步/异步透明分发）
│   ├── message.py            # Message/TextContent/ImageContent/ThinkingBlock
│   ├── auth/                 # 认证（含 OpenAI 订阅/Codex 传输变换）
│   ├── exceptions/           # 异常分类（上下文溢出/认证/内容策略/畸形历史）
│   ├── options/              # Chat/Responses API 选项选择
│   ├── mixins/               # 非原生函数调用模拟（NonNativeToolCallingMixin）
│   ├── utils/                # model_features 特性注册表、tokenizer、图片内联
│   └── observability 支持     # laminar 可观测性集成
├── context/          # 上下文层
│   ├── agent_context.py      # AgentContext：技能+系统提示词后缀+用户消息后缀
│   ├── condenser/            # 上下文压缩器
│   │   ├── llm_summarizing_condenser.py  # LLM 摘要压缩（max_size=240, keep_first=2）
│   │   ├── pipeline_condenser.py         # 管道式压缩
│   │   └── no_op_condenser.py            # 不压缩
│   ├── view/                 # View：应用 Condensation 后的"当前有效事件视图"
│   ├── prompts/              # 提示词模板（Jinja2）与分节注册表
│   └── memory.py             # 记忆加载
├── tool/             # 工具协议层
│   ├── tool.py               # ToolDefinition：Action/Observation/Executor 三元组协议
│   ├── schema.py             # Action / Observation 基类
│   ├── spec.py               # Tool（轻量引用：name + params）
│   ├── registry.py           # 全局注册表：register_tool/resolve_tool/list_usable_tools
│   ├── client_tool.py        # 客户端自定义工具（服务端声明、客户端执行）
│   └── builtins/             # SDK 内置工具（不接触环境）
│       ├── finish.py                 # FinishTool（任务完成信号）
│       ├── think.py                  # ThinkTool（只思考不行动）
│       ├── invoke_skill.py           # InvokeSkillTool（按需激活技能）
│       ├── switch_llm.py             # SwitchLLMTool（运行时切换模型）
│       ├── classify_and_switch_llm.py # 分类后自动切换模型
│       └── vision_inspect.py         # VisionInspectTool（非视觉模型的图片代查）
├── skills/           # AgentSkills 技能系统
│   ├── skill.py              # Skill 模型（SKILL.md + frontmatter + 触发器）
│   ├── trigger.py            # KeywordTrigger / PathTrigger / TaskTrigger
│   ├── execute.py            # 技能内容渲染（含命令执行）
│   ├── installed.py / fetch.py # 技能仓库拉取与安装（marketplace）
├── subagent/         # 子代理系统
│   ├── registry.py           # register_agent / AgentFactory / 先到先得注册语义
│   ├── schema.py             # AgentDefinition（Markdown + YAML frontmatter）
│   ├── load.py               # 文件发现：.agents/agents/*.md 四级目录扫描
│   └── scope.py              # 子代理作用域（MCP 配置继承等）
├── hooks/            # Hook 系统
│   ├── types.py              # 6 种 HookEventType + HookDecision(allow/deny)
│   ├── config.py             # HookConfig/HookMatcher/HookDefinition（command/prompt/agent 三类）
│   ├── executor.py           # Hook 脚本执行器（stdin JSON 协议）
│   └── manager.py / conversation_hooks.py # 生命周期编排
├── plugin/           # 插件系统（兼容 Claude Code 插件格式）
│   ├── plugin.py             # Plugin：skills+hooks+mcp_config+agents+commands 打包
│   ├── loader.py / discovery.py / fetch.py / source.py  # 加载与市场发现
│   └── format/               # 插件目录格式探测
├── mcp/              # MCP（Model Context Protocol）集成
│   ├── config.py             # MCPServer 配置（stdio/SSE/HTTP）
│   ├── client.py             # MCPClient 连接管理
│   ├── tool.py               # MCPToolDefinition（MCP 工具 → SDK 工具适配）
│   └── oauth.py              # MCP OAuth 流程
├── security/         # 安全体系
│   ├── risk.py               # 风险等级（LOW/MEDIUM/HIGH）
│   ├── analyzer.py           # SecurityAnalyzerBase
│   ├── llm_analyzer.py       # LLM 风险分析器（动作风险预测）
│   ├── toolshield_llm_analyzer.py / grayswan/ / defense_in_depth/  # 第三方与纵深防御
│   ├── confirmation_policy.py # 确认策略（NeverConfirm/按风险确认/总是确认）
│   └── shell_parser.py / _shell_ast.py  # Shell 命令 AST 解析（危险命令识别）
├── workspace/        # 工作空间抽象（SDK 侧）
│   ├── base.py / local.py    # LocalWorkspace
│   ├── remote/               # RemoteWorkspace / AsyncRemoteWorkspace
│   └── repo.py               # Git 仓库感知
├── settings/         # 结构化设置
│   ├── model.py              # AgentSettings/ConversationSettings + schema_version 迁移链
│   ├── metadata.py           # 设置字段元数据（ prominence/分节，供 UI 渲染）
│   └── acp_providers.py      # ACP 提供方声明
├── profiles/         # Agent/LLM 配置档案
├── secret/           # 密钥管理（SecretValue/SecretSource，${VAR} 展开）
├── io/               # FileStore 抽象（Local/InMemory，带缓存）
├── critic/           # Critic 自我批评评估
├── observability/    # Laminar 追踪集成
├── marketplace/      # 技能/插件市场注册
├── launch/           # 启动编排（resolve/preview/finalize）
├── automation/       # 自动化钩子（预留）
├── extensions/       # 安装扩展
├── git/              # Git 操作原语
├── logger/           # 统一日志
├── testing/          # TestLLM 等测试替身
└── utils/            # pydantic_secrets/cipher/deprecation/models 等基础设施
```

### 2.3 openhands-tools 工具包大纲

```
openhands-tools/openhands/tools/
├── terminal/          # 持久终端会话（核心工具）
├── file_editor/       # 文件编辑器（view/create/str_replace/insert/undo_edit）
├── task_tracker/      # 任务清单管理（view/plan，todo/in_progress/done）
├── task/              # TaskToolSet：子代理任务委派（阻塞式，可恢复）
├── delegate/          # 多子代理并行委派（DelegateAction.tasks 字典）
├── browser_use/       # 浏览器操作工具集（导航/点击/输入/截图，Playwright）
├── grep/              # 内容搜索（rg → grep → Python 三级回退）
├── glob/              # 文件名匹配
├── apply_patch/       # 补丁应用
├── planning_file_editor/ # 规划专用只读文件编辑器
├── ask_oracle/        # "神谕"咨询（向更强模型提问）
├── child_conversation/ # 子对话
├── tom_consult/       # TOM 咨询
├── workflow/          # 工作流工具
├── gemini/            # Gemini 特定工具
├── preset/            # 预设组装
│   ├── default.py     #   get_default_agent()：terminal+file_editor+task_tracker(+browser)
│   ├── planning.py    #   get_planning_agent()：只读工具集规划代理
│   ├── gpt5.py / gemini.py  # 模型特定预设
│   └── subagents/     #   内置子代理 Markdown 定义
│       ├── default.md         # general-purpose（全能）
│       ├── bash_runner.md     # 命令执行专家
│       ├── code_explorer.md   # 代码探索专家
│       └── web_researcher.md  # 网页研究专家
└── utils/
```

### 2.4 openhands-workspace 与 openhands-agent-server 大纲

```
openhands-workspace/openhands/workspace/
├── local.py 之外按目录划分：
├── docker/         # Docker 沙箱工作空间
├── apptainer/      # Apptainer 容器
├── agent_sandbox/  # Agent Sandbox（K8s CRD）
├── cloud/          # OpenHands Cloud 工作空间
└── remote_api/     # 远程 API 工作空间

openhands-agent-server/openhands/agent_server/
├── api.py                  # FastAPI 应用组装（30+ 路由）
├── __main__.py             # CLI 入口（--host/--port/--reload/--import-modules）
├── conversation_router.py / conversation_service.py  # 对话 CRUD + 运行编排
├── event_router.py / event_service.py    # 事件查询 + WebSocket 推送
├── session_socket.py / sockets.py        # 会话级 WebSocket
├── settings_router.py / llm_router.py / profiles_router.py  # 设置/模型/档案
├── hooks_router.py / skills_router.py / plugins_router.py / mcp_router.py
├── bash_router.py / file_router.py / git_router.py / workspace_router.py
├── docker_runtime/         # Docker 沙箱生命周期
├── persistence/            # SQLAlchemy + Alembic 持久化
├── init_router.py          # 延迟初始化（warm-pool/dormant 模式）
├── openai/                 # OpenAI 兼容网关
├── canvas_extensions/      # Agent Canvas 扩展桥接
└── docker/                 # 服务器镜像构建
```

---

## 三、核心模块通俗详解（精简版）

> 本章用大白话讲清各模块"是什么、怎么实现、怎么用"，细节速查表附在各节末尾。

### 3.1 核心三角：Agent、Conversation、Event

这三个模块是框架的"心脏"，缺一不可。先记住一个类比：

- **Agent** = 司机（决定往哪开、踩油门还是刹车）
- **Conversation** = 交通规则（红绿灯、限速、事故处理）
- **Event** = 行车记录仪（全程录像，出事可以回放）

#### ① Agent 决策引擎（`agent/`）——一个"死循环"的思考-执行机器

核心就一句话：**不断循环"问→想→做→看结果"**，直到 LLM 说"搞定了"。

```
while 没完成任务:
    1. 问老板（LLM）："现在该干啥？"
    2. 老板给指示（要么说话，要么要调工具）
    3. 如果要调工具 → 执行工具 → 拿到结果
    4. 把结果记下来，继续下一轮
```

`step()` 是核心方法，每轮做三件事：**组装消息**（把历史事件转成 LLM 能看懂的格式）→ **发给 LLM**（拿到回复）→ **处理回复**（纯文本记成消息；工具调用则生成动作、过安全关卡、执行）。

几个重要的实现细节：

- **自愈机制**：LLM 给出格式错误的工具参数时，框架自动修复；修不了就把错误信息喂回去让 LLM 自己纠正，不崩溃
- **并行执行**：LLM 一次给多个工具调用时，线程池并发执行（受 `tool_concurrency_limit` 限制）
- **Finish 截断**：一批动作里出现"完成"信号后，其后的动作直接丢弃
- **视觉降级**：非视觉模型收到图片时，替换成文字引用或代查工具

#### ② Conversation 对话编排层（`conversation/`）——带状态机的"调度中心"

想象成一个**带红绿灯的十字路口**，管三件事：

**状态机（红绿灯）**：

```
IDLE（空闲等消息）──run()──▶ RUNNING（正在跑）
                              ├── 完成 → FINISHED
                              ├── 出错 → ERROR
                              ├── 卡住 → STUCK
                              ├── 暂停 → PAUSED
                              └── 高危操作 → WAITING_FOR_CONFIRMATION（等用户批准）
```

**并发控制（交警指挥）**：Agent 正在跑时用户突然发消息怎么办？用 **FIFO 公平锁**让 `send_message()` 和 `run()` 排队抢锁，谁先来谁先用；改状态必须加锁，防止多线程竞争。

**持久化与恢复（行车记录仪）**：每个事件都追加写到文件里；重启后把文件重读一遍，对话就恢复了——"聊一半明天接着聊"就是这么实现的。

其他机制：**卡死检测**（发现 Agent 反复用相同参数调同一工具，就注入提示推它换思路）、**目标系统**（用 LLM 判定"用户目标是否真正达成"）。

#### ③ Event 事件系统（`event/`）——只能追加的"黑匣子"

设计哲学是**事件溯源**：一切行为都是不可变事件，只能追加、不能修改。

| 事件类型                                                                                         | 含义                                       | 例子                                     |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------ | ---------------------------------------- |
| `SystemPromptEvent`                                                                            | 系统提示词（必须在事件流头部）             | "你是一个编程助手..."                    |
| `MessageEvent`                                                                                 | 用户或 Agent 说话                          | 用户："帮我写个排序算法"                 |
| `ActionEvent`                                                                                  | Agent 要调工具                             | `thought="先看目录"`、`command="ls"` |
| `ObservationEvent`                                                                             | 工具执行结果                               | `exit_code=0`、`stdout="..."`        |
| `Condensation`                                                                                 | 上下文压缩"墓碑"                           | "前 50 条事件被摘要替换了"               |
| `TokenEvent` / `SecurityAnalysisEvent` / `HookExecutionEvent` / `ConversationErrorEvent` | 用量统计 / 安全分析 / Hook 记录 / 运行错误 | —                                       |

关键实现：

- **双向投影**："事件是真相之源，消息只是投影"。发给 LLM 前用 `events_to_messages()` 把事件流转成消息序列（同批并行工具调用合并成一条 assistant 消息，省 token）
- **持久化**：`EventLog` 落盘，带文件锁防多进程写坏
- **兼容性铁律**：旧事件永远能加载——删字段不许报错，要静默丢弃（生产系统随时可能恢复几个月前的对话）
- **一份日志三方消费**：存文件（恢复用）、推 UI（实时显示）、当脚本（重放调试）

#### ④ 三者协作：一轮完整对话的流程

```
1. 用户发消息 → send_message() → MessageEvent 入事件日志
2. run() → 状态变 RUNNING → 循环调 Agent.step()
3. 每轮 step()：
   a. 读事件日志 → 转成 LLM 消息（投影）
   b. 发给 LLM → 拿到回复（比如要执行 ls）
   c. 生成 ActionEvent → 安全检查 → 要不要用户确认
   d. 执行工具 → ObservationEvent 入日志
   e. 没完成 → 下一轮
4. LLM 说"搞定了" → FINISHED
5. 全程：事件日志实时落盘 + WebSocket 推前端；重启后重放恢复
```

### 3.2 LLM 层：一个类管住所有模型（速查）

`LLM`（`llm/llm.py`）是框架唯一的模型出口，基于 LiteLLM 统一网关，一套代码切换 OpenAI/Anthropic/Bedrock/本地模型。

| 能力       | 说明                                                                                                  |
| ---------- | ----------------------------------------------------------------------------------------------------- |
| 双传输 API | Chat Completions 和 OpenAI Responses API 都支持，各有同步/异步版本                                    |
| 自动重试   | tenacity 指数退避，限流/网关错误/超时自动重试                                                         |
| 异常分类   | 各家报错统一映射：上下文超长→触发压缩；认证失败→直接报错；内容违规→注入提示继续                    |
| 降级切换   | `FallbackStrategy` 主模型挂了自动切备用                                                             |
| 多模型路由 | `RouterLLM` 运行时按任务选模型，Agent 无感知；配合 `SwitchLLMTool` 甚至能自己决定"这步用便宜模型" |
| 密钥安全   | `api_key` 是 `SecretStr`，日志/持久化/WebSocket 全链路默认掩码不泄露                              |
| 流式与指标 | `on_token` 回调实时吐字；`accumulated_cost` 累计花费                                              |

### 3.3 工具层：Action → Executor → Observation 三元组（速查）

**协议**：每个工具 = 动作模型（Pydantic，参数自动进 LLM 函数调用 Schema）+ 执行器 + 观察结果。`description` 字段直接就是给 LLM 看的提示词。

**注册表**：`register_tool(name, class)` 注册；实例化延迟到对话创建时——`create()` 届时拿到 `ConversationState`（含 workspace 工作目录）。`list_usable_tools()` 过滤环境不可用的工具（如没装 Chromium 就隐藏浏览器工具）。

**SDK 内置工具**（不接触环境）：

| 工具                                             | 作用                                                  |
| ------------------------------------------------ | ----------------------------------------------------- |
| `FinishTool`                                   | 任务完成信号，可带 `response_schema` 强制结构化产出 |
| `ThinkTool`                                    | 只思考不行动，推理外化                                |
| `InvokeSkillTool`                              | 按需激活技能                                          |
| `SwitchLLMTool` / `ClassifyAndSwitchLLMTool` | 运行时切换/自动选模型                                 |
| `VisionInspectTool`                            | 非视觉模型的图片代查                                  |

**环境工具**（openhands-tools 包）：

| 工具                           | 要点                                                                                    |
| ------------------------------ | --------------------------------------------------------------------------------------- |
| `TerminalTool`               | 持久 shell 会话（跨调用保留 cwd/env）；支持向运行中进程喂输入；静默超时会软暂停请求确认 |
| `FileEditorTool`             | view/create/str_replace/insert/undo_edit 五命令；str_replace 要求唯一匹配；可回滚       |
| `TaskTrackerTool`            | todo/in_progress/done 任务清单——Agent 的"外部工作记忆"，长任务防迷失                  |
| `TaskToolSet` / `Delegate` | 委派子代理：单个阻塞可恢复 / 多个并行执行                                               |
| `GrepTool` / `GlobTool`    | 搜索双通道，rg → grep → Python 三级回退保跨平台                                       |
| `BrowserToolSet`             | Playwright 浏览器操作（导航/点击/截图）                                                 |

### 3.4 Context 层：技能与压缩（速查）

- **AgentContext**：提示词扩展的中央容器（技能清单、消息后缀、仓库上下文、密钥清单）
- **Skills 技能系统**：`SKILL.md`（YAML frontmatter + Markdown 正文）。核心是**渐进式披露**——平时只把名字+描述注入提示词，Agent 觉得相关才调 `InvokeSkillTool` 加载全文，避免撑爆上下文。触发器三种：常驻（None）、关键词（KeywordTrigger）、路径/任务（PathTrigger/TaskTrigger）
- **Condenser 压缩器**：解决"只能追加的事件日志如何遗忘"。机制：压缩以 `Condensation` "墓碑"事件表达，`View` 实时应用墓碑得到有效视图。**软触发**（超 240 条或 token 上限，失败可跳过）；**硬触发**（上下文溢出或用户显式压缩，必须成功，兜底全量重置）。策略：保护头部 2 条（系统提示+首条用户消息永不压缩）+ 近期事件，中段交给 LLM 摘要，未来的压缩是"摘要的摘要"

### 3.5 Subagent / Hooks / MCP / Plugin / Settings（速查）

- **Subagent**：带 YAML frontmatter 的 `.md` 文件就是一个子代理（正文=系统提示词），四级目录扫描加载，注册**先到先得**；也可 `register_agent()` 编程注册。内置四个：general-purpose、bash-runner、code-explorer、web-researcher。通过 TaskToolSet（单个阻塞）或 Delegate（多个并行）调用
- **Hooks**：6 个挂载点（PreToolUse 拦截 / PostToolUse / UserPromptSubmit 屏蔽 / SessionStart / SessionEnd / Stop 拒绝收工强制返工）× 3 种执行器（command 脚本 / prompt 单次 LLM / agent 带工具完整评估）。典型用法：PreToolUse 拦 `rm -rf /`；Stop hook 跑语法检查不合格打回
- **MCP**：把外部 MCP 服务器（stdio/SSE/HTTP）的工具适配成 SDK 工具，支持 OAuth
- **Plugin**：skills+hooks+MCP+agents 打包分发，兼容 Claude Code 插件格式，支持 `github:org/repo@ref` 远程安装
- **Settings**：结构化设置模型，可导出 JSON Schema 给 UI 渲染表单；带 `schema_version` 迁移链，老配置永远可加载

### 3.6 Workspace：Agent 的"办公桌"

#### 它是什么

Workspace 就是 **Agent 干活时能碰到的文件系统**。Agent 像坐在办公桌前的人，读写文件、跑命令都被限定在"桌面"范围内。

#### 怎么实现的：一个接口，多种实现

```
Workspace 接口（读写文件、跑命令、Git 操作）
    ├── LocalWorkspace     → 直接用本机文件系统
    ├── DockerWorkspace    → 操作 Docker 容器内的文件系统
    ├── ApptainerWorkspace → Apptainer 容器（HPC 场景）
    ├── AgentSandbox       → K8s 上的沙箱（CRD）
    ├── CloudWorkspace     → OpenHands Cloud 远程环境
    └── RemoteWorkspace    → 通过 REST API 操作远程文件系统
```

关键机制：

- **Conversation 工厂自动分派**：传本地路径就用 `LocalConversation` + `LocalWorkspace`，传远程配置就用 `RemoteConversation`——**Agent 代码一行不用改**（这就是"本地/远程同构"）
- **远程 Workspace 走 API**：所有操作（含 Git）转成 HTTP 请求，如 `/api/git/changes`
- **Git worktree 隔离**：本地 git 仓库型工作空间会在 `/tmp/conversation-worktrees/<对话ID>/<仓库名>` 建 worktree，多对话互不干扰

#### 怎么用

```python
# 本地使用（开发调试）
conversation = Conversation(
    agent=agent,
    workspace=LocalWorkspace(working_dir="/home/user/my-project"),
)

# 切换到 Docker 沙箱（生产环境）——Agent 代码完全不变
conversation = Conversation(
    agent=agent,
    workspace=DockerWorkspace(image="python:3.12", ...),
)
```

类比：Workspace 像**云桌面**——公司用 Windows、在家用 Mac，桌面环境可以是同一套；Agent 不关心"办公桌"是实体还是虚拟的。

#### ⚠️ LocalWorkspace 的隔离真相（重要）

**LocalWorkspace 本身不做文件系统硬隔离。** 它只是把 `working_dir` 告诉工具、把"别出这个目录"写进提示词——这是**君子协定**：Agent 跑的本机 shell 和你自己的用户权限一样，理论上它能碰你权限内的任何文件。

类比：雇了个人在书房干活，跟他说"别出书房"，但门锁没上，他非要出去拦不住。

**工具虽然拿到了工作目录，但没有内置的路径边界检查**——TerminalTool 就是普通 shell 会话，FileEditorTool 传绝对路径也能改。真正的防护靠下面 3.8 节的多层防线，或者干脆换容器：

| Workspace 类型     | 隔离程度              | 适用场景                 |
| ------------------ | --------------------- | ------------------------ |
| LocalWorkspace     | ❌ 无硬隔离，靠软防护 | 本地开发调试，信任 Agent |
| DockerWorkspace    | ✅ 容器隔离           | 生产环境、不可信代码     |
| AgentSandbox (K8s) | ✅ Pod 级隔离         | 多租户云服务             |

类比：LocalWorkspace = 让外包在你家干活；DockerWorkspace = 给他独立工作间；K8s 沙箱 = 整栋楼每户独立门禁。**需要硬隔离就换 Workspace 配置，代码不用改。**

### 3.7 Agent Server：把 Agent 变成 Web 服务

#### 它是什么

把 Agent 运行时包装成 **HTTP + WebSocket 服务**，任何能发请求的语言都能驱动 Agent。

类比：SDK 直用 = 自己开车；Agent Server = 叫网约车（发指令，Agent 在服务器后台跑）。

#### 怎么实现的

技术栈 FastAPI + uvicorn，入口 `agent-server`（或 `python -m openhands.agent_server`），默认端口 8000。30+ 路由分几大类：

| 路由类别                 | 干嘛的                           | 例子                                  |
| ------------------------ | -------------------------------- | ------------------------------------- |
| 对话生命周期             | 创建/删除/列表/恢复              | `POST /api/conversations`           |
| 对话运行                 | 发消息/跑/暂停/中断              | `POST /api/conversations/{id}/run`  |
| 事件订阅                 | WebSocket 实时推事件流           | `WS /api/conversations/{id}/events` |
| 确认与安全               | 批准/拒绝高危操作                | `POST .../confirm`                  |
| Workspace 文件           | 读写工作空间文件（静态站点服务） | `GET .../workspace/...`             |
| Bash / Git               | 远程执行命令、查 Git 状态        | `POST .../bash`                     |
| 设置/模型/密钥           | 动态改配置                       | `PUT /api/settings`                 |
| MCP/Skills/Hooks/Plugins | 管理扩展                         | `GET /api/skills`                   |
| Fork/导航/压缩           | 对话分叉、上下文压缩             | `POST .../fork`                     |
| OpenAI 兼容网关          | 把 Agent 当 OpenAI API 用        | `POST /v1/chat/completions`         |

三个特别有用的机制：

- **Workspace 静态站点服务**：Agent 生成的 HTML 直接通过 URL 访问（自动处理 Content-Type/ETag/Range），前端 iframe 嵌入即可，不用自建文件服务器。**注意只出不进**——有下载路由、没有上传 API
- **`--import-modules` 注入自定义工具**：启动时加载你的工具模块，里面 `register_tool()` 过就能用
- **Warm-pool 休眠模式**：`OH_DEFERRED_INIT` 开启后服务器不立即初始化，收到请求才唤醒（未就绪时 API 返回 503），适合云端按需扩容

#### 怎么用

```bash
# 最简启动
agent-server
# 带自定义工具 + 指定端口
agent-server --import-modules my_tools --port 8080
# 公网部署（必须带密钥）
SESSION_API_KEY=my-secret-key agent-server --host 0.0.0.0
```

```python
import httpx
SERVER = "http://localhost:8000"

# 1. 创建对话（携带 Agent 全量配置）
conv_id = httpx.post(f"{SERVER}/api/conversations", json={
    "agent": {"llm": {"model": "gpt-4o"},
              "tools": [{"name": "terminal"}, {"name": "file_editor"}]}
}).json()["id"]

# 2. 发消息 + 跑起来
httpx.post(f"{SERVER}/api/conversations/{conv_id}/messages", json={"content": "帮我写一个 Flask API"})
httpx.post(f"{SERVER}/api/conversations/{conv_id}/run")

# 3. WebSocket 实时监听 Agent 在干嘛（伪代码）
#    async for event in ws: print(event)

# 4. 查看生成的文件
print(httpx.get(f"{SERVER}/api/conversations/{conv_id}/workspace/main.py").text)
```

前端也可以直接用官方 TypeScript 客户端（`clients/typescript`），它镜像了全部 REST/WS 契约，省去手写 API 层。

#### Workspace 与 Agent Server 怎么配合

```
你的客户端代码（Python/TS/浏览器）
       │ REST + WebSocket
       ▼
Agent Server（FastAPI 服务）──调度──▶ Conversation（对话运行时）
                                          │ 读写文件、跑命令
                                          ▼
                                     Workspace（文件系统抽象）
                                     本地 / Docker / 云端
```

一句话：**Workspace 解决"Agent 在哪干活"，Agent Server 解决"怎么远程操控 Agent"。**

### 3.8 防护机制全景（Harness 防护）

OpenHands 的防护是**纵深防御**，分五层：

#### ① 事前预防——动手前先打招呼

| 机制         | 通俗解释                                                                                                                                                |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 提示词约束   | 系统提示词告诉 Agent"别做危险操作、别出工作目录"。像新员工入职培训，大部分时候管用但非铁律                                                              |
| LLM 风险预测 | Agent 生成工具调用时，让 LLM **顺带**预测风险等级（LOW/MEDIUM/HIGH），写进 `security_risk` 字段——零额外调用。像让司机自己评估"这操作危不危险" |

#### ② 事中拦截——要动手时卡住

| 机制                | 通俗解释                                                                                                                                                                |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Shell 命令 AST 解析 | 把命令解析成语法树识别危险模式（`rm -rf /`、`curl \| bash`、`../` 逃逸）。像安检机扫行李                                                                           |
| 确认策略            | 三档：NeverConfirm（直接执行）/ 按风险确认（HIGH 必须批准）/ AlwaysConfirm（步步批准）。高危动作触发 `WAITING_FOR_CONFIRMATION`，run 循环挂起等人。像大额转账要验证码 |
| Hooks 拦截          | PreToolUse hook 可在执行前 deny（如"含 sudo 就拒绝"）；UserPromptSubmit 可屏蔽用户消息。像监控软件发现访问不良网站自动断网                                              |
| 第三方分析器        | ToolShield / GraySwan / 纵深防御模块可叠加。像文件柜密码锁+指纹+刷卡多层                                                                                                |

#### ③ 事后兜底——失控时强制刹车

| 机制                               | 通俗解释                                                                                         |
| ---------------------------------- | ------------------------------------------------------------------------------------------------ |
| 预算限制 `max_budget_per_run`    | 超过花费上限强制停止，防烧钱。像信用卡单日限额                                                   |
| 迭代限制 `max_iteration_per_run` | 默认 500 轮，超了报 MaxIterationsReached。像跑步机 30 分钟自动停                                 |
| 卡死检测                           | 识别"同工具同参数循环/反复报同错"，注入 nudge 推它换思路或直接置 STUCK。像导航提示"您已偏离路线" |
| Finish 截断                        | 完成信号之后的动作全部丢弃。像交卷后不能再答题                                                   |

#### ④ 自我审视——Agent 自己检查自己

| 机制            | 通俗解释                                                                                                    |
| --------------- | ----------------------------------------------------------------------------------------------------------- |
| Critic 自我批评 | 可选环节，动作后自问"做对了吗"。像写完代码自己 review                                                       |
| 异常优雅降级    | 参数格式错→喂回错误让 LLM 自纠；内容违规→提示换说法；上下文超长→触发压缩。像答错了老师让重做而不是给零分 |

#### ⑤ 系统级防护——防外部攻击（Agent Server）

| 机制         | 通俗解释                                                                                      |
| ------------ | --------------------------------------------------------------------------------------------- |
| 绑定守卫     | 没配 `SESSION_API_KEY` 只绑 127.0.0.1，配了才绑 0.0.0.0——防裸奔。像路由器没密码只开局域网 |
| 路径穿越防护 | workspace 文件路由拦截 `../../etc/passwd` 类攻击                                            |
| 密钥安全     | `SecretStr` 全链路默认掩码，日志/持久化/WebSocket 不泄露。像卡号显示 `**** 1234`          |

**防护总表**：

| 阶段 | 机制                                     | 作用                     |
| ---- | ---------------------------------------- | ------------------------ |
| 事前 | 提示词约束、LLM 风险预测                 | 提前打招呼、评估风险     |
| 事中 | Shell AST、确认策略、Hooks、第三方分析器 | 危险操作卡住等批准       |
| 事后 | 预算/迭代限制、卡死检测、Finish 截断     | 失控强制刹车             |
| 自省 | Critic、异常降级                         | 自己检查自己、错误不崩溃 |
| 系统 | 绑定守卫、路径防护、密钥掩码             | 防外部攻击与泄露         |

回到 3.6 的问题：**LocalWorkspace 的目录限制就靠上面①~④这些软防护**。想要硬隔离两条路：自己写 PreToolUse Hook 校验路径（越界就 deny），或者换 DockerWorkspace 物理隔离（推荐，代码零改动）。

---

## 四、Agent 运行逻辑深度剖析

以一次完整的 `conversation.send_message("...")` + `conversation.run()` 为例，按时间线走一遍所有细节。

### 4.0 前置：对话创建时发生了什么

```python
conversation = Conversation(agent=agent, workspace=cwd, persistence_dir=..., ...)
```

1. `Conversation.__new__` 按 workspace 类型分派：本地路径/`LocalWorkspace` → `LocalConversation`；`RemoteWorkspace` → `RemoteConversation`
2. `ConversationState` 构建：生成/复用 conversation_id，挂载 Agent 与 Workspace，创建 `EventLog`（若给了 persistence_dir 则扫描磁盘重建索引，即"恢复"）
3. `Agent.init_state()`：生成 `SystemPromptEvent`（由 AgentContext 组装：基础提示词 + 仓库技能 + 运行时上下文 + 技能清单 + 密钥清单 + 时间）钉入事件流头部，断言顺序不变量
4. 工具解析：`Tool(name=...)` 引用经注册表 `create()` 实例化为 `ToolDefinition`，拿到 workspace 工作目录；MCP 服务器连接、工具 Schema 汇入 `tools_map`

### 4.1 send_message：入队用户消息

`send_message()` 构造 `MessageEvent(source="user")`，经 FIFO 锁与 run 循环协调后追加进事件流；若配置了 `UserPromptSubmit` hook，先过 hook——被 deny 的消息记入 `blocked_messages`，Agent 下一步会看到屏蔽原因并直接结束本轮。状态置 IDLE（若已 FINISHED 则翻回，实现"完成后追问"）。

### 4.2 run()：状态机主循环（`local_conversation.py::_run`）

```
_ensure_agent_ready()          # 懒加载插件：合并 skills/hooks/MCP/agents，跑 SessionStart hooks
_cancel_token = CancellationToken()
状态 → RUNNING
while True:
    with self._state:                       # ① 获取状态锁
        if PAUSED or STUCK: break           # ② 外部暂停/卡死 → 退出
        if FINISHED:                        # ③ Stop Hooks 关卡
            should_stop, feedback = hook_processor.run_stop(reason="agent_finished")
            if not should_stop:
                注入 feedback 为 MessageEvent(source="environment")
                状态翻回 RUNNING; continue   #    Agent 被迫返工
            break                            #    hook 放行 → 真正结束
        if _check_stuck_or_nudge(): continue # ④ 卡死检测：STUCK 退出或注入 nudge
        if WAITING_FOR_CONFIRMATION: → RUNNING  # ⑤ 用户已批准，清标志
        _step_holds_state_lock = True
        agent.step(self, on_event, on_token) # ⑥ 核心单步（见 4.3）
        iteration += 1
        if WAITING_FOR_CONFIRMATION: break   # ⑦ 高危动作待批 → 挂起等人
        if 超预算: emit MaxBudgetReached; break
        if iteration >= max_iteration_per_run(默认500):
            若恰好在最后一轮 FINISHED 则保留，否则 ERROR + MaxIterationsReached; break
# 异常出口：LLMAuthenticationError → ERROR + 专用错误事件 + 抛 ConversationRunError
#           其他异常 → ERROR + ConversationErrorEvent（Agent 已发过类型化错误的除外）
```

注意 ③ 的细节：Stop hook 拒绝时反馈以 `ACP_STOP_HOOK_FEEDBACK_PREFIX` 前缀注入，这是"Agent 说完成了但不算数"机制的实现点；以及 run 循环**故意不在 step 后检查 FINISHED 立即退出**——给并发 `send_message()` 留出把状态翻回 IDLE 的窗口，保证收尾瞬间的用户消息不丢。

### 4.3 agent.step()：单步"思考-行动"全解（`agent.py::_step`）

```
① 待确认动作优先
   pending = get_unmatched_actions(active_branch())
   若有（确认模式下用户刚批准的动作）→ 直接 _execute_actions()，本轮不问 LLM

② Hook 屏蔽检查
   最近一条用户消息若被 UserPromptSubmit hook 屏蔽 → FINISHED，返回

③ 运行时元数据解析
   llm.resolve_runtime_metadata()   # 缓存命中无 I/O；路由模型的真实端点限额
                                    # 在此确立，供压缩器判断 token 阈值

④ 组装 LLM 消息（含压缩判定）
   prepare_llm_messages(state.view, condenser, llm)
   - View 已应用所有 Condensation 墓碑 → 得到有效事件序列
   - events_to_messages() 投影：合并同 llm_response_id 的并行 ActionEvent
   - 若 condenser 判定超限（软触发）→ 返回 Condensation 事件
     → on_event(Condensation) 后本轮直接结束，下一轮用压缩后的视图
   
⑤ 视觉降级检查（非视觉模型收到图片 → 引用替换或解释性消息）

⑥ LLM 调用
   llm.generate(messages, tools=tools_map.values(),
                add_security_risk_prediction=True,   # 顺带预测风险
                on_token=stream.token_callback,       # 流式回调
                call_context=call_context)             # 每对话上下文，避免共享可变状态
   异常分类处理：
   - FunctionCallValidationError → 错误文本作 user 消息回灌，下轮自纠
   - LLMContentPolicyViolationError → 注入"换个说法继续"提示，循环继续
   - LLMContextWindowExceedError → 硬触发压缩（hard_context_reset 兜底）
   - LLMMalformedConversationHistoryError → 压缩恢复，日志保留"畸形历史"语义

⑦ 响应分发（classify_response）
   - 纯文本 → MessageEvent(source="agent")；若是最终答复 → FINISHED
   - 工具调用 → 每个调用生成 ActionEvent（thought + action + tool_call
     + security_risk + summary），同批共享 llm_response_id
   
⑧ 确认关卡
   安全分析器/确认策略评估这批 ActionEvent 的风险：
   - 需确认 → 状态置 WAITING_FOR_CONFIRMATION，动作挂起，run 循环 break
     （FinishAction/ThinkAction 永不需确认）
   - 用户批准后下一次 run() 从 ① 直接执行

⑨ 工具执行（_execute_actions）
   - _truncate_at_finish：批内出现 FinishAction 则截断其后动作
   - 串行或 ParallelToolExecutor 并行（受 tool_concurrency_limit）
   - 每个动作：executor(action, conversation) → ObservationEvent 入事件流
     （PreToolUse/PostToolUse hooks 在 executor 前后拦截）
   - has_finish 且未被阻断 → mark_finished()：状态 FINISHED
```

### 4.4 远程模式的差异（RemoteConversation）

客户端侧只有传输层不同，语义一致：

1. `POST /api/conversations` 创建（`StartConversationRequest` 携带 Agent/工具/hooks 全量配置，JSON 往返再校验）
2. `WebSocketCallbackClient` 订阅会话 socket，增量接收事件；**运行结束后以全量状态快照为准**（per-field FINISHED 只是提示——服务端 run 循环每轮释放状态锁，Stop hook 可能把 FINISHED 翻回 RUNNING；快照缺失时走 30 秒 REST 确认硬回退）
3. WebSocket 就绪后做一次事件对账（reconcile），补上 REST 同步与 WS 订阅竞态窗口内漏掉的事件
4. ERROR/STUCK 状态立即抛出，不等回退

### 4.5 一轮完整对话的事件流示例

```
SystemPromptEvent          ← init_state 钉入头部
MessageEvent(user)         ← send_message
ActionEvent(thought="先看目录", tool=terminal, command="ls")
ObservationEvent(exit_code=0, stdout="...")
ActionEvent(tool=file_editor, command=create, path="FACTS.txt")
ObservationEvent(创建成功)
ActionEvent(tool=finish)   ← 触发 Stop hooks
ObservationEvent           ← hook 放行
[状态 FINISHED，run() 返回]
```

这串事件就是持久化文件的内容、UI 渲染的数据源、恢复对话的重放脚本——三位一体。

---

## 五、实战：设计一个 AI 旅游攻略规划 Agent（TripSmith）

> 目标产品：用户通过**对话**逐步构思旅行计划；Agent 自动**检索社交平台/旅游网站的资料**做参考，**同步目的地的天气、日出日落、景区开放情况、交通状况**等实时细节，最终产出一份**页面丰富的旅游攻略计划书**（可视化 HTML），并支持攻略的**引导、模板、管理**。
>
> 本章给出：整体开发计划、技术架构、项目大纲变更、"现成可复用 vs 需要自研"清单、以及每个部分的实现思路。所有引用的框架能力均已对照仓库源码核实。

### 5.1 产品功能 → SDK 机制映射（先想清楚"谁负责什么"）

| 产品功能                                     | 承载机制                                                                                                                                                                                                                 | 现成/自研                     |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------- |
| 对话式逐步构思攻略                           | `Conversation` 多轮 `send_message` + 持久化恢复（事件溯源天然支持"聊一半明天接着聊"）                                                                                                                                | ✅ 现成                       |
| 攻略生成引导（问需求、给建议）               | 主 Agent 系统提示词 + `trip-intake` Skill（引导话术与必填信息清单）                                                                                                                                                    | 🔧 自研（纯 Markdown/提示词） |
| 检索社交平台/旅游 App 资料                   | 内置 `web-researcher` 子代理（自带 BrowserToolSet + fetch MCP + Tavily 搜索 MCP）；复杂交互页面用 BrowserToolSet 直接驱动浏览器                                                                                        | ✅ 大部分现成                 |
| 天气 / 日出日落同步                          | 自定义 `WeatherTool`（封装 Open-Meteo 免费 API，一次调用返回天气+日出日落+逐小时预报）                                                                                                                                 | 🔧 自研（约 100 行）          |
| 景区开放情况 / 交通状况                      | 自定义 `PoiInfoTool`（封装高德/百度地图开放平台 API：POI 详情、营业时间、路况）；无 API 覆盖的景区由 web-researcher 查官网公告                                                                                         | 🔧 自研                       |
| 行程结构化存储（防止"聊着聊着忘了"）         | 自定义 `ItineraryTool`（行程唯一真相源：trip/day/item 三级 CRUD，JSON 落盘）                                                                                                                                           | 🔧 自研                       |
| 攻略模板                                     | `templates/` 目录下的 HTML/Jinja2 模板 + `RenderGuideTool`（把行程 JSON + 实时数据渲染成攻略页面）                                                                                                                   | 🔧 自研                       |
| 页面丰富的攻略计划书                         | Agent 把渲染结果写入 workspace 的 `guide/index.html`；**Agent Server 原生把 workspace 作为静态站点服务**（`GET /api/conversations/{id}/workspace/...`，带鉴权、ETag、Content-Type 嗅探），前端 iframe 直接嵌入 | ✅ 服务端现成，模板自研       |
| 前端页面（聊天 + 预览 + 管理）               | 自研 Web 前端，走 Agent Server 的 REST + WebSocket；可用 `clients/typescript` 类型化客户端                                                                                                                             | 🔧 自研                       |
| 前端交互工具（弹通知、跳页面、让用户选方案） | `ClientToolSpec`：纯 JSON 声明、服务端零 Python 代码、ActionEvent 经 WebSocket 推给前端执行                                                                                                                            | ✅ 现成机制                   |
| 攻略管理（列表/多版本/对比）                 | 一个攻略 = 一个 conversation + 一个 workspace；列表用对话列表 API；**A/B 方案对比用对话 fork**；元数据由 ItineraryTool 维护 `guides_index.json`                                                                  | ✅ 机制现成，管理逻辑自研     |
| 质量把关（信息必须有出处、日期必须核对）     | Stop Hook（command/prompt 型）：收工前校验攻略 JSON Schema、检查每个 POI 是否有 source 字段                                                                                                                              | ✅ 机制现成，脚本自研         |

### 5.2 技术架构

```
┌────────────────────────────── 浏览器 ──────────────────────────────┐
│  TripSmith Web 前端（React/Vue，自研）                              │
│  ┌────────────┐ ┌──────────────────┐ ┌────────────┐ ┌───────────┐ │
│  │ 对话面板     │ │ 攻略预览(iframe)  │ │ 攻略库管理  │ │ 引导表单   │ │
│  │ WS事件流渲染 │ │ workspace静态服务 │ │ 列表/fork  │ │ 快捷提问   │ │
│  └─────┬──────┘ └────────▲─────────┘ └─────┬──────┘ └─────┬─────┘ │
│        │ ClientTool 回调（弹通知/选方案/跳路由）              │       │
└────────┼─────────────────┼──────────────────┼──────────────┼───────┘
         │ REST + WebSocket│ 静态文件          │ REST          │
┌────────▼─────────────────┴──────────────────▼──────────────▼───────┐
│                    Agent Server（FastAPI，现成）                     │
│  /api/conversations (CRUD/run/pause/fork)  /api/.../workspace/*     │
│  /ws 会话事件流   settings/secrets API   Docker 沙箱运行时            │
├─────────────────────────────────────────────────────────────────────┤
│              SDK 对话运行时（LocalConversation，现成）                │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │ 主 Agent：trip-planner（总规划师）                              │  │
│  │  tools: itinerary_tool · weather_tool · poi_info_tool ·        │  │
│  │         render_guide · task_tracker · TaskToolSet · finish     │  │
│  │  skills: trip-intake(引导) · guide-templates(模板规范)          │  │
│  │  hooks:  Stop → guide_quality_gate.py（质量门禁）               │  │
│  │  client_tools: show_notification / ask_user_choice /           │  │
│  │                open_guide_preview   （前端执行，JSON 声明）      │  │
│  └──────┬──────────────────────────────┬─────────────────────────┘  │
│         │ TaskToolSet 委派              │ 直接调用                    │
│  ┌──────▼───────────────┐   ┌──────────▼──────────────────────────┐ │
│  │ 子代理（文件定义）      │   │ 自定义工具（自研 Python）             │ │
│  │ · web-researcher(内置)│   │ · ItineraryTool → itinerary.json    │ │
│  │   browser+tavily+fetch│   │ · WeatherTool   → Open-Meteo API    │ │
│  │ · poi-checker(自研md) │   │ · PoiInfoTool   → 高德/百度 API       │ │
│  │ · guide-writer(自研md)│   │ · RenderGuideTool→ Jinja2 → HTML    │ │
│  └──────────────────────┘   └─────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────────┤
│  Workspace（每个攻略一个目录，Docker 沙箱可选）                        │
│  trip_workspace/                                                    │
│  ├── itinerary.json        # 行程唯一真相源（ItineraryTool 维护）     │
│  ├── research/             # 检索资料缓存（web-researcher 产出）      │
│  │   ├── notes_xxx.md      #   每条带 source URL + 抓取时间           │
│  ├── realtime/             # 实时数据快照（weather/poi 工具产出）      │
│  ├── templates/            # 攻略 HTML 模板（Jinja2）                 │
│  ├── guide/                # 渲染产物：index.html + assets + data.json│
│  ├── guides_index.json     # 攻略库索引（管理用）                      │
│  └── .agents/                                                       │
│      ├── agents/           # poi-checker.md · guide-writer.md        │
│      └── skills/           # trip-intake/ · guide-templates/         │
└─────────────────────────────────────────────────────────────────────┘
```

**数据流（一次"帮我规划五一去成都三天"的完整旅程）**：

1. 前端 `POST /api/conversations` 创建对话（携带 client_tools JSON 声明），WS 订阅事件流
2. 主 Agent 触发 `trip-intake` Skill → 通过 `ask_user_choice` client tool 让用户点选预算/偏好（事件推给前端渲染成卡片）
3. 委派 `web-researcher` 检索"成都 五一 攻略 小红书/马蜂窝 热门路线" → 资料写入 `research/`（每条带来源）
4. 调 `ItineraryTool` 建立三天行程骨架 → `WeatherTool` 拉取 5.1-5.3 天气+日出日落 → `PoiInfoTool` 核对熊猫基地/武侯祠营业时间与路况 → 数据快照存 `realtime/`
5. 委派 `guide-writer` 按模板规范撰写文案 → `RenderGuideTool` 渲染 `guide/index.html`
6. Agent 调 `finish` → Stop Hook 校验（每个 POI 有 source？日期在天气覆盖范围内？HTML 存在？）→ 不通过则打回修改
7. 前端 iframe 加载 `/api/conversations/{id}/workspace/guide/index.html` 展示攻略；攻略库页面读 `guides_index.json` 列出历史攻略，支持 fork 出"方案 B"

### 5.3 项目大纲变更情况

**关键决策：不 fork、不修改 SDK monorepo。** 全部功能通过框架扩展点（自定义工具注册、文件子代理、Skills、Hooks、ClientToolSpec）实现，SDK 作为 pip 依赖引入。新建独立应用仓库：

```
tripsmith/                        # 新仓库（自研部分全在这里）
├── pyproject.toml                # 依赖: openhands-sdk, openhands-tools,
│                                 #       openhands-agent-server, httpx, jinja2
├── backend/
│   ├── tools/                    # ★ 自研工具（注册进 SDK 工具注册表）
│   │   ├── itinerary_tool.py     #   行程 CRUD（trip/day/item 三级）
│   │   ├── weather_tool.py       #   Open-Meteo 封装（天气+日出日落）
│   │   ├── poi_tool.py           #   高德/百度 POI+路况封装
│   │   └── render_guide.py       #   Jinja2 渲染攻略 HTML
│   ├── agent_factory.py          # 组装 trip-planner 主 Agent（预设+工具+技能+hooks）
│   ├── hooks/guide_quality_gate.py  # Stop hook 质量门禁脚本
│   ├── client_tools.py           # ClientToolSpec JSON 声明（前端工具）
│   └── server.py                 # 启动 Agent Server 的入口（--import-modules 注入工具）
├── agent_assets/                 # ★ 放进每个攻略 workspace 的资产
│   ├── agents/                   #   poi-checker.md · guide-writer.md（文件子代理）
│   ├── skills/                   #   trip-intake/ · guide-templates/（SKILL.md）
│   └── templates/                #   guide_base.html.j2 · day_card.html.j2 等
├── frontend/                     # ★ 自研 Web 前端
│   ├── src/pages/                #   Chat / GuidePreview / GuideLibrary / Intake
│   ├── src/components/           #   事件流渲染器（按事件类型分卡片）
│   ├── src/clientTools.ts        #   WS 拦截 client tool ActionEvent 并执行 UI 动作
│   └── package.json              #   可依赖 clients/typescript（npm 包）
├── workspaces/                   # 运行时数据：每个攻略一个目录（挂载给 Agent Server）
└── tests/
```

对 SDK 仓库本身的"大纲变更" = **零**。唯一与服务端相关的接线是启动参数：

```powershell
uv run agent-server --host 127.0.0.1 --port 8000 `
  --extra-python-path backend `
  --import-modules backend.tools.itinerary_tool,backend.tools.weather_tool,backend.tools.poi_tool,backend.tools.render_guide
```

（`--import-modules` 让自定义工具在服务器进程启动时完成注册——这是 agent-server 为外部工具预留的官方机制，PyInstaller 打包同样有效。）

### 5.4 现成可复用清单（不写一行代码就能拿到的能力）

| 能力                             | 来源                                                   | 说明                                                                                                                                                                |
| -------------------------------- | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Agent 运行时全家桶               | `openhands-sdk`                                      | ReAct 循环、事件溯源、持久化恢复、卡死检测、上下文压缩、确认模式、预算管理                                                                                          |
| 服务端 API                       | `openhands-agent-server`                             | 对话 CRUD/run/pause/interrupt/**fork**、WS 事件流、settings/secrets API、Docker 沙箱                                                                          |
| **workspace 静态站点服务** | agent-server `workspace_router`                      | 攻略 HTML 直接被服务（inline + Content-Type + ETag + Range + 路径穿越防护 + `X-Session-API-Key`/cookie 鉴权），前端 iframe 嵌入即可，**无需自建文件服务器** |
| 网页研究子代理                   | 内置 `web-researcher`                                | frontmatter 已配好 browser_tool_set + fetch MCP + Tavily MCP（`TAVILY_API_KEY` 环境变量 `${}` 展开），返回带来源 URL 的结构化摘要                               |
| 浏览器自动化                     | `BrowserToolSet`                                     | navigate/click/type/get_state/get_content/scroll/多标签/rrweb 录屏，用于需要 JS 渲染或交互的资料页                                                                  |
| 网页抓取                         | fetch MCP（`uvx mcp-server-fetch`）                  | 轻量 URL → 文本，遵守 robots.txt，优先于浏览器                                                                                                                     |
| 联网搜索                         | Tavily MCP（`npx tavily-mcp`）                       | API 式搜索，研究的第一选择                                                                                                                                          |
| 任务委派                         | `TaskToolSet` / Delegate                             | 阻塞式子任务（可 resume）/ 多子代理并行                                                                                                                             |
| 进度管理                         | `TaskTrackerTool`                                    | 多日行程规划的 todo/in_progress/done 清单                                                                                                                           |
| 前端工具协议                     | `ClientToolSpec`                                     | 纯 JSON 声明工具，前端经 WS 拦截 ActionEvent 执行（官方示例 `14_client_defined_tools.py` 演示了 show_notification/navigate_to）                                   |
| 质量门禁                         | Hooks（command/prompt/agent 三型）                     | Stop hook 打回机制现成，只需写校验脚本                                                                                                                              |
| 类型化前端客户端                 | `clients/typescript`                                 | 镜像全部 REST/WS 契约的 npm 包，省去手写 API 层                                                                                                                     |
| 结构化收工                       | `get_default_agent(finish_tool_response_schema=...)` | FinishTool 支持 response_schema，强制 Agent 结束时输出结构化交付单（攻略路径/覆盖日期/花费估算）                                                                    |
| 多方案对比                       | 对话 fork                                              | 从任意事件节点分叉出"方案 B"对话，两条时间线独立演化                                                                                                                |

### 5.5 需要自研的部分及实现思路

#### ① ItineraryTool —— 行程唯一真相源（工作量：小，~200 行）

**为什么必须有**：对话上下文会被 Condenser 压缩，纯靠 LLM 记忆管理"第 2 天下午改去了宽窄巷子"必然出错。参照第 3.3 节工具协议，行程必须外部化为结构化文件。

```python
class ItineraryAction(Action):
    command: Literal["create_trip", "add_day", "add_item", "update_item",
                     "move_item", "remove_item", "view", "export"] = ...
    trip / day_index / item 字段...
    # item 结构: {time, poi, duration, cost, transport, source, notes}
```

- 存储：`itinerary.json`（trip → days[] → items[] 三级），Executor 里做纯 JSON 操作
- **`source` 字段强制**：每个 POI item 必须带资料来源（research 文件名或 URL），Stop hook 校验它
- `view` 命令输出给 LLM 的是紧凑 Markdown 表格（省 token），`export` 输出完整 JSON（给渲染工具用）
- 注册方式与第 5.2 节 NovelDBTool 完全相同：`register_tool("itinerary_tool", ItineraryTool)`

#### ② WeatherTool —— 天气与日出日落（工作量：小，~100 行）

- 数据源：**Open-Meteo**（免费、无需 Key、支持逐日/逐小时预报和 `daily=sunrise,sunset`），地理编码用其配套 Geocoding API（城市名 → 经纬度）
- Action：`{location: str, start_date, end_date}`；一次 HTTP 调用返回：每日最高/最低温、降水概率、天气码、**日出日落时间**、逐小时曲线
- Observation 同时做两件事：给 LLM 一段摘要文本（"5.1 多云 18-26°C，日出 06:12…"）+ 把完整 JSON 快照写入 `realtime/weather_{city}_{date}.json`（渲染工具读它，避免二次请求）
- 行程日期超出预报窗口（>16 天）时，Observation 明确告知 LLM"改用气候统计口径"，引导其委派 web-researcher 查历史同期数据

#### ③ PoiInfoTool —— 景区开放情况与交通（工作量：中，~200 行 + 申请 API Key）

- 国内目的地：**高德开放平台**（个人开发者免费额度）——POI 搜索（名称→详情：营业时间、评分、坐标）、路径规划 API（驾车/公交/步行耗时 → 交通状况）、实时路况
- Action：`{command: "search_poi" | "opening_hours" | "route" | "traffic", ...}`
- 兜底策略写进工具 description：API 查不到营业时间 → 返回提示"请委派 poi-checker 子代理查官网/公众号公告"（LLM 会照做，这就是工具描述引导行为的实例）
- 海外目的地：Google Places API 或同样走 poi-checker 子代理
- 密钥管理：走 Agent Server 的 secrets API / 环境变量，配合 SDK 的 `${VAR}` secret 展开，**绝不硬编码**

#### ④ poi-checker / guide-writer 子代理（工作量：小，纯 Markdown）

`.agents/agents/poi-checker.md`：

```markdown
---
name: poi-checker
description: >-
  核实景区实时信息：开放状态、门票、预约要求、临时闭园公告。
  <example>核实熊猫基地五一期间是否需要预约</example>
tools:
  - browser_tool_set
model: inherit
---
你是信息核实员。优先查景区官网、官方公众号文章、近期新闻。
每条结论必须记录：信息内容 + 来源URL + 页面日期，写入 research/poi_{name}.md。
查不到确切信息时如实报告"未能核实"，禁止编造。
```

`.agents/agents/guide-writer.md`：文案写手，读 `itinerary.json` + `research/` + `realtime/`，按 `guide-templates` Skill 的规范产出每个景点的推荐语、避坑提示、餐饮建议，写入 `guide/content.json`（只产内容不碰 HTML——渲染交给 RenderGuideTool，职责分离）。

#### ⑤ 攻略模板与 RenderGuideTool（工作量：中，模板是主要工作量）

- `agent_assets/templates/` 下放 Jinja2 模板：`guide_base.html.j2`（整页骨架：封面/行程总览/逐日卡片/地图/天气表/预算表/贴士/来源列表）+ 组件级宏（day_card、poi_card、weather_strip、budget_table）
- 页面丰富度靠现成前端库（CDN 引入）：Tailwind CSS（样式）、ECharts（预算/天气图表）、高德 JS SDK 或 Leaflet+OpenStreetMap（路线地图）、照片来自 research 阶段下载的合法可商用图片
- `RenderGuideTool`：输入 `{template: "guide_base", output: "guide/index.html"}`，Executor 读 `itinerary.json + guide/content.json + realtime/*.json` 渲染落盘；返回给 LLM 的 Observation 是"已生成 + 文件大小 + 校验结果（模板必需字段是否齐全）"
- 模板选择规范写进 `guide-templates` Skill：亲子游/特种兵/休闲度假三套主题模板，Agent 按用户画像选用

#### ⑥ trip-intake Skill —— 攻略生成引导（工作量：小，纯 Markdown）

```markdown
---
name: trip-intake
description: 旅行需求引导规范。开始规划任何新行程前必须遵循。
---
# 引导流程（缺任何一项先问，不许瞎猜）
1. 目的地与出发地（必填）
2. 日期与天数（必填——决定天气查询窗口）
3. 人数与构成（老人/儿童影响节奏与 POI 选择）
4. 预算区间（决定住宿与餐饮推荐档位）
5. 偏好（自然/人文/美食/购物/网红打卡，最多选3）
6. 硬约束（忌口、无障碍需求、必去/绝不去的地方）

# 引导方式
- 一次最多问 2 个问题，用 ask_user_choice 工具给选项卡片，别让用户写作文
- 信息收集完立即复述确认，然后 create_trip 建档
```

配合 `ask_user_choice` / `show_notification` 两个 ClientToolSpec（纯 JSON，见 `14_client_defined_tools.py` 的写法），前端把提问渲染成可点选卡片——引导体验就从"聊天审讯"变成"表单式对话"。

#### ⑦ 前端应用（工作量：大，但是纯 Web 开发，与 SDK 解耦）

四个页面：

| 页面                 | 实现要点                                                                                                                                                                                                               |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **对话页**     | WS 订阅事件流，按事件类型渲染卡片：MessageEvent→气泡；ActionEvent→"正在查天气…/正在检索小红书…"状态条（用 `summary` 字段，它就是为此设计的约 10 词动作摘要）；ObservationEvent→可折叠结果；TokenEvent→成本角标 |
| **攻略预览页** | `<iframe src="{server}/api/conversations/{id}/workspace/guide/index.html">`（带 session key cookie）；监听渲染类 ObservationEvent 自动刷新 iframe                                                                    |
| **攻略库页**   | 读各 workspace 的 `guides_index.json`（或后端聚合接口）；卡片=封面+目的地+日期+预算；操作：继续对话（resume）、复制为新方案（**fork API**）、导出（下载 workspace/guide/ 目录）                                |
| **新建引导页** | 快捷入口："五一去哪玩"等预设开场白 + 直接创建对话并 send_message                                                                                                                                                       |

client tool 的前端执行器（`clientTools.ts`）：WS 收到 `tool_name ∈ {show_notification, ask_user_choice, open_guide_preview}` 的 ActionEvent → 执行对应 UI 动作 → 按 ClientTool 协议回传结果。API 调用层可直接引入 `clients/typescript` npm 包（它镜像了全部 REST/WS 契约，Agent Canvas 同源）。

#### ⑧ 质量门禁 Stop Hook（工作量：小，~80 行 Python）

`guide_quality_gate.py`（stdin 收 HookEvent JSON，stdout 回 decision）：

1. `itinerary.json` 能解析且天数与用户要求一致
2. 每个 POI item 有非空 `source`，且 source 文件存在于 `research/`
3. 行程日期全部落在 `realtime/weather_*.json` 的覆盖范围内（防"编造天气"）
4. `guide/index.html` 存在且 > 10KB（防空壳交付）
5. 任一不过 → `{"decision": "deny", "feedback": "第2天行程缺少来源标注…"}`，Agent 被打回继续干（对应 4.2 节 ③ 的 FINISHED→RUNNING 循环）

也可用 prompt 型 hook 让一个 LLM 做更柔性的"攻略可读性评审"，两型可叠加。

### 5.6 整体开发计划（六个阶段，每阶段可独立验收）

| 阶段                            | 内容                                                                                                                                                              | 交付/验收标准                                                       | 预估                     |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | ------------------------ |
| **P0 环境与跑通**         | 装依赖；跑通 `01_hello_world.py`、`01_convo_with_local_agent_server.py`、`14_client_defined_tools.py` 三个官方示例；申请 LLM/Tavily/高德 Key                | 三个示例全绿，理解事件流形态                                        | 1-2 天                   |
| **P1 行程核心（纯 CLI）** | ItineraryTool + trip-intake Skill + 主 Agent 组装；本地 `LocalConversation` 跑"对话建行程"                                                                      | 终端里多轮对话能建出结构正确的 itinerary.json；重启进程 resume 不丢 | 3-5 天                   |
| **P2 数据接入**           | WeatherTool、PoiInfoTool；接入内置 web-researcher（配 TAVILY_API_KEY）；写 poi-checker 子代理                                                                     | "查成都五一天气和熊猫基地预约要求"返回带来源的真实数据快照          | 4-6 天                   |
| **P3 攻略渲染**           | 3 套 Jinja2 模板 + RenderGuideTool + guide-writer 子代理 + Stop hook 质量门禁                                                                                     | 一条指令产出可打开的富页面攻略；hook 能拦住缺来源的交付             | 5-7 天（模板打磨占大头） |
| **P4 服务化与前端**       | Agent Server 部署（--import-modules 注入工具）；前端四页面 + WS 事件渲染 + client tools + iframe 预览 + 攻略库                                                    | 浏览器完整走通"引导→规划→渲染→预览→管理"闭环                    | 7-10 天                  |
| **P5 加固**               | Docker 沙箱运行时（隔离浏览器与终端）；fork 多方案对比；预算上限（max_budget_per_run）；secrets 走 server API；模型路由（检索用快模型、文案用强模型）；多用户鉴权 | 沙箱内跑通全流程；单攻略成本可控可统计                              | 5-7 天                   |

**里程碑演示脚本（P4 验收用）**：新建攻略 → 点选引导卡片（预算/偏好）→ Agent 检索并展示"找到 5 篇参考" → 实时数据同步（天气条+日出日落）→ 渲染预览 iframe 出现完整攻略 → 用户说"第二天太赶，改松一点" → Agent 调整行程重渲染 → 攻略库出现 v1/v2 两个版本（fork）。

### 5.7 关键风险与对策

1. **社交平台抓取的合规性（最大风险）**：小红书/抖音等有严格反爬与用户协议限制。对策：优先 Tavily 搜索 + fetch 公开网页（攻略站、马蜂窝公开游记、景区官网）；BrowserToolSet 只用于无登录墙的公开页面；**产品定位为"聚合公开资料并标注来源"，不绕过登录、不破验证码、不采集用户隐私数据**；渲染进攻略的图片只用可商用来源或纯文字引用+链接。
2. **实时数据的时效性**：天气/路况是快照。对策：`realtime/` 文件名带抓取时间戳，攻略页面显著标注"数据截至 X 时"；RenderGuideTool 对超过 24h 的快照给 LLM 返回警告，触发重查。
3. **长对话上下文丢失**：Condenser 压缩可能丢掉早期偏好细节。对策：所有硬信息（预算/忌口/必去清单）在 intake 阶段就 `create_trip` 落库——**外部化记忆永远优先于上下文记忆**（框架设计哲学，见 3.4 节）。
4. **子代理结果不回流**：web-researcher 的产出必须写文件而不是只留在子对话事件流里（TaskObservation 只带摘要）。对策：子代理定义中强制"结论写入 research/*.md"，主 Agent 的提示词规定"引用前必读文件"。
5. **成本失控**：浏览器 + 多子代理 + 渲染迭代很烧 token。对策：每攻略设 `max_budget_per_run`；检索类子代理路由到便宜模型（RouterLLM 或子代理 frontmatter 里 `model: <profile>`）；`ConversationStats` 在前端展示实时花费。

---

### 5.8 延伸探讨：如果基于 SDK 做深度定制，需要动哪些地方？

> 5.3 节的原则是"零 SDK 修改"。但真实产品往往会撞上扩展点的边界。本节回答三个问题：**什么时候才真的需要动 SDK？动的话有哪些层级和做法？代价多大？** 所有结论均对照仓库源码核实。

#### 5.8.1 先划边界：定制强度的四个层级

| 层级                    | 做法                                                                                                          | 适用                                | 维护成本                       |
| ----------------------- | ------------------------------------------------------------------------------------------------------------- | ----------------------------------- | ------------------------------ |
| **L0 纯配置**     | 自定义工具注册、文件子代理、Skills、Hooks、ClientToolSpec、`--import-modules` 注入                          | TripSmith 全部 P0-P5 需求           | 零（SDK 升级无感）             |
| **L1 官方逃生舱** | `Agent(persona=...)`、`Agent(system_prompt=...)`、`system_prompt_filename`+自有模板目录、AgentBase 子类 | 彻底摆脱"编程助手"人设              | 低（公开 API，受弃用政策保护） |
| **L2 私有发行版** | fork monorepo，私有补丁栈 + 定期 rebase                                                                       | 产品与 SDK 演进深度绑定、有专人维护 | 高（见 5.8.7）                 |
| **L3 上游共建**   | 把通用改动做成 PR 提回 OpenHands/software-agent-sdk                                                           | 改动对所有下游都有价值              | 中（走仓库评审与 CI 门禁）     |

**判断准则**：先穷尽 L0，再考虑 L1；只有当需求触及 L2 清单（5.8.6）时才 fork；凡是 fork 里"其实大家都需要"的改动，尽量走 L3 回流上游。

#### 5.8.2 L1 详解：把 Agent 从"编程助手"变成"旅游规划师"的三个官方开关

TripSmith 的主 Agent 若只用默认提示词，LLM 会带着浓重的"软件工程"惯性（谈 git、谈测试、谈代码质量）。SDK 在 `agent/base.py` 与 `agent/agent.py` 中预留了三级递进的官方覆盖机制，**按侵入性从低到高**：

**① `persona` 字段（推荐起点）**。`Agent(persona="你是 TripSmith 旅行总规划师…")` 会替换内置的**人设层与编码工作流分节**——对照 `context/prompts/presets.py` 的 `_DEFAULT_STATIC_SECTIONS`，被 `_ReplacedByPersona` 包裹的分节（Soul、Role、Efficiency、FileSystem、CodeQuality、VersionControl、PullRequests、ProblemSolving、SelfDocumentation、EnvironmentSetup、Troubleshooting）在 persona 存在时全部丢弃；而**能力与策略分节**（Memory、Security、SecurityRiskAssessment、ToolGuidance、ExternalServices、ProcessManagement、ModelSpecific）与全部**动态分节**（技能清单、后缀、密钥、时间）照常生效。这正是旅游 Agent 想要的：扔掉 git/代码质量说教，保留工具指引与安全机制。该字段已进入 `OpenHandsAgentSettings`（settings/model.py），意味着走 Agent Server 时可由前端设置面板直接下发，无需改代码。

**② `system_prompt` 内联字符串（完全接管）**。`Agent(system_prompt="...")` 时 `static_system_message` 直接返回该文本 + 各工具的 `prompt_guidance` 拼接，**跳过整个分节注册表**。源码 docstring 原话："**Not recommended** unless you know what you are doing (e.g. customising agent behaviour for a completely different task)"——旅游规划恰恰就是它点名的"完全不同的任务"。代价：失去内置的安全策略段、模型特定指引（如 Anthropic thinking 的使用规范）、工具指引的自动注入，全部要自己写进提示词。适合对提示词有完全掌控欲、且愿意自己维护安全段的团队。

**③ `system_prompt_filename` + 自有模板目录（结构化自定义）**。`AgentBase` 子类可覆写 `prompt_dir` 属性指向自己的 Jinja2 模板目录，或传自定义 `system_prompt_filename`（与内联 `system_prompt` 互斥，有 model_validator 强制）。此时 `_prompt_preset` 返回 None，走"Jinja 逃生舱"渲染你自己的模板，同时 `system_prompt_kwargs` 可以注入任意模板变量（如 `user_tier`、`brand_name`）。适合需要"同一套模板、按租户/品牌渲染不同变量"的 SaaS 场景。

**三者与动态上下文的关系**：无论选哪条路，`AgentContext` 的动态层（技能渐进披露、`system_message_suffix`、密钥清单、当前时间）**始终追加**在静态提示词之后——5.5 节的 trip-intake Skill 机制在任何一级覆盖下都继续工作。

#### 5.8.3 L2 候选清单：哪些需求真正需要改 SDK 源码

以下是 TripSmith 类产品**可能**撞上扩展点边界的场景，按模块归类，每项标注改动位置、难度与替代方案：

| #  | 需求场景                                                             | 触及模块                       | 需要做的调整                                                                                                                                                                                                                                                                                            | 难度          | 不改 SDK 的替代                                                                                                                      |
| -- | -------------------------------------------------------------------- | ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 1  | 注册"travel"专属提示词预设（像 PLANNING 那样的成套分节组合）         | `context/prompts/presets.py` | `PromptPreset` 是硬编码 StrEnum，`create_registry()` 用 match-case 分派——新增预设要改枚举、加 `_TRAVEL_STATIC_SECTIONS` 元组、扩 match 分支。更好的改法是把预设注册开放为插件式 API（`register_preset(name, sections)`），这是典型的可上游化改动                                              | ★★☆        | L1-③ 自有模板目录，或 persona + suffix 组合已能覆盖 90%                                                                             |
| 2  | 自定义提示词分节（如"旅行安全须知"固定段）                           | `context/prompts/sections/`  | 分节是带 `guard()`/`render()` 的类，`PromptRegistry.register()` 本身可编程调用；但 Agent 内部通过 `_prompt_preset → create_registry()` 取注册表，**没有暴露"往默认注册表追加分节"的公开入口**——要么 fork 改 presets，要么 AgentBase 子类覆写 `static_system_message` 组装逻辑        | ★★☆        | 静态内容走 persona/system_prompt；条件性内容做成 `trigger=None` 的常驻 Skill                                                       |
| 3  | 大体积攻略配图（几十张照片进 workspace）                             | agent-server 文件链路          | workspace 静态服务（F16）**只出不进**：有下载路由、无上传 API。图片若经工具调用传输，会作为参数进事件流并被持久化，几十 MB 图片会撑爆 events 目录。改法：给 agent-server 加 `POST /api/conversations/{id}/workspace/{path}` 上传路由（带同样的穿越防护与鉴权组），前端直传                      | ★★★        | 短期：让 Agent 用 terminal 工具 `curl` 下载合法图片源；或前端渲染时按 URL 引用外部图床                                             |
| 4  | 攻略结构化数据的一等公民建模                                         | `event/`、`settings/`      | 若想把 Itinerary 做成 SDK 级事件类型（而非文件），需要：新 Event 子类（自动进 DiscriminatedUnion 注册表）+ **永久的向后兼容义务**（事件弃用政策：旧事件必须永远可加载，`_DEPRECATED_FIELDS` 处理器永不删除）+ 若进设置模型则触发 `schema_version` 迁移链与黄金夹具更新                        | ★★★★      | **强烈建议维持文件方案**（itinerary.json）。业务数据进框架事件模型是过度设计：事件流的职责是"Agent 行为记录"，不是"业务数据库" |
| 5  | 自定义 client tool 的结果回传语义（如 ask_user_choice 超时、默认值） | `tool/client_tool.py`        | 现状：ActionEvent 经 WS 推给前端后 SDK **立即返回确认 Observation**（不等前端真实结果），前端结果需经下一条消息回流。若要"阻塞等待用户选择 + 超时默认"，需改 ClientToolExecutor 的等待/超时逻辑，并与 conversation 的 FIFO 锁、状态锁协调（避免死锁，参考 `_step_holds_state_lock` 的既有处理） | ★★★        | 用确认模式（WAITING_FOR_CONFIRMATION 状态）承载"需要用户拍板"的节点；或前端把选择结果作为新 user message 发回                        |
| 6  | ClientTool 同名重注册的进程级约束                                    | `tool/client_tool.py`        | `ClientAction_<name>` 动态类型**进程全局缓存**，同名不同 Schema 直接抛 `ClientToolSchemaConflictError`（因为 kind 注册进全局 DiscriminatedUnion，重名会破坏事件反序列化）。多租户下若不同用户的同名工具参数不同，需要改缓存键（如加租户前缀）或放宽为"以首次注册为准+告警"                    | ★★☆        | 规范约束：client tool 命名全局唯一（`tripsmith.ask_user_choice`），Schema 版本化演进                                               |
| 7  | 旅游领域的安全策略                                                   | `security/`                  | 内置 shell AST 解析、LLM 风险分析器、ToolShield/GraySwan 接入、`security_policy_filename` 自定义策略文件。若要"禁止 Agent 访问用户支付页面"这类领域策略：优先写自定义 `SecurityAnalyzerBase` 子类（可编程注入，不算改 SDK）；只有需要新的**风险分类维度**（如隐私等级）才改 `risk.py`       | ★☆☆~★★★ | 自定义 analyzer + PreToolUse hook 拦截 + 子代理 `permission_mode` 三层已足够                                                       |
| 8  | 对话分叉的产品化（"方案 B"从任意节点 fork）                          | conversation fork 路径         | fork 机制现成（事件树 `parent_id` + 服务端 fork API）。产品化要动的往往不是 SDK 而是前端与 server 路由编排；只有需要"fork 时裁剪事件（去掉敏感研究资料）"这类语义才触及 SDK                                                                                                                           | ★☆☆        | 现有 fork + 导出前脱敏脚本                                                                                                           |
| 9  | Condenser 的领域化（压缩时保留行程硬信息）                           | `context/condenser/`         | 压缩器可整体替换（`Agent(condenser=...)`），自定义"旅行记忆压缩器"（摘要时强制保留预算/日期/忌口等槽位）**不需要改 SDK**；只有想改默认 `LLMSummarizingCondenser` 的保护策略本身才 fork                                                                                                        | ★☆☆        | 自定义 Condenser 子类 + 硬信息落 itinerary.json 双保险                                                                               |
| 10 | Agent Server 的多租户配额（每用户攻略数/并发数）                     | agent-server                   | 现有 `max_budget_per_run`、持久化与限额（F31）是单对话粒度。租户级配额需要新中间件 + 存储，属于 server 层定制而非 SDK 核心——fork agent-server 包比 fork sdk 包代价小得多                                                                                                                            | ★★★        | 网关层（Nginx/API Gateway）做租户限流兜底                                                                                            |

**规律总结**：真正躲不开 SDK 修改的只有三类——**提示词分节注册表的开放化**（#1/#2）、**workspace 文件上行通道**（#3）、**client tool 交互语义**（#5/#6）。其余需求要么有官方注入点，要么属于"应该克制"的过度定制（#4）。

#### 5.8.4 隐藏的兼容性约束（定制前必须知道的坑）

1. **自定义 Action 类型的全局注册**：每个工具 Action 子类都以 `kind` 注册进进程级 DiscriminatedUnion（`utils/models.py::resolve_kind`）。自定义工具在**服务器进程**必须先行导入注册（这就是 `--import-modules` 存在的原因，conversation_service 里还有动态 `tool_module_qualnames` 导入兜底）；漏注册的表现是恢复对话时事件反序列化失败。同名类重复创建会抛 duplicate-class 错误——ClientTool 的缓存机制（5.8.3 #6）就是为规避此坑而生。
2. **持久化设置的兼容门禁**：若定制触及 `AgentSettings`/`ConversationSettings` 的持久化形状，仓库有完整义务链：bump `schema_version`（当前 v8）→ 写 `_migrate_vN_to_vN+1` → 加 `tests/sdk/persisted_settings_baselines/vN/` 黄金夹具（含 `__expected__` 哨兵值映射）→ 过 `check_persisted_settings_compat.py` CI（它还会用 uv 装 PyPI 历史基线做 `exclude-newer` 对照）。fork 后这套门禁依然要自己维护，否则用户的旧攻略配置会在升级后加载失败。
3. **公开 API 移除政策**：凡经 `openhands.sdk.__all__` 导出的符号，移除需先加弃用标记且 removal 目标 ≥ 5 个 minor 版本之后；REST 契约破坏同样要 5 个 minor 的跑道。fork 私有发行版不受此约束，但**意味着你无法平滑跟随上游**——上游按此节奏演进，你的补丁栈每次 rebase 都要重新对表。
4. **LLM 消息构造不变量**：任何定制提示词路径（persona/自有模板/新预设）都必须保证 system 消息在首条 user 消息之前（`Agent.init_state()` 有断言，DEVELOPMENT.md 将其列为全仓库铁律，condenser/goal judge/安全分析器等独立调用同样适用）。自定义分节时别把动态内容排到 system 段之外。
5. **子代理的 MCP 继承语义**：文件子代理 frontmatter 里声明的 `mcp_config` 在**被委派运行时会被忽略**——`scope.py` 的 `inherit_mcp_config` 让子代理精确继承父代理解析后的 MCP 服务器（含插件合并与 `${VAR}` 密钥展开）。若旅游攻略的 poi-checker 子代理需要独立的 MCP 服务器，要么挂到主 Agent 配置，要么改 scope 逻辑（fork 点）。
6. **内置子代理名的向后兼容映射**：`get_agent_factory()` 里存在旧名→新名映射（如 `code explorer` → `code-explorer`）。自定义子代理命名避开内置名的历史变体，防止路由歧义。

#### 5.8.5 建议的 Fork 维护模型（如果走到 L2）

- **补丁栈最小化**：只 fork 必须 fork 的包（多数产品只需动 `openhands-sdk` 的 prompts/client_tool，或 `openhands-agent-server` 的路由层——**优先 fork server 而非 sdk**，server 的契约面小、迭代快、定制天然合理）
- **私有分支策略**：`vendor/main` 跟踪上游 tag + `product/patches` 系列小补丁（每补丁单一主题，便于 rebase 与上游化）；用 `git rebase --onto` 随上游 minor 版本滚动
- **CI 对齐**：把上游的 `tests.yml`、persisted-settings 兼容检查、API breakage 检查搬进私有 CI——fork 后这些门禁不会自动保护你
- **上游化回流**：每个补丁定期评估"能否提 PR 回上游"（5.8.3 #1 的预设注册开放化、#3 的 workspace 上传 API 都是高价值候选）；被合入的补丁从私有栈删除
- **版本钉扎**：`pyproject.toml` 钉住上游 commit/tag，禁止 float，升级走显式 rebase 流程

#### 5.8.6 给 TripSmith 的落地结论

1. **P0-P5 全程零 SDK 修改**：5.2-5.6 的方案全部落在 L0+L1（`persona` 是唯一的 L1 依赖，且已是公开设置字段）。
2. **第一个可能被迫 fork 的点**是 #3（攻略配图上行走廊）——建议 P4 阶段先用"terminal curl 下载 + 外部图床引用"验证产品，确认图片规模真的成为瓶颈后，再以"workspace 上传 API"为题提上游 PR（对所有做富产物 Agent 的下游都有价值，被合入概率高）。
3. **第二个候选**是 #5/#6（前端交互工具的等待语义）——若产品强依赖"Agent 弹卡片等用户选择再继续"的同步体验，先评估确认模式能否承载；不能承载时这是最值得 fork `client_tool.py` 的一处，改动面小且隔离性好。
4. **坚决不做** #4（业务数据进事件模型）：itinerary.json 文件方案在可维护性、可调试性（直接 cat/diff）、恢复语义上全面优于自定义事件类型，且避开了永久向后兼容义务。

---

## 六、总结与学习路线

### 6.1 框架精髓（一句话版）

**事件溯源是骨架**（一切皆不可变事件，持久化/恢复/UI/审计免费获得）；**ReAct 状态机是心脏**（run 循环驱动 step：组装上下文 → LLM 决策 → 确认关卡 → 工具执行 → 观察回灌，Condenser 保证长任务不爆上下文）；**注册表 + 文件约定是扩展面**（工具、技能、子代理、插件全部"注册即得、先到先得"，无需改框架一行代码）；**本地/远程同构是翅膀**（换个 Workspace，Agent 就从笔记本飞进沙箱）。

### 6.2 建议学习路径（按仓库示例）

1. **入门**：`examples/01_standalone_sdk/01_hello_world.py` → `02_custom_tools.py`（工具协议）→ `04_confirmation_mode_example.py`（确认机制）
2. **上下文与记忆**：`14_context_condenser.py`、`10_persistence.py`、`03_activate_skill.py`
3. **多代理**：`24_planning_agent_workflow.py`（规划-执行两段式）→ `25_agent_delegation.py`（并行委派）
4. **控制与安全**：`33_hooks/`、`16_llm_security_analyzer.py`、`20_stuck_detector.py`
5. **服务化**：`examples/02_remote_agent_server/01_convo_with_local_agent_server.py` → `02_convo_with_docker_sandboxed_server.py` → `12_settings_and_secrets_api.py`
6. **生态**：`07_mcp_integration.py`、`examples/05_skills_and_plugins/`
7. **深挖源码**：`agent/agent.py::_step` → `conversation/impl/local_conversation.py::_run` → `context/condenser/README.md` → `subagent/AGENTS.md`（这四份材料覆盖了 90% 的运行语义）

### 6.3 参考资料

- 仓库内：[README.md](./README.md) · [DEVELOPMENT.md](./DEVELOPMENT.md) · [AGENTS.md](./AGENTS.md) · 各包 AGENTS.md
- 官方文档：[https://docs.openhands.dev/sdk](https://docs.openhands.dev/sdk)（Getting Started / Architecture / Guides / Agent Server API Reference）
- 技术报告：[arXiv:2511.03690](https://arxiv.org/abs/2511.03690)
- Agent Server 功能地图（34 个特性文档）：`.agents/skills/verify-agent-server/references/feature-map/`
