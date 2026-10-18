
## 一、项目概述

**Skill Creator** 是一个用于 **创建、修改、改进和评估 AI 技能（Skill）** 的元技能（meta-skill）。它提供了一套完整的技能开发生命周期工具链，包括：

- 技能草稿编写
- 测试用例设计
- 自动化评估与基准测试
- 人工评审与反馈收集
- 描述优化（触发准确率）
- 技能打包与分发

该项目由 Anthropic 开发，采用 **Apache License 2.0** 开源协议。

---

## 二、目录结构总览

```
skill-creator/
├── SKILL.md                        # 技能主文件（核心指令）
├── LICENSE.txt                     # Apache 2.0 开源许可证
├── agents/                         # 子代理指令文件
│   ├── analyzer.md                 # 基准测试分析代理
│   ├── comparator.md               # 盲评对比代理
│   └── grader.md                   # 评分代理
├── assets/                         # 静态资源/模板
│   └── eval_review.html            # 评估集审查 HTML 模板
├── eval-viewer/                    # 评估结果可视化查看器
│   ├── generate_review.py          # 评审页面生成与服务脚本
│   └── viewer.html                 # 查看器 HTML 模板
├── references/                     # 参考文档
│   └── schemas.md                  # JSON Schema 定义文档
└── scripts/                        # Python 工具脚本
    ├── __init__.py                 # 包初始化文件
    ├── aggregate_benchmark.py      # 基准测试聚合脚本
    ├── generate_report.py          # HTML 报告生成脚本
    ├── improve_description.py      # 描述改进脚本
    ├── package_skill.py            # 技能打包脚本
    ├── quick_validate.py           # 快速验证脚本
    ├── run_eval.py                 # 触发评估运行脚本
    ├── run_loop.py                 # 评估+改进循环脚本
    └── utils.py                    # 共享工具函数
```

---

## 三、各文件详细分析

### 3.1 根目录文件

#### `SKILL.md` — 技能主文件（核心指令）

| 属性 | 说明 |
|------|------|
| **类型** | Markdown + YAML Frontmatter |
| **作用** | 定义技能的元数据和完整工作流程指令 |

这是整个技能的核心文件，包含：

1. **YAML Frontmatter**：定义 `name`（skill-creator）和 `description`（触发条件描述）
2. **完整工作流指令**：指导 AI 如何完成技能创建的每个阶段
3. **技能编写指南**：包含技能结构规范、渐进式加载机制、写作模式等
4. **测试评估流程**：详细的测试用例运行、评分、基准测试、可视化查看器使用指南
5. **迭代改进策略**：如何根据反馈改进技能，包括泛化思维、保持精简、解释原因等原则
6. **描述优化流程**：生成触发评估查询集、用户审查、运行优化循环
7. **平台适配说明**：针对 Claude.ai 和 Cowork 环境的特殊适配指令

**核心工作流程**：

```
确定意图 → 编写草稿 → 创建测试用例 → 运行评估 → 用户评审 → 改进技能 → 重复迭代 → 打包分发
```

---

#### `LICENSE.txt` — 开源许可证

| 属性 | 说明 |
|------|------|
| **类型** | 法律文本 |
| **协议** | Apache License 2.0 |
| **版权方** | Anthropic, PBC (2026) |

标准的 Apache 2.0 许可证，允许自由使用、修改和分发，同时提供专利授权保护。

---

### 3.2 agents/ — 子代理指令目录

该目录包含三个专业化的子代理指令文件，用于在技能评估流程中执行特定任务。

#### `agents/analyzer.md` — 分析代理

包含两部分功能：

**1. 事后分析代理（Post-hoc Analyzer）**
- **用途**：在盲评对比后，分析获胜方为何获胜，提取可操作的改进建议
- **输入**：获胜/失败方的技能路径、执行记录、对比结果
- **输出**：结构化的 `analysis.json`，包含获胜优势、失败弱点、指令遵循评分、改进建议
- **改进建议分类**：instructions（指令）、tools（工具）、examples（示例）、error_handling（错误处理）、structure（结构）、references（参考资料）
- **优先级**：high / medium / low

