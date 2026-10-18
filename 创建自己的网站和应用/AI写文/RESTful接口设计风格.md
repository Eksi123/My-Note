---
date: 2026-10-18
---

# 现代 HTTP 接口设计风格（RESTful API 设计指南）

## 一、HTTP 协议基础

### 1.1 请求报文结构

一个完整的 HTTP 请求由三部分组成：

| 组成部分 | 说明 | 示例 |
|---------|------|------|
| **请求行** | 包含请求方法、URL、HTTP 版本 | `GET /api/users HTTP/1.1` |
| **请求头（Headers）** | 附加的元信息，如认证、内容类型等 | `Authorization: Bearer <token>` |
| **请求体（Body）** | 请求携带的数据 | JSON / 表单数据 |

> [!note] 请求体与请求方法的关系
> - **GET、DELETE**：通常**没有**请求体
> - **POST、PUT、PATCH**：通常**包含**请求体

### 1.2 URL 结构

```
scheme://host:port/path?query#fragment
```

| 部分 | 说明 | 示例 |
|------|------|------|
| scheme | 协议 | `https` |
| host | 域名/IP | `api.example.com` |
| port | 端口号 | `443`（HTTPS 默认） |
| path | 资源路径 | `/api/v1/users` |
| query | 查询参数 | `?page=1&size=10` |
| fragment | 锚点（客户端使用，不发送到服务器） | `#section1` |

---

## 二、HTTP 请求方法（Method）

RESTful 风格的核心思想是：**用 URL 表示资源，用 HTTP 方法表示操作**。

### 2.1 方法语义对照表

| 方法 | 语义 | 幂等 | 安全 | 请求体 | 典型用途 |
|------|------|------|------|--------|---------|
| **GET** | 获取资源 | ✅ | ✅ | ❌ | 查询数据 |
| **POST** | 创建资源 | ❌ | ❌ | ✅ | 新建数据 |
| **PUT** | 全量替换资源 | ✅ | ❌ | ✅ | 整体更新 |
| **PATCH** | 部分更新资源 | ❌ | ❌ | ✅ | 局部更新 |
| **DELETE** | 删除资源 | ✅ | ❌ | ❌ | 删除数据 |
| **HEAD** | 获取资源头部 | ✅ | ✅ | ❌ | 探测资源是否存在 |
| **OPTIONS** | 获取支持的方法 | ✅ | ✅ | ❌ | CORS 预检请求 |

> [!tip] 幂等与安全
> - **幂等**：同一请求执行多次，效果与执行一次相同（GET、PUT、DELETE）
> - **安全**：请求不会修改服务器状态（GET、HEAD、OPTIONS）

### 2.2 CRUD 与 HTTP 方法映射

| 操作 | SQL | HTTP 方法 | URL 示例 |
|------|-----|----------|----------|
| 创建 | INSERT | POST | `/api/v1/users` |
| 查询（列表） | SELECT | GET | `/api/v1/users` |
| 查询（单个） | SELECT | GET | `/api/v1/users/123` |
| 全量更新 | UPDATE | PUT | `/api/v1/users/123` |
| 部分更新 | UPDATE | PATCH | `/api/v1/users/123` |
| 删除 | DELETE | DELETE | `/api/v1/users/123` |

---

## 三、HTTP 响应状态码

### 3.1 状态码分类

| 类别 | 范围 | 含义 | 使用场景 |
|------|------|------|---------|
| **1xx** | 100-199 | 信息性 | 请求正在处理（如 100 Continue） |
| **2xx** | 200-299 | 成功 | 请求被成功处理 |
| **3xx** | 300-399 | 重定向 | 需要进一步操作 |
| **4xx** | 400-499 | 客户端错误 | 请求本身有问题 |
| **5xx** | 500-599 | 服务器错误 | 服务端处理出错 |

### 3.2 常用状态码详解

#### 2xx 成功

| 状态码 | 名称 | 说明 | 典型场景 |
|--------|------|------|---------|
| **200** | OK | 请求成功并返回数据 | GET、PUT、PATCH、DELETE 成功 |
| **201** | Created | 资源创建成功 | POST 创建成功 |
| **204** | No Content | 成功但无返回内容 | DELETE 成功、无需返回数据的操作 |
| **206** | Partial Content | 返回部分资源 | 断点续传、Range 请求 |

