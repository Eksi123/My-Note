# Vue FastAPI Admin 项目开发手册

项目地址：[gitee.com/Eksi/vue-fast-api](https://gitee.com/Eksi/vue-fast-api)

## 目录

1. [项目简介](#一项目简介)
2. [技术要求](#二技术要求)
3. [项目大纲（目录结构）](#三项目大纲目录结构)
4. [项目框架设计](#四项目框架设计)
5. [底层细节实现](#五底层细节实现)
6. [前后端接口契约](#六前后端接口契约)
7. [二次开发实操指南](#七二次开发实操指南)
8. [部署方案](#八部署方案)
9. [项目开发计划](#九项目开发计划)
10. [附录：常见问题与排错](#十附录常见问题与排错)

---

## 一、项目简介

### 1.1 项目定位

**Vue FastAPI Admin** 是一个基于 **FastAPI（后端） + Vue3（前端） + Naive UI（组件库）** 的现代化**前后端分离**后台管理开发平台。它把中小型管理系统中最通用、最繁琐的「地基工程」一次性做完：

- **RBAC 权限模型**：用户 → 角色 → 菜单/API 的多对多授权体系
- **后端驱动的动态路由**：菜单数据存数据库，前端运行时生成路由表
- **JWT 无状态鉴权**：登录签发 Token，请求头携带 Token 完成身份识别
- **接口级 + 按钮级双重权限控制**：后端拦截非法请求，前端隐藏无权按钮
- **操作审计日志**：中间件自动记录请求参数、响应体、耗时、操作人

它的价值在于「**拿来即用**」：既可作为生产项目的脚手架直接二次开发，也可作为学习 FastAPI + Vue3 全栈架构的参考实现。

### 1.2 核心特性

| 特性           | 实现方式                                                    | 关键文件                                                        |
| -------------- | ----------------------------------------------------------- | --------------------------------------------------------------- |
| 全异步技术栈   | FastAPI + Tortoise ORM + uvicorn，IO 全程`async/await`    | [app/__init__.py](app/__init__.py)                         |
| 动态路由       | 后端返回菜单树，前端`import.meta.glob` 映射组件           | [permission/index.js](web/src/store/modules/permission/index.js) |
| JWT 鉴权       | PyJWT HS256 签发/校验，Token 存 localStorage                | [jwt_utils.py](app/utils/jwt_utils.py)                           |
| 接口级权限     | FastAPI`Depends` 依赖注入 + `(method, path)` 白名单比对 | [dependency.py](app/core/dependency.py)                          |
| 按钮级权限     | 自定义指令`v-permission`，无权则移除 DOM 节点             | [permission.js](web/src/directives/permission.js)                |
| API 元数据自举 | 启动时反射`app.routes` 自动同步 API 表                    | [api.py](app/controllers/api.py)                                 |
| 审计日志       | Starlette 中间件重建`body_iterator` 抓取响应体            | [middlewares.py](app/core/middlewares.py)                        |
| 泛型 CRUD      | Python`Generic` 泛型基类，一行代码接入增删改查            | [crud.py](app/core/crud.py)                                      |
| 数据库迁移     | Aerich（Tortoise ORM 官方迁移工具）                         | `Makefile` 中 `migrate`/`upgrade`                         |
| 原子化 CSS     | UnoCSS attributify 模式，`mt-30 flex-col` 直接写在标签上  | [unocss.config.js](web/unocss.config.js)                         |
| 国际化         | vue-i18n，中/英双语，语言偏好持久化                         | [i18n/index.js](web/i18n/index.js)                               |
| 暗黑模式       | `@vueuse/core` 的 `useDark` + Naive UI `darkTheme`    | [app/index.js](web/src/store/modules/app/index.js)               |
| 容器化部署     | 多阶段 Dockerfile（Node 构建 + Python 运行 + Nginx 反代）   | [Dockerfile](Dockerfile)                                         |

### 1.3 技术选型理由

**为什么是 FastAPI 而不是 Flask / Django？**

| 维度     | FastAPI                                      | Flask                    | Django                      |
| -------- | -------------------------------------------- | ------------------------ | --------------------------- |
| 异步支持 | 原生`async/await`（基于 Starlette + ASGI） | 需扩展，同步阻塞模型     | 3.1+ 部分支持，ORM 仍偏同步 |
| 类型校验 | Pydantic 自动校验请求体，声明即文档          | 需手写或引入 marshmallow | 需 DRF Serializer           |
| API 文档 | 自动生成 Swagger UI（`/docs`）与 ReDoc     | 需 flask-restx 等插件    | 需 drf-spectacular          |
| 依赖注入 | `Depends()` 一等公民，天然适合做鉴权链     | 无原生支持               | 中间件较笨重                |
| 性能     | ASGI + uvloop，接近 Go/Node 量级             | WSGI，中等               | WSGI，中等                  |

本项目大量利用了两个 FastAPI 的独有能力：

1. **`Depends` 依赖注入做鉴权**——`DependAuth` / `DependPermission` 可以挂在路由级（`include_router(dependencies=[...])`）或接口级（`@router.get(dependencies=[...])`），代码零侵入。
2. **路由元信息反射**——`app.routes` 中每个 `APIRoute` 都携带 `path_format`、`methods`、`summary`、`tags`、`dependencies`，使得「API 清单」可以**自动从代码中采集**，无需人工维护一张接口表。这是本项目 `refresh_api()` 的实现基础，也是 Django/Flask 难以优雅复刻的设计。

**为什么是 Vue3 + Naive UI + Vite？**

- **Vue3 Composition API + `<script setup>`**：逻辑按功能聚合而非按选项拆散，配合 `unplugin-auto-import` 自动导入 `ref/computed/watch`，模板中无需手写 import。
- **Naive UI**：TypeScript 编写、Tree Shaking 友好、主题通过 `theme-overrides` 纯 JSON 配置，且提供 `n-config-provider` 的 Provider 嵌套体系（LoadingBar / Dialog / Notification / Message），便于把消息 API 挂到 `window` 上全局调用。
- **Vite**：基于 ESM 的按需编译，冷启动毫秒级；`import.meta.glob` 提供了「约定式路由」所需的文件扫描能力。
- **Pinia**：Vue 官方推荐状态库，相比 Vuex 去掉了 mutation，`defineStore` 的 options 风格与 getters/actions 更贴近直觉，且天然支持 TS 推导。

### 1.4 功能清单

| 模块     | 功能点                                                    | 前端页面                                                                         | 后端路由前缀         |
| -------- | --------------------------------------------------------- | -------------------------------------------------------------------------------- | -------------------- |
| 认证     | 登录签发 Token、获取用户信息、修改密码                    | [login](web/src/views/login/index.vue)、[profile](web/src/views/profile/index.vue) | `/api/v1/base`     |
| 工作台   | 首页统计卡片、问候语                                      | [workbench](web/src/views/workbench/index.vue)                                    | —                   |
| 用户管理 | 列表分页/搜索、增删改、角色绑定、部门绑定、重置密码、启停 | [system/user](web/src/views/system/user/index.vue)                                | `/api/v1/user`     |
| 角色管理 | 列表、增删改、菜单权限树、API 权限树                      | [system/role](web/src/views/system/role/index.vue)                                | `/api/v1/role`     |
| 菜单管理 | 树形列表、增删改、图标选择器、目录/菜单类型               | [system/menu](web/src/views/system/menu/index.vue)                                | `/api/v1/menu`     |
| API 管理 | 列表、增删改、**一键刷新（从代码同步）**            | [system/api](web/src/views/system/api/index.vue)                                  | `/api/v1/api`      |
| 部门管理 | 树形结构、闭包表维护、软删除                              | [system/dept](web/src/views/system/dept/index.vue)                                | `/api/v1/dept`     |
| 审计日志 | 多条件查询、请求参数/响应体查看                           | [system/auditlog](web/src/views/system/auditlog/index.vue)                        | `/api/v1/auditlog` |
| 系统     | 多标签页、面包屑、全屏、暗黑模式、语言切换、KeepAlive     | [layout](web/src/layout/index.vue)                                                | —                   |

### 1.5 默认账号

| 项              | 值                                                                 |
| --------------- | ------------------------------------------------------------------ |
| 用户名          | `admin`                                                          |
| 密码            | `123456`                                                         |
| 超级管理员标记  | `is_superuser = True`（跳过所有权限校验）                        |
| 后端服务地址    | `http://localhost:9999`                                          |
| Swagger 文档    | `http://localhost:9999/docs`                                     |
| 前端开发地址    | `http://localhost:3100`                                          |
| Docker 部署地址 | `http://localhost:9999`（容器内 Nginx 监听 80，映射到宿主 9999） |

---

## 二、技术要求

### 2.1 运行环境

| 组件    | 版本要求           | 必需性   | 说明                                                                    |
| ------- | ------------------ | -------- | ----------------------------------------------------------------------- |
| Python  | **>= 3.11**  | 必需     | 项目使用`StrEnum`（3.11+）、`X \| None` 联合类型语法，低版本无法运行 |
| Node.js | **>= 18.12** | 前端必需 | Vite 4 要求；Dockerfile 使用`node:18.12.0-alpine3.16`                 |
| pnpm    | 最新               | 推荐     | README 推荐 pnpm；`npm i` 亦可                                        |
| uv      | 最新               | 推荐     | Python 依赖管理，`uv add pyproject.toml`                              |
| Docker  | >= 17.05           | 可选     | 需要多阶段构建支持（`FROM ... AS web`）                               |
| Nginx   | 任意稳定版         | 生产可选 | 容器内已内置；裸机部署需自行配置                                        |
| Git     | 任意               | 必需     | `Makefile` 中 `GIT_REVISION` 依赖                                   |

> ⚠️ **数据库无需预装**：默认使用 SQLite（`db.sqlite3`，首次启动自动创建）。切换 MySQL/PostgreSQL 需额外安装驱动，见 [5.1.4 数据库配置](#514-数据库与-orm-配置)。

### 2.2 后端依赖清单

完整锁定版本见 [requirements.txt](requirements.txt) 与 [pyproject.toml](pyproject.toml)。核心依赖：

| 依赖                       | 版本             | 分类        | 用途                                                            |
| -------------------------- | ---------------- | ----------- | --------------------------------------------------------------- |
| `fastapi`                | 0.111.0          | Web 框架    | 路由、依赖注入、OpenAPI 生成                                    |
| `starlette`              | 0.37.2           | Web 框架    | FastAPI 底层，中间件基类来源                                    |
| `uvicorn`                | 0.34.0           | ASGI 服务器 | 运行 FastAPI 应用，`reload=True` 热重载                       |
| `uvloop`                 | 0.21.0           | 性能        | 高性能事件循环（`sys_platform != 'win32'`，Windows 自动跳过） |
| `tortoise-orm`           | 0.23.0           | ORM         | 异步 ORM，Django 风格 API                                       |
| `aerich`                 | 0.8.1            | 迁移        | Tortoise ORM 官方迁移工具（类比 Alembic）                       |
| `aiosqlite`              | 0.20.0           | 数据库驱动  | SQLite 异步驱动                                                 |
| `pypika-tortoise`        | 0.3.2            | SQL 构建    | Tortoise 的查询构建器                                           |
| `pydantic`               | 2.10.5           | 数据校验    | Schema 定义、请求/响应序列化                                    |
| `pydantic-core`          | 2.27.2           | 数据校验    | Pydantic v2 的 Rust 内核                                        |
| `pydantic-settings`      | 2.7.1            | 配置        | `BaseSettings`，支持环境变量覆盖                              |
| `email-validator`        | 2.2.0            | 数据校验    | 支撑`EmailStr` 类型                                           |
| `pyjwt`                  | 2.10.1           | 安全        | JWT 编解码                                                      |
| `passlib`                | 1.7.4            | 安全        | 密码哈希上下文`CryptContext`                                  |
| `argon2-cffi`            | 23.1.0           | 安全        | Argon2 哈希算法实现                                             |
| `python-multipart`       | 0.0.20           | Web         | 表单/文件上传解析                                               |
| `loguru`                 | 0.7.3            | 日志        | 结构化日志                                                      |
| `orjson` / `ujson`     | 3.10.14 / 5.10.0 | 性能        | 高速 JSON 序列化                                                |
| `httpx`                  | 0.28.1           | 工具        | 异步 HTTP 客户端（测试/外部调用）                               |
| `typer` / `asyncclick` | 0.15.1 / 8.1.8   | CLI         | Aerich 命令行依赖                                               |
| `black`                  | 24.10.0          | 代码规范    | 格式化，`line-length = 120`                                   |
| `isort`                  | 5.13.2           | 代码规范    | import 排序，`--profile black`                                |
| `ruff`                   | 0.9.1            | 代码规范    | Lint，`line-length = 120`，忽略 `F403/F405`（星号导入）     |

### 2.3 前端依赖清单

完整清单见 [web/package.json](web/package.json)。核心依赖：

| 依赖                                    | 版本              | 分类     | 用途                                                 |
| --------------------------------------- | ----------------- | -------- | ---------------------------------------------------- |
| `vue`                                 | ^3.3.4            | 框架     | 核心，Composition API +`<script setup>`            |
| `vue-router`                          | ^4.2.4            | 路由     | 动态路由、路由守卫                                   |
| `pinia`                               | ^2.1.6            | 状态管理 | 4 个 store：app / user / permission / tags           |
| `naive-ui`                            | ^2.34.4           | UI 库    | 全套组件（表格、树、抽屉、模态框…）                 |
| `axios`                               | ^1.4.0            | HTTP     | 请求封装 + 双向拦截器                                |
| `unocss`                              | ^0.55.0           | CSS 引擎 | 原子化 + attributify 属性化写法                      |
| `@vueuse/core`                        | ^10.3.0           | 工具库   | `useDark`、`useBreakpoints`、`useCssVar`       |
| `vue-i18n`                            | 9                 | 国际化   | 中英双语                                             |
| `dayjs`                               | ^1.11.9           | 日期     | 时间格式化                                           |
| `lodash-es`                           | ^4.17.21          | 工具     | `kebabCase` 等                                     |
| `@iconify/vue` + `@iconify/json`    | ^4.1.1 / ^2.2.228 | 图标     | 十万级图标集，按名引用                               |
| `unplugin-auto-import`                | ^0.16.6           | 构建插件 | 自动导入`vue`/`vue-router` API                   |
| `unplugin-vue-components`             | ^0.25.1           | 构建插件 | Naive UI 组件按需自动注册                            |
| `unplugin-icons`                      | ^0.16.5           | 构建插件 | 图标即组件，支持本地 SVG 集合                        |
| `vite-plugin-svg-icons`               | ^2.0.1            | 构建插件 | SVG Sprite（`symbolId: icon-custom-[dir]-[name]`） |
| `vite-plugin-html`                    | ^3.2.0            | 构建插件 | `index.html` 模板变量注入（`<%= title %>`）      |
| `vite-plugin-compression`             | ^0.5.1            | 构建插件 | 产物 gzip 压缩                                       |
| `rollup-plugin-visualizer`            | ^5.9.2            | 构建插件 | 构建产物体积分析（自动打开`stats.html`）           |
| `eslint` + `@zclzone/eslint-config` | ^8.46.0           | 规范     | Lint，继承`@zclzone` + `@unocss`                 |
| `sass`                                | ^1.65.1           | 样式     | `global.scss` 编译                                 |
| `vite`                                | ^4.4.6            | 构建工具 | 开发服务器 + 打包                                    |

### 2.4 工程化规范约定

**后端**（配置在 [pyproject.toml](pyproject.toml)）：

```toml
[tool.black]
line-length = 120
target-version = ["py310", "py311"]

[tool.ruff]
line-length = 120
lint.ignore = ["F403", "F405"]   # 允许 `from x import *` 星号导入

[tool.aerich]
tortoise_orm = "app.settings.TORTOISE_ORM"
location = "./migrations"
src_folder = "./."
```

对应 `Makefile` 目标：`make format`（black + isort）、`make lint`（ruff）、`make check`（格式检查 + lint）。

**前端**（配置在 [.prettierrc.json](web/.prettierrc.json)）：

```json
{ "printWidth": 100, "singleQuote": true, "semi": false, "endOfLine": "lf" }
```

- **无分号**、**单引号**、**行宽 100**、**LF 换行**
- ESLint 通过 [.eslint-global-variables.json](web/.eslint-global-variables.json) 声明全局变量：一类是 `unplugin-auto-import` 自动注入的 Vue API（`ref`、`computed`、`watch`、`useRouter`…），一类是挂到 `window` 的 Naive UI 工具（`$message`、`$dialog`、`$loadingBar`、`$notification`）。**新增全局变量必须同步到此文件**，否则 lint 报 `no-undef`。
- `lint-staged` 配置在 `package.json` 中，对 `*.{js,vue}` 执行 eslint。

**提交前自检命令**：

```bash
# 后端
make check          # black --check + isort --check + ruff
# 前端
cd web && pnpm lint # eslint --ext .js,.vue .
```

---

## 三、项目大纲（目录结构）

### 3.1 顶层结构

```
Vue-Fastapi-Admin/
├── app/                    # 【后端】FastAPI 应用主体
├── web/                    # 【前端】Vue3 应用主体
├── deploy/                 # 部署资源（Nginx 配置、容器启动脚本、README 配图）
├── .vscode/                # 编辑器配置（Python 环境管理器指定为 conda）
├── run.py                  # 后端启动入口（uvicorn）
├── pyproject.toml          # 后端项目元数据 + 依赖 + 工具配置
├── requirements.txt        # 后端依赖锁定清单（pip 用）
├── uv.lock                 # 后端依赖锁定清单（uv 用，145KB）
├── Makefile                # 后端开发命令集（install/run/check/lint/format/test/migrate/upgrade/clean-db）
├── Dockerfile              # 多阶段镜像构建
├── .dockerignore           # 仅排除 web/node_modules
├── .gitignore              # 排除 __pycache__/venv/migrations/db.sqlite3* 等
├── .gitattributes          # *.html linguist-language=python（修正 GitHub 语言统计）
├── README.md / README-en.md
├── LICENSE                 # MIT
└── 开发手册.md              # 本文档
```

> 📌 **注意**：`migrations/` 被 `.gitignore` 排除，仓库中**不含迁移文件**。首次启动由 `init_db()` 自动执行 `aerich init_db` 生成基线，因此新环境无需手动迁移。这也是 `init_db()` 中要处理 `FileExistsError` 与 `AttributeError` 的原因（详见 [5.2.9](#529-数据库迁移与初始化数据)）。

### 3.2 后端目录（app/）

```
app/
├── __init__.py             # 【核心】create_app() 工厂 + lifespan 生命周期 + 全局 app 实例
│
├── api/                    # 【路由层】只做「HTTP 协议适配」，不写业务逻辑
│   ├── __init__.py         #   api_router（挂载 /v1）
│   └── v1/
│       ├── __init__.py     #   v1_router：7 个子路由 + 权限依赖挂载
│       ├── base/           #   基础模块：登录、用户信息、菜单、API 清单、改密
│       │   ├── __init__.py #     tags=["基础模块"]
│       │   └── base.py     #     5 个接口
│       ├── users/          #   用户模块：list/get/create/update/delete/reset_password
│       ├── roles/          #   角色模块：list/get/create/update/delete + authorized(GET/POST)
│       ├── menus/          #   菜单模块：list(树形)/get/create/update/delete
│       ├── apis/           #   API 模块：list/get/create/update/delete + refresh
│       ├── depts/          #   部门模块：list(树形)/get/create/update/delete
│       └── auditlog/       #   审计日志模块：list（仅查询，多条件 + 时间范围）
│
├── controllers/            # 【业务逻辑层】继承 CRUDBase，承载领域逻辑
│   ├── __init__.py         #   仅显式导出 role_controller / user_controller
│   ├── user.py             #   认证、密码哈希、角色绑定、重置密码、最后登录时间
│   ├── role.py             #   重名检查、菜单/API 授权（先 clear 再逐个 add）
│   ├── menu.py             #   按 path 查菜单
│   ├── api.py              #   ★ refresh_api()：反射 app.routes 同步 API 表
│   └── dept.py             #   部门树构建、闭包表维护、软删除、@atomic 事务
│
├── core/                   # 【框架核心】与业务无关的基础设施
│   ├── init_app.py         #   ★ 中间件装配、异常注册、路由注册、数据初始化（5 个 init_*）
│   ├── middlewares.py      #   ★ SimpleBaseMiddleware 基类 + 后台任务中间件 + 审计日志中间件
│   ├── dependency.py       #   ★ AuthControl（JWT 校验）+ PermissionControl（RBAC 校验）
│   ├── crud.py             #   ★ CRUDBase 泛型基类：get/list/create/update/remove
│   ├── exceptions.py       #   5 类全局异常处理器，统一转 {code,msg,data}
│   ├── bgtask.py           #   后台任务统一管理器（基于 contextvars）
│   └── ctx.py              #   ★ ContextVar 定义：CTX_USER_ID / CTX_BG_TASKS
│
├── models/                 # 【数据模型层】Tortoise ORM
│   ├── __init__.py         #   from .admin import *（新增模型必须在此导入，否则 Aerich 扫不到）
│   ├── base.py             #   ★ BaseModel（BigInt 主键 + to_dict 异步序列化）、UUIDModel、TimestampMixin
│   ├── admin.py            #   ★ User / Role / Api / Menu / Dept / DeptClosure / AuditLog
│   └── enums.py            #   EnumBase 基类 + MethodType（GET/POST/PUT/DELETE/PATCH）
│
├── schemas/                # 【数据契约层】Pydantic v2
│   ├── __init__.py         #   from .base import *（导出 Success/Fail/SuccessExtra）
│   ├── base.py             #   ★ 三种统一响应体（均为 JSONResponse 子类）
│   ├── login.py            #   CredentialsSchema / JWTOut / JWTPayload
│   ├── users.py            #   BaseUser / UserCreate / UserUpdate / UpdatePassword
│   ├── roles.py            #   BaseRole / RoleCreate / RoleUpdate / RoleUpdateMenusApis
│   ├── menus.py            #   MenuType 枚举 / BaseMenu / MenuCreate / MenuUpdate
│   ├── apis.py             #   BaseApi / ApiCreate / ApiUpdate
│   └── depts.py            #   BaseDept / DeptCreate / DeptUpdate
│
├── settings/
│   ├── __init__.py         #   导出 settings 单例
│   └── config.py           #   ★ Settings(BaseSettings)：CORS/JWT/SECRET_KEY/TORTOISE_ORM/日志路径
│
├── utils/
│   ├── jwt_utils.py        #   create_access_token()
│   └── password.py         #   verify_password / get_password_hash / generate_password（Argon2）
│
└── log/
    ├── __init__.py         #   from .log import logger
    └── log.py              #   Loguru 配置：DEBUG 级别随 settings.DEBUG 切换，输出到 stdout
```

### 3.3 前端目录（web/）

```
web/
├── index.html              # ★ 入口模板，内嵌白屏 loading 骨架（vite-plugin-html 注入 title）
├── vite.config.js          # ★ Vite 配置：别名 ~/@、代理、插件、构建目标 es2015
├── unocss.config.js        # ★ UnoCSS：presetUno + presetAttributify + 快捷类 + 主题色变量
├── jsconfig.json           # 路径别名 TS/JS 智能提示（~/* → ./*，@/* → src/*）
├── package.json            # 依赖 + 脚本（dev/build/preview/lint/lint:fix/prettier）
├── .env                    # 公共：VITE_TITLE、VITE_PORT=3100
├── .env.development        # 开发：VITE_USE_PROXY=true、VITE_BASE_API='/api/v1'
├── .env.production         # 生产：VITE_USE_COMPRESS=true、VITE_COMPRESS_TYPE=gzip
├── .prettierrc.json / .eslintignore / .prettierignore
├── .eslint-global-variables.json  # ★ ESLint 全局变量白名单（自动导入 API + window.$xxx）
│
├── build/                  # 【构建配置】从 vite.config.js 抽离，保持主配置精简
│   ├── constant.js         #   OUTPUT_DIR='dist'、PROXY_CONFIG（/api/v1 → 127.0.0.1:9999）
│   ├── utils.js            #   getRootPath/getSrcPath/convertEnv/getEnvConfig
│   ├── config/
│   │   ├── index.js        #   导出 viteDefine
│   │   └── define.js       #   全局常量注入（_BUILD_TIME_）
│   ├── plugin/
│   │   ├── index.js        #   ★ createVitePlugins()：vue + unplugin + html + unocss + 压缩 + 分析
│   │   ├── unplugin.js     #   ★ AutoImport / Icons / Components(NaiveUiResolver) / SvgIcons
│   │   └── html.js         #   HTML 模板插件配置
│   └── script/
│       ├── index.js        #   构建后钩子
│       └── build-cname.js  #   生成 CNAME（GitHub Pages 用）
│
├── i18n/                   # 【国际化】目录在 web 根，通过别名 ~ 引入
│   ├── index.js            #   createI18n：legacy=false、globalInjection=true、默认 cn
│   └── messages/
│       ├── index.js        #   聚合导出 { en, cn }
│       ├── cn.json         #   中文文案
│       └── en.json         #   英文文案
│
├── settings/               # 【前端全局配置】
│   ├── index.js            #   export * from './theme.json'
│   └── theme.json          #   header.height=60、tags.visible/height、naiveThemeOverrides 主题色
│
├── public/
│   └── resource/
│       ├── loading.css     #   白屏 loading 样式
│       └── loading.js      #   白屏 loading 逻辑（Vue 挂载前展示，避免白屏）
│
└── src/
    ├── main.js             # ★ setupApp()：createApp → setupStore → setupRouter → 指令 → i18n → mount
    ├── App.vue             #   根组件：<AppProvider> 包裹 <router-view>
    │
    ├── api/
    │   └── index.js        # ★ 全部后端接口的集中声明（30+ 方法），业务组件只调 api.xxx
    │
    ├── assets/
    │   ├── images/         #   login_bg.webp
    │   ├── js/icons.js     #   Iconify 图标名清单（供 IconPicker 选择）
    │   └── svg/            #   本地自定义 SVG（unplugin-icons 的 custom 集合）
    │
    ├── components/
    │   ├── common/
    │   │   ├── AppProvider.vue        # ★ Naive UI 五层 Provider + 挂载 window.$message 等
    │   │   ├── AppFooter.vue          #   页脚
    │   │   ├── LoadingEmptyWrapper.vue#   加载/空态包装
    │   │   └── ScrollX.vue            #   横向滚动容器（多标签页用）
    │   ├── icon/
    │   │   ├── TheIcon.vue            #   图标分发：custom-* 走 SVG，其余走 Iconify
    │   │   ├── SvgIcon.vue            #   SVG Sprite 引用
    │   │   ├── CustomIcon.vue         #   Iconify 图标
    │   │   └── IconPicker.vue         #   图标选择器（菜单管理用）
    │   ├── page/
    │   │   ├── AppPage.vue            #   页面容器：滚动区 + 页脚 + 回到顶部 + 过渡动画
    │   │   └── CommonPage.vue         # ★ 业务页容器：标题栏 + action 插槽 + n-card
    │   ├── query-bar/
    │   │   ├── QueryBar.vue           #   搜索栏容器：search/reset 事件
    │   │   └── QueryBarItem.vue       #   搜索项：label + 插槽
    │   └── table/
    │       ├── CrudTable.vue          # ★ 通用表格：远程分页、查询、重置、勾选
    │       └── CrudModal.vue          # ★ 通用模态框：v-model:visible + save 事件 + loading
    │
    ├── composables/
    │   ├── index.js
    │   └── useCRUD.js                 # ★ 增删改查逻辑复用：modal 状态机 + handleAdd/Edit/View/Save/Delete
    │
    ├── directives/
    │   ├── index.js                   #   setupDirectives(app)
    │   └── permission.js              # ★ v-permission：比对 accessApis，无权则 removeChild
    │
    ├── layout/
    │   ├── index.vue                  # ★ 主框架：Sider(220/64) + Header + Tags + Main，含移动端断点适配
    │   └── components/
    │       ├── AppMain.vue            # ★ <router-view> + <KeepAlive :include>，reloadFlag 控制刷新
    │       ├── header/
    │       │   ├── index.vue          #   左：折叠按钮 + 面包屑；右：语言/主题/GitHub/全屏/头像
    │       │   └── components/        #   BreadCrumb / FullScreen / GithubSite / Languages /
    │       │                          #   MenuCollapse / ThemeMode / UserAvatar
    │       ├── sidebar/
    │       │   ├── index.vue
    │       │   └── components/        #   SideLogo / SideMenu（★ 路由树 → n-menu options 递归转换）
    │       └── tags/
    │           ├── index.vue          #   多标签页：点击切换、关闭、右键菜单、自动滚动定位
    │           └── ContextMenu.vue    #   右键菜单：刷新/关闭/关闭其他/关闭左右侧
    │
    ├── router/
    │   ├── index.js                   # ★ createRouter + setupRouter + addDynamicRoutes + resetRouter
    │   ├── routes/index.js            # ★ basicRoutes（静态）+ NOT_FOUND_ROUTE + EMPTY_ROUTE
    │   │                              #   + import.meta.glob 扫描 views/**/index.vue → vueModules
    │   └── guard/
    │       ├── index.js               #   setupRouterGuard：依次装载三个守卫
    │       ├── page-loading-guard.js  #   顶部进度条 start/finish/error
    │       ├── auth-guard.js          # ★ Token 校验 + 白名单 ['/login','/404'] + redirect 回跳
    │       └── page-title-guard.js    #   document.title = `${meta.title} | ${VITE_TITLE}`
    │
    ├── store/
    │   ├── index.js                   #   createPinia + setupStore
    │   └── modules/
    │       ├── index.js
    │       ├── app/index.js           #   reloadFlag/collapsed/fullScreen/aliveKeys/isDark/locale
    │       ├── user/index.js          # ★ userInfo + getUserInfo + logout（联动清理 tags/permission/router）
    │       ├── permission/index.js    # ★ accessRoutes/accessApis + generateRoutes + buildRoutes
    │       └── tags/
    │           ├── index.js           #   标签页增删、关闭左/右/其他，持久化到 localStorage
    │           └── helpers.js         #   WITHOUT_TAG_PATHS = ['/404','/login']
    │
    ├── styles/
    │   ├── reset.css                  #   样式重置
    │   └── global.scss                #   全局样式（滚动条、过渡动画 fade-slide 等）
    │
    ├── utils/
    │   ├── index.js                   #   聚合导出 common/storage/http/auth
    │   ├── auth/
    │   │   ├── index.js
    │   │   ├── auth.js                #   toLogin（带 redirect）/ toFourZeroFour
    │   │   └── token.js               # ★ getToken/setToken/removeToken（localStorage: ACCESS_TOKEN）
    │   ├── common/
    │   │   ├── index.js
    │   │   ├── common.js              #   formatDateTime/formatDate/throttle/debounce
    │   │   ├── is.js                  #   类型判断：isNullOrUndef/isNullOrWhitespace/isExternal…
    │   │   ├── icon.js                #   renderIcon/renderCustomIcon（返回 VNode 供 h() 使用）
    │   │   ├── naiveTools.js          # ★ setupMessage（loading 消息复用单例）/ setupDialog（confirm 封装）
    │   │   └── useResize.js           #   窗口尺寸响应式插件
    │   ├── http/
    │   │   ├── index.js               # ★ createAxios 工厂 + request 实例（baseURL=VITE_BASE_API，超时 12s）
    │   │   ├── interceptors.js        # ★ 请求注入 token / 响应统一解包 + 401 自动登出
    │   │   └── helpers.js             #   resolveResError：错误码 → 中文提示
    │   └── storage/
    │       ├── index.js               #   lStorage（localStorage）/ sStorage（sessionStorage）
    │       └── storage.js             # ★ Storage 类：key 大写化 + 值包装 {value,time,expire} 支持过期
    │
    └── views/
        ├── login/index.vue            #   登录页：记住账号、回车提交、登录后 addDynamicRoutes + redirect
        ├── workbench/index.vue        #   工作台：问候语 + 统计卡片 + 项目卡片网格（i18n）
        ├── profile/index.vue          #   个人中心：资料展示 + 修改密码
        ├── top-menu/index.vue         #   一级菜单示例页（演示无子菜单的动态路由）
        ├── error-page/                #   401 / 403 / 404 / 500
        └── system/
            ├── user/index.vue         # ★ 最复杂的业务页：左部门树 + 右用户表 + 角色多选 + 重置密码
            ├── role/index.vue         # ★ 抽屉式权限设置：菜单树 + API 树（按 tags 分组）
            ├── menu/index.vue         #   树形表格 + 图标选择器 + 目录/菜单单选
            ├── api/index.vue          #   API 列表 + 「刷新」按钮触发后端反射同步
            ├── dept/index.vue         #   部门树表 + 树形选择父级
            └── auditlog/index.vue     #   日志查询：多条件 + 时间范围 + 详情抽屉
```

### 3.4 部署目录（deploy/）

```
deploy/
├── web.conf                # Nginx 站点配置：/ 静态资源 + /api/ 反向代理到 127.0.0.1:9999
├── entrypoint.sh           # 容器启动脚本：nginx && python run.py
└── sample-picture/         # README 配图（logo.svg、login.jpg、workbench.jpg、user.jpg、
                            #   role.jpg、menu.jpg、api.jpg、group.jpg、1~3.jpg）
```

### 3.5 分层职责边界（务必遵守）

| 层       | 目录                 | 应该做                                                                             | 不应该做                                   |
| -------- | -------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------ |
| 路由层   | `app/api/`         | 解析 Query/Body、组装`Q()` 查询条件、调用 controller、包装 `Success/Fail` 响应 | ❌ 写 SQL、写业务判断、直接操作 Model 关联 |
| 控制器层 | `app/controllers/` | 领域逻辑、事务（`@atomic`）、密码哈希、跨模型协调                                | ❌ 感知`Request`/`Response` 对象       |
| 模型层   | `app/models/`      | 表结构、字段索引、序列化（`to_dict`）                                            | ❌ 业务规则                                |
| 契约层   | `app/schemas/`     | 入参校验、字段示例（供 Swagger）、响应体定义                                       | ❌ 数据库操作                              |
| 核心层   | `app/core/`        | 框架级基础设施（鉴权、CRUD 基类、中间件、异常）                                    | ❌ 任何具体业务                            |

前端同理：

| 层         | 目录                 | 职责                                                  |
| ---------- | -------------------- | ----------------------------------------------------- |
| 视图层     | `src/views/`       | 页面结构、表格列定义、表单校验规则                    |
| 组件层     | `src/components/`  | 与业务无关的可复用 UI（表格、模态框、查询栏、图标）   |
| 状态层     | `src/store/`       | 跨页面共享状态（用户、权限、标签、应用配置）          |
| 服务层     | `src/api/`         | **唯一**的后端接口出口，集中声明便于检索与 mock |
| 通信层     | `src/utils/http/`  | axios 实例、拦截器、错误码映射                        |
| 逻辑复用层 | `src/composables/` | `useCRUD` 等可组合函数                              |

---

## 四、项目框架设计

本章是**架构视角**的全景图，回答「为什么这样分层、请求怎么流动」。具体的代码级实现见第五章。

### 4.1 整体架构分层

```
┌────────────────────────────────────────────────────────────────────────┐
│  浏览器（Client）                                                        │
│  Vue3 SPA + Naive UI + UnoCSS                                          │
│  ┌──────────────┬───────────────┬──────────────┬─────────────────────┐ │
│  │ views 视图层  │ components    │ composables  │ directives          │ │
│  │ (业务页面)    │ (通用组件)     │ (useCRUD)    │ (v-permission)      │ │
│  └──────┬───────┴───────────────┴──────────────┴──────────┬──────────┘ │
│         │                                                   │            │
│  ┌──────▼──────┐  ┌──────────────┐  ┌──────────────────────▼─────────┐ │
│  │ Pinia Store │  │ vue-router   │  │ src/api/index.js (接口集中声明) │ │
│  │ user/perm/  │◄─┤ 动态路由+守卫 │  └──────────────┬─────────────────┘ │
│  │ tags/app    │  └──────────────┘                  │                   │
│  └─────────────┘                                     │                   │
│  ┌───────────────────────────────────────────────────▼─────────────────┐ │
│  │ utils/http  axios 实例 + 拦截器（注入 token / 解包 / 401 登出）      │ │
│  └───────────────────────────────────────────────────┬─────────────────┘ │
└──────────────────────────────────────────────────────┼───────────────────┘
                                                        │ HTTP + Header: token
                                       ┌────────────────▼─────────────────┐
                                       │  Nginx（生产）                    │
                                       │  / → dist 静态资源                │
                                       │  /api/ → 127.0.0.1:9999 反代      │
                                       └────────────────┬─────────────────┘
┌───────────────────────────────────────────────────────▼───────────────────┐
│  FastAPI 应用（Server, port 9999）                                          │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 中间件栈（洋葱模型，make_middlewares 顺序装配）                         │ │
│  │  1. CORSMiddleware           跨域                                     │ │
│  │  2. BackGroundTaskMiddleware 后台任务上下文注入 + 请求后执行           │ │
│  │  3. HttpAuditLogMiddleware   审计日志（参数/响应/耗时/操作人）         │ │
│  └───────────────────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────────────────┐ │
│  │ 路由层 app/api/v1/*                                                    │ │
│  │  base（无权限）│ user/role/menu/api/dept/auditlog（挂 DependPermission）│ │
│  └───────────────────────────────┬───────────────────────────────────────┘ │
│  ┌───────────────────────────────▼───────────────────────────────────────┐ │
│  │ 依赖注入链（Depends）                                                  │ │
│  │  DependPermission → PermissionControl.has_permission                  │ │
│  │                      └─Depends→ AuthControl.is_authed（JWT 解码）      │ │
│  └───────────────────────────────┬───────────────────────────────────────┘ │
│  ┌───────────────────────────────▼───────────────────────────────────────┐ │
│  │ 控制器层 app/controllers/*  （继承 CRUDBase 泛型）                     │ │
│  └───────────────────────────────┬───────────────────────────────────────┘ │
│  ┌───────────────────────────────▼───────────────────────────────────────┐ │
│  │ 模型层 app/models/*  Tortoise ORM（BaseModel.to_dict 序列化）          │ │
│  │  契约层 app/schemas/* Pydantic v2（校验 + Success/Fail 响应）          │ │
│  └───────────────────────────────┬───────────────────────────────────────┘ │
└───────────────────────────────────┼─────────────────────────────────────────┘
                                     │ aiosqlite / asyncmy / asyncpg
                              ┌──────▼───────┐
                              │ SQLite(默认)  │  db.sqlite3
                              │ MySQL/PG...   │  （config.py 中注释模板）
                              └──────────────┘
```

### 4.2 后端请求生命周期（一次 `GET /api/v1/user/list` 的完整旅程）

```
① 客户端 axios 发出请求，Header 携带 token
        │
② Nginx（生产）/ Vite Proxy（开发）转发到 uvicorn:9999
        │
③ CORSMiddleware：处理预检 OPTIONS / 注入跨域头
        │
④ BackGroundTaskMiddleware.before_request：
   BgTasks.init_bg_tasks_obj() → new BackgroundTasks() → 存入 CTX_BG_TASKS
        │
⑤ HttpAuditLogMiddleware.dispatch：
   记录 start_time；before_request 解析 query_params + body 存入 request.state
        │
⑥ 路由匹配 → 执行 dependencies=[DependPermission]
   ├─ AuthControl.is_authed(token)
   │    jwt.decode(token, SECRET_KEY, HS256) → user_id
   │    User.filter(id=user_id).first() → 不存在则 401
   │    CTX_USER_ID.set(user_id)   ← ★ 关键：把用户 ID 放入协程上下文
   └─ PermissionControl.has_permission(request, current_user)
        is_superuser → 直接放行
        否则取 user.roles → role.apis → 构造 {(method,path)} 集合
        (GET, /api/v1/user/list) 不在集合 → 403
        │
⑦ 路由函数 list_user() 执行：
   组装 Q() 查询条件 → user_controller.list(page,page_size,search)
   → CRUDBase.list：query.count() + query.offset().limit().order_by()
   → [await obj.to_dict(m2m=True, exclude=["password"]) for obj in objs]
   → 补充 dept 信息 → SuccessExtra(data, total, page, page_size)
        │
⑧ HttpAuditLogMiddleware.after_request：
   计算 process_time；get_request_log 反查路由 tags/summary；
   从 Header 再解一次 token 拿 user_id/username；
   抓取 response_body（重建 body_iterator）→ AuditLog.create(**data)
        │
⑨ BackGroundTaskMiddleware.after_request：
   BgTasks.execute_tasks() → 若 CTX_BG_TASKS 中有任务则执行
        │
⑩ 响应返回客户端，axios resResolve 解包 data，code!==200 弹错误提示
```

### 4.3 后端五大核心机制概览

| 机制                     | 载体                                       | 解决的问题                                         |
| ------------------------ | ------------------------------------------ | -------------------------------------------------- |
| **依赖注入鉴权**   | `core/dependency.py`                     | 认证与授权解耦；`Depends` 可组合、可挂载到路由级 |
| **协程上下文传参** | `core/ctx.py` + `contextvars`          | 避免把`current_user` 层层透传到每个路由函数      |
| **泛型 CRUD**      | `core/crud.py` + `Generic[M,C,U]`      | 消除各 controller 重复的增删改查样板代码           |
| **API 自举同步**   | `controllers/api.py` 反射 `app.routes` | 权限表与真实接口永不脱节，新增接口自动纳管         |
| **中间件审计**     | `core/middlewares.py`                    | 零侵入记录全量操作日志，含响应体                   |

### 4.4 前端三大核心机制概览

| 机制                 | 载体                                                              | 解决的问题                                                |
| -------------------- | ----------------------------------------------------------------- | --------------------------------------------------------- |
| **动态路由**   | `router/index.js` + `permission` store + `import.meta.glob` | 菜单存数据库，前端运行时生成路由并映射组件                |
| **HTTP 封装**  | `utils/http/*`                                                  | 统一注入 token、统一解包`{code,msg,data}`、401 自动登出 |
| **双粒度权限** | `v-permission` 指令 + `accessApis`                            | 后端已拦截非法请求，前端再隐藏无权按钮优化体验            |

### 4.5 RBAC 权限模型（E-R 关系）

```
        ┌──────────┐  M2M(user_roles)  ┌──────────┐
        │   User   │◄─────────────────►│   Role   │
        │          │                   │          │
        │ username │                   │  name    │
        │ password │                   │  desc    │
        │ is_super │                   └────┬─────┘
        │ dept_id  │                        │
        └──────────┘          ┌─────────────┴─────────────┐
                              │ M2M(role_menus)           │ M2M(role_apis)
                        ┌─────▼─────┐              ┌──────▼─────┐
                        │   Menu    │              │    Api     │
                        │ (树形:    │              │ path       │
                        │ parent_id)│              │ method     │
                        │ component │              │ summary    │
                        │ keepalive │              │ tags       │
                        └───────────┘              └────────────┘
                                                        ▲
                                                        │ 反射同步
                                                   app.routes
                                                   (APIRoute)

        ┌──────────┐  parent_id 自关联    ┌───────────────┐
        │   Dept   │◄────────────────────►│  DeptClosure  │  闭包表
        │ (树形+   │                      │ ancestor      │  (ancestor,
        │ 软删除)  │                      │ descendant    │   descendant,
        └──────────┘                      │ level         │   level)
                                          └───────────────┘
        ┌────────────┐
        │  AuditLog  │  独立表，中间件写入，不与 RBAC 关联
        └────────────┘
```

**权限判定的两条链路**：

1. **菜单可见性**（前端渲染哪些路由/菜单）：`User → roles → Role.menus → Menu`，超管取全部。
2. **接口可访问性**（后端放行哪些请求）：`User → roles → Role.apis → Api`，比对 `(method, path)`，超管跳过。

前端按钮级权限是第 2 条链路的「投影」：登录后调 `/base/userapi` 拿到 `["get/api/v1/user/list", ...]` 形式的字符串数组，`v-permission="'post/api/v1/user/update'"` 指令比对命中与否。

### 4.6 统一响应契约

后端所有接口返回统一 JSON 结构（由 [schemas/base.py](app/schemas/base.py) 三个 `JSONResponse` 子类产出）：

```jsonc
// Success —— 单对象/无分页
{ "code": 200, "msg": "OK", "data": { ... } }

// SuccessExtra —— 分页列表
{ "code": 200, "msg": null, "data": [ ... ], "total": 42, "page": 1, "page_size": 10 }

// Fail —— 业务失败（注意 HTTP 状态码也会随 code 变化）
{ "code": 400, "msg": "The user with this email already exists", "data": null }

// 异常处理器产出（exceptions.py）
{ "code": 404, "msg": "Object has not found, exc: ..., query_params: ..." }
{ "code": 401, "msg": "登录已过期" }
{ "code": 403, "msg": "Permission denied method:GET path:/api/v1/user/list" }
{ "code": 422, "msg": "RequestValidationError, ..." }
```

前端 axios `resResolve` 拦截器**以业务 `code` 为准**：`code === 200` 才 resolve `data`，否则弹出 `msg` 并 reject。这意味着后端**用 HTTP 状态码 + 业务 code 双重表达结果**，前端两者都能捕获（`resResolve` 处理 2xx 带业务错误码，`resReject` 处理 4xx/5xx）。

### 4.7 鉴权流程时序图

```
 浏览器            Vite Proxy/Nginx        FastAPI                  SQLite
   │                     │                    │                       │
   │ POST /base/access_token                  │                       │
   │ {username,password}  │                    │                       │
   ├────────────────────►├───────────────────►│                       │
   │                     │                    │ user_controller       │
   │                     │                    │  .authenticate()      │
   │                     │                    ├──────────────────────►│
   │                     │                    │  User by username     │
   │                     │                    │◄──────────────────────┤
   │                     │                    │ verify_password       │
   │                     │                    │  (argon2)             │
   │                     │                    │ create_access_token   │
   │                     │                    │  (jwt HS256, exp=7d)  │
   │                     │                    │ update_last_login     │
   │◄────────────────────┤◄───────────────────┤                       │
   │ {access_token,username}                   │                       │
   │ setToken → localStorage                   │                       │
   │                     │                    │                       │
   │ addDynamicRoutes():  │                    │                       │
   │  GET /base/userinfo  ├───────────────────►│ AuthControl.is_authed │
   │  GET /base/usermenu  ├───────────────────►│  jwt.decode → user_id │
   │  GET /base/userapi   ├───────────────────►│  CTX_USER_ID.set()    │
   │◄────────────────────┤◄───────────────────┤                       │
   │ buildRoutes() → router.addRoute()         │                       │
   │ accessApis → v-permission 判定            │                       │
   │                     │                    │                       │
   │ 后续所有请求 Header: token=xxx             │                       │
   ├────────────────────►├───────────────────►│ DependPermission      │
   │                     │                    │  → is_authed          │
   │                     │                    │  → has_permission     │
   │◄────────────────────┤◄───────────────────┤                       │
   │ 401 → resReject → userStore.logout() → /login?redirect=...        │
```

### 4.8 动态路由生成流程

```
登录成功 setToken()
   │
   ▼
addDynamicRoutes()  (router/index.js)
   │  有 token
   ├─► userStore.getUserInfo()          GET /base/userinfo
   ├─► permissionStore.generateRoutes() GET /base/usermenu
   │      └─ buildRoutes(menus):
   │           一级菜单 → component: shallowRef(Layout)
   │           二级菜单 → component: vueModules[`/src/views${component}/index.vue`]
   │                        ▲
   │                        └── import.meta.glob('@/views/**/index.vue') 预扫描的映射表
   │           无子菜单 → 自动补一个 path:'' 的默认子路由
   ├─► permissionStore.getAccessApis()  GET /base/userapi → accessApis[]
   ├─► accessRoutes.forEach(r => router.addRoute(r))
   ├─► 移除 EMPTY_ROUTE（无 token 时占位的空路由）
   └─► 追加 NOT_FOUND_ROUTE（/:pathMatch(.*)* → /404）
   │
   ▼
router.addRoute 后，SideMenu 组件 computed(() => permissionStore.menus) 自动渲染菜单树
```

**组件映射的约定**（关键！）：数据库 `Menu.component` 字段存的是**去掉 `/src/views` 前缀和 `/index.vue` 后缀的路径**。例如：

| 数据库`component` 值 | 实际加载的组件                                                            |
| ---------------------- | ------------------------------------------------------------------------- |
| `/system/user`       | `src/views/system/user/index.vue`                                       |
| `/top-menu`          | `src/views/top-menu/index.vue`                                          |
| `Layout`（一级目录） | `src/layout/index.vue`（由 `shallowRef(Layout)` 直接指定，不走 glob） |

因此**新增页面必须遵循 `views/<模块>/<页面>/index.vue` 的目录约定**，且菜单表 `component` 填 `/<模块>/<页面>`，否则 `vueModules[...]` 取到 `undefined`，路由组件为空。

---

## 五、底层细节实现

本章逐文件剖析实现细节，是全手册**技术密度最高**的部分。

### 5.1 应用启动与配置

#### 5.1.1 应用工厂与 lifespan

[app/__init__.py](app/__init__.py) 是整个后端的入口，采用**应用工厂模式**：

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_data()                    # 启动时：建库、迁移、初始化种子数据
    yield                                # ← 应用运行期
    await Tortoise.close_connections()   # 关闭时：释放数据库连接池

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_TITLE,
        description=settings.APP_DESCRIPTION,
        version=settings.VERSION,
        openapi_url="/openapi.json",
        middleware=make_middlewares(),   # ★ 中间件在构造时注入，而非 app.add_middleware
        lifespan=lifespan,
    )
    register_exceptions(app)             # 5 类全局异常处理器
    register_routers(app, prefix="/api") # 挂载 api_router 到 /api
    return app

app = create_app()                       # 模块级实例，供 uvicorn "app:app" 引用
```

**设计要点**：

1. **为什么用 `lifespan` 而不是 `@app.on_event("startup")`**？后者在 FastAPI 0.93+ 已废弃，`lifespan` 是异步上下文管理器，`yield` 前后分别是启动/关闭逻辑，语义更清晰，且能保证关闭逻辑一定执行。
2. **为什么 `middleware` 通过构造参数传入**？`make_middlewares()` 返回 `Middleware(...)` 对象列表，在 FastAPI 实例化时一次性构建中间件栈。若用 `app.add_middleware()`，必须在应用启动前调用，且顺序容易出错。**列表顺序 = 装配顺序**，Starlette 会反转执行顺序（详见 [5.5.1](#551-中间件栈的执行顺序)）。
3. **`settings` 导入失败的降级**：模块顶部用 `try/except ImportError` 捕获，抛出语义化的 `SettingNotFound("Can not import settings")`，避免开发者面对难懂的 `ModuleNotFoundError`。
4. **全局 `app` 实例的副作用**：`app/controllers/api.py` 中的 `refresh_api()` 用 `from app import app` **延迟导入**回引用该实例来遍历 `app.routes`。这是「用运行时路由表反哺数据库」的关键，但需注意延迟导入以避免循环依赖（`app` → `api_router` → `apis.py` → `api_controller` → `app`）。

#### 5.1.2 启动入口 run.py

[run.py](run.py) 是开发环境启动脚本：

```python
import uvicorn
from uvicorn.config import LOGGING_CONFIG

if __name__ == "__main__":
    # 汉化/规范化 uvicorn 日志格式
    LOGGING_CONFIG["formatters"]["default"]["fmt"] = "%(asctime)s - %(levelname)s - %(message)s"
    LOGGING_CONFIG["formatters"]["default"]["datefmt"] = "%Y-%m-%d %H:%M:%S"
    LOGGING_CONFIG["formatters"]["access"]["fmt"] = (
        '%(asctime)s - %(levelname)s - %(client_addr)s - "%(request_line)s" %(status_code)s'
    )
    LOGGING_CONFIG["formatters"]["access"]["datefmt"] = "%Y-%m-%d %H:%M:%S"

    uvicorn.run("app:app", host="0.0.0.0", port=9999, reload=True, log_config=LOGGING_CONFIG)
```

**要点**：

- 传入**字符串** `"app:app"` 而非对象，是 `reload=True` 热重载的前提（uvicorn 需要在子进程中重新导入）。
- `LOGGING_CONFIG` 是 uvicorn 的模块级字典，直接原地修改即可生效，`fmt`/`datefmt` 使用的是 uvicorn 自定义 formatter 的键名（不是标准 logging 的 `format`）。
- `host="0.0.0.0"` 使得容器/局域网可访问；开发时前端通过 `127.0.0.1:9999` 代理过来。

#### 5.1.3 配置中心 Settings

[app/settings/config.py](app/settings/config.py) 基于 `pydantic-settings.BaseSettings`：

```python
class Settings(BaseSettings):
    VERSION: str = "0.1.0"
    APP_TITLE: str = "Vue FastAPI Admin"
    CORS_ORIGINS: typing.List = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    DEBUG: bool = True

    PROJECT_ROOT: str = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))  # app/
    BASE_DIR: str  = os.path.abspath(os.path.join(PROJECT_ROOT, os.pardir))                  # 项目根
    LOGS_ROOT: str = os.path.join(BASE_DIR, "app/logs")

    SECRET_KEY: str = "3488a63e1765035d386f05409663f55c83bfae3b3c61a932744b20ad14244dcf"  # openssl rand -hex 32
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7   # 7 天

    TORTOISE_ORM: dict = { ... }                          # 见下
    DATETIME_FORMAT: str = "%Y-%m-%d %H:%M:%S"

settings = Settings()   # 模块级单例，全项目 from app.settings import settings
```

**`BaseSettings` 的能力**：所有字段都可以被**同名环境变量**或 `.env` 文件覆盖（pydantic-settings 默认行为），因此生产部署时不必改代码，只需：

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export DEBUG=False
```

> 🔴 **生产必改项**：`SECRET_KEY` 是 JWT 签名密钥，仓库中的默认值已公开。上线前必须替换，否则任何人可伪造 Token。
> `LOGS_ROOT` 指向 `app/logs`，但 `settings.py` 所在是 `app/settings/`，`PROJECT_ROOT` 实际算出的是 `app/`，故 `LOGS_ROOT` 为 `<root>/app/logs`；而 `log.py` 当前只输出到 stdout，未落盘，此路径暂未真正使用。

#### 5.1.4 数据库与 ORM 配置

`TORTOISE_ORM` 是一个纯 dict（Aerich 与 Tortoise 都消费此结构）：

```python
TORTOISE_ORM = {
    "connections": {
        "sqlite": {
            "engine": "tortoise.backends.sqlite",
            "credentials": {"file_path": f"{BASE_DIR}/db.sqlite3"},
        },
        # "mysql":    {"engine": "tortoise.backends.mysql",   "credentials": {...}}   # 需 tortoise-orm[asyncmy]
        # "postgres": {"engine": "tortoise.backends.asyncpg", "credentials": {...}}   # 需 tortoise-orm[asyncpg]
        # "oracle"/"sqlserver": {"engine": "tortoise.backends.asyncodbc", ...}       # 需 tortoise-orm[asyncodbc]
    },
    "apps": {
        "models": {
            "models": ["app.models", "aerich.models"],   # ★ 模型发现路径 + Aerich 自身模型
            "default_connection": "sqlite",
        },
    },
    "use_tz": False,                 # 不使用带时区的 datetime（存本地时间）
    "timezone": "Asia/Shanghai",     # 但按上海时区解释
}
```

**切换数据库的步骤**：

1. 取消 `config.py` 中对应连接的注释并填写 credentials；
2. 安装驱动：`uv add "tortoise-orm[asyncmy]"`（MySQL）或 `[asyncpg]`（PG）；
3. 把 `apps.models.default_connection` 改为 `"mysql"` / `"postgres"`；
4. `make clean-db` 清掉 SQLite 残留与 `migrations/`，重启让 Aerich 重新生成基线迁移。

> `use_tz=False` + `timezone="Asia/Shanghai"` 的组合意味着：写入的是**朴素本地时间**，读取时也按本地时间解释。跨时区部署时需评估是否改为 `use_tz=True`。

#### 5.1.5 日志系统

[app/log/log.py](app/log/log.py) 用 Loguru 替换标准 logging：

```python
class Loggin:
    def __init__(self) -> None:
        self.level = "DEBUG" if settings.DEBUG else "INFO"

    def setup_logger(self):
        loguru_logger.remove()                          # 移除默认 handler
        loguru_logger.add(sink=sys.stdout, level=self.level)
        # logger.add("my_project.log", level=level, rotation="100 MB")  ← 文件输出已注释
        return loguru_logger

loggin = Loggin()
logger = loggin.setup_logger()      # 模块导入即完成配置，全局 from app.log import logger
```

`DEBUG=True` 时输出 DEBUG 级（含 `refresh_api()` 中的 `logger.debug(f"API Created ...")`），生产 `DEBUG=False` 时只留 INFO 及以上。若要落盘，取消注释那行 `logger.add(...)` 即可，Loguru 内置按大小轮转。

---

### 5.2 数据初始化体系（init_app.py）

[app/core/init_app.py](app/core/init_app.py) 承担「**从零启动到一个可用系统**」的全部工作，由 `lifespan` 调用 `init_data()` 统一编排：

```python
async def init_data():
    await init_db()          # ① 建库 + 迁移
    await init_superuser()   # ② 创建 admin
    await init_menus()       # ③ 写入菜单树
    await init_apis()        # ④ 反射同步 API 表
    await init_roles()       # ⑤ 创建角色并授权
```

**顺序不可调换**，存在硬依赖：`init_superuser` 需要表已建；`init_apis` 需要 `app.routes` 已装配（应用工厂执行完毕）；`init_roles` 需要 `Api`/`Menu` 表中已有数据才能授权。

#### 5.2.1 init_db()：Aerich 迁移的健壮性处理

```python
async def init_db():
    command = Command(tortoise_config=settings.TORTOISE_ORM)
    try:
        await command.init_db(safe=True)     # 生成 migrations/ 基线（已存在则抛 FileExistsError）
    except FileExistsError:
        pass

    await command.init()                     # 初始化 Aerich 上下文
    try:
        await command.migrate()              # 对比模型与迁移历史，生成新迁移文件
    except AttributeError:
        # 数据库中无 aerich 历史表（例如直接拷了一个空 db.sqlite3）
        logger.warning("unable to retrieve model history from database, ...")
        shutil.rmtree("migrations")          # 删除迁移目录
        await command.init_db(safe=True)     # 重建基线

    await command.upgrade(run_in_transaction=True)   # 应用迁移（事务包裹）
```

三层容错覆盖了三种场景：**全新环境**（`init_db` 成功）、**已有迁移**（`FileExistsError` 被吞）、**迁移历史丢失**（`AttributeError` → 推倒重建）。由于 `migrations/` 在 `.gitignore` 中，每个开发者本地都会走第一条路径。

#### 5.2.2 init_superuser()：幂等创建管理员

```python
async def init_superuser():
    user = await user_controller.model.exists()      # User 表是否有任意记录
    if not user:
        await user_controller.create_user(
            UserCreate(username="admin", email="admin@admin.com",
                       password="123456", is_active=True, is_superuser=True)
        )
```

注意判断条件是**「表是否为空」**而非「admin 是否存在」——只要有任何用户就不再创建，避免删掉 admin 后重启又被恢复。密码经 `create_user()` 内部的 `get_password_hash()` 做 Argon2 哈希。

#### 5.2.3 init_menus()：种子菜单树

以 `Menu.exists()` 判断表空后，先建一级目录「系统管理」（`menu_type=CATALOG`、`component="Layout"`、`redirect="/system/user"`），再 `bulk_create` 六个二级菜单，最后额外建一个一级菜单「一级菜单」（`path="/top-menu"`、`component="/top-menu"`）用于演示**无子菜单的动态路由**：

| 菜单             | path          | component            | icon                                            |
| ---------------- | ------------- | -------------------- | ----------------------------------------------- |
| 系统管理（目录） | `/system`   | `Layout`           | `carbon:gui-management`                       |
| ├ 用户管理      | `user`      | `/system/user`     | `material-symbols:person-outline-rounded`     |
| ├ 角色管理      | `role`      | `/system/role`     | `carbon:user-role`                            |
| ├ 菜单管理      | `menu`      | `/system/menu`     | `material-symbols:list-alt-outline`           |
| ├ API管理       | `api`       | `/system/api`      | `ant-design:api-outlined`                     |
| ├ 部门管理      | `dept`      | `/system/dept`     | `mingcute:department-line`                    |
| └ 审计日志      | `auditlog`  | `/system/auditlog` | `ph:clipboard-text-bold`                      |
| 一级菜单         | `/top-menu` | `/top-menu`        | `material-symbols:featured-play-list-outline` |

**注意二级菜单的 `path` 不带前导斜杠**（`user` 而非 `/user`），vue-router 会将其解析为相对父路径 `/system`，最终得到 `/system/user`。

#### 5.2.4 init_apis() 与 init_roles()

```python
async def init_apis():
    apis = await api_controller.model.exists()
    if not apis:
        await api_controller.refresh_api()     # 复用「反射同步」逻辑，见 5.6

async def init_roles():
    roles = await Role.exists()
    if not roles:
        admin_role = await Role.create(name="管理员", desc="管理员角色")
        user_role  = await Role.create(name="普通用户", desc="普通用户角色")

        all_apis  = await Api.all()
        await admin_role.apis.add(*all_apis)          # 管理员：全部 API
        all_menus = await Menu.all()
        await admin_role.menus.add(*all_menus)        # 管理员：全部菜单
        await user_role.menus.add(*all_menus)         # 普通用户：全部菜单（但 API 受限）

        basic_apis = await Api.filter(Q(method__in=["GET"]) | Q(tags="基础模块"))
        await user_role.apis.add(*basic_apis)         # 普通用户：只读 + 基础模块
```

`Q(method__in=["GET"]) | Q(tags="基础模块")` 是 Tortoise 的 Q 对象或运算，翻译成 SQL 即 `WHERE method IN ('GET') OR tags = '基础模块'`。这体现了「**默认角色策略**」：普通用户能看所有页面（菜单全给），但只有查询权限（API 只给 GET）。

> 💡 **`init_roles` 的一个隐含坑**：`await admin_role.menus.add(*all_menus)` 在菜单为空时是空操作；若你在种子数据变更前就启动过一次，Role 表非空则整个函数跳过，新菜单不会被授权给任何角色。此时应手动到「角色管理 → 设置权限」重新勾选，或清库重启。

---

### 5.3 认证与授权（core/dependency.py）

[app/core/dependency.py](app/core/dependency.py) 是全项目**安全边界**所在，仅 40 余行却承载两大职责。

#### 5.3.1 AuthControl.is_authed —— JWT 校验

```python
class AuthControl:
    @classmethod
    async def is_authed(cls, token: str = Header(..., description="token验证")) -> Optional["User"]:
        try:
            if token == "dev":                       # ① 开发后门
                user = await User.filter().first()
                user_id = user.id
            else:
                decode_data = jwt.decode(token, settings.SECRET_KEY,
                                         algorithms=settings.JWT_ALGORITHM)
                user_id = decode_data.get("user_id")
            user = await User.filter(id=user_id).first()
            if not user:
                raise HTTPException(status_code=401, detail="Authentication failed")
            CTX_USER_ID.set(int(user_id))            # ② 写入协程上下文
            return user
        except jwt.DecodeError:
            raise HTTPException(status_code=401, detail="无效的Token")
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="登录已过期")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"{repr(e)}")
```

**逐点解析**：

1. **`token: str = Header(...)`** —— 这是 FastAPI 依赖注入的声明式参数提取：`Header(...)` 表示**必填**的请求头，FastAPI 自动从 `request.headers["token"]` 取值（注意不是标准的 `Authorization: Bearer xxx`，而是自定义的 `token` 头，前端拦截器中 `config.headers.token = token` 与之对应）。缺失时 FastAPI 直接返回 422。
2. **`token == "dev"` 后门** —— 便于用 curl/Postman 调试时跳过签发流程，直接以库中第一个用户身份访问。🔴 **生产环境应移除或加 `settings.DEBUG` 守卫**，否则等同于万能 Token。
3. **`CTX_USER_ID.set(int(user_id))`** —— 把用户 ID 放进 `contextvars.ContextVar`。由于 ASGI 下每个请求运行在独立的协程上下文，这个值**天然请求隔离**，路由函数里用 `CTX_USER_ID.get()` 即可取到当前用户 ID，无需在函数签名里声明 `current_user: User = Depends(...)`。这是本项目在「显式依赖注入」与「隐式上下文」之间的取舍：`base.py` 的 5 个接口都走上下文路线（`dependencies=[DependAuth]` 只做校验不接返回值），代码更简洁。
4. **异常分层** —— `jwt.DecodeError`（签名/格式错误）与 `jwt.ExpiredSignatureError`（过期）分别给出 401 与友好文案；其余异常兜底为 500 并回显 `repr(e)`。⚠️ 兜底分支把内部异常细节返回给客户端，生产环境建议改为记录日志 + 返回泛化消息，避免信息泄露。
5. **`HTTPException` 被全局处理器接管** —— 见 [5.7](#57-全局异常处理coreexceptionspy)，最终响应体是 `{code:401, msg:"登录已过期", data:null}`，前端 `resReject` 捕获后触发 `userStore.logout()`。

#### 5.3.2 PermissionControl.has_permission —— RBAC 判定

```python
class PermissionControl:
    @classmethod
    async def has_permission(cls, request: Request,
                             current_user: User = Depends(AuthControl.is_authed)) -> None:
        if current_user.is_superuser:
            return                                     # ① 超管直通
        method = request.method
        path = request.url.path
        roles: list[Role] = await current_user.roles   # ② 反向关联（懒加载）
        if not roles:
            raise HTTPException(status_code=403, detail="The user is not bound to a role")
        apis = [await role.apis for role in roles]     # ③ list[list[Api]]
        permission_apis = list(set((api.method, api.path) for api in sum(apis, [])))
        if (method, path) not in permission_apis:
            raise HTTPException(status_code=403,
                                detail=f"Permission denied method:{method} path:{path}")

DependAuth = Depends(AuthControl.is_authed)
DependPermission = Depends(PermissionControl.has_permission)
```

**关键技巧**：

1. **依赖的嵌套组合** —— `current_user: User = Depends(AuthControl.is_authed)` 让权限依赖**内部再依赖**认证依赖，FastAPI 会自动解析这个依赖图并按序执行（先认证后授权）。这就是为什么 `v1_router` 只需挂 `DependPermission` 就同时获得了两层保护。
2. **`await current_user.roles`** —— Tortoise 的 `ManyToManyField` 反向访问是**惰性协程**，必须 `await` 才能取到 `Role` 列表。同理 `await role.apis`。
3. **`sum(apis, [])` 展平二维列表** —— `apis` 形如 `[[Api1, Api2], [Api3]]`，`sum(list_of_lists, [])` 是 Python 中扁平化的惯用法（等价于 `itertools.chain.from_iterable`）。
4. **`(method, path)` 元组集合比对** —— 用元组作为 set 元素，`O(1)` 完成「该用户是否被授权访问此接口」的判定。这里用的是**精确路径匹配**，因此 API 表里存的必须是 `route.path_format`（带路径参数的模板形式，如 `/api/v1/user/{id}`）才能匹配上；本项目所有接口都用 Query 传参而非 Path 参数，故 `request.url.path` 与 `path_format` 天然一致。
5. **返回值 `None`** —— 该依赖不返回数据，纯粹做「通过/抛异常」的守卫，因此在路由中用 `dependencies=[DependPermission]`（不接收返回值）而非 `user = Depends(...)`。

#### 5.3.3 依赖挂载的两个层级

```python
# app/api/v1/__init__.py —— 路由级（整个模块所有接口都受保护）
v1_router.include_router(base_router, prefix="/base")                       # 基础模块不挂权限
v1_router.include_router(users_router, prefix="/user", dependencies=[DependPermission])
v1_router.include_router(roles_router, prefix="/role", dependencies=[DependPermission])
# ... menu / api / dept / auditlog 同理

# app/api/v1/base/base.py —— 接口级（细粒度控制）
@router.post("/access_token", summary="获取token")                          # 完全公开
async def login_access_token(credentials: CredentialsSchema): ...

@router.get("/userinfo", summary="查看用户信息", dependencies=[DependAuth])   # 只认证，不校验 API 权限
async def get_userinfo(): ...
```

**为什么 `base` 模块不挂 `DependPermission`**？因为它是「登录后必须能访问」的元信息接口（用户信息、菜单、API 清单、改密码）。如果挂了权限校验，就会陷入「要知道有哪些权限，得先调 `/base/userapi`；但调 `/base/userapi` 又需要在权限表里有它」的鸡生蛋困境。因此 `base` 只做 `DependAuth`（你是谁），业务模块才做 `DependPermission`（你能干什么）。

> 📌 **`refresh_api()` 只采集带依赖的路由**：`if isinstance(route, APIRoute) and len(route.dependencies) > 0`。这意味着 `base` 模块下**没挂任何依赖**的 `/base/access_token` 不会进 API 表，而挂了 `DependAuth` 的 `/base/userinfo` 等 4 个接口**会**进表（因为 `dependencies` 非空）。这也解释了 `init_roles()` 中 `Q(tags="基础模块")` 的用途——把这 4 个接口授权给普通用户。

#### 5.3.4 密码与 Token 工具

[app/utils/password.py](app/utils/password.py)：

```python
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def generate_password() -> str:
    return pwd.genword()          # passlib 内置的随机可读密码生成器
```

选择 **Argon2** 而非 bcrypt/PBKDF2：它是 2015 年密码哈希竞赛冠军，抗 GPU/ASIC 暴力破解能力更强（内存困难函数）。`deprecated="auto"` 让 passlib 在算法参数升级后自动标记旧哈希为「需重新哈希」。

[app/utils/jwt_utils.py](app/utils/jwt_utils.py)：

```python
def create_access_token(*, data: JWTPayload):
    payload = data.model_dump().copy()
    encoded_jwt = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt
```

- **关键字参数强制**（`*,`）：调用方必须写 `create_access_token(data=...)`，防止误传。
- **`JWTPayload` 是 Pydantic 模型**（`user_id / username / is_superuser / exp`），`model_dump()` 保证 payload 结构受类型约束，`exp` 是 `datetime`，PyJWT 会自动转成 Unix 时间戳并在 `decode` 时校验过期。
- **只签发不刷新**：当前实现无 refresh token，7 天过期后必须重新登录。[token.js](web/src/utils/auth/token.js) 中保留了一段被注释的 `refreshAccessToken()` 骨架，是预留的扩展点。

#### 5.3.5 登录接口的完整实现

[app/api/v1/base/base.py](app/api/v1/base/base.py)：

```python
@router.post("/access_token", summary="获取token")
async def login_access_token(credentials: CredentialsSchema):
    user: User = await user_controller.authenticate(credentials)   # ① 校验用户名/密码/激活态
    await user_controller.update_last_login(user.id)               # ② 记录登录时间
    access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.now(timezone.utc) + access_token_expires      # ③ UTC 过期时间

    data = JWTOut(
        access_token=create_access_token(
            data=JWTPayload(user_id=user.id, username=user.username,
                            is_superuser=user.is_superuser, exp=expire)
        ),
        username=user.username,
    )
    return Success(data=data.model_dump())
```

配套的 `authenticate()`（[controllers/user.py](app/controllers/user.py)）体现了**安全实践**：

```python
async def authenticate(self, credentials: CredentialsSchema) -> Optional["User"]:
    user = await self.model.filter(username=credentials.username).first()
    if not user:
        raise HTTPException(status_code=400, detail="无效的用户名")
    verified = verify_password(credentials.password, user.password)
    if not verified:
        raise HTTPException(status_code=400, detail="密码错误!")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="用户已被禁用")
    return user
```

三种失败给出不同文案，便于用户体验，但**安全上会泄露「用户名是否存在」**。高安全场景应统一为「用户名或密码错误」。

`update_last_login()` 单独抽方法而非在 `authenticate` 内联，是为了让认证函数保持**无副作用**（纯校验），符合单一职责。

#### 5.3.6 用户菜单聚合（base.py 的 usermenu）

```python
@router.get("/usermenu", summary="查看用户菜单", dependencies=[DependAuth])
async def get_user_menu():
    user_id = CTX_USER_ID.get()                          # ← 从上下文取，不靠参数注入
    user_obj = await User.filter(id=user_id).first()
    menus: list[Menu] = []
    if user_obj.is_superuser:
        menus = await Menu.all()
    else:
        role_objs: list[Role] = await user_obj.roles
        for role_obj in role_objs:
            menu = await role_obj.menus
            menus.extend(menu)
        menus = list(set(menus))                         # 多角色菜单去重（Menu 可哈希）
    # 两级树构建：先筛 parent_id==0 的父菜单，再为每个父菜单填充 children
    parent_menus = [m for m in menus if m.parent_id == 0]
    res = []
    for parent_menu in parent_menus:
        parent_menu_dict = await parent_menu.to_dict()
        parent_menu_dict["children"] = []
        for menu in menus:
            if menu.parent_id == parent_menu.id:
                parent_menu_dict["children"].append(await menu.to_dict())
        res.append(parent_menu_dict)
    return Success(data=res)
```

**当前实现的局限**：只支持**两级**菜单（硬编码 parent → children 一层循环）。若需要三级菜单，需改为递归构建（可参考 [menus.py](app/api/v1/menus/menus.py) 中 `list_menu` 的递归写法 `get_menu_with_children`）。另外 `list(set(menus))` 去重后**顺序不确定**（set 无序），前端 `SideMenu` 通过 `order` 字段排序弥补了这一点。

`/base/userapi` 的实现类似，产出的是 `["get/api/v1/user/list", ...]` 形式（`api.method.lower() + api.path`）的扁平字符串数组，直接供前端 `v-permission` 比对。

---

### 5.4 泛型 CRUD 基类（core/crud.py）

[app/core/crud.py](app/core/crud.py) 用 Python 泛型消除了各 controller 的样板代码：

```python
ModelType        = TypeVar("ModelType", bound=Model)          # 限定为 Tortoise Model 子类
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)
Total            = NewType("Total", int)                       # 语义化 int

class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    async def get(self, id: int) -> ModelType:
        return await self.model.get(id=id)                     # 不存在 → DoesNotExist → 全局 404

    async def list(self, page: int, page_size: int,
                   search: Q = Q(), order: list = []) -> Tuple[Total, List[ModelType]]:
        query = self.model.filter(search)
        return (await query.count(),
                await query.offset((page - 1) * page_size).limit(page_size).order_by(*order))

    async def create(self, obj_in: CreateSchemaType) -> ModelType:
        obj_dict = obj_in if isinstance(obj_in, Dict) else obj_in.model_dump()
        obj = self.model(**obj_dict)
        await obj.save()
        return obj

    async def update(self, id: int, obj_in: Union[UpdateSchemaType, Dict[str, Any]]) -> ModelType:
        obj_dict = obj_in if isinstance(obj_in, Dict) else obj_in.model_dump(exclude_unset=True, exclude={"id"})
        obj = await self.get(id=id)
        obj = obj.update_from_dict(obj_dict)
        await obj.save()
        return obj

    async def remove(self, id: int) -> None:
        obj = await self.get(id=id)
        await obj.delete()
```

**设计细节**：

1. **`Generic[M, C, U]` 三参数泛型** —— 子类声明 `class UserController(CRUDBase[User, UserCreate, UserUpdate])` 后，IDE 与类型检查器能推导出 `get()` 返回 `User`、`create()` 接收 `UserCreate`。这是 FastAPI 社区（如 `fastapi-best-practices`、`full-stack-fastapi-template`）通行的 CRUD 基类模式。
2. **双形态入参（Schema 或 dict）** —— `create`/`update` 都先判断 `isinstance(obj_in, Dict)`。这让基类既能接 Pydantic 模型（路由层传入），也能接裸 dict（controller 内部或脚本调用），提高复用性。
3. **`exclude_unset=True` 的增量更新语义** —— `update` 只取调用方**显式设置过**的字段，未传的字段保持数据库原值，实现 PATCH 语义。同时 `exclude={"id"}` 防止主键被覆盖。⚠️ 这也意味着：想把某字段更新为 `None`，必须显式传 `null`（否则 `exclude_unset` 会跳过它）。
4. **`list` 返回 `(count, records)` 元组** —— 一次调用同时拿到总数与分页数据，路由层直接解包给 `SuccessExtra`。注意这里发起了**两条 SQL**（`count()` 与 `offset().limit()`），没有用事务包裹，极端并发下 total 与 records 可能来自不同快照，对管理后台可接受。
5. **默认 `order: list = []`** —— `order_by()` 无参时 Tortoise 不加 `ORDER BY`，结果顺序依赖数据库实现。**列表接口若不显式传 order，分页可能出现重复/遗漏记录**。项目中 `apis.py` 传了 `order=["tags","id"]`，而 `users.py`/`roles.py` 未传，属于可改进点。
6. **可变默认参数 `search: Q = Q()`** —— `Q()` 是空条件（等价于 `filter()` 全表）。由于 `Q` 对象在 `filter()` 中只读不改，此处共享默认值不会引发经典的可变默认参数陷阱，但严格来说仍建议改为 `search: Q | None = None` 并在函数内构造。

**子类扩展示例**（[controllers/user.py](app/controllers/user.py)）：

```python
class UserController(CRUDBase[User, UserCreate, UserUpdate]):
    def __init__(self):
        super().__init__(model=User)                 # 绑定模型

    async def get_by_email(self, email: str) -> Optional[User]: ...
    async def get_by_username(self, username: str) -> Optional[User]: ...

    async def create_user(self, obj_in: UserCreate) -> User:
        obj_in.password = get_password_hash(obj_in.password)   # ★ 哈希在 controller 层做
        return await self.create(obj_in)                        # 复用基类

    async def authenticate(self, credentials) -> Optional["User"]: ...
    async def update_roles(self, user: User, role_ids: List[int]) -> None:
        await user.roles.clear()                                # 先清空再重建
        for role_id in role_ids:
            await user.roles.add(await role_controller.get(id=role_id))

    async def reset_password(self, user_id: int):
        user_obj = await self.get(id=user_id)
        if user_obj.is_superuser:
            raise HTTPException(status_code=403, detail="不允许重置超级管理员密码")
        user_obj.password = get_password_hash("123456")
        await user_obj.save()

user_controller = UserController()      # ★ 模块级单例，全局共享
```

**约定**：每个 controller 文件末尾都导出一个**模块级单例**（`user_controller`、`role_controller`、`api_controller`、`menu_controller`、`dept_controller`），路由层直接 `from app.controllers.user import user_controller`。单例无状态（只持有 `self.model` 类引用），协程安全。

> ⚠️ **`update_roles` 的 N+1 问题**：循环内每个 `role_id` 都发一条 `SELECT`，再发一条 M2M `INSERT`。角色数量少时无碍；若需优化可改为 `Role.filter(id__in=role_ids)` 一次查出后 `user.roles.add(*objs)`。`role.py` 的 `update_roles` 同理。

---

### 5.5 数据模型层（models/）

#### 5.5.1 BaseModel：BigInt 主键 + 异步序列化

[app/models/base.py](app/models/base.py)：

```python
class BaseModel(models.Model):
    id = fields.BigIntField(pk=True, index=True)

    async def to_dict(self, m2m: bool = False, exclude_fields: list[str] | None = None):
        if exclude_fields is None:
            exclude_fields = []
        d = {}
        for field in self._meta.db_fields:                    # ① 只遍历标量字段
            if field not in exclude_fields:
                value = getattr(self, field)
                if isinstance(value, datetime):
                    value = value.strftime(settings.DATETIME_FORMAT)   # ② datetime → 字符串
                d[field] = value
        if m2m:
            tasks = [self.__fetch_m2m_field(f, exclude_fields)
                     for f in self._meta.m2m_fields if f not in exclude_fields]
            results = await asyncio.gather(*tasks)            # ③ 并发拉取多对多
            for field, values in results:
                d[field] = values
        return d

    class Meta:
        abstract = True                                        # 不建表，仅作基类
```

**为什么需要自定义 `to_dict` 而不用 Tortoise 内置的 `.values()`？**

| 需求                     | 内置方案                                      | 本项目方案                                      |
| ------------------------ | --------------------------------------------- | ----------------------------------------------- |
| 排除敏感字段（password） | `.only()` / `.values(*fields)` 需列全字段 | `exclude_fields=["password"]` 黑名单，更简洁  |
| datetime 格式化          | 返回`datetime` 对象，JSON 序列化成 ISO8601  | 统一格式化为`%Y-%m-%d %H:%M:%S`，前端直接展示 |
| 携带 M2M 关联            | 需`.annotate()` 或多次查询                  | `m2m=True` 一次并发拉取（`asyncio.gather`） |

`self._meta` 是 Tortoise 的模型元信息容器：`db_fields` 是所有落库的标量字段名集合（含 `id`、`created_at` 等），`m2m_fields` 是多对多字段名列表。用元信息驱动遍历，**新增字段无需改序列化代码**。

`__fetch_m2m_field` 是私有方法（名称改写为 `_BaseModel__fetch_m2m_field`），内部 `await getattr(self, field).all().values()` 拿到关联记录的 dict 列表，再逐个做 datetime 格式化与字段排除。

**使用示例**：

```python
# 用户列表：需要角色信息，排除密码
data = [await obj.to_dict(m2m=True, exclude_fields=["password"]) for obj in user_objs]
# → {"id":1,"username":"admin","email":"...","created_at":"2024-01-01 12:00:00",
#    "roles":[{"id":1,"name":"管理员","desc":"...","created_at":"..."}]}

# 单个用户：不需要关联
user_dict = await user_obj.to_dict(exclude_fields=["password"])
```

> ⚠️ 列表页对每个对象调用 `to_dict(m2m=True)` 会产生 **N+1 查询**（N 个用户 × M2M 字段数）。数据量大时应改用 Tortoise 的 `prefetch_related` + 手动组装。

#### 5.5.2 Mixin 与组合

```python
class UUIDModel:                                        # 未在任何模型中使用，预留
    uuid = fields.UUIDField(unique=True, pk=False, index=True)

class TimestampMixin:
    created_at = fields.DatetimeField(auto_now_add=True, index=True)   # INSERT 时自动填充
    updated_at = fields.DatetimeField(auto_now=True, index=True)       # 每次 SAVE 自动更新
```

所有业务模型都是 `class Xxx(BaseModel, TimestampMixin)` 的组合，因此统一拥有 `id / created_at / updated_at` 三个基础字段。`auto_now_add` 与 `auto_now` 由 Tortoise 在 ORM 层实现（非数据库 DEFAULT），因此**绕过 ORM 的原生 SQL 插入不会填充时间戳**。

#### 5.5.3 七个业务模型详解

[app/models/admin.py](app/models/admin.py)：

**User**（表名 `user`）

| 字段             | 类型           | 约束                          | 说明                                                        |
| ---------------- | -------------- | ----------------------------- | ----------------------------------------------------------- |
| `username`     | CharField(20)  | unique, index                 | 登录名                                                      |
| `alias`        | CharField(30)  | null                          | 姓名/昵称                                                   |
| `email`        | CharField(255) | unique, index                 | 邮箱（Schema 层用`EmailStr` 校验格式，DB 层是普通字符串） |
| `phone`        | CharField(20)  | null                          | 电话                                                        |
| `password`     | CharField(128) | null                          | Argon2 哈希（约 96 字符）                                   |
| `is_active`    | Boolean        | default=True, index           | 启用/禁用                                                   |
| `is_superuser` | Boolean        | default=False, index          | 超管标记，跳过权限校验                                      |
| `last_login`   | Datetime       | null, index                   | 最后登录时间                                                |
| `roles`        | M2M → Role    | `related_name="user_roles"` | 多对多                                                      |
| `dept_id`      | IntField       | null, index                   | 部门 ID（**弱关联**，未用 ForeignKey）                |

> 📌 `dept_id` 用裸 IntField 而非 `ForeignKeyField`，因此**没有数据库外键约束**，删除部门不会级联/报错，需要业务层自行保证一致性（`users.py` 的列表接口里手动 `await dept_controller.get(id=dept_id)` 拼装 `dept` 字段）。这是一种「用应用层关联换取灵活性」的取舍，代价是失去引用完整性。

**Role**（表名 `role`）：`name`(unique) + `desc` + 两个 M2M（`menus` → Menu，`apis` → Api）。

**Api**（表名 `api`）

| 字段        | 类型                             | 说明                               |
| ----------- | -------------------------------- | ---------------------------------- |
| `path`    | CharField(100), index            | 路由模板，如`/api/v1/user/list`  |
| `method`  | CharEnumField(MethodType), index | GET/POST/PUT/DELETE/PATCH          |
| `summary` | CharField(500), index            | 来自`@router.get(summary="...")` |
| `tags`    | CharField(100), index            | 来自路由的 tags，如「用户模块」    |

`CharEnumField` 在数据库中存**字符串值**（`"GET"`）而非序号，可读性好且枚举顺序变化不影响存量数据。

**Menu**（表名 `menu`）

| 字段          | 类型                       | 前端用途                                               |
| ------------- | -------------------------- | ------------------------------------------------------ |
| `name`      | CharField(20), index       | 菜单标题 →`meta.title`，同时作为**路由 name** |
| `remark`    | JSONField, null            | 预留扩展字段                                           |
| `menu_type` | CharEnumField(MenuType)    | `catalog`（目录）/ `menu`（页面）                  |
| `icon`      | CharField(100), null       | Iconify 图标名 →`meta.icon`                         |
| `path`      | CharField(100), index      | 路由 path（子菜单为相对路径）                          |
| `order`     | IntField, index            | 排序 →`meta.order`                                  |
| `parent_id` | IntField, default=0, index | 自关联父 ID，`0` 表示顶级（**非外键**）        |
| `is_hidden` | Boolean, default=False     | →`isHidden`，控制菜单是否显示                       |
| `component` | CharField(100)             | 组件路径，`Layout` 或 `/system/user`               |
| `keepalive` | Boolean, default=True      | →`meta.keepAlive`，页面缓存                         |
| `redirect`  | CharField(100), null       | 重定向路径                                             |

> 🔴 **重要约束**：`name` 字段被前端直接用作 **vue-router 的路由 name**（见 `buildRoutes`）。vue-router 要求路由 name **全局唯一**，因此**不同菜单不能重名**，否则 `router.addRoute()` 会覆盖前一个同名路由，出现「点 A 菜单打开 B 页面」的诡异现象。数据库层 `Menu.name` **没有 unique 约束**，这个校验只能靠人工/前端表单保证，是一个待加固点。

**Dept**（表名 `dept`）：`name`(unique) + `desc` + `is_deleted`(软删除) + `order` + `parent_id`。

**DeptClosure**（闭包表，无显式 `table` 名 → 默认 `deptclosure`）：`ancestor` + `descendant` + `level`。用于高效查询任意深度的祖先/后代关系。

**AuditLog**（表名默认 `auditlog`）：`user_id / username / module / summary / method / path / status / response_time / request_args(JSON) / response_body(JSON)`。除 `module`/`summary` 外均建索引，支撑多条件查询。

#### 5.5.4 枚举基类

[app/models/enums.py](app/models/enums.py)：

```python
class EnumBase(Enum):
    @classmethod
    def get_member_values(cls):
        return [item.value for item in cls._member_map_.values()]
    @classmethod
    def get_member_names(cls):
        return [name for name in cls._member_names_]

class MethodType(StrEnum):          # 继承标准库 StrEnum（Python 3.11+）
    GET = "GET"; POST = "POST"; PUT = "PUT"; DELETE = "DELETE"; PATCH = "PATCH"
```

`StrEnum` 的成员**既是枚举又是字符串**（`MethodType.GET == "GET"` 为 `True`），这让 `(api.method, api.path)` 元组能与 `request.method`（普通 str）直接比对——这是 [5.3.2](#532-permissioncontrolhas_permission--rbac-判定) 权限判定成立的前提。若用普通 `Enum`，比对会永远失败。

`EnumBase` 提供两个反射工具方法，当前项目中未被使用，是为「枚举值下拉选项」类需求预留的。

---

### 5.6 API 元数据自举（controllers/api.py）★

这是本项目**最有创意**的设计：权限系统所需的 API 清单**不靠人工维护**，而是从 FastAPI 运行时路由表自动采集。

```python
class ApiController(CRUDBase[Api, ApiCreate, ApiUpdate]):
    async def refresh_api(self):
        from app import app                                   # ① 延迟导入避免循环依赖

        # ── 第一步：采集当前代码中「需要鉴权」的路由 ──
        all_api_list = []
        for route in app.routes:
            if isinstance(route, APIRoute) and len(route.dependencies) > 0:   # ②
                all_api_list.append((list(route.methods)[0], route.path_format))

        # ── 第二步：删除数据库中已不存在于代码的废弃 API ──
        delete_api = []
        for api in await Api.all():
            if (api.method, api.path) not in all_api_list:
                delete_api.append((api.method, api.path))
        for method, path in delete_api:
            logger.debug(f"API Deleted {method} {path}")
            await Api.filter(method=method, path=path).delete()

        # ── 第三步：新增或更新（upsert）──
        for route in app.routes:
            if isinstance(route, APIRoute) and len(route.dependencies) > 0:
                method  = list(route.methods)[0]              # ③
                path    = route.path_format                    # ④
                summary = route.summary
                tags    = list(route.tags)[0]                  # ⑤
                api_obj = await Api.filter(method=method, path=path).first()
                if api_obj:
                    await api_obj.update_from_dict(
                        dict(method=method, path=path, summary=summary, tags=tags)
                    ).save()
                else:
                    logger.debug(f"API Created {method} {path}")
                    await Api.create(method=method, path=path, summary=summary, tags=tags)

api_controller = ApiController()
```

**逐点解析**：

1. **延迟导入 `from app import app`** —— 模块加载链是 `app/__init__.py` → `api_router` → `apis.py` → `api_controller`，若在文件顶部 `from app import app` 会拿到**尚未构造完成**的模块对象。放在函数体内，调用时（`lifespan` 阶段或点击「刷新」按钮时）`app` 早已就绪。
2. **`len(route.dependencies) > 0` 的筛选逻辑** —— `app.routes` 包含所有路由（含 `/docs`、`/openapi.json`、`/redoc` 等内置路由）。用「是否声明了 dependencies」作为**「是否需要纳入权限管理」**的判据：

   - `/api/v1/base/access_token`：无依赖 → **不采集**（公开接口）
   - `/api/v1/base/userinfo`：`dependencies=[DependAuth]` → 采集
   - `/api/v1/user/list`：从 `v1_router` 继承了 `DependPermission` → 采集

   ⚠️ 这个约定**必须写进团队规范**：新增需要权限控制的接口，要么所在模块在 `include_router` 时挂了 `dependencies`，要么接口装饰器自己挂。**裸接口不会出现在权限管理页面里**。
3. **`list(route.methods)[0]`** —— `APIRoute.methods` 是 `set[str]`（一个路由可注册多个方法）。本项目每个装饰器只声明一个方法，故取首元素安全。若用 `@router.api_route(methods=["GET","POST"])` 则会**丢失**其中一个方法，属于已知局限。
4. **`route.path_format`** —— 这是 Starlette 的**路径模板**属性，形如 `/api/v1/user/{user_id}`，而 `route.path` 在挂载子路由后也是同样值。用模板而非实际请求路径，保证与数据库中存的字符串稳定一致。

   ⚠️ **与权限比对的耦合**：`PermissionControl` 用的是 `request.url.path`（实际路径，如 `/api/v1/user/123`），而 API 表存的是模板（`/api/v1/user/{user_id}`）。**两者对带路径参数的接口无法匹配**，会导致 403。本项目所有接口都用 Query/Body 传 ID（`/user/delete?user_id=1`），完美规避了这个陷阱。**新增 RESTful 风格路径参数接口时，必须改造 `has_permission` 用 `route.path_regex` 匹配而非字符串相等**。
5. **`list(route.tags)[0]`** —— tags 来自 `include_router(router, tags=["用户模块"])`。取首个 tag 作为「模块名」，前端角色授权页用它分组构建树（`buildApiTree` 按 `path` 前缀分组，`summary` 取 tags 首字母大写）。
6. **删除逻辑先收集再执行** —— 避免在遍历 `await Api.all()` 结果的同时删除记录（虽然 Tortoise 返回的是 list 快照，但分开写更清晰，也便于打日志）。

**触发时机有三处**：

| 时机           | 调用点                                            | 场景                                                                          |
| -------------- | ------------------------------------------------- | ----------------------------------------------------------------------------- |
| 应用启动       | `init_app.init_apis()`（仅 Api 表为空时）       | 全新部署                                                                      |
| 手动点击       | `POST /api/v1/api/refresh` → `refresh_api()` | 开发中新增了接口，想立刻纳管                                                  |
| —（未自动化） | —                                                | ⚠️**每次启动并不会自动同步**，因为 `init_apis` 有 `exists()` 短路 |

> 💡 **改进建议**：把 `init_apis()` 改为无条件调用 `refresh_api()`，即可实现「代码即真相」的自动同步，删除接口后数据库自动清理。当前设计需要开发者记得点「刷新」按钮。

---

### 5.7 全局异常处理（core/exceptions.py）

[app/core/exceptions.py](app/core/exceptions.py) 注册 5 类处理器，把框架/ORM 抛出的异构异常**统一收敛**为项目的响应契约：

```python
async def DoesNotExistHandle(req: Request, exc: DoesNotExist) -> JSONResponse:
    content = dict(code=404, msg=f"Object has not found, exc: {exc}, query_params: {req.query_params}")
    return JSONResponse(content=content, status_code=404)

async def IntegrityHandle(_: Request, exc: IntegrityError) -> JSONResponse:
    return JSONResponse(content=dict(code=500, msg=f"IntegrityError，{exc}"), status_code=500)

async def HttpExcHandle(_: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(content=dict(code=exc.status_code, msg=exc.detail, data=None),
                        status_code=exc.status_code)

async def RequestValidationHandle(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(content=dict(code=422, msg=f"RequestValidationError, {exc}"), status_code=422)

async def ResponseValidationHandle(_: Request, exc: ResponseValidationError) -> JSONResponse:
    return JSONResponse(content=dict(code=500, msg=f"ResponseValidationError, {exc}"), status_code=500)
```

注册（`init_app.register_exceptions`）：

```python
app.add_exception_handler(DoesNotExist, DoesNotExistHandle)       # Tortoise：记录不存在
app.add_exception_handler(HTTPException, HttpExcHandle)           # FastAPI：主动抛出的业务异常
app.add_exception_handler(IntegrityError, IntegrityHandle)        # Tortoise：唯一约束/外键冲突
app.add_exception_handler(RequestValidationError, RequestValidationHandle)   # Pydantic：入参校验失败
app.add_exception_handler(ResponseValidationError, ResponseValidationHandle) # Pydantic：出参校验失败
```

| 异常来源                    | 触发场景                                            | 响应                              |
| --------------------------- | --------------------------------------------------- | --------------------------------- |
| `DoesNotExist`            | `CRUDBase.get(id)` 查不到、`Model.get()` 失败   | 404 + 查询参数回显（便于排错）    |
| `IntegrityError`          | 创建重名用户/角色（unique 约束）、删除被引用记录    | 500 + 数据库错误详情              |
| `HTTPException`           | 代码中主动`raise HTTPException(400, "密码错误!")` | 状态码透传，`detail` → `msg` |
| `RequestValidationError`  | 请求体缺字段、类型不符（如`email` 格式错）        | 422 + Pydantic 详细错误列表       |
| `ResponseValidationError` | `response_model` 声明与实际返回不符               | 500                               |

**关键作用**：没有这些处理器时，Tortoise 的 `DoesNotExist` 会变成 FastAPI 默认的 500 Internal Server Error（因为框架不认识它），前端只看到「服务器异常」而不知道是「记录不存在」。注册后语义准确，且**响应体结构与 `Success/Fail` 完全一致**，前端拦截器无需特判。

> ⚠️ **未覆盖的异常**：`ValueError`、`KeyError`、数据库连接失败等仍会走 FastAPI 默认的 500 处理（返回 `{"detail":"Internal Server Error"}`，**不符合项目契约**）。前端 `resReject` 会用 `data?.msg ?? error.message` 兜底显示，但格式不统一。生产环境建议再加一个 `Exception` 兜底处理器。
>
> ⚠️ **错误信息泄露**：`DoesNotExistHandle` 回显 `req.query_params`、`IntegrityHandle` 回显数据库原始错误（含表名、约束名）、`RequestValidationHandle` 回显 Pydantic 内部结构。开发期极有帮助，**生产环境应收敛为泛化消息 + 服务端日志记录详情**。

---

### 5.8 中间件体系（core/middlewares.py）★

[app/core/middlewares.py](app/core/middlewares.py) 定义了**两种不同基类**的中间件，这是理解本项目中间件行为的关键。

#### 5.8.1 中间件栈的执行顺序

```python
def make_middlewares():
    return [
        Middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS, ...),   # ①
        Middleware(BackGroundTaskMiddleware),                                   # ②
        Middleware(HttpAuditLogMiddleware, methods=[...], exclude_paths=[...]),  # ③
    ]
```

Starlette 把列表**倒序包裹**成洋葱：最后添加的在最内层。因此请求进入顺序是 **① CORS → ② BackGroundTask → ③ AuditLog → 路由**，响应返回顺序是 **路由 → ③ → ② → ①**。

这个顺序是有意为之的：

- CORS 必须在最外层，否则预检请求 `OPTIONS` 会被内层中间件误处理（且审计日志会记录大量无意义的 OPTIONS）。
- BackGroundTask 在 AuditLog 外层，保证**审计日志写完（含 `AuditLog.create` 这个数据库操作）之后**才执行 `BgTasks.execute_tasks()`；反过来，业务代码中通过 `BgTasks.add_task()` 添加的任务也能在响应发出后执行。
- AuditLog 在最内层，能拿到最接近路由的真实响应对象。

#### 5.8.2 SimpleBaseMiddleware：纯 ASGI 轻量基类

```python
class SimpleBaseMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":            # websocket / lifespan 直接透传
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive=receive)
        response = await self.before_request(request) or self.app    # ★ 短路能力
        await response(request.scope, request.receive, send)
        await self.after_request(request)

    async def before_request(self, request: Request):
        return self.app                        # 默认返回下一个 ASGI 应用
    async def after_request(self, request: Request):
        return None
```

**与 Starlette `BaseHTTPMiddleware` 的区别**：

| 维度           | `SimpleBaseMiddleware`（纯 ASGI）             | `BaseHTTPMiddleware`                                             |
| -------------- | ----------------------------------------------- | ------------------------------------------------------------------ |
| 实现层次       | 直接操作`scope/receive/send`                  | 封装了`call_next`，内部用 `anyio` 流桥接                       |
| 性能           | 高（无额外任务与队列）                          | 有已知开销，且**不能与 `BackgroundTasks` 良好协作**        |
| 能否修改响应体 | 需要自己包装`send`                            | `call_next` 返回 `StreamingResponse`，需重建 `body_iterator` |
| 短路返回       | `before_request` 返回任意 ASGI 可调用对象即可 | 直接`return Response(...)`                                       |
| 异常传播       | 自然传播                                        | 有历史坑（异常吞掉/上下文丢失）                                    |

`response = await self.before_request(request) or self.app` 是精妙的一行：`before_request` 若返回 `None`（默认无返回时是 `self.app`，见基类实现），则继续走下游；若返回一个自定义 ASGI 应用/响应，则**直接短路**。`or` 运算符在此利用了「`self.app` 恒为真值」的特性。

> ⚠️ 基类默认 `before_request` 返回 `self.app` 而非 `None`，子类若不覆盖它就会「短路到自己」造成无限递归——实际使用中子类总是覆盖它。这是一个脆弱的设计点。

#### 5.8.3 BackGroundTaskMiddleware：跨层后台任务

```python
class BackGroundTaskMiddleware(SimpleBaseMiddleware):
    async def before_request(self, request):
        await BgTasks.init_bg_tasks_obj()      # 每个请求新建 BackgroundTasks 并放入 ContextVar
    async def after_request(self, request):
        await BgTasks.execute_tasks()          # 响应已发出后执行
```

配合 [core/bgtask.py](app/core/bgtask.py) 与 [core/ctx.py](app/core/ctx.py)：

```python
# ctx.py —— 协程上下文变量
CTX_USER_ID: contextvars.ContextVar[int] = contextvars.ContextVar("user_id", default=0)
CTX_BG_TASKS: contextvars.ContextVar[BackgroundTasks] = contextvars.ContextVar("bg_task", default=None)

# bgtask.py —— 统一管理
class BgTasks:
    @classmethod
    async def init_bg_tasks_obj(cls):
        CTX_BG_TASKS.set(BackgroundTasks())
    @classmethod
    async def get_bg_tasks_obj(cls):
        return CTX_BG_TASKS.get()
    @classmethod
    async def add_task(cls, func, *args, **kwargs):
        bg_tasks = await cls.get_bg_tasks_obj()
        bg_tasks.add_task(func, *args, **kwargs)
    @classmethod
    async def execute_tasks(cls):
        bg_tasks = await cls.get_bg_tasks_obj()
        if bg_tasks.tasks:            # 有任务才执行，避免空调用
            await bg_tasks()
```

**为什么不用 FastAPI 原生的 `BackgroundTasks` 参数注入？**

原生方式要求在路由函数签名里声明 `background_tasks: BackgroundTasks`，然后 `background_tasks.add_task(...)`。这意味着：

- **深层业务代码无法添加任务**——controller/service 层拿不到这个对象，除非层层透传。
- 本项目通过 `ContextVar` 把它变成「**请求级全局可访问**」，任何地方 `await BgTasks.add_task(send_email, user)` 即可，解耦彻底。

**`contextvars` 的协程安全性**：ASGI 服务器（uvicorn）为每个请求创建独立的 `Task`，`ContextVar.set()` 的修改**只在当前 Task 及其子 Task 中可见**，不同请求之间天然隔离。这是它能替代「请求级全局变量」的根本原因。（对比：普通模块级全局变量在并发下会互相污染。）

> 📌 当前代码中**尚无实际调用** `BgTasks.add_task()` 的业务逻辑，这是一套已铺好的基础设施，适用于：发送邮件/短信、异步生成报表、清理临时文件、推送通知等。

#### 5.8.4 HttpAuditLogMiddleware：审计日志（最复杂的中间件）

```python
class HttpAuditLogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, methods: list[str], exclude_paths: list[str]):
        super().__init__(app)
        self.methods = methods                                  # ["GET","POST","PUT","DELETE"]
        self.exclude_paths = exclude_paths                       # 登录/文档接口不记录
        self.audit_log_paths = ["/api/v1/auditlog/list"]          # 查看日志的接口需脱敏
        self.max_body_size = 1024 * 1024                          # 1MB 响应体上限
```

**（1）请求参数采集 `get_request_args`**

```python
async def get_request_args(self, request: Request) -> dict:
    args = {}
    for key, value in request.query_params.items():     # Query 参数
        args[key] = value
    if request.method in ["POST", "PUT", "PATCH"]:
        try:
            body = await request.json()                 # 优先按 JSON 解析
            args.update(body)
        except json.JSONDecodeError:
            try:
                body = await request.form()             # 退化到表单
                for k, v in body.items():
                    if hasattr(v, "filename"):          # UploadFile → 只记文件名
                        args[k] = v.filename
                    elif isinstance(v, list) and v and hasattr(v[0], "filename"):
                        args[k] = [f.filename for f in v]   # 多文件
                    else:
                        args[k] = v
            except Exception:
                pass
    return args
```

要点：

- **Query 与 Body 合并到一个 dict**，简化存储结构（`request_args` 是 JSONField）。同名键时 Body 覆盖 Query。
- **`await request.json()` 可以安全调用**：Starlette 的 `Request.body()` 内部缓存了字节流，后续路由函数再次解析 Body 不会失败。这是 `BaseHTTPMiddleware` 下的一个常见坑点，此处因为读的是同一个 `Request` 实例而安全。
- **文件上传脱敏**：`UploadFile` 对象不可 JSON 序列化，用 `hasattr(v, "filename")` 鸭子类型判断，只记录文件名，避免把二进制写进日志表。
- **多层 try/except 静默降级**：解析失败就不记参数，绝不让审计逻辑影响主流程。

> 🔴 **安全隐患**：登录接口 `/api/v1/base/access_token` 已在 `exclude_paths` 中排除（否则密码会明文入库），但**修改密码 `/base/update_password` 与重置密码 `/user/reset_password` 未被排除**，`old_password`/`new_password` 会以明文写入 `AuditLog.request_args`。生产环境必须加入排除列表或做字段级脱敏。

**（2）响应体采集 `get_response_body` —— 最精巧的部分**

```python
async def get_response_body(self, request: Request, response: Response) -> Any:
    # ① 大小熔断
    content_length = response.headers.get("content-length")
    if content_length and int(content_length) > self.max_body_size:
        return {"code": 0, "msg": "Response too large to log", "data": None}

    # ② 两种响应形态
    if hasattr(response, "body"):
        body = response.body                              # 普通 Response：body 是 bytes
    else:
        body_chunks = []
        async for chunk in response.body_iterator:        # StreamingResponse：迭代器
            if not isinstance(chunk, bytes):
                chunk = chunk.encode(response.charset)
            body_chunks.append(chunk)
        response.body_iterator = self._async_iter(body_chunks)   # ★★★ 重建迭代器
        body = b"".join(body_chunks)

    # ③ 审计日志查询接口自身脱敏（防止「日志里套日志」指数膨胀）
    if any(request.url.path.startswith(path) for path in self.audit_log_paths):
        data = self.lenient_json(body)
        if isinstance(data, dict):
            data.pop("response_body", None)
            if "data" in data and isinstance(data["data"], list):
                for item in data["data"]:
                    item.pop("response_body", None)
        return data

    return self.lenient_json(body)

async def _async_iter(self, items: list[bytes]) -> AsyncGenerator[bytes, None]:
    for item in items:
        yield item
```

**为什么必须重建 `body_iterator`？**

`BaseHTTPMiddleware` 的 `call_next()` 返回的是 `StreamingResponse`，其 `body_iterator` 是**一次性生成器**。中间件为了记录响应体把它消费完之后，Starlette 还要用同一个迭代器把数据发给客户端——此时迭代器已耗尽，客户端会收到**空响应**（这是 Starlette 中间件读取响应体的经典陷阱）。

解决方案就是把已读出的 chunks 缓存下来，用 `_async_iter` 包装成**新的异步生成器**赋回 `response.body_iterator`，让下游能重新消费一遍。

其他细节：

- **`lenient_json`**（宽容解析）：尝试 `json.loads`，失败就返回原始值。因为响应可能是 JSON、纯文本或二进制（文件下载），不能强求。
- **`content-length` 熔断**：超过 1MB 直接不记，防止大列表/文件下载把 `AuditLog` 表撑爆。⚠️ 但**流式响应通常没有 `content-length` 头**，此熔断对 `StreamingResponse` 无效，仍会全量读入内存——是潜在的内存风险点。
- **`audit_log_paths` 自脱敏**：查询审计日志时，响应体里包含历史日志的 `response_body`，若不剔除会形成「日志包含日志的日志」的嵌套膨胀。这段逻辑体现了对递归放大的预判。

**（3）路由元信息反查 `get_request_log`**

```python
async def get_request_log(self, request: Request, response: Response) -> dict:
    data = {"path": request.url.path, "status": response.status_code, "method": request.method}
    # 从 app.routes 中反查该请求命中的路由，取其 tags 与 summary
    app: FastAPI = request.app
    for route in app.routes:
        if (isinstance(route, APIRoute)
                and route.path_regex.match(request.url.path)      # ★ 正则匹配，支持路径参数
                and request.method in route.methods):
            data["module"] = ",".join(route.tags)     # 「用户模块」
            data["summary"] = route.summary           # 「查看用户列表」
    # 从 Header 解 token 拿操作人（不依赖 CTX_USER_ID，因为未认证请求也要记录）
    try:
        token = request.headers.get("token")
        user_obj = await AuthControl.is_authed(token) if token else None
        data["user_id"] = user_obj.id if user_obj else 0
        data["username"] = user_obj.username if user_obj else ""
    except Exception:
        data["user_id"] = 0
        data["username"] = ""
    return data
```

亮点：

- **用 `route.path_regex` 而非字符串相等**匹配路由，因此**带路径参数的接口也能正确记录 module/summary**（比权限校验的精确匹配更健壮）。
- **不复用 `CTX_USER_ID`**：因为 401（未认证）请求也要留下审计痕迹，此时上下文里是默认值 0。这里独立解一次 token，且用 `try/except` 兜住所有失败。
- **副作用注意**：`AuthControl.is_authed(token)` 内部会 `CTX_USER_ID.set(...)`。由于中间件在 `dispatch` 末尾调用它，此时路由已执行完毕，覆盖上下文不影响业务；但如果 Token 无效会抛 `HTTPException`，被 `except Exception` 吞掉。

**（4）dispatch 主流程与耗时统计**

```python
async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
    start_time = datetime.now()
    await self.before_request(request)                  # 采集请求参数 → request.state
    response = await call_next(request)                 # 执行下游（含路由与其他中间件）
    end_time = datetime.now()
    process_time = int((end_time.timestamp() - start_time.timestamp()) * 1000)   # 毫秒
    await self.after_request(request, response, process_time)
    return response
```

```python
async def after_request(self, request, response, process_time):
    if request.method in self.methods:                       # 方法过滤
        for path in self.exclude_paths:
            if re.search(path, request.url.path, re.I) is not None:
                return                                        # 路径排除（正则、忽略大小写）
        data = await self.get_request_log(request=request, response=response)
        data["response_time"] = process_time
        data["request_args"] = request.state.request_args     # before_request 存的
        data["response_body"] = await self.get_response_body(request, response)
        await AuditLog.create(**data)                         # ★ 同步写库（阻塞响应返回）
    return response
```

- **`request.state` 跨阶段传值**：Starlette 的 `Request.state` 是请求级容器，`before_request` 存、`after_request` 取，避免重复解析 Body。
- **`re.search` 而非 `==`**：`exclude_paths` 支持正则，如 `"/docs"` 能匹配 `/docs` 与 `/docs/oauth2-redirect`。
- ⚠️ **`await AuditLog.create()` 在响应返回前执行**，日志写库的耗时会**累加到用户感知延迟**上。虽然 `process_time` 记录的是路由耗时（不含日志写入），但客户端拿到响应要等日志落库。改进方向：改用 `BgTasks.add_task(AuditLog.create, **data)` 异步写入，代价是进程崩溃时可能丢日志。
- ⚠️ **`response.body_iterator` 被消费后重建**，对于 `FileResponse`/大型流式下载会**全量载入内存**，需结合 `exclude_paths` 排除下载接口。

---

### 5.9 统一响应体（schemas/base.py）

[app/schemas/base.py](app/schemas/base.py) 的三个类都是 **`JSONResponse` 的子类**而非 Pydantic Model：

```python
class Success(JSONResponse):
    def __init__(self, code: int = 200, msg: Optional[str] = "OK",
                 data: Optional[Any] = None, **kwargs):
        content = {"code": code, "msg": msg, "data": data}
        content.update(kwargs)                                  # 允许扩展字段
        super().__init__(content=content, status_code=code)      # ★ HTTP 状态码 = 业务码
```

**为什么继承 `JSONResponse` 而不是用 Pydantic Model + `response_model`？**

| 方案                               | 优点                                                                                                                | 缺点                                                                          |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| 继承`JSONResponse`（本项目）     | 可在**任意位置** `return Success(...)` 或 `return Fail(...)`，同一函数返回不同结构；`**kwargs` 灵活扩展 | **无 OpenAPI Schema**，Swagger 文档的 Response 部分为空；无出参类型校验 |
| Pydantic Model +`response_model` | 自动文档、自动校验、类型安全                                                                                        | 一个接口只能有一种响应结构；异常响应需要额外处理                              |

本项目选择前者，代价是 `/docs` 页面看不到响应示例（只能看到 `summary` 与请求参数）。**`status_code=code` 让 HTTP 状态码与业务码保持一致**，这样前端 axios 的 `resReject`（处理 4xx/5xx）与 `resResolve`（处理 2xx 但 `code!==200`）两条路径都能覆盖，`Fail(code=400)` 会真正返回 HTTP 400。

`SuccessExtra` 额外携带分页元信息：

```python
content = {"code": code, "msg": msg, "data": data,
           "total": total, "page": page, "page_size": page_size}
```

对应前端 `CrudTable.vue` 的解构：`const { data, total } = await props.getData({...})` —— 拦截器已经把 `{code,msg,data,total,...}` 整体 resolve 出来了（`resResolve` 返回的是 `data` 即整个响应体对象，不是 `data.data`），所以能直接取 `total`。

---

### 5.10 路由层实现范式（api/v1/）

以 [users.py](app/api/v1/users/users.py) 为标准范式，六个业务模块高度同构：

```python
router = APIRouter()

@router.get("/list", summary="查看用户列表")
async def list_user(
    page: int = Query(1, description="页码"),
    page_size: int = Query(10, description="每页数量"),
    username: str = Query("", description="用户名称，用于搜索"),
    email: str = Query("", description="邮箱地址"),
    dept_id: int = Query(None, description="部门ID"),
):
    q = Q()
    if username:  q &= Q(username__contains=username)     # 动态拼接查询条件
    if email:     q &= Q(email__contains=email)
    if dept_id is not None: q &= Q(dept_id=dept_id)
    total, user_objs = await user_controller.list(page=page, page_size=page_size, search=q)
    data = [await obj.to_dict(m2m=True, exclude_fields=["password"]) for obj in user_objs]
    for item in data:                                     # 手动关联部门（因 dept_id 非外键）
        dept_id = item.pop("dept_id", None)
        item["dept"] = await (await dept_controller.get(id=dept_id)).to_dict() if dept_id else {}
    return SuccessExtra(data=data, total=total, page=page, page_size=page_size)
```

**范式要点**：

1. **`Query(default, description=...)`** —— `description` 会出现在 Swagger 文档的参数说明里，是「代码即文档」的体现。`Query(...)`（Ellipsis）表示必填，如 `get_user` 的 `user_id`。
2. **`Q()` 动态拼接** —— Tortoise 的 Q 对象支持 `&=`（AND）与 `|=`（OR）运算，从空条件开始按用户输入增量拼接，避免了大量 if-else 分支写死查询串。`__contains` 翻译成 `LIKE '%xxx%'`，`__icontains` 是大小写不敏感版本（`auditlog.py` 用的就是它）。
3. **`Body(..., embed=True)`** —— `reset_password` 只有一个 `user_id` 参数，若不用 `embed=True`，FastAPI 会把它当作 Query 参数；加了之后请求体是 `{"user_id": 1}` 而非裸 `1`。
4. **删除用 `DELETE` + Query** —— `@router.delete("/delete")` 配 `user_id: int = Query(...)`，即 `DELETE /api/v1/user/delete?user_id=1`。这偏离了 RESTful（应为 `DELETE /users/{id}`），但**统一了风格**且规避了 [5.6](#56-api-元数据自举controllersapipy) 中提到的「路径参数与权限精确匹配冲突」问题。
5. **`Fail` 与 `HTTPException` 并存** —— `create_user` 用 `return Fail(code=400, msg=...)`，`create_role` 用 `raise HTTPException(400, ...)`。两者最终响应结构一致（后者经 `HttpExcHandle` 转换），但**前者会跳过后续代码，后者会中断调用栈**。项目内两种风格混用，建议统一。
6. **业务校验前置** —— `delete_menu` 先 `count()` 子菜单，有则拒绝删除：
   ```python
   child_menu_count = await menu_controller.model.filter(parent_id=id).count()
   if child_menu_count > 0:
       return Fail(msg="Cannot delete a menu with child menus")
   ```

   这类「删除前检查引用」的逻辑在路由层，属于**可下沉到 controller** 的改进点。

**菜单树形列表的递归实现**（[menus.py](app/api/v1/menus/menus.py)）：

```python
@router.get("/list", summary="查看菜单列表")
async def list_menu(page: int = Query(1), page_size: int = Query(10)):
    async def get_menu_with_children(menu_id: int):
        menu = await menu_controller.model.get(id=menu_id)
        menu_dict = await menu.to_dict()
        child_menus = await menu_controller.model.filter(parent_id=menu_id).order_by("order")
        menu_dict["children"] = [await get_menu_with_children(c.id) for c in child_menus]  # 递归
        return menu_dict

    parent_menus = await menu_controller.model.filter(parent_id=0).order_by("order")
    res_menu = [await get_menu_with_children(m.id) for m in parent_menus]
    return SuccessExtra(data=res_menu, total=len(res_menu), page=page, page_size=page_size)
```

递归深度不限（对比 `base.py` 的 `usermenu` 只支持两级），且**按 `order` 排序**。⚠️ 每个节点发 2 条 SQL（`get` + `filter children`），菜单多时查询数呈线性增长；且 `page/page_size` 参数被接收但**未实际用于分页**（`total` 是顶级菜单数），属于树形数据的常见处理——树不分页。

**部门树的双实现**（[controllers/dept.py](app/controllers/dept.py)）：

```python
async def get_dept_tree(self, name):
    q = Q()
    q &= Q(is_deleted=False)                  # 只取未软删除的
    if name: q &= Q(name__contains=name)
    all_depts = await self.model.filter(q).order_by("order")    # ★ 一次查全表

    def build_tree(parent_id):                # 内存中递归组装
        return [
            {"id": d.id, "name": d.name, "desc": d.desc, "order": d.order,
             "parent_id": d.parent_id, "children": build_tree(d.id)}
            for d in all_depts if d.parent_id == parent_id
        ]
    return build_tree(0)
```

对比菜单树的「数据库递归」，部门树用**「一次查全 + 内存递归」**，只需 1 条 SQL，效率更高（代价是部门数极大时内存占用高，且每层都要全量扫描 `all_depts`，时间复杂度 O(n·depth)）。

> ⚠️ **搜索的语义缺陷**：当传入 `name` 过滤时，若命中的是子部门而其父部门未命中，`build_tree(0)` 从顶级开始构建会**找不到这个子部门**（因为它的 `parent_id` 指向的父节点不在 `all_depts` 里），结果为空树。正确的做法是先按名称找出命中节点及其所有祖先。

---

### 5.11 部门闭包表（DeptClosure）实现

[controllers/dept.py](app/controllers/dept.py) 用**闭包表（Closure Table）**模式管理树形层级，这是关系型数据库存储树的经典方案之一。

**闭包表原理**：为树中**每一对（祖先, 后代）**存一行，包括自己到自己（`level=0`）。

```
部门树：  总公司(1)
            ├── 研发中心(2)
            │     └── 前端组(3)
            └── 市场部(4)

DeptClosure 表内容：
 ancestor | descendant | level
    1     |     1      |   0      ← 自身
    1     |     2      |   1
    1     |     3      |   2
    1     |     4      |   1
    2     |     2      |   0
    2     |     3      |   1
    3     |     3      |   0
    4     |     4      |   0
```

**优势**：查询任意节点的所有后代 = `WHERE ancestor = ?`；查询所有祖先 = `WHERE descendant = ?`；查询深度 = `level` 字段。**都是单条索引查询，无需递归 CTE**。

**插入逻辑**：

```python
async def update_dept_closure(self, obj: Dept):
    parent_depts = await DeptClosure.filter(descendant=obj.parent_id)   # ① 父级的所有祖先链
    dept_closure_objs = []
    for item in parent_depts:                                            # ② 继承并 level+1
        dept_closure_objs.append(
            DeptClosure(ancestor=item.ancestor, descendant=obj.id, level=item.level + 1))
    dept_closure_objs.append(DeptClosure(ancestor=obj.id, descendant=obj.id, level=0))  # ③ 自身
    await DeptClosure.bulk_create(dept_closure_objs)                     # ④ 批量插入
```

以「新建前端组(3)，父为研发中心(2)」为例：

- ① 查 `descendant=2` 的记录 → `[(1,2,level=1), (2,2,level=0)]`
- ② 生成 `(1,3,level=2)`、`(2,3,level=1)`
- ③ 追加 `(3,3,level=0)`
- ④ 一次 `bulk_create` 三条

**事务保障**：

```python
@atomic()                                   # ★ tortoise.transactions.atomic
async def create_dept(self, obj_in: DeptCreate):
    if obj_in.parent_id != 0:
        await self.get(id=obj_in.parent_id)   # 校验父部门存在（不存在抛 DoesNotExist → 回滚）
    new_obj = await self.create(obj_in=obj_in)
    await self.update_dept_closure(new_obj)
```

`@atomic()` 装饰器把整个方法包在一个数据库事务里，任何异常都会回滚，保证「部门记录」与「闭包关系」的**原子一致性**——不会出现部门建了但关系没建的脏数据。

**更新（换父级）逻辑**：

```python
@atomic()
async def update_dept(self, obj_in: DeptUpdate):
    dept_obj = await self.get(id=obj_in.id)
    if dept_obj.parent_id != obj_in.parent_id:            # 父级变了才动闭包表
        await DeptClosure.filter(ancestor=dept_obj.id).delete()      # 删除它作为祖先的所有关系
        await DeptClosure.filter(descendant=dept_obj.id).delete()    # 删除它作为后代的所有关系
        await self.update_dept_closure(dept_obj)                     # 重建
    dept_obj.update_from_dict(obj_in.model_dump(exclude_unset=True))
    await dept_obj.save()
```

> 🔴 **已知缺陷（重要）**：这段代码有**两个 bug**，二次开发时务必注意：
>
> 1. **`update_dept_closure(dept_obj)` 传入的是内存中的旧对象**，此时 `dept_obj.parent_id` 还是**旧值**（`update_from_dict` 在后面才执行）。因此重建的闭包关系仍挂在旧父级下，等于白删白建。正确做法是先 `update_from_dict` 再重建闭包。
> 2. **未处理子树**：删除 `ancestor=dept_obj.id` 会连带删掉「该部门所有后代」的关系记录，但重建时只恢复了该部门自身的祖先链，**其原有子部门的闭包记录永久丢失**。正确的换父级算法需要：先摘除子树（删除 `descendant IN (子树) AND ancestor NOT IN (子树)` 的记录），再为子树中每个节点重新计算与新祖先链的关系。
>
> 另外 `update_dept_closure` 中残留了一行调试代码 `print(i.ancestor, i.descendant)`，应改为 `logger.debug(...)` 或删除。
>
> **实用建议**：由于 `Dept` 表本身已有 `parent_id`，而 `get_dept_tree` 也是**基于 `parent_id` 递归构建**、完全没用到 `DeptClosure`，闭包表目前处于「写入但无人读取」的状态。若不需要「查询某部门下所有层级子部门」这类需求，可以考虑移除闭包表简化逻辑；若需要，则应先修复上述两个 bug。

**软删除**：

```python
@atomic()
async def delete_dept(self, dept_id: int):
    obj = await self.get(id=dept_id)
    obj.is_deleted = True                   # 只标记，不物理删除
    await obj.save()
    await DeptClosure.filter(descendant=dept_id).delete()    # 但关系记录被物理删除
```

`get_dept_tree` 中 `q &= Q(is_deleted=False)` 过滤掉软删除记录。⚠️ 同样存在**未处理子部门**的问题：删除父部门后，子部门 `is_deleted` 仍为 `False`，会成为「孤儿节点」，在树中因找不到父节点而消失（`build_tree(0)` 从顶级递归，孤儿不可达），实际上等同于隐藏，但数据残留。

---

### 5.12 前端启动与构建体系

#### 5.12.1 入口链路

```
index.html（内嵌白屏 loading）
   └─ <script type="module" src="/src/main.js">
          └─ setupApp()
               ├─ createApp(App)
               ├─ setupStore(app)          # createPinia + app.use
               ├─ await setupRouter(app)   # ★ 异步：先 addDynamicRoutes() 再装守卫
               ├─ setupDirectives(app)     # v-permission
               ├─ app.use(useResize)       # 窗口尺寸响应式
               ├─ app.use(i18n)
               └─ app.mount('#app')        # 挂载后 loading 骨架被替换
```

**为什么 `setupRouter` 必须 `await`**？`addDynamicRoutes()` 内部要发 HTTP 请求（拉用户信息与菜单），若不等待就 `mount`，首屏会在动态路由注册完成前渲染，导致刷新页面时短暂 404 或白屏。这是「后端动态路由」方案的必要代价。

**白屏优化**：[index.html](web/index.html) 在 `#app` 内部预置了一个纯 CSS/JS 的 loading 动画（`public/resource/loading.css` + `loading.js`），Vue 挂载时整个 `#app` 内容被替换，loading 自然消失。用户从访问到看到界面之间**不会遇到白屏**，这是 SPA 首屏体验的常见优化手法。`<%= title %>` 由 `vite-plugin-html` 从 `.env` 的 `VITE_TITLE` 注入。

#### 5.12.2 Vite 配置剖析

[web/vite.config.js](web/vite.config.js)：

```js
export default defineConfig(({ command, mode }) => {
  const srcPath = getSrcPath()          // <root>/src
  const rootPath = getRootPath()        // <root>
  const isBuild = command === 'build'

  const env = loadEnv(mode, process.cwd())     // 加载 .env / .env.[mode]
  const viteEnv = convertEnv(env)              // 字符串 'true'/'false' → 布尔，VITE_PORT → 数字
  const { VITE_PORT, VITE_PUBLIC_PATH, VITE_USE_PROXY, VITE_BASE_API } = viteEnv

  return {
    base: VITE_PUBLIC_PATH || '/',
    resolve: { alias: { '~': rootPath, '@': srcPath } },   // ~ → web/，@ → web/src/
    define: viteDefine,                                     // 注入全局常量 _BUILD_TIME_
    plugins: createVitePlugins(viteEnv, isBuild),
    server: {
      host: '0.0.0.0', port: VITE_PORT, open: true,
      proxy: VITE_USE_PROXY ? { [VITE_BASE_API]: PROXY_CONFIG[VITE_BASE_API] } : undefined,
    },
    build: {
      target: 'es2015',
      outDir: OUTPUT_DIR || 'dist',
      reportCompressedSize: false,       // 关闭 gzip 体积报告，加快构建
      chunkSizeWarningLimit: 1024,       // chunk 超 1MB 才警告
    },
  }
})
```

**别名约定**（`jsconfig.json` 同步声明，供编辑器智能提示）：

| 别名  | 指向           | 用途                                               |
| ----- | -------------- | -------------------------------------------------- |
| `@` | `web/src`    | 业务代码：`@/api`、`@/store`、`@/utils`      |
| `~` | `web/`（根） | 根级目录：`~/settings`（theme.json）、`~/i18n` |

**开发代理**（[build/constant.js](web/build/constant.js)）：

```js
export const PROXY_CONFIG = {
  '/api/v1': { target: 'http://127.0.0.1:9999', changeOrigin: true },
}
```

前端 `baseURL = '/api/v1'`（来自 `.env.development`），请求 `/api/v1/user/list` 被 Vite Dev Server 转发到 `http://127.0.0.1:9999/api/v1/user/list`（**无 rewrite**，路径原样透传，因为后端路由前缀恰好也是 `/api/v1`）。文件中还保留了一段被注释的「`/api` → `/api/v1` 带 rewrite」配置，是另一种可选方案。

**这样做的价值**：浏览器看到的是同源请求（`localhost:3100/api/v1/...`），彻底规避开发期跨域问题，后端的 `CORSMiddleware` 只在前后端分离部署时才真正起作用。

#### 5.12.3 插件体系（build/plugin/）

```js
export function createVitePlugins(viteEnv, isBuild) {
  const plugins = [vue(), ...unplugin, configHtmlPlugin(viteEnv, isBuild), Unocss()]
  if (viteEnv.VITE_USE_COMPRESS) plugins.push(viteCompression({ algorithm: viteEnv.VITE_COMPRESS_TYPE || 'gzip' }))
  if (isBuild) plugins.push(visualizer({ open: true, gzipSize: true, brotliSize: true }))
  return plugins
}
```

`unplugin` 数组（[build/plugin/unplugin.js](web/build/plugin/unplugin.js)）是**开发体验的核心**：

```js
AutoImport({ imports: ['vue', 'vue-router'], dts: false })
// → ref/computed/watch/onMounted/useRouter/useRoute 等无需 import 即可使用

Icons({
  compiler: 'vue3',
  customCollections: { custom: FileSystemIconLoader(customIconPath) },  // src/assets/svg
  scale: 1, defaultClass: 'inline-block',
})
// → <icon-custom-logo /> 直接对应 src/assets/svg/logo.svg

Components({
  resolvers: [
    NaiveUiResolver(),                                          // n-button → 自动按需引入
    IconsResolver({ customCollections: ['custom'], componentPrefix: 'icon' }),
  ],
  dts: false,
})

createSvgIconsPlugin({
  iconDirs: [customIconPath],
  symbolId: 'icon-custom-[dir]-[name]',      // SvgIcon.vue 用 <use :href="`#${symbolId}`">
  inject: 'body-last',
  customDomId: '__CUSTOM_SVG_ICON__',
})
```

**自动导入的代价**：源码里看不到 `import { ref } from 'vue'`，新成员容易困惑；ESLint 会报 `no-undef`。项目通过 [.eslint-global-variables.json](web/.eslint-global-variables.json) 显式声明了约 50 个全局变量来解决。**新增自动导入的 API 必须同步该文件**。`dts: false` 表示不生成 `.d.ts`（项目是纯 JS）。

`visualizer({ open: true })` 会在每次 `pnpm build` 后**自动打开浏览器**展示 `stats.html` 体积分析图，便于排查打包体积问题。

#### 5.12.4 UnoCSS 原子化样式

[web/unocss.config.js](web/unocss.config.js)：

```js
presets: [presetUno(), presetAttributify()],     // ★ attributify 是关键
shortcuts: [
  ['wh-full', 'w-full h-full'],
  ['f-c-c', 'flex justify-center items-center'],
  ['flex-col', 'flex flex-col'],
  ['absolute-center', 'absolute-lt f-c-c wh-full'],
  ['text-ellipsis', 'truncate'],
],
rules: [
  [/^bc-(.+)$/, ([, color]) => ({ 'border-color': `#${color}` })],   // bc-eee → border-color:#eee
  ['card-shadow', { 'box-shadow': '0 1px 2px -2px #00000029, ...' }],
],
theme: {
  colors: {
    primary: 'var(--primary-color)',       // ★ 桥接 Naive UI 的 CSS 变量
    info: 'var(--info-color)', success: 'var(--success-color)',
    warning: 'var(--warning-color)', error: 'var(--error-color)',
    dark: '#18181c',
  },
},
```

**`presetAttributify` 的效果**：可以把类名当作 HTML 属性写，大幅提升模板可读性：

```html
<!-- 传统写法 -->
<div class="flex items-center justify-between border-b bg-white px-15">

<!-- attributify 写法（本项目风格） -->
<div flex items-center justify-between border-b bg-white px-15>
<section flex-1 overflow-hidden bg-hex-f5f6fb dark:bg-hex-101014>
<header class="flex items-center border-b bg-white px-15 bc-eee" dark="bg-dark border-0">
```

`dark="bg-dark border-0"` 是**分组暗黑模式**写法，等价于 `dark:bg-dark dark:border-0`。

**主题色打通机制**：Naive UI 的主题色通过 [AppProvider.vue](web/src/components/common/AppProvider.vue) 的 `setupCssVar()` 写入 CSS 变量：

```js
function setupCssVar() {
  const common = naiveThemeOverrides.common            // 来自 settings/theme.json
  for (const key in common) {
    useCssVar(`--${kebabCase(key)}`, document.documentElement).value = common[key] || ''
    // primaryColor → --primary-color
  }
}
```

UnoCSS 的 `theme.colors.primary = 'var(--primary-color)'` 再引用这个变量，于是**改一处 `theme.json`，Naive UI 组件与所有 `text-primary`/`bg-primary` 原子类同步变色**。这是两套样式体系联动的漂亮设计。

---

### 5.13 状态管理（Pinia）

四个 store 各司其职，通过 [store/index.js](web/src/store/index.js) 的 `setupStore(app)` 统一装载。

#### 5.13.1 permission store —— 动态路由的心脏

[store/modules/permission/index.js](web/src/store/modules/permission/index.js)：

```js
function buildRoutes(routes = []) {
  return routes.map((e) => {
    const route = {
      name: e.name,                                  // ★ 后端菜单名直接作路由 name
      path: e.path,
      component: shallowRef(Layout),                 // 一级：布局组件
      isHidden: e.is_hidden,
      redirect: e.redirect,
      meta: { title: e.name, icon: e.icon, order: e.order, keepAlive: e.keepalive },
      children: [],
    }
    if (e.children && e.children.length > 0) {
      route.children = e.children.map((c) => ({
        name: c.name,
        path: c.path,
        component: vueModules[`/src/views${c.component}/index.vue`],   // ★ glob 映射
        isHidden: c.is_hidden,
        meta: { title: c.name, icon: c.icon, order: c.order, keepAlive: c.keepalive },
      }))
    } else {
      route.children.push({                           // 无子菜单 → 造一个默认子路由
        name: `${e.name}Default`,
        path: '',
        component: vueModules[`/src/views${e.component}/index.vue`],
        isHidden: true,
        meta: { ... },
      })
    }
    return route
  })
}
```

**关键技术点**：

1. **`shallowRef(Layout)`** —— `Layout` 是组件对象（含大量嵌套响应式属性），用普通 `ref` 会被深度代理，产生无意义的性能开销甚至警告。`shallowRef` 只做顶层响应式，是**在 JS 变量中持有组件对象的标准做法**。
2. **`vueModules` 的 glob 映射** —— 来自 [routes/index.js](web/src/router/routes/index.js)：

   ```js
   const vueModules = import.meta.glob('@/views/**/index.vue')     // 懒加载版（返回 () => Promise）
   const modules = import.meta.glob('@/views/**/route.js', { eager: true })   // 约定式路由（当前未使用）
   ```

   `import.meta.glob` 是 **Vite 编译期宏**，构建时被静态展开成一个对象字面量：

   ```js
   {
     '/src/views/system/user/index.vue': () => import('/src/views/system/user/index.vue'),
     '/src/views/system/role/index.vue': () => import('/src/views/system/role/index.vue'),
     '/src/views/workbench/index.vue':   () => import('/src/views/workbench/index.vue'),
     ...
   }
   ```

   **键是绝对路径字符串**，因此拼接 `/src/views${component}/index.vue` 必须与 glob 输出的键格式**完全一致**（包括 `/src/` 前缀、无 `@` 别名）。这就是为什么 `@` 别名在 glob 里不能用——Vite 会把 `@/views/**` 解析后输出真实路径作为键。

   由于返回的是**函数**（`() => import(...)`），vue-router 天然把它当作异步组件处理，实现**按路由分包懒加载**：用户访问「用户管理」时才下载对应的 chunk。
3. **无子菜单的默认子路由** —— 数据库里「一级菜单」`component="/top-menu"` 且无子菜单。若直接把 `component` 挂在一级路由上，页面会渲染在**根级**而非 Layout 内部（丢失侧边栏和头部）。因此这里统一把一级路由的 `component` 设为 Layout，再补一个 `path: ''`、`isHidden: true` 的子路由承载真实组件。这是「后端菜单树 → 前端 Layout 嵌套路由」的适配层。
4. **字段命名转换** —— 后端 snake_case（`is_hidden`、`keepalive`）→ 前端 camelCase（`isHidden`、`keepAlive`）。这个映射表是**前后端契约的一部分**，改任一侧都要同步。

**Store 的 getters 派生视图**：

```js
getters: {
  routes() { return basicRoutes.concat(this.accessRoutes) },        // 静态 + 动态
  menus()  { return this.routes.filter(r => r.name && !r.isHidden) }, // 过滤出可显示菜单
  apis()   { return this.accessApis },
}
```

`SideMenu.vue` 直接消费 `permissionStore.menus`，因为是 computed getter，`accessRoutes` 变化后菜单自动重渲染。

#### 5.13.2 user store —— 登出的联动清理

```js
async logout() {
  const { resetTags } = useTagsStore()
  const { resetPermission } = usePermissionStore()
  removeToken()              // ① 清 localStorage 的 ACCESS_TOKEN
  resetTags()                // ② 清多标签页
  resetPermission()          // ③ 清 accessRoutes/accessApis（$reset 回初始 state）
  resetRouter()              // ④ 移除所有动态路由，只保留 basicRoutes
  this.$reset()              // ⑤ 清 userInfo
  toLogin()                  // ⑥ 跳转 /login?redirect=当前路径
}
```

**六步清理缺一不可**，否则会出现「换了账号还看到上个账号的菜单」这类幽灵问题。其中 `resetRouter()` 的实现值得注意：

```js
export async function resetRouter() {
  const basicRouteNames = getRouteNames(basicRoutes)     // 递归收集静态路由的所有 name
  router.getRoutes().forEach((route) => {
    if (!basicRouteNames.includes(route.name)) router.removeRoute(route.name)
  })
}
```

vue-router **没有 `removeAllRoutes()` API**，只能逐个 `removeRoute(name)`。因此必须先用 `getRouteNames` 递归展开（含 children）拿到「白名单」，再遍历当前所有路由删除不在白名单中的。

`getUserInfo()` 内部还有一层 401 防御：

```js
const res = await api.getUserInfo()
if (res.code === 401) { this.logout(); return }
```

不过由于 axios 拦截器 `resReject` 已经在 401 时调用 `logout()`，这里是**双保险**（且实际上 `code===401` 的响应会走 `resReject` 而非 resolve，这个分支基本不会触发）。

#### 5.13.3 app store —— UI 状态与 KeepAlive 控制

```js
state() {
  const isDark = useDark()                       // @vueuse/core，自动读写 localStorage + prefers-color-scheme
  return {
    reloadFlag: true,        // 控制 AppMain 的 v-if，实现「刷新当前页」
    collapsed: false,        // 侧边栏折叠
    fullScreen: true,
    aliveKeys: {},           // KeepAlive 的 key 覆盖表
    isDark,
    locale: lStorage.get('locale') || 'en',
  }
}
```

**`reloadPage()` 的刷新技巧**：

```js
async reloadPage() {
  $loadingBar.start()
  this.reloadFlag = false            // v-if 为 false → 组件被销毁
  await nextTick()                   // 等待 DOM 更新
  this.reloadFlag = true             // 重新渲染 → 相当于「原地刷新」
  setTimeout(() => {
    document.documentElement.scrollTo({ left: 0, top: 0 })
    $loadingBar.finish()
  }, 100)
}
```

这是 Vue 中「不刷新浏览器但重新执行组件 setup」的标准手法，比 `location.reload()` 优雅得多（不丢 SPA 状态、不重新下载资源）。`SideMenu` 中点击**当前已激活的菜单**时会调用它，实现「点自己 = 刷新」。

**`aliveKeys` 与 KeepAlive 的配合**（[AppMain.vue](web/src/layout/components/AppMain.vue)）：

```html
<router-view v-slot="{ Component, route }">
  <KeepAlive :include="keepAliveRouteNames">
    <component :is="Component"
               v-if="appStore.reloadFlag"
               :key="appStore.aliveKeys[route.name] || route.fullPath" />
  </KeepAlive>
</router-view>
```

- **`:include="keepAliveRouteNames"`** —— 只缓存 `meta.keepAlive === true` 的路由（来自数据库 Menu 的 `keepalive` 字段）。
- **`:key`** —— 默认用 `route.fullPath`（含 query），意味着 `/user/list?page=1` 与 `?page=2` 是**两个不同的缓存实例**。若想让同一路由不同参数共用缓存，可通过 `setAliveKeys(routeName, customKey)` 覆盖。
- **`v-if="reloadFlag"`** —— 与 `reloadPage()` 联动。

> ⚠️ `keepAliveRouteNames` 用 `const allRoutes = router.getRoutes()` 在 **setup 时取一次快照**，不是响应式的。动态路由是在 `setupRouter` 中 `await addDynamicRoutes()` 之后才注册的，而 `AppMain` 属于 Layout，只在登录后才挂载，此时路由已齐备，所以实际可用；但**登录后再新增菜单（不刷新页面）不会更新这个列表**，KeepAlive 对新路由不生效。改进方式：改成 `computed(() => router.getRoutes().filter(...))`。

#### 5.13.4 tags store —— 多标签页

```js
addTag(tag = {}) {
  this.setActiveTag(tag.path)
  if (WITHOUT_TAG_PATHS.includes(tag.path) || this.tags.some(item => item.path === tag.path)) return
  this.setTags([...this.tags, tag])
}
removeTag(path) {
  if (path === this.activeTag) {                  // 关闭的是当前激活标签 → 跳到相邻标签
    router.push(this.activeIndex > 0 ? this.tags[this.activeIndex - 1].path
                                     : this.tags[this.activeIndex + 1].path)
  }
  this.setTags(this.tags.filter(t => t.path !== path))
}
```

- `WITHOUT_TAG_PATHS = ['/404', '/login']`（[helpers.js](web/src/store/modules/tags/helpers.js)）——这两个页面不产生标签。
- **持久化**：`tags` 与 `activeTag` 都写入 localStorage，且 store 初始化时从 localStorage 读取（`state() { return { tags: tags || [], activeTag: activeTag || '' } }`），因此**刷新页面标签栏不丢失**。
- `removeLeft` / `removeRight` / `removeOther` 对应右键菜单的三种批量关闭，都包含「若当前激活标签被关掉了，则跳到剩余标签的最后一个」的兜底逻辑。
- 标签的添加时机在 [tags/index.vue](web/src/layout/components/tags/index.vue) 的 `watch(() => route.path, ..., { immediate: true })`，路由一变就 `addTag({name, path: fullPath, title: meta.title})`。

---

### 5.14 路由系统与守卫

#### 5.14.1 静态路由表

[routes/index.js](web/src/router/routes/index.js) 中的 `basicRoutes` 是**不依赖后端**的骨架路由：

| name       | path               | 说明                                                             |
| ---------- | ------------------ | ---------------------------------------------------------------- |
| —（无名） | `/`              | `redirect: '/workbench'`，`meta.order=0`                     |
| 工作台     | `/workbench`     | Layout + 子路由`''`，`meta.affix=true`（固定标签，不可关闭） |
| 个人中心   | `/profile`       | Layout + 子路由，`isHidden: true`（不在菜单显示）              |
| ErrorPage  | `/error-page`    | Layout + 4 个子页（401/403/404/500）                             |
| 403 / 404  | `/403`、`/404` | 无 Layout 的独立页，`isHidden`                                 |
| Login      | `/login`         | 独立页                                                           |

```js
export const NOT_FOUND_ROUTE = { name: 'NotFound', path: '/:pathMatch(.*)*', redirect: '/404', isHidden: true }
export const EMPTY_ROUTE = { name: 'Empty', path: '/:pathMatch(.*)*', component: null }
```

**两个通配路由的妙用**：

- **`EMPTY_ROUTE`** —— **未登录**时注册它。因为 `path: '/:pathMatch(.*)*'` 匹配一切且 `component: null`，任何 URL 都渲染空白而不会跳到 404 页面。这避免了「未登录用户刷新页面 → 触发 404 → 又被守卫重定向到 login」的闪烁。登录成功后 `addDynamicRoutes` 会显式 `router.removeRoute('Empty')`。
- **`NOT_FOUND_ROUTE`** —— **登录后**才注册，且必须在动态路由**全部添加完之后**追加。因为 vue-router 按注册顺序匹配，通配路由若先注册会吞掉所有后续路由。

**i18n 与路由 name 的耦合**：

```js
const { t } = i18n.global
name: t('views.workbench.label_workbench'),   // 路由 name 是翻译结果！
```

> ⚠️ **这是一个设计隐患**：路由 `name` 会随语言切换而变化（中文「工作台」/英文「Workbench」）。由于 `basicRoutes` 在模块加载时就求值（此时 locale 从 localStorage 读取），**切换语言后不会重新计算**，导致菜单标题与路由 name 不同步；且 `resetRouter()` 依赖 name 比对，语言切换后可能删不掉旧路由。更稳妥的做法是 name 用固定英文常量，标题放在 `meta.title` 里用 `t()` 动态渲染。

#### 5.14.2 三层守卫

[guard/index.js](web/src/router/guard/index.js) 按顺序装载：

```js
export function setupRouterGuard(router) {
  createPageLoadingGuard(router)    // ① 进度条
  createAuthGuard(router)           // ② 鉴权（核心）
  createPageTitleGuard(router)      // ③ 标题
}
```

**鉴权守卫**（[auth-guard.js](web/src/router/guard/auth-guard.js)）：

```js
const WHITE_LIST = ['/login', '/404']
router.beforeEach(async (to) => {
  const token = getToken()
  if (isNullOrWhitespace(token)) {                      // 无 token
    if (WHITE_LIST.includes(to.path)) return true       // 白名单放行
    return { path: 'login', query: { ...to.query, redirect: to.path } }   // ★ 带 redirect 跳登录
  }
  if (to.path === '/login') return { path: '/' }         // 已登录访问登录页 → 回首页
  return true
})
```

`redirect` 参数让登录成功后能回到原本想去的页面（[login/index.vue](web/src/views/login/index.vue) 中 `router.push({ path: query.redirect, query })`，并用 `Reflect.deleteProperty(query, 'redirect')` 把 redirect 从 query 中剔除避免二次携带）。

> ⚠️ `return { path: 'login' }` 缺少前导斜杠。vue-router 会将其解析为**相对路径**，在嵌套路由场景下可能得到非预期的结果，规范写法应是 `'/login'`。

**注意守卫只校验 token 存在性，不校验有效性**。真正的有效性由后端 401 响应 + axios `resReject` → `logout()` 兜底。这是「前端不做 JWT 解码」的常见取舍（避免密钥泄露到前端），代价是过期 token 会先放行路由、直到第一个 API 请求失败才登出。

**标题守卫**：`document.title = meta.title ? \`${meta.title} | ${VITE_TITLE}\` : VITE_TITLE`。

**进度条守卫**：`beforeEach` → `$loadingBar.start()`；`afterEach` → 延迟 200ms `finish()`；`onError` → `error()`。`$loadingBar` 是 [AppProvider.vue](web/src/components/common/AppProvider.vue) 挂到 `window` 的 Naive UI 实例，因此**守卫中可以在组件外直接调用**。

---

### 5.15 HTTP 层封装

#### 5.15.1 axios 实例工厂

[utils/http/index.js](web/src/utils/http/index.js)：

```js
export function createAxios(options = {}) {
  const service = axios.create({ timeout: 12000, ...options })
  service.interceptors.request.use(reqResolve, reqReject)
  service.interceptors.response.use(resResolve, resReject)
  return service
}
export const request = createAxios({ baseURL: import.meta.env.VITE_BASE_API })
```

工厂模式便于创建**多个隔离实例**（如未来接入第三方 API 时用不同的 baseURL 与拦截器）。`timeout: 12000` 是全局 12 秒超时。

#### 5.15.2 请求拦截器 —— Token 注入

```js
export function reqResolve(config) {
  if (config.noNeedToken) return config          // ★ 自定义配置项：白名单
  const token = getToken()
  if (token) config.headers.token = config.headers.token || token
  return config
}
```

**`noNeedToken` 自定义标记**：axios 允许在 config 上挂任意自定义属性，会原样传到拦截器。[api/index.js](web/src/api/index.js) 中登录接口这样用：

```js
login: (data) => request.post('/base/access_token', data, { noNeedToken: true })
```

这样「哪些接口不需要 token」的声明**与接口定义放在一起**，而不是在拦截器里硬编码路径列表，可维护性更好。

**Header 名是 `token` 而非 `Authorization`**，与后端 `Header(...)` 的参数名 `token` 严格对应。若改成标准 `Authorization: Bearer xxx`，需要同时改后端为 `HTTPBearer` 安全方案。

#### 5.15.3 响应拦截器 —— 统一解包与 401 处理

```js
export function resResolve(response) {
  const { data, status, statusText } = response
  if (data?.code !== 200) {                                  // HTTP 2xx 但业务码非 200
    const code = data?.code ?? status
    const message = resolveResError(code, data?.msg ?? statusText)
    window.$message?.error(message, { keepAliveOnHover: true })
    return Promise.reject({ code, message, error: data || response })
  }
  return Promise.resolve(data)                               // ★ 返回整个响应体对象
}

export async function resReject(error) {
  if (!error || !error.response) {                            // 网络错误/超时/取消
    const code = error?.code
    const message = resolveResError(code, error.message)
    window.$message?.error(message)
    return Promise.reject({ code, message, error })
  }
  const { data, status } = error.response
  if (data?.code === 401) {                                   // ★ 自动登出
    try { useUserStore().logout() } catch (e) { console.log('resReject error', e); return }
  }
  const code = data?.code ?? status
  const message = resolveResError(code, data?.msg ?? error.message)
  window.$message?.error(message, { keepAliveOnHover: true })
  return Promise.reject({ code, message, error: error.response?.data || error.response })
}
```

**关键设计决策**：

1. **`Promise.resolve(data)` 返回的是完整响应体**（`{code,msg,data,total,page,page_size}`），不是 `data.data`。因此业务代码写：

   ```js
   const res = await api.getUserList(params)
   tableData.value = res.data        // 数组
   pagination.itemCount = res.total  // 总数
   ```

   `CrudTable.vue` 里直接解构 `const { data, total } = await props.getData(...)` 正是依赖这一点。**改这里会波及所有业务页面**。
2. **双重错误路径**：后端 `Fail(code=400)` 会设置 HTTP 400，走 `resReject`；如果某天改成 `JSONResponse(content=..., status_code=200)` 包裹 `code=400`，则走 `resResolve` 的 `code!==200` 分支。两条路径都会弹提示并 reject，行为一致，这是**契约容错**的体现。
3. **401 自动登出只在 `resReject` 中**，因为后端 401 是通过 `HTTPException` → `JSONResponse(status_code=401)` 返回的，属于 HTTP 错误。
4. **`window.$message?.error(...)`** —— 可选链保证在 `$message` 尚未挂载（如路由守卫阶段、AppProvider 未渲染）时不报错。`keepAliveOnHover: true` 是 Naive UI 特性：鼠标悬停时消息不自动消失，便于用户阅读完整错误。
5. **reject 的值是规范化对象** `{code, message, error}`，业务层 `catch (e)` 能拿到统一结构，不必判断是 axios error 还是业务 error。

**错误码映射**（[utils/http/helpers.js](web/src/utils/http/helpers.js)）：

```js
export function resolveResError(code, message) {
  switch (code) {
    case 400: message = message ?? '请求参数错误'; break
    case 401: message = message ?? '登录已过期'; break
    case 403: message = message ?? '没有权限'; break
    case 404: message = message ?? '资源或接口不存在'; break
    case 500: message = message ?? '服务器异常'; break
    default:  message = message ?? `【${code}】: 未知异常!`; break
  }
  return message
}
```

**优先使用后端返回的 `msg`**（`?? ` 只在 `message` 为 `null/undefined` 时兜底），因此后端 `HTTPException(detail="密码错误!")` 的文案能原样展示给用户。这是「错误信息以后端为准，前端只做兜底」的合理分工。

#### 5.15.4 本地存储封装

[utils/storage/storage.js](web/src/utils/storage/storage.js) 给 localStorage 加了三重增强：

```js
class Storage {
  getKey(key) { return `${this.prefixKey}${key}`.toUpperCase() }   // ① key 统一大写

  set(key, value, expire) {
    const stringData = JSON.stringify({
      value,                                                        // ② 值包装
      time: Date.now(),
      expire: !isNullOrUndef(expire) ? new Date().getTime() + expire * 1000 : null,
    })
    this.storage.setItem(this.getKey(key), stringData)
  }

  getItem(key, def = null) {
    const val = this.storage.getItem(this.getKey(key))
    if (!val) return def
    try {
      const data = JSON.parse(val)
      const { value, time, expire } = data
      if (isNullOrUndef(expire) || expire > new Date().getTime()) {  // ③ 过期检查
        return { value, time }
      }
      this.remove(key)                                               // 过期即删
      return def
    } catch (error) {
      this.remove(key)                                               // 脏数据即删
      return def
    }
  }
}
export const lStorage = createLocalStorage({ prefixKey: '' })       // localStorage
export const sStorage = createSessionStorage({ prefixKey: '' })     // sessionStorage
```

| 增强                          | 解决的问题                                                                           |
| ----------------------------- | ------------------------------------------------------------------------------------ |
| key 大写化                    | 避免`accessToken` / `access_token` / `AccessToken` 混用导致的读不到            |
| 值包装`{value,time,expire}` | localStorage 只能存字符串，包装后可存任意类型（对象/数组/布尔），并保留写入时间      |
| 过期自动清理                  | 原生 localStorage**永不过期**，此处实现「读取时惰性过期」（`expire` 单位秒） |
| JSON.parse 容错               | 用户手改或旧版本遗留的脏数据不会导致应用崩溃                                         |

**存储键清单**（全局检索 `lStorage.set/get` 得到）：

| key（实际存储为大写）   | 写入方                                                | 内容                                                                              |
| ----------------------- | ----------------------------------------------------- | --------------------------------------------------------------------------------- |
| `access_token`        | [token.js](web/src/utils/auth/token.js) `setToken()` | JWT 字符串                                                                        |
| `loginInfo`           | [login/index.vue](web/src/views/login/index.vue)       | `{username,password}`（⚠️ **密码明文存 localStorage**，见下方安全提示） |
| `tags`                | tags store                                            | 多标签页数组                                                                      |
| `activeTag`           | tags store                                            | 当前激活标签路径                                                                  |
| `locale`              | app store`setLocale()`                              | `'cn'` / `'en'`                                                               |
| `vueuse-color-scheme` | `useDark()`（@vueuse 内部）                         | 暗黑模式偏好                                                                      |
| `__THEME_COLOR__`     | AppProvider`setupCssVar()`                          | 主题色（用`window.localStorage` 直接写，未走封装）                              |

> 🔴 **安全提示**：登录页的「记住账号」功能把**密码明文**存进 localStorage（`lStorage.set('loginInfo', loginInfo)`），任何 XSS 漏洞都能直接窃取。生产环境应改为只记住用户名，或使用 httpOnly Cookie 方案。同理，JWT 存 localStorage 也无法防御 XSS（业界更推荐 httpOnly Cookie + CSRF Token，但会牺牲跨域灵活性）。

---

### 5.16 前端权限指令 v-permission

[directives/permission.js](web/src/directives/permission.js)：

```js
function hasPermission(permission) {
  const userStore = useUserStore()
  const userPermissionStore = usePermissionStore()
  const accessApis = userPermissionStore.apis          // ["get/api/v1/user/list", ...]
  if (userStore.isSuperUser) return true               // ★ 超管直通（与后端逻辑对称）
  return accessApis.includes(permission)
}

export default function setupPermissionDirective(app) {
  function updateElVisible(el, permission) {
    if (!permission) {
      throw new Error(`need roles: like v-permission="get/api/v1/user/list"`)   // 开发期强约束
    }
    if (!hasPermission(permission)) {
      el.parentElement?.removeChild(el)                // ★ 直接从 DOM 移除
    }
  }
  app.directive('permission', {
    mounted(el, binding)      { updateElVisible(el, binding.value) },
    beforeUpdate(el, binding) { updateElVisible(el, binding.value) },
  })
}
```

**权限串格式**：`<method小写>/<完整路径>`，如 `'post/api/v1/user/update'`。与后端 `/base/userapi` 返回的 `api.method.lower() + api.path` **完全一致**，这是两端契约的关键约定。

**为什么用 `removeChild` 而不是 `v-if`/`display:none`**？

| 方案                      | 特点                                                                                |
| ------------------------- | ----------------------------------------------------------------------------------- |
| `removeChild`（本项目） | 元素彻底从 DOM 消失，无法通过 DevTools 改样式恢复；指令式写法可用于`h()` 渲染函数 |
| `v-if`                  | 需要把权限判断写进模板表达式，`h()` 中不方便；元素不渲染但逻辑分散                |
| `display:none`          | 元素仍在 DOM，F12 一改即现，**安全性差**                                      |

**在渲染函数中使用**（关键技巧）：`v-permission` 是模板指令，但表格的「操作列」是用 `h()` 函数式渲染的，此时需要手动应用指令：

```js
import { resolveDirective, withDirectives, h } from 'vue'
const vPermission = resolveDirective('permission')      // ① 取指令对象

render(row) {
  return [
    withDirectives(                                      // ② 包裹 VNode
      h(NButton, { size:'small', type:'primary', onClick: () => handleEdit(row) },
        { default: () => '编辑', icon: renderIcon('material-symbols:edit', {size:16}) }),
      [[vPermission, 'post/api/v1/user/update']]         // ③ [[指令, 值]] 二维数组
    ),
    ...
  ]
}
```

`withDirectives(vnode, [[dir, value], [dir2, value2]])` 是 Vue3 提供的运行时 API，等价于模板里的 `v-dir="value"`。这是「按钮级权限」在 Naive UI 表格 `render` 函数中落地的**唯一方式**，项目中 `user/role/menu/api/dept` 五个页面的操作列都用了这个模式。

模板中则直接用：

```html
<NButton v-permission="'post/api/v1/role/create'" type="primary" @click="handleAdd">新建角色</NButton>
```

> ⚠️ **指令的局限**：`removeChild` 之后元素**无法恢复**。若用户权限在页面不刷新的情况下发生变化（如管理员后台改了角色权限），`beforeUpdate` 触发时元素已被移除，指令不会再执行。因此权限变更后需重新登录/刷新页面才生效——这与后端 `accessApis` 在登录时一次性拉取的机制是一致的。
>
> ⚠️ **前端权限只是体验优化，不是安全边界**。真正的拦截在后端 `PermissionControl`。绕过前端（直接 curl）依然会被 403 拒绝。

---

### 5.17 通用 CRUD 组件体系 ★

这是前端**复用度最高**的三件套，新增业务页面基本就是「组装」它们。

#### 5.17.1 useCRUD —— 逻辑复用（Composable）

[composables/useCRUD.js](web/src/composables/useCRUD.js)：

```js
const ACTIONS = { view: '查看', edit: '编辑', add: '新增' }

export default function ({ name, initForm = {}, doCreate, doDelete, doUpdate, refresh }) {
  const modalVisible = ref(false)
  const modalAction  = ref('')                                  // 'add' | 'edit' | 'view'
  const modalTitle   = computed(() => ACTIONS[modalAction.value] + name)   // 「新增用户」
  const modalLoading = ref(false)
  const modalFormRef = ref(null)                                // NForm 实例引用
  const modalForm    = ref({ ...initForm })

  function handleAdd()  { modalAction.value='add';  modalVisible.value=true; modalForm.value={...initForm} }
  function handleEdit(row) { modalAction.value='edit'; modalVisible.value=true; modalForm.value={...row} }
  function handleView(row) { modalAction.value='view'; modalVisible.value=true; modalForm.value={...row} }

  function handleSave(...callbacks) {
    if (!['edit','add'].includes(modalAction.value)) { modalVisible.value=false; return }  // view 模式直接关
    modalFormRef.value?.validate(async (err) => {           // ★ 先走 Naive UI 表单校验
      if (err) return
      const actions = {
        add:  { api: () => doCreate(modalForm.value), cb: () => callbacks.forEach(c => c && c()), msg: () => $message.success('新增成功') },
        edit: { api: () => doUpdate(modalForm.value), cb: () => callbacks.forEach(c => c && c()), msg: () => $message.success('编辑成功') },
      }
      const action = actions[modalAction.value]
      try {
        modalLoading.value = true
        const data = await action.api()
        action.cb()                       // 业务自定义回调
        action.msg()                      // 成功提示
        modalLoading.value = modalVisible.value = false
        data && refresh(data)             // 刷新表格
      } catch (error) { modalLoading.value = false }
    })
  }

  async function handleDelete(params = {}) {
    if (isNullOrWhitespace(params)) return
    try {
      modalLoading.value = true
      const data = await doDelete(params)
      $message.success('删除成功')
      modalLoading.value = false
      refresh(data)
    } catch (error) { modalLoading.value = false }
  }

  return { modalVisible, modalAction, modalTitle, modalLoading,
           handleAdd, handleDelete, handleEdit, handleView, handleSave,
           modalForm, modalFormRef }
}
```

**设计价值**：

1. **状态机模式** —— 一个 `modalAction` 变量驱动「新增/编辑/查看」三种模态框形态，共用一套表单与保存逻辑，避免三个模态框组件的重复。`handleSave` 中的 `actions` 映射表把差异收敛为 `{api, cb, msg}` 三元组。
2. **依赖注入式的 API** —— `doCreate/doUpdate/doDelete` 由调用方传入（通常直接传 `api.createUser` 等），composable **不关心具体接口**，因此能适配所有实体。
3. **校验前置** —— `modalFormRef.value?.validate(cb)` 调用 Naive UI 的 NForm 校验，只有全部规则通过才发请求。`?.` 保证 form ref 未挂载时不崩。
4. **`refresh` 回调** —— 通常传 `() => $table.value?.handleSearch()`，保存/删除后自动重查表格。
5. **`view` 模式的短路** —— 查看态点保存直接关闭模态框，不发请求。配合 `NForm :disabled="modalAction === 'view'"` 实现只读表单。
6. **`handleSave(...callbacks)` 可变参数** —— 允许调用方在保存成功后插入额外逻辑（如「同时更新角色权限」），比事件机制更直接。

**标准调用方式**（几乎每个业务页面都一样）：

```js
const $table = ref(null)
const {
  modalVisible, modalTitle, modalAction, modalLoading,
  handleAdd, handleEdit, handleDelete, handleSave, modalForm, modalFormRef,
} = useCRUD({
  name: '用户',
  initForm: {},
  doCreate: api.createUser,
  doUpdate: api.updateUser,
  doDelete: api.deleteUser,
  refresh: () => $table.value?.handleSearch(),
})
```

#### 5.17.2 CrudTable —— 表格容器

[components/table/CrudTable.vue](web/src/components/table/CrudTable.vue) 封装了「查询栏 + 数据表格 + 分页」：

```html
<template>
  <div v-bind="$attrs">                                        <!-- 透传属性 -->
    <QueryBar v-if="$slots.queryBar" mb-30 @search="handleSearch" @reset="handleReset">
      <slot name="queryBar" />
    </QueryBar>
    <n-data-table
      :remote="remote" :loading="loading" :columns="columns" :data="tableData"
      :scroll-x="scrollX" :row-key="(row) => row[rowKey]"
      :pagination="isPagination ? pagination : false"
      @update:checked-row-keys="onChecked" @update:page="onPageChange" />
  </div>
</template>
```

**Props 契约**：

| prop             | 类型     | 默认           | 说明                                                                            |
| ---------------- | -------- | -------------- | ------------------------------------------------------------------------------- |
| `getData`      | Function | **必填** | 数据获取函数，签名`({page,page_size,...queryItems}) => Promise<{data,total}>` |
| `columns`      | Array    | **必填** | Naive UI 表格列定义                                                             |
| `queryItems`   | Object   | `{}`         | 查询条件（`v-model:query-items` 双向绑定）                                    |
| `extraParams`  | Object   | `{}`         | 额外固定参数（如部门树的`dept_id`）                                           |
| `remote`       | Boolean  | `true`       | `true` 后端分页，`false` 前端分页（不传 page 参数）                         |
| `isPagination` | Boolean  | `true`       | 是否显示分页器                                                                  |
| `scrollX`      | Number   | 450            | 横向滚动宽度                                                                    |
| `rowKey`       | String   | `'id'`       | 行主键字段名                                                                    |

**核心查询逻辑**：

```js
async function handleQuery() {
  try {
    loading.value = true
    let paginationParams = {}
    if (props.isPagination && props.remote) {
      paginationParams = { page: pagination.page, page_size: pagination.page_size }
    }
    const { data, total } = await props.getData({
      ...props.queryItems,        // 用户输入的查询条件
      ...props.extraParams,       // 固定附加参数
      ...paginationParams,        // 分页参数
    })
    tableData.value = data
    pagination.itemCount = total || 0
  } catch (error) {
    tableData.value = []; pagination.itemCount = 0     // 失败清空，避免残留脏数据
  } finally {
    emit('onDataChange', tableData.value)
    loading.value = false
  }
}
function handleSearch() { pagination.page = 1; handleQuery() }        // 搜索回到第一页
async function handleReset() {
  const queryItems = { ...props.queryItems }
  for (const key in queryItems) queryItems[key] = null                // 全部置 null
  emit('update:queryItems', { ...queryItems, ...initQuery })          // 合并初始值
  await nextTick()
  pagination.page = 1
  handleQuery()
}
defineExpose({ handleSearch, handleReset, tableData })                 // ★ 暴露给父组件
```

**关键点**：

- **`{data, total}` 解构依赖 axios 拦截器的返回结构**（见 [5.15.3](#5153-响应拦截器--统一解包与-401-处理)），后端必须用 `SuccessExtra` 返回。
- **`defineExpose`** —— `<script setup>` 默认封闭，父组件通过 `$table.value?.handleSearch()` 调用必须显式暴露。`useCRUD` 的 `refresh` 就依赖它。
- **`initQuery` 快照** —— 在 setup 时保存 `{...props.queryItems}` 的副本，`handleReset` 用它恢复默认值（而非全置 null），保证「重置」语义正确。
- **`onChecked`** —— 只有 columns 中存在 `type:'selection'` 列时才 emit 勾选事件，避免无意义的回调。

**分页配置**内置了中文文案与可选页大小：

```js
const pagination = reactive({
  page: 1, page_size: 10, pageSizes: [10,20,50,100], showSizePicker: true,
  prefix({ itemCount }) { return `共 ${itemCount} 条` },
  onChange: (page) => { pagination.page = page },
  onUpdatePageSize: (pageSize) => { pagination.page_size = pageSize; pagination.page = 1; handleQuery() },
})
```

> ⚠️ `onChange` 只更新 `page` 不触发查询——查询由 `@update:page="onPageChange"` 承担（`onPageChange` 在 `remote` 时调 `handleQuery`）。两个回调并存容易混淆，是 Naive UI 分页 API 的固有复杂性。

#### 5.17.3 CrudModal —— 模态框容器

[components/table/CrudModal.vue](web/src/components/table/CrudModal.vue) 用 `computed` 的 getter/setter 实现 `v-model:visible`：

```js
const show = computed({
  get() { return props.visible },
  set(v) { emit('update:visible', v) },
})
```

```html
<n-modal v-model:show="show" :style="{width}" preset="card" :title="title"
         size="huge" :bordered="false" :mask-closable="false">
  <slot />                                          <!-- 表单内容 -->
  <template v-if="showFooter" #footer>
    <footer flex justify-end>
      <slot name="footer">                          <!-- 可覆盖的默认按钮 -->
        <n-button @click="show = false">取消</n-button>
        <n-button :loading="loading" ml-20 type="primary" @click="emit('save')">保存</n-button>
      </slot>
    </footer>
  </template>
</n-modal>
```

`preset="card"` 让 n-modal 呈现卡片样式（带标题栏与关闭按钮），`:mask-closable="false"` 防止误点遮罩丢失表单数据。

#### 5.17.4 CommonPage / AppPage —— 页面骨架

```html
<!-- AppPage.vue：最底层容器 -->
<transition name="fade-slide" mode="out-in" appear>
  <section class="cus-scroll-y wh-full flex-col bg-[#f5f6fb] p-15 dark:bg-hex-121212">
    <slot />
    <AppFooter v-if="showFooter" mt-15 />
    <n-back-top :bottom="20" />
  </section>
</transition>

<!-- CommonPage.vue：业务页容器 -->
<AppPage :show-footer="showFooter">
  <header v-if="showHeader" mb-15 min-h-45 flex items-center justify-between px-15>
    <slot v-if="$slots.header" name="header" />
    <template v-else>
      <h2 text-22 font-normal text-hex-333 dark:text-hex-ccc>{{ title || route.meta?.title }}</h2>
      <slot name="action" />                       <!-- 右侧操作按钮区 -->
    </template>
  </header>
  <n-card flex-1 rounded-10><slot /></n-card>       <!-- 默认插槽 = 内容区 -->
</AppPage>
```

**标题的自动来源**：`title || route.meta?.title` —— 不传 `title` prop 就用路由 meta 里的标题（来自后端菜单 `name`），实现了「菜单名 = 页面标题」的自动一致性。`transition name="fade-slide"` 的动画定义在 [global.scss](web/src/styles/global.scss)。

**标准业务页面结构**（可直接作为新页面模板）：

```html
<script setup>
defineOptions({ name: '用户管理' })        // ★ 必须与菜单 name 一致，KeepAlive 依赖它
const $table = ref(null)
const queryItems = ref({})
const vPermission = resolveDirective('permission')
const { modalVisible, modalTitle, modalAction, modalLoading,
        handleAdd, handleEdit, handleDelete, handleSave, modalForm, modalFormRef }
  = useCRUD({ name:'用户', initForm:{}, doCreate:api.createUser,
              doUpdate:api.updateUser, doDelete:api.deleteUser,
              refresh: () => $table.value?.handleSearch() })
onMounted(() => $table.value?.handleSearch())
const columns = [ ... ]
</script>

<template>
  <CommonPage show-footer title="用户列表">
    <template #action>
      <NButton v-permission="'post/api/v1/user/create'" type="primary" @click="handleAdd">新建用户</NButton>
    </template>

    <CrudTable ref="$table" v-model:query-items="queryItems" :columns="columns" :get-data="api.getUserList">
      <template #queryBar>
        <QueryBarItem label="用户名" :label-width="60">
          <NInput v-model:value="queryItems.username" clearable
                  @keypress.enter="$table?.handleSearch()" />
        </QueryBarItem>
      </template>
    </CrudTable>

    <CrudModal v-model:visible="modalVisible" :title="modalTitle" :loading="modalLoading" @save="handleSave">
      <NForm ref="modalFormRef" label-placement="left" :label-width="80"
             :model="modalForm" :disabled="modalAction === 'view'">
        <NFormItem label="用户名" path="username"
                   :rule="{ required:true, message:'请输入用户名', trigger:['input','blur'] }">
          <NInput v-model:value="modalForm.username" />
        </NFormItem>
      </NForm>
    </CrudModal>
  </CommonPage>
</template>
```

> 📌 **`defineOptions({ name: '用户管理' })` 不是可选的**：`AppMain.vue` 的 `KeepAlive :include="keepAliveRouteNames"` 用**组件 name** 匹配，而 `keepAliveRouteNames` 来自路由 name（即后端菜单 `name`）。二者必须**完全一致**，否则 keepalive 失效。

---

### 5.18 Naive UI Provider 体系与全局工具挂载

[components/common/AppProvider.vue](web/src/components/common/AppProvider.vue) 是整个 UI 体系的根：

```html
<n-config-provider wh-full :locale="zhCN" :date-locale="dateZhCN"
                   :theme="appStore.isDark ? darkTheme : undefined"
                   :theme-overrides="naiveThemeOverrides">
  <n-loading-bar-provider>
    <n-dialog-provider>
      <n-notification-provider>
        <n-message-provider>
          <slot></slot>
          <NaiveProviderContent />        <!-- ★ 空组件，只为拿到 Provider 上下文 -->
        </n-message-provider>
      </n-notification-provider>
    </n-dialog-provider>
  </n-loading-bar-provider>
</n-config-provider>
```

```js
function setupNaiveTools() {
  window.$loadingBar  = useLoadingBar()
  window.$notification = useNotification()
  window.$message = setupMessage(useMessage())     // 二次封装
  window.$dialog  = setupDialog(useDialog())       // 二次封装
}

const NaiveProviderContent = defineComponent({
  setup() { setupCssVar(); setupNaiveTools() }
  render() { return h('div') }
})
```

**为什么需要 `NaiveProviderContent` 这个空组件？**

Naive UI 的 `useMessage()` / `useDialog()` 等 API **必须在对应 Provider 的子组件中调用**（依赖 Vue 的 `inject`）。而 `AppProvider.vue` 自身是 Provider 的**声明者**，在它自己的 `<script setup>` 里调用会拿不到注入值。因此造一个「什么都没渲染」的子组件，在它的 `setup()` 里调用这些 hook，再把结果挂到 `window` 上——这样**任何地方**（路由守卫、axios 拦截器、composable、`h()` 渲染函数）都能用 `$message.success(...)`。

这是 Naive UI 官方文档推荐的模式，也是本项目能在非组件代码中弹消息的原因。

**主题切换的三层联动**：

1. `appStore.isDark`（来自 `useDark()`，自动读写 localStorage 的 `vueuse-color-scheme` 并响应系统 `prefers-color-scheme`）
2. `:theme="isDark ? darkTheme : undefined"` → Naive UI 组件切暗色
3. `dark:bg-hex-101014` / `dark="bg-dark border-0"` → UnoCSS 的 `dark:` 变体（同样基于 `useDark` 写入 `<html class="dark">`）

三者共享同一个真值来源，因此**一次切换，组件库、原子类、自定义样式全部同步**。

**setupMessage 的 loading 复用逻辑**（[utils/common/naiveTools.js](web/src/utils/common/naiveTools.js)）：

```js
showMessage(type, content, option = {}) {
  if (loadingMessage && loadingMessage.type === 'loading') {
    loadingMessage.type = type              // ★ 原地改造现有消息，而非新建
    loadingMessage.content = content
    if (type !== 'loading') this.removeMessage(loadingMessage, option.duration)
  } else {
    let message = NMessage[type](content, option)
    if (type === 'loading') loadingMessage = message
  }
}
```

**规则**：loading 消息全局只显示一个且**不自动消失**；后续的 success/error 会**替换**这条 loading（而不是叠加），替换后 2 秒自动清除。这解决了「点了保存 → loading 弹出 → 成功提示又弹一个 → 两条消息叠在一起」的常见体验问题。登录页正是这样用的：

```js
$message.loading('验证中...')
const res = await api.login(...)
$message.success('登录成功')      // 自动替换掉上面的 loading
```

`setupDialog` 则给 `NDialog` 补了一个 `confirm` 便捷方法，统一「确定/取消」文案与回调映射（`option.confirm → onPositiveClick`）。

---

### 5.19 布局系统

#### 5.19.1 主框架（layout/index.vue）

```html
<n-layout has-sider wh-full>
  <n-layout-sider bordered collapse-mode="width" :collapsed-width="64" :width="220"
                  :native-scrollbar="false" :collapsed="appStore.collapsed">
    <SideBar />
  </n-layout-sider>

  <article flex-col flex-1 overflow-hidden>
    <header class="flex items-center border-b bg-white px-15 bc-eee" dark="bg-dark border-0"
            :style="`height: ${header.height}px`">
      <AppHeader />
    </header>
    <section v-if="tags.visible" hidden border-b bc-eee sm:block dark:border-0"
             :style="{ height: `${tags.height}px` }">
      <AppTags />
    </section>
    <section flex-1 overflow-hidden bg-hex-f5f6fb dark:bg-hex-101014>
      <AppMain />
    </section>
  </article>
</n-layout>
```

`header.height=60`、`tags.height=50`、`tags.visible=true` 全部来自 [settings/theme.json](web/settings/theme.json)，**改配置文件即可调整布局尺寸**，无需动组件代码。

**响应式断点适配**（`@vueuse/core` 的 `useBreakpoints`）：

```js
const breakpointsEnum = { xl:1600, lg:1199, md:991, sm:666, xs:575 }
const breakpoints = reactive(useBreakpoints(breakpointsEnum))
const isMobile = breakpoints.smaller('sm')          // < 666px
const isPad    = breakpoints.between('sm','md')     // 666 ~ 991px
const isPC     = breakpoints.greater('md')          // > 991px
watchEffect(() => {
  if (isMobile.value) { appStore.setCollapsed(true);  appStore.setFullScreen(false) }
  if (isPad.value)    { appStore.setCollapsed(true);  appStore.setFullScreen(false) }
  if (isPC.value)     { appStore.setCollapsed(false); appStore.setFullScreen(true)  }
})
```

`reactive(useBreakpoints(...))` 让返回的断点对象变成响应式，`watchEffect` 自动追踪依赖，窗口尺寸跨越断点时**自动折叠侧边栏、隐藏标签栏**（标签栏用 `hidden sm:block` 也在 CSS 层做了同样的事）。

#### 5.19.2 侧边菜单的递归转换（SideMenu.vue）★

这是前端**最烧脑**的一段逻辑：把 vue-router 的路由树转成 Naive UI `n-menu` 需要的 `options` 结构，同时处理「单子路由折叠」的视觉优化。

```js
const menuOptions = computed(() =>
  permissionStore.menus.map(item => getMenuItem(item)).sort((a,b) => a.order - b.order))

function resolvePath(basePath, path) {
  if (isExternal(path)) return path                       // 外链原样返回
  return '/' + [basePath, path]
    .filter(p => !!p && p !== '/')                        // 去空、去根
    .map(p => p.replace(/(^\/)|(\/$)/g, ''))               // 去首尾斜杠
    .join('/')                                             // 拼接
}
// resolvePath('/system', 'user') → '/system/user'
// resolvePath('', '/workbench')  → '/workbench'

function getMenuItem(route, basePath = '') {
  let menuItem = {
    label: (route.meta && route.meta.title) || route.name,
    key: route.name,
    path: resolvePath(basePath, route.path),
    icon: getIcon(route.meta),
    order: route.meta?.order || 0,
  }
  const visibleChildren = route.children ? route.children.filter(i => i.name && !i.isHidden) : []

  if (!visibleChildren.length) return menuItem              // 叶子节点

  if (visibleChildren.length === 1) {
    // ★ 单子路由「提升」：不显示父级，直接把子级当作菜单项
    const singleRoute = visibleChildren[0]
    menuItem = { ...menuItem,
      label: singleRoute.meta?.title || singleRoute.name,
      key: singleRoute.name,
      path: resolvePath(menuItem.path, singleRoute.path),
      icon: getIcon(singleRoute.meta) }
    const visibleItems = singleRoute.children
      ? singleRoute.children.filter(i => i.name && !i.isHidden) : []
    if (visibleItems.length === 1)      menuItem = getMenuItem(visibleItems[0], menuItem.path)   // 递归提升
    else if (visibleItems.length > 1)   menuItem.children = visibleItems.map(i => getMenuItem(i, menuItem.path)).sort(...)
  } else {
    menuItem.children = visibleChildren.map(i => getMenuItem(i, menuItem.path)).sort(...)
  }
  return menuItem
}
```

**「单子路由提升」解决什么问题？**

`buildRoutes` 为无子菜单的一级菜单造了一个 `path:''`、`isHidden:true` 的默认子路由。若不提升，「一级菜单」会渲染成一个只有一个（隐藏）子项的空目录，点击无效。提升逻辑把子路由的 `label/key/icon` 覆盖到父项上，最终菜单里显示的是一个**可直接点击的叶子项**。

同理，`basicRoutes` 里「工作台」也是 Layout + 单个 `path:''` 子路由的结构，靠这段逻辑渲染成一个扁平菜单项。

**其他细节**：

- `activeKey = computed(() => curRoute.meta?.activeMenu || curRoute.name)` —— 支持「详情页高亮列表菜单」：在详情页 meta 里写 `activeMenu: '用户管理'` 即可。
- `watch(curRoute, async () => { await nextTick(); menu.value?.showOption() })` —— 路由变化时让 n-menu **自动滚动**到选中项（长菜单场景必需）。
- `accordion` 属性让菜单呈手风琴模式（同时只展开一个子菜单）。
- `handleMenuSelect` 中 `item.path === curRoute.path` 时调 `appStore.reloadPage()`，实现「点当前菜单 = 刷新」。
- `isExternal(item.path)` 时 `window.open`，支持菜单配置外链。
- `<style lang="scss">` 中通过 `::before` 伪元素给选中项加了 4px 左侧色条（`border-left: 4px solid var(--primary-color)`），这是 Naive UI 主题定制之外的**样式覆写**，注意用了非 scoped 的全局样式。

#### 5.19.3 头部与多标签页

**Header**（[header/index.vue](web/src/layout/components/header/index.vue)）左侧是折叠按钮 + 面包屑，右侧是 6 个功能组件：

| 组件               | 功能     | 实现要点                                             |
| ------------------ | -------- | ---------------------------------------------------- |
| `Languages.vue`  | 中英切换 | `appStore.setLocale()` → 同步 i18n + localStorage |
| `ThemeMode.vue`  | 明暗切换 | `appStore.toggleDark()` → `useDark` 自动持久化  |
| `GithubSite.vue` | 跳转仓库 | 外链                                                 |
| `FullScreen.vue` | 全屏     | `@vueuse/core` 的 `useFullscreen`                |
| `UserAvatar.vue` | 用户下拉 | 个人中心 / 退出登录（调`userStore.logout()`）      |
| `BreadCrumb.vue` | 面包屑   | 基于`route.matched` 生成层级                       |

**Tags 多标签页**（[tags/index.vue](web/src/layout/components/tags/index.vue)）：

```js
watch(() => route.path, () => {
  const { name, fullPath: path } = route
  tagsStore.addTag({ name, path, title: route.meta?.title })
}, { immediate: true })                      // ★ immediate：首屏也要加标签

watch(() => tagsStore.activeIndex, async (activeIndex) => {
  await nextTick()
  const activeTabElement = tabRefs.value[activeIndex]?.$el
  if (!activeTabElement) return
  const { offsetLeft: x, offsetWidth: width } = activeTabElement
  scrollXRef.value?.handleScroll(x + width, width)      // ★ 自动滚动到可见区
}, { immediate: true })
```

右键菜单（`ContextMenu.vue`）提供：刷新、关闭、关闭其他、关闭左侧、关闭右侧。其中「刷新」调的正是 `appStore.reloadPage()`。

`ScrollX.vue` 是自研的横向滚动容器，支持鼠标滚轮横滚与平滑滚动到指定位置——因为 `n-tabs` 的样式定制成本较高，直接用 `n-tag` + 自定义滚动更灵活。

---

### 5.20 国际化（i18n）

```js
// web/i18n/index.js
const currentLocale = lStorage.get('locale')
const i18n = createI18n({
  legacy: false,             // ★ Composition API 模式（可用 useI18n()）
  globalInjection: true,     // ★ 模板中可直接用 $t()，无需 import
  locale: currentLocale || 'cn',
  fallbackLocale: 'cn',
  messages: { en, cn },      // 来自 ./messages/index.js
})
```

**两种使用方式**：

```html
<!-- 模板中：全局注入的 $t -->
<n-button>{{ $t('views.login.text_login') }}</n-button>
<p>{{ $t('views.workbench.text_hello', { username: userStore.name }) }}</p>   <!-- 带插值 -->
```

```js
// JS 中：useI18n
const { t } = useI18n({ useScope: 'global' })
$message.warning(t('views.login.message_input_username_password'))

// 非组件环境（如 routes/index.js）：直接用 i18n.global
import i18n from '~/i18n'
const { t } = i18n.global
```

**语言切换**（`Languages.vue` → `appStore.setLocale(newLocale)`）：

```js
setLocale(newLocale) {
  this.locale = newLocale
  locale.value = newLocale              // i18n.global.locale（ref 形式，因 legacy:false）
  lStorage.set('locale', newLocale)     // 持久化
}
```

**文案结构**（`i18n/messages/cn.json`）按 `views.<模块>.<类型>_<名称>` 组织：

```jsonc
{
  "app_name": "Vue FastAPI Admin",
  "views": {
    "login":    { "text_login": "登录", "message_verifying": "验证中...", ... },
    "workbench":{ "label_workbench": "工作台", "text_hello": "早安，{username}", ... },
    "errors":   { "label_error": "错误页面" },
    "profile":  { "label_profile": "个人中心" }
  }
}
```

> ⚠️ **i18n 覆盖不完整**：`views/system/**` 下的六个业务页面（用户/角色/菜单/API/部门/审计日志）**全部使用硬编码中文**（表格列标题、表单 label、按钮文案、提示信息），未接入 i18n。当前国际化只覆盖登录页、工作台、个人中心、错误页与布局组件。若要做完整多语言，业务页面的文案量约占 70%，需要专项提取。
>
> ⚠️ 另有 [4.8](#48-动态路由生成流程) 提到的「路由 name 用 `t()` 求值」问题：语言切换后 name 不会重算。

---

### 5.21 图标系统（三套并存）

项目同时支持三种图标来源，由 [TheIcon.vue](web/src/components/icon/TheIcon.vue) 统一分发：

| 类型                         | 前缀/来源                              | 使用方式                                                               | 示例                                                     |
| ---------------------------- | -------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------- |
| **本地自定义 SVG**     | `src/assets/svg/*.svg`               | `<icon-custom-xxx />` 组件（unplugin-icons 自动注册）                | `<icon-custom-logo />`、`<icon-custom-front-page />` |
| **SVG Sprite**         | 同上，经`vite-plugin-svg-icons` 打包 | `<SvgIcon name="custom-xxx" />` → `<use href="#icon-custom-xxx">` | 用于需要 CSS 控制 fill 的场景                            |
| **Iconify 在线图标集** | `@iconify/json`（10万+ 图标）        | `<CustomIcon icon="material-symbols:edit" />` 或 `renderIcon()`    | 数据库`Menu.icon` 存的就是这种                         |

**渲染函数版本**（[utils/common/icon.js](web/src/utils/common/icon.js)），供表格 `render()` 使用：

```js
export function renderIcon(icon, props) { return () => h(TheIcon, { icon, ...props }) }
export function renderCustomIcon(icon, props) { return () => h(CustomIcon, { icon, ...props }) }
```

返回**函数**而非 VNode，因为 Naive UI 的 `icon` 属性期望的是「渲染函数」。用法：

```js
h(NButton, {...}, { default: () => '编辑', icon: renderIcon('material-symbols:edit', { size: 16 }) })
```

**图标选择器**（[IconPicker.vue](web/src/components/icon/IconPicker.vue)）：菜单管理页用它选图标，候选清单硬编码在 [assets/js/icons.js](web/src/assets/js/icons.js)（约 5.9KB 的图标名数组）。选中后存入数据库 `Menu.icon`，`SideMenu` 的 `getIcon(meta)` 再渲染出来。

**完整链路**：

```
IconPicker 选择 "carbon:user-role"
   → POST /api/v1/menu/create  { icon: "carbon:user-role" }
   → Menu.icon 字段入库
   → GET /api/v1/base/usermenu 返回 icon
   → buildRoutes() → meta.icon
   → SideMenu getIcon(meta) → renderIcon('carbon:user-role', {size:18})
   → TheIcon → CustomIcon → @iconify/vue 的 <Icon :icon="...">
   → 浏览器按需从 Iconify 运行时加载该图标 SVG
```

> 📌 `@iconify/vue` 默认**运行时从 CDN 拉取图标数据**（首次访问有网络请求）。内网/离线部署需改用 `@iconify/json` 的本地打包方案（`unplugin-icons` 已装 `@iconify/json`，可配置为离线集合），否则图标显示不出来。

---

### 5.22 典型业务页面剖析

#### 5.22.1 用户管理页（最复杂）

[views/system/user/index.vue](web/src/views/system/user/index.vue) 是「**左树右表**」的经典布局：

```html
<NLayout has-sider>
  <NLayoutSider>  <NTree :data="deptOption" ... />  </NLayoutSider>   <!-- 部门树 -->
  <NLayoutContent> <CrudTable ... /> </NLayoutContent>                 <!-- 用户表 -->
</NLayout>
```

**特殊列渲染技巧**：

```js
// ① 角色多标签
{ title:'用户角色', key:'role', render(row) {
    const roles = row.roles ?? []
    const group = []
    for (let i = 0; i < roles.length; i++)
      group.push(h(NTag, { type:'info', style:{margin:'2px 3px'} }, { default: () => roles[i].name }))
    return h('span', group)
}}

// ② 嵌套字段：key 用点号路径，Naive UI 自动深取
{ title:'部门', key:'dept.name', align:'center' }

// ③ 开关直接改状态（不弹模态框）
{ title:'禁用', key:'is_active', render(row) {
    return h(NSwitch, {
      size:'small', rubberBand:false, value: row.is_active,
      checkedValue: false, uncheckedValue: true,        // ★ 反向：显示「禁用」状态
      onUpdateValue: () => handleUpdateDisable(row),
    })
}}

// ④ 编辑前做数据整形（后端返回的关联对象 → 表单需要的 ID 数组）
onClick: () => {
  handleEdit(row)
  modalForm.value.dept_id  = row.dept?.id
  modalForm.value.role_ids = row.roles.map(e => e.id)
  delete modalForm.value.dept          // 删掉整个对象，避免提交多余字段
}

// ⑤ 删除带二次确认
h(NPopconfirm, { onPositiveClick: () => handleDelete({ user_id: row.id }, false) },
  { trigger: () => withDirectives(h(NButton, {...}, {...}), [[vPermission, 'delete/api/v1/user/delete']]),
    default: () => h('div', {}, '确定删除该用户吗?') })
```

**表单中的角色多选**用 `NCheckboxGroup` + `NCheckbox`（选项来自 `api.getRoleList({page:1,page_size:9999})`——用超大 page_size 一次性拉全量，是管理后台的常见简化做法），部门用 `NTreeSelect`（选项来自 `api.getDepts()` 返回的树）。

#### 5.22.2 角色管理页（权限设置抽屉）

[views/system/role/index.vue](web/src/views/system/role/index.vue) 的核心是「设置权限」按钮打开 `NDrawer`，内含 `NTabs` 两个页签（菜单权限树 / API 权限树）：

```js
// 点击「设置权限」：Promise.all 并发拉三份数据
const [menusResponse, apisResponse, roleAuthorizedResponse] = await Promise.all([
  api.getMenus({ page:1, page_size:9999 }),      // 全部菜单（树形）
  api.getApis({ page:1, page_size:9999 }),       // 全部 API（扁平）
  api.getRoleAuthorized({ id: row.id }),         // 该角色已有的权限
])
menuOption.value = menusResponse.data
apiOption.value  = buildApiTree(apisResponse.data)                       // ★ 扁平 → 树
menu_ids.value   = roleAuthorizedResponse.data.menus.map(v => v.id)      // 已选菜单
api_ids.value    = roleAuthorizedResponse.data.apis.map(v => v.method.toLowerCase() + v.path)  // 已选 API
```

**API 扁平列表转树**（按路径前缀分组）：

```js
function buildApiTree(data) {
  const processedData = [], groupedData = {}
  data.forEach((item) => {
    const tags = item['tags']
    const pathParts = item['path'].split('/')
    const path = pathParts.slice(0, -1).join('/')          // /api/v1/user/list → /api/v1/user
    const summary = tags.charAt(0).toUpperCase() + tags.slice(1)
    const unique_id = item['method'].toLowerCase() + item['path']    // ★ 与权限串同格式
    if (!(path in groupedData)) {
      groupedData[path] = { unique_id: path, path, summary, children: [] }
    }
    groupedData[path].children.push({ id: item['id'], path: item['path'],
                                      method: item['method'], summary: item['summary'], unique_id })
  })
  processedData.push(...Object.values(groupedData))
  return processedData
}
```

结果形如：

```
/api/v1/user  (用户模块)
  ├─ GET  /api/v1/user/list    查看用户列表
  ├─ POST /api/v1/user/create  创建用户
  └─ ...
/api/v1/role  (角色模块)
  └─ ...
```

`NTree` 用 `key-field="unique_id"`、`label-field="summary"` 渲染，勾选后：

```js
async function updateRoleAuthorized() {
  const checkData = apiTree.value.getCheckedData()      // NTree 实例方法
  const apiInfos = []
  checkData?.options.forEach((item) => {
    if (!item.children) apiInfos.push({ path: item.path, method: item.method })   // ★ 只要叶子
  })
  const { code, msg } = await api.updateRoleAuthorized({
    id: role_id.value, menu_ids: menu_ids.value, api_infos: apiInfos })
  code === 200 ? $message?.success('设置成功') : $message?.error(msg)
  // 回读一次，同步最新状态
  const result = await api.getRoleAuthorized({ id: role_id.value })
  menu_ids.value = result.data.menus.map(v => v.id)
}
```

`if (!item.children)` 过滤掉**分组节点**（`/api/v1/user` 这种虚拟父节点），只提交真实接口——因为后端 `RoleController.update_roles` 是按 `(path, method)` 精确查 `Api` 表的：

```python
await role.apis.clear()
for item in api_infos:
    api_obj = await Api.filter(path=item.get("path"), method=item.get("method")).first()
    await role.apis.add(api_obj)
```

> ⚠️ 此处 `api_obj` 可能为 `None`（若前端传了已删除的 API），`role.apis.add(None)` 会抛异常。建议加判空。
>
> ⚠️ `NTabs` 用了 `display-directive="show"`（而非默认的 `if`），保证两个 Tree 的实例都存活，`apiTree.value.getCheckedData()` 才能取到值。这是个容易踩的坑。

#### 5.22.3 审计日志页

[views/system/auditlog/index.vue](web/src/views/system/auditlog/index.vue) 特点是**只读 + 多条件 + 详情抽屉**：

- 查询条件最多：操作人、功能模块、请求方法、接口描述、请求路径、状态码、时间范围（`NDatePicker type="daterange"`）
- 时间范围转成 `start_time`/`end_time` 传给后端，后端用 `Q(created_at__range=[start,end])` 或单边 `__gte`/`__lte`
- 点击行打开抽屉，用 `NDescriptions` 展示完整 `request_args` 与 `response_body`（`JSON.stringify(..., null, 2)` + `<pre>` 格式化）
- 无 `useCRUD`（不需要增删改），直接用 `CrudTable` + `api.getAuditLogList`

---

### 5.23 前后端联调的关键约定（速查表）

| 约定项         | 后端                                          | 前端                                               | 违反后果                     |
| -------------- | --------------------------------------------- | -------------------------------------------------- | ---------------------------- |
| Token 传递     | `Header(...)` 名为 `token`                | `config.headers.token = token`                   | 422 缺少必需请求头           |
| API 前缀       | `register_routers(prefix="/api")` + `/v1` | `VITE_BASE_API = '/api/v1'`                      | 404                          |
| 响应结构       | `Success/Fail/SuccessExtra`                 | `resResolve` 判 `data.code === 200`            | 全部请求弹「未知异常」       |
| 分页字段       | `SuccessExtra(total, page, page_size)`      | `const {data, total} = await getData()`          | 表格空白、总数为 0           |
| 权限串         | `api.method.lower() + api.path`             | `v-permission="'post/api/v1/user/update'"`       | 按钮全部消失或全部显示       |
| 菜单 component | `/system/user`                              | `vueModules['/src/views/system/user/index.vue']` | 路由组件 undefined，页面空白 |
| 菜单 name      | `Menu.name`（无 unique 约束）               | 作 vue-router`name` + `defineOptions({name})`  | 路由互相覆盖、KeepAlive 失效 |
| 字段命名       | snake_case（`is_hidden`）                   | camelCase（`isHidden`），在 `buildRoutes` 转换 | 菜单不隐藏/缓存失效          |
| 时间格式       | `%Y-%m-%d %H:%M:%S`（`to_dict` 已格式化） | `formatDate` 用 dayjs 再格式化                   | 显示 Invalid Date            |
| 错误消息       | `HTTPException(detail="...")` → `msg`    | `resolveResError` 优先用后端 msg                 | 用户看到「未知异常」         |

---

## 六、前后端接口契约

### 6.1 完整接口清单

前端集中声明于 [web/src/api/index.js](web/src/api/index.js)，后端分布于 `app/api/v1/*`。以下为**全量清单**（`权限` 列表示该接口在 API 表中登记的权限串，`—` 表示不纳入权限管理）：

#### 基础模块（tags=「基础模块」，prefix=`/api/v1/base`，不挂 DependPermission）

| 方法 | 路径                             | summary      | 鉴权       | 权限串                               | 请求                             | 响应                              |
| ---- | -------------------------------- | ------------ | ---------- | ------------------------------------ | -------------------------------- | --------------------------------- |
| POST | `/api/v1/base/access_token`    | 获取token    | 无         | —（不采集）                         | `{username, password}`         | `{access_token, username}`      |
| GET  | `/api/v1/base/userinfo`        | 查看用户信息 | DependAuth | `get/api/v1/base/userinfo`         | —                               | 用户全字段（除 password）+ avatar |
| GET  | `/api/v1/base/usermenu`        | 查看用户菜单 | DependAuth | `get/api/v1/base/usermenu`         | —                               | 两级菜单树数组                    |
| GET  | `/api/v1/base/userapi`         | 查看用户API  | DependAuth | `get/api/v1/base/userapi`          | —                               | `["get/api/v1/user/list", ...]` |
| POST | `/api/v1/base/update_password` | 修改密码     | DependAuth | `post/api/v1/base/update_password` | `{old_password, new_password}` | `Success/Fail`                  |

#### 用户模块（tags=「用户模块」，prefix=`/api/v1/user`，挂 DependPermission）

| 方法   | 路径                | summary      | 权限串                              | 请求参数                                            | 响应                                        |
| ------ | ------------------- | ------------ | ----------------------------------- | --------------------------------------------------- | ------------------------------------------- |
| GET    | `/list`           | 查看用户列表 | `get/api/v1/user/list`            | Query:`page, page_size, username, email, dept_id` | SuccessExtra，每项含`roles[]`、`dept{}` |
| GET    | `/get`            | 查看用户     | `get/api/v1/user/get`             | Query:`user_id`（必填）                           | Success                                     |
| POST   | `/create`         | 创建用户     | `post/api/v1/user/create`         | Body: UserCreate                                    | 邮箱重复 →`Fail(400)`                    |
| POST   | `/update`         | 更新用户     | `post/api/v1/user/update`         | Body: UserUpdate（含`id`、`role_ids`）          | Success                                     |
| DELETE | `/delete`         | 删除用户     | `delete/api/v1/user/delete`       | Query:`user_id`（必填）                           | Success                                     |
| POST   | `/reset_password` | 重置密码     | `post/api/v1/user/reset_password` | Body:`{"user_id": 1}`（embed）                    | 重置为`123456`；超管 → 403               |

#### 角色模块（tags=「角色模块」，prefix=`/api/v1/role`）

| 方法   | 路径            | summary      | 权限串                          | 请求参数                                            |
| ------ | --------------- | ------------ | ------------------------------- | --------------------------------------------------- |
| GET    | `/list`       | 查看角色列表 | `get/api/v1/role/list`        | Query:`page, page_size, role_name`                |
| GET    | `/get`        | 查看角色     | `get/api/v1/role/get`         | Query:`role_id`                                   |
| POST   | `/create`     | 创建角色     | `post/api/v1/role/create`     | Body: RoleCreate；重名 → 400                       |
| POST   | `/update`     | 更新角色     | `post/api/v1/role/update`     | Body: RoleUpdate                                    |
| DELETE | `/delete`     | 删除角色     | `delete/api/v1/role/delete`   | Query:`role_id`                                   |
| GET    | `/authorized` | 查看角色权限 | `get/api/v1/role/authorized`  | Query:`id` → 返回含 `menus[]`、`apis[]`      |
| POST   | `/authorized` | 更新角色权限 | `post/api/v1/role/authorized` | Body:`{id, menu_ids[], api_infos[{path,method}]}` |

#### 菜单模块（tags=「菜单模块」，prefix=`/api/v1/menu`）

| 方法   | 路径        | summary      | 权限串                        | 备注                                                        |
| ------ | ----------- | ------------ | ----------------------------- | ----------------------------------------------------------- |
| GET    | `/list`   | 查看菜单列表 | `get/api/v1/menu/list`      | 返回**递归树**（不限层级），`page/page_size` 不生效 |
| GET    | `/get`    | 查看菜单     | `get/api/v1/menu/get`       | Query:`menu_id`                                           |
| POST   | `/create` | 创建菜单     | `post/api/v1/menu/create`   | Body: MenuCreate                                            |
| POST   | `/update` | 更新菜单     | `post/api/v1/menu/update`   | Body: MenuUpdate                                            |
| DELETE | `/delete` | 删除菜单     | `delete/api/v1/menu/delete` | Query:`id`；**有子菜单则拒绝**                      |

#### API 模块（tags=「API模块」，prefix=`/api/v1/api`）

| 方法   | 路径         | summary     | 权限串                       | 备注                                                                         |
| ------ | ------------ | ----------- | ---------------------------- | ---------------------------------------------------------------------------- |
| GET    | `/list`    | 查看API列表 | `get/api/v1/api/list`      | Query:`page, page_size, path, summary, tags`；固定 `order=["tags","id"]` |
| GET    | `/get`     | 查看Api     | `get/api/v1/api/get`       | Query:`id`                                                                 |
| POST   | `/create`  | 创建Api     | `post/api/v1/api/create`   | 手工登记（一般不用，靠 refresh）                                             |
| POST   | `/update`  | 更新Api     | `post/api/v1/api/update`   |                                                                              |
| DELETE | `/delete`  | 删除Api     | `delete/api/v1/api/delete` | ⚠️ 下次 refresh 会重新出现                                                 |
| POST   | `/refresh` | 刷新API列表 | `post/api/v1/api/refresh`  | ★ 反射`app.routes` 全量同步                                               |

#### 部门模块（tags=「部门模块」，prefix=`/api/v1/dept`）

| 方法   | 路径        | summary      | 权限串                        | 备注                                       |
| ------ | ----------- | ------------ | ----------------------------- | ------------------------------------------ |
| GET    | `/list`   | 查看部门列表 | `get/api/v1/dept/list`      | Query:`name`；返回**树形**，非分页 |
| GET    | `/get`    | 查看部门     | `get/api/v1/dept/get`       | Query:`id`                               |
| POST   | `/create` | 创建部门     | `post/api/v1/dept/create`   | `@atomic` 事务 + 闭包表                  |
| POST   | `/update` | 更新部门     | `post/api/v1/dept/update`   | ⚠️ 换父级有已知 bug（见 5.11）           |
| DELETE | `/delete` | 删除部门     | `delete/api/v1/dept/delete` | 软删除`is_deleted=True`                  |

#### 审计日志模块（tags=「审计日志模块」，prefix=`/api/v1/auditlog`）

| 方法 | 路径      | summary      | 权限串                       | 备注                                                                                                                        |
| ---- | --------- | ------------ | ---------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| GET  | `/list` | 查看操作日志 | `get/api/v1/auditlog/list` | Query:`page, page_size, username, module, method, summary, path, status, start_time, end_time`；固定 `-created_at` 倒序 |

### 6.2 Pydantic Schema 契约

**用户**（[schemas/users.py](app/schemas/users.py)）：

```python
class UserCreate(BaseModel):
    email: EmailStr = Field(example="admin@qq.com")     # ★ EmailStr 自动校验格式，需 email-validator
    username: str = Field(example="admin")
    password: str = Field(example="123456")
    is_active: Optional[bool] = True
    is_superuser: Optional[bool] = False
    role_ids: Optional[List[int]] = []                   # 不参与建库，由 controller 单独处理
    dept_id: Optional[int] = Field(0, description="部门ID")

    def create_dict(self):
        return self.model_dump(exclude_unset=True, exclude={"role_ids"})

class UserUpdate(BaseModel):
    id: int                                              # 更新必须带主键
    email: EmailStr
    username: str
    is_active: Optional[bool] = True
    is_superuser: Optional[bool] = False
    role_ids: Optional[List[int]] = []
    dept_id: Optional[int] = 0

class UpdatePassword(BaseModel):
    old_password: str = Field(description="旧密码")
    new_password: str = Field(description="新密码")
```

> 📌 **`role_ids` 混入 Schema 为什么不会报错**：`role_ids` 不是 `User` 模型字段，但 `create_user` → `CRUDBase.create` → `self.model(**obj_dict)` 会把它一起传进去。之所以能正常工作，是因为 Tortoise ORM 的 `Model.__init__` 内部委托给 `_set_kwargs()`，而该方法是一条 `if/elif` 链：只处理 `fk_fields`、`o2o_fields`、`fields_db_projection`、`m2m_fields`、`backward_fk_fields` 中的键，**未命中的键被静默跳过**。`update_from_dict()` 的官方文档字符串也明确写着 "This will ignore any extra fields"。因此 `role_ids` 一路被忽略，最终由路由层的 `update_roles(new_user, user_in.role_ids)` 单独消费。
>
> ⚠️ **但这是一个危险的隐式依赖**：如果哪天有人把字段名改成与真实 M2M 字段同名（例如把 `role_ids` 写成 `roles`），`_set_kwargs` 会命中 `elif key in meta.m2m_fields` 分支并抛出 `ConfigurationError: You can't set m2m relations through init`。因此：
>
> - **新增 Schema 时不要把「关联 ID 数组」与模型字段混在同一个 Create/Update Schema 里**，应像 `RoleUpdateMenusApis` 那样定义独立 Schema；
> - [schemas/users.py](app/schemas/users.py) 中的 `UserCreate.create_dict()`（`exclude={"role_ids"}`）与 [schemas/depts.py](app/schemas/depts.py) 中的 `DeptUpdate.update_dict()` 都是**已定义但从未被调用的死代码**，是遗留的未完成重构痕迹。建议要么在 controller 中真正启用它们（`self.create(obj_in.create_dict())`），要么删除以免误导。
>
> `dept_id` 是真实字段，正常参与建库/更新，不受上述机制影响。

**角色**（[schemas/roles.py](app/schemas/roles.py)）：

```python
class RoleCreate(BaseModel):
    name: str = Field(example="管理员")
    desc: str = Field("", example="管理员角色")

class RoleUpdate(BaseModel):
    id: int = Field(example=1)
    name: str; desc: str = ""

class RoleUpdateMenusApis(BaseModel):       # 专用于授权接口
    id: int
    menu_ids: list[int] = []
    api_infos: list[dict] = []              # [{path, method}]
```

**菜单**（[schemas/menus.py](app/schemas/menus.py)）：

```python
class MenuType(StrEnum):
    CATALOG = "catalog"      # 目录（有子菜单，component 必须是 Layout）
    MENU = "menu"            # 页面（component 指向 views 下的目录）

class BaseMenu(BaseModel):
    children: Optional[list["BaseMenu"]]     # ★ 自引用，Pydantic 支持递归模型
```

**API / 部门**：均为 `BaseXxx` + `XxxCreate(BaseXxx)` + `XxxUpdate(BaseXxx)` 加 `id` 字段的三件套模式（Python 3.12 的 `class ApiCreate(BaseApi): ...` 空体语法，项目用 `...` 表示「无新增字段」）。

**登录/JWT**（[schemas/login.py](app/schemas/login.py)）：

```python
class CredentialsSchema(BaseModel):
    username: str = Field(..., description="用户名称", example="admin")
    password: str = Field(..., description="密码", example="123456")

class JWTOut(BaseModel):
    access_token: str
    username: str

class JWTPayload(BaseModel):
    user_id: int
    username: str
    is_superuser: bool
    exp: datetime                  # PyJWT 自动转 Unix 时间戳并校验
```

`Field(...)` 中的 `example` 会直接呈现在 Swagger UI 的「Example Value」中，`/docs` 页面可直接「Try it out」调试——**这是 FastAPI 相比 Flask 最直观的开发效率提升**。

### 6.3 Swagger 文档的使用

启动后端访问 `http://localhost:9999/docs`：

- 接口按 `tags` 分组（基础模块/用户模块/…），与「API管理」页面的分组一致
- 每个接口的 `summary` 就是页面标题来源，`description` 参数说明来自 `Query(..., description=)`
- **调试带权限的接口**：由于用的是自定义 `token` 请求头而非标准 `Authorization`，Swagger 的「Authorize」按钮**不可用**。需要在每个请求的 Parameters 里手动填 `token` 头，或填 `dev` 走开发后门（见 5.3.1）
- `/redoc` 提供另一种更适合阅读的文档视图

> 💡 **改进建议**：把 `Header(...)` 换成 FastAPI 的 `HTTPBearer` 安全方案，或在 `create_app` 中配置 `swagger_ui_parameters={"persistAuthorization": true}` + 自定义 `APIKeyHeader`，即可让 Swagger 支持一键授权。

---

## 七、二次开发实操指南

### 7.1 新增一个完整业务模块（端到端）

以「**商品管理**」（`Goods`：name / price / category_id / status）为例，走完全部 9 步。

#### 步骤 1：定义模型

新建或编辑 [app/models/admin.py](app/models/admin.py)：

```python
class Goods(BaseModel, TimestampMixin):
    name = fields.CharField(max_length=100, description="商品名称", index=True)
    price = fields.DecimalField(max_digits=10, decimal_places=2, description="价格")
    category_id = fields.IntField(null=True, description="分类ID", index=True)
    status = fields.CharEnumField(GoodsStatus, default=GoodsStatus.ON_SALE, description="状态", index=True)
    is_deleted = fields.BooleanField(default=False, description="软删除", index=True)

    class Meta:
        table = "goods"
```

若需要枚举，加到 [app/models/enums.py](app/models/enums.py)：

```python
class GoodsStatus(StrEnum):
    ON_SALE = "on_sale"
    OFF_SHELF = "off_shelf"
```

> 📌 [app/models/__init__.py](app/models/__init__.py) 已是 `from .admin import *`，放在 `admin.py` 中**无需额外导入**。若新建独立文件（如 `goods.py`），必须在 `__init__.py` 中加 `from .goods import *`，否则 Tortoise/Aerich 扫描不到模型。

#### 步骤 2：定义 Schema

新建 `app/schemas/goods.py`：

```python
from typing import Optional
from pydantic import BaseModel, Field

class BaseGoods(BaseModel):
    name: str = Field(..., description="商品名称", example="iPhone 15")
    price: float = Field(..., description="价格", example=5999.0)
    category_id: Optional[int] = Field(None, description="分类ID")
    status: Optional[str] = Field("on_sale", description="状态")

class GoodsCreate(BaseModel):
    name: str = Field(example="iPhone 15")
    price: float = Field(example=5999.0)
    category_id: Optional[int] = None
    status: Optional[str] = "on_sale"

class GoodsUpdate(GoodsCreate):
    id: int
```

> ⚠️ 注意**不要把非模型字段混进 Create/Update Schema**（参见 6.2 中 `role_ids` 的教训）。若确实需要（如关联 ID 数组），应定义独立的 Schema（像 `RoleUpdateMenusApis` 那样），并在 controller 中显式处理。

#### 步骤 3：编写 Controller

新建 `app/controllers/goods.py`：

```python
from app.core.crud import CRUDBase
from app.models.admin import Goods
from app.schemas.goods import GoodsCreate, GoodsUpdate

class GoodsController(CRUDBase[Goods, GoodsCreate, GoodsUpdate]):
    def __init__(self):
        super().__init__(model=Goods)

    # 只写「CRUDBase 覆盖不到」的领域逻辑，例如：
    async def off_shelf(self, goods_id: int) -> None:
        obj = await self.get(id=goods_id)
        obj.status = "off_shelf"
        await obj.save()

goods_controller = GoodsController()      # ★ 模块级单例，命名约定
```

如需导出到 `from app.controllers import goods_controller`，在 [controllers/__init__.py](app/controllers/__init__.py) 中追加：

```python
from .goods import goods_controller as goods_controller
```

#### 步骤 4：编写路由

新建目录 `app/api/v1/goods/`，两个文件：

`app/api/v1/goods/__init__.py`：

```python
from fastapi import APIRouter
from .goods import router

goods_router = APIRouter()
goods_router.include_router(router, tags=["商品模块"])     # ★ tags 决定 API 表的 module 字段

__all__ = ["goods_router"]
```

`app/api/v1/goods/goods.py`：

```python
from fastapi import APIRouter, Query
from tortoise.expressions import Q

from app.controllers.goods import goods_controller
from app.schemas.base import Success, SuccessExtra, Fail
from app.schemas.goods import *

router = APIRouter()

@router.get("/list", summary="查看商品列表")
async def list_goods(
    page: int = Query(1, description="页码"),
    page_size: int = Query(10, description="每页数量"),
    name: str = Query("", description="商品名称，用于搜索"),
    status: str = Query("", description="状态"),
):
    q = Q(is_deleted=False)                    # 软删除过滤
    if name:   q &= Q(name__contains=name)
    if status: q &= Q(status=status)
    total, objs = await goods_controller.list(page=page, page_size=page_size,
                                              search=q, order=["-id"])   # ★ 记得传 order
    data = [await obj.to_dict() for obj in objs]
    return SuccessExtra(data=data, total=total, page=page, page_size=page_size)

@router.get("/get", summary="查看商品")
async def get_goods(id: int = Query(..., description="商品ID")):
    obj = await goods_controller.get(id=id)
    return Success(data=await obj.to_dict())

@router.post("/create", summary="创建商品")
async def create_goods(goods_in: GoodsCreate):
    await goods_controller.create(obj_in=goods_in)
    return Success(msg="Created Successfully")

@router.post("/update", summary="更新商品")
async def update_goods(goods_in: GoodsUpdate):
    await goods_controller.update(id=goods_in.id, obj_in=goods_in)
    return Success(msg="Updated Successfully")

@router.delete("/delete", summary="删除商品")
async def delete_goods(id: int = Query(..., description="商品ID")):
    obj = await goods_controller.get(id=id)
    obj.is_deleted = True
    await obj.save()
    return Success(msg="Deleted Success")
```

#### 步骤 5：注册路由（★ 权限挂载的关键一步）

编辑 [app/api/v1/__init__.py](app/api/v1/__init__.py)：

```python
from .goods import goods_router

v1_router.include_router(goods_router, prefix="/goods", dependencies=[DependPermission])
#                                                    ▲                     ▲
#                                              URL 前缀            ★ 必须挂，否则不进 API 表、不受权限管控
```

#### 步骤 6：同步 API 元数据

```bash
python run.py                  # 启动后端
```

然后二选一：

- 打开 `http://localhost:9999/docs`，找到「API模块 → 刷新API列表」，Try it out 执行；
- 或登录前端 → 系统管理 → API管理 → 点「刷新」按钮。

此时 `api` 表会新增 5 条记录，`tags` 均为「商品模块」。

#### 步骤 7：授权给角色

前端 → 系统管理 → 角色管理 → 目标角色「设置权限」→ API权限页签勾选商品模块的接口 → 确定。
（超级管理员 `admin` 无需授权，`is_superuser` 直通。）

#### 步骤 8：创建前端页面

新建 `web/src/views/goods/index.vue`（**目录名与文件名必须遵循约定**）：

```html
<script setup>
import { h, onMounted, ref, resolveDirective, withDirectives } from 'vue'
import { NButton, NForm, NFormItem, NInput, NInputNumber, NPopconfirm, NTag } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import QueryBarItem from '@/components/query-bar/QueryBarItem.vue'
import CrudModal from '@/components/table/CrudModal.vue'
import CrudTable from '@/components/table/CrudTable.vue'
import { renderIcon } from '@/utils'
import { useCRUD } from '@/composables'
import api from '@/api'

defineOptions({ name: '商品管理' })        // ★ 必须与数据库菜单 name 完全一致（KeepAlive 依赖）

const $table = ref(null)
const queryItems = ref({})
const vPermission = resolveDirective('permission')

const { modalVisible, modalTitle, modalAction, modalLoading,
        handleAdd, handleEdit, handleDelete, handleSave, modalForm, modalFormRef }
  = useCRUD({
      name: '商品',
      initForm: { status: 'on_sale' },
      doCreate: api.createGoods,
      doUpdate: api.updateGoods,
      doDelete: api.deleteGoods,
      refresh: () => $table.value?.handleSearch(),
    })

onMounted(() => $table.value?.handleSearch())

const columns = [
  { title: '商品名称', key: 'name', align: 'center', ellipsis: { tooltip: true } },
  { title: '价格', key: 'price', align: 'center', width: 100,
    render: (row) => h('span', `¥${row.price}`) },
  { title: '状态', key: 'status', align: 'center', width: 80,
    render: (row) => h(NTag, { type: row.status === 'on_sale' ? 'success' : 'default' },
                       { default: () => (row.status === 'on_sale' ? '在售' : '下架') }) },
  { title: '操作', key: 'actions', width: 160, align: 'center', fixed: 'right',
    render: (row) => [
      withDirectives(
        h(NButton, { size:'small', type:'primary', style:'margin-right:8px',
                     onClick: () => handleEdit(row) },
          { default: () => '编辑', icon: renderIcon('material-symbols:edit', { size:16 }) }),
        [[vPermission, 'post/api/v1/goods/update']]),
      h(NPopconfirm, { onPositiveClick: () => handleDelete({ id: row.id }) },
        { trigger: () => withDirectives(
            h(NButton, { size:'small', type:'error' },
              { default: () => '删除', icon: renderIcon('material-symbols:delete-outline', {size:16}) }),
            [[vPermission, 'delete/api/v1/goods/delete']]),
          default: () => h('div', {}, '确定删除该商品吗?') }),
    ] },
]
</script>

<template>
  <CommonPage show-footer title="商品列表">
    <template #action>
      <NButton v-permission="'post/api/v1/goods/create'" type="primary" @click="handleAdd">
        新建商品
      </NButton>
    </template>

    <CrudTable ref="$table" v-model:query-items="queryItems" :columns="columns" :get-data="api.getGoodsList">
      <template #queryBar>
        <QueryBarItem label="名称" :label-width="50">
          <NInput v-model:value="queryItems.name" clearable placeholder="请输入商品名称"
                  @keypress.enter="$table?.handleSearch()" />
        </QueryBarItem>
      </template>
    </CrudTable>

    <CrudModal v-model:visible="modalVisible" :title="modalTitle" :loading="modalLoading" @save="handleSave">
      <NForm ref="modalFormRef" label-placement="left" :label-width="80"
             :model="modalForm" :disabled="modalAction === 'view'">
        <NFormItem label="商品名称" path="name"
                   :rule="{ required:true, message:'请输入商品名称', trigger:['input','blur'] }">
          <NInput v-model:value="modalForm.name" placeholder="请输入商品名称" />
        </NFormItem>
        <NFormItem label="价格" path="price"
                   :rule="{ required:true, type:'number', message:'请输入价格', trigger:['input','blur'] }">
          <NInputNumber v-model:value="modalForm.price" :min="0" :precision="2" style="width:100%" />
        </NFormItem>
      </NForm>
    </CrudModal>
  </CommonPage>
</template>
```

#### 步骤 9：声明前端 API + 配置菜单

编辑 [web/src/api/index.js](web/src/api/index.js)，追加：

```js
  // goods
  getGoodsList: (params = {}) => request.get('/goods/list', { params }),
  getGoodsById: (params = {}) => request.get('/goods/get', { params }),
  createGoods:  (data = {})   => request.post('/goods/create', data),
  updateGoods:  (data = {})   => request.post('/goods/update', data),
  deleteGoods:  (params = {}) => request.delete('/goods/delete', { params }),
```

最后在前端 → 系统管理 → 菜单管理 → 新建：

| 字段     | 值           | 说明                                                                                       |
| -------- | ------------ | ------------------------------------------------------------------------------------------ |
| 菜单类型 | 菜单         |                                                                                            |
| 菜单名称 | `商品管理` | ★ 必须与`defineOptions({name})` 一致，且全局唯一                                        |
| 路由地址 | `/goods`   | 一级菜单带前导斜杠                                                                         |
| 组件路径 | `/goods`   | ★ 对应`views/goods/index.vue`，**不含 `/src/views` 前缀与 `/index.vue` 后缀** |
| 菜单图标 | 任选         | IconPicker 选择                                                                            |
| 排序     | 3            |                                                                                            |
| 上级菜单 | 顶级（0）    | 若挂在「系统管理」下，路由地址改为`goods`（不带斜杠）                                    |
| 缓存页面 | 是           | →`meta.keepAlive`                                                                       |

保存后**刷新浏览器**（重新走 `addDynamicRoutes`），菜单即出现。再到「角色管理」给非超管角色勾选该菜单。

**⚠️ 三个最容易踩的坑**：

1. `component` 路径写错 → `vueModules[...]` 为 `undefined` → 页面空白且控制台无报错。**验证方法**：浏览器控制台执行 `Object.keys(import.meta.glob)` 不可行，可在 `buildRoutes` 里 `console.log(vueModules)` 查看可用键。
2. 忘记 `dependencies=[DependPermission]` → 接口不进 API 表 → 非超管也能访问（无权限管控）。
3. 忘记点「刷新API」 → 角色授权页看不到新接口。

### 7.2 只新增一个接口（不加模块）

在已有模块（如 `users.py`）中加一个函数即可，无需改 `__init__.py`（模块级 `DependPermission` 已覆盖）：

```python
@router.post("/batch_delete", summary="批量删除用户")
async def batch_delete_user(user_ids: list[int] = Body(..., embed=True, description="用户ID列表")):
    for uid in user_ids:
        await user_controller.remove(id=uid)
    return Success(msg="Deleted Successfully")
```

然后：刷新 API → 角色授权 → 前端 `api/index.js` 加声明 → 按钮加 `v-permission="'post/api/v1/user/batch_delete'"`。

> 💡 若要**批量删除的原子性**，应在 controller 中用 `@atomic()` 包裹，或改用 `await User.filter(id__in=user_ids).delete()` 一条 SQL 完成。

### 7.3 修改数据库结构（迁移流程）

```bash
# 1. 修改 app/models/*.py 中的字段

# 2. 生成迁移文件（对比模型与 migrations/ 中的历史）
make migrate          # 等价于 aerich migrate
# → 生成 migrations/models/1_xxx.py

# 3. 应用迁移
make upgrade          # 等价于 aerich upgrade
# → 执行 ALTER TABLE，并在 aerich 表记录版本

# 若要回滚到全新状态（开发期常用）
make clean-db         # 删除 migrations/ 与 db.sqlite3*
python run.py         # init_db() 重新生成基线
```

> ⚠️ **`migrations/` 在 `.gitignore` 中被排除**。这意味着团队成员之间的迁移文件**不共享**，每人本地各生成一套。这在开发期方便（`clean-db` 一键重置），但**生产环境不可接受**——生产需要版本化、可回溯、可 review 的迁移文件。上生产前应把 `migrations/` 从 `.gitignore` 移除并提交。
>
> ⚠️ **SQLite 的 ALTER 限制**：SQLite 不支持删除列、修改列类型（3.35+ 才支持 DROP COLUMN）。若模型改动较大，Aerich 可能生成无法执行的迁移，此时只能 `make clean-db` 重建（会丢数据）。生产环境建议直接用 MySQL/PostgreSQL。

### 7.4 切换数据库

以 MySQL 为例：

```bash
# 1. 安装异步驱动
uv add "tortoise-orm[asyncmy]"        # 或 pip install "tortoise-orm[asyncmy]"
```

```python
# 2. 编辑 app/settings/config.py
TORTOISE_ORM = {
    "connections": {
        "mysql": {
            "engine": "tortoise.backends.mysql",
            "credentials": {
                "host": "localhost", "port": 3306,
                "user": "root", "password": "yourpassword",
                "database": "vue_fastapi_admin", "charset": "utf8mb4",
            },
        },
    },
    "apps": {
        "models": {
            "models": ["app.models", "aerich.models"],
            "default_connection": "mysql",              # ★ 改这里
        },
    },
    "use_tz": False,
    "timezone": "Asia/Shanghai",
}
```

```sql
-- 3. 建库（字符集必须 utf8mb4，否则 emoji/中文报错）
CREATE DATABASE vue_fastapi_admin DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

```bash
# 4. 清理 SQLite 残留并重启
make clean-db
python run.py
```

> 🔐 **不要把数据库密码提交到仓库**。`BaseSettings` 支持环境变量覆盖，但 `TORTOISE_ORM` 是嵌套 dict，环境变量覆盖较麻烦。推荐做法：在 `config.py` 中读 `os.getenv("DB_HOST")` 等，或用 `.env` 文件（pydantic-settings 默认支持，需在 `Settings` 中加 `model_config = SettingsConfigDict(env_file=".env")`）并把 `.env` 加入 `.gitignore`。

### 7.5 使用后台任务

基础设施已就绪（见 5.8.3），任意位置可直接调用：

```python
from app.core.bgtask import BgTasks

async def send_welcome_email(email: str, username: str):
    ...   # 耗时操作：SMTP / HTTP 调用 / 文件生成

@router.post("/create", summary="创建用户")
async def create_user(user_in: UserCreate):
    new_user = await user_controller.create_user(obj_in=user_in)
    await BgTasks.add_task(send_welcome_email, new_user.email, new_user.username)
    #                      ▲ 不阻塞响应，在中间件 after_request 阶段执行
    return Success(msg="Created Successfully")
```

**注意事项**：

- 任务函数可以是同步或异步（Starlette 的 `BackgroundTasks` 对同步函数会用线程池执行）。
- 任务中**不要依赖 `CTX_USER_ID`**：`contextvars` 在 `BackgroundTasks` 执行时可能已切换上下文。需要用户信息就作为参数显式传入。
- 任务异常**不会传播给客户端**（响应已发出），只会打到日志。关键任务需自行 try/except + 重试/告警。
- 若任务非常重要（不能丢），应改用消息队列（Celery / ARQ / Dramatiq）而非 `BackgroundTasks`。

### 7.6 前端开发常用配方

**① 新增一个不需要后端的静态页面**

在 `web/src/views/` 下建目录 + `index.vue`，然后在 [routes/index.js](web/src/router/routes/index.js) 的 `basicRoutes` 中注册：

```js
{
  name: 'About',
  path: '/about',
  component: Layout,
  children: [{
    path: '',
    component: () => import('@/views/about/index.vue'),
    name: 'AboutDefault',
    meta: { title: '关于', icon: 'mdi:information-outline', order: 98 },
  }],
}
```

**② 表格列渲染速查**

```js
// 文本 + 省略提示
{ title:'名称', key:'name', ellipsis:{ tooltip:true }, align:'center' }
// 嵌套字段
{ title:'部门', key:'dept.name' }
// 标签
render: (row) => h(NTag, { type:'info' }, { default: () => row.name })
// 图标按钮
render: (row) => h(NButton, { size:'small', text:true },
                   { icon: renderIcon('mdi:pencil', { size:16 }) })
// 带权限的按钮
withDirectives(h(NButton, {...}, {...}), [[vPermission, 'post/api/v1/xxx/yyy']])
// 时间格式化
render: (row) => h('span', formatDate(row.created_at))
// 开关
render: (row) => h(NSwitch, { value: row.is_active, onUpdateValue: (v) => toggle(row, v) })
// 图片
render: (row) => h(NImage, { src: row.avatar, width: 40, style:'border-radius:50%' })
// 多行操作按钮：返回数组
render: (row) => [ btn1, btn2, btn3 ]
```

**③ 表单校验规则**

```js
:NFormItem path="email" :rule="[
  { required: true, message: '请输入邮箱', trigger: ['input','blur'] },
  { type: 'email', message: '邮箱格式不正确', trigger: ['input','blur'] },
]"
// 自定义校验器
{ validator: (rule, value) => value?.length >= 6, message: '至少6位', trigger: 'blur' }
// 数字类型（NInputNumber 必须声明 type:'number'，否则 required 校验失效）
{ required: true, type: 'number', message: '请输入价格', trigger: ['input','blur'] }
```

**④ 二次确认对话框**

```js
$dialog.confirm({
  title: '确认操作',
  content: '此操作不可撤销，确定继续？',
  type: 'warning',
  confirm: async () => { await api.doSomething(); $message.success('成功') },
  cancel: () => {},
})
```

**⑤ 树形选择器数据准备**

后端返回的树（`getDepts` / `getMenus`）字段名是 `name`/`id`/`children`，而 `NTreeSelect` 默认要 `label`/`key`/`children`，需指定映射：

```html
<NTreeSelect :options="deptOption" key-field="id" label-field="name"
             v-model:value="modalForm.dept_id" clearable />
```

`NTree` 的 API 权限树则用 `key-field="unique_id" label-field="summary"`（见 5.22.2）。

**⑥ 组件自动导入的边界**

`unplugin-vue-components` 只自动导入 **Naive UI 组件**（`NButton` → `<n-button>`）与**图标组件**。以下内容**必须手动 import**：

- 项目自有组件（`CommonPage`、`CrudTable`、`TheIcon`…）
- Naive UI 的**函数式 API**（`h(NButton, ...)` 中的 `NButton`）——因为这是在 JS 中引用值而非模板标签
- `useCRUD`、`api`、工具函数

**⑦ 修改主题色**

编辑 [web/settings/theme.json](web/settings/theme.json) 的 `naiveThemeOverrides.common.primaryColor`，Naive UI 组件与 UnoCSS 的 `*-primary` 类会同步生效（见 5.12.4）。

**⑧ 新增 i18n 文案**

同时编辑 [cn.json](web/i18n/messages/cn.json) 与 [en.json](web/i18n/messages/en.json)，键路径保持一致，模板中用 `$t('your.key')`。

---

## 八、部署方案

### 8.1 本地开发

**后端**（推荐 uv）：

```bash
cd "e:\Programs\Python\Python Code\Vue-Fastapi-Admin"

# 安装 uv（若未安装）
pip install uv

# 创建并激活虚拟环境
uv venv
.\.venv\Scripts\activate          # Windows PowerShell/CMD
# source .venv/bin/activate       # Linux/Mac

# 安装依赖
uv add pyproject.toml             # 或 pip install -r requirements.txt

# 启动（首次会自动建库、迁移、写种子数据）
python run.py
# → http://localhost:9999/docs
```

**前端**：

```bash
cd web
npm i -g pnpm                     # 若未安装 pnpm
pnpm i                            # 或 npm i
pnpm dev
# → 自动打开 http://localhost:3100（VITE_USE_PROXY=true，代理到 9999）
```

**登录**：`admin` / `123456`

**其他命令**：

```bash
# 后端
make start          # = python run.py
make check          # black --check + isort --check + ruff
make format         # 自动格式化
make lint           # ruff check ./app
make migrate        # aerich migrate
make upgrade        # aerich upgrade
make clean-db       # 清空 migrations/ 与 db.sqlite3*

# 前端
pnpm build          # 打包到 web/dist（自动打开体积分析报告）
pnpm preview        # 预览打包产物
pnpm lint           # eslint
pnpm lint:fix       # eslint --fix
pnpm prettier       # 全量格式化
```

> ⚠️ `Makefile` 使用了 `sed`、`find -exec`、`rm -f`、`perl`、`awk` 等 **Unix 命令**，在原生 Windows PowerShell 下**无法直接使用**（`make` 本身也需额外安装）。Windows 用户请：① 直接运行底层命令（`python run.py`、`ruff check ./app`、`aerich migrate`）；② 或在 WSL / Git Bash 中执行 make。
>
> ⚠️ `make test` 引用了 `.env` 文件（`$(eval include .env)`），但仓库中**不存在 `.env`**，且项目**没有任何测试文件**。该目标当前不可用，见 [9.3](#93-质量保障计划)。

### 8.2 Docker 部署

#### 方式一：拉取官方镜像

```bash
docker pull mizhexiaoxiao/vue-fastapi-admin:latest
docker run -d --restart=always --name=vue-fastapi-admin -p 9999:80 mizhexiaoxiao/vue-fastapi-admin
# → http://localhost:9999
```

#### 方式二：本地构建

```bash
git clone https://github.com/mizhexiaoxiao/vue-fastapi-admin.git
cd vue-fastapi-admin
docker build --no-cache . -t vue-fastapi-admin
docker run -d --restart=always --name=vue-fastapi-admin -p 9999:80 vue-fastapi-admin
```

#### Dockerfile 多阶段构建剖析

[Dockerfile](Dockerfile)：

```dockerfile
# ═══ Stage 1：前端构建（node:18.12.0-alpine3.16，仅用于编译，不进最终镜像）═══
FROM node:18.12.0-alpine3.16 AS web
WORKDIR /opt/vue-fastapi-admin
COPY /web ./web
RUN cd /opt/vue-fastapi-admin/web && npm i --registry=https://registry.npmmirror.com && npm run build
#   → 产出 /opt/vue-fastapi-admin/web/dist

# ═══ Stage 2：运行时（python:3.11-slim-bullseye）═══
FROM python:3.11-slim-bullseye
WORKDIR /opt/vue-fastapi-admin
ADD . .
COPY /deploy/entrypoint.sh .

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked,id=core-apt \
    --mount=type=cache,target=/var/lib/apt,sharing=locked,id=core-apt \
    sed -i "s@http://.*.debian.org@http://mirrors.ustc.edu.cn@g" /etc/apt/sources.list \
    && rm -f /etc/apt/apt.conf.d/docker-clean \
    && ln -sf /usr/share/zoneinfo/Asia/Shanghai /etc/localtime \
    && echo "Asia/Shanghai" > /etc/timezone \
    && apt-get update \
    && apt-get install -y --no-install-recommends gcc python3-dev bash nginx vim curl procps net-tools

RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY --from=web /opt/vue-fastapi-admin/web/dist /opt/vue-fastapi-admin/web/dist
ADD /deploy/web.conf /etc/nginx/sites-available/web.conf
RUN rm -f /etc/nginx/sites-enabled/default \
    && ln -s /etc/nginx/sites-available/web.conf /etc/nginx/sites-enabled/

ENV LANG=zh_CN.UTF-8
EXPOSE 80
ENTRYPOINT [ "sh", "entrypoint.sh" ]
```

**要点**：

| 技术点                        | 作用                                                                                                                      |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| 多阶段构建                    | Node（约 300MB）只存在于 stage 1，最终镜像只含 Python + Nginx +`dist` 静态文件，**体积大幅缩小**                  |
| `--mount=type=cache`        | BuildKit 的 apt 缓存挂载，重复构建时不重新下载 deb 包（需 Docker 17.05+ 且启用 BuildKit）                                 |
| 换国内镜像源                  | `mirrors.ustc.edu.cn`（apt）+ `registry.npmmirror.com`（npm）+ `pypi.tuna.tsinghua.edu.cn`（pip），国内构建速度关键 |
| `gcc python3-dev`           | 编译`argon2-cffi-bindings`、`uvloop` 等含 C 扩展的依赖所需                                                            |
| 时区 + LANG                   | `Asia/Shanghai` 与 `zh_CN.UTF-8`，保证日志时间与中文输出正常                                                          |
| `vim curl procps net-tools` | 便于`docker exec` 进容器排错（生产可移除以减小体积）                                                                    |

**容器内进程模型**（[deploy/entrypoint.sh](deploy/entrypoint.sh)）：

```sh
#!/bin/sh
set -e
nginx          # 前台守护进程模式（daemon off 由 Debian 默认配置决定，此处后台启动）
python run.py  # uvicorn :9999，reload=True
```

**流量路径**：

```
浏览器 → 宿主:9999 → 容器:80 (Nginx)
                       ├─ /         → /opt/vue-fastapi-admin/web/dist（静态文件）
                       │              try_files $uri /index.html  ← SPA history 模式必需
                       └─ /api/     → proxy_pass http://127.0.0.1:9999（容器内 uvicorn）
```

[deploy/web.conf](deploy/web.conf)：

```nginx
server {
    listen 80;
    server_name localhost;
    location / {
        root /opt/vue-fastapi-admin/web/dist;
        index index.html index.htm;
        try_files $uri /index.html;      # ★ 找不到文件就回退到 index.html，交给前端路由
    }
    location ^~ /api/ {
        proxy_pass http://127.0.0.1:9999;  # ^~ 前缀匹配优先，不做正则回溯
    }
}
```

> 🔴 **生产环境的三处必改**：
>
> 1. **`python run.py` 里的 `reload=True` 必须关掉**。热重载会启动文件监视进程（watchfiles），生产环境既浪费资源又可能因文件变动意外重启。应改为：
>    ```bash
>    uvicorn app:app --host 0.0.0.0 --port 9999 --workers 4 --log-level info
>    ```
>
>    （`workers` 数一般取 CPU 核数 × 2 + 1；注意多 worker 下 SQLite 并发写入会锁库，应切换到 MySQL/PG。）
> 2. **`SECRET_KEY` 必须替换**（通过环境变量注入）。
> 3. **`DEBUG=False`**（影响日志级别）。
>
> ⚠️ **数据持久化**：`db.sqlite3` 在容器内，`docker rm` 后数据全丢。生产必须挂载卷：
>
> ```bash
> docker run -d --restart=always --name=vfa -p 9999:80 \
>   -v /data/vfa:/opt/vue-fastapi-admin \
>   -e SECRET_KEY="$(openssl rand -hex 32)" -e DEBUG=False \
>   vue-fastapi-admin
> ```
>
> 或直接用外部 MySQL（配置 `TORTOISE_ORM` 指向容器外的数据库）。
>
> ⚠️ **Nginx 代理未设置 `X-Forwarded-For` 等头**，后端拿到的 `request.client.host` 永远是 `127.0.0.1`，审计日志无法记录真实客户端 IP。建议补充：
>
> ```nginx
> proxy_set_header Host $host;
> proxy_set_header X-Real-IP $remote_addr;
> proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
> proxy_set_header X-Forwarded-Proto $scheme;
> ```
>
> 并让 uvicorn 加 `--proxy-headers --forwarded-allow-ips="*"`。

### 8.3 裸机 / 传统部署

```bash
# 1. 后端
cd /opt/vue-fastapi-admin
python3.11 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="..." DEBUG=False
# systemd 托管：
#   ExecStart=/opt/vue-fastapi-admin/venv/bin/uvicorn app:app --host 127.0.0.1 --port 9999 --workers 4

# 2. 前端
cd web && pnpm i && pnpm build       # 产出 web/dist

# 3. Nginx（参考 deploy/web.conf，把 root 改成实际路径）
```

systemd 服务单元示例（`/etc/systemd/system/vfa.service`）：

```ini
[Unit]
Description=Vue FastAPI Admin Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/vue-fastapi-admin
Environment="SECRET_KEY=your-secret"
Environment="DEBUG=False"
ExecStart=/opt/vue-fastapi-admin/venv/bin/uvicorn app:app --host 127.0.0.1 --port 9999 --workers 4
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now vfa
```

### 8.4 生产上线检查清单

| #  | 检查项                                       | 位置                                                 | 必需性      |
| -- | -------------------------------------------- | ---------------------------------------------------- | ----------- |
| 1  | 替换`SECRET_KEY`                           | 环境变量 /`config.py`                              | 🔴 必需     |
| 2  | `DEBUG=False`                              | 环境变量                                             | 🔴 必需     |
| 3  | 关闭 uvicorn`reload`                       | `run.py` / 启动命令                                | 🔴 必需     |
| 4  | 移除`token == "dev"` 后门                  | [dependency.py](app/core/dependency.py)               | 🔴 必需     |
| 5  | 修改默认 admin 密码                          | 首次登录后                                           | 🔴 必需     |
| 6  | `CORS_ORIGINS` 收窄为具体域名              | `config.py`                                        | 🟠 强烈建议 |
| 7  | 审计日志排除改密接口                         | [init_app.py](app/core/init_app.py) `exclude_paths` | 🟠 强烈建议 |
| 8  | 异常处理器不回显内部细节                     | [exceptions.py](app/core/exceptions.py)               | 🟠 强烈建议 |
| 9  | 登录页不存密码到 localStorage                | [login/index.vue](web/src/views/login/index.vue)      | 🟠 强烈建议 |
| 10 | 数据库换 MySQL/PG，`db.sqlite3` 挂卷或外置 | `config.py`                                        | 🟠 强烈建议 |
| 11 | Nginx 补`X-Forwarded-For` 等代理头         | [web.conf](deploy/web.conf)                           | 🟡 建议     |
| 12 | 启用 HTTPS（certbot / 云证书）               | Nginx                                                | 🟡 建议     |
| 13 | `migrations/` 纳入版本控制                 | `.gitignore`                                       | 🟡 建议     |
| 14 | 日志落盘 + 轮转                              | [log.py](app/log/log.py) 取消注释 `logger.add(...)` | 🟡 建议     |
| 15 | Nginx 开启 gzip（前端已产出 .gz）            | `web.conf` 加 `gzip_static on;`                  | 🟡 建议     |
| 16 | 移除容器内`vim`/`net-tools` 等调试工具   | Dockerfile                                           | ⚪ 可选     |

---

## 九、项目开发计划

本章包含两部分：**9.1～9.2** 是「如何参与本项目」的执行计划（面向新成员上手与团队协作）；**9.3～9.5** 是基于代码审查得出的**技术债清单与改进路线图**（面向维护者）。

### 9.1 新成员上手路径（建议 3～5 天）

| 阶段                  | 时长   | 目标             | 具体动作                                                                                                                                                                                                                                                                                                    | 验收标准                                                                                           |
| --------------------- | ------ | ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| **D1 环境搭建** | 0.5 天 | 项目能跑起来     | 按[8.1](#81-本地开发) 启动前后端，用 `admin/123456` 登录，浏览全部 6 个系统管理页面                                                                                                                                                                                                                        | 前端 3100、后端 9999、`/docs` 均可访问；能完成一次用户的增删改查                                 |
| **D1 架构认知** | 0.5 天 | 建立全局地图     | 通读本手册第 1、3、4 章；对照[4.2 请求生命周期](#42-后端请求生命周期一次-get-apiv1userlist-的完整旅程) 在浏览器 Network 面板观察一次真实请求                                                                                                                                                                 | 能口述「一次点击『用户列表』，前后端各经过哪些文件」                                               |
| **D2 后端主干** | 1 天   | 读懂核心机制     | 按顺序精读：[core/ctx.py](app/core/ctx.py) → [core/crud.py](app/core/crud.py) → [core/dependency.py](app/core/dependency.py) → [models/base.py](app/models/base.py) → [models/admin.py](app/models/admin.py) → [api/v1/base/base.py](app/api/v1/base/base.py) → [controllers/api.py](app/controllers/api.py) | 能解释：为什么`base` 模块不挂 `DependPermission`？`refresh_api()` 靠什么判断哪些路由要纳管？ |
| **D2 后端进阶** | 0.5 天 | 读懂中间件       | 精读[core/middlewares.py](app/core/middlewares.py)，重点理解 `get_response_body` 为何要重建 `body_iterator`                                                                                                                                                                                              | 能在审计日志页面看到自己刚才的操作记录，并说清`module`/`summary` 从哪来                        |
| **D3 前端主干** | 1 天   | 读懂动态路由     | 精读：[router/routes/index.js](web/src/router/routes/index.js) → [store/modules/permission/index.js](web/src/store/modules/permission/index.js) → [router/index.js](web/src/router/index.js) → [router/guard/auth-guard.js](web/src/router/guard/auth-guard.js)                                              | 能画出「登录 → 拉菜单 → buildRoutes → addRoute → 渲染侧边栏」的流程图                          |
| **D3 前端进阶** | 0.5 天 | 读懂复用体系     | 精读：[utils/http/interceptors.js](web/src/utils/http/interceptors.js) → [composables/useCRUD.js](web/src/composables/useCRUD.js) → [components/table/CrudTable.vue](web/src/components/table/CrudTable.vue) → [directives/permission.js](web/src/directives/permission.js)                                  | 能说清为什么`v-permission` 在 `h()` 里要用 `withDirectives`                                  |
| **D4 实战演练** | 1 天   | 独立完成一个模块 | 按[7.1](#71-新增一个完整业务模块端到端) 完整实现「商品管理」九个步骤                                                                                                                                                                                                                                         | 页面能增删改查、权限受控、审计日志有记录、菜单可配置                                               |
| **D5 部署认知** | 0.5 天 | 理解生产形态     | 阅读[Dockerfile](Dockerfile)、[deploy/web.conf](deploy/web.conf)、[8.4 上线检查清单](#84-生产上线检查清单)；本地 `docker build` 一次                                                                                                                                                                         | 能说出容器内两个进程的职责与流量路径；能列出 3 个必改的生产配置                                    |

### 9.2 团队协作与迭代规范

#### 9.2.1 分支模型（建议）

```
main          ← 可发布状态，受保护，只接受 PR
  │
  ├── develop ← 集成分支（若团队 > 3 人）
  │     │
  │     ├── feature/goods-module      ← 新功能
  │     ├── fix/dept-closure-bug      ← 缺陷修复
  │     └── refactor/schema-cleanup   ← 重构
  │
  └── release/v1.0.0                  ← 发布准备（冻结功能，只修 bug）
```

**提交信息规范**（Conventional Commits）：

```
feat(goods): 新增商品管理模块
fix(dept): 修复换父级时闭包表未重建的缺陷
refactor(schemas): 移除未使用的 create_dict/update_dict
docs(手册): 补充审计日志脱敏说明
chore(deps): 升级 fastapi 至 0.115
perf(user): 用户列表改用 prefetch_related 消除 N+1
```

#### 9.2.2 PR 检查清单

提交 PR 前自查（可直接复制到 PR 描述）：

```markdown
### 变更类型
- [ ] 新功能  - [ ] 缺陷修复  - [ ] 重构  - [ ] 文档  - [ ] 配置/依赖

### 后端
- [ ] 新增接口所在模块已挂 `dependencies=[DependPermission]`（或明确说明为何不需要）
- [ ] 所有接口都写了 `summary="..."`，参数都写了 `description="..."`
- [ ] 新增/修改的 Model 已执行 `make migrate` 且迁移文件已提交
- [ ] 新增 Model 已在 `app/models/__init__.py` 中可被扫描到
- [ ] Schema 中没有混入非模型字段（或已用独立 Schema）
- [ ] `make check` 通过（black + isort + ruff）
- [ ] 涉及多表写入的操作已用 `@atomic()` 包裹

### 前端
- [ ] 新增接口已在 `src/api/index.js` 中集中声明
- [ ] 页面 `defineOptions({ name })` 与数据库菜单 `name` 完全一致
- [ ] 操作按钮已加 `v-permission`，权限串与后端 `(method, path)` 一致
- [ ] 复用了 `CommonPage/CrudTable/CrudModal/useCRUD`，未重复造轮子
- [ ] `pnpm lint` 通过；新增自动导入的全局变量已同步 `.eslint-global-variables.json`

### 通用
- [ ] 未提交密钥、密码、`.env`、`db.sqlite3`
- [ ] 已在本地完整走通「新建 → 刷新API → 角色授权 → 使用」链路
- [ ] 涉及敏感数据的接口已评估审计日志脱敏
```

#### 9.2.3 代码风格速查

**后端**：

```python
# ✅ 路由函数：只做协议适配
@router.get("/list", summary="查看XXX列表")
async def list_xxx(
    page: int = Query(1, description="页码"),
    page_size: int = Query(10, description="每页数量"),
    keyword: str = Query("", description="搜索关键词"),
):
    q = Q()
    if keyword:
        q &= Q(name__contains=keyword)
    total, objs = await xxx_controller.list(page=page, page_size=page_size, search=q, order=["-id"])
    data = [await obj.to_dict() for obj in objs]
    return SuccessExtra(data=data, total=total, page=page, page_size=page_size)

# ❌ 不要在路由层直接操作 ORM 关联、写事务、做复杂业务判断
```

- 行宽 120；import 用 isort 的 black profile
- Controller 单例命名：`xxx_controller = XxxController()`
- 时间统一走 `settings.DATETIME_FORMAT`，不要散落 `strftime` 格式串
- 日志用 `from app.log import logger`，不要用 `print` 或 `logging.getLogger(__name__)`
  （⚠️ 现状：`users.py`/`roles.py`/`menus.py` 顶部有 `logger = logging.getLogger(__name__)` 但从未使用，属于可清理的噪音）

**前端**：

- 无分号、单引号、行宽 100、LF
- 组件文件名 PascalCase（`CrudTable.vue`），页面文件统一 `index.vue`
- 优先 `<script setup>`；组合式 API 靠自动导入，不要手写 `import { ref } from 'vue'`
- 样式优先 UnoCSS 原子类，避免写 `<style>`；确需覆写第三方组件样式时才用非 scoped style（如 `SideMenu.vue`）
- 接口调用**只走 `api/index.js`**，不要在组件里直接 `request.get(...)`

#### 9.2.4 迭代节奏建议

| 周期     | 内容                                                                                           |
| -------- | ---------------------------------------------------------------------------------------------- |
| 每日     | 站会同步阻塞项；PR 当日 review                                                                 |
| 每两周   | 一个迭代（Sprint）：功能开发 + 联调 + 回归                                                     |
| 每迭代末 | 代码规范检查（`make check` + `pnpm lint`）、依赖安全扫描（`pip-audit` / `pnpm audit`） |
| 每季度   | 技术债清理专项（从[9.4](#94-技术债清单按优先级) 清单中挑选）、依赖版本升级评估                  |

### 9.3 质量保障计划（当前缺口）

> 🔴 **本项目目前没有任何自动化测试**。`Makefile` 中虽有 `test` 目标，但仓库中不存在 `tests/` 目录，也不存在 `.env` 文件，该目标执行会失败。这是最大的工程短板。

#### 9.3.1 测试体系搭建计划

**第一阶段：后端单元测试（优先级最高）**

```bash
uv add --dev pytest pytest-asyncio pytest-cov httpx factory-boy
```

目录结构建议：

```
tests/
├── conftest.py              # 测试夹具：内存 SQLite + TestClient + 测试用户
├── factories.py             # factory-boy 模型工厂
├── test_auth.py             # 登录、Token 校验、过期、篡改
├── test_permission.py       # ★ RBAC 判定：超管直通、无角色 403、API 未授权 403
├── test_crud.py             # CRUDBase 泛型基类各方法
├── test_user_api.py         # 用户模块端到端
├── test_dept_closure.py     # ★ 闭包表：验证 5.11 中的两个 bug
├── test_refresh_api.py      # ★ 反射同步：新增/删除路由后的表状态
└── test_middleware.py       # 审计日志：参数采集、响应体重建、大小熔断
```

`conftest.py` 关键夹具：

```python
import pytest
from httpx import ASGITransport, AsyncClient
from tortoise import Tortoise

TEST_CONFIG = {
    "connections": {"default": "sqlite://:memory:"},     # ★ 内存库，测试间完全隔离
    "apps": {"models": {"models": ["app.models", "aerich.models"], "default_connection": "default"}},
    "use_tz": False, "timezone": "Asia/Shanghai",
}

@pytest.fixture
async def client():
    await Tortoise.init(config=TEST_CONFIG)
    await Tortoise.generate_schemas()
    from app import app
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    await Tortoise.close_connections()

@pytest.fixture
async def auth_headers(client):
    await client.post("/api/v1/base/access_token",
                      json={"username": "admin", "password": "123456"})
    # ... 返回 {"token": "..."}
```

**必须覆盖的高风险用例**（对应本手册已识别的缺陷）：

| 用例                              | 断言                                              | 关联章节                                                  |
| --------------------------------- | ------------------------------------------------- | --------------------------------------------------------- |
| `token="dev"` 能访问受保护接口  | 生产构建下应失败（若保留后门则至少加 DEBUG 守卫） | [5.3.1](#531-authcontrolis_authed--jwt-校验)               |
| 过期 Token                        | 返回 401 +`msg="登录已过期"`                    | 5.3.1                                                     |
| 篡改签名的 Token                  | 返回 401 +`msg="无效的Token"`                   | 5.3.1                                                     |
| 无角色用户访问业务接口            | 403 +`"The user is not bound to a role"`        | [5.3.2](#532-permissioncontrolhas_permission--rbac-判定)   |
| 普通用户 POST 受控接口            | 403 + 含 method/path 的详情                       | 5.3.2                                                     |
| 带路径参数的接口权限判定          | **预期失败**——暴露精确匹配缺陷            | [5.6](#56-api-元数据自举controllersapipy)                  |
| 部门换父级后闭包表状态            | **预期失败**——暴露 5.11 的两个 bug        | [5.11](#511-部门闭包表deptclosure实现)                     |
| `AuditLog` 中是否记录了明文密码 | **预期失败**——暴露改密接口未脱敏          | [5.8.4](#584-httpauditlogmiddleware审计日志最复杂的中间件) |
| 流式响应经过审计中间件后内容完整  | 验证`body_iterator` 重建正确                    | 5.8.4                                                     |
| 大响应体（>1MB）不落库            | 返回`"Response too large to log"`               | 5.8.4                                                     |

**第二阶段：前端测试**

```bash
cd web
pnpm add -D vitest @vue/test-utils happy-dom @vitest/coverage-v8
```

优先覆盖**纯逻辑单元**（性价比最高，无需渲染）：

| 测试目标            | 文件                                  | 关键用例                                   |
| ------------------- | ------------------------------------- | ------------------------------------------ |
| `buildRoutes`     | `store/modules/permission/index.js` | 有子菜单/无子菜单/`is_hidden`/字段名转换 |
| `resolvePath`     | `layout/.../SideMenu.vue`           | 相对路径拼接、外链、根路径                 |
| `getMenuItem`     | 同上                                  | 单子路由提升、多子路由、深层递归           |
| `resolveResError` | `utils/http/helpers.js`             | 400/401/403/404/500/未知码、后端 msg 优先  |
| `reqResolve`      | `utils/http/interceptors.js`        | 有/无 token、`noNeedToken` 标记          |
| `Storage`         | `utils/storage/storage.js`          | 过期清理、脏数据容错、key 大写化           |
| `buildApiTree`    | `views/system/role/index.vue`       | 扁平转树、分组、`unique_id` 格式         |
| `hasPermission`   | `directives/permission.js`          | 超管直通、命中、未命中                     |
| `useCRUD`         | `composables/useCRUD.js`            | 三种 action 状态机、校验失败不发请求       |

`vitest.config.js`：

```js
import { defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '@': resolve(__dirname, 'src'), '~': resolve(__dirname) } },
  test: {
    environment: 'happy-dom',
    globals: true,                      // 匹配 unplugin-auto-import 的全局 API 风格
    setupFiles: ['./tests/setup.js'],   // 声明 ref/computed 等全局变量
    coverage: { provider: 'v8', reporter: ['text', 'html'], include: ['src/utils/**', 'src/composables/**', 'src/store/**'] },
  },
})
```

**第三阶段：E2E（可选，成本较高）**

```bash
pnpm add -D @playwright/test
```

覆盖 5 条核心链路：登录 → 菜单加载；新建用户 → 授权 → 用该账号登录验证权限；修改角色权限 → 按钮显隐变化；审计日志可查；退出登录 → 状态完全清理。

#### 9.3.2 CI 流水线建议

新建 `.github/workflows/ci.yml`：

```yaml
name: CI
on: [push, pull_request]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11', cache: 'pip' }
      - run: pip install -r requirements.txt
      - run: black ./ --check
      - run: isort ./ --profile black --check
      - run: ruff check ./app
      - run: pytest -vv --cov=app --cov-report=xml    # 待测试补齐后启用
      - uses: codecov/codecov-action@v4

  frontend:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: web } }
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
        with: { version: 9 }
      - uses: actions/setup-node@v4
        with: { node-version: '18', cache: 'pnpm', cache-dependency-path: web/pnpm-lock.yaml }
      - run: pnpm install --frozen-lockfile
      - run: pnpm lint
      - run: pnpm build
      - run: pnpm test -- --run                        # 待测试补齐后启用
```

### 9.4 技术债清单（按优先级）

以下问题均在第五章的对应位置有详细分析，此处汇总为可执行的工作项。

#### 🔴 P0 —— 安全类（上线前必须处理）

| #  | 问题                                                               | 位置                                                                                     | 修复方案                                                                                                                                                                                                                                                                                                                                                                                                                                               | 工作量 |
| -- | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------ |
| S1 | `token == "dev"` 万能后门                                        | [dependency.py](app/core/dependency.py) `AuthControl.is_authed`                         | 删除，或改为`if settings.DEBUG and token == "dev"`                                                                                                                                                                                                                                                                                                                                                                                                   | 5 min  |
| S2 | `SECRET_KEY` 硬编码且已公开                                      | [config.py](app/settings/config.py)                                                       | 改为`SECRET_KEY: str = os.getenv("SECRET_KEY", "")`，启动时校验非空                                                                                                                                                                                                                                                                                                                                                                                  | 30 min |
| S3 | 改密/重置密码接口未从审计日志排除，明文密码入库                    | [init_app.py](app/core/init_app.py) `exclude_paths`                                     | 追加`/api/v1/base/update_password`、`/api/v1/user/reset_password`；更彻底的方案是在 `get_request_args` 中做字段黑名单脱敏（`password`/`old_password`/`new_password`/`token`/`secret`）                                                                                                                                                                                                                                                 | 1 h    |
| S4 | 登录页把密码明文存 localStorage                                    | [login/index.vue](web/src/views/login/index.vue) `initLoginInfo`                        | 只记住`username`，删除密码持久化                                                                                                                                                                                                                                                                                                                                                                                                                     | 15 min |
| S5 | 异常处理器回显内部细节（query_params、DB 错误、Pydantic 内部结构） | [exceptions.py](app/core/exceptions.py)                                                   | `settings.DEBUG` 时回显详情，否则返回泛化消息 + `logger.exception()` 记录到服务端日志                                                                                                                                                                                                                                                                                                                                                              | 1 h    |
| S6 | `AuthControl.is_authed` 兜底分支把 `repr(e)` 返回客户端        | [dependency.py](app/core/dependency.py) `AuthControl.is_authed` 的 `except Exception` | 改为`logger.error(...)` + `detail="服务器内部错误"`                                                                                                                                                                                                                                                                                                                                                                                                | 10 min |
| S7 | `CORS_ORIGINS = ["*"]` 配合 `CORS_ALLOW_CREDENTIALS = True`    | [config.py](app/settings/config.py)                                                       | 生产环境收窄为具体域名列表。注：Starlette 会同时返回`Access-Control-Allow-Origin: *` 与 `Access-Control-Allow-Credentials: true`，按 Fetch 规范，**若前端开启 `withCredentials` 且请求不含 Cookie，浏览器会拒绝该响应**（Starlette 只对带 `cookie` 头的请求做显式 origin 回写）。当前 axios 未设 `withCredentials`，故功能正常，但这个组合是隐藏的定时炸弹——一旦有人为文件上传/下载加上 `withCredentials: true` 就会全线 CORS 失败 | 15 min |
| S8 | 登录失败区分「用户名不存在」/「密码错误」，可枚举用户              | [controllers/user.py](app/controllers/user.py) `authenticate`                           | 统一为「用户名或密码错误」；如需保留体验，加登录失败次数限流                                                                                                                                                                                                                                                                                                                                                                                           | 30 min |

**P0 合计约 4 小时**，建议在第一个迭代内完成。

#### 🟠 P1 —— 正确性缺陷（影响功能可用性）

| #   | 问题                                                                                            | 位置                                                                       | 修复方案                                                                                                                                                                  | 工作量    |
| --- | ----------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| B1  | 部门换父级时用**旧 parent_id** 重建闭包表，等于白删白建                                   | [controllers/dept.py](app/controllers/dept.py) `update_dept`              | 把`update_from_dict` 移到闭包重建**之前**                                                                                                                         | 30 min    |
| B2  | 部门换父级后**原子树丢失**，子部门闭包记录永久丢失                                        | 同上                                                                       | 实现标准闭包表移动算法：`DELETE FROM closure WHERE descendant IN (SELECT descendant FROM closure WHERE ancestor=:node) AND ancestor NOT IN (...)`，再对子树每个节点重建 | 0.5～1 天 |
| B3  | 带路径参数的接口权限判定必然 403（API 表存模板，比对用实际路径）                                | [dependency.py](app/core/dependency.py) `has_permission`                  | 改用`route.path_regex.match(path)`（与审计中间件 `get_request_log` 一致），或在比对前把实际路径反查为模板                                                             | 2 h       |
| B4  | 部门搜索时子部门命中但父部门未命中 → 返回空树                                                  | [controllers/dept.py](app/controllers/dept.py) `get_dept_tree`            | 搜索命中后向上补齐所有祖先节点，或改为「命中节点平铺列表」                                                                                                                | 2 h       |
| B5  | 路由`name` 用 `t()` 求值，语言切换后不重算 → `resetRouter` 可能删不干净、菜单标题错位    | [routes/index.js](web/src/router/routes/index.js)                           | `name` 改为固定英文常量（`'Workbench'`），标题只放 `meta.title` 并在渲染时 `t()`                                                                                  | 2 h       |
| B6  | `Menu.name` 无 unique 约束，重名会导致 vue-router 路由互相覆盖                                | [models/admin.py](app/models/admin.py)                                      | 加`unique=True`（需迁移），或在 `create_menu`/`update_menu` 中显式查重                                                                                              | 1 h       |
| B7  | `role_controller.update_roles` 中 `api_obj` 可能为 `None`，`role.apis.add(None)` 抛异常 | [controllers/role.py](app/controllers/role.py)                              | 加判空跳过，或先批量查出再`add(*objs)`                                                                                                                                  | 20 min    |
| B8  | `keepAliveRouteNames` 是 setup 时的非响应式快照，登录后新增菜单的 keepalive 失效              | [AppMain.vue](web/src/layout/components/AppMain.vue)                        | 改为`computed(() => router.getRoutes().filter(...))`                                                                                                                    | 20 min    |
| B9  | `auth-guard` 中 `return { path: 'login' }` 缺前导斜杠（相对路径解析）                       | [auth-guard.js](web/src/router/guard/auth-guard.js)                         | 改为`'/login'`                                                                                                                                                          | 5 min     |
| B10 | `list()` 未传 `order` 时分页顺序不确定，可能重复/漏记录                                     | [users.py](app/api/v1/users/users.py)、[roles.py](app/api/v1/roles/roles.py) | 显式传`order=["-id"]` 或 `["id"]`                                                                                                                                     | 20 min    |
| B11 | `update_dept_closure` 残留 `print(i.ancestor, i.descendant)` 调试语句                       | [controllers/dept.py](app/controllers/dept.py)                              | 删除或改`logger.debug`                                                                                                                                                  | 5 min     |
| B12 | `init_roles()` 以 `Role.exists()` 短路，后续新增的种子菜单不会被授权给已有角色              | [init_app.py](app/core/init_app.py)                                         | 改为按角色逐个补齐缺失菜单/API，或提供独立的「重置授权」命令                                                                                                              | 2 h       |

#### 🟡 P2 —— 性能与健壮性

| #   | 问题                                                                | 影响                                                 | 优化方案                                                                                              |
| --- | ------------------------------------------------------------------- | ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| P1  | 列表接口`to_dict(m2m=True)` 产生 N+1 查询                         | 用户列表 100 条 → 200+ 条 SQL                       | 改用`User.filter(q).prefetch_related("roles")`，再手动组装 dict                                     |
| P2  | `update_roles` / `role.update_roles` 循环内逐条 SELECT + INSERT | 授权 50 个 API → 100+ 条 SQL                        | `Role.filter(id__in=ids)` 一次查出，`add(*objs)` 批量插入                                         |
| P3  | `get_request_log` 遍历 `app.routes` 做正则匹配                  | 每个请求都全量扫描路由表（几十条尚可，上百条会明显） | 启动时预构建`{(method, path_regex): (tags, summary)}` 缓存字典                                      |
| P4  | `AuditLog.create` 同步写库阻塞响应返回                            | 每请求增加一次 INSERT 延迟（SQLite 上尤其明显）      | 改用`await BgTasks.add_task(AuditLog.create, **data)`；或引入异步批量写入缓冲                       |
| P5  | 审计中间件对流式响应无`content-length` 时仍全量读入内存           | 大文件下载可能 OOM                                   | 增加「按 Content-Type 排除」（`application/octet-stream`、`text/event-stream`）+ 累积字节数硬上限 |
| P6  | `refresh_api()` 内对每个路由 `await Api.filter(...).first()`    | 100 个接口 → 100 条 SELECT                          | 先`Api.all()` 载入内存建 dict，再比对差异，最后 `bulk_create` / `bulk_update`                   |
| P7  | `list(set(menus))` 去重后顺序丢失，依赖前端排序                   | 前端若不排序则菜单乱序                               | 后端去重后按`order` 排序再返回                                                                      |
| P8  | SQLite 在多 worker / 高并发下写锁竞争                               | 生产环境请求排队、`database is locked`             | 切换 MySQL/PostgreSQL                                                                                 |
| P9  | 无接口限流                                                          | 登录接口可被暴力破解                                 | 引入`slowapi` 或 Nginx `limit_req`，对 `/base/access_token` 单独限流                            |
| P10 | JWT 无刷新机制，7 天后强制重登                                      | 用户体验                                             | 实现 refresh token（[token.js](web/src/utils/auth/token.js) 已留注释骨架），或滑动过期                 |

#### ⚪ P3 —— 代码质量与可维护性

| #   | 问题                                                                                                                                                          | 处理                                                                            |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Q1  | `create_dict()` / `update_dict()` / `EnumBase` / `UUIDModel` / `get_dept_info()` 均为**未使用的死代码**                                       | 启用或删除                                                                      |
| Q2  | `users.py`/`roles.py`/`menus.py` 中 `logger = logging.getLogger(__name__)` 声明后从未使用，且与项目的 loguru 体系不一致                               | 删除，需要时改`from app.log import logger`                                    |
| Q3  | `Fail` 与 `raise HTTPException` 两种失败返回风格混用                                                                                                      | 统一为一种（推荐`HTTPException`，可被全局处理器统一格式化，且能在依赖中短路） |
| Q4  | 部分文件存在中文注释乱码（GBK/UTF-8 混用导致，如`helpers.js`、`naiveTools.js`、`common.js`、`constant.js`、`unplugin.js`、`workbench/index.vue`） | 统一转为 UTF-8；在`.editorconfig` 中声明 `charset = utf-8`                  |
| Q5  | `dept/index.vue` 中 `useCRUD({ name: 'API' })` —— 部门页的 name 写成了 'API'，导致模态框标题显示「新增API」                                             | 改为`'部门'`                                                                  |
| Q6  | 菜单树`list_menu` 的 `page/page_size` 参数被接收但未生效                                                                                                  | 移除参数，或在文档中明确「树形接口不分页」                                      |
| Q7  | `LOGS_ROOT` 指向 `app/logs` 但从未被使用（日志只输出 stdout）                                                                                             | 启用文件日志或删除该配置项                                                      |
| Q8  | `views/system/**` 六个业务页面**完全未接入 i18n**（约占全部文案 70%）                                                                                 | 专项提取，或明确「业务页面不做多语言」的产品决策                                |
| Q9  | `migrations/` 被 `.gitignore` 排除，团队成员迁移文件不共享                                                                                                | 生产化时从`.gitignore` 移除并提交                                             |
| Q10 | `Makefile` 依赖 Unix 命令，Windows 原生不可用                                                                                                               | 补充`scripts/*.ps1` 或在 README 中说明用 WSL                                  |
| Q11 | `make test` 引用不存在的 `.env`，目标不可用                                                                                                               | 修正或移除                                                                      |
| Q12 | `api/refresh` 的删除接口（`DELETE /api/delete`）删掉的记录会在下次 refresh 时重新出现                                                                     | 要么移除该接口，要么加「手动排除」标记字段                                      |
| Q13 | Swagger 无法一键授权（用自定义`token` 头而非标准 `Authorization`）                                                                                        | 改用`APIKeyHeader(name="token")` 声明安全方案，Swagger 即可识别               |

### 9.5 功能演进路线图

#### v0.2（近期，1～2 个迭代）—— 加固与补齐

- [ ] 完成 [9.4](#94-技术债清单按优先级) 中全部 P0 安全项
- [ ] 修复 P1 中的 B1/B2/B3/B7/B9/B11（部门闭包表 + 路径参数权限 + 判空）
- [ ] 审计日志字段级脱敏 + 敏感接口排除
- [ ] `init_apis()` 改为每次启动无条件同步（代码即真相）
- [ ] 后端 pytest 基础框架 + 认证/授权核心用例
- [ ] 前端 vitest + `buildRoutes`/`resolvePath`/拦截器单测
- [ ] GitHub Actions CI

#### v0.3（中期，2～4 个迭代）—— 功能扩展

**权限体系增强**

- [ ] **数据权限**（当前只有功能权限）：按部门/本人/自定义范围过滤数据，可在 `Role` 上加 `data_scope` 字段，controller 层根据 `CTX_USER_ID` 注入过滤条件
- [ ] **字段级权限**：敏感字段（手机号、邮箱）按角色脱敏显示
- [ ] **多级菜单支持**：`base.py` 的 `usermenu` 改为递归构建（参考 `menus.py` 的 `get_menu_with_children`）
- [ ] **前端路由级权限守卫**：当前只校验 token 存在性，可增加「访问未授权路由 → 跳 403」

**认证体系增强**

- [ ] Refresh Token 双 Token 机制（[token.js](web/src/utils/auth/token.js) 已留骨架）
- [ ] Token 黑名单 / 强制下线（需引入 Redis）
- [ ] 验证码（图形/滑块），防登录暴力破解
- [ ] 第三方登录（OAuth2：GitHub / 企业微信 / 钉钉）
- [ ] 多因素认证（TOTP）

**可观测性**

- [ ] 登录日志独立表（当前只有操作日志）：IP、地理位置、浏览器 UA、登录结果
- [ ] 在线用户列表 + 强制踢出
- [ ] 服务监控面板（CPU/内存/QPS/慢查询），可接 Prometheus + Grafana
- [ ] 审计日志异步化 + 归档策略（按月分表或转冷存储）

**开发体验**

- [ ] **代码生成器**：给定数据库表 → 自动生成 Model/Schema/Controller/路由/前端页面（本项目分层极其规整，是代码生成的理想场景，可大幅提效）
- [ ] 导入/导出 Excel（用户、日志）
- [ ] 文件上传模块（当前 `AuditLog` 已处理 `UploadFile`，但无实际上传接口）
- [ ] 定时任务调度（APScheduler / Celery Beat）
- [ ] WebSocket 实时通知

**业务能力**

- [ ] 字典管理（系统参数、枚举值配置化）
- [ ] 通知公告
- [ ] 个人中心完善（头像上传、资料编辑）
- [ ] 工作台数据可视化（ECharts 接入真实统计）

#### v1.0（长期）—— 生产就绪

- [ ] MySQL/PostgreSQL 作为默认数据库，提供 docker-compose 一键编排（app + db + redis + nginx）
- [ ] Redis 缓存层：权限数据、菜单树、字典（当前每请求都查库，`has_permission` 要查 roles + apis 两轮）
- [ ] 多租户支持
- [ ] 完整测试覆盖率（后端 > 70%，前端核心逻辑 > 80%）
- [ ] 性能压测报告与容量规划（Locust / k6）
- [ ] 安全渗透测试
- [ ] 完整的运维文档（备份恢复、扩容、故障排查手册）
- [ ] TypeScript 迁移（前端当前是纯 JS，大型项目建议渐进式迁移）

#### 技术选型演进备选

| 场景                | 当前                          | 可考虑                                   |
| ------------------- | ----------------------------- | ---------------------------------------- |
| 需要缓存/分布式会话 | 无                            | Redis（`redis.asyncio`）               |
| 需要复杂异步任务    | `BackgroundTasks`           | Celery / ARQ / Dramatiq                  |
| 需要搜索            | SQL LIKE                      | Elasticsearch / Meilisearch              |
| 需要实时推送        | 无                            | WebSocket（FastAPI 原生支持）/ SSE       |
| 对象存储            | 无                            | MinIO / 阿里云 OSS / 腾讯云 COS          |
| 需要更强的类型安全  | Python 类型注解（未强制检查） | 引入`mypy --strict` 或 `pyright`     |
| 前端大型化          | JS + jsconfig                 | TypeScript +`<script setup lang="ts">` |

### 9.6 里程碑与验收标准

| 里程碑                 | 交付物                                  | 验收标准                                                                     |
| ---------------------- | --------------------------------------- | ---------------------------------------------------------------------------- |
| **M1：安全加固** | P0 全部修复 + 安全自查报告              | 用 OWASP Top 10 逐项自查通过；`dev` 后门失效；审计日志中搜不到任何明文密码 |
| **M2：缺陷收敛** | P1 全部修复 + 回归测试                  | 部门换父级后闭包表数据正确（单测覆盖）；带路径参数的接口权限判定通过         |
| **M3：测试基线** | CI 流水线 + 后端核心单测 + 前端逻辑单测 | CI 绿灯；权限/认证模块覆盖率 > 80%；PR 必须通过 CI 才能合并                  |
| **M4：性能优化** | P2 中 P1/P2/P3/P4/P6 完成 + 压测报告    | 用户列表 1000 条数据下 P95 < 200ms；SQL 查询数与记录数解耦（无 N+1）         |
| **M5：功能扩展** | v0.3 路线图选定项                       | 每项功能有对应的文档、测试与演示                                             |
| **M6：生产就绪** | v1.0 清单 + docker-compose + 运维文档   | 全新环境`docker compose up` 一条命令启动；有备份恢复演练记录               |

---

## 十、附录：常见问题与排错

### 10.1 启动类问题

| 症状                                               | 原因                                                             | 解决                                                                                           |
| -------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `SyntaxError: ... StrEnum`                       | Python 版本 < 3.11                                               | 升级到 3.11+；`python --version` 确认                                                        |
| `SettingNotFound: Can not import settings`       | `app/settings/config.py` 被误删或 `pydantic-settings` 未安装 | `pip install pydantic-settings`                                                              |
| `ModuleNotFoundError: No module named 'app'`     | 未在项目根目录启动                                               | `cd` 到根目录再 `python run.py`；不要用 `python app/run.py`                              |
| 启动卡在`init_db` / 报 `AttributeError`        | `db.sqlite3` 存在但无 aerich 历史表（如拷贝了别人的库文件）    | `make clean-db` 或删除 `db.sqlite3*` 与 `migrations/` 后重启                             |
| `OperationalError: unable to open database file` | 无写权限或路径不存在                                             | 检查项目根目录写权限；`BASE_DIR` 计算是否正确                                                |
| 端口 9999 被占用                                   | 上一次进程未退出                                                 | Windows:`netstat -ano \| findstr 9999` → `Stop-Process -Id <PID>`；Linux: `lsof -i:9999` |
| 前端 3100 端口冲突                                 | `.env` 中 `VITE_PORT`                                        | 改`.env` 的 `VITE_PORT`                                                                    |
| `aerich` 命令找不到                              | 未安装或未激活虚拟环境                                           | `pip install aerich`；确认 `which aerich` 指向 venv                                        |

### 10.2 登录与权限类问题

| 症状                                                        | 排查路径                                                                           | 解决                                                                                                                                                                 |
| ----------------------------------------------------------- | ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 登录报「无效的用户名」                                      | 数据库`user` 表是否为空                                                          | 删库重启让`init_superuser()` 重建；或检查是否改过 admin 用户名                                                                                                     |
| 登录报「密码错误」但密码确实是 123456                       | `password` 字段是否为 Argon2 哈希（以 `$argon2` 开头）                         | 若被手动改成明文，需删掉该用户重启，或用`get_password_hash("123456")` 生成正确哈希更新                                                                             |
| 登录后白屏 / 一直转圈                                       | 浏览器 Console 看是否`addDynamicRoutes` 抛错                                     | 通常是`/base/usermenu` 或 `/base/userinfo` 失败；检查 Network 面板响应                                                                                           |
| 菜单不显示                                                  | ① 角色是否被授权该菜单 ②`Menu.is_hidden` 是否为 true ③ `Menu.name` 是否为空 | 超管能看到全部菜单；用 admin 登录对比即可定位是权限问题还是数据问题                                                                                                  |
| 点菜单页面空白，Console 无报错                              | `Menu.component` 路径与实际文件不匹配                                            | 检查`vueModules` 的键格式：必须是 `/src/views` + component + `/index.vue`。例如 component 应为 `/system/user` 而非 `system/user` 或 `/system/user/index` |
| 非超管访问任何业务接口都 403                                | ① 用户是否绑定角色 ② 角色是否授权该 API ③**是否点过「刷新API」**          | 依次检查：用户管理看角色列 → 角色管理看 API 权限 → API管理看列表中是否有该接口                                                                                     |
| 新增接口后角色授权页看不到                                  | `refresh_api` 未执行，或接口未挂依赖                                             | 点「刷新」按钮；确认`include_router(..., dependencies=[DependPermission])` 或接口装饰器有 `dependencies=[DependAuth]`                                            |
| 403 提示`Permission denied method:GET path:/api/v1/xxx/1` | 路径参数与 API 表存的模板不匹配（已知缺陷 B3）                                     | 临时方案：改用 Query 传参；根治方案见[9.4 B3](#94-技术债清单按优先级)                                                                                                 |
| 按钮全部消失                                                | `accessApis` 为空                                                                | Console 执行查看 Network 中`/base/userapi` 的响应；确认角色已授权                                                                                                  |
| 按钮该隐藏却仍显示                                          | 权限串写错                                                                         | 必须严格是`<method小写>/<完整路径>`，如 `post/api/v1/user/update`，注意没有前导斜杠、method 小写                                                                 |
| 改了角色权限但用户界面没变化                                | `accessApis` 在登录时一次性拉取                                                  | 目标用户需**重新登录**（或刷新页面触发 `addDynamicRoutes`）                                                                                                  |
| Token 过期后卡在原页面                                      | 拦截器 401 处理                                                                    | 正常会自动`logout()` 跳登录页；若卡住检查 Console 是否有 `resReject error`                                                                                       |

### 10.3 开发调试技巧

**后端**

```bash
# 1. 用 dev 后门跳过 JWT（仅开发环境！）
curl -H "token: dev" http://localhost:9999/api/v1/user/list

# 2. 查看 SQL（Tortoise 日志）
# 在 config.py 的 TORTOISE_ORM 中加 "use_tz": False 同级配置，或：
export TORTOISE_LOGGING_LEVEL=DEBUG     # 需 tortoise 支持；否则用 logger 手动打印 query.sql()

# 3. 打印查询的 SQL 而不执行
qs = User.filter(username="admin")
print(qs.sql())        # → ('SELECT ... WHERE username = ?', ['admin'])

# 4. 直接操作 SQLite
sqlite3 db.sqlite3
.tables
SELECT id, username, is_superuser FROM user;
SELECT method, path, tags FROM api ORDER BY tags;
SELECT * FROM role_menus;             # M2M 中间表命名规则：<模型>_<字段>

# 5. 用 Swagger 调试
# http://localhost:9999/docs → 展开接口 → 在 Parameters 的 token 框填 dev
```

**前端**

```js
// 浏览器 Console 中查看动态路由与权限（需 Vue Devtools 或手动挂载）
// 在 main.js 临时加：window.__router = router; window.__pinia = pinia

// 查看 glob 映射表（排查 component 路径问题最有效）
// 在 permission/index.js 的 buildRoutes 中临时加：
console.log('vueModules keys:', Object.keys(vueModules))
// → ['/src/views/system/user/index.vue', '/src/views/workbench/index.vue', ...]

// 查看当前生效的权限串
// Console: 应用 → localStorage → ACCESS_TOKEN；或断点看 permissionStore.accessApis
```

**推荐浏览器扩展**：Vue.js devtools（查看组件树、Pinia state、路由）、Redux 无关但可用 Network 面板的「Preserve log」保留跳转前的请求。

**IDE 配置**：项目已含 [.vscode/settings.json](.vscode/settings.json)（指定 conda 作为 Python 环境管理器）。建议额外安装：Python、Pylance、Ruff、Volar（Vue - Official）、UnoCSS、ESLint、Prettier。

### 10.4 数据库表清单速查

| 表名                                            | 模型                | 说明         | 关键关系                                                          |
| ----------------------------------------------- | ------------------- | ------------ | ----------------------------------------------------------------- |
| `user`                                        | User                | 用户         | M2M →`role`（中间表 `user_roles`）；`dept_id` 弱关联       |
| `role`                                        | Role                | 角色         | M2M →`menu`（`role_menus`）、M2M → `api`（`role_apis`） |
| `menu`                                        | Menu                | 菜单         | `parent_id` 自关联（非外键）                                    |
| `api`                                         | Api                 | 接口元数据   | 由`refresh_api()` 反射维护                                      |
| `dept`                                        | Dept                | 部门         | `parent_id` 自关联 + `is_deleted` 软删除                      |
| `deptclosure`                                 | DeptClosure         | 部门闭包表   | `(ancestor, descendant, level)`                                 |
| `auditlog`                                    | AuditLog            | 审计日志     | 独立表，中间件写入                                                |
| `aerich`                                      | —（Aerich 内置）   | 迁移版本历史 | 记录已应用的迁移文件                                              |
| `user_roles` / `role_menus` / `role_apis` | —（Tortoise 自动） | M2M 中间表   | 命名规则`<左模型>_<字段名>`                                     |

> 📌 所有业务表都含 `id`(BigInt PK)、`created_at`、`updated_at` 三个基础字段（来自 `BaseModel` + `TimestampMixin`）。

### 10.5 环境变量清单

| 变量                                | 默认值                | 作用                            | 生产必改             |
| ----------------------------------- | --------------------- | ------------------------------- | -------------------- |
| `SECRET_KEY`                      | 仓库中的公开值        | JWT 签名密钥                    | 🔴 是                |
| `DEBUG`                           | `True`              | 日志级别（DEBUG/INFO）          | 🔴 是（设`False`） |
| `VERSION`                         | `0.1.0`             | OpenAPI 文档版本                | —                   |
| `APP_TITLE`                       | `Vue FastAPI Admin` | Swagger 标题                    | —                   |
| `APP_DESCRIPTION`                 | `Description`       | Swagger 描述                    | 建议改               |
| `CORS_ORIGINS`                    | `["*"]`             | 允许的跨域来源（JSON 数组格式） | 🟠 是                |
| `CORS_ALLOW_CREDENTIALS`          | `True`              | 是否允许携带凭证                | —                   |
| `JWT_ALGORITHM`                   | `HS256`             | JWT 算法                        | —                   |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | `10080`（7天）      | Token 有效期                    | 建议缩短             |
| `DATETIME_FORMAT`                 | `%Y-%m-%d %H:%M:%S` | 时间序列化格式                  | —                   |

前端环境变量（`web/.env*`，必须以 `VITE_` 开头才能被客户端代码读取）：

| 变量                   | 文件                                       | 值                    | 作用                                                      |
| ---------------------- | ------------------------------------------ | --------------------- | --------------------------------------------------------- |
| `VITE_TITLE`         | `.env`                                   | `Vue FastAPI Admin` | 页面标题后缀 +`index.html` 的 `<title>`               |
| `VITE_PORT`          | `.env`                                   | `3100`              | 开发服务器端口                                            |
| `VITE_PUBLIC_PATH`   | `.env.development` / `.env.production` | `/`                 | 资源公共路径（子目录部署需改）                            |
| `VITE_USE_PROXY`     | `.env.development`                       | `true`              | 是否启用开发代理                                          |
| `VITE_BASE_API`      | 两者                                       | `/api/v1`           | axios baseURL                                             |
| `VITE_USE_COMPRESS`  | `.env.production`                        | `true`              | 是否生成 .gz                                              |
| `VITE_COMPRESS_TYPE` | `.env.production`                        | `gzip`              | 压缩算法                                                  |
| `VITE_USE_HASH`      | 未设置                                     | —                    | 设为`'true'` 则用 hash 路由（`createWebHashHistory`） |

### 10.6 参考资料

**后端**

- FastAPI 官方文档：https://fastapi.tiangolo.com/（重点：Tutorial - Dependencies、Advanced - Middleware）
- Starlette 文档：https://www.starlette.io/（中间件与 ASGI 底层）
- Tortoise ORM：https://tortoise.github.io/（重点：Query、Relations、Transactions）
- Aerich：https://github.com/tortoise/aerich
- Pydantic v2：https://docs.pydantic.dev/latest/（**注意 v1 → v2 迁移差异**：`.dict()` → `.model_dump()`、`Config` 类 → `model_config`）
- PyJWT：https://pyjwt.readthedocs.io/
- Passlib / Argon2：https://passlib.readthedocs.io/
- Loguru：https://loguru.readthedocs.io/
- uv：https://docs.astral.sh/uv/

**前端**

- Vue3：https://cn.vuejs.org/（重点：Composition API、`<script setup>`、渲染函数与 JSX、自定义指令）
- Vite：https://cn.vitejs.dev/（重点：`import.meta.glob`、环境变量、代理）
- Naive UI：https://www.naiveui.com/（重点：DataTable 的 `render`、Tree、Provider 体系、主题定制）
- Vue Router 4：https://router.vuejs.org/zh/（重点：动态路由 `addRoute`、导航守卫）
- Pinia：https://pinia.vuejs.org/zh/
- UnoCSS：https://unocss.dev/（重点：Attributify Mode、Shortcuts、Theme）
- VueUse：https://vueuse.org/
- Iconify：https://icones.js.org/（图标名检索）
- unplugin 系列：[auto-import](https://github.com/unplugin/unplugin-auto-import)、[vue-components](https://github.com/unplugin/unplugin-vue-components)、[icons](https://github.com/unplugin/unplugin-icons)

**设计模式与算法**

- 闭包表（Closure Table）：Joe Celko《SQL for Smarties》树形结构章节
- RBAC：NIST RBAC 标准模型
- 泛型 Repository/CRUD 模式：FastAPI 官方 [Full Stack Template](https://github.com/tiangolo/full-stack-fastapi-template) 的 `CRUDBase` 设计

**同类项目对比参考**

- [vue-element-admin](https://github.com/PanJiaChen/vue-element-admin)（Vue2 + Element，前端动态路由的经典实现）
- [vue-vben-admin](https://github.com/vbenjs/vue-vben-admin)（Vue3 + Ant Design Vue + TS）
- [django-vue-admin](https://github.com/liqianglog/django-vue-admin)（Django 版同类方案）
- [fastapi-best-practices](https://github.com/zhanymkanov/fastapi-best-practices)（FastAPI 生产实践）

---

## 文档维护说明

| 项           | 说明                                                                                                                                                        |
| ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 本文档位置   | `开发手册.md`（项目根目录）                                                                                                                               |
| 覆盖代码版本 | `pyproject.toml` version 0.1.0                                                                                                                            |
| 编写依据     | 全量源码通读（后端 47 个 Python 文件 + 前端约 110 个源文件）                                                                                                |
| 更新时机     | ① 架构调整（新增分层、更换核心依赖）② 契约变更（响应结构、权限串格式、菜单 component 约定）③ 修复[9.4](#94-技术债清单按优先级) 中的缺陷后同步移除对应条目 |
| 维护责任     | 变更者在同一 PR 中更新本文档，reviewer 检查                                                                                                                 |

**本手册中标注了 ⚠️（注意）与 🔴（高风险）的位置，都是代码审查中实际发现的问题或易错点，二次开发时请优先阅读。**