**2. 基准测试分析（Analyzing Benchmark Results）**
- **用途**：分析多次运行的基准测试结果，发现聚合指标无法揭示的模式和异常
- **分析维度**：
  - 每个断言的通过/失败模式（是否区分技能价值）
  - 跨评估用例的模式（方差、一致性）
  - 资源消耗模式（时间、Token 用量）
- **输出**：JSON 字符串数组形式的观察笔记

---

#### `agents/comparator.md` — 盲评对比代理

| 属性 | 说明 |
|------|------|
| **用途** | 在不知道哪个输出来自哪个技能的情况下，比较两个输出的质量 |
| **评判方式** | 基于评分量表（Rubric）的结构化评估 |
| **输出** | `comparison.json` |

**评估流程**：
1. 读取两个输出（标记为 A 和 B，不知道哪个来自哪个技能）
2. 理解任务要求
3. 生成评估量表（内容维度 + 结构维度）
4. 对每个输出进行 1-5 分评分
5. 检查断言（如果提供）
6. 确定获胜方并给出详细推理

**输出结构**：
- `winner`: "A" / "B" / "TIE"
- `rubric`: 结构化的评分表（内容分、结构分、综合分）
- `output_quality`: 质量摘要（分数、优势、弱点）
- `expectation_results`: 断言通过率（可选）

---

#### `agents/grader.md` — 评分代理

| 属性 | 说明 |
|------|------|
| **用途** | 评估每个断言（expectation）是否通过 |
| **输入** | 断言列表、执行记录（transcript）、输出文件目录 |
| **输出** | `grading.json` |

**评分流程**：
1. 阅读执行记录
2. 检查输出文件
3. 逐个评估断言（PASS / FAIL）
4. 提取并验证隐含声明（事实声明、过程声明、质量声明）
5. 阅读用户备注
6. 对评估用例本身提出改进建议
7. 读取执行指标和计时数据

**评分标准**：
- **PASS**：有明确证据支持，且证据反映了真正的任务完成
- **FAIL**：无证据、证据矛盾、或仅有表面合规

**关键特性**：不仅评分，还会对评估用例本身的质量提出反馈（如断言是否太弱、是否遗漏了重要检查项）。

---

### 3.3 assets/ — 静态资源目录

#### `assets/eval_review.html` — 评估集审查模板

| 属性 | 说明 |
|------|------|
| **类型** | HTML + JavaScript |
| **用途** | 让用户审查和编辑技能描述优化的测试查询集 |
| **交互功能** | 编辑查询、切换 should-trigger、添加/删除条目、导出 JSON |

**工作原理**：
- 模板中包含占位符 `__EVAL_DATA_PLACEHOLDER__`、`__SKILL_NAME_PLACEHOLDER__`、`__SKILL_DESCRIPTION_PLACEHOLDER__`
- 运行时由 SKILL.md 中的指令替换为实际数据
- 用户可以可视化地管理测试查询集，然后导出为 `eval_set.json`

**界面特点**：
- 按 should-trigger / should-not-trigger 分组显示
- 开关控件切换触发状态
- 实时统计查询数量
- 导出为 JSON 文件下载

---

### 3.4 eval-viewer/ — 评估结果可视化查看器

#### `eval-viewer/generate_review.py` — 评审页面生成与服务脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本（仅依赖标准库） |
| **用途** | 扫描工作区目录，生成自包含的 HTML 评审页面，并通过 HTTP 服务器提供访问 |

**核心功能**：
1. **工作区扫描**：递归查找包含 `outputs/` 子目录的运行目录
2. **文件嵌入**：将输出文件（文本、图片、PDF、XLSX 等）以 base64 编码嵌入 HTML
3. **HTTP 服务器**：提供页面访问和反馈保存 API
4. **反馈管理**：支持自动保存、加载历史反馈、跨迭代对比