#### 3xx 重定向

| 状态码 | 名称 | 说明 |
|--------|------|------|
| **301** | Moved Permanently | 资源**永久**移动到新的 URL |
| **302** | Found | 资源**临时**移动到新的 URL |
| **303** | See Other | 资源在另一 URL，应使用 GET 获取 |
| **304** | Not Modified | 条件请求未满足，客户端可使用缓存 |
| **307** | Temporary Redirect | 类似 302，但**不改变**请求方法 |
| **308** | Permanent Redirect | 类似 301，但**不改变**请求方法 |

#### 4xx 客户端错误

| 状态码 | 名称 | 说明 | 典型场景 |
|--------|------|------|---------|
| **400** | Bad Request | 请求语法错误或参数无效 | 参数校验失败 |
| **401** | Unauthorized | 未认证或认证失效 | Token 过期/缺失 |
| **403** | Forbidden | 已认证但无权限 | 角色权限不足 |
| **404** | Not Found | 资源不存在 | URL 路径错误 |
| **405** | Method Not Allowed | 请求方法不被允许 | 对只读资源执行 POST |
| **409** | Conflict | 资源冲突 | 重复创建、并发冲突 |
| **415** | Unsupported Media Type | 不支持的请求内容类型 | Content-Type 不正确 |
| **422** | Unprocessable Entity | 请求格式正确但语义错误 | 业务规则校验失败 |
| **429** | Too Many Requests | 请求频率过高 | 触发限流 |

#### 5xx 服务器错误

| 状态码 | 名称 | 说明 |
|--------|------|------|
| **500** | Internal Server Error | 服务器内部错误（代码异常） |
| **502** | Bad Gateway | 网关/代理上游服务返回错误 |
| **503** | Service Unavailable | 服务暂时不可用（维护/过载） |
| **504** | Gateway Timeout | 网关/代理上游服务超时 |

### 3.3 各操作推荐返回状态码

| 操作 | 成功 | 失败 |
|------|------|------|
| GET | 200 | 404 |
| POST | 201 | 400 / 409 / 422 |
| PUT | 200 | 400 / 404 / 409 |
| PATCH | 200 | 400 / 404 / 422 |
| DELETE | 204 | 404 |

---

## 四、RESTful URL 设计规范

### 4.1 核心原则

1. **URL 表示资源，不表示操作**
2. **使用名词，不用动词**
3. **使用复数形式**
4. **层级关系清晰**
5. **全小写，用连字符分隔**

### 4.2 正确 vs 错误示例

| ❌ 错误设计 | ✅ 正确设计 | 说明 |
|------------|-----------|------|
| `/getUsers` | `GET /users` | URL 不含动词 |
| `/createUser` | `POST /users` | 用方法区分操作 |
| `/deleteUser/123` | `DELETE /users/123` | 同上 |
| `/user` (列表) | `/users` | 使用复数 |
| `/get_user_info` | `GET /users/123` | 不用下划线，不用动词 |
| `/users/123/get_friends` | `GET /users/123/friends` | 子资源直接嵌套 |
| `/UserManagement` | `/users` | 全小写 |
| `/api/v1/userProfile` | `/api/v1/user-profiles` | 用连字符分隔 |

### 4.3 资源嵌套

```
# 获取用户 123 的所有订单
GET /users/123/orders

# 获取用户 123 的第 456 号订单
GET /users/123/orders/456

# 获取第 456 号订单的所有商品
GET /users/123/orders/456/items
```

> [!warning] 嵌套层级控制
> 建议**不超过 2 层**嵌套。过深的嵌套会导致 URL 冗长且难以维护。
> 对于独立可寻址的资源，可直接用顶层路径：`/orders/456` 而非 `/users/123/orders/456`

### 4.4 API 版本管理

| 方式 | 示例 | 优缺点 |
|------|------|--------|
| **URL 路径版本**（推荐） | `/api/v1/users` | 直观，易路由 |
| 请求头版本 | `Accept: application/vnd.api.v1+json` | 灵活但不够直观 |
| 查询参数版本 | `/api/users?version=1` | 简单但不规范 |

---

## 五、请求与响应设计

### 5.1 常用请求头

