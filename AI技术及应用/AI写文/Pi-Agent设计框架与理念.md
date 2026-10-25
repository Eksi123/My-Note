# 🧠 Pi-Agent（pi-py）— 设计框架与底层实现原理

> **pi-py** 是 [Pi](https://pi.dev)（作者 Mario Zechner，现属 [Earendil Works](https://github.com/earendil-works)）的 **Python SDK 复刻**——一套 AI Agent 工具集：统一 LLM API、Agent 运行时、编码 Agent 工具集。
> 核心理念：**极简内核 + 一切皆可编程组装**。pi-py 以**纯库（SDK）形式**提供，不含 CLI/TUI——交互界面由使用者基于 SDK 自行构建。
>
> 📦 本仓库：[github.com/encyc/pi-py](https://github.com/encyc/pi-py) ｜ 上游：[github.com/earendil-works/pi](https://github.com/earendil-works/pi)
> 🔖 当前对齐上游版本：**v1.3.0**（见 [`UPSTREAM_VERSION`](./UPSTREAM_VERSION)）
>
> ✍️ 本文所有代码均来自本仓库真实 Python 源码（标注了文件路径），过于复杂处以伪代码呈现并注明。

---

## 📑 目录

- [一、设计哲学](#一设计哲学-)
- [二、项目大纲：八大模块与运行时关系](#二项目大纲八大模块与运行时关系-)
- [三、pi-ai — 统一 LLM API](#三pi-ai--统一-llm-api-)
- [四、pi-agent-core — Agent 循环引擎](#四pi-agent-core--agent-循环引擎-)
- [五、pi-coding-agent — 编码 Agent SDK](#五pi-coding-agent--编码-agent-sdk-)
- [六、pi-chord — 上下文微内核](#六pi-chord--上下文微内核-)
- [七、pi-durable — 持久化执行运行时](#七pi-durable--持久化执行运行时-)
- [八、pi-mcp — MCP 协议客户端](#八pi-mcp--mcp-协议客户端-)
- [九、pi-codemode — JavaScript 沙箱](#九pi-codemode--javascript-沙箱-)
- [十、关键数据流：一次 prompt 的完整旅程](#十关键数据流一次-prompt-的完整旅程-)
- [十一、技术选型与工程约定](#十一技术选型与工程约定-)
- [十二、实战开发计划：基于 pi-py 的小说创作 Agent Web 应用](#十二实战开发计划基于-pi-py-的小说创作-agent-web-应用-)

---

## 一、设计哲学 🎯

Pi 的设计遵循一套**激进极简主义**原则，pi-py 完整继承了这套哲学：

```
┌─────────────────────────────────────────────────────────────────┐
│                    🧩  Pi / pi-py 设计哲学                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   ✅ 极简内核            ❌ 不内置复杂功能                        │
│   ─────────────          ──────────────────                     │
│   • 少量基础工具          • ❌ 不内置 Sub-agents                  │
│   • 事件驱动             • ❌ 不内置 Plan mode                   │
│   • 一切皆可编程扩展       • ❌ 不内置权限弹窗                     │
│   • 类型安全(Pydantic)    • ❌ 不内置 TUI/CLI（pi-py 是纯 SDK）   │
│   • 会话可分支            • ❌ 错误编码为消息，不抛异常            │
│                                                                 │
│   💡 "用代码组装你想要的一切，而不是 fork 修改内核"                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 🔑 核心原则

|          原则          | 说明                                                                                              | 在 pi-py 中的体现                                                   |
| :---------------------: | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
|  🪶 **极简内核**  | Agent 循环只做「消息 → LLM → 工具 → 结果 → 循环」这一件事                                     | `pi_agent_core.agent_loop` 仅 ~800 行                             |
| 🔌 **协议化扩展** | 工具是 Protocol、存储是 Protocol、传输是 Protocol，一切可替换                                     | `AgentTool` / `SessionStorage` / `Storage` / `McpTransport` |
| 📨 **错误即消息** | LLM 失败、工具失败都编码成消息（`stop_reason="error"` / `is_error=True`），循环永不因异常中断 | `agent_loop.py` 模块 docstring 明确此契约                         |
|  🌊 **流式优先**  | 从 provider 到 Agent 全链路事件流，UI 可实时渲染每个 token                                        | `EventStream[TEvent, TResult]` 双层泛型事件流                     |
|  🌳 **会话即树**  | 会话不是线性列表，而是可分支、可回溯、可压缩的树                                                  | `Session` + `SessionEntry.parent_id`                            |
|  🔁 **双层循环**  | 内层处理工具调用与 steering，外层处理 follow-up，天然支持"边跑边指挥"                             | `_run_loop` 的 while-in-while 结构                                |
| 💾 **持久化执行** | 长任务可崩溃恢复：状态进 SQLite，调度器可重放                                                     | `pi_durable` 的 TaskScheduler + Session 内核                      |
|  📦 **锁步发版**  | 所有包版本号 == 镜像的上游版本，一条 CI 测试守住                                                  | `tests/test_version_lockstep.py`                                  |

### 🐍 pi-py 相对上游的取舍

上游 Pi 是 TypeScript 写的终端编程 Agent（含 TUI/CLI）；pi-py 是它的 **Python SDK 复刻**：

- **只做库，不做 CLI/TUI**：上游的交互式终端（Ink TUI）硬翻译成 Python 无价值，交互体验由用户基于 SDK 自建（如 FastAPI + Web、textual 等）。
- **技术栈映射**：typebox → Pydantic v2；Promise/ReadableStream → asyncio/AsyncGenerator；`AbortSignal` → `asyncio.Event`；node:sqlite → stdlib `sqlite3`；npm workspaces → uv workspace。
- **同步纪律**：每 2 周扫描上游各包 `CHANGELOG.md`，破坏性变更提前处理（详见 [`SYNC.md`](./SYNC.md)）；每个有意偏离都记录在各包 `PORTING.md`。

---

## 二、项目大纲：八大模块与运行时关系 🗺️

### 📦 模块总览

pi-py 采用 **uv workspace Monorepo** 结构，`packages/` 下八个独立发布的包：

| 包                                               | PyPI 发行名              | 导入名                | 定位          | 一句话职责                                                        |
| ------------------------------------------------ | ------------------------ | --------------------- | ------------- | ----------------------------------------------------------------- |
| [pi-ai](./packages/pi-ai)                         | `pi-py-ai`             | `pi_ai`             | 🤖 叶子层     | 统一 LLM API：多 provider 适配、流式调用、模型注册、重试          |
| [pi-agent-core](./packages/pi-agent-core)         | `pi-py-agent-core`     | `pi_agent_core`     | 🧠 运行时     | Agent 双层循环引擎 + 有状态 Agent + 会话/技能/压缩                |
| [pi-coding-agent](./packages/pi-coding-agent)     | `pi-py-coding-agent`   | `pi_coding_agent`   | 🛠️ 应用层   | 编码 Agent SDK：7 个内置工具 + 扩展面（tool_search/mcp/codemode） |
| [pi-chord](./packages/pi-chord)                   | `pi-py-chord`          | `pi_chord`          | 🧬 叶子层     | 上下文微内核：调用作用域 Context、JSON delta 追踪、复制状态       |
| [pi-durable](./packages/pi-durable)               | `pi-py-durable`        | `pi_durable`        | 💾 重型运行时 | 持久化执行环境 + 会话/条目/任务运行时（可崩溃恢复）               |
| [pi-mcp](./packages/pi-mcp)                       | `pi-py-mcp`            | `pi_mcp`            | 🔌 叶子层     | MCP（Model Context Protocol）客户端：stdio/HTTP/SSE + OAuth       |
| [pi-codemode](./packages/pi-codemode)             | `pi-py-codemode`       | `pi_codemode`       | 📜 叶子层     | JS 沙箱（wasmtime + quickjs.wasm）：让模型写脚本编排工具          |
| [pi-storage-sqlite](./packages/pi-storage-sqlite) | `pi-py-storage-sqlite` | `pi_storage_sqlite` | 🗄️ 已废弃   | 转发壳，指向 `pi_durable.storage.sqlite`                        |

### 🔗 包依赖图（依据各包 pyproject.toml 实测）

```
                ┌────────────────────────┐
                │    pi-coding-agent     │  ← 编码 Agent SDK（应用层入口）
                │  7 工具 + 扩展三件套     │
                └───┬──────────┬─────┬───┘
        运行时依赖   │          │     │  扩展代码引用（协同安装）
                    ▼          │     ▼
        ┌───────────────┐      │   ┌──────────┐  ┌─────────────┐
        │ pi-agent-core │      │   │  pi-mcp  │  │ pi-codemode │
        │  循环引擎+会话  │      │   │ MCP客户端 │  │  JS 沙箱     │
        └───────┬───────┘      │   └──────────┘  └─────────────┘
                │              │   (仅依赖 httpx)  (仅依赖 wasmtime)
                ▼              │
        ┌───────────────┐      │        ┌──────────────────┐
        │    pi-ai      │◄─────┴────────│    pi-durable    │
        │ 统一 LLM API   │◄──────────────│ 持久化执行运行时    │
        └───────────────┘               └────────┬─────────┘
          (依赖 openai /                          │
           anthropic SDK)                         ▼
                                        ┌──────────────────┐
                                        │     pi-chord     │
                                        │  上下文微内核      │
                                        └──────────────────┘
                                          (零依赖，纯 stdlib)
```

要点：

- **`pi-ai` 与 `pi-chord` 是两块基石**：前者被所有"要调 LLM"的包依赖；后者被 `pi-durable` 依赖（零第三方依赖）。
- **`pi-mcp` 与 `pi-codemode` 是完全独立的叶子**：不依赖 pi 家族任何包，可单独使用。
- **两条 Agent 运行时路线并存**：`pi-agent-core`（轻量、内存态）与 `pi-durable.harness`（重型、持久化）。`pi-coding-agent` 目前构建在前者之上。

### 🚀 Agent 运行时：各模块如何协作

pi-py 提供**两条运行时路线**，对应两种使用场景：

```
路线 A：轻量运行时（内存态，适合嵌入应用 / 短任务）
════════════════════════════════════════════════

  你的应用代码（Web 后端 / 脚本 / Notebook）
      │  CodingAgent(model=..., api_key=..., cwd=...)
      ▼
  pi-coding-agent ──── 组装 ────┐
      │  内置 7 工具              │ 扩展三件套（可选装）
      │  (read/bash/edit/        │ • tool_search → BM25 工具检索
      │   write/grep/find/ls)    │ • mcp     → 外接 MCP server 工具
      ▼                          │ • codemode→ JS 脚本编排工具
  pi-agent-core                  │      │           │
      │  Agent(双层循环)          │      ▼           ▼
      │  + sessions(树/压缩/技能) │   pi-mcp     pi-codemode
      ▼                          │
  pi-ai                          │
      │  stream(model, ctx)      │
      ▼                          │
  OpenAI / Anthropic / DeepSeek …（任意兼容端点）


路线 B：持久化运行时（可崩溃恢复，适合长任务 / 后台生成）
════════════════════════════════════════════════

  宿主程序（Harness）
      │
      ▼
  pi-durable.harness ─── TaskScheduler（持久任务调度器）
      │                     │  任务定义：generation / tool / compaction
      │                     ▼
      │                 pi-ai（LLM 流式调用 + retry + overflow 检测）
      ▼
  pi-durable.session ─── Session 内核（失败即终局 / 单写线 / 事务提交）
      │
      ▼
  pi-durable.storage ─── MemoryStorage / SqliteStorage（同一 Storage 契约）
      ▲
      │
  pi-chord（Context 取消传播 / delta 追踪 / 复制状态）
```

**一次典型交互中各模块的分工**（路线 A）：

| 步骤             | 模块                            | 做什么                                                |
| ---------------- | ------------------------------- | ----------------------------------------------------- |
| 1️⃣ 用户输入   | `pi_coding_agent.CodingAgent` | `prompt("...")` 入口，组装 system prompt + 工具集   |
| 2️⃣ 循环调度   | `pi_agent_core.Agent`         | 快照上下文 → 启动双层循环 → 归约事件到状态          |
| 3️⃣ LLM 调用   | `pi_ai.stream_simple`         | 按 `model.api` 分发到 provider，流式产出 12 种事件  |
| 4️⃣ 工具执行   | `pi_coding_agent.tools`       | 并行/串行执行工具，结果编码为 `ToolResultMessage`   |
| 5️⃣ 事件广播   | `pi_agent_core` 事件系统      | agent/turn/message/tool 四层事件 → 订阅者（你的 UI） |
| 6️⃣ 持久化     | `pi_agent_core.sessions`      | 消息追加进会话树（JSONL），叶节点指针更新             |
| 7️⃣ 上下文管理 | `sessions.compaction`         | 超阈值时调 LLM 生成摘要，压缩旧消息                   |

### 📁 仓库顶层结构

```
pi-py/
├── packages/            ← 八个包（各自的 src/ + tests/ + PORTING.md）
├── docs/superpowers/    ← 上游版本适配的设计文档
├── recon/               ← 上游侦察报告（同步决策依据）
├── scripts/             ← upstream_scan.py（上游变更扫描器）
├── tests/               ← 仓库级测试（版本锁步守卫）
├── UPSTREAM_VERSION     ← 当前对齐的上游版本（1.3.0）
├── SYNC.md              ← 同步策略
└── pyproject.toml       ← uv workspace 根 + 共享质量工具配置
```

---

## 三、pi-ai — 统一 LLM API 🤖

### 🎯 它解决什么问题

每家 LLM 厂商的 API 都长得不一样：OpenAI 用 `chat/completions`，Anthropic 用 `messages`，流式事件格式、思考块、工具调用协议、计费口径各不相同。**pi-ai 把它们全部收敛成一套类型 + 一个函数**：

```python
from pi_ai import stream, Context, UserMessage, Model, StreamOptions

event_stream = stream(model, Context(messages=[UserMessage(content="你好")]), options)
```

无论背后是哪家 provider，你拿到的都是同一种 `EventStream`，事件类型、消息形状、usage 口径完全一致。

### 📨 消息类型系统（Pydantic v2）

pi-ai 的地基是一套 **discriminated union 消息类型**（`pi_ai/types.py`）。内容块按 `type` 字段判别，消息按 `role` 字段判别：

```python
# pi_ai/types.py — 内容块（节选）
class TextContent(BaseModel):
    type: Literal["text"] = "text"
    text: str

class ThinkingContent(BaseModel):          # 思考/推理块
    type: Literal["thinking"] = "thinking"
    thinking: str
    thinking_signature: str | None = None  # provider 私有不透明签名（回放需要）

class ImageContent(BaseModel):
    type: Literal["image"] = "image"
    data: str                              # base64
    mime_type: str = Field(alias="mimeType")

class ToolCall(BaseModel):                 # 工具调用块
    type: Literal["toolCall"] = "toolCall"
    id: str
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    arguments_error: str | None = None     # 模型给的参数不是合法 JSON 时的说明

# 消息（按 role 判别）
class UserMessage(BaseModel):
    role: Literal["user"] = "user"
    content: str | list[UserContentBlock]

class AssistantMessage(BaseModel):
    role: Literal["assistant"] = "assistant"
    content: list[AssistantContentBlock]   # text / thinking / toolCall 混排
    provider: ProviderId = ""
    model: str = ""
    usage: Usage = Field(default_factory=Usage)
    stop_reason: StopReason = "pending"    # stop/length/toolUse/error/aborted
    error_message: str | None = None

class ToolResultMessage(BaseModel):
    role: Literal["toolResult"] = "toolResult"
    tool_call_id: str = Field(alias="toolCallId")
    tool_name: str = Field(alias="toolName")
    content: list[ToolResultContentBlock]
    is_error: bool = False
```

**设计要点**：

- **`stop_reason` 是控制流的核心**：`toolUse` → 该执行工具了；`length` → 输出被截断（工具参数不可信）；`error`/`aborted` → 硬退出。整个 Agent 循环靠它驱动，而不是靠异常。
- **`Usage` 带完整计费口径**：`input + cache_read + cache_write + output == total_tokens`，`reasoning` 是 `output` 的子集；费用拆成 `input/output/cache_read/cache_write` 四项（美元）。
- **别名兼容**：所有 camelCase 上游字段都有 `alias`，序列化到 JSON 时与上游 wire format 逐字一致（会话文件可跨端读取）。

### 🧭 Model 与双注册表

```python
# pi_ai/models.py — 模型注册表 + API provider 注册表
_model_registry: dict[str, dict[str, Model]] = {}   # provider -> id -> Model
_api_registry: dict[str, ProviderStreams] = {}      # api 名 -> 实现

def register_model(model: Model) -> Model: ...
def get_model(provider: str, id: str) -> Model | None: ...
def register_api_provider(api: str, impl: ProviderStreams) -> None: ...
def get_api_provider(api: str) -> ProviderStreams: ...   # 找不到抛 KeyError
```

`Model` 是一个 Pydantic 描述对象（`pi_ai/types.py:673`）：`id` / `api` / `provider` / `base_url` / `context_window` / `max_tokens` / `reasoning` / `cost` / `compat` 等。**模型数据与协议实现分离**：

- `model.api`（如 `"openai-completions"` / `"anthropic-messages"`）决定走哪个 **provider 实现**；
- 任何 OpenAI 兼容端点（DeepSeek、Moonshot、vLLM…）只需构造一个 `Model(api="openai-completions", base_url=...)` 就能用，无需注册新 provider。

内置注册在 `register_builtins()`（import `pi_ai` 时自动执行）：openai-completions、anthropic-messages 两个真实 provider + faux（测试 mock）。

### 🌊 EventStream：流式事件的心跳

所有 LLM 调用返回同一个容器——`EventStream[TEvent, TResult]`（`pi_ai/event_stream.py`）。它是基于 `asyncio.Queue` 的生产者/消费者缓冲：

```python
class EventStream(Generic[TEvent, TResult], AsyncIterator[TEvent]):
    def push(self, event: TEvent) -> None: ...   # 生产者：推事件
    def end(self, result: TResult) -> None: ...  # 成功结束（附最终结果）
    def error(self, error: BaseException) -> None: ...
    async def result(self) -> TResult: ...       # 消费者：等最终结果

    async def __anext__(self) -> TEvent:
        item = await self._queue.get()
        if item is _SENTINEL:                    # 哨兵标记流结束
            raise StopAsyncIteration
        return item
```

**关键契约**（与上游一致）：

1. `stream()` **同步返回** EventStream，内部用 asyncio task 驱动事件推送——调用方可以立刻 `async for` 消费，也可以只 `await es.result()` 当非流式用（`complete()` 就是这么实现的）。
2. **失败不抛异常**，编码为 `error` 事件（`stop_reason="error"` + `error_message`）。
3. 一次 assistant 响应的事件序列严格为：`start` → 若干 `text_* / thinking_* / toolcall_*` → `done` 或 `error`。每个中间事件都携带 `partial: AssistantMessage`（累积到当前的部分消息），UI 拿到即可整体重渲染。

12 种流式事件（`pi_ai/events.py`）：

```
start ─┬─ text_start → text_delta ×N → text_end          （文本块）
       ├─ thinking_start → thinking_delta ×N → thinking_end（思考块）
       ├─ toolcall_start → toolcall_delta ×N → toolcall_end（工具调用）
       └─ done（reason: stop/length/toolUse）│ error（reason: aborted/error）
```

### 🔀 Transcript 归一化

v1.3.0 上游把 provider 的入参从裸 `Context` 改为归一化的 `TranscriptContext`：**system prompt 与工具声明折进 transcript 首条 `SystemMessage`**（`pi_ai/transcript.py`）。这样"会话中途改提示词/加工具"变成往 transcript 里追加一条 system message 即可，历史可回放。

```python
# pi_ai/stream.py — 公开入口只做两件事：归一化 + 按 api 分发
def stream(model, context, options=None):
    impl = get_api_provider(model.api)
    return impl.stream(model, normalize_context_for_request(context), options)
```

调用方无感：继续构造 `Context(system_prompt=..., messages=..., tools=...)` 即可。

### 🛡️ Provider 实现原理（以 OpenAI 为例）

`pi_ai/providers/openai_provider.py`（约 1,000 行）的核心机制：

1. **`AsyncOpenAI` 客户端，`max_retries=0`**——重试是外层关注点（`retry.py`），provider 内不重试。
2. **工具调用增量累加**：按 `delta.index` 与 `delta.id` 双索引，原始参数 JSON 字符串逐段拼接，**每个增量都用容错解析器重新解析**（`json_parse.py`，能容忍不完整 JSON）——所以 UI 能在工具参数还在流式输出时就展示部分参数。
3. **思考字段嗅探**：不同厂商的思考内容字段名不同（`reasoning_content` / `reasoning` / `reasoning_text`），按序取第一个非空者。
4. **finish_reason 映射**：`stop→stop`、`length→length`、`tool_calls→toolUse`；对不发 finish_reason 的兼容端点，按内容推断。
5. **usage 在 chunk 级提取**（`stream_options={"include_usage": True}`），费用按模型费率本地计算。

### 🔁 重试与溢出（retry / overflow）

```python
# pi_ai/retry.py — 基于 stop_reason 的重试（纯指数退避，无 jitter）
# 判定顺序：aborted → 不重试；非 error → 成功返回；error → 按文本分类
_NON_RETRYABLE_PATTERNS = ["insufficient_quota", "billing", "quota exceeded", ...]  # 先匹配
_RETRYABLE_PATTERNS = ["overloaded", "rate.?limit", "429", "500", "502", "503", ...]

await retry_assistant_call(produce, RetryPolicy(max_retries=3, base_delay_ms=2000))
```

- **不可重试模式优先**：配额/计费错误常伴随 429 文本，必须先排除，否则会白白重试。
- `overflow.py` 检测**上下文溢出**错误（`is_context_overflow`）——这是触发压缩的信号，而不是重试的信号。
- 退避 sleep 期间被取消 → 标准化为 `stop_reason="aborted"`，与流内取消一致。

### 💰 一次调用的最小示例

```python
import asyncio
from pi_ai import stream, Context, UserMessage, Model, StreamOptions

model = Model(
    id="deepseek-chat", name="DeepSeek Chat", api="openai-completions",
    provider="deepseek", base_url="https://api.deepseek.com/v1", input=["text"],
    context_window=64000, max_tokens=8192,
)

async def main():
    es = stream(model, Context(messages=[UserMessage(content="你好")]),
                StreamOptions(api_key="sk-..."))
    async for event in es:
        if event.type == "text_delta":
            print(event.delta, end="", flush=True)
    msg = await es.result()                       # 最终 AssistantMessage
    print(f"\nusage: {msg.usage.input} in / {msg.usage.output} out")

asyncio.run(main())
```

---

## 四、pi-agent-core — Agent 循环引擎 🧠

这是整个框架的**心脏**。它把 pi-ai 的"一次 LLM 调用"升级成"一个能自主使用工具、边跑边接受指挥、可持久化的 Agent"。

### 🧱 三个核心抽象

```
┌──────────────────────────────────────────────────────────────┐
│  AgentTool（协议）   工具契约：name/description/parameters/execute │
│  AgentContext        一次调用的上下文快照：system_prompt+messages+tools│
│  AgentLoopConfig     循环配置：model + 一堆钩子（hook）             │
└──────────────────────────────────────────────────────────────┘
        │
        ├── agent_loop()        无状态：给一批 prompt，跑完返回消息
        └── Agent               有状态：维护 transcript + 队列 + 生命周期
```

#### AgentTool：工具就是一个协议

工具不需要继承任何基类，只要"长得像"工具即可（`pi_agent_core/types.py` 的 `Protocol`）：

```python
class AgentTool(Protocol):
    name: str
    description: str
    parameters: dict[str, Any]              # 给模型看的 JSON Schema
    label: str
    execution_mode: ToolExecutionMode | None  # "sequential" / "parallel" / None

    def execute(
        self, tool_call_id: str, params: dict,
        cancel_event: asyncio.Event | None = None,
        on_update: AgentToolUpdateCallback | None = None,
    ) -> Awaitable[AgentToolResult]: ...
```

工具返回值 `AgentToolResult` 有几个精心设计的字段：

| 字段                   | 给谁看     | 说明                                                                                   |
| ---------------------- | ---------- | -------------------------------------------------------------------------------------- |
| `content`            | 模型       | 返回给 LLM 的文本/图像块                                                               |
| `details`            | 程序/UI    | 结构化详情，**不发给模型**                                                       |
| `structured_content` | 程序调用方 | 与 `output_schema` 匹配的机器可读结果（如 codemode 脚本），**不进 transcript** |
| `is_error`           | 模型+程序  | 不抛异常地报告失败                                                                     |
| `terminate`          | 循环       | 提示本批次后应停止                                                                     |

> 💡 **失败语义**：工具可以抛异常（循环捕获转成 error result），也可以返回 `is_error=True`。后者的好处是 `details` / `structured_content` 仍能传给程序调用方。

### 🔄 双层循环：Agent 的心跳

Agent 循环的核心是 `_run_loop`（`agent_loop.py:162`）——一个 **while 套 while** 的结构。这是 pi 最精妙的设计，务必理解：

```
外层循环（while True）：Agent"本该停止"时，检查 follow-up 队列
│
└── 内层循环（while has_more_tool_calls or pending_messages）
    │   处理工具调用 + steering 消息
    │
    ├── 1. prepare_next_turn 钩子（可换 context/model/thinking level）
    ├── 2. 注入 steering 消息（工作中插入的用户指令）
    ├── 3. prepare_request 钩子（请求前最后调整）
    ├── 4. _stream_assistant_response → 调 LLM，流式产出 assistant 消息
    ├── 5. 若 stop_reason 是 error/aborted → 硬退出
    ├── 6. 抽取 tool_calls → _execute_tool_calls → 结果追加进上下文
    ├── 7. finish_turn 钩子 → 决策 "end" / "continue" / None
    └── 8. 拉取 steering 消息，决定是否再来一轮
│
└── 内层退出后：拉取 follow-up 队列
    ├── 有 → 作为新的 pending_messages，continue 外层（复活）
    └── 无 → break，发 AgentEndEvent
```

**为什么要两层？** 因为要区分两种"用户插话"：

- **steering（转向）**：Agent 正在干活时，你想立刻纠正方向。它在**内层**每轮工具执行后被拉取，下一个 assistant 响应前注入。
- **follow-up（跟进）**：Agent 干完活了，你想追加一个新任务。它在**外层**（Agent 本该停止时）被拉取，让循环"复活"再跑一轮。

```python
# agent_loop.py（内层核心，简化伪代码）
while has_more_tool_calls or pending_messages:
    if pending_messages:                       # 注入 steering
        for message in pending_messages:
            current_context.messages.append(message)
            new_messages.append(message)
        pending_messages = []

    message = await _stream_assistant_response(...)   # 调 LLM
    new_messages.append(message)

    if message.stop_reason in ("error", "aborted"):    # 硬退出
        await _invoke_finish_turn(...); return

    tool_calls = [c for c in message.content if isinstance(c, AgentToolCall)]
    if tool_calls:
        if message.stop_reason == "length":            # 参数被截断，全部判失败
            tool_results = _fail_tool_calls_from_truncated(tool_calls)
        else:
            batch = await _execute_tool_calls(...)     # 并行/串行执行
            tool_results = batch["messages"]
            has_more_tool_calls = not batch["terminate"]
        current_context.messages.extend(tool_results)  # 结果进上下文

    decision = await _invoke_finish_turn(...)          # finish_turn 钩子
    if decision == "end":
        return
    pending_messages = await _safe_drain(config.get_steering_messages)

# 内层退出 → 外层检查 follow-up
follow_ups = await _safe_drain(config.get_follow_up_messages)
if follow_ups:
    pending_messages = follow_ups
    continue          # 复活外层，再跑一轮
```

### 🔧 工具执行：并行 vs 串行

`_execute_tool_calls` 会检查批次里是否有 `execution_mode == "sequential"` 的工具（如 `edit`/`bash` 会改文件/环境，必须串行）：

```python
# 有 sequential 工具，或全局配置 sequential → 串行
if config.tool_execution == "sequential" or has_sequential:
    return await _execute_sequential(...)
# 否则并行（asyncio.gather，但按原始顺序收集结果）
return await _execute_parallel(...)
```

每个工具调用经过一条**钩子管线**（`_execute_single`）：

```
参数校验 → before_tool_call（可 block/改参数）→ 取消检查 →
tool.execute() → after_tool_call（可改结果）→ ToolExecutionEndEvent
```

`before_tool_call` 返回 `{"block": True, "reason": "..."}` 即可拦截危险操作（如 `rm -rf`）——这是实现"权限确认"的挂载点。

### 🌊 LLM 调用边界

`_stream_assistant_response`（`agent_loop.py:391`）是唯一碰 pi-ai 的地方，它把 pi-ai 的流式事件**桥接**成 agent 事件：

```python
# 简化：pi-ai 事件 → agent 事件
async for event in response:
    if event.type == "start":
        partial_message = event.partial
        context.messages.append(partial_message)          # 占位
        emit(MessageStartEvent(message=partial_message))
    elif event.type in ("text_delta", "toolcall_delta", ...):
        partial_message = event.partial
        context.messages[-1] = partial_message            # 替换占位
        emit(MessageUpdateEvent(message=..., assistant_message_event=event))
    elif event.type in ("done", "error"):
        final_message = await response.result()
        context.messages[-1] = final_message              # 定稿
        emit(MessageEndEvent(message=final_message))
        return final_message
```

**占位-替换模式**：流式期间，部分 assistant 消息先 append 进上下文占位，每个增量再原地替换 `messages[-1]`，最后用完整消息定稿。这样任何时刻读 `context.messages[-1]` 都是当前最新的累积状态。

### 🎛️ 有状态 Agent：队列、生命周期、事件归约

`Agent` 类（`agent.py`）在双层循环之上加了状态管理：

```python
class Agent:
    def subscribe(self, listener) -> Callable:   # 订阅事件，返回退订函数
    async def prompt(self, message): ...          # 发送输入，启动循环（运行中会报错）
    async def continue_(self): ...                # 从已有上下文继续
    def steer(self, message): ...                 # 入 steering 队列
    def follow_up(self, message): ...             # 入 follow-up 队列
    def abort(self): ...                          # 置位 cancel_event
    async def wait_for_idle(self): ...            # 等当前 run 结束
    def reset(self): ...                          # 清空状态（运行中拒绝）
```

两个关键机制：

**① 上下文快照**：每次 prompt/continue 都给循环一个 context 快照（messages/tools 都 copy），循环内部的修改不会污染 Agent 状态，直到事件归约回来。

**② 事件归约**（`_process_events`）：循环发出的事件被串行地"归约"进 `_state`，再广播给订阅者：

```python
async def _process_events(self, event: AgentEvent) -> None:
    if isinstance(event, (MessageStartEvent, MessageUpdateEvent)):
        self._state.streaming_message = event.message      # 正在流式的消息
    elif isinstance(event, MessageEndEvent):
        self._state.streaming_message = None
        self._state.messages.append(event.message)         # 定稿进 transcript
    elif isinstance(event, ToolExecutionStartEvent):
        self._state.pending_tool_calls |= {event.tool_call_id}
    elif isinstance(event, ToolExecutionEndEvent):
        self._state.pending_tool_calls -= {event.tool_call_id}
    # ...
    for listener in self._listeners:                        # 串行广播
        result = listener(event, self.cancel_event)
        if inspect.isawaitable(result):
            await result
```

### 📡 四层事件生命周期

Agent 事件覆盖四个层级（`types.py`），UI 据此渲染：

```
agent_start ──────────────────────────────────────┐  一次 run
  turn_start ────────────────────────────────┐    │  一个回合
    message_start → message_update ×N → message_end│  一条消息（流式）
    tool_execution_start → _update ×N → _end       │  一次工具执行
  turn_end ──────────────────────────────────┘    │
agent_end ────────────────────────────────────────┘
```

### 🌳 会话树：可分支的对话历史

`pi_agent_core.sessions.session` 把对话存成**树**而非列表（`session.py`）。每个条目有 `id` + `parent_id`，从叶节点回溯到根（或到 compaction 点）构成当前上下文：

```python
@dataclass
class SessionEntry:
    id: str
    parent_id: str | None
    timestamp: str
    type: SessionEntryType   # message/compaction/branch_summary/model_change/label/...
    data: Any = None

class Session:
    def append_message(self, message) -> SessionEntry: ...    # 追加（parent=当前叶）
    def append_compaction(self, summary, retained_tail): ...  # 压缩点
    def get_branch(self, from_id=None) -> list[SessionEntry]: # 叶→根回溯
    def build_context(self) -> list[Message]:                 # 分支→消息列表
    def move_to(self, entry_id): ...                          # 切换分支（改叶指针）
    def fork(self, from_id=None) -> Session: ...              # 分叉出新会话
```

**分支的原理**：所有条目都在同一个文件里，靠 `parent_id` 连成树。"当前分支"就是叶节点指针指向的那条路径。`move_to` 只改指针，就能在不同分支间跳转；`fork` 复制一条路径到新会话。

两种存储后端（同一 `SessionStorage` 协议）：

- `InMemorySessionStorage`：纯内存，测试/临时用。
- `JsonlSessionStorage`：JSONL 文件，第 1 行 metadata（含叶指针），之后每行一个条目。

### 🗜️ 上下文压缩（Compaction）

对话太长会超出上下文窗口。`sessions/compaction.py` 负责"把旧消息总结成摘要"：

```python
def should_compact(context_tokens, context_window, settings) -> bool:
    # 超过窗口 80% 触发
    return context_tokens >= int(context_window * 0.8)

def find_cut_point(messages, keep_recent_tokens) -> int:
    # 从末尾向前累加 token，保留最近 keep_recent_tokens
    # 切割点不落在 toolResult（它必须跟在 assistant(toolCall) 之后）
    ...

async def compact(model, messages, settings) -> CompactionResult:
    cut = find_cut_point(messages, settings.keep_recent_tokens)
    to_summarize = messages[:cut]      # 要总结的
    retained = messages[cut:]          # 保留的
    summary = await generate_summary(model, to_summarize)   # 调 LLM 生成摘要
    return CompactionResult(summary=summary, retained_tail=retained, removed_count=cut)
```

压缩后，LLM 实际看到的是：`[system prompt] + [摘要作为一条 user 消息] + [保留的近期消息]`。token 估算用轻量启发式（字符数 / 4），需要精确时可覆盖 `estimate_tokens`。

### 🎯 技能系统（Skills）

`sessions/skills.py` 实现 [agentskills.io](https://agentskills.io) 标准：技能是带 YAML frontmatter 的 Markdown 文件（`SKILL.md`），描述"什么任务该读我"。

```python
@dataclass
class Skill:
    name: str                 # kebab-case
    description: str          # 触发条件描述
    content: str              # 正文（指令）
    file_path: str
    disable_model_invocation: bool = False
```

**两阶段发现算法**（`load_skills_from_dir`）：

1. 目录里若有 `SKILL.md` → 加载它，**不递归**子目录。
2. 否则按字典序扫描：根目录加载 `.md` 文件，子目录递归（只通过各自的 `SKILL.md` 贡献）。

技能被渲染成 `<available_skills>` XML 注入 system prompt（`format_skills_for_prompt`）——模型看到技能清单，任务匹配时**自己去读**对应文件。这是一种"渐进式披露"：不把所有指令塞进上下文，只放目录。

加载位置（先加载的优先，重名报冲突诊断）：用户级 `~/.pi/agent/skills/` → 项目级 `<cwd>/.pi/skills/` → 显式路径。

### 💡 Agent + 工具的最小示例

```python
import asyncio
from pi_ai import Model, TextContent, UserMessage
from pi_agent_core import Agent, AgentOptions, AgentToolResult

class WeatherTool:
    name = "get_weather"
    description = "查询天气"
    label = "Weather"
    parameters = {"type": "object",
                  "properties": {"city": {"type": "string"}},
                  "required": ["city"]}

    async def execute(self, tool_call_id, params, cancel_event=None, on_update=None):
        return AgentToolResult(content=[TextContent(text=f"{params['city']} 晴天 25°C")])

async def main():
    agent = Agent(AgentOptions(
        initial_state={"system_prompt": "你是助手", "model": model,
                       "tools": [WeatherTool()]},
        get_api_key=lambda provider: "sk-...",
    ))
    agent.subscribe(lambda ev, sig: print(ev.type))   # 观察事件流
    await agent.prompt("北京天气怎么样？")

asyncio.run(main())
```

---

## 五、pi-coding-agent — 编码 Agent SDK 🛠️

pi-agent-core 提供"循环引擎"，但它不含任何工具。**pi-coding-agent 把它组装成一个能读写代码的 Agent**：7 个内置工具 + 默认 system prompt + 三个可选扩展。

### 🧰 七个内置工具

```python
# pi_coding_agent/tools.py — 三个工厂
def create_coding_tools(cwd="."):    # 默认集：读 + 写
    return [ReadTool(cwd), BashTool(cwd), EditTool(cwd), WriteTool(cwd)]

def create_read_only_tools(cwd="."): # 只读集：安全浏览
    return [ReadTool(cwd), GrepTool(cwd), FindTool(cwd), LsTool(cwd)]

def create_all_tools(cwd="."):       # 全部 7 个
    return [ReadTool(cwd), BashTool(cwd), EditTool(cwd), WriteTool(cwd),
            GrepTool(cwd), FindTool(cwd), LsTool(cwd)]
```

| 工具      | 职责                | 执行模式             | 关键设计                                                                   |
| --------- | ------------------- | -------------------- | -------------------------------------------------------------------------- |
| `read`  | 读文件（文本/图片） | parallel             | 支持 `offset`/`limit`；超限截断并提示"用 offset=N 继续"；图片转 base64 |
| `bash`  | 执行 shell 命令     | **sequential** | 输出超 2000 行/50KB 截断，全文落临时文件；非零退出码 → `is_error`       |
| `edit`  | 精确文本替换        | **sequential** | `oldText` 必须唯一匹配，否则报错；per-path 文件锁防并发写                |
| `write` | 创建/覆盖文件       | sequential           | —                                                                         |
| `grep`  | 正则搜索文件内容    | parallel             | 单行长度上限，防巨型行撑爆上下文                                           |
| `find`  | 按 glob 查找文件    | parallel             | —                                                                         |
| `ls`    | 列目录              | parallel             | —                                                                         |

**为什么 bash/edit/write 是 `sequential`？** 它们修改外部世界（文件、进程），并行执行会产生竞态（两个 edit 改同一文件）。循环检测到批次里有 sequential 工具，就整批串行执行。

`edit` 的"唯一匹配"约束是防误伤的关键：

```python
# tools.py EditTool.execute（节选）
count = new_content.count(old_text)
if count == 0:
    return AgentToolResult(content=[TextContent(
        text=f"Could not edit file: oldText not found in {params['path']}.")],
        details={"error": "not_found"})
if count > 1:
    return AgentToolResult(content=[TextContent(
        text=f"oldText matches {count} times. It must be unique.")],
        details={"error": "not_unique", "count": count})
new_content = new_content.replace(old_text, new_text, 1)
```

模型必须给出足够长的上下文让匹配唯一，否则工具拒绝执行——这避免了"改错地方"的灾难。

### 🚀 CodingAgent：几行代码跑起来

```python
# pi_coding_agent/sdk.py
class CodingAgent:
    def __init__(self, model, api_key=None, cwd=".",
                 system_prompt=DEFAULT_SYSTEM_PROMPT,
                 tools=None, tool_names=None, thinking_level=None):
        agent_tools = tools or create_coding_tools(cwd)
        self._agent = Agent(AgentOptions(
            initial_state={"system_prompt": system_prompt, "model": model,
                           "tools": agent_tools, "thinking_level": thinking_level},
            get_api_key=(lambda p: api_key) if api_key else None,
            tool_execution="parallel",
        ))

    def subscribe(self, listener):  return self._agent.subscribe(listener)
    async def prompt(self, message): await self._agent.prompt(message)
    def steer(self, message): ...      # 工作中插话
    def follow_up(self, message): ...  # 完成后追加
    def abort(self): ...
```

```python
from pi_coding_agent import CodingAgent
agent = CodingAgent(model=model, api_key="sk-...", cwd=".")
await agent.prompt("读取 README.md 并总结")
```

> ⚠️ 定位说明：`CodingAgent` 是**自研的轻量封装**，不是上游 110KB `AgentSession` 的移植。它聚焦核心能力（prompt + 工具执行 + 事件订阅），不含 TUI/CLI/扩展宿主/session 树管理。

### 🧩 扩展面：工具注册表与 exposure

pi-coding-agent 提供一套**工具装载语义**（`extensions/registry.py` 的 `ToolRegistry`），核心概念是 **exposure（触达方式）**——决定模型如何"看到"一个工具：

| exposure       | 含义                                                                 |
| -------------- | -------------------------------------------------------------------- |
| `direct`     | 激活时声明给模型，且可被调用（默认）                                 |
| `model-only` | 声明给模型，但永不可被其它工具调用（编排/交互类）                    |
| `codemode`   | 注册后即可调用，但除非显式激活否则**不声明给模型**             |
| `deferred`   | 同 codemode，但连 codemode 脚本也不列出；只有 `tool_search` 能找到 |
| `hidden`     | 已注册但不可达                                                       |

这套机制解决一个真实问题：**当接入几十上百个 MCP 工具时，不能全塞进上下文**。于是把它们设为 `deferred`，模型需要时用 `tool_search` 检索，命中后才"激活"进下一轮请求。

### 🔍 扩展三件套

```python
from pi_coding_agent import (
    create_tool_search_extension,   # BM25 工具检索
    create_mcp_extension,           # 外接 MCP server
    create_codemode_extension,      # JS 脚本编排工具
)
```

**① tool_search**（`extensions/tool_search/`）：对未激活工具的元数据做 **BM25 检索**，命中项加入活跃集合：

```python
# 标准 Okapi BM25 打分
idf[term] = log(1 + (N - df + 0.5) / (df + 0.5))
score += idf[term] * (count * (k1 + 1)) / (count + k1 * (1 - b + b * len/avglen))
```

**② mcp**（`extensions/mcp/`）：把 MCP server 的工具接进来。完整覆盖配置加载、stdio/HTTP 传输、OAuth、工具注册、资源读取、连接生命周期。MCP 工具默认 `deferred` exposure（靠 tool_search 发现）。

**③ codemode**（`extensions/codemode/`）：让模型写 JavaScript 脚本来编排工具（详见[第九章](#九pi-codemode--javascript-沙箱-)）。脚本里 `tools.read(...)` / `tools.bash(...)` 可并行调用、过滤大结果，**只有脚本的输出回到模型**——大幅节省 token。

### 🪆 嵌套工具调用

`nested_tool_calls.py` 支持"工具在执行期间调用其它工具"（`ctx.execute_tool()`）——codemode 脚本就靠它。关键设计：

- agent 循环**不知道**这些嵌套调用；它们由会话送进工具管线，带 `parentToolCallId`。
- 嵌套调用的用量记录在**模型发起的那个工具调用**的 result 上。
- 有额度限制（`NESTED_CALL_LIMITS`）：最多 256 次调用、单参数 8KB、总参数 32KB，超限则丢弃记录并标记不完整。

### ⚙️ 设置默认值

`settings_defaults.py` 是一张会被发布成 JSON Schema 的默认值表（键名保持 camelCase，与设置文件写法一致）：

```python
SETTINGS_DEFAULTS = {
    "compaction": {"enabled": True, "reserveTokens": 16384, "keepRecentTokens": 20000},
    "retry": {"enabled": True, "maxRetries": 3, "baseDelayMs": 2000, ...},
    "codemode": {"mode": "on", "inlineBudget": 3000},
    "steeringMode": "one-at-a-time", "followUpMode": "one-at-a-time",
    # ...
}
```

---

## 六、pi-chord — 上下文微内核 🧬

`pi-chord` 是**零第三方依赖**的地基包（纯 stdlib）。它提供四组与业务无关的原语，被 `pi-durable` 大量使用。理解它就理解了"上游如何做取消传播与增量状态同步"。

### 🧭 context：调用作用域的取消与传值

Python 有 `contextvars`，但上游用的是**显式传递**的不可变 Context（更利于跨线程/跨进程推理）。`pi_chord.context` 复刻了这套：

```python
from pi_chord.context import (
    BACKGROUND_CONTEXT, AbortController, create_context_key,
    with_abort_signal, with_context_value, await_with_context,
)

controller = AbortController()
ctx = with_abort_signal(controller.signal, BACKGROUND_CONTEXT)   # 派生出可取消的上下文
REQUEST_ID = create_context_key("requestId")
ctx2 = with_context_value(REQUEST_ID, "req-1", ctx)              # 派生出带值的上下文

controller.abort()          # 取消：ctx 及其所有派生上下文都收到信号
assert ctx.abort_signal.aborted
```

**关键性质**：派生**永不修改父上下文**（immutable），所以一个 Context 可以安全地并发传给多个任务；取消是"信号 + 监听器"模型，`await_with_context` 让任意 awaitable 都能响应取消。

Python 没有 `AbortSignal`，本包实现了一个语义等价的最小版本（`aborted` / `reason` / `add_listener` / `AbortSignal.any`）。

### 📝 delta：事务性 JSON 增量追踪

上游需要把"一份 JSON 文档被改了什么"精确地记录下来（存盘、同步 UI、跨进程复制）。`pi_chord.delta` 提供一套 **op 词表**：

| op                                              | 含义                                             |
| ----------------------------------------------- | ------------------------------------------------ |
| `("set", path, value)`                        | 设置某路径的值                                   |
| `("replace", path, value)`                    | 整体替换                                         |
| `("append", path, values)`                    | 数组尾部追加                                     |
| `("splice", path, start, deleteCount, items)` | 数组剪接                                         |
| `("delete", path)`                            | 删除键/元素                                      |
| `("permute", path, indices)`                  | 数组重排                                         |
| `("truncate", path, count)`                   | 截断数组                                         |
| `("t", path, count)`                          | 字符串追加（按 **UTF-16 code unit** 计数） |

三种应用方式：`apply`（原地改）、`apply_immutable`（返回新值）、`apply_immutable_batches`（批量）。

`track`（`tracker.py`，上游 2,239 行）是精华：给你一个 `Draft`（草稿代理），你在上面随意改，它自动算出最小的 op 序列：

```python
from pi_chord.delta import track

with track(original_json) as draft:
    draft["messages"].append(new_message)     # 像操作普通 dict/list 一样改
    draft["title"] = "新标题"
# 退出时得到 Change（ops 列表），可存盘、可发给 UI、可重放
```

字符串增量走 `textdiff.py`：把"旧字符串→新字符串"压成 append/replace/truncate 三种字符串 op，并对重叠部分做扫描（`MAX_OVERLAP_SCAN`）以避免把整段重写。

### 🔄 state：可观察的复制状态

`replicated_state`（`state.py`）把"不可变 JSON 值 + 有序变更通知"包成一个可订阅对象，两种形态：

- **权威且可变**：`replicated_state(initial)` —— 你是数据源。
- **只发布的视图**：`replicated_state(source, options)` —— 视图挂在外部修订源上。

投递语义（UI 友好的关键）：

- 每个订阅**串行化**回调，更新前先等水合（hydration）完成。
- 运行中的回调之后最多排队 **100** 次投递；溢出只保留最新的那个值——所以**序号可能跳跃**，但 UI 永远看到最新状态，不会被历史拖死。
- 失败被隔离上报，投递继续。

### 📤 output：有界输出流

`output.py` 提供带边界控制的字节流工具（保留头/尾、丢弃中间并记录丢了多少），被 `pi-durable` 的工具输出限制（`ToolOutputLimits`）使用。

### 🧊 json：严格 JSON 基座

`copy_json`（结构化深拷贝，只允许 JSON 值）/ `is_json_value`（校验）/ `JsonRepresentation`。上游到处用它保证"存进存储的一定是合法 JSON"。

---

## 七、pi-durable — 持久化执行运行时 💾

这是 pi-py 里**最重的包**（源码约 60 个文件）。它回答一个问题：**如何让 Agent 的长任务在进程崩溃、重启、并发、分支之后仍然正确？**

答案是：**把执行状态本身变成持久数据**，让调度器可以从存储里"重放"出当前该干什么。

### 🏛️ 四层架构

```
┌───────────────────────────────────────────────────────┐
│  harness/     任务运行时：TaskScheduler + 任务定义       │
│               (generation / tool / compaction)          │
│               + agent 解析 + live 状态 + task_graph      │
├───────────────────────────────────────────────────────┤
│  session/     Session 内核：事务、单写线、提交发布、分叉   │
├───────────────────────────────────────────────────────┤
│  documents/entries/types   记录模型与文档定义层           │
├───────────────────────────────────────────────────────┤
│  storage/     Storage 契约 + MemoryStorage + SqliteStorage│
└───────────────────────────────────────────────────────┘
        ↑ 全程使用 pi_chord 的 Context（取消）与 delta（增量）
        ↑ 调 LLM 走 pi_ai（stream_simple / retry / overflow）
```

### 🗄️ 存储层：一个契约，两个后端

```python
# pi_durable/types.py — Storage 协议（节选）
class Storage(Protocol):
    async def commit(self, writes: list[StorageWrite], context: Context) -> Seq: ...
    async def mint_id(self) -> Id: ...
    async def conversation(self, id, context) -> ConversationRecord | None: ...
    async def scan_conversations(self, query, limit, cursor, context) -> Page: ...
    async def entry(self, id, context) -> dict | None: ...
    async def task(...) / document(...) / submission(...) ...
```

- `MemoryStorage`（`storage/memory.py`）：参考实现，测试用。
- `SqliteStorage`（`storage/sqlite/`）：文件后端，WAL 模式，9 表 / 16 索引 + 独立 schema 版本表，stdlib `sqlite3`。

**两个后端跑同一套"可执行规格"**：上游的 `storage-conformance.ts`（24 个用例）被移植成 `testing/storage_conformance.py`，两个后端各跑一遍 = 48 个测试。这是"契约测试"的典型用法——规格即测试。

**错误语义（重要）**：Storage 方法抛错是**终局**的——它会让 Session 失败，之后什么都不重试。所以**瞬时故障必须在方法内部重试**。只有两种错误让"那一次读"失败而非全局失败：`StorageRequestError`（请求无效）与调用方上下文被中止。

### 🧾 记录模型：conversation / entry / task / document / submission

上游 v1.0 把旧的 `session/entry` 模型换成了五个概念：

| 概念                   | 是什么                                                                           |
| ---------------------- | -------------------------------------------------------------------------------- |
| **conversation** | 一次对话（可分叉，有父子关系）                                                   |
| **entry**        | 对话里的一条记录（user/assistant/system/reset 等，不可变、追加式）               |
| **task**         | 一个持久任务（有状态机：pending/running/waiting/completing/终局）                |
| **document**     | 有定义的 JSON 文档（`pi.agent` / `pi.live` / `pi.usage` / `pi.inbox`…） |
| **submission**   | 排队的用户输入（提交后由调度器消费）                                             |

记录用 `TypedDict` 而非 dataclass——因为**持久化形式就是 JSON**，运行时是普通 dict，与存储层"返回的记录必须与写入的解除关联"（深拷贝）语义天然契合。

### 📄 文档定义层：define_doc

```python
# pi_durable/harness/agent.py — 内建的 agent 文档
AgentDoc = define_doc({
    "kind": "pi.agent",
    "version": 1,
    "scope": "conversation",
    "history": "rewindable",     # 可回退
    "fork": "asOf",              # ⚠️ 分叉时沿用分叉点的状态
    "initial": lambda seed=None: {},
})
```

`fork` 语义是个容易踩坑的设计点，四个内建文档**故意不一致**：

| 文档                   | fork               | 分叉时的行为                                             |
| ---------------------- | ------------------ | -------------------------------------------------------- |
| `pi.provider`        | `initial`        | **全新**身份（沿用父的会被认成同一会话）           |
| `pi.usage`           | `initial`        | 账本**从零**（子会话不背父的账）                   |
| `pi.inbox`           | `initial`        | 队列**从空**（排队输入属于那个对话）               |
| **`pi.agent`** | **`asOf`** | **沿用**分叉点的 agent（模型/扩展/工具选择要继承） |

### 🔒 Session 内核：失败即终局 + 单写线

`session/session.py`（上游 1,081 行）的两条硬契约：

**① 失败即终局**：任何 Storage 方法抛错 → Session 关闭自己（含关闭后端），记下**第一个**错误（先到先得），`failed` 属性立刻以同一个 `SessionFailed` 拒绝所有 waiter，之后每次调用**不碰后端**直接拒绝。**不重试任何东西**——瞬时错误是 Storage 自己的事，重开时从已提交状态恢复。

**② 单写线（single write line）**：所有写操作排进一条串行链，严格按提交顺序执行：

```python
# 上游用 promise 链：const run = this.#tail.then(job); this.#tail = run.then(noop, noop)
# Python 等价：串行尾链（不是 asyncio.Lock！）
def _enqueue(self, job):
    task = asyncio.ensure_future(self._run_after_tail(job))
    self._tail = task            # 链永远不断（失败被吞掉）
    return task                  # 调用方 await 它拿结果/异常
```

为什么不用 `asyncio.Lock`？因为上游依赖**急切调度**：作业在 `_enqueue` 返回时就已排上，即使调用方不 await 它也会跑（`close()` 就是"发了不管"）。锁做不到这点。代价是**不可重入**——作业内部再 `_enqueue` 会自锁，所以上游规定"回调里只通过 `tx` 读"。

`session/transaction.py`（上游 1,043 行）提供事务面 `Tx`：在一个事务里读文档、算增量、写回，提交时原子落盘。`session/forks.py` 处理分叉，`session/observation.py` 提供提交发布订阅（`CommittedWatch`）。

### ⚙️ harness：任务调度器

`harness/scheduler.py`（**138KB，上游 1,953 行**）是本包的巨兽：`TaskScheduler` 类有 **63 个方法**，维护 40 个字段（归属图、工作队列、标志位）。

它的核心思想是：**调度器不认识 Harness**，所有能力以**回调**形式注入：

```python
@dataclass
class TaskSchedulerOptions:
    session: Any        # Session 内核
    storage: Any        # 存储后端
    registry: Any       # 工具/扩展注册表
    models: Any         # pi-ai 的 Models 门面
    agent: Any          # 按快照解析对话的 agent（每阶段至多调一次）
    settings: Any       # 解析设置（每次访问都读）
    env: Any            # 建执行环境
    now: Any            # 时钟（可注入，测试友好）
    report: Any         # 错误上报
    settle_outcome: Any # 把调度器写下的终局结果的清理搭在同一次提交里
    withdraw_inputs: Any# 撤回排队输入（中止级联用）
    conversation: Any   # 对话句柄
```

> 💡 这正是它**能被单独构造与测试**的前提——把依赖全部外置为回调。

调度器看得见的是"活任务"（`LIVE_STATUSES = pending/running/waiting/completing`），终局任务离开视野。它靠**归属图**（`#edges`：每个对话的拥有者任务）+ **工作队列**（`#live` / `#runnable` / `#intent`）驱动，用 Session 的提交发布推进。

三个内建任务定义：

| 任务                                           | 职责                                                                   |
| ---------------------------------------------- | ---------------------------------------------------------------------- |
| `pi.generation`（`harness/generation.py`） | 一次 LLM 生成：prepare → request → retry → poll → tools 五个 phase |
| `pi.tool`（`harness/tool.py`）             | 一次工具执行（可嵌套）                                                 |
| `pi.compaction`（`harness/compaction.py`） | 后台压缩任务（阈值触发，`backgroundTokens: 32768`）                  |

**checkpoint 机制**是"持久化执行"的核心：`GenerationCheckpoint` 是一个持久化的 wire record（camelCase 键名），记录当前处于哪个 phase、请求参数、重试次数等。进程重启后，调度器读回 checkpoint，从那个 phase **继续**，而不是从头再来。

### 🖥️ UI 面：live 与 task_graph

- `harness/live.py`：`pi.live` 文档——UI 看的"正在发生什么"：当前 generation 的尝试、每个工具槽位的状态与部分输出、嵌套调用、压缩任务进度。**它不存结果**（结果在 entry 里）。
- `harness/task_graph.py`：`TaskGraphView`——Session 里每个活任务的只读视图（状态、阶段、等待的依赖、拥有的对话）。建在 Session 线上：第一个观察者到来时构建，最后一个离开时丢弃，靠提交发布推进，**永不与存储脱节**。

### 🛠️ 工具层（可独立使用）

`pi_durable.tools` 提供 `read` / `write` / `edit` / `bash` / `powershell` 的**另一套实现**——与 pi-coding-agent 的那套不同，它们构建在 `harness` 的 `define_tool` + `ExecutionEnv`（可移植执行环境）之上：

```python
# pi_durable/tools/__init__.py
def create_coding_tools(options=None) -> Extension:
    return define_extension(
        name="coding-tools",
        tools=[create_read_tool(options or ReadToolOptions()),
               create_write_tool(), create_edit_tool(), create_bash_tool()],
    )
```

配套的纯逻辑模块：`edit_diff` / `jsdiff`（edit 的 diff 层）、`image`（不解码判定图像格式与尺寸）、`image_processor`（Pillow 后端，可选 extra）、`path_utils`（模型给的路径归一化与变体探测）、`file_mutation_queue`（同文件写操作串行化）。

> 📌 **env 岛说明**：`pi_durable.env`（`ExecutionEnv` / `NodeExecutionEnv`，上游 `env/index.ts` + `env/node.ts`）是这套工具的执行环境抽象。本仓库当前检出中该子包**未落地**（README/PORTING/tests 已按它编写），使用时请以 `pi_coding_agent.tools` 为准。

### ⚠️ 两套运行时的选择建议

|               | `pi-agent-core`（路线 A）  | `pi-durable.harness`（路线 B）     |
| ------------- | ---------------------------- | ------------------------------------ |
| 状态存放      | 内存 + 可选 JSONL 会话树     | SQLite/内存 Storage（事务）          |
| 崩溃恢复      | ❌                           | ✅（checkpoint 重放）                |
| 后台/并发任务 | ❌                           | ✅（TaskScheduler + 任务图）         |
| 复杂度        | 低（~800 行循环）            | 高（数万行）                         |
| 适用          | Web 应用、脚本、交互式 Agent | 长时间运行的自主任务、需要审计与恢复 |

**做 Web 应用选 A，做自主长任务平台选 B。**

---

## 八、pi-mcp — MCP 协议客户端 🔌

[MCP（Model Context Protocol）](https://modelcontextprotocol.io) 是 Anthropic 主导的开放协议，让 Agent 能接入外部工具/资源服务器（数据库、浏览器、企业系统等）。**pi-mcp 是一个零 pi 依赖的独立客户端**（只依赖 `httpx`），可以单独 `pip install pi-py-mcp` 使用。

### 🏗️ 三层架构

```
┌─────────────────────────────────────────────┐
│  McpClient          协议层：握手/请求/取消/分页 │
├─────────────────────────────────────────────┤
│  protocol/          JSON-RPC 2.0 + 内容类型   │
├─────────────────────────────────────────────┤
│  transports/        三种传输                  │
│  ├─ in_memory       进程内（测试）            │
│  ├─ stdio           子进程 stdin/stdout       │
│  └─ streamable_http HTTP + SSE（含断线重连）   │
├─────────────────────────────────────────────┤
│  oauth/             完整 OAuth 套件           │
│  发现→动态注册→PKCE 授权码→令牌刷新→回环回调    │
└─────────────────────────────────────────────┘
```

### 🔌 传输抽象

传输是一个 Protocol（`transports/transport.py`），三种实现共用一套监听器簿记（`TransportEvents`）：

```python
class McpTransport(Protocol):
    async def start(self) -> None: ...
    async def send(self, message: JsonRpcMessage,
                   options: McpTransportSendOptions | None = None) -> None: ...
    async def close(self) -> None: ...
    def on_message(self, listener) -> Callable[[], None]: ...
    def on_error(self, listener) -> Callable[[], None]: ...
    def on_close(self, listener) -> Callable[[], None]: ...
```

一个细节体现了协议理解深度：`send()` 的 `signal`（`asyncio.Event`）在**发送方不再等待答复**时置位（请求被取消/超时/已答复/客户端关闭）——传输在该信号之后**不得再投递**该消息。典型场景：授权刷新后重试的请求，旧的那份不能突然又发出去。

### 🤝 McpClient 的关键语义

```python
client = McpClient(McpClientOptions(name="my-app", version="1.0"))
result = await client.connect(transport)      # initialize 握手 + notifications/initialized
tools = await client.list_tools()             # 自动分页（上限 1000 页防失控）
result = await client.call_tool("name", {"arg": 1})
await client.close()
```

- **每个请求**：单调递增 id、可选超时（默认 30s）、可选 `asyncio.Event` 取消、可选进度回调；**进度通知会重置超时**（长工具靠进度心跳保活）。
- **取消/超时**给服务端发 `notifications/cancelled`——但 `initialize` 除外（规范禁止取消它）。
- **传输错误只上报，不使在途请求失败**；传输**关闭**才让全部在途请求失败。（区分"抖动"与"断连"）
- 服务端发来的 `ping` 与 `roots/list` 由内建处理器自动应答。
- 上游的 `AbortSignal` 全部映射为 `asyncio.Event`（本仓约定，`is_set()` 即 `aborted`）。

### 🔐 OAuth 全家桶

`pi_mcp.oauth` 移植自 modelcontextprotocol/typescript-sdk（Anthropic，MIT）：

```
401 响应 → 解析 WWW-Authenticate → 发现授权服务器元数据
        → （无客户端凭证时）动态客户端注册
        → PKCE 授权码流程（secrets + hashlib 生成 verifier/challenge）
        → 本地回环 HTTP 服务器接回调
        → 令牌存储 + 过期自动刷新
```

安全细节：不安全的授权端点直接抛 `OAuthInsecureEndpointError`（防止令牌被明文截获）；issuer 不匹配抛 `OAuthIssuerMismatchError`（防钓鱼）。

### 🧲 pi-coding-agent 如何消费它

`pi_coding_agent.extensions.mcp` 把每个配置的 MCP server 变成一个连接（`McpServerConnection`），server 的工具注册进 `ToolRegistry`（默认 `deferred` exposure → 靠 `tool_search` 发现），工具名加 `mcp__<server>__` 命名空间前缀。`mcp.json` 配置支持 `!cmd` 动态取值（`resolve_config_value.py`：执行一条命令把 stdout 当配置值，用于密钥不落盘）。

---

## 九、pi-codemode — JavaScript 沙箱 📜

### 🎯 它解决什么问题

让模型一次调用 20 个工具，传统做法是 20 轮 LLM 往返（每轮都要付全上下文的钱）。**codemode 的思路**：让模型**写一段 JavaScript**，脚本在沙箱里直接调用工具——并行调用、条件分支、过滤大结果都在脚本里完成，**只有最终输出回到模型**。一轮 LLM 调用干完原来二十轮的活。

### 🏗️ 实现原理：wasmtime + QuickJS

```
┌──────────────────────────────────────────────────┐
│  Python 宿主                                      │
│  ┌────────────────────────────────────────────┐  │
│  │ wasmtime（WebAssembly 运行时）              │  │
│  │  ┌──────────────────────────────────────┐  │  │
│  │  │ quickjs.wasm（与上游同一份二进制）      │  │  │
│  │  │  ┌────────────────────────────────┐  │  │  │
│  │  │  │ JS 脚本（模型写的）              │  │  │  │
│  │  │  │ • 无 Node API / 文件系统 / 网络  │  │  │  │
│  │  │  │ • 唯一能力 = 调用注入的工具       │  │  │  │
│  │  │  └───────────┬────────────────────┘  │  │  │
│  │  │      bridge（宿主函数 trampoline）     │  │  │
│  │  └──────────────┼───────────────────────┘  │  │
│  └─────────────────┼──────────────────────────┘  │
│         tools.read(...) ──► 真实工具执行           │
└──────────────────────────────────────────────────┘
```

关键设计（`sandbox.py` / `host.py`）：

1. **一个 wasm 实例 = 一个 VM**（独立线性内存），用完即弃。
2. **上游的 prelude 原文装载**（`assets.py` 校验 SHA256）——桥接协议与上游逐字一致。
3. **脚本编译形状与上游一致**：`(async (tools, console) => {<code>})`，所以顶层 `await` 和 `return` 都可用，错误栈行号与输入对齐。
4. **bridge 泵**：脚本调 `tools.x()` → 挂起 → 宿主执行真实工具 → 通过 prelude 的 `settle()` 送回结果 → 单步排空 promise 队列直到脚本结束。**单步排空**保证 `while(true) await null` 这种死循环也保持可中断。
5. **看门狗线程双层超时**：先置 VM 内中断标志（软），脚本还在算就推进 wasm epoch（硬 trap）。
6. **一切跨界数据都是 JSON**（与上游协议一致）。
7. 内存上限默认 256MB；栈上限 256KB（校准值：再大会变成不可捕获的 wasm trap）。

### 🎲 确定性重放（CodemodeRun）

`run.py` 提供更进阶的能力：**可重放的运行**。宿主"应答"脚本的每次调用，而不是真执行——同样的脚本 + 同样的 `started_at` / 随机种子 / 工具表 / store，以同样的 `seq` 顺序应答，就在任何同指纹 VM 上产生同样的输出。虚拟时钟（`VirtualClock`）+ 种子随机数（fnv1a）让 `Date.now()` / `Math.random()` 也确定化。这是"持久化执行"（pi-durable）在脚本层的对应物：崩溃后重放，而不是重跑。

### 🧰 脚本里有什么（模型视角）

```js
// 模型写的脚本示例：并行读 3 个文件，只把匹配行带回
const results = await Promise.allSettled([
    tools.read({ path: "a.py" }),
    tools.read({ path: "b.py" }),
    tools.read({ path: "c.py" }),
]);
for (const r of results) {
    if (r.status === "fulfilled") {
        for (const line of r.value.split("\n"))
            if (line.includes("TODO")) text(line);   // text() 加入输出
    }
}
```

全局表（详见随包文档 `pi_coding_agent/docs/codemode.md`）：`tools.<name>(args)`、`text()` / `image()` / `console.log()`、`store()` / `load()`（跨调用持久小状态，写入记进会话条目、按分支可见）、`ALL_TOOLS` / `searchTools()` / `describeTool()`（工具发现）、`models`（分类器/图像模型）。

`store()` 的分支语义很精妙：每次成功脚本的 store 写入都追加一条 `codemode-store` 自定义会话条目——恢复会话时值还在，且**每个分支只看到自己路径上的写入**。

---

## 十、关键数据流：一次 prompt 的完整旅程 🌊

把前面所有模块串起来，跟踪 `"帮我修复这个 bug"` 从输入到响应的每一步（路线 A）：

```
👤 用户: await agent.prompt("帮我修复这个 bug")
   │
   ▼ ① CodingAgent/Agent：字符串 → UserMessage，状态检查（运行中则报错）
   │   Agent._run_prompt_messages()
   │     ├─ _create_context_snapshot()   ← messages/tools 深拷贝快照
   │     └─ _create_loop_config()        ← 钩子 + 队列闭包（steering/follow_up）
   ▼
② agent_loop：emit AgentStartEvent / TurnStartEvent
   │   内层循环第一轮
   ▼
③ _stream_assistant_response（LLM 调用边界）
   │   transform_context → convert_to_llm → Context(system_prompt, messages, tools)
   │   stream_simple(model, ctx, opts)     ← pi_ai
   │     ├─ ensure_transcript()            ← system_prompt/tools 折进首条 SystemMessage
   │     ├─ get_api_provider(model.api)    ← "openai-completions" → OpenAI provider
   │     └─ AsyncOpenAI 流式请求，SSE 事件 → 12 种 pi-ai 事件
   │   每个事件桥接成 MessageStart/Update/EndEvent → UI 实时渲染
   ▼
④ AssistantMessage 定稿: stop_reason="toolUse", content=[thinking, text, toolCall(read)]
   ▼
⑤ _execute_tool_calls
   │   before_tool_call 钩子（可 block）→ ReadTool.execute() → after_tool_call
   │   emit ToolExecutionStart/Update/EndEvent
   │   结果 → ToolResultMessage(is_error=False) 追加进上下文
   ▼
⑥ finish_turn 钩子 → None（默认调度）；has_more_tool_calls=True → 内层继续
   ▼
⑦ 第二轮：LLM 看到文件内容 → toolCall(edit) → EditTool（sequential，文件锁）
   │   → 第三轮：toolCall(bash "pytest") → BashTool → 测试通过
   │   → 第四轮：stop_reason="stop"，纯文本总结
   ▼
⑧ 内层退出 → follow_up 队列空 → emit AgentEndEvent(messages)
   │
   ▼ ⑨ 全程每个事件经 Agent._process_events 归约进 _state：
   │   messages 追加、streaming_message 更新、pending_tool_calls 增减
   │   订阅者（你的 UI）串行收到四层事件
   ▼
⑩（可选）持久化：Session.append_message() → JSONL 追加条目（id+parent_id）
   │   压缩检查：should_compact(context_tokens, model.context_window) → 超 80% 则 compact()
   ▼
✅ UI 显示最终回复；期间用户随时可以 steer()（下轮注入）或 follow_up()（跑完追加）
```

**资源加载流程**（应用启动时，按 pi-coding-agent 的 SDK 面）：

```
应用启动
   │
   ├─ 1. 构造 Model（注册表 get_model 或手工 Model(...) 指向兼容端点）
   ├─ 2. load_skills(LoadSkillsOptions(cwd=..., skill_paths=[...]))
   │      → format_skills_for_prompt(skills) → 拼进 system_prompt
   ├─ 3. create_coding_tools(cwd) → 工具列表（可按 tool_names 过滤）
   ├─ 4.（可选）ToolRegistry + install 扩展三件套
   │      create_tool_search_extension / create_mcp_extension / create_codemode_extension
   ├─ 5.（可选）Session(JsonlSessionStorage(path)) → 恢复历史 → build_context()
   └─ 6. Agent(AgentOptions(initial_state={system_prompt, model, tools}, ...))
```

---

## 十一、技术选型与工程约定 🔧

### 📊 技术栈映射（上游 TS → 本仓 Python）

| 领域      | pi-py 选型                                                 | 上游对应                               |
| --------- | ---------------------------------------------------------- | -------------------------------------- |
| 语言      | Python ≥ 3.11                                             | TypeScript (ESM) / Node.js ≥ 22       |
| 类型/校验 | **Pydantic v2**（运行时校验 + 序列化 + alias）       | typebox                                |
| 异步      | asyncio + AsyncGenerator + `asyncio.Event`（取消）       | Promise + ReadableStream + AbortSignal |
| LLM SDK   | openai / anthropic 官方 Python SDK                         | 各厂 TS SDK                            |
| HTTP      | httpx（pi-mcp）                                            | undici / fetch                         |
| 存储      | stdlib `sqlite3`（WAL）                                  | node:sqlite                            |
| JS 沙箱   | wasmtime + 上游同一份 `quickjs.wasm`                     | quickjs-emscripten                     |
| 包管理    | **uv workspace**（8 包锁步）                         | npm workspaces                         |
| 测试      | pytest + pytest-asyncio（`asyncio_mode=auto`）           | Vitest                                 |
| 质量      | ruff（lint+format）+ mypy **strict** + pydantic 插件 | tsgo                                   |

### 🏗️ 工程约定

- **锁步发版**：8 个包版本号永远一致 == 镜像的上游版本（当前 `1.3.0`），`tests/test_version_lockstep.py` 每次提交校验；升版本必须同时升 `UPSTREAM_VERSION`。
- **每个包都有 `PORTING.md`**：逐条记录与上游的有意偏离（含"哪条测试抓到的"），如 pi-durable 的 R1–R28 通则（`??=` 缓存 Promise → Python 缓存 Task、`Promise.withResolvers` → 惰性 Future……）。
- **可执行规格**：上游的 conformance 测试套件（env / storage / harness）被原样移植，作为移植正确性的验收标准。
- **上游同步**：`scripts/upstream_scan.py` 扫描上游各包 CHANGELOG，命中破坏性变更提前处理；节奏见 `SYNC.md`。
- **camelCase alias**：wire format（JSONL/SQLite 里的 JSON）保持上游 camelCase，Python 侧用 snake_case + Pydantic alias 双写兼容——会话数据可与上游互通。

---

## 十二、实战开发计划：基于 pi-py 的小说创作 Agent Web 应用 📖

> 目标：开发一个 Web 应用，功能包括 **① 小说项目管理、② 小说预览和编辑、③ AI Agent 生成小说章节内容、④ Web 设置（模型设置、技能设置、子 Agent 设置等）**。
>
> 这一章演示 pi-py "SDK 组装"哲学的实际用法：**不改内核一行代码**，全部能力通过组合八个包 + 自定义工具/钩子实现。

### 12.1 需求 → 模块映射（先想清楚用什么）

| 产品需求                               | pi-py 能力                       | 具体挂载点                                                                              |
| -------------------------------------- | -------------------------------- | --------------------------------------------------------------------------------------- |
| 小说项目管理（多本书、多章节、设定集） | 会话树 + 自定义工具              | `Session`/`JsonlSessionStorage` 存创作对话；SQLite 存项目元数据                     |
| 小说预览和编辑                         | ——（纯 Web 前端功能）          | 后端只提供章节 CRUD API，前端编辑器（Monaco/TipTap）                                    |
| AI 生成章节内容                        | **pi-agent-core 双层循环** | `Agent.prompt()` 生成；`steer()` 实时纠偏（"节奏太快了"）；事件流 → SSE 打字机效果 |
| 生成时查设定/前文                      | 自定义工具（`AgentTool` 协议） | `read_outline` / `read_chapter` / `search_setting` / `write_chapter` 工具       |
| 长篇上下文管理                         | **压缩引擎**               | `should_compact` + `compact`；章节摘要作为"外部记忆"                                |
| 模型设置（切换厂商/模型/API key）      | pi-ai 注册表                     | `Model` 对象热切换（`AgentState.model` 可替换）+ `get_api_key` 回调               |
| 技能设置（写作技法包）                 | **技能系统**               | `load_skills` 加载写作 SKILL.md（"武侠文风"/"三幕结构"），Web 上传管理                |
| 子 Agent（审稿/续写/取名分工）         | 嵌套 Agent 模式                  | 每个子 Agent = 一个独立 `Agent` 实例 + 专属工具集，包装成父 Agent 的工具              |
| 长时间后台生成（整卷批量）             | **pi-durable**（进阶）     | TaskScheduler + checkpoint，服务重启后继续生成                                          |
| 外部资料检索（历史/科学考据）          | pi-mcp                           | 接入搜索/浏览器 MCP server                                                              |

### 12.2 总体架构

```
┌─────────────────────────────────────────────────────────────────┐
│  前端（React/Vue + TipTap 编辑器）                                │
│  📚项目列表 │ 📖阅读/编辑器 │ 💬创作对话面板 │ ⚙️设置页             │
└──────────────────────┬──────────────────────────────────────────┘
                       │ REST + SSE（/api/...）
┌──────────────────────▼──────────────────────────────────────────┐
│  后端（FastAPI + asyncio）                                       │
│  ┌────────────┐ ┌────────────┐ ┌─────────────┐ ┌─────────────┐  │
│  │ 项目 API    │ │ 章节 API   │ │ 生成会话管理  │ │ 设置 API     │  │
│  │ (CRUD)     │ │ (CRUD+diff)│ │ AgentRegistry│ │ (模型/技能/  │  │
│  │            │ │            │ │  每项目一个   │ │  子Agent)    │  │
│  └─────┬──────┘ └─────┬──────┘ └──────┬──────┘ └──────┬──────┘  │
│        └──────────────┴───────────────┴───────────────┘          │
│                              │                                   │
│  ┌───────────────────────────▼───────────────────────────────┐   │
│  │              🧠 创作 Agent 层（组装 pi-py）                 │   │
│  │  主 Agent（章节创作）                                        │   │
│  │   ├─ 自定义工具: read_outline / read_chapter /              │   │
│  │   │             search_setting / write_chapter /            │   │
│  │   │             update_progress                             │   │
│  │   ├─ 子 Agent 工具: review_agent(审稿) /                    │   │
│  │   │             naming_agent(取名) / summarize_agent(摘要)   │   │
│  │   ├─ 技能注入: load_skills → format_skills_for_prompt       │   │
│  │   ├─ 会话持久化: Session(JsonlSessionStorage) 每项目一棵树    │   │
│  │   └─ 压缩: should_compact/compact + 章节摘要外部记忆          │   │
│  └───────┬───────────────────┬──────────────────┬─────────────┘  │
│          ▼                   ▼                  ▼                │
│      pi-agent-core        pi-ai            pi-mcp（考据检索）      │
│          │                   │                                   │
│  ┌───────▼───────┐   ┌───────▼────────┐                          │
│  │ SQLite: 项目/  │   │ OpenAI 兼容端点  │  ← 模型设置页可切换       │
│  │ 章节/设定/任务 │   │ Anthropic / …   │                          │
│  └───────────────┘   └────────────────┘                          │
└──────────────────────────────────────────────────────────────────┘
```

**为什么选路线 A（pi-agent-core）而不是路线 B（pi-durable）起步？**
Web 交互场景以"用户在场、单章节生成（分钟级）"为主，内存态 Agent + JSONL 会话足够；FastAPI 进程本身就是常驻的。等到需要"整卷无人值守批量生成、服务重启续跑"时，再把批量任务迁到 pi-durable 的 TaskScheduler（架构上只需替换"生成会话管理"一层的实现）。

### 12.3 数据模型（SQLite，业务侧）

```python
# app/models.py — SQLAlchemy（与 pi-py 的存储完全分离，各司其职）
class NovelProject(Base):       # 小说项目
    id: Mapped[str]             # uuid
    title: Mapped[str]          # 书名
    genre: Mapped[str]          # 题材（玄幻/都市/科幻…）
    synopsis: Mapped[str]       # 一句话梗概
    outline: Mapped[str]        # 总纲（Markdown）
    style_guide: Mapped[str]    # 文风要求
    session_path: Mapped[str]   # ← 指向该项目的 JSONL 会话树文件
    model_config_id: Mapped[str]# 当前使用的模型配置
    created_at / updated_at

class Chapter(Base):            # 章节
    id: Mapped[str]
    project_id: Mapped[str]     # FK
    volume: Mapped[int]         # 卷号
    number: Mapped[int]         # 章号
    title: Mapped[str]
    content: Mapped[str]        # 正文（Markdown/纯文本）
    summary: Mapped[str]        # ★ 章节摘要（Agent 生成，作外部记忆）
    status: Mapped[str]         # draft / reviewed / final
    word_count: Mapped[int]

class Setting(Base):            # 设定集条目（人物/地点/物品/规则）
    id: Mapped[str]
    project_id: Mapped[str]
    category: Mapped[str]       # character / location / item / rule
    name: Mapped[str]
    content: Mapped[str]        # 设定详情
    aliases: Mapped[str]        # 别名（检索用）

class ModelConfig(Base):        # 模型设置（Web 设置页管理）
    id: Mapped[str]
    name: Mapped[str]           # 显示名："DeepSeek-V3"
    provider: Mapped[str]; api: Mapped[str]; model_id: Mapped[str]
    base_url: Mapped[str]
    api_key_ref: Mapped[str]    # ★ 只存环境变量名/密钥引用，绝不存明文
    context_window: Mapped[int]; max_tokens: Mapped[int]
    thinking_level: Mapped[str | None]

class SubAgentConfig(Base):     # 子 Agent 设置
    id: Mapped[str]; project_id: Mapped[str | None]  # None=全局
    name: Mapped[str]           # "reviewer" / "namer" / "summarizer"
    system_prompt: Mapped[str]
    model_config_id: Mapped[str]
    enabled: Mapped[bool]
```

**pi-py 侧的存储**：每个项目一个 `JsonlSessionStorage` 文件（创作对话历史 = 会话树），支持分支——"这一章试两种写法"就是 `fork()` 两个分支，写完对比择优。

### 12.4 核心实现①：创作工具集（AgentTool 协议）

让 Agent 能"读设定、读前文、写章节"。**工具是 Agent 与业务数据库之间的桥**：

```python
# app/agent_tools.py
from pi_agent_core import AgentToolResult
from pi_ai import TextContent

class ReadOutlineTool:
    """读项目总纲与近章摘要——Agent 的'外部记忆'入口。"""
    name = "read_outline"
    label = "read_outline"
    description = ("读取小说总纲、文风要求，以及最近 N 章的摘要。"
                   "开始创作前必须先调用它了解上下文。")
    parameters = {"type": "object",
                  "properties": {"recent_chapters": {
                      "type": "number",
                      "description": "附带最近几章的摘要，默认 5"}},
                  "required": []}
    execution_mode = None

    def __init__(self, project_id: str, db):
        self._project_id, self._db = project_id, db

    async def execute(self, tool_call_id, params, cancel_event=None, on_update=None):
        p = await self._db.get_project(self._project_id)
        n = int(params.get("recent_chapters", 5))
        chapters = await self._db.recent_chapters(self._project_id, n)
        text = f"# 总纲\n{p.outline}\n\n# 文风\n{p.style_guide}\n\n# 近章摘要\n"
        text += "\n".join(f"- 第{c.number}章《{c.title}》: {c.summary}" for c in chapters)
        return AgentToolResult(content=[TextContent(text=text)])


class SearchSettingTool:
    """按名字/别名/关键词检索设定集（人物、地点、规则）。"""
    name = "search_setting"
    description = "检索设定集。写到某个人物/地点/物品时，先查它的设定，避免前后矛盾。"
    parameters = {"type": "object",
                  "properties": {"query": {"type": "string"}},
                  "required": ["query"]}
    execution_mode = None
    # execute: SELECT ... WHERE name/aliases/content LIKE %query% → 拼文本返回


class WriteChapterTool:
    """把生成的正文写入数据库（草稿状态）。"""
    name = "write_chapter"
    description = "写入章节正文。完成创作后调用，content 为完整正文。"
    parameters = {"type": "object",
                  "properties": {
                      "number": {"type": "number"},
                      "title": {"type": "string"},
                      "content": {"type": "string"}},
                  "required": ["number", "title", "content"]}
    execution_mode = "sequential"     # 写库操作串行

    async def execute(self, tool_call_id, params, cancel_event=None, on_update=None):
        # before_tool_call 钩子里做人工确认（见 12.6），这里只管落库
        chapter = await self._db.upsert_chapter(
            self._project_id, params["number"], params["title"],
            params["content"], status="draft")
        return AgentToolResult(
            content=[TextContent(text=f"已写入第{chapter.number}章《{chapter.title}》，"
                                      f"{chapter.word_count} 字（草稿）")],
            details={"chapter_id": chapter.id})     # details 给 UI 跳转用，不进上下文
```

> 💡 工具设计三原则（从 pi-coding-agent 内置工具学来的）：
> **① description 写给模型看**——告诉它"什么时候该调用"（"开始创作前必须先调用"）；
> **② content 精简**——大文本截断/摘要，`details` 放结构化数据给 UI；
> **③ 读工具并行、写工具串行**。

### 12.5 核心实现②：子 Agent（嵌套 Agent 模式）

pi 哲学"不内置 Sub-agents"——**子 Agent 就是把另一个 Agent 包装成工具**：

```python
# app/sub_agents.py
class SubAgentTool:
    """通用子 Agent 工具：独立系统提示 + 独立模型 + 受限工具集。"""

    def __init__(self, config: SubAgentConfig, model: Model, get_api_key):
        self.name = f"{config.name}_agent"          # 如 "reviewer_agent"
        self.label = config.name
        self.description = config.system_prompt.split("\n")[0]  # 首行做工具描述
        self.parameters = {"type": "object",
                           "properties": {"task": {"type": "string",
                                           "description": "交给子Agent的任务与材料"}},
                           "required": ["task"]}
        self.execution_mode = None                   # 子 Agent 之间可并行
        self._inner = Agent(AgentOptions(
            initial_state={"system_prompt": config.system_prompt,
                           "model": model,           # 子 Agent 可用更便宜的模型
                           "tools": []},              # 审稿不需要工具，纯文本进出
            get_api_key=get_api_key,
        ))

    async def execute(self, tool_call_id, params, cancel_event=None, on_update=None):
        output_parts = []
        self._inner.subscribe(
            lambda ev, sig: output_parts.append(ev) if ev.type == "message_end" else None)
        await self._inner.prompt(params["task"])
        final = self._inner.state.messages[-1]       # 取最终 assistant 消息
        text = "".join(b.text for b in final.content if isinstance(b, TextContent))
        return AgentToolResult(content=[TextContent(text=text)],
                               usage=final.usage)     # ★ 子Agent用量记在工具结果上
```

典型分工：

| 子 Agent                        | 系统提示要点                                         | 模型策略                  |
| ------------------------------- | ---------------------------------------------------- | ------------------------- |
| `reviewer_agent` 审稿         | "检查逻辑漏洞、人设崩坏、节奏问题，输出修改意见清单" | 同主模型（要理解力）      |
| `summarizer_agent` 摘要       | "把章节压缩成 200 字摘要，保留关键情节与伏笔"        | 便宜模型即可              |
| `naming_agent` 取名           | "按题材与世界观生成候选名字并解释寓意"               | 便宜模型 + 高 temperature |
| `continuity_agent` 连续性检查 | "对照给定设定与前文摘要，找出矛盾点"                 | 同主模型                  |

主 Agent 生成章节的流程因此变成：`read_outline → search_setting → 写正文 → reviewer_agent 审 → 按意见修改 → write_chapter → summarizer_agent 生成摘要 → update_summary`。这条流水线**完全由主 Agent 的系统提示驱动**，无需硬编码。

### 12.6 核心实现③：生成会话与流式推送（FastAPI + SSE）

```python
# app/generation.py — 每个项目一个常驻 AgentSessionManager
class NovelAgentManager:
    def __init__(self, project: NovelProject, db, settings_svc):
        self.session = Session(JsonlSessionStorage(project.session_path))  # 会话树
        self.agent = self._build_agent(project, db, settings_svc)

    def _build_agent(self, project, db, settings_svc) -> Agent:
        model_cfg = settings_svc.get_model(project.model_config_id)
        model = Model(id=model_cfg.model_id, name=model_cfg.name, api=model_cfg.api,
                      provider=model_cfg.provider, base_url=model_cfg.base_url,
                      input=["text"], context_window=model_cfg.context_window,
                      max_tokens=model_cfg.max_tokens)
        # 技能：写作技法包注入系统提示
        skills = load_skills(LoadSkillsOptions(
            cwd=PROJECT_ROOT, skill_paths=[settings_svc.skills_dir]))
        system_prompt = (BASE_WRITER_PROMPT
                         + f"\n\n《{project.title}》项目指令：\n{project.style_guide}\n\n"
                         + format_skills_for_prompt(skills.skills))
        tools = [ReadOutlineTool(project.id, db), SearchSettingTool(project.id, db),
                 ReadChapterTool(project.id, db), WriteChapterTool(project.id, db),
                 *(SubAgentTool(c, ...) for c in settings_svc.enabled_sub_agents(project.id))]
        return Agent(AgentOptions(
            initial_state={"system_prompt": system_prompt, "model": model, "tools": tools},
            get_api_key=lambda provider: settings_svc.resolve_api_key(provider),
            before_tool_call=self._confirm_writes,       # ★ 写入前人工确认
            finish_turn=self._auto_compact_check,        # ★ 每回合检查压缩
            tool_execution="parallel",
        ))

    async def _confirm_writes(self, info, cancel_event):
        """write_chapter 落库前推给前端确认（Web 版'权限弹窗'）。"""
        if info["tool_call"].name == "write_chapter" and self.require_confirm:
            ok = await self.confirm_channel.ask(info["args"])   # 前端弹窗→WebSocket 回执
            if not ok:
                return {"block": True, "reason": "用户拒绝了本次写入"}
        return None

    async def _auto_compact_check(self, turn, cancel_event):
        """finish_turn 钩子：上下文超阈值就压缩（利用回合边界，不打断生成）。"""
        tokens = estimate_context_tokens(self.agent.state.messages)
        if should_compact(tokens, self.model.context_window, self.compaction_settings):
            result = await compact(self.model, self.agent.state.messages,
                                   self.compaction_settings)
            self.session.append_compaction(result.summary, result.retained_tail)
            # 用压缩后的上下文替换（通过 prepare_request 返回新 context 亦可）
        return None      # 不干预调度
```

```python
# app/api/generate.py — SSE 端点：事件流 → 浏览器打字机
@router.post("/projects/{pid}/generate")
async def generate(pid: str, req: GenerateRequest):
    manager = MANAGERS.get(pid)

    async def event_source():
        queue = asyncio.Queue()
        def on_event(ev, sig):
            queue.put_nowait(ev)
        unsubscribe = manager.agent.subscribe(on_event)
        task = asyncio.create_task(manager.agent.prompt(req.instruction))

        while True:
            ev = await queue.get()
            match ev.type:
                case "message_update":          # 流式增量 → 打字机
                    delta = ev.assistant_message_event
                    if delta and delta.type == "text_delta":
                        yield sse("delta", {"text": delta.delta})
                case "tool_execution_start":
                    yield sse("tool", {"name": ev.tool_name, "status": "running"})
                case "tool_execution_end":
                    yield sse("tool", {"name": ev.tool_name, "status": "done",
                                       "is_error": ev.is_error})
                case "agent_end":
                    yield sse("done", {}); break
        unsubscribe()
    return StreamingResponse(event_source(), media_type="text/event-stream")
```

用户中途插话（"这段打斗再写细一点"）→ 调 `manager.agent.steer("...")`，**下一个工具边界即生效**——双层循环的 steering 机制天然支持"边生成边指挥"。

### 12.7 核心实现④：Web 设置页的后端

```python
# 模型设置：CRUD ModelConfig + 连通性测试
@router.post("/settings/models/{id}/test")
async def test_model(id: str):
    cfg = await db.get_model_config(id)
    model = to_pi_model(cfg)                       # ModelConfig → pi_ai.Model
    msg = await complete_simple(model, Context(messages=[UserMessage(content="ping")]),
                                SimpleStreamOptions(api_key=resolve_key(cfg), max_tokens=8))
    return {"ok": msg.stop_reason == "stop", "latency_ms": msg.duration_ms}

# 技能设置：上传/启停 SKILL.md（agentskills.io 标准，与 pi 生态互通）
@router.post("/settings/skills")
async def upload_skill(file: UploadFile):
    text = (await file.read()).decode("utf-8")
    fm, body = parse_frontmatter(text)             # 复用 pi_agent_core 的解析器
    errors = validate_name(fm.get("name", "")) + validate_description(fm.get("description"))
    if errors: raise HTTPException(422, errors)
    save_to(SKILLS_DIR / fm["name"] / "SKILL.md", text)
    return {"name": fm["name"], "description": fm["description"]}

# 子 Agent 设置：CRUD SubAgentConfig（系统提示/模型/启停）——见 12.5 的组装
```

### 12.8 长篇创作的两个关键难题（pi-py 的解法）

**难题一：百万字长篇 >> 任何上下文窗口。** 解法是**三层记忆**：

```
第一层（上下文内）  当前章节草稿 + 近几章原文          ← Agent 工作区
第二层（压缩摘要）  compaction 自动生成的对话摘要       ← should_compact/compact
第三层（外部记忆）  章节摘要(Chapter.summary) + 设定集 + 总纲
                   ← read_outline / search_setting 工具按需检索
```

每章完成后由 `summarizer_agent` 生成摘要写入 `Chapter.summary`——**下一章的创作上下文 = 总纲 + 近 N 章摘要 + 相关设定**，而不是全部原文。这正是人类作者的工作方式。

**难题二：生成到一半服务挂了。** 分两档：

- **起步档**：JSONL 会话树本身是追加式持久化，重启后 `Session.build_context()` 恢复对话，用户点"继续"即可（`agent.continue_()`）。
- **进阶档**：整卷批量生成迁到 `pi-durable`——每章一个 task，`GenerationCheckpoint` 持久化 phase 进度，服务重启后 TaskScheduler 从断点续跑；SQLite Storage 保证事务一致。

### 12.9 分阶段开发计划

```
M0  骨架搭建                                    ~1 周
    ├─ FastAPI 项目脚手架 + SQLAlchemy 数据模型（12.3 全部表）
    ├─ 前端脚手架：项目列表页 + 章节阅读器（只读）
    └─ 验收：项目/章节 CRUD 走通

M1  单章生成 MVP（核心价值验证）                  ~2 周
    ├─ NovelAgentManager：CodingAgent 思路组装 Agent（12.6）
    ├─ 三个基础工具：read_outline / search_setting / write_chapter
    ├─ SSE 流式推送 + 前端打字机 + 生成面板
    └─ 验收：输入"写第三章：主角初到京城"，Agent 查设定→生成→落库→前端实时显示

M2  编辑闭环 + 会话持久化                        ~2 周
    ├─ 前端编辑器（TipTap）：改正文→保存；选中文本→"改写这段"（局部 regenerate）
    ├─ JsonlSessionStorage 接入：每项目会话树；历史对话回放
    ├─ 会话分支：一章两写（fork 两个草稿分支，对比择优）
    ├─ before_tool_call 确认流（WebSocket 弹窗，12.6）
    └─ 验收：断线重连后对话历史完整；分支切换正确

M3  设置中心                                    ~2 周
    ├─ 模型设置：ModelConfig CRUD + 连通性测试 + 按项目切换
    │   （热切换：直接替换 agent.state.model，会话不中断）
    ├─ 技能设置：SKILL.md 上传/列表/启停（复用 pi_agent_core 校验器）
    │   预置技能包：三幕结构 / 英雄之旅 / 武侠文风 / 网文节奏
    ├─ 子 Agent 设置：SubAgentConfig CRUD + 按项目启停
    └─ 验收：换一个模型/技能/子Agent，下一章生成风格可见变化

M4  子 Agent 流水线 + 长篇记忆                    ~2 周
    ├─ SubAgentTool 落地：reviewer / summarizer / namer / continuity（12.5）
    ├─ 审稿流：生成→自动送审→按意见修订→定稿（status: draft→reviewed→final）
    ├─ 章节摘要自动化 + 三层记忆（12.8）
    ├─ 压缩接入：finish_turn 钩子 + compaction 条目进会话树
    └─ 验收：连续生成 20 章，人物/设定无崩坏（抽查）；上下文不爆窗

M5  增强与规模化（按需选做）                       ~3 周
    ├─ pi-mcp 接入考据类 MCP server（搜索/维基/浏览器）
    ├─ codemode 批量操作（"把全部章节里的人名 X 换成 Y"→脚本一次完成）
    ├─ 整卷批量生成迁 pi-durable（TaskScheduler + checkpoint 断点续跑）
    ├─ 导出（EPUB/TXT）+ 多用户与配额
    └─ 验收：服务重启后批量任务自动续跑

总计约 10–12 周（单人全栈）；M1 结束即有可演示的核心价值。
```

### 12.10 开发中的关键决策与风险

| 决策点                        | 建议                                        | 理由                                                                                                                       |
| ----------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| 路线 A vs B                   | **A 起步，M5 局部引入 B**             | Web 交互场景 A 足够；B 的学习曲线陡（先读 `pi-durable/PORTING.md` 的 R 系列通则）                                        |
| 每项目 Agent 常驻 vs 按需创建 | **常驻 + LRU 淘汰**                   | 常驻保住 steering/队列/订阅；内存不够时按 `session_path` 恢复重建                                                        |
| API key 存储                  | **环境变量/密钥管理器，库里只存引用** | `ModelConfig.api_key_ref` 存名字，`resolve_api_key` 运行时解析（参考 pi 的 `resolve_config_value` 的 `!cmd` 思路） |
| 正文写文件还是写库            | **写库**（Chapter.content）           | 编辑器/检索/diff 都需要结构化访问；文件系统留给导入导出                                                                    |
| 生成质量不稳                  | **技能包 + 审稿子 Agent 双保险**      | 技能管"方法论"，审稿管"执行质量"；都可在设置页调，不用改代码                                                               |
| 并发多项目同时生成            | asyncio 天然支持；限一个全局信号量（如 4）  | LLM 端有 rate limit，客户端并发要有闸                                                                                      |
| 前端渲染思考块                | `thinking_delta` 事件折叠显示             | `AssistantMessageEvent` 已区分 text/thinking/toolcall 三种增量                                                           |

**风险提示**：

1. **token 成本**：长篇创作是重度调用场景——务必做 usage 面板（`AssistantMessage.usage` 已含分项计费），子 Agent 用便宜模型，`search_setting` 返回内容截断。
2. **写入安全**：`write_chapter` 覆盖正文前保留旧版本（Chapter 加 version 列或单独的 revision 表），Agent 写坏可回滚——对应 pi 的"会话可分支"思想在业务层的延伸。
3. **上游同步**：pi-py 每 2 周锁步上游，破坏性变更会进 CHANGELOG（如 v0.87 的 `should_stop_after_turn`→`finish_turn`）。应用侧对 pi-py 的调用面**收敛到 `NovelAgentManager` 一层**，升级只改一处。

---

## 📚 附录：源码导读索引

> 📦 仓库：[github.com/encyc/pi-py](https://github.com/encyc/pi-py)（MIT）

```
packages/
├── pi-ai/src/pi_ai/
│   ├── types.py               📨 消息/内容块/Model/Usage 类型系统（Pydantic）
│   ├── events.py              🌊 12 种流式事件定义
│   ├── event_stream.py        🌊 EventStream 生产者/消费者容器
│   ├── stream.py              🚪 stream/stream_simple/complete 公开入口
│   ├── models.py              🗂️ 模型注册表 + API provider 注册表
│   ├── transcript.py          📜 system message 归一化与回放
│   ├── retry.py               🔁 基于 stop_reason 的重试（指数退避）
│   ├── overflow.py            🚨 上下文溢出检测
│   └── providers/
│       ├── openai_provider.py     OpenAI 兼容协议（含 DeepSeek 等）
│       ├── anthropic_provider.py  Anthropic Messages 协议
│       └── faux.py                测试 mock provider
├── pi-agent-core/src/pi_agent_core/
│   ├── types.py               🧱 AgentTool/AgentContext/事件/钩子类型
│   ├── agent_loop.py          🔄 双层循环引擎（无状态）
│   ├── agent.py               🎛️ Agent（有状态：队列/生命周期/事件归约）
│   └── sessions/
│       ├── session.py         🌳 会话树（JSONL/内存存储、分支、fork）
│       ├── compaction.py      🗜️ 压缩（should_compact/find_cut_point/compact）
│       └── skills.py          🎯 技能加载（agentskills.io 标准）
├── pi-coding-agent/src/pi_coding_agent/
│   ├── sdk.py                 🚀 CodingAgent / create_agent_session
│   ├── tools.py               🧰 7 个内置工具（read/bash/edit/write/grep/find/ls）
│   ├── truncate.py            　 输出截断（头/尾/中间）
│   ├── nested_tool_calls.py   🪆 嵌套工具调用记录与限额
│   ├── settings_defaults.py   ⚙️ 设置默认值表
│   └── extensions/
│       ├── types.py           　 扩展声明面（ToolDefinition/exposure/ExtensionAPI）
│       ├── registry.py         🧩 ToolRegistry 参考宿主
│       ├── tool_search/        🔍 BM25 工具检索
│       ├── mcp/                🔌 MCP 集成（配置/传输/OAuth/注册/生命周期）
│       └── codemode/           📜 codemode 工具与执行
├── pi-chord/src/pi_chord/
│   ├── context/               🧭 调用作用域 Context + AbortSignal
│   ├── delta/                 📝 JSON op 词表 + 事务追踪器（track）
│   ├── state.py               🔄 可观察复制状态
│   ├── output.py              📤 有界输出流
│   └── json.py                🧊 严格 JSON 基座
├── pi-durable/src/pi_durable/
│   ├── types.py               🗄️ 记录模型 + Storage 契约
│   ├── documents.py           📄 define_doc（scope/history/fork 语义）
│   ├── entries.py             🧾 条目种类（user/assistant/system/reset）
│   ├── session/               🔒 Session 内核（事务/单写线/提交发布/分叉）
│   ├── storage/               💾 MemoryStorage + SqliteStorage（同一契约）
│   ├── harness/               ⚙️ TaskScheduler(63方法) + generation/tool/compaction
│   │                             任务 + agent 解析 + live + task_graph
│   ├── tools/                 🛠️ env 版 read/write/edit/bash/powershell
│   ├── images/                🖼️ EXIF + Pillow 图像处理（可选 extra）
│   └── testing/               ✅ 可执行规格（env/storage/harness conformance）
├── pi-mcp/src/pi_mcp/
│   ├── client.py              🤝 McpClient（握手/请求/取消/分页）
│   ├── protocol/              📡 JSON-RPC 2.0 + 内容类型
│   ├── transports/            🔌 in_memory / stdio / streamable_http(SSE)
│   └── oauth/                 🔐 发现/动态注册/PKCE/刷新/回环回调
├── pi-codemode/src/pi_codemode/
│   ├── host.py                🏗️ wasmtime 驱动 quickjs.wasm（QuickJSVm/Engine）
│   ├── sandbox.py             📜 CodemodeSandbox（prelude+bridge 泵+看门狗）
│   ├── run.py                 🎲 CodemodeRun（确定性重放：虚拟时钟+种子）
│   ├── declarations.py        　 工具→JS 声明渲染
│   └── assets.py              　 quickjs.wasm/prelude 装载与 SHA256 校验
└── pi-storage-sqlite/         🗄️ 已废弃转发壳 → pi_durable.storage.sqlite
```

**推荐阅读顺序**（由浅入深）：

1. `pi_ai/types.py` + `pi_ai/stream.py` —— 先懂消息类型与调用入口
2. `pi_agent_core/agent_loop.py` 模块 docstring + `_run_loop` —— 双层循环（全仓最精华的 130 行）
3. `pi_agent_core/agent.py` —— 有状态封装与事件归约
4. `pi_coding_agent/sdk.py` + `tools.py` —— 看一个完整应用如何组装
5. `pi_agent_core/sessions/` —— 会话树、压缩、技能
6. `pi_chord/context` + `delta` —— 上游的状态管理原语
7. `pi_durable/harness/scheduler.py` 类 docstring —— 持久化调度的状态模型（硬核）
8. `pi_codemode/sandbox.py` 模块 docstring —— JS 沙箱的五步生命周期

---

> 📅 文档基于 pi-py 对齐上游 **v1.3.0** 时的源码撰写（2026-10）
>
> ✍️ 全部代码片段摘自/简化自本仓库真实 Python 源码，路径以 `packages/<包名>/src/` 为根
>
> 🔗 更多信息：
>
> - 📖 各包 `PORTING.md`（移植决策与上游偏离记录）
> - 🔄 [`SYNC.md`](./SYNC.md)（上游同步策略）｜ 🕵️ [`recon/`](./recon)（上游侦察报告）
> - 🌐 上游 [Pi 文档](https://github.com/earendil-works/pi/tree/main/packages/coding-agent/docs)