**运行模式**：
- **服务模式**（默认）：启动本地 HTTP 服务器，打开浏览器
- **静态模式**（`--static`）：生成独立 HTML 文件，适用于无显示器的环境

**命令行参数**：
- `workspace`：工作区路径
- `--port`：服务端口（默认 3117）
- `--skill-name`：技能名称
- `--previous-workspace`：上一迭代的工作区路径
- `--benchmark`：benchmark.json 路径
- `--static`：输出静态 HTML 文件路径

---

#### `eval-viewer/viewer.html` — 查看器 HTML 模板

| 属性 | 说明 |
|------|------|
| **类型** | HTML + CSS + JavaScript |
| **用途** | 评估结果的交互式查看器界面模板 |

**界面结构**：
- **Outputs 标签页**：逐个查看测试用例的输出
  - 显示 Prompt、输出文件、历史输出（可折叠）、正式评分（可折叠）、反馈文本框
  - 支持键盘导航（方向键）和按钮导航
  - 反馈自动保存（800ms 防抖）
- **Benchmark 标签页**：显示量化基准测试统计
  - 通过率、时间、Token 用量的对比表格
  - 分析笔记

**技术特点**：
- 使用 Google Fonts（Poppins + Lora）
- 支持 XLSX 文件在线渲染（SheetJS）
- 响应式设计
- 数据通过占位符 `/*__EMBEDDED_DATA__*/` 注入

---

### 3.5 references/ — 参考文档目录

#### `references/schemas.md` — JSON Schema 定义文档

| 属性 | 说明 |
|------|------|
| **类型** | Markdown 文档 |
| **用途** | 定义 skill-creator 中使用的所有 JSON 数据结构 |

**定义的 Schema**：

| Schema 名称 | 文件位置 | 用途 |
|-------------|---------|------|
| `evals.json` | `evals/evals.json` | 定义技能的测试用例（prompt、期望输出、断言） |
| `history.json` | 工作区根目录 | 跟踪改进模式中的版本演进 |
| `grading.json` | `<run-dir>/grading.json` | 评分代理的输出（断言评估结果） |
| `metrics.json` | `<run-dir>/outputs/metrics.json` | 执行代理的输出（工具调用统计） |
| `timing.json` | `<run-dir>/timing.json` | 运行计时数据（Token 数、持续时间） |
| `benchmark.json` | `benchmarks/<timestamp>/` | 基准测试汇总（含统计聚合和分析笔记） |
| `comparison.json` | `<grading-dir>/comparison-N.json` | 盲评对比结果 |
| `analysis.json` | `<grading-dir>/analysis.json` | 事后分析结果 |

每个 Schema 都包含完整的字段说明和示例值。

---

### 3.6 scripts/ — Python 工具脚本目录

#### `scripts/__init__.py` — 包初始化文件

空文件，将 `scripts/` 目录标记为 Python 包，使其他脚本可以通过 `from scripts.xxx import ...` 导入。

---

#### `scripts/aggregate_benchmark.py` — 基准测试聚合脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 读取各运行的 grading.json，生成汇总统计 |
| **输出** | `benchmark.json` + `benchmark.md` |

**核心功能**：
1. **数据加载**：支持两种目录布局（工作区布局和旧版 runs/ 布局）
2. **统计计算**：计算 mean、stddev、min、max
3. **增量对比**：自动计算 with_skill 和 without_skill 之间的差异
4. **Markdown 报告**：生成人类可读的基准测试报告

**命令行用法**：
```bash
python -m scripts.aggregate_benchmark <benchmark_dir> --skill-name <name>
```

---

#### `scripts/generate_report.py` — HTML 报告生成脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 从 `run_loop.py` 的 JSON 输出生成描述优化的可视化 HTML 报告 |