| Header | 说明 | 示例 |
|--------|------|------|
| `Content-Type` | 请求体数据格式 | `application/json` |
| `Accept` | 期望的响应格式 | `application/json` |
| `Authorization` | 认证信息 | `Bearer <token>` |
| `Accept-Language` | 期望的语言 | `zh-CN` |
| `If-None-Match` | 条件请求（ETag） | `"abc123"` |
| `If-Modified-Since` | 条件请求（时间） | `Thu, 01 Jan 2026 00:00:00 GMT` |

### 5.2 常用响应头

| Header | 说明 | 示例 |
|--------|------|------|
| `Content-Type` | 响应体数据格式 | `application/json; charset=utf-8` |
| `Location` | 新创建资源的 URL | `/api/v1/users/123` |
| `ETag` | 资源版本标识 | `"abc123"` |
| `Cache-Control` | 缓存策略 | `max-age=3600, public` |
| `X-Request-Id` | 请求追踪 ID | `550e8400-e29b` |
| `X-RateLimit-Limit` | 限流上限 | `100` |
| `X-RateLimit-Remaining` | 剩余可用次数 | `95` |

### 5.3 统一响应格式

推荐所有接口返回统一的 JSON 结构：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 123,
    "name": "张三",
    "email": "zhangsan@example.com"
  }
}
```

**错误响应：**

```json
{
  "code": 40001,
  "message": "参数校验失败",
  "errors": [
    {
      "field": "email",
      "message": "邮箱格式不正确"
    }
  ],
  "data": null
}
```

### 5.4 分页设计

#### 基于偏移量的分页（Offset Pagination）

```
GET /api/v1/users?page=1&size=20
```

响应：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [...],
    "pagination": {
      "page": 1,
      "size": 20,
      "total": 150,
      "total_pages": 8
    }
  }
}
```

#### 基于游标的分页（Cursor Pagination）

适用于大数据量或实时数据流：

```
GET /api/v1/users?cursor=eyJpZCI6MTAwfQ&limit=20
```

响应：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [...],
    "next_cursor": "eyJpZCI6MTIwfQ",
    "has_more": true
  }
}
```

### 5.5 过滤、排序与搜索

```
# 过滤
GET /api/v1/users?status=active&role=admin

# 排序（字段前加 - 表示降序）
GET /api/v1/users?sort=-created_at,name

# 搜索
GET /api/v1/users?q=张三

# 字段选择（减少数据传输）
GET /api/v1/users?fields=id,name,email

# 组合使用
GET /api/v1/users?status=active&sort=-created_at&page=1&size=20&fields=id,name
```

---

## 六、认证与安全

### 6.1 认证方式

| 方式 | 说明 | 适用场景 |
|------|------|---------|
| **Bearer Token（JWT）** | `Authorization: Bearer <token>` | 前后端分离应用 |
| **API Key** | `X-API-Key: <key>` 或查询参数 | 第三方服务调用 |
| **OAuth 2.0** | 授权码/客户端凭证等 | 第三方授权登录 |
| **Basic Auth** | `Authorization: Basic <base64>` | 内部服务间简单认证 |
| **Session + Cookie** | `Cookie: session_id=xxx` | 传统 Web 应用 |

### 6.2 安全最佳实践

1. **强制 HTTPS**：所有 API 必须通过 HTTPS 传输
2. **CORS 配置**：合理配置跨域策略，不使用 `*` 通配
3. **限流（Rate Limiting）**：防止接口被滥用
4. **输入校验**：所有输入参数必须校验和过滤
5. **敏感数据脱敏**：密码、手机号等不直接返回
6. **日志审计**：记录关键操作日志，但不记录敏感信息
7. **防止信息泄露**：错误响应不暴露堆栈和内部信息

---

## 七、高级设计模式

### 7.1 批量操作

```
# 批量删除
POST /api/v1/users/batch-delete
Body: { "ids": [1, 2, 3] }

