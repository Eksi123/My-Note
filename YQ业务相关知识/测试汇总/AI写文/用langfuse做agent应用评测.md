---
date: 2026-09-23
---

## 目录

- [[#一、为什么大模型应用需要"评测"|一、为什么大模型应用需要"评测"]]
- [[#二、大模型及Agent评测的重难点|二、大模型及Agent评测的重难点]]
	- [[#2.1 与传统软件测试的差异|2.1 与传统软件测试的差异]]
	- [[#2.2 具体重难点|2.2 具体重难点]]
- [[#三、主流评测方法概览|三、主流评测方法概览]]
- [[#四、Langfuse介绍|四、Langfuse介绍]]
	- [[#4.1 是什么|4.1 是什么]]
	- [[#4.2 核心概念|4.2 核心概念]]
	- [[#4.3 与同类工具对比|4.3 与同类工具对比]]
	- [[#4.4 技术架构（自部署视角）|4.4 技术架构（自部署视角）]]
- [[#五、Langfuse部署安装|五、Langfuse部署安装]]
	- [[#5.1 方式一：Langfuse Cloud（最快体验）|5.1 Langfuse Cloud（最快体验）]]
	- [[#5.2 方式二：Docker Compose 自部署（推荐，数据不出内网）|5.2 Docker Compose 自部署（推荐）]]
	- [[#5.3 客户端SDK安装|5.3 客户端SDK安装]]
- [[#六、Langfuse评测实战示例|六、Langfuse评测实战示例]]
	- [[#6.1 示例1：最小接入——OpenAI集成自动追踪|6.1 最小接入——OpenAI集成自动追踪]]
	- [[#6.2 示例2：@observe装饰器——追踪完整应用链路|6.2 @observe装饰器——追踪完整链路]]
	- [[#6.3 示例3：Agent多步链路与工具调用追踪|6.3 Agent多步链路与工具调用追踪]]
	- [[#6.4 示例4：Score打分——用户反馈与代码规则评测|6.4 Score打分——反馈与规则评测]]
	- [[#6.5 示例5：LLM-as-a-Judge——用大模型给回答打分|6.5 LLM-as-a-Judge打分]]
	- [[#6.6 示例6：Dataset + Experiment——离线批量评测与版本对比|6.6 Dataset + Experiment批量评测]]
	- [[#6.7 示例7：Prompt管理（版本化，评测联动）|6.7 Prompt管理（版本化）]]
- [[#七、与pytest/CI结合的评测实践|七、与pytest/CI结合的评测实践]]
- [[#八、一点思考|八、一点思考]]
- [[#参考链接|参考链接]]

---

## 一、为什么大模型应用需要"评测"

传统软件的逻辑是**确定性**的：给定相同输入，必然得到相同输出，测试只需 `assert 实际值 == 期望值` 即可。而基于大模型（LLM）的应用——对话助手、RAG知识库问答、Agent智能体（如车机语音助手背后的意图理解与任务编排）——其输出是**概率性生成**的：同一个问题问两次，答案可能措辞不同、甚至结论不同。

这带来了一个根本性问题：**"测试通过"的标准到底是什么？**

- 答案不完全等于预期，算不算通过？
- 回答"看起来通顺"但内容是编造的（幻觉），如何发现？
- Agent调用了5次工具、走了3轮推理，最终结果错了，错在哪一步？
- 换了模型版本、改了Prompt之后，整体效果是变好还是变坏了？

要回答这些问题，就需要一套完整的 **评测（Evaluation）+ 可观测（Observability）** 体系。Langfuse 正是这一领域目前最流行的开源平台。

---

## 二、大模型及Agent评测的重难点

### 2.1 与传统软件测试的差异

| 维度 | 传统软件测试 | 大模型/Agent应用测试 |
| --- | --- | --- |
| 输出特性 | 确定性，同输入同输出 | 概率性，同输入输出可能不同 |
| 判定标准 | 精确断言（==） | 语义正确性、相关性、安全性等多维度评分 |
| 测试数据 | 边界值/等价类可枚举 | 开放式输入，无法穷举 |
| 失败定位 | 堆栈日志可定位到代码行 | 调用链长（Prompt→模型→工具→再推理），归因困难 |
| 回归测试 | 结果可复现，直接对比 | 需基于数据集+统计指标（通过率、平均分）做回归 |
| 性能指标 | 响应时间、吞吐量 | 额外关注Token消耗、成本、首字延迟（TTFT） |
| 评测主体 | 脚本自动断言 | 规则、模型（LLM-as-a-Judge）、人工三者结合 |

### 2.2 具体重难点

1. **无标准答案（开放性任务）**
   摘要、创作、闲聊类任务没有唯一正确答案，无法用精确匹配打分，只能退化为"参考相似度"或"模型/人工评分"。

2. **幻觉（Hallucination）检测**
   模型会一本正经地编造事实。评测需要校验回答是否**忠实于给定的上下文**（Faithfulness），这在RAG场景尤其关键。

3. **输出不稳定（Non-determinism）**
   即使 `temperature=0`，受底层推理引擎影响也不能保证完全可复现。单次结果没有统计意义，评测必须在**数据集（Dataset）上批量运行、看整体指标。

4. **多维度质量难以量化**
   一次回答至少涉及：正确性（Correctness）、相关性（Relevance）、完整性、有害性/合规性（Safety）、格式合法性（如要求输出JSON）等。每个维度都需要独立的评分器。

5. **Agent链路的归因困难**
   Agent = LLM推理 + 工具调用（Function Call）+ 多轮循环。最终任务失败可能是：意图理解错、工具选错、参数抽取错、工具本身报错、结果整合错。必须对**每一步（Span）**埋点追踪，才能定位问题环节。

6. **评测成本高**
   人工评测准但慢且贵；用LLM做裁判（LLM-as-a-Judge）快但有偏差（偏好长答案、偏好自家模型）。两者需要结合，并定期用人工抽检校准模型裁判。

7. **持续回归**
   Prompt、模型版本、检索策略随时在变，需要把评测固化为**实验（Experiment）**：同一数据集在不同版本上跑分对比，避免"改好一处、改坏三处"。
   

8. **线上问题不可见**
   应用上线后，真实用户的失败案例不会主动告诉你。需要线上追踪（Tracing）+ 用户反馈打分 + 从线上Trace沉淀案例到评测数据集，形成闭环。

```mermaid
flowchart LR
    A[离线评测<br/>数据集批量跑分] -->|发现版本回退| B[上线前卡点]
    B --> C[线上运行]
    C -->|Tracing追踪<br/>用户反馈打分| D[收集失败案例]
    D -->|沉淀新用例| A
```

---

## 三、主流评测方法概览

| 方法 | 原理 | 适用场景 | 优缺点 |
| --- | --- | --- | --- |
| **精确/规则匹配** | 字符串相等、正则、JSON Schema校验 | 分类、实体抽取、结构化输出 | 快且便宜，但只适用于有标准答案的任务 |
| **文本相似度** | BLEU/ROUGE/编辑距离/Embedding余弦相似度 | 翻译、摘要 | 自动化程度高，但与"语义正确"相关性有限 |
| **LLM-as-a-Judge** | 用另一个（更强的）大模型按评分标准给输出打分 | 开放性问答、多轮对话、Agent质量 | 可扩展、成本低；存在偏差，需用人工抽检校准 |
| **人工评测** | 标注员按维度打分/两两对比（A/B盲评） | 高价值场景终审、校准模型裁判 | 最准，但慢、贵、主观 |
| **框架化指标** | RAGAS（Faithfulness/Answer Relevancy/Context Precision等） | RAG应用 | 开箱即用的成熟维度，底层仍多为LLM-as-a-Judge |

**离线评测 vs 线上评测：**

| | 离线评测 | 线上评测 |
| --- | --- | --- |
| 数据来源 | 预先构建的评测数据集 | 真实用户请求 |
| 触发方式 | 版本迭代前主动运行 | 请求发生时被动采集 |
| 典型手段 | 数据集实验、批量打分 | 用户点赞/点踩、异步LLM评审、人工抽检 |
| 目的 | 版本对比、上线卡点 | 监控真实质量、沉淀bad case |

---

## 四、Langfuse介绍

### 4.1 是什么

**Langfuse** 是一个开源的 **LLM工程平台（LLM Engineering Platform）**，专注于大模型应用的**可观测性（Tracing）与评测（Evaluation）**，核心代码采用 MIT 协议，支持云端托管（Langfuse Cloud）与完全私有化自部署（Self-hosting）——对数据不能出内网的车载/企业场景非常友好。

它解决四件事：

| 模块 | 功能 | 对应评测痛点 |
| --- | --- | --- |
| **Tracing 追踪** | 记录每次请求的完整调用链：Prompt、模型输出、每一步耗时、Token消耗与成本 | Agent链路黑盒、归因困难 |
| **Evaluation 评测** | 分数（Score）体系 + 数据集（Dataset）实验 + LLM-as-a-Judge 评估器 | 无标准答案、多维度打分、版本回归 |
| **Prompt Management** | Prompt版本化管理，支持在平台上编辑、发布、灰度 | Prompt改动无法追溯 |
| **Metrics/Dashboards** | 成本、延迟、质量分、用户反馈等聚合看板 | 线上质量不可见 |

### 4.2 核心概念

| 概念 | 说明 |
| --- | --- |
| **Trace** | 一次完整的业务请求（如一次用户提问），是追踪的最小顶层单元 |
| **Observation** | Trace内部的节点，分三类：**Span**（一段处理逻辑，如检索）、**Generation**（一次LLM调用，含模型/Token/成本）、**Event**（瞬时事件） |
| **Session** | 多个Trace的会话级聚合（如一次多轮对话） |
| **Score** | 挂在Trace/Observation/Session上的评分，来源可以是用户反馈、LLM裁判、人工标注、代码计算 |
| **Dataset** | 评测数据集，由若干 **Dataset Item**（input + expected_output）组成 |
| **Experiment/Run** | 一次"数据集 × 应用版本"的批量运行，结果可跨Run对比 |
| **Evaluator** | 平台配置的自动评估器（如幻觉检测），可异步对线上Trace打分 |

```mermaid
flowchart TD
    S[Session 会话] --> T1[Trace 1]
    S --> T2[Trace 2]
    T1 --> SP1[Span: 检索上下文]
    T1 --> G1[Generation: LLM调用]
    T1 --> SP2[Span: 工具调用]
    SP2 --> G2[Generation: LLM调用]
    T1 -.-> SC[Score: 正确性0.9 / 用户👍]
    DS[Dataset 数据集] -->|批量运行| EXP[Experiment 实验]
    EXP -->|每个Item生成| T1
```

### 4.3 与同类工具对比

| 工具 | 开源 | 自部署 | 特点 |
| --- | --- | --- | --- |
| **Langfuse** | ✅ MIT（核心） | ✅ Docker Compose/K8s | Tracing+评测+Prompt管理一体，社区活跃，SDK对框架无关性好 |
| LangSmith | ❌ 闭源 | 企业版才支持 | LangChain官方出品，与LangChain生态绑定深 |
| Arize Phoenix | ✅ | ✅ | 偏重可观测与Embedding分析，评测能力较轻 |
| Helicone | ✅ | ✅ | 偏网关代理型的日志与成本监控 |
| W&B Weave | 部分 | 云为主 | 与Weights&Biases实验管理生态整合 |

### 4.4 技术架构（自部署视角）

| 组件 | 作用 |
| --- | --- |
| langfuse-web | Web前端 + API服务（默认端口3000） |
| langfuse-worker | 异步任务处理（事件摄入、评估器执行） |
| PostgreSQL | 事务型数据（用户、项目、数据集、Prompt） |
| ClickHouse | 海量Trace/Score的分析型存储（v3起引入） |
| Redis/Valkey | 队列与缓存 |
| S3/MinIO | 事件原始数据与多媒体附件存储 |

---

## 五、Langfuse部署安装

### 5.1 方式一：Langfuse Cloud（最快体验）

直接注册 [cloud.langfuse.com](https://cloud.langfuse.com)，创建Organization → Project 即可，免费额度足够个人学习。缺点：数据在国外云端，**公司业务数据不建议上传**。

### 5.2 方式二：Docker Compose 自部署（推荐，数据不出内网）

前置要求：一台安装了 Docker 与 Docker Compose 的 Linux 服务器（4C8G起步，生产建议更高）。

```bash
# 1. 克隆官方仓库
git clone https://github.com/langfuse/langfuse.git
cd langfuse/docker

# 2. 启动（docker-compose.yml 已内置 web/worker/postgres/clickhouse/redis/minio）
docker compose up -d

# 3. 查看各容器状态，确认均为 healthy
docker compose ps
```

启动后浏览器访问 `http://<服务器IP>:3000`，首次进入注册管理员账号（自部署实例的账号体系是独立的），然后：

1. 创建 **Organization** → 创建 **Project**
2. 进入 Project 的 **Settings → API Keys**，点击 *Create new API keys*，得到一对密钥：
   - `Public Key`：形如 `pk-lf-xxxx`（可暴露给客户端）
   - `Secret Key`：形如 `sk-lf-xxxx`（**只在创建时显示一次，务必保存，仅服务端使用**）

> ⚠️ 生产环境注意事项：
> - 修改 compose 中默认的 `NEXTAUTH_SECRET`、`SALT`、数据库密码等环境变量（官方文档有生成方式：`openssl rand -base64 32`）
> - 默认关闭了注册开关时可配置 `AUTH_DISABLE_SIGNUP`、接入企业SSO（OIDC/LDAP）
> - MinIO 数据卷做好备份，ClickHouse 数据量随Trace增长较快，需规划磁盘

### 5.3 客户端SDK安装

```bash
# Python SDK（v3，基于OpenTelemetry，当前推荐）
pip install langfuse

# 可选：OpenAI/DeepSeek等OpenAI兼容接口的自动集成（包含在SDK内）
# 可选：与评测指标库配合
pip install ragas        # RAG评测指标（可选）
```

```bash
# Node.js SDK（前端/Node服务）
npm install langfuse
```

配置连接（环境变量方式，代码零侵入）：

```bash
export LANGFUSE_PUBLIC_KEY="pk-lf-xxxx"
export LANGFUSE_SECRET_KEY="sk-lf-xxxx"
export LANGFUSE_HOST="http://<服务器IP>:3000"
```

> 📌 **版本提示**：Langfuse Python SDK v3（`pip install -U langfuse`，2.x/3.x版本线）与旧的v2在API上有差异：v2的装饰器从 `langfuse.decorators` 导入且用 `langfuse_context` 更新；v3统一从 `langfuse` 导入 `observe/get_client`，并基于OTel。网上大量老教程是v2写法，注意甄别。本文全部使用 **v3** 写法。

验证连通性：

```python
from langfuse import Langfuse

# 读取环境变量 LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY / LANGFUSE_HOST
langfuse = Langfuse()
print(langfuse.authenticate())   # True 即连接成功
```

---

## 六、Langfuse评测实战示例

下面以一个典型的 **RAG问答 + Agent工具调用** 应用为例，从"接入追踪"到"数据集实验"逐步演示。示例中大模型统一走OpenAI兼容接口（DeepSeek/本地Ollama均可，只改 `base_url` 和 `model`）。

### 6.1 示例1：最小接入——OpenAI集成自动追踪

```python
# 只要把 import openai 换成 from langfuse.openai import openai
# 所有 chat.completions 调用会自动生成 Trace/Generation，含耗时、token、成本
from langfuse.openai import openai

client = openai.OpenAI(
    api_key="sk-xxx",                       # DeepSeek密钥
    base_url="https://api.deepseek.com",    # 或本地Ollama: http://localhost:11434/v1
)

resp = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": "用一句话解释什么是Agent"}],
)
print(resp.choices[0].message.content)
# 此时打开Langfuse Web -> Tracing，已能看到这条Generation记录
```

### 6.2 示例2：@observe装饰器——追踪完整应用链路

```python
import os
from langfuse import Langfuse, observe, get_client
from openai import OpenAI

# 初始化客户端（读取环境变量），全局一次即可
langfuse = Langfuse(
    public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
    secret_key=os.environ["LANGFUSE_SECRET_KEY"],
    host=os.environ.get("LANGFUSE_HOST", "http://localhost:3000"),
)
langfuse.authenticate()

client = OpenAI(api_key="sk-xxx", base_url="https://api.deepseek.com")

# ---------- 一个迷你RAG应用 ----------
@observe()                          # 普通函数默认记录为 Span
def retrieve(question: str) -> str:
    """模拟知识库检索（实际可换成向量库查询）"""
    docs = {
        "质保": "整车质保3年或10万公里，三电系统质保8年或15万公里。",
        "保养": "每1万公里或12个月保养一次，以先到者为准。",
    }
    context = docs.get(question[:2], "未检索到相关文档")
    # 把检索的输入输出挂到当前Span上，便于在Web端查看
    get_client().update_current_observation(input=question, output=context)
    return context

@observe(as_type="generation")      # LLM调用记录为 Generation（统计token/成本）
def generate(question: str, context: str) -> str:
    messages = [
        {"role": "system", "content": "你是车载助手，只根据给定资料回答，资料中没有的信息回答'不确定'。"},
        {"role": "user", "content": f"资料：{context}\n问题：{question}"},
    ]
    resp = client.chat.completions.create(model="deepseek-chat", messages=messages)
    # v3中可直接登记模型调用的输入输出与用量
    get_client().update_current_observation(
        input=messages,                                   # 完整对话消息
        output=resp.choices[0].message.content,
        model=resp.model,
        usage_details={"input": resp.usage.prompt_tokens, "output": resp.usage.completion_tokens},
    )
    return resp.choices[0].message.content

@observe()                          # 顶层函数 = 一条完整 Trace
def rag_app(question: str) -> str:
    get_client().update_current_trace(
        name="rag-qa",
        tags=["rag", "demo"],       # 打标签，方便Web端筛选
        metadata={"env": "test"},
    )
    context = retrieve(question)
    return generate(question, context)

if __name__ == "__main__":
    print(rag_app("质保政策是什么？"))
    langfuse.flush()                # 脚本退出前确保事件上报完成
```

在Web端的Trace详情里可以看到嵌套结构：`rag-qa (Trace) → retrieve (Span) → generate (Generation)`，每一步的输入输出、耗时、Token一目了然。

### 6.3 示例3：Agent多步链路与工具调用追踪

```python
from langfuse import observe, get_client

@observe(name="tool-weather")       # 每个工具调用单独一个Span
def tool_weather(city: str) -> str:
    get_client().update_current_observation(input={"city": city})
    result = f"{city}今天晴，25℃"   # 模拟工具返回
    get_client().update_current_observation(output=result)
    return result

@observe(as_type="generation", name="agent-plan")
def agent_plan(question: str):
    """让模型决定调用哪个工具、参数是什么"""
    ...  # 同示例2的LLM调用写法，省略

@observe(name="agent-run")          # Agent主循环 = 顶层Trace
def agent_run(question: str) -> str:
    get_client().update_current_trace(name="agent", user_id="user-001")
    plan = agent_plan(question)             # 第1步：规划
    tool_result = tool_weather("长春")       # 第2步：执行工具
    final = agent_plan(f"{question}\n工具结果:{tool_result}")  # 第3步：整合
    return final
```

> Agent评测的关键就在这里：**失败时打开Trace，逐Span检查**——是规划错了、工具参数抽错了、还是整合答案错了，每一步的输入输出都被记录，归因不再靠猜。

### 6.4 示例4：Score打分——用户反馈与代码规则评测

Score是Langfuse评测体系的核心，任何来源的"分数"都统一为Score：

```python
# ① 用户反馈：前端点踩时，把分数挂到对应trace上
langfuse.create_score(
    trace_id=trace_id,
    name="user-feedback",
    value=0,                    # 数值型：0差评/1好评
    data_type="BOOLEAN",        # 也支持 NUMERIC / CATEGORICAL
    comment="答案与车机实际设置不符",
)

# ② 规则评测：代码可直接计算的硬指标
answer = rag_app("质保政策是什么？")
langfuse.create_score(
    trace_id=get_client().get_current_trace_id(),
    name="format-valid",
    value=1.0 if "万公里" in answer else 0.0,   # 例如校验关键词/JSON格式
)
```

### 6.5 示例5：LLM-as-a-Judge——用大模型给回答打分

```python
JUDGE_PROMPT = """你是严格的评测专家。请根据资料评估回答质量，输出JSON：
{"score": 0~1之间的小数, "reason": "简要理由"}

评分标准：
- 忠实性：回答内容必须全部来自资料，编造信息得0分
- 相关性：回答需切中问题
- 完整性：资料中的关键信息不可遗漏

【资料】{context}
【问题】{question}
【回答】{answer}
"""

@observe(name="llm-judge")
def judge(question: str, context: str, answer: str) -> dict:
    import json, re
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": JUDGE_PROMPT.format(
            context=context, question=question, answer=answer)}],
        temperature=0,            # 裁判模型务必低温度，保证评分稳定
    )
    result = json.loads(re.search(r"\{.*\}", resp.choices[0].message.content, re.S).group())
    # 把裁判分数写回被评测的Trace
    langfuse.create_score(
        trace_id=trace_id,
        name="faithfulness",
        value=result["score"],
        comment=result["reason"],
    )
    return result
```

Langfuse平台侧也内置了**托管评估器（Evaluators）**：在 Web 端 *Evaluators* 页面配置模板（幻觉、相关性、毒性等），选择要评估的Trace范围，由平台异步自动打分，无需写代码——适合线上全量/抽样评估。

### 6.6 示例6：Dataset + Experiment——离线批量评测与版本对比

这是解决"改动后整体是变好还是变坏"的核心手段。

**第一步：构建评测数据集**（可代码创建，也可Web端手工录入/从线上Trace一键添加）：

```python
# 创建数据集（名字不存在会自动创建）
cases = [
    {"input": {"question": "质保政策是什么？"},
     "expected_output": "整车质保3年或10万公里，三电质保8年或15万公里"},
    {"input": {"question": "多久保养一次？"},
     "expected_output": "每1万公里或12个月保养一次"},
    {"input": {"question": "这车能飞吗？"},
     "expected_output": "不确定"},   # 考察拒答/防幻觉能力
]
for c in cases:
    langfuse.create_dataset_item(
        dataset_name="car-qa-eval",
        input=c["input"],
        expected_output=c["expected_output"],
    )
```

**第二步：在数据集上运行实验并打分**：

```python
def run_experiment(run_name: str):
    dataset = langfuse.get_dataset("car-qa-eval")
    for item in dataset.items:
        # item.observe() 会把本条case的运行自动关联到该实验Run
        with item.observe(run_name=run_name) as root_span:
            question = item.input["question"]
            answer = rag_app(question)
            root_span.update_trace(output=answer)

            # 规则分 + 裁判分，逐条打分
            rule_score = 1.0 if all(k in answer for k in item.expected_output[:2]) else 0.0
            langfuse.create_score(trace_id=root_span.trace_id, name="keyword-hit", value=rule_score)
            judge(question, context="（略）", answer=answer)

# 每次Prompt/模型变更后跑一轮，Run名字区分版本
run_experiment("prompt-v1")
# ... 修改Prompt后 ...
run_experiment("prompt-v2")
```

**第三步：Web端对比。** 进入 *Datasets → car-qa-eval → Runs*，勾选 v1 与 v2，即可看到两个版本的平均分、每条case的分差与输出Diff——这就是LLM应用的"回归测试报告"。

### 6.7 示例7：Prompt管理（版本化，评测联动）

```python
# 从Langfuse平台拉取Prompt（平台可编辑、可打production/灰度标签）
prompt = langfuse.get_prompt("car-qa-system", label="production")

resp = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "system", "content": prompt.compile()},
              {"role": "user", "content": question}],
)
# 该Generation会自动关联Prompt版本；配合Dataset实验，
# 就能回答"Prompt v3 相比 v2 在评测集上分数变化多少"
```

---

## 七、与pytest/CI结合的评测实践

作为测试工程师，最终要把评测固化进 [[Pytest自动化测试框架介绍|pytest]] 流水线，实现"每次提交自动跑评测、低于阈值即失败"：

```python
# test_llm_eval.py
import pytest
from my_app import rag_app          # 被测应用
from eval_utils import judge        # LLM裁判
from langfuse import get_client

CASES = [
    ("质保政策是什么？", ["3年", "10万公里"]),
    ("多久保养一次？", ["1万公里", "12个月"]),
]

@pytest.mark.parametrize("question, keywords", CASES)
def test_answer_quality(question, keywords):
    answer = rag_app(question)

    # 硬断言：关键词必须命中（确定性指标）
    assert all(k in answer for k in keywords), f"回答缺少关键信息: {answer}"

    # 软断言：LLM裁判分低于阈值则失败（语义指标）
    result = judge(question, context="", answer=answer)
    assert result["score"] >= 0.8, f"裁判评分不达标: {result}"
```

```bash
# CI中运行（阈值、通过率可按团队要求调整）
pytest test_llm_eval.py -v
```

实践建议：

| 建议 | 说明 |
| --- | --- |
| 裁判模型温度设为0 | 减少评分抖动；仍建议同一case评3次取均值 |
| 数据集分层 | 冒烟集（20条内，CI每次跑）+ 全量集（几百条，夜间/发版前跑） |
| 用通过率而非单条断言 | LLM输出有随机性，可约定"关键词命中≥95%、裁判均分≥0.85"作为放行标准 |
| bad case回流 | 线上被点踩的Trace一键加入Dataset，数据集持续生长 |
| 定期人工校准 | 抽样对比人工打分与LLM裁判打分，偏差大就修改裁判Prompt |

---

## 八、一点思考

1. **LLM应用的测试没有银弹，本质是"分层评测"**：规则能判的绝不用模型判（便宜、稳定）；语义问题交给LLM-as-a-Judge；高价值场景保留人工抽检兜底。三层配合，成本与置信度才能平衡。

2. **可观测性是评测的前提。** 没有Trace，Agent就是一个黑盒，评测只能看最终答案"猜"原因。先接Tracing、再谈评分，是我认为正确的落地顺序——这也和传统测试"先有日志、再谈断言"的经验一致。

3. **评测集是资产。** 模型和Prompt都会过时，但一份持续沉淀真实bad case的数据集会随业务增值。对车载语音助手这类垂域应用，评测集里应该大量包含领域特有说法（方言、口语化指令、车控实体），这是通用评测榜单完全覆盖不到的。

4. **Langfuse的定位是"平台"而不是"裁判"。** 它本身不告诉你答案好不好（除了托管评估器），它提供的是打分、实验、对比、看板的**基础设施**。真正的评测标准设计——维度怎么定、阈值怎么定、裁判Prompt怎么写——仍然是测试工程师的核心工作。

---

## 参考链接

- Langfuse官方文档：https://langfuse.com/docs
- 自部署指南：https://langfuse.com/self-hosting/docker-compose
- Python SDK参考：https://langfuse.com/docs/sdk/python/sdk-v3
- Langfuse GitHub：https://github.com/langfuse/langfuse
- RAGAS评测指标库：https://docs.ragas.io/