**报告内容**：
- 每次迭代的描述文本
- 每个测试查询的通过/失败状态（✓ / ✗）
- 训练集和测试集的分数对比
- 最佳迭代高亮显示
- 支持自动刷新（开发中实时更新）

**技术特点**：
- 区分训练查询和测试查询（不同颜色列）
- 正/负查询用不同底部边框颜色标识
- 分数等级颜色编码（good / ok / bad）

---

#### `scripts/improve_description.py` — 描述改进脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 基于评估结果，调用 Claude 生成改进后的技能描述 |

**工作原理**：
1. 读取当前描述和评估结果
2. 识别失败的触发（应触发但未触发）和误触发（不应触发但触发了）
3. 构建包含历史尝试的 prompt
4. 调用 `claude -p` 生成新描述
5. 如果描述超过 1024 字符限制，自动进行缩短重写

**关键设计**：
- 强调泛化而非过拟合（不针对特定查询优化）
- 描述限制在 100-200 词以内
- 鼓励在不同迭代中尝试不同风格
- 使用祈使句式（"Use this skill for..."）

---

#### `scripts/package_skill.py` — 技能打包脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 将技能文件夹打包为可分发的 `.skill` 文件（ZIP 格式） |

**打包规则**：
- 排除 `__pycache__`、`node_modules`、`.DS_Store`、`*.pyc`
- 排除根目录下的 `evals/` 目录（嵌套的不排除）
- 打包前自动运行 `quick_validate.py` 验证

**命令行用法**：
```bash
python -m scripts.package_skill <path/to/skill-folder> [output-directory]
```

---

#### `scripts/quick_validate.py` — 快速验证脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 验证技能文件结构和 SKILL.md 格式是否符合规范 |

**验证项目**：
1. SKILL.md 文件是否存在
2. YAML Frontmatter 格式是否正确
3. Frontmatter 属性是否在允许列表中（name, description, license, allowed-tools, metadata, compatibility）
4. `name` 字段：必须为 kebab-case，最长 64 字符
5. `description` 字段：不能包含尖括号，最长 1024 字符
6. `compatibility` 字段（可选）：最长 500 字符

---

#### `scripts/run_eval.py` — 触发评估运行脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 测试技能描述是否能正确触发 Claude 的技能调用 |

**工作原理**：
1. 在 `.claude/commands/` 中创建临时命令文件
2. 对每个查询运行 `claude -p`（支持并行执行）
3. 通过流式 JSON 事件检测技能是否被触发（早期检测）
4. 回退到完整助手消息检测（兜底方案）
5. 计算触发率，判断是否通过阈值

**关键参数**：
- `--num-workers`：并行工作线程数（默认 10）
- `--runs-per-query`：每个查询运行次数（默认 3）
- `--trigger-threshold`：触发率阈值（默认 0.5）
- `--timeout`：单查询超时（默认 30 秒）

---

#### `scripts/run_loop.py` — 评估+改进循环脚本

| 属性 | 说明 |
|------|------|
| **类型** | Python 脚本 |
| **用途** | 将 `run_eval.py` 和 `improve_description.py` 组合成自动化迭代优化循环 |

**核心特性**：
1. **训练/测试集拆分**：按 `should_trigger` 分层抽样，默认 60% 训练 / 40% 测试
2. **迭代优化**：最多迭代 5 次（可配置），每次评估 → 改进 → 再评估
3. **防过拟合**：基于测试集分数选择最佳描述，而非训练集
4. **实时报告**：生成可自动刷新的 HTML 报告，用户可在浏览器中实时查看进度
5. **详细日志**：可选的输出目录，保存 results.json、report.html 和日志文件

**命令行用法**：
```bash
python -m scripts.run_loop \
  --eval-set <trigger-eval.json> \
  --skill-path <path-to-skill> \
  --model <model-id> \
  --max-iterations 5 \
  --verbose
```

---

#### `scripts/utils.py` — 共享工具函数

