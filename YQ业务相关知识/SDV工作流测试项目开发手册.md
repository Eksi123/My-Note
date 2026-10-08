
## 目录

1. [项目定位与设计哲学](#1-项目定位与设计哲学)
2. [技术要求](#2-技术要求)
3. [项目架构](#3-项目架构)
4. [核心运行逻辑](#4-核心运行逻辑)
5. [项目细节](#5-项目细节)
6. [测试用例生成流程（8 步法）](#6-测试用例生成流程8-步法)
7. [调试体系](#7-调试体系)
8. [开发计划与演进方向](#8-开发计划与演进方向)
9. [附录：速查表](#9-附录速查表)

---

## 1. 项目定位与设计哲学

### 1.1 一句话定位

一个**数据驱动**的车机工作流自动化测试框架：测试逻辑写在 JSON 场景数据里，由统一的 Python 引擎加载、执行（经 ADB 打到真实车机）、断言、出报告；语音 NLU 解析回归则走云端 WebSocket，完全不依赖设备。

### 1.2 被测对象

```
云端 NLU 语音大模型 ──解析──▶ 车机 CCenter（faw.car.ccenter）
                                 ├── Lua 工作流脚本（执行单元，云端下发）
                                 ├── pluginInvoker（Lua → Java 桥接）
                                 └── Java 算子插件（车控/媒体/导航…）
```

- **工作流维度测试**：通过车机端 instrumentation APK 直接触发 Lua 脚本执行，收集 logcat 中的 callChain，与场景 JSON 中的预期（分支路径、插件调用、SDS 结果码、设备状态）比对。
- **NLU 维度回归**：把语音 query 发到云端 NLU 服务（WebSocket），比对解析结果字段（domain/intention/type/semantic/sdvWorkFlowId），验证"说的话能正确路由到目标工作流且入参正确"。

### 1.3 核心设计原则

| 原则 | 体现 |
|------|------|
| **数据与引擎分离** | 测试同学只写 JSON（`tests/scenarios/`），不写 Python；引擎（`tests/executor/`）统一解释执行 |
| **执行路径单一来源** | CLI（run_workflow / run_batch）与 Web（app.py）都调用同一个 `WorkflowTestExecutor.run_scenario()`，避免双份编排逻辑漂移 |
| **"选什么"与"怎么跑"分离** | `scenarios/selector.py` 纯计算生成 `SelectionPlan`（可 `--dry-run` 无设备预览），`cli/batch.py` 消费计划串行执行 |
| **设计文档 → 数据 → 执行闭环** | `test-design.md` 定义场景 → 场景 JSON 的 `design_goal` 字段与文档对应 → 引擎执行 → 报告反馈迭代 |
| **失败不污染** | `restore` 无论成败都执行；批量执行单工作流异常隔离；防暴拦截自动重试 |
| **渐进兼容** | 引擎内置旧格式归一化（字符串 precondition、expect/auto_verify、restore_commands），存量数据零迁移可运行；`tools/migrate_legacy_scenarios.py` 提供一次性无损迁移 |
| **警告与错误分级** | 结构性断言（branch_path/plugin_calls）为 warning（脚本重构可容忍），结果性断言（sds_code/state）为 error（决定 passed） |

### 1.4 项目规模（截至撰写时）

- `tests/scenarios/`：**234 个工作流目录、706 个场景 JSON 文件**（约 3500+ 场景）
- `knowledge/workflow/`：**378 个工作流知识目录**（Lua 脚本 + 三份分析文档）
- `tests/suites/`：4 个批量套件预设；`tests/reports/`：173 个工作流的历史报告

---

## 2. 技术要求

### 2.1 运行环境

| 项       | 要求                                                           | 说明                                                 |
| ------- | ------------------------------------------------------------ | -------------------------------------------------- |
| 操作系统    | Windows（开发主环境）/ Linux 均可                                     | 代码用 `pathlib`，无平台硬编码；注意默认终端可能是 cmd 或 PowerShell    |
| Python  | **3.10+**                                                    | 代码使用 `X \| Y` 联合类型标注（如 `dict \| None`）             |
| ADB     | 已加入 PATH                                                     | 工作流维度执行的唯一通道；NLU 回归不需要                             |
| 车机设备    | USB/Wi-Fi 连接，已 root（框架自动 `adb root`）                         | 支持多设备（`adb_helper.set_device`）                     |
| 车机端 APK | `faw.car.ccenter.test`（源码包在 `tools/CCenterTest-release.apk`） | 提供 `AdbCommandInstrumentation`，是 PC 与 CCenter 通信的桥 |
| 网络      | 可访问 NLU 云端网关（wss）                                            | 仅 NLU 回归需要                                         |

### 2.2 Python 依赖

无统一 requirements.txt（历史原因），实际依赖清单：

| 包 | 用途 | 必需性 |
|----|------|--------|
| 标准库 | json/re/subprocess/threading/argparse/dataclasses/fnmatch/hashlib/base64/shlex | — |
| `jinja2` | `tests/cli/exporter.py` 渲染 HTML 报告 | 生成 HTML 报告时必需 |
| `flask>=3.0` | `web/app.py` + `web/batch_api.py`（见 `web/requirements.txt`） | 仅 Web 页面需要 |
| `websocket-client` | `tools/nlu_query.py` 连接 NLU 云端 | 仅 NLU 相关需要 |
| `python-dotenv` | nlu_query.py 读取 `.env`（可选，未装则静默跳过） | 可选 |

### 2.3 环境变量与配置

| 变量 | 用途 |
|------|------|
| `VOICE_WS_KEY` | NLU WebSocket 签名密钥（nlu_query.py 强制要求；可放项目根 `.env`） |
| `NLU_ENV` | NLU 环境选择，默认 `uat`；可选 uat/dev/sit/pri/pro |

| 配置文件 | 用途 |
|----------|------|
| `config/mcporter.json` | 钉钉 AI 表格 MCP server 地址（已有用例拉取，配合 `.agents/skills/dingtalk-ai-table`） |
| `tests/suites/*.json` | 批量执行套件预设（smoke/accontrol/full-regression/nlu-regression） |
| `web/static/glossary.json` | Web 页面术语表 |

### 2.4 车机端约定

- CCenter 脚本/jar 目录按 4 个候选路径顺序探测并按设备缓存（`adb_helper.CCENTER_JAR_DIRS`），兼容新旧车型：
  - `/data/user_de/0/faw.car.ccenter/files/app_jars/`（新）
  - `/data/user/0/faw.car.ccenter/app_jars/`（旧）等
- instrumentation 组件：`faw.car.ccenter.test/faw.car.ccenter.test.AdbCommandInstrumentation`
- logcat 采集限定 7 个 CCenter 相关 tag（`CCENTER_LOGCAT_TAGS`）

---

## 3. 项目架构

### 3.1 分层总览

```mermaid
graph TD
    subgraph 入口层
        A1[tests/run_workflow.py<br/>单工作流 CLI]
        A2[tests/run_batch.py<br/>批量 CLI]
        A3[tests/run_nlu_regression.py<br/>NLU 回归 CLI]
        A4[web/app.py + web/batch_api.py<br/>Flask Web 页面]
    end

    subgraph 工具层 tests/cli
        B1[batch.py 批量执行器]
        B2[commands.py prepare/restore 命令执行]
        B3[probe.py 版本预检]
        B4[session.py 会话目录/报告数据]
        B5[exporter.py Jinja2 报告导出]
        B6[report.py 终端打印/跨维度汇总]
        B7[nlu_dim.py NLU 维度执行]
        B8[interaction.py 人工确认回调]
        B9[display.py 终端格式化输出]
    end

    subgraph 执行层 tests/executor
        C1[engine.py<br/>WorkflowTestExecutor 核心编排]
        C2[adb_helper.py<br/>ADB/instrumentation 封装]
        C3[log_parser.py<br/>callChain/分支/SDS 解析]
        C4[methods.py<br/>check 方法注册表]
    end

    subgraph 数据层 tests/scenarios
        D1[loader.py 加载/defaults合并/维度]
        D2[selector.py 批量选择器]
        D3[validator.py 数据校验]
        D4["&lt;workflow-id&gt;/_index.json + 维度 JSON"]
    end

    subgraph 外围
        E1[tools/nlu_query.py<br/>NLU 云端查询]
        E2[knowledge/ 知识库<br/>Lua脚本+分析文档+指南]
        E3[tests/suites/ 套件预设]
        E4[.agents/skills/<br/>sdv-cli 等 Agent 技能]
    end

    A1 --> B1 & B3 & B4 & B6 & B7 & B8 & C1
    A2 --> B1
    A3 --> E1
    A4 --> C1 & B7 & D1
    A4 -.subprocess.-> A2
    B1 --> D2 & C1 & B7
    C1 --> B2 & C2 & C3 & C4
    B2 --> C2
    C2 -.am instrument / logcat.-> F[车机 CCenter]
    E1 -.WebSocket.-> G[NLU 云端]
    D1 --> D4
```

### 3.2 模块职责表

| 模块 | 文件 | 职责 | 关键接口 |
|------|------|------|---------|
| **单工作流入口** | `tests/run_workflow.py` | 参数解析（手写）、维度展开、设备检查、版本预检、逐维度执行、报告导出；`--all-workflows` 委托 cli/batch | `main()` |
| **批量入口** | `tests/run_batch.py` | argparse 定义全部筛选参数，调 selector 出计划、cli/batch 执行；退出码 0/1/2 可做 CI 门禁 | `main()` |
| **NLU 回归入口** | `tests/run_nlu_regression.py` | 不依赖 ADB；字段级比对（精确/列表任一/`*`存在性） | `compare_field()` |
| **执行引擎** | `tests/executor/engine.py` | 场景生命周期编排、断言分级、旧格式兼容、事件回调 | `WorkflowTestExecutor.run_scenario(sc, mode, confirm_fn, event_fn)`、`run_scenarios()` |
| **ADB 封装** | `tests/executor/adb_helper.py` | 多设备管理、jar 目录探测、`operator_call`/`exec_script`、日志采集、系统状态查询 | `operator_call()`、`exec_and_collect()`、`set_device()` |
| **日志解析** | `tests/executor/log_parser.py` | 从原始输出提取 callChain、分支路径、插件调用序列、Lua 异常、SDS 响应 | `parse_callchain()`、`extract_sds_response()` |
| **校验方法注册表** | `tests/executor/methods.py` | precondition.check / verify.state 的方法分发与比较运算 | `run_method(spec) -> (passed, actual, detail)` |
| **命令执行** | `tests/cli/commands.py` | prepare/restore 命令统一执行（cmd / operator_call），防暴重试 | `execute_command(cmd)` |
| **批量执行器** | `tests/cli/batch.py` | 消费 SelectionPlan，设备整批一次检查、异常隔离、无设备降级 NLU、失败项记录（带 dim 供重跑） | `run_batch(plan, opts)` |
| **批量选择器** | `tests/scenarios/selector.py` | 纯计算：筛选条件 → SelectionPlan（不碰设备） | `select_workflows()`、`SelectionPlan` |
| **场景加载器** | `tests/scenarios/loader.py` | 目录/扁平/全路径三模式加载，defaults 深合并，维度切换，tags 筛选 | `load_scenario(name, dimension)` |
| **数据校验器** | `tests/scenarios/validator.py` | 场景 JSON 结构/枚举/方法名静态校验（error/warn/info 三级） | `validate_workflow_from_path()` |
| **版本预检** | `tests/cli/probe.py` | pull 设备脚本 → MD5 快判 → 指纹对比 + unified diff | `pull_and_compare()` |
| **报告导出** | `tests/cli/exporter.py` + `templates/` | JSON/MD/HTML 三格式；单维度/跨维度/跨工作流三种模板 | `export_reports()` |
| **Web 后端** | `web/app.py` | Flask，23 条路由；线程执行 + SSE 事件流；**单步调试会话**；报告/日志/设备管理 | `_run_execution()`、`/api/debug/*` |
| **Web 批量 API** | `web/batch_api.py` | Blueprint `/api/batch`；计划预览进程内调 selector，执行用 subprocess 拉起 run_batch.py（CLI 为单一事实源），前端轮询 console.log | `run_batch_api` |
| **NLU 查询** | `tools/nlu_query.py` | WebSocket 直连 NLU 云端，sha_sign 签名（version>50 用 SHA-512），5 环境 | `query_nlu(text, env, timeout)` |
| **报告管理** | `tools/report_manager.py` | stats 统计已开发工作流/场景数；cleanup 清理旧报告（备份 tmp/） | CLI |

### 3.3 目录组织约定

```
sdv-workflow-exec/
├── AGENTS.md / CLAUDE.md          # Agent 行为规范（8 步开发流程、数据规范）
├── knowledge/                     # 知识库（分析产出物 + 指南）
│   ├── scenario-data-guide.md     # ★ 场景数据权威手册
│   ├── batch-run-guide.md / nlu-regression-guide.md / log-analysis-guide.md
│   ├── adb-instrument-reference.md
│   └── workflow/<workflow-id>/    # 每工作流：Lua + description.json + 三份分析文档
├── tests/
│   ├── run_workflow.py / run_batch.py / run_nlu_regression.py
│   ├── executor/                  # 执行框架（引擎/ADB/解析/方法注册表）
│   ├── cli/                       # CLI 工具层（批量/命令/预检/会话/导出/报告/交互）
│   ├── scenarios/                 # ★ 场景数据（loader/selector/validator + 234 个工作流目录）
│   ├── suites/                    # 批量套件预设
│   ├── logs/<wf-id>/<session>/    # 每次执行的原始输出与 session.json
│   └── reports/<wf-id>/           # 导出报告（json/md/html 三级）
├── tools/                         # NLU 查询、AI 表格回填、迁移脚本、报告管理
├── web/                           # Flask 页面（app.py + batch_api.py + 单文件前端）
├── .agents/skills/                # Agent 技能（sdv-cli、钉钉 AI 表格、DevOps、uiautomator2）
└── tmp/                           # 临时脚本（约定：临时文件一律写这里）
```

**数据文件命名约定**（每个工作流目录）：

```
tests/scenarios/<Workflow-Id>/
├── _index.json          # 元数据(workflow/overview) + 全局 defaults + dimensions 声明
├── default.json         # 默认维度：分支覆盖场景（P1/P2…，R 系列组合位置）
└── nlu-regression.json  # NLU 维度：解析回归场景（NLU01…）
```

维度 JSON 头部以 `"$ref": "_index.json"` + `"$dimension": "default"` 标识归属；`nlu-regression` 是保留维度名（`NLU_ONLY_DIM`），命中时跳过一切 ADB 逻辑。

---

## 4. 核心运行逻辑

### 4.1 场景生命周期（引擎主编排）

`engine.WorkflowTestExecutor.run_scenario()` 的固定流程：

```
[confirm 模式：执行前人工确认]
        ↓
prepare     执行 precondition.prepare 命令列表（cmd / operator_call，每条后默认等 3s）
        ↓
check       逐项跑 precondition.check（methods 注册表）
        ↓ 任一失败 → 场景标记 skipped（不算失败），直接 restore
execute     adb am instrument 触发 Lua 工作流 + 同步采集 logcat
        ↓
verify_delay  等待（默认 3s，可 defaults/场景级覆盖），让设备状态收敛
        ↓
verify      解析日志 → 与 verify 块比对，产出 CheckItem 列表（error/warning 分级）
        ↓
[semi/confirm 模式：人工确认结果]
        ↓
restore     finally 语义：无论成败都执行恢复命令
```

**判定规则**：`TestResult.passed = 所有 error 级检查通过`；skipped 场景视为通过（不阻塞回归）；warning 级失败只提示不判负。

**执行模式**（`--mode`）：

| 模式 | 行为 |
|------|------|
| `auto`（默认） | `manual_required=true` 的场景直接跳过；全程无人工 |
| `semi` | 人工干预模式，执行前后弹终端确认（cli_confirm 系列回调） |
| `confirm` | 自动验证 + 人工二次确认（自动跑完后让人复核 UI 表现等） |

人工交互通过**回调注入**（`confirm_fn/confirm_pre_fn/between_fn`），CLI 传终端交互实现（`cli/interaction.py`），Web 传自动实现——引擎本身不感知界面。

### 4.2 验证分级与断言字段

| verify 字段 | 级别 | 比对逻辑 |
|-------------|------|---------|
| `branch_path` | ⚠️ warning | 条件节点标签+分支序列完全匹配（脚本重构可容忍） |
| `plugin_calls` | ⚠️ warning | 插件调用标签序列；支持 `_N` 数字后缀匹配（同名插件多次调用） |
| `plugin_params` | ⚠️ warning | `[{tag, field, expected}]` 插件入参点检 |
| `sds_code` | ❌ error | SDS 结果码；**支持多值列表，任一命中即通过** |
| `sds_exe_code` | ❌ error | SDS 执行码（1=成功） |
| `tts` | ❌ error | TTS 节点入参校验 |
| `state` | ❌ error | 设备终态校验（走 methods 注册表，同 check） |
| （固定检查） | ❌ error | instrumentation statusCode==0、无 "call lua error" 异常 |

> 注意：`AGENTS.md` 与 `CLAUDE.md` 对 plugin_calls 级别描述不一致，**以代码为准：warning**。

### 4.3 PC ↔ 车机通信协议

所有车机交互走 `am instrument`（封装于 `adb_helper.py`）：

```bash
# ① 执行 Lua 工作流（exec_script）
adb shell am instrument -w \
  -e action exec_script \
  -e script <脚本名.lua> \
  -e params '<base64/quote 后的 JSON 入参>' \
  faw.car.ccenter.test/faw.car.ccenter.test.AdbCommandInstrumentation

# ② 直调 Java 算子（operator_call）—— prepare/restore/check/state 的底层
adb shell am instrument -w \
  -e action operator_call \
  -e prefix "op:class:method"        # 2 段前缀自动补 "XXX:"
  -e params '{"key":"value"}' \
  faw.car.ccenter.test/...

# ③ 拉取设备端脚本（版本预检用）
```

- 返回解析：正则 `INSTRUMENTATION_RESULT:\s*result=(\{.*\})` 提取 JSON。
- 日志采集（`exec_and_collect`）：`logcat -c` 清空 → 执行 → 按 7 个 tag 采集 → 合并写入会话目录日志文件。
- **防暴拦截**：`cli/commands.py` 检测返回码 `0000101000`（车机防暴策略拦截高频调用）时自动重试 3 次，延迟 2/4/6s 递增。

### 4.4 日志解析链路（log_parser.py）

从原始输出到结构化断言素材：

```
raw output
 ├─ parse_callchain      正则取最后一条 "CCenter_ lua call chain ##..##..##:[...]"
 ├─ extract_branch_path  tag 含「条件节点」→ [(tag, branch), ...]
 ├─ extract_plugin_calls 排除 开始/结束/条件节点 → 插件调用 tag 序列
 ├─ find_errors          "CCenter_ call lua error" → Lua 异常
 └─ extract_sds_response SdsResultOperator.sdsResult 按 sessionId 精确匹配
                         → {code, exe_code, session_id}
```

sessionId 精确匹配是关键设计：同一 logcat 窗口可能混入其他会话的 SDS 结果，按入参里的 sessionId 过滤避免误判。

### 4.5 数据加载与 defaults 合并（loader.py）

`load_scenario(name, dimension)` 三级解析优先级：**目录模式**（`_index.json` + 维度 JSON）→ 扁平单文件（旧）→ JSON 全路径 → 模糊匹配兜底（子串命中目录名）。

合并规则（`_index.defaults` → 维度 `defaults` → 场景）：

| 字段 | 合并方式 |
|------|---------|
| `params` | 浅合并，场景值优先 |
| `tags` | 追加 + 去重 |
| `precondition.prepare` | **全局在前**（先执行公共准备） |
| `precondition.check` | 全局在前 |
| `restore` | **全局在后**（最后恢复公共状态） |
| `verify_delay` | 场景显式配置 > defaults > 引擎默认 3s |

合并完成后 defaults 键被删除，引擎只见扁平场景——**引擎不感知继承关系**。

### 4.6 批量执行逻辑（selector + batch）

```
筛选参数(--wf/--domain/--module/--tags/--dim/--suite/--scenarios…)
        ↓
selector.select_workflows()   纯计算，只读 scenarios/ 元数据
        ↓
SelectionPlan = [WorkflowSelection(wf_id, [DimSelection(dim, [scenario_ids])])]
        ↓  --dry-run 在此终止（打印计划，无需设备）
cli/batch.run_batch(plan, opts)
  ├─ 整批一次：设备检查 / adb root / 系统信息 / jar 目录探测
  ├─ 无设备 → 自动降级为仅执行 nlu-regression 维度
  ├─ 逐工作流逐维度：load → engine.run_scenarios（before_fn/between_fn 钩子）
  ├─ 单工作流异常 try/except 隔离，不影响后续
  └─ 失败项记录 {wf, dim, scenario_id} → 供 --retry-failed latest 精确重跑
```

筛选语义要点：
- `--tags` OR / `--tags-all` AND / `--not-tags` 排除；有效标签 = 场景 tags + `_index` defaults.tags + 维度 defaults.tags
- `--wf-glob` 无通配符时视为前缀匹配（不区分大小写）
- `--domain`/`--module` 按工作流 ID 第 2/3 段子串匹配（ID 格式 `Voice-<Domain>-<Module>-<Name>`）
- `--suite` 加载 `tests/suites/*.json`（select + options 预设）

退出码：0=全过，1=有失败，2=参数/计划错误（CI 门禁用）。

### 4.7 NLU 回归逻辑（无设备链路）

```
nlu-regression.json 场景 {nlu_query, expect_nlu{path: expected}}
        ↓
tools/nlu_query.query_nlu()  WebSocket → 云端 NLU（sha_sign 签名，固定 deviceId/projectId）
        ↓
compare_field 三种比对：
  精确值        expected == actual
  列表          actual in expected（任一命中）
  "*"           字段存在即通过
        ↓
路径支持嵌套点号：content.type / content.semantic.position / sdvWorkFlowId / errorCode
```

三个入口共享同一比对逻辑：`run_nlu_regression.py`（独立 CLI）、`cli/nlu_dim.py`（run_workflow 的 NLU 维度）、`web/app.py::_run_nlu_scenario`（Web 页面）。

### 4.8 Web 层运行逻辑（web/app.py）

- **执行**：`POST /api/workflows/<id>/run` → 创建会话（`execution_sessions` dict）→ daemon 线程跑 `_run_execution` → 前端经 **SSE**（`/api/stream/<session>`）接收事件流。
- **事件复用引擎回调**：`engine.run_scenario(event_fn=...)` 发出 `phase/command/command_result` 事件，Web 层 `_emit` 包装成 SSE 消息（另有 scenario_start/done/skip/error、nlu_query/nlu_result、cancelled、completed）。
- **设备防漂移**：每个场景执行前重新 `adb_helper.set_device(session["device"])`，防止会话中途全局设备被其他请求切换。
- **批量执行**（`batch_api.py`）：计划预览进程内直接调 selector（秒回）；实际执行 **subprocess 拉起 `tests/run_batch.py`**，stdout 落盘 `web/runs/<run_id>/console.log`，前端轮询 `log?offset=N` 增量读取，服务端解析 `[i/N] 工作流:` 行推算进度。全局单执行锁（ADB 设备独占）。
- **报告**：扫描 `tests/reports/*_all_workflows.json` 及单工作流报告，提供读取/清理 API。

---

## 5. 项目细节

### 5.1 场景 JSON 四大块（数据规范摘要）

> 权威定义见 `knowledge/scenario-data-guide.md`，此处仅列框架侧要点。

```jsonc
{
  "name": "打开-FL-未开",
  "design_goal": "对应 test-design.md 分支 B2",   // 设计追溯
  "manual_required": false,                        // auto 模式下 true 则跳过
  "tags": ["正常", "冒烟"],

  "precondition": {
    "description": "人读描述",
    "prepare": [                                   // 顺序执行
      {"type": "cmd", "command": "adb shell input keyevent 3"},
      {"type": "operator_call", "prefix": "dt:…:getDigitalData",
       "params": {...}, "delay": 3}                // delay 可配，默认 3s
    ],
    "check": [                                     // 任一失败 → skip
      {"method": "operator_query", "prefix": "…", "params": {...},
       "field": "data", "expected": "1"}
    ]
  },

  "params": { "domain": "…", "type": "open", "semantic": {...} },  // 工作流入参

  "verify": {
    "branch_path": [["条件节点_1", "branch_1"]],
    "plugin_calls": ["ac_switch_setControl"],
    "sds_code": "AC_Open_Success",                 // 可为列表（任一命中）
    "sds_exe_code": 1,
    "state": [{"method": "operator_query", …}]
  },

  "restore": [ {…} ],                              // 无论成败都执行
  "verify_delay": 5                                // 可选，覆盖默认 3s
}
```

NLU 维度场景结构不同：`{name, nlu_query, expect_nlu{路径:期望}, workflow_params?, tags}`。

### 5.2 methods 注册表（check / state 共用）

`executor/methods.py` 的 `METHODS` dict，`run_method(spec)` 统一分发，返回 `(passed, actual, detail)`；`_compare` 支持 `eq/ne/contains/gt/lt/gte/lte` 七种比较运算。

| method | 用途 |
|--------|------|
| `package_installed` | 检查 APK 是否安装（pm list packages --user all） |
| `foreground_package` | 当前前台包名断言（dumpsys activity ResumedActivity） |
| `foreground_not` | 前台包名反向断言 |
| `operator_query` | 调算子查询并取 `field` 路径值比对（最常用，数字孪生查询即此） |
| `media_session` | 媒体会话 PlaybackState 断言（dumpsys media_session） |
| `digital_twin` | 数字孪生 Key 快捷查询 |
| `screen_brightness_support` | 屏幕亮度能力探测（不支持则场景 skip） |

`validator.py` 的 `CHECK_METHODS` 与注册表保持 7 项同步——**新增 method 时必须同时更新两处**。

### 5.3 旧格式兼容（引擎内归一化）

engine.py 加载场景后先做三个归一化，保证存量数据可跑：

| 兼容方法 | 旧格式 → 新格式 |
|----------|----------------|
| `_legacy_precondition` | 字符串 precondition（+precondition_commands）→ `{description, prepare, check}` |
| `_legacy_verify_block` | `expect` + `auto_verify` → `verify` 块 |
| `_legacy_restore` | `restore_commands` → `restore` |

一次性迁移工具：`python tools/migrate_legacy_scenarios.py [--apply]`（干跑打印 diff，映射规则与引擎兼容方法完全一致）。

### 5.4 版本预检（probe）

工作流执行前（或 `--probe` 单独执行）：

1. `adb pull` 设备端 Lua 脚本 → `tests/logs/.probe/`
2. 与 `knowledge/workflow/<id>/<script>.lua`（分析基线）做 **MD5 快判**
3. 不一致时输出**指纹对比**（版本号/节点 ID/函数名/callChain 标签/行数）+ unified diff
4. auto 模式下差异仅告警继续；semi/confirm 模式询问是否继续

意义：测试结论的前提是"车机跑的脚本 = 我分析的脚本"，云端静默更新脚本时预检能立刻暴露。

### 5.5 报告体系

| 层级 | 文件 | 生成者 |
|------|------|--------|
| 会话原始 | `tests/logs/<wf>/<session>/`（raw_output + session.json） | engine/session.py |
| 单维度 | `tests/reports/<wf>/<session>.{json,md,html}` | cli/exporter.py（Jinja2 模板 report_single.html） |
| 跨维度 | `<session>_summary.{json,md,html}` | cli/report.py（report_cross_dim.html） |
| 跨工作流 | `<session>_all_workflows.{json,md,html}` | cli/batch.py（report_all_workflows.html） |

- JSON 供程序消费（Web 报告页、`--retry-failed`、CI）；MD 供 Git 追踪；HTML 供人看（支持搜索/筛选/折叠）。
- `--no-html` 跳过 HTML 渲染（大批量提速）。
- `tools/report_manager.py cleanup` 清理旧报告：保留成功+跳过最多且最新的一份，其余备份到 `tmp/`。

### 5.6 数据校验（validator）

`python tests/run_workflow.py <name> --validate`（编写场景后必跑）：

- **error**：结构缺失、prepare type 非法（仅 `cmd`/`operator_call`/`opt-call`）、check method 未注册、NLU expect 路径前缀非法（白名单：domain/intention/action/errorCode/errCode/content./sdvWorkFlowId）
- **warn / info**：字段可疑、最佳实践提示

### 5.7 会话与并发模型

- 每次执行创建独立会话目录（时间戳命名），日志/报告互不覆盖。
- Web 端：执行会话存内存 dict（`execution_sessions`），SSE 多订阅者队列广播，满队列自动摘除死连接；调试会话 2 小时过期清理。
- 批量执行为**串行**（ADB 设备独占语义），Web 批量有全局单执行锁。

---

## 6. 测试用例生成流程（8 步法）

用例生成不是"凭空写 JSON"，而是遵循 `AGENTS.md` 定义的 8 步闭环，每步有明确产出物：

```
Step 1  获取工作流      sdv-cli wf-search → workflow → export-script
        产出: knowledge/workflow/<id>/（Lua + description.json）
Step 2  脚本结构分析    读 Lua：输入参数/数字孪生Key/插件调用/分支/异常
        产出: analysis-script-structure.md
Step 3  已有用例分析    AI表格/文档用例 ↔ 脚本分支映射，覆盖度矩阵
        产出: 扩展建议清单（★必须经用户确认才纳入，不擅自扩展）
Step 4  NLU 入参分析    nlu_query.py 批量查各种语音表达
        产出: nlu-input-analysis.md → 据此写 nlu-regression.json
Step 5  测试设计        分支决策树 + 场景清单 + 跳过策略 + 需求映射
        产出: test-design.md（★场景设计的唯一事实源）
Step 6  编写场景数据    _index.json + default.json + nlu-regression.json
        校验: run_workflow.py <name> --validate
Step 7  执行验证        NLU 回归先跑通 → --probe 预检 → 单场景 → 全量
Step 8  迭代修正        按日志修 prepare/check/verify/restore，直到全分支覆盖
```

**入参确认三要素**（写场景前必须交叉确认，不能靠猜）：

1. **Lua 脚本代码** — `safe_get_nested` 取了哪些字段、分支用了哪些枚举值
2. **SDV 插件文档** — `sdv-cli search <工具Key>` 查入参合法枚举
3. **NLU 实际解析** — `python tools/nlu_query.py "语音"` 看真实 type/semantic

> 踩坑案例：`mediaSource` 传 `IQIYI` 报 `VRUnsupprtError`，官方枚举实为 `IQIYI_VIDEO`。

**跳过策略对偶设计**：正常场景 check 设备支持（expected="1"，不支持则 skip）；异常场景（"功能不支持"话术）check 设备不支持（expected="0"，支持则 skip）。两类场景互补，同一台设备总有一类可跑。

**poi 位置展开规则**：用例中 `poi={主驾、副驾、二排左、二排右}` 按位置×状态展开为独立场景（P 系列单一位置、R 系列组合位置），不合并。

---

## 7. 调试体系

框架为"场景为什么没按预期跑"提供四层调试手段，由粗到细：

### 7.1 终端分级执行

```bash
python tests/run_workflow.py <name> P1              # 单场景最小复现
python tests/run_workflow.py <name> --mode semi P1  # 每步人工介入观察
python tests/run_workflow.py <name> --probe         # 排除脚本版本因素
```

### 7.2 原始日志排查

`tests/logs/<wf>/<session>/` 保留完整 raw_output（instrumentation 返回 + logcat），配合 `knowledge/log-analysis-guide.md` 的 callChain 维度说明定位：分支走错（对照 branch_path）、插件参数错（对照 plugin_params）、SDS 码不符（对照 sds_response）。

### 7.3 Web 单步调试器（web/app.py `/api/debug/*`）

把 `run_scenario` 的编排**拆成微步骤**逐条执行：

- `_build_debug_steps()` 按归一化后的场景展开步骤清单：每条 prepare → 每条 check → execute → verify → 每条 restore（与引擎行为一致）。
- API：`debug/start`（建会话）→ `debug/step`（action: `next/phase/rest/skip/retry/goto`）→ `debug/state`（游标+逐步结果）→ `debug/stop/restart`。
- `_goto_cursor` 支持**回跳**（截断后续结果）与**前跳**（占位补齐），保证 results[i] ↔ steps[i] 对齐；verify 步骤在未执行 execute 时给出明确提示。
- 每步返回结构化结果（success/actual/expected/detail，截断 500 字符），前端逐步渲染——适合向非开发人员演示"这个场景每一步在干什么"。

### 7.4 静态校验前置

`--validate` 在碰设备之前拦截数据问题（method 拼错、type 非法、expect 路径写错），是最便宜的调试。

---

## 8. 开发计划与演进方向

### 8.1 已完成的关键里程碑（从代码演进痕迹归纳）

| 阶段 | 内容 |
|------|------|
| M1 脚本化 | 每工作流手写 Python 测试脚本（已废弃；`tools/create_*.py` 等一次性硬编码脚本为遗留物，路径写死 `D:\sdv-workflow`，**不要参考**） |
| M2 数据驱动 | 场景 JSON + 统一引擎（engine/loader/methods），`migrate_legacy_scenarios.py` 完成存量迁移 |
| M3 多维度 | default / nlu-regression 双维度，NLU 回归独立于设备 |
| M4 批量化 | selector/batch/suites/retry-failed，跨工作流汇总报告，CI 退出码 |
| M5 Web 化 | Flask 页面：浏览/执行/SSE 实时流/历史会话/报告管理/单步调试器；批量走 subprocess 复用 CLI |

### 8.2 已知问题与技术债（维护时注意）

| # | 问题 | 位置 | 建议 |
|---|------|------|------|
| D1 | Web 前端为单文件 `index.html`（500+ 行），场景详情仍是 JSON.stringify 堆砌，语义化渲染不完整 | `web/templates/index.html` | 按 `knowledge/web-scenario-optimization-plan.md` 的 T1-T8 痛点清单迭代渲染层（数据结构只增不改） |
| D2 | 文档口径漂移：CLAUDE.md 标 plugin_calls 为 error，代码实为 warning；verify_delay 文档曾写 10 实为 3 | AGENTS/CLAUDE/guide | 修改引擎行为时同步三份文档 |
| D3 | `tools/create_analysis_doc.py` 等 4 个早期脚本硬编码绝对路径，已失效 | tools/ | 保留作历史参考或移入 tmp/，勿在新流程中使用 |
| D4 | 根目录散落调试遗留（fix_scenarios.py、tmp_nlu_queries.txt、nlu_batch_results.json、AIScene.json） | 根目录 | 归档到 tmp/ |
| D5 | 无统一 requirements.txt（仅 web/ 有一份） | 根目录 | 建议补根级 requirements：jinja2、flask、websocket-client、python-dotenv |
| D6 | methods 注册表与 validator CHECK_METHODS 双处维护，靠人工同步 | methods.py / validator.py | 可让 validator 直接 import METHODS 消除双源 |
| D7 | Web 执行会话存内存，服务重启即丢（报告已落盘不受影响） | web/app.py | 如需持久化可落 session.json 索引 |

### 8.3 规划中的演进方向

1. **Web 场景页语义化重构**（已有完整方案：`knowledge/web-scenario-optimization-plan.md`）
   - 北极星目标：不了解脚本的测试同学 3 分钟内看懂"测什么、怎么编排、预期是什么、结果可信吗"
   - 原则：数据结构只增不改（新字段全部 optional，199+ 存量工作流零迁移）；语义化是渲染层职责；执行路径单一来源；validator 守门新字段
2. **覆盖度可视化**：分支 ↔ 场景 ↔ 需求用例映射目前只在 test-design.md 表格里，计划搬到 Web（T6）
3. **CI 集成**：run_batch 退出码已具备门禁条件，可接流水线跑 `--suite smoke` + `--dim nlu-regression`（NLU 无需设备，最适合常态化跑）
4. **前置条件自动设置深化**：`precondition_setup`（query_support/query_state/set_state 三段式，见 `knowledge/workflow/sdv-precondition-auto-setup.md`）推广到更多工作流，减少手工 prepare 命令

### 8.4 新增一个工作流测试的标准动作（开发者 Checklist）

```
□ sdv-cli export-script 拉脚本到 knowledge/workflow/<id>/
□ 写 analysis-script-structure.md（分支决策树是核心）
□ 拿到已有用例（AI 表格），做覆盖度分析，扩展建议先问用户
□ nlu_query.py 批量验证语音表达 → nlu-input-analysis.md
□ 写 test-design.md（场景清单 + 跳过策略）
□ 写 _index.json + default.json + nlu-regression.json
□ python tests/run_workflow.py <id> --validate   ← 必须过
□ python tests/run_nlu_regression.py <id> all    ← 无设备先跑这个
□ python tests/run_workflow.py <id> --probe      ← 版本一致再上设备
□ 单场景 P1 调通 → all 全量 → 修到全绿
□ 打标签（冒烟/回归/需人工/可全自动），纳入 suites
```

---

## 9. 附录：速查表

### 9.1 CLI 速查

```bash
# 单工作流
python tests/run_workflow.py <name> all                 # 全自动回归
python tests/run_workflow.py <name> --mode semi P1      # 人工干预单场景
python tests/run_workflow.py <name> --dim all all       # 全维度
python tests/run_workflow.py <name> --tags 冒烟 all     # 标签筛选
python tests/run_workflow.py <name> --list-dims         # 列维度
python tests/run_workflow.py <name> --validate          # 数据校验
python tests/run_workflow.py <name> --probe             # 版本预检

# 批量
python tests/run_batch.py --module ACControl --dry-run  # 预览计划（无设备）
python tests/run_batch.py --tags 冒烟 --not-tags 需人工
python tests/run_batch.py --suite smoke
python tests/run_batch.py --retry-failed latest         # 失败重跑

# NLU（无需设备，需 VOICE_WS_KEY）
python tests/run_nlu_regression.py <name> all
python tests/run_nlu_regression.py --all-workflows
python tools/nlu_query.py "打开极速升温" --env uat

# Web
pip install -r web/requirements.txt
python web/app.py        # 浏览器打开提示地址
```

### 9.2 关键源码入口速查

| 想改什么 | 去哪 |
|----------|------|
| 场景编排/断言逻辑 | `tests/executor/engine.py::run_scenario / verify` |
| 新增 check/state 方法 | `tests/executor/methods.py`（+ 同步 `scenarios/validator.py::CHECK_METHODS`） |
| ADB 命令/新设备状态查询 | `tests/executor/adb_helper.py` |
| 日志解析规则（callChain 格式变了） | `tests/executor/log_parser.py` |
| defaults 合并/维度机制 | `tests/scenarios/loader.py` |
| 批量筛选语义 | `tests/scenarios/selector.py` |
| 数据校验规则 | `tests/scenarios/validator.py` |
| HTML 报告样式 | `tests/cli/templates/*.html` |
| Web API / SSE 事件 | `web/app.py`；批量 API `web/batch_api.py` |
| Web 单步调试 | `web/app.py::_build_debug_steps / _run_debug_step`（797 行起） |
| NLU 签名/环境 | `tools/nlu_query.py::sha_sign / URLS` |

### 9.3 相关文档索引

| 文档 | 内容 |
|------|------|
| `AGENTS.md` | Agent 行为规范、8 步流程、场景数据规范（与代码同源的权威约定） |
| `knowledge/scenario-data-guide.md` | 场景 JSON 字段权威手册 |
| `knowledge/batch-run-guide.md` | run_batch 筛选/套件/重跑详解 |
| `knowledge/nlu-regression-guide.md` | NLU 回归详解 |
| `knowledge/adb-instrument-reference.md` | instrumentation 三种 action、命令模板、Git Bash 注意事项 |
| `knowledge/log-analysis-guide.md` | 日志维度、异常定位、缺陷提报模板 |
| `knowledge/web-scenario-optimization-plan.md` | Web 页面迭代方案（痛点 T1-T8、缺陷 B1-B6、设计原则） |
| `README.md` | 使用者视角的快速开始 |
