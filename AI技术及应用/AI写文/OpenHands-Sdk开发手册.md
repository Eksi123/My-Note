# OpenHands SDK 深度解析：一个生产级 AI Coding Agent 的运行框架

## 一、OpenHands SDK 是什么？

OpenHands Software Agent SDK 是由 OpenHands 团队开源的 **AI 编程智能体开发框架**，提供 Python、TypeScript 和 REST API 三种接入方式。它不是某个具体的 AI 产品，而是构建"能干活的 AI Agent"的引擎——[OpenHands CLI](https://github.com/OpenHands/OpenHands-CLI) 和 OpenHands Cloud 的底层都是它。

它能做什么？

- **一次性任务**：给仓库生成 README、修复一个 Bug
- **例行维护**：升级依赖、批量重构
- **复杂工程**：多 Agent 协作的大型重写任务

它的一个关键设计是：**Agent 既可以直接在你的本机运行，也可以运行在隔离沙箱（Docker/Kubernetes）中**，两者使用完全相同的 API——这得益于框架内部"本地/远程"双实现的设计。

在 SWE-bench（软件工程基准测试）上，基于该 SDK 的系统取得了 77.6 分的成绩，属于业界第一梯队。

---

## 二、项目大纲与整体架构

### 2.1 Monorepo 结构

整个仓库是一个 `uv` 管理的 Python 工作区，包含四个可独立发布的包和一个 TypeScript 客户端：

```
software-agent-sdk/
├── openhands-sdk/           # 核心 SDK：Agent、LLM、事件、对话、工具协议
├── openhands-tools/         # 内置工具集：终端、文件编辑器、浏览器、grep/glob...
├── openhands-workspace/     # 工作空间实现（本地/Docker/远程）
├── openhands-agent-server/  # Agent 服务器：REST + WebSocket 服务化运行时
├── clients/typescript/      # 浏览器兼容的 TypeScript 客户端
├── examples/                # 5 大类、50+ 个可运行示例
└── tests/                   # 按域划分的测试（sdk/tools/workspace/agent_server）
```

四个 Python 包共享 `openhands.*` 命名空间，职责边界非常清晰：

| 包 | 职责 | 类比 |
|---|---|---|
| `openhands-sdk` | 定义 Agent 运行时协议：LLM 抽象、事件模型、工具接口、对话状态机 | 操作系统内核 |
| `openhands-tools` | 具体工具实现：Terminal、FileEditor、BrowserUse、TaskTracker | 系统自带应用 |
| `openhands-workspace` | 执行环境的抽象与实现 | 文件系统/沙箱 |
| `openhands-agent-server` | 把以上一切包装成 FastAPI 服务 | 远程桌面服务 |

### 2.2 核心分层架构

SDK 内部（`openhands-sdk/openhands/sdk/`）按功能划分为如下层次：

```
┌─────────────────────────────────────────────────────┐
│                  Conversation（对话编排层）             │
│   LocalConversation / RemoteConversation              │
│   状态机 · 事件存储 · 持久化 · Hooks · 插件 · 可视化      │
├─────────────────────────────────────────────────────┤
│                    Agent（决策层）                     │
│   Agent.step() · 确认模式 · 卡死检测 · 安全分析 · Critic  │
├──────────────────────┬──────────────────────────────┤
│    LLM（模型接入层）    │      Context（上下文层）        │
│  LiteLLM 统一网关      │  AgentContext · 系统提示词      │
│  重试/降级/流式/指标     │  Skills · Condenser 压缩       │
├──────────────────────┴──────────────────────────────┤
│                    Tool（工具层）                      │
│   ToolDefinition · Action → Executor → Observation    │
│   工具注册表 · MCP 协议集成 · 客户端自定义工具             │
├─────────────────────────────────────────────────────┤
│                  Workspace（执行环境层）                │
│   LocalWorkspace · RemoteWorkspace · Docker 沙箱       │
└─────────────────────────────────────────────────────┘
```

贯穿所有层的是 **Event（事件系统）**——它是整个框架的"总线"。

### 2.3 事件溯源（Event Sourcing）架构

这是理解 OpenHands SDK 最关键的一点：**框架中发生的一切都是事件**。

用户说话是 `MessageEvent`，Agent 思考并决定调用工具是 `ActionEvent`，工具执行完返回结果是 `ObservationEvent`，系统提示词是 `SystemPromptEvent`，甚至连 Token 消耗、安全风险分析、Hook 执行都有对应事件。

所有事件具有以下特性（见 `openhands/sdk/event/base.py`）：

- **不可变（frozen）**：事件一旦产生只能追加，不能修改
- **可序列化**：全部基于 Pydantic 模型，能落成 JSON
- **树状结构**：通过 `parent_id` 支持对话分叉（fork）
- **双向投影**：`LLMConvertibleEvent` 子类可以通过 `events_to_messages()` 随时重放为 LLM 消息序列

这带来了三个直接好处：

1. **断点续传**：把事件流存盘，重启后重放即可恢复对话（`persistence_dir` 参数）
2. **实时 UI**：客户端订阅事件流（本地 callback 或远程 WebSocket），就能实时渲染 Agent 的每一步
3. **审计与调试**：完整的事件日志就是 Agent 行为的"黑匣子"

---

## 三、底层运行逻辑与运行细节

### 3.1 Agent 主循环：`Conversation.run()` 里到底发生了什么

以本地模式为例，`conversation.run()` 进入 `local_conversation.py` 中的 `_run()`，这是一个带状态机的 `while True` 循环：

```
状态机: IDLE → RUNNING → (WAITING_FOR_CONFIRMATION) → FINISHED / ERROR / STUCK / PAUSED
```

每一轮迭代做的事情：

1. **获取状态锁**，检查是否被暂停（PAUSED）或卡死（STUCK），是则退出
2. **若状态为 FINISHED**：先运行 Stop Hooks（比如"结束前跑一遍语法检查"）。如果 Hook 返回"拒绝停止"，状态翻回 RUNNING，把 Hook 的反馈作为消息注入，Agent 继续干活
3. **卡死检测**：`_check_stuck_or_nudge()` 分析近期事件流，识别 Agent 是否在原地打转（重复调用同一工具、重复报错），必要时注入"nudge"消息提醒它换个思路
4. **执行一步**：调用 `agent.step()`（下一节详述）
5. **预算检查**：超过 max budget 或 `max_iteration_per_run`（默认 500 轮）则报错退出

一个精妙的设计细节：循环在 Agent 报告 FINISHED 后**不立即退出**，而是允许并发的 `send_message()` 把状态翻回 IDLE——这样用户在 Agent 收尾瞬间发来的消息不会被丢弃。

### 3.2 单步决策：`Agent.step()` 的解剖

`openhands/sdk/agent/agent.py` 中的 `_step()` 是一次完整的"思考-行动"：

**① 处理待确认动作**

如果处于确认模式（confirmation mode），上一步产生的高危 `ActionEvent` 正在等待用户批准。用户批准后，这一步直接执行它们，跳过 LLM 采样。

**② 组装 LLM 消息**

```python
_messages_or_condensation = prepare_llm_messages(
    state.view, condenser=self.condenser, llm=self.llm
)
```

从事件流的"视图"（view）增量构建消息列表。框架强制一条不变量：**system 消息必须位于第一条 user 消息之前**（在 `Agent.init_state()` 中用断言保证），否则不同 LLM 传输协议（Chat Completions / Responses API）的序列化会出问题。

**③ 上下文压缩（Condenser）**

当事件视图超过阈值（默认 `max_size=240` 条事件或 Token 上限），`LLMSummarizingCondenser` 会启动：保留最前面 `keep_first` 条事件（系统提示 + 首条用户消息永不压缩）和最近的尾部事件，中间部分交给 LLM 生成摘要，产出一个 `Condensation` 事件替换原始历史。这让 Agent 能处理远超上下文窗口的长任务。

**④ 调用 LLM**

```python
llm_response = self.llm.generate(
    messages=_messages,
    tools=list(self.tools_map.values()),
    add_security_risk_prediction=True,   # 让 LLM 顺带预测每个动作的风险等级
    on_token=stream.token_callback,       # 流式 Token 回调
)
```

LLM 层（`openhands/sdk/llm/llm.py`）底层是 LiteLLM，统一了 OpenAI/Anthropic/Bedrock/本地模型等上百种后端，并内置：

- **tenacity 重试**：对瞬态 HTTP 错误（限流、502、超时）自动指数退避
- **降级策略（FallbackStrategy）**：主模型失败时切换到备用模型
- **异常分类**：把各家厂商五花八门的报错映射为统一的 `LLMContextWindowExceedError`、`LLMAuthenticationError` 等类型，供上层针对性处理（比如上下文溢出 → 触发压缩而非直接崩溃）
- **成本统计**：`llm.metrics.accumulated_cost` 实时累计 Token 花费

**⑤ 分发响应**

LLM 的回复被分类处理：

- **纯文本** → 产生 `MessageEvent`（Agent 在说话）
- **工具调用** → 每个调用产生一个 `ActionEvent`（含 thought、tool_call、security_risk 评估）；同一次响应中的多个并行工具调用通过 `llm_response_id` 关联成一批
- **`finish` 工具调用** → 任务完成信号，状态置为 FINISHED，并截断 finish 之后的多余动作
- **`think` 工具** → 只思考不行动，用于推理模型的思维外化

**⑥ 执行工具**

`_execute_actions()` 把每个 `ActionEvent` 交给对应工具的 Executor，在 Workspace 中真正执行（跑命令、改文件），产出 `ObservationEvent` 追加进事件流。下一轮 `step()` 时，LLM 就能"看到"执行结果。

### 3.3 工具系统：Action → Executor → Observation 三元组

工具是强类型的 Pydantic 模型三元组：

```python
class GrepAction(Action):           # 输入：LLM 填的参数（带 JSON Schema）
    pattern: str
    path: str = "."

class GrepObservation(Observation): # 输出：执行结果，可投影回 LLM 消息
    matches: list[str]
    count: int

class GrepExecutor(ToolExecutor):   # 执行逻辑
    def __call__(self, action, conversation=None): ...
```

工具通过全局注册表（`register_tool` / `resolve_tool`）管理，`Tool(name=...)` 只是一个轻量引用，实例化延迟到对话创建时——这样 Executor 可以拿到当时的 Workspace 工作目录。

除内置工具外，框架还原生支持 **MCP（Model Context Protocol）**：通过 `mcp_config` 挂接任何 MCP 服务器，其工具会被自动包装成 `MCPToolDefinition` 融入同一套执行体系。

### 3.4 本地 vs 远程：一个工厂，两种运行时

`Conversation` 是一个工厂类（`openhands/sdk/conversation/conversation.py`），根据传入的 workspace 类型自动选择实现：

```python
Conversation(agent=agent, workspace="./mydir")     # → LocalConversation（进程内运行）
Conversation(agent=agent, workspace=RemoteWorkspace(host="http://..."))  # → RemoteConversation
```

- **LocalConversation**：Agent 循环跑在你的 Python 进程里，工具直接操作本地文件系统
- **RemoteConversation**：Agent 循环跑在远端 **Agent Server** 里，客户端通过 REST 创建对话、通过 **WebSocket** 实时接收事件流快照。用户代码一行不改，就能把执行环境从本机切到 Docker 沙箱或云端

Agent Server（`openhands-agent-server/`）是一个 FastAPI + uvicorn 应用，把 SDK 的能力服务化：对话 CRUD、事件订阅、设置/密钥管理、Git 操作、Bash 会话、MCP OAuth、Docker 沙箱运行时、VSCode 集成等 30+ 个路由模块。它的 OpenAPI 契约还驱动着 `clients/typescript` 里的浏览器端客户端，进而支撑上游的 Agent Canvas Web UI。

### 3.5 扩展机制一览

| 机制 | 作用 | 注入点 |
|---|---|---|
| **Callbacks** | 实时监听事件流（做 UI、日志、审计） | `Conversation(callbacks=[...])` |
| **Hooks** | 在关键节点执行外部脚本（PreToolUse 拦截危险命令、Stop 强制质检） | `HookConfig` |
| **Plugins** | 打包分发技能 + MCP 配置 + Hooks + 子 Agent | `plugins=[PluginSource(...)]` |
| **Skills** | Markdown 编写的领域知识/操作指南，按需注入系统提示词 | `AgentContext(skills=...)` |
| **Subagents** | 把子任务委派给独立 Agent | `delegate` 工具 |
| **Condenser** | 自定义上下文压缩策略 | `Agent(condenser=...)` |
| **Security Analyzer** | 对每个动作做风险评级，联动确认模式 | `ConversationSettings` |

---

## 四、实战：用 OpenHands SDK 开发一个 AI Agent 应用

### 4.1 环境准备

```bash
git clone https://github.com/OpenHands/software-agent-sdk.git
cd software-agent-sdk
make build          # uv sync --dev + 安装 pre-commit
```

需要 Python ≥ 3.12 和 uv ≥ 0.8.13。设置模型凭证：

```powershell
$env:LLM_API_KEY = "sk-..."
$env:LLM_MODEL   = "gpt-5.5"        # 可选，默认 gpt-5.5
$env:LLM_BASE_URL = "https://..."   # 可选，兼容任何 OpenAI 风格端点
```

### 4.2 第一步：Hello World（20 行代码的 Agent）

```python
import os
from openhands.sdk import LLM, Agent, Conversation, Tool
from openhands.tools.terminal import TerminalTool
from openhands.tools.file_editor import FileEditorTool
from openhands.tools.task_tracker import TaskTrackerTool

# 1. 配置 LLM
llm = LLM(model=os.getenv("LLM_MODEL", "gpt-5.5"),
          api_key=os.getenv("LLM_API_KEY"))

# 2. 组装 Agent：LLM + 工具集
agent = Agent(
    llm=llm,
    tools=[
        Tool(name=TerminalTool.name),      # 执行 shell 命令
        Tool(name=FileEditorTool.name),    # 读写文件
        Tool(name=TaskTrackerTool.name),   # 任务规划清单
    ],
)

# 3. 创建对话（本地模式，工作目录 = 当前目录）
conversation = Conversation(agent=agent, workspace=os.getcwd())

# 4. 下达任务并运行
conversation.send_message("分析当前项目，把 3 个关键事实写入 FACTS.txt")
conversation.run()
print("All done!")
```

运行后你会在终端看到 Agent 实时打印的思考、工具调用和执行结果（内置的 `DefaultConversationVisualizer` 用 Rich 渲染），最后工作目录里出现 `FACTS.txt`。

**背后发生的事**：`run()` 启动循环 → LLM 决定调用 terminal 查看项目结构（`ActionEvent`）→ 命令执行（`ObservationEvent`）→ LLM 读结果、调用 file_editor 写文件 → 再调用 `finish` → 状态 FINISHED。

### 4.3 进阶一：监听事件流，构建你自己的 UI

```python
from openhands.sdk import Event, LLMConvertibleEvent

def my_callback(event: Event):
    if isinstance(event, LLMConvertibleEvent):
        print("[事件]", event.to_llm_message())

conversation = Conversation(agent=agent, workspace=".", callbacks=[my_callback])
```

任何前端（Web、TUI、Slack Bot）都可以通过订阅事件流来呈现 Agent 的工作过程。

### 4.4 进阶二：给 Agent 添加自定义工具

三步走（完整示例见 `examples/01_standalone_sdk/02_custom_tools.py`）：

```python
from openhands.sdk import Action, Observation, TextContent
from openhands.sdk.tool import ToolDefinition, ToolExecutor, register_tool
from pydantic import Field

# ① 定义输入/输出模型
class WeatherAction(Action):
    city: str = Field(description="城市名")

class WeatherObservation(Observation):
    temperature: float
    @property
    def to_llm_content(self):
        return [TextContent(text=f"{self.temperature}°C")]

# ② 实现执行器
class WeatherExecutor(ToolExecutor[WeatherAction, WeatherObservation]):
    def __call__(self, action, conversation=None):
        return WeatherObservation(temperature=fetch_weather(action.city))

# ③ 定义并注册工具
class WeatherTool(ToolDefinition[WeatherAction, WeatherObservation]):
    description = "查询指定城市的实时天气"
    action_type = WeatherAction
    observation_type = WeatherObservation

    @classmethod
    def create(cls, conv_state, **params):
        return [cls(executor=WeatherExecutor())]

register_tool(WeatherTool.name, WeatherTool)

agent = Agent(llm=llm, tools=[Tool(name=WeatherTool.name)])
```

工具的 `description` 和字段的 `Field(description=...)` 会直接进入 LLM 的函数调用 Schema——**写好描述就是写好提示词**。

### 4.5 进阶三：持久化与断点续传

```python
import uuid

conversation = Conversation(
    agent=agent,
    workspace=".",
    persistence_dir="./.conversations",   # 事件流落盘
    conversation_id=my_id,                # 复用同一 ID 即可恢复
)
```

进程重启后用相同的 `persistence_dir` 和 `conversation_id` 创建对话，历史事件自动加载，Agent 从中断处继续（见 `examples/01_standalone_sdk/10_persistence.py`）。

### 4.6 进阶四：接入 MCP 生态

```python
from openhands.sdk.mcp import MCPServer

agent = Agent(
    llm=llm,
    tools=[Tool(name=TerminalTool.name)],
    mcp_config={
        "fetch": MCPServer(command="uvx",
                           args=["mcp-server-fetch"]),
    },
)
```

一行配置，Agent 就获得了整个 MCP 生态的工具（网页抓取、数据库、Jira……）。

### 4.7 进阶五：服务化部署（Agent Server 模式）

当你需要把 Agent 做成后台服务（多用户、Web 前端、沙箱隔离）时：

```powershell
# 启动服务器
uv run agent-server --host 127.0.0.1 --port 8000
# API 文档: http://127.0.0.1:8000/docs
```

客户端代码几乎不变，只是把 workspace 换成远程的：

```python
from openhands.sdk import Workspace

workspace = Workspace(host="http://127.0.0.1:8000", working_dir="/tmp/demo")
conversation = Conversation(agent=agent, workspace=workspace)
# 此时自动创建 RemoteConversation，Agent 循环运行在服务器端，
# 事件通过 WebSocket 实时推回客户端
```

想要更强的隔离？把 `host` 指向一个 Docker 沙箱容器即可（示例 `examples/02_remote_agent_server/02_convo_with_docker_sandboxed_server.py`），SDK API 完全一致。

### 4.8 学习路径建议

`examples/` 目录就是一条精心编排的进阶路线：

1. `01_standalone_sdk/`（26 个示例）：从 Hello World 到自定义工具、确认模式、MCP、持久化、异步、LLM 路由、上下文压缩、浏览器操作、子 Agent 委派
2. `02_remote_agent_server/`（17 个示例）：本地/Docker/云端沙箱服务器、WebSocket 事件流、设置与密钥 API、对话分叉、延迟初始化
3. `03_github_workflows/`：CI/CD 中跑 Agent
4. `05_skills_and_plugins/`：技能系统与插件市场

---

## 五、总结

OpenHands SDK 的精髓可以浓缩为三句话：

1. **事件溯源是骨架**——一切行为皆事件，事件不可变、可序列化、可重放，于是持久化、恢复、实时 UI、审计全部免费获得；
2. **ReAct 循环是心脏**——`Conversation.run()` 驱动状态机，`Agent.step()` 完成"组装上下文 → LLM 决策 → 工具执行 → 观察反馈"的单次心跳，Condenser 保证心脏在超长任务中不会"脑容量溢出"；
3. **本地/远程同构是翅膀**——同一个 `Conversation` 工厂，workspace 一换，Agent 就从你的笔记本飞进 Docker 沙箱或云端服务器，代码零改动。

如果你正在寻找一个不只停留在"调用 ChatGPT API"层面、而是真正为**长时程、有状态、可审计的软件工程任务**设计的 Agent 框架，OpenHands SDK 值得从 `examples/01_standalone_sdk/01_hello_world.py` 开始跑起来。

---

*参考：仓库 [README.md](./README.md)、[DEVELOPMENT.md](./DEVELOPMENT.md)、[官方文档](https://docs.openhands.dev/sdk)、[技术报告 arXiv:2511.03690](https://arxiv.org/abs/2511.03690)*