| 属性 | 说明 |
|------|------|
| **类型** | Python 模块 |
| **用途** | 提供跨脚本共享的工具函数 |

**核心函数**：

`parse_skill_md(skill_path)` → `(name, description, full_content)`
- 解析 SKILL.md 文件
- 提取 YAML Frontmatter 中的 name 和 description
- 支持 YAML 多行语法（`>`, `|`, `>-`, `|-`）

---

## 四、工作流程全景图

```
┌─────────────────────────────────────────────────────────────────┐
│                    Skill Creator 工作流                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. 捕获意图                                                    │
│     └─ 理解用户需求，确定技能范围                                 │
│                                                                 │
│  2. 编写 SKILL.md                                               │
│     └─ 遵循技能结构规范，编写初稿                                 │
│                                                                 │
│  3. 创建测试用例                                                 │
│     └─ 2-3 个真实测试 prompt → evals/evals.json                  │
│                                                                 │
│  4. 运行评估 ──────────────────────────────────┐                 │
│     ├─ 有技能运行（with_skill）                 │                 │
│     ├─ 无技能基线（without_skill）               │  并行执行       │
│     └─ 同时起草断言                            │                 │
│                                                ▼                 │
│  5. 评分与聚合                                                │
│     ├─ grader.md → grading.json（断言评估）                     │
│     ├─ aggregate_benchmark.py → benchmark.json（统计聚合）      │
│     └─ analyzer.md → 分析笔记（模式发现）                       │
│                                                                 │
│  6. 用户评审                                                    │
│     └─ generate_review.py → 浏览器查看器 → feedback.json        │
│                                                                 │
│  7. 改进技能                                                    │
│     └─ 根据反馈迭代改进，回到步骤 4                              │
│                                                                 │
│  8. 描述优化（可选）                                             │
│     ├─ 生成 20 个评估查询（10 正 + 10 负）                      │
│     ├─ 用户审查查询集（eval_review.html）                        │
│     └─ run_loop.py → 自动迭代优化描述                           │
│                                                                 │
│  9. 打包分发                                                    │
│     └─ package_skill.py → .skill 文件                           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 五、技术架构要点

### 5.1 渐进式加载机制

技能采用三级加载策略，优化 Token 使用效率：

| 层级 | 内容 | 加载时机 | 大小建议 |
|------|------|---------|---------|
| 1 | name + description | 始终在上下文中 | ~100 词 |
| 2 | SKILL.md 正文 | 技能触发时加载 | <500 行 |
| 3 | 捆绑资源 | 按需加载 | 无限制 |

### 5.2 评估体系

- **定性评估**：通过可视化查看器让人类审查输出质量
- **定量评估**：通过断言（expectations）自动检验输出是否满足特定条件
- **盲评对比**：A/B 测试，不知道哪个输出来自哪个技能版本
- **基准测试**：多次运行取统计值（mean ± stddev），支持配置间对比

### 5.3 描述优化机制

- 使用 `claude -p` 子进程调用 Claude 进行描述改进
- 训练/测试集拆分防止过拟合
- 每个查询运行多次以获得可靠的触发率
- 基于测试集分数选择最佳描述
- 1024 字符硬限制，超长自动缩短

---

## 六、总结

Skill Creator 是一个设计精良的「技能工厂」，它将技能的创建从一次性的手工编写提升为一个 **可量化、可迭代、可验证** 的工程化流程。其核心设计理念包括：

1. **泛化优先**：避免针对特定测试用例过拟合，追求在百万次调用中都能良好工作
2. **人机协作**：量化评估提供方向，人类判断提供最终质量把关
3. **渐进式信息披露**：优化 Token 使用，只在需要时加载详细内容
4. **解释优于命令**：用「为什么」代替「必须」，利用 LLM 的理解能力而非机械遵循指令
5. **平台适配**：同一套流程适配 Claude Code、Claude.ai 和 Cowork 三种环境
