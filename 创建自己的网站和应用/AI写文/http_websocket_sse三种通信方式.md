---
date: 2026-10-21
---
# HTTP、WebSocket、SSE 三种通信方式——从"一问一答"到"实时推送"

> 一篇关于 Web 通信方式的技术科普：先讲清楚 HTTP、WebSocket、SSE 各自的工作原理与优劣，用一张对比表帮你选型；再用**三个可以直接运行的 Python demo**（FastAPI 服务端 + Python 客户端）演示每种通信方式怎么搭服务、怎么调服务。
>
> 建议与[[网络那些事儿]]、[[后端基础知识]]、[[RESTful接口设计风格]]配套阅读。

## 目录

1. [引子：为什么一种通信方式不够用](#引子为什么一种通信方式不够用)
2. [第一部分：HTTP——一问一答的请求响应](#第一部分http一问一答的请求响应)
3. [第二部分：WebSocket——全双工的长连接](#第二部分websocket全双工的长连接)
4. [第三部分：SSE——服务器单向推流](#第三部分sse服务器单向推流)
5. [第四部分：三者对比与选型](#第四部分三者对比与选型)
6. [第五部分：三个 Python 实战 demo](#第五部分三个-python-实战-demo)
7. [常见坑与注意事项](#常见坑与注意事项)
8. [总结](#总结)

---

# 引子：为什么一种通信方式不够用

打开任何一个现代网站，背后其实同时跑着好几种"通信方式"：

- 你点一下"查询订单"，页面转半圈给出结果——这是 **HTTP**；
- 你打开网页版聊天工具，对方消息"自己蹦出来"——这多半是 **WebSocket**；
- 你在 ChatGPT / DeepSeek 里提问，回答一个字一个字往外冒——这通常是 **SSE**。

三者都构建在 TCP 之上、都跑在浏览器和服务端之间，但**通信模型完全不同**：

```mermaid
graph LR
    subgraph HTTP["HTTP（请求-响应）"]
        C1[客户端] -- "请求" --> S1[服务端]
        S1 -- "响应" --> C1
    end
    subgraph WS["WebSocket（全双工）"]
        C2[客户端] <-- "随时互发" --> S2[服务端]
    end
    subgraph SSE["SSE（服务端单向推送）"]
        C3[客户端] -- "只发起一次请求" --> S3[服务端]
        S3 == "持续推送事件流" ==> C3
    end
```

一句话概括：

| 方式                | 一句话                                         |
| ------------------- | ---------------------------------------------- |
| **HTTP**      | 客户端问一句，服务端答一句，答完就散           |
| **WebSocket** | 打通一条双向管道，两边谁想说话随时说           |
| **SSE**       | 客户端订阅一个频道，服务端源源不断地往里灌消息 |

下面逐个展开。

---

# 第一部分：HTTP——一问一答的请求响应

## 1.1 工作原理

HTTP（HyperText Transfer Protocol，超文本传输协议）是 Web 的基石，采用经典的**请求-响应模型**：

1. 客户端（浏览器、App、脚本）向服务端发起请求：`方法 + URL + 请求头 + 请求体`；
2. 服务端处理后返回响应：`状态码 + 响应头 + 响应体`；
3. 在 HTTP/1.0 中连接随即关闭；HTTP/1.1 默认开启 `keep-alive` 复用 TCP 连接，但**"复用的只是连接，不是会话"**——每一次交互仍然必须由客户端主动发起请求，服务端绝不会"主动开口"。

```mermaid
sequenceDiagram
    participant C as 客户端
    participant S as 服务端
    C->>S: GET /items/1
    S-->>C: 200 OK {name: "书"}
    Note over C,S: 交互结束，服务端沉默
    C->>S: POST /items {...}
    S-->>C: 201 Created
```

请求报文结构、URL 组成、方法语义（GET/POST/PUT/DELETE）等基础内容在[[RESTful接口设计风格]]里已经详细讲过，这里不再重复。

## 1.2 特点

- **无状态**：每次请求互相独立，服务端默认不记得"你是谁"（靠 Cookie/Session/JWT 补充状态）；
- **客户端主动**：服务端有新消息时没有任何办法直接通知客户端；
- **文本协议、生态极其成熟**：缓存、CDN、负载均衡、网关、认证限流等整套基础设施都是围绕 HTTP 建的（参见[[何为网关]]）。

## 1.3 想让服务端"推送"怎么办？——轮询与长轮询

HTTP 天生不能推送，早期人们发明了两种"曲线救国"方案：

| 方案                             | 做法                                                                                                  | 问题                                                                         |
| -------------------------------- | ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| **短轮询（Polling）**      | 客户端每隔几秒发一次请求问"有新消息吗"                                                                | 大量请求是无效的（答案永远是"没有"），浪费带宽和服务端资源，实时性还差       |
| **长轮询（Long Polling）** | 客户端发请求，服务端**hold 住不回复**，直到有新消息或超时才响应；客户端收到后立刻再发下一次请求 | 实时性尚可，但每条消息都要重新建一次请求，服务端挂着大量阻塞连接，头部开销大 |

这两种方案本质上都是在"模拟推送"，也正是 WebSocket 和 SSE 出现的原因。

## 1.4 优势与劣势

**优势：**

- 简单、无状态，服务端容易水平扩展（任何一台实例都能处理任何请求）；
- 生态无敌：缓存、CDN、代理、网关、监控全都开箱即用；
- 兼容一切客户端：浏览器、curl、手机 App、脚本，无需特殊支持；
- 一次请求一次响应，天然适合"读多写少"的资源型接口。

**劣势：**

- 服务端无法主动推送，实时性差（除非轮询）；
- 每次请求都携带完整头部（Cookie、UA 等），高频小数据场景开销大；
- 不支持二进制流式传输（下载文件除外，那是一次性响应）。

## 1.5 应用场景

- 绝大多数的 CRUD 接口：查询、下单、上传、提交表单；
- 页面静态资源加载、RESTful API（见[[RESTful接口设计风格]]）；
- 对实时性要求不高的数据展示（比如每 30 秒刷新一次的报表，短轮询足矣）。

---

# 第二部分：WebSocket——全双工的长连接

## 2.1 工作原理

WebSocket 是 HTML5 时代推出的**独立于 HTTP 的全双工通信协议**（RFC 6455），但它巧妙地"借 HTTP 的门进屋"：

1. **握手阶段**：客户端发一个特殊的 HTTP 请求，带上 `Upgrade: websocket` 和 `Sec-WebSocket-Key` 头；
2. **协议升级**：服务端同意后返回 `101 Switching Protocols`，这条 TCP 连接就此"改姓"，不再说 HTTP；
3. **数据通信**：双方通过轻量的**帧（Frame）**格式互发消息，**任何一方都可以随时主动发送**，直到某一方关闭连接。

```mermaid
sequenceDiagram
    participant C as 客户端
    participant S as 服务端
    C->>S: GET /ws (Upgrade: websocket)
    S-->>C: 101 Switching Protocols
    Note over C,S: 连接升级，全双工管道打通
    C->>S: 客户端发消息
    S->>C: 服务端主动推送
    S->>C: 服务端主动推送
    C->>S: 客户端发消息
    Note over C,S: ……连接一直保持，直到一方 close
```

关键差异点：

- **全双工**：不像 HTTP 必须"你问我答"，WebSocket 连接上两端地位平等，都能主动开口；
- **头部极小**：握手之后每帧只有 2~14 字节的开销（对比 HTTP 动辄几百字节的头）；
- **有状态长连接**：连接本身就是会话，服务端要为每条连接维护内存资源；
- **URL 方案不同**：`ws://`（明文）和 `wss://`（TLS 加密），默认端口 80/443 与 HTTP 相同，因此能顺利穿过大多数防火墙。

## 2.2 优势与劣势

**优势：**

- 真正的双向实时通信，延迟极低（毫秒级）；
- 单次握手后开销极小，适合高频、小数据量的消息交换；
- 支持文本帧和**二进制帧**，可以传图片、音频、Protobuf 等；
- 浏览器原生支持 `new WebSocket(url)`，各语言也都有成熟客户端库。

**劣势：**

- **服务端复杂度高**：要管理成千上万条长连接的心跳、超时、断线重连、消息广播，通常还需要 Redis Pub/Sub 之类的组件做多实例间的消息路由；
- **有状态，难水平扩展**：用户连在 A 实例上，B 实例想给他发消息必须借助消息总线；
- **基础设施不友好**：部分老旧代理、企业网关、负载均衡器对 `Upgrade` 支持不佳；HTTP 缓存、CDN 完全用不上；
- **断线重连要自己实现**：协议本身不提供自动重连和消息补发（浏览器 EventSource 有，WebSocket 没有）；
- 对"只需要服务端单向推送"的场景来说，双向能力属于杀鸡用牛刀。

## 2.3 应用场景

- **即时聊天**：微信网页版、Slack、Discord；
- **实时协作**：多人在线文档（飞书文档、Figma）、白板；
- **实时行情**：股票、加密货币价格跳动；
- **多人游戏**：帧同步、状态同步；
- **物联网控制台**：设备状态实时上报 + 云端下发指令（双向都需要）。

判断标准很简单：**只要客户端也需要"随时、高频"地向服务端发消息，就用 WebSocket。**

---

# 第三部分：SSE——服务器单向推流

## 3.1 工作原理

SSE（Server-Sent Events，服务器推送事件）没有发明新协议，它就是**一个"一直不结束"的 HTTP 响应**：

1. 客户端发起普通 HTTP GET 请求，带上 `Accept: text/event-stream`；
2. 服务端返回 `Content-Type: text/event-stream`，但**不关闭响应**，而是按约定的文本格式源源不断地写入数据；
3. 客户端逐行解析这个流，每收到一个完整事件就触发一次处理；
4. 直到服务端关闭流，或客户端主动断开。

数据格式是纯文本，每个事件由若干 `字段: 值` 行组成，事件之间用**空行**分隔：

```text
id: 42
event: message
retry: 3000
data: {"token": "你"}

data: {"token": "好"}

event: done
data: [DONE]
```

| 字段              | 含义                                                                            |
| ----------------- | ------------------------------------------------------------------------------- |
| `data`          | 事件正文（必须），多行 `data` 会被拼接                                        |
| `event`         | 事件类型，客户端可按类型分别监听；缺省为 `message`                            |
| `id`            | 事件编号，浏览器断线重连时会通过 `Last-Event-ID` 请求头告诉服务端"我收到哪了" |
| `retry`         | 告诉浏览器重连间隔（毫秒）                                                      |
| 以 `:` 开头的行 | 注释，常用来发心跳保活                                                          |

## 3.2 浏览器原生支持：EventSource

前端使用 SSE 极其简单，浏览器原生 API 自带**断线自动重连**：

```javascript
const es = new EventSource("/sse");
es.onmessage = (e) => console.log("收到:", e.data);
es.addEventListener("done", () => es.close());
es.onerror = () => console.log("断线，浏览器会自动重连");
```

## 3.3 优势与劣势

**优势：**

- **就是 HTTP**：无需协议升级，网关、代理、负载均衡、认证体系全部直接复用；
- **自带断线重连 + 消息续传**（`Last-Event-ID`），这是 WebSocket 没有的；
- 实现简单：服务端就是个流式响应，客户端就是个文本解析；
- 完美契合"服务端 → 客户端"的单向推送场景，尤其是 **AI 大模型的 token 流式输出**（OpenAI、DeepSeek 等 API 的 `stream=true` 模式底层就是 SSE）。

**劣势：**

- **单向**：客户端想说话必须另发 HTTP 请求，不能在同一条连接上回话；
- **只支持 UTF-8 文本**：不能传二进制（要传得先 Base64，开销+33%）；
- 受 HTTP/1.1 浏览器**同域名 6 连接上限**约束，开多个 SSE 标签页可能把连接占满（HTTP/2 多路复用后此问题大幅缓解）；
- 部分代理/网关默认**缓冲响应**，会导致事件"攒一波才吐出来"，需要显式关闭缓冲（见后文"常见坑"）。

## 3.4 应用场景

- **AI 对话流式输出**（当前最火的场景，没有之一）；
- 消息通知、站内信推送；
- 实时日志/构建进度输出（CI 流水线页面、`docker logs -f` 的 Web 版）；
- 股票行情、体育比分等"只需要看、不需要发"的单向实时数据；
- 服务端进度上报：文件转码进度、批量任务执行状态。

---

# 第四部分：三者对比与选型

## 4.1 核心对比表

| 维度                                | HTTP（请求-响应）              | WebSocket                    | SSE                            |
| ----------------------------------- | ------------------------------ | ---------------------------- | ------------------------------ |
| **协议**                      | HTTP                           | 独立协议（借 HTTP 握手升级） | 就是 HTTP（长响应）            |
| **通信方向**                  | 客户端主动，一问一答           | **双向全双工**         | **服务端 → 客户端单向** |
| **服务端能否主动推送**        | ❌（只能靠轮询模拟）           | ✅                           | ✅                             |
| **连接生命周期**              | 一次请求一次响应               | 长连接，直到显式关闭         | 长连接，直到流结束             |
| **数据格式**                  | 任意（文本/二进制）            | 文本帧 + 二进制帧            | 仅 UTF-8 文本                  |
| **消息头部开销**              | 大（每次几百字节）             | 极小（2~14 字节）            | 小（几行文本）                 |
| **自动断线重连**              | 不适用                         | ❌ 需自己实现                | ✅ 浏览器原生支持              |
| **消息续传（Last-Event-ID）** | ❌                             | ❌                           | ✅                             |
| **浏览器原生 API**            | `fetch` / `XMLHttpRequest` | `WebSocket`                | `EventSource`                |
| **过代理/网关/CDN**           | ✅ 完美                        | ⚠️ 需支持 Upgrade          | ✅ 好（需关缓冲）              |
| **服务端实现复杂度**          | 低                             | 高（连接管理、心跳、广播）   | 低~中                          |
| **水平扩展难度**              | 低（无状态）                   | 高（有状态，需消息总线）     | 中                             |
| **典型延迟**                  | 高（取决于轮询间隔）           | 极低                         | 低                             |

## 4.2 相同点

- 三者底层都基于 **TCP**，都可以走 **TLS 加密**（HTTPS / WSS）；
- WebSocket 和 SSE 都复用 HTTP 的端口（80/443）与握手入口，都能利用现有的 Cookie/Token 认证体系；
- 三者都是**应用层协议**，对网络层透明，都能穿过常规防火墙。

## 4.3 选型决策树

```mermaid
graph TD
    A[需要实时通信吗?] -->|不需要, 普通增删改查| B[HTTP ✅]
    A -->|需要| C{客户端需要<br>频繁主动发消息吗?}
    C -->|需要: 聊天/协作/游戏| D[WebSocket ✅]
    C -->|不需要, 只是接收推送| E{需要传二进制吗?}
    E -->|需要: 音视频/Protobuf| D
    E -->|不需要, 纯文本| F[SSE ✅<br>AI流式输出/通知/进度]
```

三条口诀：

1. **能用 HTTP 就用 HTTP**——绝大多数接口根本不需要实时推送；
2. **只推不收选 SSE**——实现最简单、基础设施兼容性最好，还自带重连；
3. **又推又收选 WebSocket**——付出连接管理的复杂度，换取真正的全双工。

> [!tip] 💡 它们不是互斥的
> 真实项目往往三者共存：一个 AI 聊天应用里，"登录、历史记录查询"走 HTTP，"模型流式回答"走 SSE，"多人协同编辑/输入中状态提示"走 WebSocket。按数据流的特点分别选型即可。

---

# 第五部分：三个 Python 实战 demo

下面用三个独立的小 demo 演示每种通信方式的**服务端搭建**与**客户端调用**。三个服务端统一使用 **FastAPI**（异步框架，原生支持 WebSocket 和流式响应，方便横向对比），代码均可直接运行。

## 5.0 环境准备

```bash
# 创建虚拟环境（推荐，参考[[python虚拟环境和三方库管理]]）
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
# source .venv/bin/activate

# 安装依赖
pip install fastapi uvicorn requests websockets
```

| 库                        | 用途                                 |
| ------------------------- | ------------------------------------ |
| `fastapi` + `uvicorn` | 三个 demo 的服务端框架与 ASGI 服务器 |
| `requests`              | HTTP 客户端、SSE 客户端（流式读取）  |
| `websockets`            | WebSocket 客户端                     |

> [!note] ✏️ 运行方式
> 每个 demo 都是"先起服务端，再跑客户端"，两个终端窗口：
>
> ```bash
> # 终端1：启动服务端（以 demo1 为例）
> uvicorn server_http:app --host 127.0.0.1 --port 8000
>
> # 终端2：运行客户端
> python client_http.py
> ```

## 5.1 Demo 1：HTTP——经典请求响应

### 服务端 `server_http.py`

```python
"""HTTP demo：最经典的请求-响应接口"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# 模拟内存数据库
DB: dict[int, dict] = {
    1: {"name": "《网络是怎样连接的》", "price": 59.9},
    2: {"name": "机械键盘", "price": 199.0},
}


class Item(BaseModel):
    """POST 请求体的数据模型，FastAPI 会自动校验"""
    name: str
    price: float


@app.get("/items")
def list_items():
    """查询全部：GET 无请求体，返回 JSON"""
    return {"total": len(DB), "items": list(DB.values())}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    """查询单个：路径参数自动转换为 int"""
    if item_id not in DB:
        raise HTTPException(status_code=404, detail=f"item {item_id} 不存在")
    return {"item_id": item_id, **DB[item_id]}


@app.post("/items", status_code=201)
def create_item(item: Item):
    """新增：请求体自动解析并校验为 Item 对象"""
    new_id = max(DB) + 1
    DB[new_id] = item.model_dump()
    return {"item_id": new_id, **DB[new_id]}
```

启动：

```bash
uvicorn server_http:app --host 127.0.0.1 --port 8000
```

> [!tip] 💡 FastAPI 自带交互式文档
> 启动后浏览器打开 `http://127.0.0.1:8000/docs`，可以直接在 Swagger UI 里点按钮调接口，这是调试 HTTP 服务最快的方式。

### 客户端 `client_http.py`

```python
"""HTTP demo：用 requests 调用接口"""
import requests

BASE = "http://127.0.0.1:8000"

# 1. GET 查询列表
r = requests.get(f"{BASE}/items")
print("GET /items ->", r.status_code, r.json())

# 2. GET 查询单个
r = requests.get(f"{BASE}/items/1")
print("GET /items/1 ->", r.status_code, r.json())

# 3. GET 不存在的资源 -> 404
r = requests.get(f"{BASE}/items/999")
print("GET /items/999 ->", r.status_code, r.json())

# 4. POST 新增：json 参数自动序列化为请求体，
#    并设置 Content-Type: application/json
r = requests.post(f"{BASE}/items", json={"name": "显示器", "price": 1299.0})
print("POST /items ->", r.status_code, r.json())

# 5. 带超时与自定义请求头（生产代码务必设置 timeout）
r = requests.get(
    f"{BASE}/items",
    headers={"Authorization": "Bearer fake-token"},
    timeout=5,
)
print("带 header 的 GET ->", r.status_code)
```

运行输出：

```text
GET /items -> 200 {'total': 2, 'items': [...]}
GET /items/1 -> 200 {'item_id': 1, 'name': '《网络是怎样连接的》', 'price': 59.9}
GET /items/999 -> 404 {'detail': 'item 999 不存在'}
POST /items -> 201 {'item_id': 3, 'name': '显示器', 'price': 1299.0}
带 header 的 GET -> 200
```

**观察要点**：每次调用都是独立的"请求 → 响应"，服务端永远不会主动给客户端发任何东西。

## 5.2 Demo 2：WebSocket——全双工长连接

### 服务端 `server_ws.py`

```python
"""WebSocket demo：全双工通信 + 服务端主动推送"""
import asyncio
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


@app.websocket("/ws/{room}")
async def ws_endpoint(websocket: WebSocket, room: str):
    # 1. 接受握手（FastAPI 内部完成 Upgrade 协商）
    await websocket.accept()
    print(f"[{room}] 客户端已连接")
    try:
        # 2. 循环收发消息，连接一直保持
        while True:
            data = await websocket.receive_text()  # 阻塞等待客户端消息

            if data == "tick":
                # 场景A：客户端触发一轮"服务端主动推送"
                # 推送期间客户端不需要再发任何东西
                for i in range(3):
                    await websocket.send_text(f"服务端推送 {i + 1}/3 @{datetime.now():%H:%M:%S}")
                    await asyncio.sleep(1)
                await websocket.send_text("推送完毕")
            else:
                # 场景B：普通回声
                await websocket.send_text(f"[{room}] 收到：{data}")
    except WebSocketDisconnect:
        # 3. 客户端断开（关闭浏览器、Ctrl+C 等）
        print(f"[{room}] 客户端已断开")
```

启动：

```bash
uvicorn server_ws:app --host 127.0.0.1 --port 8000
```

### 客户端 `client_ws.py`

```python
"""WebSocket demo：用 websockets 库连接并收发消息"""
import asyncio

import websockets


async def main():
    # 注意 URL 方案是 ws://（加密则用 wss://）
    uri = "ws://127.0.0.1:8000/ws/room-1"

    # async with 会在退出时自动关闭连接
    async with websockets.connect(uri) as ws:
        print("已连接，开始对话...\n")

        # 1. 客户端主动发 -> 服务端回（类似 HTTP，但连接不断）
        await ws.send("你好，WebSocket")
        print("服务端:", await ws.recv())

        # 2. 触发服务端"主动推送"：发一次 tick 后，
        #    客户端只做 recv，不再发任何东西，消息也会源源不断到来
        await ws.send("tick")
        while True:
            msg = await ws.recv()
            print("服务端推送:", msg)
            if msg == "推送完毕":
                break

        # 3. 推送结束后连接仍然活着，可以继续对话
        await ws.send("连接还在吗？")
        print("服务端:", await ws.recv())


if __name__ == "__main__":
    asyncio.run(main())
```

运行输出：

```text
已连接，开始对话...

服务端: [room-1] 收到：你好，WebSocket
服务端推送: 服务端推送 1/3 @21:03:11
服务端推送: 服务端推送 2/3 @21:03:12
服务端推送: 服务端推送 3/3 @21:03:13
服务端推送: 推送完毕
服务端: [room-1] 收到：连接还在吗？
```

**观察要点**：

- 全程只有**一条连接**，`tick` 之后的 4 条推送消息全部由服务端主动发出；
- 推送结束后连接不关闭，双方随时可以继续互发——这就是"全双工长连接"；
- 浏览器端等价写法：`const ws = new WebSocket("ws://127.0.0.1:8000/ws/room-1")`，然后监听 `ws.onmessage`。

## 5.3 Demo 3：SSE——服务端单向推流（模拟 AI 流式输出）

这个 demo 直接模拟**大模型逐 token 输出**的场景：服务端把一句话拆开，每 0.1 秒推送一个字符，客户端边收边打印——你在各类 AI 对话产品里看到的"打字机效果"就是这么来的。

### 服务端 `server_sse.py`

```python
"""SSE demo：用 StreamingResponse 实现 text/event-stream 推流"""
import asyncio
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()


async def event_stream():
    """异步生成器：每 yield 一段符合 SSE 格式的文本，客户端就能收到一个事件。
    格式要点：字段行 + 空行(\n\n) 表示一个事件结束。
    """
    answer = "你好，我是通过 SSE 逐字推送的 AI 助手。"
    for i, ch in enumerate(answer):
        # data 里通常放 JSON，方便携带结构化信息
        payload = json.dumps({"token": ch}, ensure_ascii=False)
        yield f"id: {i}\nevent: token\ndata: {payload}\n\n"
        await asyncio.sleep(0.1)  # 模拟模型逐 token 生成

    # 推送一个自定义事件，通知客户端"生成结束"
    yield "event: done\ndata: [DONE]\n\n"


@app.get("/sse")
async def sse_endpoint():
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",   # SSE 的标志性 Content-Type
        headers={
            "Cache-Control": "no-cache",  # 禁止缓存
            "X-Accel-Buffering": "no",    # 告诉 Nginx 不要缓冲（重要！）
        },
    )
```

启动：

```bash
uvicorn server_sse:app --host 127.0.0.1 --port 8000
```

### 客户端 `client_sse.py`（requests 流式读取）

```python
"""SSE demo：requests 以 stream 模式逐行解析事件流"""
import json

import requests

# stream=True：不等整个响应结束，边到边处理
with requests.get("http://127.0.0.1:8000/sse", stream=True, timeout=60) as r:
    r.raise_for_status()

    event = "message"
    # iter_lines 按行迭代；SSE 中空行代表一个事件结束
    for line in r.iter_lines(decode_unicode=True):
        if line is None:
            continue
        if line == "":            # 空行：事件边界
            event = "message"     # 重置事件类型
            continue
        if line.startswith("event:"):
            event = line[len("event:"):].strip()
        elif line.startswith("data:"):
            data = line[len("data:"):].strip()
            if event == "token":
                # 打字机效果：不换行、立即刷新缓冲区
                print(json.loads(data)["token"], end="", flush=True)
            elif event == "done":
                print("\n--- 收到 done 事件，流结束 ---")
                break

# 浏览器端等价写法（自带断线重连）：
#   const es = new EventSource("/sse");
#   es.addEventListener("token", e => {
#       document.getElementById("out").textContent += JSON.parse(e.data).token;
#   });
#   es.addEventListener("done", () => es.close());
```

运行效果（文字逐个蹦出，而不是一次性打印）：

```text
你好，我是通过 SSE 逐字推送的 AI 助手。
--- 收到 done 事件，流结束 ---
```

**观察要点**：

- 客户端只发了**一次** GET 请求，之后所有数据都是服务端顺着这条未关闭的响应推下来的；
- 客户端全程没有"回话"的能力——想跟服务端说话得另发请求，这就是"单向"；
- 事件由 `event:` 区分类型（`token` / `done`），`id:` 供断线重连时续传定位；
- 生产级项目可以直接用 `sseclient-py`、`httpx-sse` 等库省去手写解析，调用 OpenAI 兼容接口时的 `stream=True` 拿到的就是同款 SSE 流。

---

# 常见坑与注意事项

| 坑                             | 说明                                                          | 对策                                                                      |
| ------------------------------ | ------------------------------------------------------------- | ------------------------------------------------------------------------- |
| **代理缓冲吞掉流式响应** | Nginx 等默认缓冲响应，SSE 事件会被"攒着"不下发                | 响应头加 `X-Accel-Buffering: no`；Nginx 配置 `proxy_buffering off;`   |
| **Upgrade 被网关拦截**   | 部分企业代理/老旧 LB 不支持 WebSocket 握手                    | 检查网关配置；或降级为 SSE/长轮询                                         |
| **长连接被中间设备掐断** | 防火墙/NAT 会回收"长时间不说话"的 TCP 连接                    | 定期发心跳：WebSocket 用 ping/pong 帧，SSE 用 `: keepalive\n\n` 注释行  |
| **连接数吃满内存**       | 每条 WS/SSE 连接都占服务端资源，10 万连接不是闹着玩的         | 异步框架（uvicorn/asyncio）、连接上限、多实例 + 消息总线（Redis Pub/Sub） |
| **浏览器 6 连接限制**    | HTTP/1.1 下同域名最多 6 条并发连接，多开 SSE 标签页会互相挤占 | 升级 HTTP/2（多路复用）；或同页面共享一条 SSE 连接再前端分发              |
| **断线重连与消息丢失**   | WebSocket 断开期间的消息不会自动补发                          | WebSocket 需自研"重连 + 拉取离线消息"；SSE 用 `Last-Event-ID` 实现续传  |
| **忘记设超时**           | `requests` 不设 `timeout` 可能永久挂起                    | 普通请求设 `timeout=5`；SSE 流式读取设较大的读超时                      |

---

# 总结

|                      | HTTP             | WebSocket                | SSE                                  |
| -------------------- | ---------------- | ------------------------ | ------------------------------------ |
| **模型**       | 一问一答         | 双向对讲机               | 单向广播电台                         |
| **关键词**     | 无状态、生态成熟 | 全双工、低延迟、重运维   | 就是 HTTP、自带重连、AI 流式输出标配 |
| **一句话选型** | 默认选它         | 客户端也要频繁说话时选它 | 只需要服务端推送时选它               |

最后再压缩成三句话：

1. **HTTP** 是地基：无状态的一问一答撑起了 99% 的 Web 接口，但它天生不会推送；
2. **WebSocket** 是双向管道：一次握手换来全双工长连接，实时性天花板，代价是服务端要为每条连接"负责到底"；
3. **SSE** 是单向水管：不发明新协议，用一个不关闭的 HTTP 响应实现服务端推流，简单、兼容、自带重连，是 AI 时代流式输出的事实标准。

通信方式的演进史，本质上就是一部"**如何让服务端说话更及时，同时让基础设施更省心**"的历史。理解了三者的模型差异，选型时就不会再纠结。

> 延伸阅读：[[何为网关]]（这些流量经过网关时会发生什么）、[[网络那些事儿]]（更底层的协议分层）、[[wireshark+fiddler排查网络故障和接口请求问题]]（抓包观察三种协议的真实报文）。
