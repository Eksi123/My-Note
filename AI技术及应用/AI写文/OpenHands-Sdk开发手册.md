# OpenHands SDK 开发手册：架构全解、运行原理与 AI Agent 应用实战

> 本文基于 software-agent-sdk 仓库源码（v1.56.0）撰写，覆盖：整体介绍 → 完整项目大纲 → 逐模块功能细节 → Agent 运行逻辑深度剖析 → 完整实战设计（AI 旅游攻略规划 Agent：开发计划、技术架构与实现方案）。

---

## 目录

1. [OpenHands SDK 整体介绍](#一openhands-sdk-整体介绍)
2. [完整项目大纲](#二完整项目大纲)
3. [各模块功能细节](#三各模块功能细节)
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

## 三、各模块功能细节

### 3.1 LLM 层：一个类管住所有模型

`LLM`（`llm/llm.py`）是整个框架唯一的模型出口，核心能力：

**双传输 API**。同时支持 Chat Completions（`completion()`）和 OpenAI Responses API（`responses()`），每条路径都有同步/异步两个版本（`acompletion`/`aresponses`）。异步链路全程贯通：`LLM.acompletion() → _atransport_call() → tenacity retry → condenser acondense() → Agent.astep() → LocalConversation.arun()`。

**可靠性机制**：

- **tenacity 重试**：对瞬态错误（`RateLimitError`、`BadGatewayError`、`ServiceUnavailableError`、`LiteLLMTimeout`）自动指数退避；异步硬超时放在重试装饰器内部，使每次超时都可重试
- **异常分类映射**：各家厂商报错统一映射为 `LLMContextWindowExceedError`（触发压缩）、`LLMAuthenticationError`（直接失败）、`LLMContentPolicyViolationError`（注入提示后继续）、`LLMMalformedConversationHistoryError`（Anthropic 畸形工具历史，走压缩恢复）等类型
- **FallbackStrategy**：主模型不可用时按策略切换备用模型
- **特性注册表**（`utils/model_features.py`）：以"模型/供应商能力"表达行为差异（是否支持视觉、思考块、并行工具调用），避免在 `llm.py` 里散落 if-else

**流式与指标**。`on_token` 回调支持同步/异步（`AnyTokenCallbackType` 联合类型，`_invoke_token_callback()` 透明分发）；`llm.metrics.accumulated_cost` 实时累计花费，`ConversationStats` 汇总整场对话的 Token 用量。

**多模型路由**。`RouterLLM`（`llm/router/base.py`）继承自 `LLM`，持有 `llms_for_routing` 字典，通过 `select_llm()` 在运行时按任务特征选路——对上层完全透明，Agent 感知不到背后是多个模型。配合内置的 `SwitchLLMTool` / `ClassifyAndSwitchLLMTool`，Agent 甚至可以自己决定"这步用便宜模型、那步用强模型"。

**密钥安全**。`api_key` 是 `SecretStr`，序列化走 `pydantic_secrets.serialize_secret()`：默认掩码，显式 `expose_secrets` 或加密 cipher 才输出明文；日志、持久化、WebSocket 全链路不泄露。

### 3.2 事件系统：框架的总线与"黑匣子"

**基类**（`event/base.py`）：

```python
class Event(DiscriminatedUnionMixin, ABC):
    model_config = ConfigDict(extra="forbid", frozen=True)  # 不可变 + 拒绝未知字段
    id: EventID            # UUID
    timestamp: str
    source: SourceType     # "user" | "agent" | "environment"
    parent_id: EventID | None  # 事件树：支持对话分叉，兄弟分支共享 parent_id
```

**事件家族**（按用途分类）：

| 事件                       | 含义                                                                                   | 关键字段                                                                                                                                                                                                               |
| -------------------------- | -------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SystemPromptEvent`      | 系统提示词，**必须位于事件流头部**（index 0/1，`Agent.init_state()` 断言保证） | llm_message                                                                                                                                                                                                            |
| `MessageEvent`           | 用户或 Agent 的普通消息                                                                | llm_message（role + content）                                                                                                                                                                                          |
| `ActionEvent`            | Agent 决定调用工具                                                                     | `thought`（思考过程）、`action`（结构化参数）、`tool_name`、`tool_call_id`、`llm_response_id`（同批并行调用共享）、`security_risk`（LLM 预测的风险）、`summary`（约 10 词的动作摘要）、`critic_result` |
| `ObservationEvent`       | 工具执行结果                                                                           | observation（含 `to_llm_content` 投影）                                                                                                                                                                              |
| `Condensation`           | 上下文压缩"墓碑"（类似 Cassandra/Kafka 的 tombstone）                                  | 记录哪些事件被摘要替换                                                                                                                                                                                                 |
| `TokenEvent`             | Token 用量                                                                             | usage                                                                                                                                                                                                                  |
| `SecurityAnalysisEvent`  | 安全分析结果                                                                           | risk/metadata                                                                                                                                                                                                          |
| `HookExecutionEvent`     | Hook 执行记录                                                                          | hook_event_type、decision                                                                                                                                                                                              |
| `ConversationErrorEvent` | 运行错误                                                                               | code（如 MaxIterationsReached）、detail                                                                                                                                                                                |

**双向投影**：`LLMConvertibleEvent.events_to_messages()` 把事件流重放为 LLM 消息序列。它不是简单遍历——同一次 LLM 响应产生的多个 `ActionEvent`（并行函数调用）会按 `llm_response_id` 合并为一条 assistant 消息；相邻可合并的 user 消息也会拼接。这是"事件是真相之源，消息只是投影"架构的关键实现。

**持久化**：`EventLog`（`conversation/event_store.py`）基于 `FileStore` 落盘，带 `.eventlog.lock` 文件锁保证多进程安全，`.eventlog-len-{N}.marker` 侧车文件让写入者一次 `exists()` 就能校验长度。事件按索引和 EventID 双索引，读取带缓存。

**兼容性铁律**：旧事件**永远**必须能加载。删除事件字段时不许直接 `extra="forbid"` 拒绝，而要注册永久性的 `_DEPRECATED_FIELDS` 校验器静默丢弃旧字段——生产系统随时可能恢复几个月前的对话。

### 3.3 Agent 层：决策引擎的全部细节

`Agent`（`agent/agent.py`）是冻结的 Pydantic 模型（无状态、可跨对话共享），核心字段：`llm`、`tools`（`Tool` 引用列表）、`agent_context`、`condenser`、`tool_concurrency_limit`、`security_analyzer` 等。

**初始化（`init_state()`）**：把 `SystemPromptEvent` 钉在事件流头部，断言任何用户 `MessageEvent` 不得先于它出现——这是全仓库强制的"LLM 消息构造不变量"（system 必须先于第一条 user），condenser、goal judge、安全分析器等所有独立 LLM 调用同样遵守。

**单步决策（`_step()`）** 完整流程见第四章。这里补充几个易被忽略的细节：

- **畸形工具调用自愈**：`fix_malformed_tool_arguments()` / `normalize_tool_call()` 会修复 LLM 产出的不规范 JSON 参数；修复失败抛 `FunctionCallValidationError`，错误文本作为 user 消息回灌，让 LLM 下一轮自我纠正——而不是崩溃
- **非视觉模型的图片降级**：用户发了图片但模型不支持视觉时，若注册了 `VisionInspectTool` 就把图片替换为引用并暴露代查工具；否则直接生成一条解释性 assistant 消息并结束本轮
- **安全风险预测**：`add_security_risk_prediction=True` 让 LLM 在生成工具调用的同时输出 `security_risk` 字段，联动确认策略
- **并行工具执行**：`ParallelToolExecutor` 按 `tool_concurrency_limit` 并发执行同一响应中的多个动作，全部产出后才进入下一轮采样
- **Finish 截断**：一批动作中若出现 `FinishAction`，其后的动作被丢弃（`_truncate_at_finish`），避免"已完成还在执行"

**Critic 混入**（`critic_mixin.py`）：可选的自我批评环节，用另一个 LLM 对动作和历史打分，结果写入 `ActionEvent.critic_result`。

**ACP 代理**（`acp_agent.py`）：通过 Agent Client Protocol 把外部 Agent（如 Claude Code、Codex）当作 SDK Agent 使用——系统提示词和工具由 ACP 服务器管理，SDK 只发占位 SystemPromptEvent 供可视化。

### 3.4 工具层：协议、注册表与内置工具全家福

**三元组协议**（`tool/tool.py` + `tool/schema.py`）：

```python
class Action(BaseModel):        # LLM 填写的输入参数（自动生成 JSON Schema）
    ...
class Observation(BaseModel):   # 执行结果
    @property
    def to_llm_content(self) -> Sequence[TextContent | ImageContent]:
        ...                     # 投影回 LLM 消息的内容
class ToolExecutor(ABC, Generic[ActionT, ObservationT]):
    def __call__(self, action, conversation=None) -> ObservationT: ...
class ToolDefinition(BaseModel, Generic[ActionT, ObservationT]):
    description: str            # 直接进入 LLM 函数调用 Schema —— 描述即提示词
    action_type / observation_type / executor
    @classmethod
    def create(cls, conv_state, **params) -> Sequence[ToolDefinition]: ...
```

**注册表**（`tool/registry.py`）：`register_tool(name, class_or_instance)` 注册；`Tool(name=..., params=...)` 只是轻量引用（spec），实例化延迟到对话创建时——`create()` 类方法届时拿到 `ConversationState`，从而获得 workspace 工作目录等运行时信息。一个 ToolSet 可以一次产出多个工具（如 `BrowserToolSet`）。`list_usable_tools()` 过滤环境不可用的工具（如无 Chromium 时的浏览器工具，`is_usable()` 钩子），agent-server 的 `/server_info` 直接消费它。

**SDK 内置工具**（不接触环境，`tool/builtins/`）：

| 工具                         | 作用                                                                                          |
| ---------------------------- | --------------------------------------------------------------------------------------------- |
| `FinishTool`               | 任务完成信号；可带 `response_schema` 强制结构化产出                                         |
| `ThinkTool`                | 只思考不行动，推理外化                                                                        |
| `InvokeSkillTool`          | 按需激活 AgentSkills 技能（仅当加载了技能时自动挂载）                                         |
| `SwitchLLMTool`            | 运行时切换 LLM（工具在 worker 线程执行，通过 `_step_holds_state_lock` 避免与 run 循环死锁） |
| `ClassifyAndSwitchLLMTool` | 先分类任务再自动选模型                                                                        |
| `VisionInspectTool`        | 非视觉模型的图片代查                                                                          |

**环境工具**（openhands-tools）细节举要：

- **TerminalTool**：持久 shell 会话（跨调用保留 cwd/env）。`TerminalAction(command, is_input, timeout)`——`is_input=True` 时是向运行中进程喂输入（支持 `ENTER`/`BS` 等控制键名）；无 timeout 时命令静默 `NO_CHANGE_TIMEOUT_SECONDS` 秒会软暂停请求确认；`exit_code=-1` 表示软超时进程未结束。还内置"参数形态检测"：LLM 误把 Python 字典塞进 `command` 时返回专门的纠错提示
- **FileEditorTool**：`view/create/str_replace/insert/undo_edit` 五命令；`str_replace` 要求 `old_str` 唯一匹配；`undo_edit` 可回滚该文件最后一次编辑；长输出自动截断标记 `<response clipped>`；状态跨调用持久
- **TaskTrackerTool**：`view/plan` 两命令维护任务清单，状态 `todo/in_progress/done`——Agent 的"外部工作记忆"，长任务防迷失
- **TaskToolSet**：`TaskAction(description, prompt, subagent_type, resume)` 委派子代理任务，阻塞等待结果；`resume` 传 task_id 可续跑之前的子任务
- **Delegate 工具**：`DelegateAction.tasks: dict[str, str]`（子代理名 → 任务），多子代理**并行**执行（线程池），按输入顺序收集结果
- **GrepTool/GlobTool**：搜索双通道，rg → 系统 grep → Python 三级回退保证跨平台可用

### 3.5 Context 层：AgentContext、Skills 与 Condenser

**AgentContext**（`context/agent_context.py`）是提示词扩展的中央容器，统一管理：

- `skills`：技能列表（渐进式披露，见下）
- `system_message_suffix` / `user_message_suffix`：追加到系统/用户消息的文本
- 仓库上下文（repo skills）、运行时上下文（主机、工作目录、密钥清单、当前时间）
- `secrets`：以 `${VAR}` 形式在提示词中引用、执行时展开的密钥

**Skills 技能系统**（`skills/`）：遵循 AgentSkills 规范的 `SKILL.md`（YAML frontmatter：`name`/`description`/`license` + Markdown 正文）。核心机制是**渐进式披露**：默认只把技能的 name+description（截断至 1024 字符）注入系统提示词的 `<available_skills>` 区；Agent 判断相关时调用 `InvokeSkillTool` 才加载全文——避免技能库膨胀撑爆上下文。三种触发器：

- `trigger=None`：始终激活（仓库级规范）
- `KeywordTrigger(keywords=[...])`：用户消息含关键词时激活
- `PathTrigger`（gitignore 风格 glob，`**`/`*`/`?`）/ `TaskTrigger`：路径或任务条件激活

技能可从项目目录、用户目录（`~/.openhands/skills/`）和 marketplace（默认 `OpenHands/extensions` 仓库，含 uv/deno 等公共技能）加载。

**Condenser 压缩器**（`context/condenser/`）：解决"append-only 事件日志如何遗忘"的问题。机制：

1. 事件日志只能追加，压缩以 `Condensation` "墓碑"事件表达（记录被替换区间与摘要）
2. `View` 类实时应用墓碑，维护"当前对 LLM 有效的事件视图"
3. **触发**：软触发（视图超过 `max_size=240` 条或 `max_tokens` 上限——压缩失败可跳过下轮再试）；硬触发（上下文溢出异常或用户显式 `conversation.condense()`——必须成功，否则 `hard_context_reset` 全量摘要重置）
4. **策略**：`LLMSummarizingCondenser` 保护头部 `keep_first=2` 条事件（系统提示+首条用户消息永不压缩）和后半段近期事件，把前半段交给 LLM 摘要；未来的压缩会"摘要的摘要"，重要信息得以保留。这个平衡点经过基准测试验证：控制单次补全成本、降低缓存重建频率、保住早期与近期上下文

### 3.6 Conversation 层：状态机、并发与持久化

**执行状态机**（`ConversationExecutionStatus`）：

```
IDLE ──run()──▶ RUNNING ──agent finish──▶ FINISHED（先过 Stop Hooks）
                  │  ├──pause()──▶ PAUSED        │
                  │  ├──高危动作──▶ WAITING_FOR_CONFIRMATION ──批准──▶ RUNNING
                  │  ├──异常──▶ ERROR            └──hook 拒绝──▶ RUNNING（注入反馈继续）
                  └──循环检测──▶ STUCK
另有 DELETING（删除中）；FINISHED/ERROR/STUCK 为终态（is_terminal）
```

**并发控制**：`ConversationState` 自带状态锁；`send_message()` 与 `run()` 通过 `FIFOLock` 公平排队。run 循环持有锁执行 `agent.step()`，期间 `switch_llm` 这类在 worker 线程上改状态的工具通过 `_step_holds_state_lock` 标志跳过重复加锁（防死锁，issue #3485）。FINISHED 后循环不立即退出而是再检查一次——允许收尾瞬间并发到达的用户消息把状态翻回 IDLE 继续处理，消息不丢失。

**插件懒加载**（`_ensure_agent_ready()`）：插件在首次 `send_message()`/`run()` 时才加载：解析 `PluginSource`（本地路径或 `github:org/repo@ref`）→ 合并插件的 skills/MCP 配置/hooks/agents → 与显式 `hook_config` 组合（显式 hooks 先跑）→ 执行 SessionStart hooks。注册顺序即优先级：**先到先得**（显式注册 > 插件 > 项目级文件代理 > 用户级文件代理 > 内置）。

**持久化与恢复**：`persistence_dir` + `conversation_id` 落盘 `ConversationState`（含 Agent 配置快照——恢复时可检测工具/LLM 变更）与 EventLog；重启后重放事件即恢复。中断：`interrupt()` 取消在飞的 `arun()` 任务，`asyncio.CancelledError` 从 LLM HTTP 流一路穿透到对话循环（LLM/Agent 都是冻结无状态模型，无需逐层中断 API），状态置 PAUSED 并发 `InterruptEvent`。

**卡死检测**（`stuck_detector.py`）：扫描近期事件识别重复模式（同工具同参数循环、重复报错），触发 STUCK 或注入 nudge 消息推 Agent 换思路。

**目标系统**（`goal/`）：`GoalJudge` 用 LLM 判定"用户目标是否真正达成"，`controller/runner` 编排达成前的持续迭代。

### 3.7 Subagent 层：文件定义的多代理体系

**Markdown 文件代理**：带 YAML frontmatter 的 `.md` 文件即一个子代理定义，发现目录（优先级从高到低）：

```
{project}/.agents/agents/*.md
{project}/.openhands/agents/*.md
~/.agents/agents/*.md
~/.openhands/agents/*.md
```

frontmatter 支持的键：`name`、`description`（可含 `<example>` 触发示例）、`tools`、`skills`、`model`（`inherit` 复用父 LLM 或指定档案名）、`max_iteration_per_run`、`max_budget_per_run`、`hooks`、`mcp_config`、`permission_mode`（`always_confirm`/`never_confirm`/`confirm_risky`）、`condenser`、`color`。**Markdown 正文成为子代理的系统提示词**（以 `system_message_suffix` 追加）。未知键保留在 `metadata`。解析/注册失败都是非致命的：记警告、跳过、继续。

**编程式注册**：

```python
register_agent(name="my_agent", factory_func=create_fn, description="...")
```

`factory_func` 接收 `LLM` 返回 `Agent`。子代理通过 `TaskToolSet`（单个、阻塞、可 resume）或 `Delegate`（多个、并行）被调用；子代理继承父代理解析后的 MCP 配置（`inherit_mcp_config`），不重复合并插件服务器。

**内置子代理**：`general-purpose`（全能）、`bash-runner`（命令执行）、`code-explorer`（代码追踪）、`web researcher`（网页调研）——TaskTool 的描述文本里直接内嵌了每类的正例，引导 LLM 正确路由。

### 3.8 Hooks、Security、MCP、Plugin、Settings

**Hooks**：6 个挂载点 × 3 种执行器。

- 事件类型：`PreToolUse`（工具执行前，可拦截）、`PostToolUse`（执行后）、`UserPromptSubmit`（用户消息提交时，可屏蔽）、`SessionStart`/`SessionEnd`（客户端本地执行）、`Stop`（Agent 声称完成时，可拒绝停止并注入反馈强制返工）
- 执行器类型：`command`（子进程脚本，stdin 收 JSON 格式的 `HookEvent`，stdout 回 `HookDecision`: allow/deny + feedback）、`prompt`（单次 LLM 补全评估）、`agent`（带工具的完整 Agent 评估，`max_iterations` 限步）
- 典型用法：PreToolUse 拦 `rm -rf /`；Stop hook 跑 `python -m py_compile` 强制语法合格才准收工

**Security**：纵深防御。`risk.py` 定义风险等级；`llm_analyzer.py` 让主 LLM 顺带预测每个动作风险（零额外调用）；`toolshield_llm_analyzer.py`/`grayswan/` 接第三方分析器；`shell_parser.py` 把 shell 命令解析成 AST 识别危险结构；`confirmation_policy.py` 决定何种风险需要人工确认（联动 `WAITING_FOR_CONFIRMATION` 状态）。

**MCP**：`mcp_config={"name": MCPServer(command=..., args=...)}` 声明 stdio/SSE/HTTP 服务器；`MCPClient` 管理连接与生命周期；远端工具被适配为 `MCPToolDefinition` 融入统一执行体系；`oauth.py` 支持完整 OAuth 授权流。序列化保持紧凑（`exclude_none/exclude_defaults`），SDK 自有 `MCPServer` 模型仅在 FastMCP 边界转换为对方类型。

**Plugin**：兼容 Claude Code 插件目录格式——`.claude-plugin/plugin.json` 清单 + `skills/` + `hooks/hooks.json` + `.mcp.json` + `agents/` + `commands/`，一个目录打包分发光谱全套扩展；`PluginSource` 支持 `github:org/repo@ref` 远程安装。

**Settings**：`AgentSettings`/`ConversationSettings`（含 `confirmation_mode`、`security_analyzer`）是规范化设置模型，`export_settings_schema()` 导出带元数据（分节、prominence、选项枚举）的 JSON Schema 供任意 UI 渲染表单；持久化带 `schema_version`（当前 v8）迁移链 + 黄金夹具 + CI 兼容性门禁，保证老配置永远可加载。

### 3.9 Workspace 与 Agent Server

**Workspace**：SDK 侧抽象（`LocalWorkspace`/`RemoteWorkspace`/`AsyncRemoteWorkspace`）+ openhands-workspace 包的实现（docker/apptainer/agent_sandbox/cloud/remote_api）。RemoteWorkspace 的 git 操作走 `/api/git/changes`、`/api/git/diff`（path 查询参数用斜杠规范化——Windows 兼容）。git 仓库型本地工作空间的对话 worktree 位于 `/tmp/conversation-worktrees/<conversation_id>/<repo_name>`。

**Agent Server**：FastAPI + uvicorn，入口 `agent-server`（`python -m openhands.agent_server`）。默认端口 8000；未配置认证时默认只绑 127.0.0.1，配置 `SESSION_API_KEY` 后才绑 0.0.0.0（绑定守卫防裸奔）。30+ 路由模块覆盖：对话生命周期、事件订阅（WebSocket）、运行/暂停/中断、确认与安全、模型切换、fork/导航/压缩、goals、运行时与凭证、bash 会话、文件、git、工作空间服务与 VSCode 集成、设置与密钥、MCP（含 OAuth）、LLM/Agent/Meta 档案、技能、插件、hooks、子代理、Canvas 扩展、OpenAI 兼容网关、持久化与限额、webhook 与遥测。`--import-modules`/`--extra-python-path` 支持启动时注入自定义工具模块（PyInstaller 二进制同样有效）。`OH_DEFERRED_INIT` 开启 warm-pool 休眠模式（`InitService` 管理 dormant→initializing→ready，未就绪时 `/api/*` 返回 503）。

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

**为什么必须有**：对话上下文会被 Condenser 压缩，纯靠 LLM 记忆管理"第 2 天下午改去了宽窄巷子"必然出错。参照第 3.4 节工具协议，行程必须外部化为结构化文件。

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
3. **长对话上下文丢失**：Condenser 压缩可能丢掉早期偏好细节。对策：所有硬信息（预算/忌口/必去清单）在 intake 阶段就 `create_trip` 落库——**外部化记忆永远优先于上下文记忆**（框架设计哲学，见 3.5 节）。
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