# 批量更新
PATCH /api/v1/users/batch
Body: [
  { "id": 1, "status": "active" },
  { "id": 2, "status": "inactive" }
]
```

### 7.2 幂等设计

| 方法 | 天然幂等 | 实现方式 |
|------|---------|---------|
| GET | ✅ | 无需额外处理 |
| PUT | ✅ | 全量替换，多次执行结果一致 |
| DELETE | ✅ | 删除不存在的资源返回 204（而非 404） |
| POST | ❌ | 使用**幂等键**（Idempotency-Key） |

幂等键用法：

```
POST /api/v1/payments
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
Body: { "amount": 100, "currency": "CNY" }
```

### 7.3 HATEOAS（超媒体驱动）

在响应中包含相关资源的链接，让客户端可以发现可用操作：

```json
{
  "id": 123,
  "name": "张三",
  "status": "active",
  "_links": {
    "self": { "href": "/api/v1/users/123" },
    "orders": { "href": "/api/v1/users/123/orders" },
    "deactivate": {
      "href": "/api/v1/users/123",
      "method": "PATCH",
      "body": { "status": "inactive" }
    }
  }
}
```

### 7.4 异步任务与长时操作

对于耗时操作，返回 202 Accepted 并轮询结果：

```
# 发起异步任务
POST /api/v1/reports/generate
→ 202 Accepted
{
  "task_id": "abc123",
  "status": "processing",
  "poll_url": "/api/v1/tasks/abc123"
}

# 轮询任务状态
GET /api/v1/tasks/abc123
→ 200 OK
{
  "task_id": "abc123",
  "status": "completed",
  "result_url": "/api/v1/reports/xyz789"
}
```

### 7.5 Webhook 回调

```
# 注册 Webhook
POST /api/v1/webhooks
{
  "url": "https://your-app.com/callback",
  "events": ["order.created", "order.paid"],
  "secret": "whsec_xxx"
}
```

---

## 八、接口文档与规范

### 8.1 文档工具

| 工具 | 说明 |
|------|------|
| **OpenAPI / Swagger** | API 规范和文档生成标准 |
| **Postman** | API 调试和文档平台 |
| **Apifox** | 国产 API 一体化平台 |
| **Redoc** | 美观的 OpenAPI 文档渲染 |

### 8.2 命名规范

| 项目 | 规范 | 示例 |
|------|------|------|
| URL 路径 | 小写 + 连字符 | `/user-profiles` |
| JSON 字段 | 驼峰（camelCase）或下划线（snake_case） | `createdAt` / `created_at` |
| 查询参数 | 小写 | `?sort=-created_at` |
| 布尔字段 | `is_`、`has_`、`can_` 前缀 | `is_active`、`has_permission` |
| 时间字段 | ISO 8601 格式 | `2026-10-18T15:28:31+08:00` |
| 枚举值 | 大写或下划线小写 | `ACTIVE` / `IN_PROGRESS` |

### 8.3 设计检查清单

- [ ] URL 使用名词复数，不含动词
- [ ] 正确使用 HTTP 方法语义
- [ ] 返回正确的状态码
- [ ] 统一响应格式
- [ ] 支持分页、过滤、排序
- [ ] 接口有版本管理
- [ ] 错误信息清晰有用
- [ ] 认证和权限控制完备
- [ ] 支持 CORS
- [ ] 有限流保护
- [ ] 敏感数据脱敏
- [ ] 有完整的 API 文档

---

## 九、完整示例：用户管理 API

```
# 用户列表
GET    /api/v1/users?page=1&size=20&status=active

# 获取单个用户
GET    /api/v1/users/123

# 创建用户
POST   /api/v1/users
Body:  { "name": "张三", "email": "zhangsan@example.com" }
→ 201 Created + Location: /api/v1/users/123

# 全量更新
PUT    /api/v1/users/123
Body:  { "name": "张三", "email": "new@example.com", "status": "active" }

# 部分更新
PATCH  /api/v1/users/123
Body:  { "email": "new@example.com" }

# 删除用户
DELETE /api/v1/users/123
→ 204 No Content

# 获取用户的订单
GET    /api/v1/users/123/orders

# 批量操作
POST   /api/v1/users/batch-delete
Body:  { "ids": [1, 2, 3] }
```

---

> [!summary] 核心要点
> 1. **资源导向**：URL 是名词，HTTP 方法是动词
> 2. **语义化**：正确使用状态码和方法语义
> 3. **一致性**：统一的响应格式和命名规范
> 4. **安全性**：HTTPS + 认证 + 限流 + 输入校验
> 5. **可扩展**：版本管理 + 分页 + 过滤 + HATEOAS