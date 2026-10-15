---
date: 2026-10-13
---
> 一句话总结：
>
> - **开发模式的演进主线**：瀑布 → 增量/迭代 → 敏捷（Scrum/看板）→ DevOps，本质是两件事——把**交付周期**从"年/月"压到"周/天"，把**质量责任**从"最后一道人工关卡"前移到"每一次代码提交"
> - **DevOps 是什么**：不是岗位、也不是某个工具，而是"开发（Dev）与运维（Ops）共担交付责任"的**文化 + 实践 + 工具链**；核心信条是**能自动化的全自动化、能度量的全度量、能观测的全观测**
> - **优势与代价**：优势是交付快、故障恢复快、缺陷发现早、环境一致可复现；代价是前期投入大（人和工具都要）、对团队技术水位要求高、**只上工具不改组织等于白搭**、小团队容易过度工程
> - **平台工具四件套**：代码托管（GitLab/Gitea/GitHub）+ CI/CD 引擎（Jenkins/GitLab CI/GitHub Actions/Argo）+ 制品与镜像仓库（Nexus/Harbor）+ 运行时（Docker/K8s/Ansible），再加一层可观测（Prometheus/Grafana/Loki/Sentry）
> - **CI/CD**：CI = 每次提交自动"编译 + 测试 + 扫描"，CD = 通过后自动"打包制品 + 晋升环境 + 部署上线"；构建流水线 = **阶段划分 + 触发条件 + 质量门禁 + 环境晋升 + 回滚预案**五件事
> - **测试人员的角色**：从"版本准出的守门员"变成"质量基础设施的建设者"——写自动化、**定**门禁标准（而非只是执行）、造环境与数据、守质量度量，同时做**左移**（需求可测性、用例即代码、契约测试）和**右移**（线上监控、灰度观察、混沌演练）

相关阅读：开发流程的传统形态见 [[软件开发流程]]，容器基础见 [[容器化技术]]，存储与日志方案见 [[生产环境下的存储方案选择]]，自动化框架见 [[Pytest自动化测试框架介绍]]。

---

## 一、程序开发的几种模式

### 1.1 为什么会有这么多"模式"

软件行业每隔十年就会冒出一批新名词：瀑布、原型、增量、螺旋、RUP、Scrum、看板、精益、DevOps、GitOps、平台工程……初学者很容易被绕晕，觉得这是"概念通胀"。

其实所有模式都在回答同一组矛盾：

| 矛盾 | 说明 |
|---|---|
| **需求会不会变？** | 如果需求一次说清永不变 → 按图纸施工（瀑布）最优；如果边做边想 → 必须小步快跑（敏捷） |
| **错了代价多大？** | 航天/医疗/车载底层：错误可能致命 → 前期重文档、重评审（V模型）；互联网功能：错了改就行 → 快速试错 |
| **谁负责质量？** | 交给最后一道测试关卡（守门模式）vs 每个人在每一步都负责（内建质量） |
| **多久交付一次？** | 一年一个大版本 vs 一天几十次上线；频率越高，对自动化的要求越苛刻 |
| **开发和运维是否分离？** | 分离 → "我写完扔给你，出事是你的锅"；合一 → 谁开发谁运维（You build it, you run it） |

**理解了这组矛盾，所有模式就都是同一根坐标轴上的不同取值**：越往右，交付越快、自动化要求越高、对人的能力要求越高、对组织协作的要求也越高。

```mermaid
graph LR
    A["瀑布<br/>一次性交付"] --> B["增量/迭代<br/>分块交付"]
    B --> C["敏捷 Scrum/看板<br/>小批量快节奏"]
    C --> D["DevOps<br/>开发运维一体"]
    D --> E["DevSecOps / GitOps<br/>安全与部署也自动化"]
```

### 1.2 瀑布模型：按图纸施工

瀑布（Waterfall）源自 1970 年 Winston Royce 的论文（讽刺的是，他原文是在批评这种做法，却被当成了标准）。它把开发切成严格串行的阶段：

```
需求分析 → 概要设计 → 详细设计 → 编码 → 测试 → 部署 → 维护
```

每个阶段必须完成并评审签字，才能进入下一阶段，**原则上不允许回头**。

| 优点 | 缺点 |
|---|---|
| 阶段清晰、职责明确，便于合同化管理和进度汇报 | 需求变化几乎无法吸收，改需求 = 全流程重跑 |
| 文档完整，交接和审计友好 | 缺陷发现太晚（测试在编码之后），修复成本指数级上升 |
| 适合需求极稳定的场景 | 客户要到最后才看到东西，"做出来不是我要的"风险极高 |
| 新人容易上手，按部就班 | 前期投入巨大但价值未验证，失败即沉没 |

**适用场景**：军工、航天、政府项目、传统车企的整车软件、有强制合规审计要求的行业——即需求由法规/合同锁死、变更代价远高于返工代价的场景。

### 1.3 V 模型：把测试提到设计阶段

V 模型是瀑布的改良版，它把"测试"从末尾的一道工序，改造成与设计阶段**一一对应的左侧镜像**：

```mermaid
graph TD
    A["需求分析"] --> B["概要设计"]
    B --> C["详细设计"]
    C --> D["编码实现"]
    D --> E["单元测试"]
    E --> F["集成测试"]
    F --> G["系统测试"]
    G --> H["验收测试 UAT"]
    A -. 对应 .-> H
    B -. 对应 .-> G
    C -. 对应 .-> F
    D -. 对应 .-> E
```

核心思想：**每一层设计文档都对应一层测试活动**——需求对应验收测试用例，概要设计对应系统测试，详细设计对应集成测试，代码对应单元测试。

| 优点 | 缺点 |
|---|---|
| 测试不再是"事后补救"，而是与设计同步规划 | 仍然是串行、仍然难以拥抱变化 |
| 测试层级清晰，覆盖率有抓手 | 文档负担重，容易流于形式（写完没人看） |
| 汽车/医疗行业的功能安全标准（ISO 26262、IEC 62304）普遍采用 | 测试执行依然集中在后期，反馈慢 |

**对测试人员的意义**：V 模型是"测试左移"思想最早的工程化表达。今天 DevOps 里的测试分层（单测/接口/E2E），本质就是 V 模型左右两臂的自动化版本。车载、嵌入式行业至今仍是 **V 模型做流程骨架 + DevOps 做工具加速** 的混合形态（详见第五章 5.11）。

### 1.4 原型与增量模型

- **原型模型（Prototyping）**：先快速做一个能点的假界面/假流程，让客户"看到"再确认需求。分为抛弃型原型（只为验证需求，之后重写）和演化型原型（原型逐步长成产品）。
  - 优点：极大降低"需求理解偏差"风险；缺点：客户容易把原型当成成品，误判工期；抛弃型原型是纯浪费。
- **增量模型（Incremental）**：把系统拆成若干可独立交付的增量，每次交付一部分完整可用的功能（第一版只有登录，第二版加下单……）。
- **迭代模型（Iterative）**：先做一版粗糙但完整的系统，然后反复打磨每一部分。

实践中两者常混用，统称"迭代增量开发"。它已经具备了敏捷的雏形——**分批交付、每批都有反馈**。

### 1.5 敏捷：Scrum 与看板

2001 年 17 位软件人写下《敏捷宣言》，四条价值观：

> 个体和互动 **高于** 流程和工具；工作的软件 **高于** 详尽的文档；客户合作 **高于** 合同谈判；响应变化 **高于** 遵循计划。
> （右项也有价值，但左项更重要。）

敏捷是一族方法的总称，落地最多的是两个：

**Scrum（有节奏的框架）**

| 要素 | 内容 |
|---|---|
| 三个角色 | Product Owner（定优先级）、Scrum Master（保障流程）、开发团队（含测试，跨职能自组织） |
| 三个工件 | Product Backlog（需求池）、Sprint Backlog（本轮任务）、Increment（可用增量） |
| 五个事件 | Sprint（1~4 周固定周期）、Sprint 计划会、每日站会（15 分钟）、Sprint 评审会（演示）、回顾会（改进） |
| 核心约束 | Sprint 内不加需求、时间盒固定、每个 Sprint 结束必须产出**可工作**的软件 |

**看板（Kanban，看流动）**

- 一块板子（To Do / Doing / Done），任务卡片从左往右流
- 两个核心机制：**WIP 限制**（在制品数量上限，逼着团队"完成"而不是"开始"）、**可视化流动**（哪一列堆积就是瓶颈在哪）
- 没有固定迭代周期，持续流动，用**前置时间（Lead Time）**和**周期时间（Cycle Time）**度量效率

| 敏捷解决的问题 | 敏捷没解决的问题 |
|---|---|
| 需求变化难吸收 | **代码写完了，怎么发布到线上？** |
| 客户到最后才看到东西 | 开发说"我做完了"，运维说"这玩意儿部署不了" |
| 团队内部协作低效 | 测试环境要等两周才能搭好 |
| 缺陷发现太晚（部分） | 上线要停机窗口、要几十人手工操作 |

**这张右表，正是 DevOps 诞生的原因。** 敏捷把"开发内部"的节奏提上去了，但交付链条的下游（测试环境、构建、发布、运维）依然是瀑布式的手工操作——这就是所谓的"**敏捷孤岛**"。

### 1.6 DevOps：把敏捷延伸到运维和发布

- 2008 年，Patrick Debois 等人提出"敏捷基础设施"的困惑
- 2009 年，Flickr 的 John Allspaw 和 Paul Hammond 在 O'Reilly 会议上分享《10+ Deploys Per Day: Dev & Ops Cooperation at Flickr》，成为标志性事件
- 同年，第一届 **DevOpsDays** 在比利时根特举办，"DevOps"这个词由此诞生

DevOps 的定义可以浓缩为一句话：

> **让"写代码的人"和"跑代码的人"成为同一批人（或至少共担责任），并用自动化把从提交代码到线上运行的整条路径打通。**

它由三部分组成：

```mermaid
graph TD
    D["DevOps"] --> C["文化<br/>Culture"]
    D --> P["实践<br/>Practices"]
    D --> T["工具<br/>Tools"]
    C --> C1["共享责任 / 无指责复盘<br/>打破部门墙 / 度量驱动"]
    P --> P1["CI/CD / IaC 基础设施即代码<br/>自动化测试 / 可观测性 / 小批量发布"]
    T --> T1["Git / Jenkins / Docker / K8s<br/>Prometheus / Terraform"]
```

**顺序很重要：文化 → 实践 → 工具**。只买工具不改文化，结果是"用 Jenkins 跑手工流程"，除了多一台要维护的服务器，什么都没变（详见 2.6 误区）。

延伸概念：

| 名词 | 含义 |
|---|---|
| **DevSecOps** | 把安全扫描（SAST/SCA/镜像扫描）也内建进流水线，安全不再是上线前的一次性渗透测试 |
| **GitOps** | 以 Git 仓库作为生产环境状态的**唯一真相源**，Argo CD/Flux 持续比对 Git 与集群差异并自动同步；改配置 = 提 PR |
| **平台工程（Platform Engineering）** | DevOps 的演进：不再让每个业务团队各自搭一套，而是由平台团队提供**内部开发者平台（IDP）**，业务开发者自助点几下就能拿到环境、流水线、监控 |
| **NoOps** | 极端形态：Serverless + 全托管，业务团队几乎不感知运维（现实中很少能真正做到） |
| **AIOps** | 用机器学习做异常检测、根因定位、容量预测；以及"用 AI Agent 自动修流水线" |

### 1.7 各模式横向对比与选择

| 维度 | 瀑布 | V 模型 | 增量/迭代 | 敏捷 Scrum | 看板 | DevOps |
|---|---|---|---|---|---|---|
| 交付频率 | 一年 1~2 次 | 一年数次 | 数月一次 | 1~4 周一次 | 持续流动 | 每天多次 |
| 需求变更 | 极难 | 难 | 中 | 易 | 易 | 易 |
| 文档要求 | 极重 | 重 | 中 | 轻（够用即可） | 轻 | 轻 + **代码化文档**（README/IaC） |
| 测试介入时机 | 编码后 | 与设计同步 | 每增量末 | 迭代内并行 | 持续 | **提交即测（CI）** |
| 发布方式 | 停机大版本 | 停机大版本 | 分批 | 迭代末发布 | 随时 | 自动、灰度、可回滚 |
| 自动化要求 | 低 | 低~中 | 中 | 中 | 中 | **极高** |
| 典型行业 | 军工、政务 | 车载、医疗、航空 | 传统企业软件 | 互联网产品 | 运维、支持、产品 | 互联网、SaaS、云原生 |

**怎么选（决策树）：**

```
需求稳定吗？变化多吗？
 ├─ 极稳定 + 强合规（军工/整车控制器） → V 模型为主，DevOps 做工具加速
 ├─ 需求会变，但发布受硬件/门店/审核限制 → 敏捷 Scrum（迭代）+ 半自动发布流水线
 ├─ 互联网/Web/App，随时可发布 → 敏捷 + 完整 DevOps（CI/CD + 灰度 + 可观测）
 ├─ 运维/支持类工作，任务零散无节奏 → 看板（WIP 限制）
 └─ 一个人或小团队的副业项目 → 别搞流程，用 GitHub Actions + Vercel/Docker 就够，
                                重点是"每次 push 自动部署"这一条
```

> [!tip] 关键认知
> **这些模式不是互斥的替代品，而是可叠加的层次。** 现实中最常见的组合是：
> - 车载/嵌入式：**V 模型（流程与文档合规）+ 敏捷（迭代节奏）+ DevOps（编译测试自动化）**
> - 互联网：**Scrum（需求管理）+ DevOps（交付）+ 看板（日常运维与缺陷流动）**
>
> 判断一个团队"是不是 DevOps"，不要看它嘴上说什么，看三个数字：**多久发布一次、一次发布要几个人手工操作、线上出问题多久能恢复**。

### 1.8 AI 时代的新变量

2023 年后，AI 编码助手（Copilot / Claude Code / Cursor 等）正在改变开发模式的一个隐含假设：**"编码是最贵的环节"**。当编码成本大幅下降，瓶颈就向上游（需求是否清晰、架构是否合理）和下游（测试是否可信、发布是否安全）转移。

这带来的实际影响：

| 变化 | 对流程的影响 |
|---|---|
| 代码产出速度变快 | 评审和测试成为新瓶颈 → CI 门禁必须自动化，人工评审来不及 |
| 单人能做全栈 | 小团队更需要标准化的流水线模板，否则每个人一套土办法 |
| AI 生成的代码有隐性缺陷 | 静态扫描、单测覆盖率门禁、契约测试的价值上升 |
| AI Agent 能改流水线 | 流水线定义（YAML）必须可读、可版本化、可回滚——本身就是 GitOps 的前提 |

相关工具实践见 [[Vibe Coding工具使用介绍]] 与 [[Claude Code CLI和Claude Agent SDK]]。

---

## 二、DevOps 的特点、优势与代价

### 2.1 DevOps 的六个核心特点

**特点一：共享责任，打破"扔过墙"**

传统模式下的经典场景：开发写完代码，打个包扔到测试/运维那边，然后说"在我机器上是好的"。运维接手后发现依赖缺失、配置写死、日志没有、端口冲突——来回扯皮几天。

DevOps 的口号是 **"You build it, you run it"**（Amazon 的 Werner Vogels 提出）：谁开发的功能，谁负责它在生产环境的表现，包括半夜被告警叫醒。

**特点二：小批量、高频次**

| 批量大小 | 后果 |
|---|---|
| 一年一个大版本 | 一次合入几十万行变更，出问题定位困难，回滚代价巨大，全员加班 |
| 一天几十个小变更 | 每次改动小、风险低、定位快、回滚秒级 |

这是 DevOps 最反直觉但最核心的一点：**发布越频繁，发布越安全**。因为每次的"爆炸半径"变小了。

**特点三：自动化一切可自动化的**

流水线里不该有"某人手工登录服务器敲命令"这一步。凡是重复做两次以上的事，都该写成脚本；凡是脚本，都该进流水线。

自动化的对象包括：构建、测试、代码扫描、镜像打包、部署、环境搭建、配置下发、回滚、告警响应、扩容。

**特点四：不可变基础设施（Immutable Infrastructure）**

传统运维是"宠物模式"：一台服务器养几年，上面手工装了一堆东西，谁也不敢重启，它叫 `web-prod-03`。
DevOps 是"牲畜模式"：服务器/容器随时可以被销毁重建，**永远不 SSH 上去手工改配置**，所有变更通过"构建新镜像 → 替换旧实例"完成。

好处：环境完全可复现，"在我机器上是好的"这句话从根上消失。

**特点五：基础设施即代码（IaC）**

机房、网络、K8s 集群、数据库实例、监控告警规则——全部用代码（Terraform/Ansible/Helm/K8s YAML）描述，存进 Git，评审后自动应用。

```bash
# 传统方式：口头传承 + 一份过期的 Word 文档
# IaC 方式：环境定义就是代码，Git 历史就是变更记录
terraform plan      # 看看会发生什么变化（评审用）
terraform apply     # 应用变化
```

**特点六：可观测性与快速反馈**

- **Metrics（指标）**：QPS、延迟 P99、错误率、CPU/内存 —— Prometheus + Grafana
- **Logs（日志）**：结构化日志集中检索 —— Loki / ELK（详见 [[生产环境下的存储方案选择]] 第三章）
- **Traces（链路追踪）**：一个请求跨了 8 个服务，慢在哪一跳 —— Jaeger / SkyWalking
- **Events（事件）**：部署、扩容、告警、回滚 —— 和指标叠在同一时间轴上看，"这次抖动是不是因为刚才的发布"

**反馈速度是 DevOps 的生命线**：如果一次提交要 2 小时才能知道结果，开发者就会攒一大堆改动一起提，小批量就破产了。

### 2.2 怎么衡量：DORA 四指标与 CALMS

**DORA 四指标**（Google DevOps Research and Assessment 团队提出，业界公认标准）：

| 指标 | 定义 | 精英级水平 | 低效级水平 |
|---|---|---|---|
| **部署频率** Deployment Frequency | 多久成功发布一次到生产 | 按需，一天多次 | 每月~每半年 |
| **变更前置时间** Lead Time for Changes | 从提交代码到线上运行的耗时 | < 1 小时 | 1~6 个月 |
| **变更失败率** Change Failure Rate | 发布导致降级/需要修复的比例 | 0~15% | 46~60% |
| **恢复时间** Failed Deployment Recovery Time | 从故障到恢复服务的耗时 | < 1 小时 | 一周~一月 |

DORA 研究的重要结论：**前两个（速度）和后两个（稳定）不是对立的**——高效能的团队同时做到又快又稳。因为小批量 + 自动化测试 + 快速回滚，天然既快又稳。"为了稳定所以慢"往往是自动化不足的借口。

**CALMS 模型**（判断一个团队的 DevOps 成熟度）：

| 字母 | 含义 | 自查问题 |
|---|---|---|
| **C** Culture | 文化 | 出了故障，是找人背锅还是找流程漏洞？开发和运维会不会一起开复盘会？ |
| **A** Automation | 自动化 | 从提交到上线，有几个人工步骤？ |
| **L** Lean | 精益 | 有没有在制品堆积？价值流里最大的浪费是什么（等待？返工？） |
| **M** Measurement | 度量 | 能说出自己的 DORA 四指标数值吗？ |
| **S** Sharing | 分享 | 知识是集中在少数"英雄"脑子里，还是沉淀在文档/代码/工具中？ |

### 2.3 DevOps 的优势

| 优势 | 具体表现 | 背后的机制 |
|---|---|---|
| **交付速度快** | 需求到上线从天级降到小时级 | 消除等待（排队审批、手工部署、等环境） |
| **质量更高** | 缺陷在提交后 10 分钟内被发现，而非两周后 | CI 每次提交跑测试；左移让缺陷在源头拦截 |
| **故障恢复快** | MTTR 从"数小时"到"分钟级" | 可观测性快速定位 + 镜像一键回滚 + 灰度限制爆炸半径 |
| **环境一致** | 开发/测试/生产环境完全相同 | 容器镜像 + IaC，杜绝"环境差异导致的 bug" |
| **人力释放** | 运维从重复劳动中解放，去做平台和高价值工作 | 自动化替代手工 |
| **可追溯、可审计** | 每一行线上代码都能追到提交人、流水线记录、评审记录 | 一切变更走 Git + 流水线，天然留痕 |
| **降低个人依赖** | 关键人休假/离职，系统照样能发布 | 知识沉淀在流水线和代码里，而非某个人的脑子里 |
| **支持业务试验** | A/B 测试、Feature Flag，随时开关功能 | 部署与发布解耦 |

### 2.4 DevOps 的劣势与代价

**诚实地讲，DevOps 不是免费的。**

| 代价 | 说明 |
|---|---|
| **前期投入巨大** | 搭建工具链、改造老项目（加 Dockerfile、补单测、拆配置）、培训团队，通常要 3~6 个月才见效。这段时间产出是下降的 |
| **技术门槛提高** | 开发者要懂容器、网络、K8s、YAML；测试要会写代码、懂流水线；运维要会编程。**"纯点点点"的岗位会被淘汰** |
| **复杂度转移到平台** | 业务复杂度降了，但基础设施复杂度升了。K8s 本身就是一套需要专人维护的分布式系统 |
| **工具链本身成为风险点** | Jenkins 挂了全公司不能发布；Runner 资源不足导致流水线排队 2 小时；镜像仓库磁盘满了 |
| **可能加剧"开发即运维"的负担** | 如果只加责任不加工具，开发者会既写代码又救火，倦怠（burnout）率上升 |
| **对小团队是过度工程** | 3 个人的项目搭一套 K8s + ArgoCD + Prometheus + ELK，维护成本远超收益 |
| **组织阻力** | 部门墙、KPI 冲突（开发考核"功能数量"、运维考核"故障数量"→ 天然对立）、既得利益者抵触透明化 |
| **安全与合规挑战** | 频繁发布 + 自助部署，如果没有自动化的安全门禁，等于把风险放大几十倍 |

### 2.5 三个最常见的误区

**误区一：DevOps = 招一个"运维开发工程师"**

很多公司把 DevOps 理解成一个岗位，招一个人来"负责 DevOps"。结果这个人孤军奋战，既要维护 Jenkins 又要帮开发写 Dockerfile，成了"人肉流水线"。

> DevOps 是**组织级的协作方式变革**，一个人推不动。正确做法是：设立平台/效能团队**提供能力**，业务团队**使用并对自己的交付负责**。

**误区二：DevOps = 上了 Jenkins/GitLab CI**

装了 Jenkins，配了个任务，每次提交自动 `mvn package` 打个包放到服务器上——这不叫 DevOps，这叫"自动化编译"。

判断标准：如果**测试没有自动跑**、**部署还要人手工点**、**没有回滚方案**、**没有监控告警**，那只是把一条手工链条中的一环自动化了，整体效率提升有限（阿姆达尔定律：优化非瓶颈环节，整体不变快）。

**误区三：DevOps 了就不需要测试人员了**

恰恰相反。DevOps 把"手工执行测试"这件事自动化掉了，但**"设计测什么、怎么判断通过、如何度量质量"这些工作变多了**：

- 谁来定门禁标准（覆盖率阈值、性能基线、安全红线）？
- 谁来写和维护自动化用例（单测、接口、E2E）？
- 谁来治理 flaky 测试（随机失败的用例会让整条流水线失去公信力）？
- 谁来做线上质量监控和用户反馈分析？

**测试人员的工作从"执行"转向"设计与建设"，从"人肉"转向"工程"，需求是增加的**（详见第五章）。

### 2.6 什么团队适合搞 DevOps

| 场景 | 建议 | 理由 |
|---|---|---|
| 互联网产品、SaaS、Web/App 服务 | **强烈推荐，全面落地** | 发布无外部约束，收益最大 |
| 5~20 人的中小研发团队 | **推荐轻量版** | GitLab CI + Docker + 云主机即可，不要上 K8s |
| 车载/嵌入式/硬件相关 | **部分推荐** | 编译、静态检查、单元测试、HIL 自动化可以进 CI；但刷写实物、法规认证仍需线下环节 |
| 1~3 人的个人项目 | **推荐极简版** | GitHub Actions + 自动部署到 Vercel/云服务器，一个 YAML 文件搞定 |
| 强合规、需人工签字审批的行业（金融核心、医疗） | **可以做，但保留人工门禁** | 自动化到 staging，生产发布保留审批节点（合规要求），审批本身也走流水线记录 |
| 组织极度割裂、KPI 冲突严重的公司 | **先改组织再谈工具** | 否则工具只会成为新的扯皮焦点 |
| 遗留巨型单体、无任何测试、无版本控制 | **先补基础** | 顺序：Git → 能一键构建 → 冒烟测试 → 容器化 → 再谈 CI/CD |

---

## 三、DevOps 需要哪些平台工具，怎么搭建

### 3.1 工具链全景图

不要一上来就问"用 Jenkins 还是 GitLab CI"。先看清整条交付链路上**每一环要解决什么问题**，工具只是这些环节的填充物：

```mermaid
graph LR
    A["① 计划协作<br/>需求/缺陷/看板"] --> B["② 代码托管<br/>Git + 评审"]
    B --> C["③ 持续集成<br/>编译/测试/扫描"]
    C --> D["④ 制品管理<br/>镜像/包/依赖"]
    D --> E["⑤ 持续部署<br/>环境编排/发布"]
    E --> F["⑥ 运行时<br/>容器/K8s/虚机"]
    F --> G["⑦ 可观测<br/>指标/日志/链路/告警"]
    G -. 反馈 .-> A
    H["⑧ 安全<br/>SAST/SCA/镜像扫描/密钥"] -. 贯穿 .-> C
    H -. 贯穿 .-> D
    H -. 贯穿 .-> F
```

**每一环的候选工具总表：**

| 环节 | 开源/自建 | 商业/SaaS | 一句话点评 |
|---|---|---|---|
| ① 计划协作 | 禅道、Redmine、Taiga、OpenProject、**GitLab Issues** | Jira、TAPD、PingCode、Teambition、飞书项目 | 小团队用 GitLab Issues 就够，别单独装一套 |
| ② 代码托管 | **GitLab CE**、Gitea（极轻）、Gogs、Gerrit（强评审） | GitHub、Gitee、Bitbucket、Azure DevOps | 需要私有化+一体化 → GitLab CE；只要 Git → Gitea |
| ③ CI 引擎 | **GitLab CI**、Jenkins、Drone、Woodpecker、Tekton、Buildbot | GitHub Actions、云效、CODING、CircleCI、TeamCity | 已用 GitLab 就用 GitLab CI；需要复杂编排/老项目多 → Jenkins |
| ④ 制品仓库 | **Nexus 3**、JFrog Artifactory OSS、**Harbor**（镜像）、Registry | Artifactory Pro、云厂商制品库 | 镜像用 Harbor，Maven/npm/pypi 用 Nexus |
| ⑤ CD/GitOps | **Argo CD**、Flux CD、Ansible、Spinnaker | Octopus Deploy、Harness | K8s → Argo CD；传统虚机 → Ansible |
| ⑥ 运行时 | **Docker**、containerd、**Kubernetes**、K3s（轻量）、Nomad | 云托管 K8s（ACK/TKE/EKS/GKE）、Serverless | 10 人以下别自己搭 K8s，用 K3s 或云托管 |
| ⑦ 可观测 | **Prometheus + Grafana + Alertmanager**、Loki、Jaeger、SkyWalking、Zipkin、Elasticsearch | Datadog、New Relic、观测云、阿里云 ARMS | 开源组合最成熟；小团队可先用 Sentry + 云监控 |
| ⑧ 安全 | **SonarQube**、Trivy、Grype、Semgrep、Bandit、OWASP ZAP、Vault | Snyk、Checkmarx、Fortify、Veracode | Trivy 免费且好用，性价比最高 |
| 测试报告 | **Allure**、pytest-html、JUnit XML | TestRail、Xray | Allure 几乎是自动化测试报告事实标准 |

### 3.2 选型三条原则

1. **能用托管就不自建**：自建一套 GitLab + Harbor + Sonar + Prometheus，至少要吃掉 0.5 个人力做维护（升级、备份、磁盘、证书）。个人项目和小团队优先 GitHub Actions / 云效 / 云托管 K8s。
2. **一体化优于拼装**：GitLab 一个平台覆盖了 ②③⑤⑦（部分）⑧（部分），运维成本远低于 GitLab + Jenkins + Nexus + 独立监控四套系统。只有当某一环确实不够用时才拆开换（例如流水线编排极复杂 → Jenkins/Tekton）。
3. **先跑通最小闭环，再加环节**：MVP 只要"提交代码 → 自动测试 → 自动部署到测试环境"这一条线，其余（安全扫描、覆盖率门禁、金丝雀发布）后续迭代加。**工具链是长出来的，不是设计出来的。**

### 3.3 代码托管平台：GitLab CE 自建

**为什么选 GitLab CE（社区版，免费）**：它是唯一能把"代码托管 + CI/CD + 制品 + Issue + Wiki + 容器镜像仓库"装在一个包里的开源平台，私有化部署友好，特别适合内网/车企/政务环境。

```bash
# 方式一：Docker 部署（最快，适合评估和中小团队）
docker run -d --name gitlab --restart always \
  --hostname gitlab.example.com \
  -p 8929:8929 -p 2289:22 -p 8080:80 \
  -v /data/gitlab/config:/etc/gitlab \
  -v /data/gitlab/logs:/var/log/gitlab \
  -v /data/gitlab/data:/var/opt/gitlab \
  --shm-size=256m \
  gitlab/gitlab-ce:latest

# 首次启动后取初始 root 密码
docker exec -it gitlab grep 'Password:' /etc/gitlab/initial_root_password
```

**硬件建议**（GitLab CE 单机全量）：

| 团队规模 | CPU | 内存 | 磁盘 | 说明 |
|---|---|---|---|---|
| < 10 人 | 4 核 | 8 GB | 100 GB SSD | 可关掉 Prometheus/Grafana 内置组件省内存 |
| 10~50 人 | 8 核 | 16 GB | 500 GB SSD | Runner 必须独立机器，别和 GitLab 抢资源 |
| 50~200 人 | 16 核 | 32 GB | 1 TB+ | 考虑 PostgreSQL/Redis 外置 + 对象存储放附件与 LFS |

**关键配置**（`/etc/gitlab/gitlab.rb`）：

```ruby
external_url 'http://gitlab.example.com:8080'
gitlab_rails['time_zone'] = 'Asia/Shanghai'

# 内置监控组件按需关闭（小机器强烈建议关，能省 2~3 GB 内存）
prometheus_monitoring['enable'] = false

# 用外部对象存储放仓库附件/CI 制品（可选，规模化后再上）
# gitlab_rails['object_store']['enabled'] = true
```

```bash
gitlab-ctl reconfigure   # 使配置生效
gitlab-ctl status        # 查看各组件状态
```

**分支策略**（这是很多团队真正的第一道坎）：

| 策略 | 分支形态 | 适用 | 缺点 |
|---|---|---|---|
| **Git Flow** | `main` + `develop` + `feature/*` + `release/*` + `hotfix/*` | 有明确版本号的软件、车载、需要长期维护多版本 | 分支多、合并冲突频繁、**与持续集成天然冲突** |
| **GitHub Flow** | `main` + `feature/*`，PR 合并即发布 | Web 服务、SaaS | 需要可靠的自动化测试兜底 |
| **Trunk-Based（主干开发）** | 只有 `main`，小步提交，用 Feature Flag 隐藏未完成功能 | 真正的 DevOps/高频发布团队 | 对测试和特性开关要求最高 |
| **GitLab Flow** | `main` + 环境分支（`pre-prod`/`prod`）或版本分支 | 需要多环境晋升、多版本维护 | 环境分支容易变成"长期分支"，退化 |

> [!tip] 建议
> 从 **GitHub Flow** 起步（一个主干 + 短生命周期特性分支 + MR 评审 + 合并即触发流水线），特性分支**存活不超过 2~3 天**。分支活得越久，合并越痛苦，"持续集成"越假。

**必须开启的仓库保护规则：**

- `main` 分支设为 Protected：禁止直接 push，只能通过 Merge Request 合入
- MR 必须至少 1 人 Approve + 流水线通过（Pipelines must succeed）才允许合并
- 禁止 force push；开启 squash commit（保持主干历史整洁）
- 开启 CODEOWNERS（某些目录的改动必须指定人评审，如 `security/`、`infra/`）

### 3.4 注册 CI Runner

Runner 是真正干活的机器（拉代码、编译、跑测试、打镜像）。

```bash
# 单独一台机器上跑 Runner（Docker executor，最常用）
docker run -d --name gitlab-runner --restart always \
  -v /srv/gitlab-runner/config:/etc/gitlab-runner \
  -v /var/run/docker.sock:/var/run/docker.sock \
  gitlab/gitlab-runner:latest

# 注册（token 从 GitLab 项目 → Settings → CI/CD → Runners 获取）
docker exec -it gitlab-runner gitlab-runner register \
  --non-interactive \
  --url "http://gitlab.example.com:8080/" \
  --token "glrt-xxxxxxxx" \
  --executor "docker" \
  --docker-image "python:3.11-slim" \
  --docker-privileged \
  --docker-volumes "/var/run/docker.sock:/var/run/docker.sock" \
  --docker-volumes "/srv/cache:/cache" \
  --description "runner-01" \
  --tag-list "docker,linux" \
  --run-untagged="false"
```

**Runner 规划要点：**

| 要点 | 做法 |
|---|---|
| **并发数** | `config.toml` 里 `concurrent = 8`（单机同时跑 8 个 job），再按 CPU 核数调整；一个 job 至少给 1 核 2 GB |
| **按标签隔离** | 编译重型任务打 `build` 标签、跑 UI 自动化的打 `ui` 标签（需要接设备）、Windows 任务打 `windows` 标签 |
| **特权模式风险** | `--docker-privileged` 只在需要 Docker-in-Docker 打镜像时用；更安全的是挂载 `docker.sock` 或用 `kaniko`/`buildah` 免特权构建 |
| **缓存** | 挂载 `/cache` 卷 + `.gitlab-ci.yml` 里配 `cache:`，否则每次都要重装依赖，流水线会慢 3~5 倍 |
| **弹性** | 高峰期排队严重 → 用 `gitlab-runner` 的 autoscaler（对接云主机/K8s）自动扩缩 Runner |

### 3.5 制品与镜像仓库

**Harbor（镜像仓库）**——企业级 Docker Registry，带 RBAC、镜像扫描、复制、签名：

```yaml
# harbor.yml 关键配置
hostname: harbor.example.com
http:
  port: 80
https:
  port: 443
  certificate: /data/cert/harbor.crt
  private_key: /data/cert/harbor.key
database:
  password: "change_me"
data_volume: /data/harbor
# 内置 Trivy 扫描器，推镜像时自动扫漏洞
```

```bash
# 下载离线安装包后
tar xzf harbor-offline-installer-v2.x.x.tgz && cd harbor
cp harbor.yml.tmpl harbor.yml && vim harbor.yml
./prepare && ./install.sh --with-trivy    # 带漏洞扫描组件
```

**Nexus Repository（多格式制品仓库）**——同时做 Maven/npm/pypi/raw/docker 的**私服**和**代理缓存**：

```bash
docker run -d --name nexus --restart always -p 8081:8081 \
  -v /data/nexus:/nexus-data sonatype/nexus3:latest

# 初始 admin 密码
docker exec -it nexus cat /nexus-data/admin.password
```

它的两个核心用途常被忽略：

1. **代理仓库（proxy）**：缓存 PyPI/npm/Maven Central 的包。内网构建不再依赖外网，速度从分钟级降到秒级，也避免了"上游删包导致构建失败"（详见 [[各类镜像源（持续更新）]]）。
2. **托管仓库（hosted）**：存放自研的包（内部 SDK、公共库），业务项目直接 `pip install mycompany-sdk==1.2.0 -i http://nexus:8081/repository/pypi-hosted/simple`。

**镜像 Tag 规范**（避免 `latest` 灾难）：

```
harbor.example.com/项目/服务名:语义化版本或git短sha
✅ harbor.example.com/test-platform/api:1.4.2
✅ harbor.example.com/test-platform/api:main-a1b2c3d      # 分支+提交号，可追溯
✅ harbor.example.com/test-platform/api:1.4.2-20261013     # 版本+日期
❌ harbor.example.com/test-platform/api:latest            # 无法回滚、无法追溯、缓存陷阱
```

### 3.6 运行时：Docker、Compose、K8s、Ansible

| 层次 | 工具 | 什么时候用 |
|---|---|---|
| 单机容器 | **Docker** | 一切的基础；本地开发、CI 构建、单机部署 |
| 单机多容器编排 | **Docker Compose** | 单机部署一套完整应用（Web+DB+Redis+MQ）；也是搭 DevOps 平台本身的最佳方式 |
| 多机容器编排 | **Kubernetes / K3s** | 需要自动调度、自愈、滚动升级、弹性伸缩、多副本高可用时 |
| 配置管理与虚机部署 | **Ansible** | 目标环境不是容器（物理机、虚机、车载测试台架），或需要批量改配置、装软件 |
| 基础设施编排 | **Terraform** | 云资源的申请与销毁（VPC、K8s 集群、RDS、负载均衡）用代码描述 |

容器与镜像的完整概念、Dockerfile 写法见 [[容器化技术]]，这里只强调 DevOps 视角的三条纪律：

1. **镜像必须可复现**：同一个 commit 在任何时间、任何机器上构建出的镜像行为一致 → 基础镜像锁定版本号（`python:3.11.9-slim` 而非 `python:latest`）、依赖锁文件（`requirements.txt` 带 hash / `uv.lock` / `package-lock.json`）提交进仓库。
2. **配置外置**：镜像里不写死数据库地址、密钥、环境差异 → 通过环境变量 / 配置文件挂载 / K8s ConfigMap+Secret 注入（详见 [[conda+pip+uv管理python虚拟环境和三方库]] 里的环境隔离思路）。
3. **一个容器一个进程**：日志打到 stdout/stderr，不要写文件（K8s 才能采集），进程要能响应 SIGTERM 优雅退出。

### 3.7 可观测性栈

```mermaid
graph LR
    APP["应用 / 容器"] -->|"metrics"| P["Prometheus<br/>抓取与存储"]
    APP -->|"logs stdout"| L["Loki / Filebeat→ES"]
    APP -->|"traces"| J["Jaeger / Tempo"]
    APP -->|"errors"| S["Sentry"]
    P --> G["Grafana<br/>统一看板"]
    L --> G
    J --> G
    P --> AM["Alertmanager"]
    AM --> N["钉钉/企微/邮件/短信"]
```

一套最小可用的开源监控栈（Docker Compose 一键起）：

```yaml
services:
  prometheus:
    image: prom/prometheus:v2.53.0
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prom-data:/prometheus
    ports: ["9090:9090"]
  grafana:
    image: grafana/grafana:11.1.0
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=change_me
    volumes: ["grafana-data:/var/lib/grafana"]
    ports: ["3000:3000"]
  alertmanager:
    image: prom/alertmanager:v0.27.0
    ports: ["9093:9093"]
  loki:
    image: grafana/loki:3.1.0
    ports: ["3100:3100"]
  promtail:
    image: grafana/promtail:3.1.0
    volumes:
      - /var/log:/var/log:ro
      - ./promtail.yml:/etc/promtail/promtail.yml
volumes:
  prom-data:
  grafana-data:
```

**告警规则的设计原则**（比工具本身更重要）：

- **只对"需要人立刻行动"的事告警**，否则告警疲劳 = 没有告警
- 分级：P0（服务不可用，打电话）、P1（性能严重降级，即时消息）、P2（趋势异常，日报）
- 面向症状而非原因：告"用户下单失败率 > 1%"，而不是告"某台机器 CPU > 80%"
- 每条告警必须挂 **Runbook 链接**（这条告警该怎么处理，一步步写清楚）

### 3.8 实战：从零搭一套最小可用 DevOps 平台

**阶段划分（按团队规模演进，不要一步到位）**：

| 阶段 | 团队规模 | 组件 | 硬件 | 能力 |
|---|---|---|---|---|
| **L0 起步** | 1~5 人 | Gitea/GitHub + 一个 shell 脚本部署 | 1 台 2C4G | 代码有版本、能一键部署 |
| **L1 最小闭环** | 5~20 人 | **GitLab CE + 1 Runner + Harbor + Docker Compose 部署** | GitLab 8C16G + Runner 8C16G | 提交自动测试、自动构建镜像、自动部署到测试环境 |
| **L2 质量与可观测** | 20~80 人 | + SonarQube + Nexus + Prometheus/Grafana/Loki + Allure + 生产环境手动审批门禁 | 再加 2~3 台 | 有质量门禁、有监控告警、有测试报告 |
| **L3 云原生** | 80+ 人 / 多团队 | + K8s（或云托管）+ Argo CD（GitOps）+ Vault + Trivy 门禁 + 金丝雀发布 | K8s 集群 3 master + N worker | 多环境自动晋升、灰度发布、平台自助化 |

**L1 的完整部署清单**（一台机器上用 Compose 拉起平台自身）：

```yaml
# devops-platform/docker-compose.yml
services:
  gitlab:
    image: gitlab/gitlab-ce:17.3.0-ce.0     # 锁定版本，别用 latest
    hostname: gitlab.corp.local
    ports: ["8080:80", "2289:22"]
    environment:
      GITLAB_OMNIBUS_CONFIG: |
        external_url 'http://gitlab.corp.local:8080'
        gitlab_rails['time_zone'] = 'Asia/Shanghai'
        prometheus_monitoring['enable'] = false
        registry_external_url 'http://harbor.corp.local'
    volumes:
      - /data/gitlab/config:/etc/gitlab
      - /data/gitlab/logs:/var/log/gitlab
      - /data/gitlab/data:/var/opt/gitlab
    shm_size: 256m

  harbor:
    image: goharbor/harbor-portal:v2.11.0   # 实际用官方 install.sh 安装，此处示意
    ports: ["443:443"]

  sonarqube:
    image: sonarqube:lts-community
    ports: ["9000:9000"]
    environment:
      SONAR_JDBC_URL: jdbc:postgresql://sonar-db:5432/sonar
      SONAR_JDBC_USERNAME: sonar
      SONAR_JDBC_PASSWORD: sonar_pwd
    volumes:
      - sonar-data:/opt/sonarqube/data
    depends_on: [sonar-db]
    # SonarQube 要求宿主 vm.max_map_count >= 524288
    # sysctl -w vm.max_map_count=524288

  sonar-db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: sonar
      POSTGRES_PASSWORD: sonar_pwd
      POSTGRES_DB: sonar
    volumes: [sonar-db-data:/var/lib/postgresql/data]

  runner:
    image: gitlab/gitlab-runner:v17.3.0
    volumes:
      - /data/runner/config:/etc/gitlab-runner
      - /var/run/docker.sock:/var/run/docker.sock
      - /data/runner/cache:/cache

volumes:
  sonar-data:
  sonar-db-data:
```

**部署顺序与验证（每步都要验证，不要一路狂奔）：**

```bash
# 1. 起 GitLab，等它 ready（约 3~5 分钟）
docker compose up -d gitlab
until curl -sf http://localhost:8080/-/readiness; do sleep 10; done   # 轮询就绪

# 2. 改 root 密码 → 建 Group → 建 Project → 导入一个现有仓库
git clone http://gitlab.corp.local:8080/test-platform/api.git

# 3. 注册 Runner，并在项目里跑一个 hello 流水线验证
#    .gitlab-ci.yml 只写一个 job：echo + python --version
#    流水线绿了，才继续下一步（这一步失败最常见：docker.sock 权限、网络不通、tag 不匹配）

# 4. 起 Harbor，验证推拉镜像
docker login harbor.corp.local -u admin
docker tag busybox harbor.corp.local/library/busybox:t1 && docker push harbor.corp.local/library/busybox:t1

# 5. 起 SonarQube，在项目里加 sonar-scanner job，验证能看到扫描结果

# 6. 最后再写真正的多阶段流水线（见第四章）
```

### 3.9 自建 vs 云托管 vs 混合

| 方案 | 代表 | 优点 | 缺点 | 适合 |
|---|---|---|---|---|
| **纯自建** | GitLab CE + Jenkins + Harbor 装在自有机房 | 数据完全可控、无外网依赖、长期成本低 | 需要专人运维；升级、备份、高可用都得自己做 | 内网/合规行业（车企、金融、政务） |
| **纯 SaaS** | GitHub + Actions + Docker Hub + Vercel | 零运维、开箱即用、生态最好 | 数据在第三方；私有化难；大规模后按分钟计费很贵 | 个人项目、创业团队、开源项目 |
| **云托管** | 云效/CODING/ACK+云效流水线、EKS+CodePipeline | 免运维且能私有网络、弹性伸缩 | 厂商锁定、迁移成本高 | 中小团队上云后 |
| **混合（最常见）** | 代码+CI 自建，制品放云 OSS，K8s 用云托管，监控用云监控 | 关键数据自控 + 重活外包 | 网络打通和权限管理变复杂 | 中大型团队 |

**三个必须警惕的坑**（与 [[生产环境下的存储方案选择]] 第六章一致）：

1. **磁盘**：CI 制品、Docker 镜像、构建缓存是磁盘杀手。Harbor/Nexus 必须配**保留策略**（每个仓库只留最近 20 个 tag，30 天后清理），否则半年后磁盘爆满、流水线集体失败。
2. **备份**：GitLab 的仓库数据、CI 变量（密钥）、Harbor 的镜像、SonarQube 的规则配置——都要有定时备份并**演练过恢复**。没演练过的备份等于没有备份。
3. **单点**：一台机器跑 GitLab + Runner + Harbor + Sonar，磁盘一坏全公司停摆。至少把 Runner 和平台分离，平台做定时快照。

### 3.10 平台搭建避坑速查

| 症状 | 原因 | 解法 |
|---|---|---|
| GitLab 起不来/极慢 | 内存不足（<8G）或内置 Prometheus 抢占资源 | `prometheus_monitoring['enable'] = false`，加 swap，最低 8G |
| Runner 一直 pending | tag 不匹配 / runner 未授权跑该项目 / `run_untagged=false` 而 job 没写 tags | 检查 `.gitlab-ci.yml` 的 `tags:` 与注册时的 `--tag-list` 一致 |
| job 里 `docker build` 报权限错 | 没挂 `docker.sock` 或没开 privileged | 挂载 sock（注意安全）或改用 kaniko 免特权构建 |
| 每次构建都重装依赖，慢得离谱 | 没配缓存 | `cache: { key: ${CI_COMMIT_REF_SLUG}, paths: [.venv/, node_modules/] }` + Runner 挂载 `/cache` |
| 内网拉不到 PyPI/npm 包 | 没走私服代理 | Nexus 建 proxy 仓库 + 项目里配 `PIP_INDEX_URL` 指向内网 |
| 镜像仓库磁盘爆了 | 没配清理策略 | Harbor 配 Retention Policy + 定时 GC；Nexus 配 Cleanup Policy |
| SonarQube 启动报 `max virtual memory areas` | 内核参数 | `sysctl -w vm.max_map_count=524288` 并写入 `/etc/sysctl.conf` |
| 流水线里连不上数据库/K8s | Runner 网络隔离或 DNS 不通 | 用 `extra_hosts` / 内网 DNS / 把 Runner 放进同一 Docker 网络或 K8s 命名空间 |

---

## 四、CI/CD 流水线是什么，怎么构建

### 4.1 三个词先分清：CI、CD、CD

这三个字母的歧义是新手最大的困惑源，一次说清：

| 缩写 | 全称 | 做什么 | 终点在哪 |
|---|---|---|---|
| **CI** | Continuous **Integration**（持续集成） | 每次提交自动**编译 + 跑测试 + 代码扫描**，尽快发现"我的改动和别人冲突/破坏了功能" | 产出一个**通过验证的制品**（jar/镜像/包） |
| **CD** | Continuous **Delivery**（持续交付） | 把制品自动部署到测试/预发环境，保证**任何时刻都有一个"可发布"的版本** | 停在"生产环境按钮"前，**上线需要人点一下** |
| **CD** | Continuous **Deployment**（持续部署） | 连生产发布也自动化，通过所有门禁后直接上线 | 直达生产，**无人工干预** |

```mermaid
graph LR
    C["git commit / push"] --> B["Build 编译"]
    B --> T["Test 测试"]
    T --> S["Scan 扫描"]
    S --> P["Package 打包制品"]
    P --> D1["Deploy DEV"]
    D1 --> D2["Deploy STAGING 预发"]
    D2 --> Q{"质量门禁<br/>全部通过?"}
    Q -->|"是"| M{"人工审批<br/>（持续交付）"}
    Q -->|"否"| F["流水线失败<br/>阻断 + 通知"]
    M -->|"批准"| D3["Deploy PROD"]
    Q -->|"持续部署：跳过审批"| D3
    D3 --> O["监控观察"]
    O -. 异常自动回滚 .-> D3
```

**核心心法**：CI 保证"**代码是对的**"，持续交付保证"**随时能发**"，持续部署保证"**发了也没事**"。绝大多数团队做到前两层就是巨大成功，第三层需要极强的自动化测试覆盖 + 灰度发布 + 快速回滚能力作支撑。

### 4.2 为什么需要流水线：一次"手工发布"的账单

设想没有流水线时，一次上线要做什么：

```
1. 开发本机编译，打个 jar/zip                          （5 分钟，可能忘了合最新代码）
2. 手工 scp 到测试服务器                                （3 分钟）
3. 手工停服务、备份旧包、替换、改配置、启动              （10 分钟，容易改错配置）
4. 测试同学手工跑一遍核心用例                            （60 分钟）
5. 出问题 → 回滚 → 重来一遍 2~4                          （30 分钟）
6. 生产发布走同样的 2~3，还要挑夜里低峰、多人在线盯着      （2 小时 + 全员加班）
```

一次发布 ≈ 半天人力 + 一次夜间窗口 + 高度依赖"那个熟悉流程的人"。而**手工步骤越多，出错概率越高**（每一步 95% 正确率，8 步串起来只剩 66%）。

流水线把这些变成：`git push` → 等 10 分钟 → 收到通知"已部署到预发，报告在这里"。**人的角色从"操作员"变成"决策者"**（只在门禁不过或审批节点介入）。

### 4.3 一条完整流水线包含哪些阶段

| 阶段 | 做什么 | 常用工具 | 失败策略 |
|---|---|---|---|
| **0. 准备** | 拉代码、还原缓存、装依赖 | git、Runner cache、Nexus 代理 | 快速失败 |
| **1. 构建 Build** | 编译、转译、打包 | Maven/Gradle、npm/pnpm、go build、tsc、uv | 必须失败即停 |
| **2. 静态检查 Lint** | 代码风格、类型检查 | ESLint/Prettier、Ruff/Black/mypy、Checkstyle、golangci-lint | 建议阻断（或先警告后阻断） |
| **3. 安全扫描 SAST/SCA** | 源码漏洞、依赖 CVE、密钥泄露 | SonarQube、Semgrep、Trivy、Dependency-Check、gitleaks | 高危阻断，中低危告警 |
| **4. 单元测试** | 函数/类级别，快、无外部依赖 | pytest/JUnit/jest/go test | **必须阻断**，覆盖率设阈值 |
| **5. 构建制品** | 打 Docker 镜像并推仓库 | docker build/kaniko/buildah + Harbor | 阻断 |
| **6. 镜像扫描** | 扫基础镜像与依赖层漏洞 | Trivy、Grype、Harbor 内置扫描 | 阻断（可设白名单） |
| **7. 集成/接口测试** | 起依赖服务，跑接口用例 | pytest + requests、RestAssured、Postman/Newman、Allure | 阻断 |
| **8. 部署测试环境** | 自动部署到 DEV/TEST | docker compose、kubectl、Ansible、Helm | 阻断 |
| **9. E2E / UI 自动化** | 端到端主流程 | Playwright、Selenium、Cypress、Appium/uiautomator2 | 阻断（flaky 用例要先治理） |
| **10. 性能测试** | 压测关键接口，对比基线 | JMeter、Locust、k6、Gatling | 阻断或告警（按基线偏差） |
| **11. 部署预发 STAGING** | 用与生产**完全相同**的镜像和流程 | 同上 | 阻断 |
| **12. 人工审批** | 变更评审、发布窗口确认 | GitLab manual job、Jenkins input、Argo CD sync window | 可选 |
| **13. 部署生产** | 滚动/蓝绿/金丝雀发布 | K8s rolling update、Argo Rollouts、Ingress 权重 | 阻断 + 自动回滚 |
| **14. 发布后验证** | 冒烟测试、健康检查、指标观察 | curl/pytest smoke、Prometheus 告警静默期 | 失败自动回滚 |

**分层测试模型（测试金字塔）决定了各阶段的时间预算：**

```
        /\        E2E/UI（少量，慢，脆）    ~10%   夜间跑或预发跑
       /  \       集成/接口测试（适量）      ~20%   每次合并主干跑
      /    \      单元测试（大量，快，稳）   ~70%   每次提交都跑
     /______\
```

> [!tip] 时间预算是流水线设计的硬约束
> 开发者愿意等的极限大约是 **10 分钟**。所以：
> - MR 触发的流水线只跑"快而准"的：lint + 单测 + 构建 + 镜像扫描 + 冒烟接口（目标 < 10 分钟）
> - 合并到主干后跑全量：+ 集成测试 + E2E（可以 30 分钟，反正是异步的）
> - 每天凌晨跑重量级：性能压测、全量回归、混沌测试
>
> **流水线太慢 = 大家绕过流水线**，这是最常见也最致命的腐化路径。

### 4.4 触发方式与分支策略的配合

| 触发时机 | GitLab CI 写法 | Jenkins 写法 | 跑什么 |
|---|---|---|---|
| 提交特性分支 / 提 MR | `rules: - if: $CI_PIPELINE_SOURCE == "merge_request_event"` | Multibranch + `when { changes }` | 快速门禁（lint+单测+构建） |
| 合并到主干 | `if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH` | `when { branch 'main' }` | 全量测试 + 打正式镜像 + 部署 DEV |
| 打 tag（发版） | `if: $CI_COMMIT_TAG` | `when { tag 'v*' }` | 发版制品 + 部署 STAGING + 通知审批 |
| 定时 | `if: $CI_PIPELINE_SOURCE == "schedule"` | cron `H 2 * * *` | 夜间全量回归、性能、依赖漏洞扫描 |
| 手工 | `when: manual` | `input` step | 生产发布、破坏性操作 |
| 外部 API/上游触发 | Pipeline trigger token | `build job:` / Remote API | 多仓库联动（改了 SDK → 触发下游服务重测） |

### 4.5 实战一：GitLab CI 完整示例（Python + FastAPI 服务）

以一个典型的后端服务为例，给出**可直接改用**的 `.gitlab-ci.yml`：

```yaml
# ============ 全局定义 ============
variables:
  PYTHON_VERSION: "3.11"
  HARBOR: "harbor.corp.local"
  IMAGE: "$HARBOR/test-platform/api"
  # 依赖走内网 Nexus 代理，速度快且不受外网波动影响
  PIP_INDEX_URL: "http://nexus.corp.local:8081/repository/pypi-proxy/simple"
  PIP_TRUSTED_HOST: "nexus.corp.local"
  # 镜像 tag 用 git 短 sha，保证可追溯、不重复
  IMAGE_TAG: "$CI_COMMIT_SHORT_SHA"

default:
  tags: [docker, linux]          # 对应 Runner 注册时的 tag
  interruptible: true            # 同分支有新提交时自动取消旧流水线，省 Runner

# Python 类 job 的公共模板：镜像 + 缓存 + 装依赖
# 注意：不要把这些写进 default，否则打镜像/扫描/部署这些非 Python 的 job 也会去装依赖并报错
.python:
  image: python:${PYTHON_VERSION}-slim
  cache:
    key:
      files: [requirements.txt]  # 以 lock 文件内容做 key，依赖没变就复用缓存
    paths: [.venv/]
  before_script:
    - python -m venv .venv
    - . .venv/bin/activate
    - pip install -U pip uv
    - uv pip install -r requirements.txt -r requirements-dev.txt

# ============ 阶段划分 ============
stages: [lint, test, build, scan, deploy-dev, integration, deploy-staging, e2e, release]

# ---------- 阶段1：静态检查 ----------
lint:
  stage: lint
  extends: .python
  script:
    - ruff check .                       # 代码风格 + 常见错误
    - ruff format --check .              # 格式检查
    - mypy app/ --ignore-missing-imports # 类型检查
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# ---------- 阶段2：单元测试（带覆盖率门禁）----------
unit-test:
  stage: test
  extends: .python
  script:
    - pytest tests/unit -n auto
        --cov=app --cov-report=term-missing
        --cov-report=xml:coverage.xml
        --junitxml=report.xml
  coverage: '/TOTAL.*\s+(\d+%)/'         # GitLab 从日志里抓覆盖率显示在 MR 上
  artifacts:
    when: always
    reports:
      junit: report.xml                  # MR 页面直接显示失败用例
      coverage_report:
        coverage_format: cobertura
        path: coverage.xml               # MR diff 上直接标出未覆盖行
    paths: [coverage.xml]
    expire_in: 1 week
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# ---------- 阶段3：构建镜像 ----------
build-image:
  stage: build
  image: docker:27
  services: [docker:27-dind]             # Docker-in-Docker；更安全可用 kaniko
  variables: { DOCKER_TLS_CERTDIR: "/certs" }
  before_script:
    - echo "$HARBOR_PASSWORD" | docker login $HARBOR -u "$HARBOR_USER" --password-stdin
  script:
    - docker build
        --build-arg GIT_SHA=$CI_COMMIT_SHORT_SHA
        -t $IMAGE:$IMAGE_TAG
        -t $IMAGE:$CI_COMMIT_REF_SLUG .
    - docker push $IMAGE:$IMAGE_TAG
    - docker push $IMAGE:$CI_COMMIT_REF_SLUG
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_COMMIT_TAG

# ---------- 阶段4：镜像漏洞扫描 ----------
trivy-scan:
  stage: scan
  image:
    name: aquasec/trivy:latest
    entrypoint: [""]
  script:
    - trivy image --exit-code 0 --severity LOW,MEDIUM $IMAGE:$IMAGE_TAG
    - trivy image --exit-code 1 --severity HIGH,CRITICAL
        --ignore-unfixed $IMAGE:$IMAGE_TAG     # 高危且可修复 → 阻断流水线
  allow_failure: false
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

sonarqube:
  stage: scan
  image: sonarsource/sonar-scanner-cli:5
  variables: { SONAR_USER_HOME: "${CI_PROJECT_DIR}/.sonar" }
  cache: { key: sonar, paths: [.sonar/cache] }
  script:
    - sonar-scanner
        -Dsonar.host.url=http://sonar.corp.local:9000
        -Dsonar.login=$SONAR_TOKEN
        -Dsonar.projectKey=$CI_PROJECT_NAME
        -Dsonar.sources=app
        -Dsonar.tests=tests
        -Dsonar.python.coverage.reportPaths=coverage.xml
        -Dsonar.qualitygate.wait=true          # 等质量门禁结果，不过则失败
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# ---------- 阶段5：部署到 DEV ----------
deploy-dev:
  stage: deploy-dev
  image: alpine:3.20
  before_script:
    - apk add --no-cache openssh-client
    - eval $(ssh-agent -s) && echo "$SSH_PRIVATE_KEY" | ssh-add -
  script:
    - ssh -o StrictHostKeyChecking=no deploy@dev.corp.local
        "cd /srv/api &&
         IMAGE=$IMAGE:$IMAGE_TAG docker compose pull &&
         docker compose up -d &&
         sleep 5 && curl -fsS http://localhost:8000/healthz"
  environment:
    name: dev
    url: http://dev-api.corp.local
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# ---------- 阶段6：接口/集成测试（对 DEV 环境跑）----------
api-test:
  stage: integration
  extends: .python
  script:
    - pytest tests/api -v --base-url=http://dev-api.corp.local
        --alluredir=allure-results
  artifacts:
    when: always
    paths: [allure-results]
    expire_in: 1 week
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# ---------- 阶段7：部署预发（同镜像晋升，不重新构建）----------
deploy-staging:
  stage: deploy-staging
  extends: deploy-dev
  script:
    - ssh deploy@staging.corp.local
        "cd /srv/api && IMAGE=$IMAGE:$IMAGE_TAG docker compose up -d"
  environment: { name: staging, url: http://staging-api.corp.local }
  rules:
    - if: $CI_COMMIT_TAG            # 只有发版 tag 才进预发
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual                  # 主干上也允许手动触发，便于验证

# ---------- 阶段8：E2E / UI 自动化 ----------
e2e-test:
  stage: e2e
  image: mcr.microsoft.com/playwright:v1.47.0-jammy
  tags: [docker, ui]
  cache: []
  before_script: []
  script:
    - npm ci
    - npx playwright test --reporter=html
  artifacts:
    when: on_failure
    paths: [playwright-report/, test-results/]   # 失败时留截图和视频
    expire_in: 1 week
  rules:
    - if: $CI_COMMIT_TAG
    - if: $CI_PIPELINE_SOURCE == "schedule"      # 夜间全量

# ---------- 阶段9：生产发布（人工门禁 + 可回滚）----------
deploy-prod:
  stage: release
  extends: deploy-dev              # 复用 alpine 镜像 + ssh-agent 初始化
  when: manual                     # 关键：人工点击确认
  allow_failure: false
  script:
    - ssh deploy@prod.corp.local
        "cd /srv/api &&
         docker compose pull &&
         docker tag $IMAGE:$IMAGE_TAG $IMAGE:prod-stable &&
         docker compose up -d --remove-orphans &&
         curl -fsS http://localhost:8000/healthz"
  environment:
    name: production
    url: https://api.corp.local
  rules:
    - if: $CI_COMMIT_TAG
      when: manual

rollback-prod:
  stage: release
  extends: deploy-dev
  when: manual
  script:
    # 回滚 = 部署上一个已知良好的 tag（所以要保留历史镜像，别急着清理）
    # LAST_GOOD_TAG 由发布流程记录，或用 prod-stable 的上一个版本
    - ssh deploy@prod.corp.local
        "cd /srv/api && IMAGE=$IMAGE:$LAST_GOOD_TAG docker compose up -d &&
         curl -fsS http://localhost:8000/healthz"
  environment: { name: production }
  rules:
    - if: $CI_COMMIT_TAG
      when: manual
```

> [!note] 关于 `on_stop` 与环境清理
> `environment.on_stop` 主要用于**临时环境**（如 Review Apps）在 MR 关闭后自动销毁。生产环境是常驻的，回滚更适合用独立的 `manual` job（如上），而不是 `on_stop`。上面 deploy-prod 去掉了 `on_stop`，回滚走显式的 rollback-prod 手动触发。

**这份 YAML 里最值得学的 7 个设计：**

1. **`extends` 抽取公共模板**：`.python`（镜像+缓存+装依赖）和 `deploy-dev`（alpine+ssh）被多个 job 复用，避免重复，也避免把 Python 依赖误加到打镜像/部署的 job 上。
2. **制品只构建一次**：镜像在 `build` 阶段打好并推到 Harbor，后续所有环境都用同一个 `$IMAGE_TAG`，**绝不在生产环境重新编译**——否则"测试过的和上线的不是同一个东西"。
3. **`rules` 区分触发场景**：MR 只跑快门禁，主干跑全量，tag 走发版，schedule 跑夜间。
4. **`artifacts.reports.junit` + `coverage_report`**：测试失败直接在 MR 页面显示是哪条用例挂了、哪些行没覆盖，不用点进日志翻。
5. **`interruptible: true`**：同分支连续 push 时自动取消旧流水线，省 Runner 资源。
6. **密钥走 CI/CD Variables**（Settings → CI/CD → Variables，勾 Masked + Protected），**永远不写进 YAML 或代码**。
7. **生产 job 设 `when: manual` + 独立回滚 job**：这是"持续交付"而非"持续部署"的分界点，且回滚路径事先写好、随时可点。

**配套的 Dockerfile（多阶段构建，镜像更小更安全）：**

```dockerfile
# ---- 构建阶段 ----
FROM python:3.11.9-slim AS builder
WORKDIR /app
ENV PIP_INDEX_URL=http://nexus.corp.local:8081/repository/pypi-proxy/simple
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# ---- 运行阶段 ----
FROM python:3.11.9-slim
ARG GIT_SHA=unknown
LABEL org.opencontainers.image.revision=$GIT_SHA
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY --from=builder /root/.local /home/app/.local
ENV PATH=/home/app/.local/bin:$PATH
COPY app ./app
# 用非 root 用户运行（安全基线）
RUN useradd -m -u 1000 app && chown -R app /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c \
  "import urllib.request;urllib.request.urlopen('http://localhost:8000/healthz')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 4.6 实战二：Jenkins 声明式流水线（Jenkinsfile）

Jenkins 的优势是**插件生态无敌、可编排任意复杂流程**（多仓库、多分支并行、审批链、跨平台节点），劣势是自身维护成本高、DSL 学习曲线陡。用 **Pipeline as Code**（Jenkinsfile 存进代码仓库）才能发挥它：

```groovy
pipeline {
    // 顶层指定一个 agent：所有 stage 共享同一个工作区（workspace）
    // 这样 Checkout 下来的代码，后续 Build/Test/Package 才能直接用
    // （若各 stage 用 agent none + 各自 label，工作区互不相通，是新手高频坑）
    agent { label 'docker' }

    environment {
        HARBOR = 'harbor.corp.local'
        IMAGE  = "${HARBOR}/test-platform/api"
        TAG    = "${env.BUILD_NUMBER}-${env.GIT_COMMIT?.take(7)}"
    }

    options {
        timestamps()
        disableConcurrentBuilds()                  // 同分支不并发，避免部署打架
        timeout(time: 30, unit: 'MINUTES')         // 超时兜底，别让僵尸任务占资源
        buildDiscarder(logRotator(numToKeepStr: '30'))
    }

    // 参数化：支持指定分支、是否跳过测试、是否发布生产
    parameters {
        string(name: 'BRANCH', defaultValue: 'main', description: '构建分支')
        booleanParam(name: 'SKIP_TESTS', defaultValue: false)
        booleanParam(name: 'DEPLOY_PROD', defaultValue: false)
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: params.BRANCH,
                    url: 'http://gitlab.corp.local/test-platform/api.git',
                    credentialsId: 'gitlab-token'
            }
        }

        stage('Build & Test') {
            when { expression { !params.SKIP_TESTS } }
            steps {
                sh '''
                    python -m venv .venv && . .venv/bin/activate
                    pip install -r requirements.txt -r requirements-dev.txt
                    ruff check .
                    pytest tests/unit --cov=app --cov-report=xml --cov-report=term \
                           --junitxml=report.xml
                '''
            }
            post {
                always {
                    junit 'report.xml'                          // 测试结果可视化
                    publishHTML(target: [reportDir: 'htmlcov', reportFiles: 'index.html',
                                         reportName: 'Coverage Report', allowMissing: true])
                }
            }
        }

        // 质量门禁：覆盖率不达标就不许发生产（放在打包之前，早失败）
        stage('Quality Gate') {
            when { expression { !params.SKIP_TESTS } }
            steps {
                script {
                    def cov = sh(script: ". .venv/bin/activate && coverage report | tail -1 | awk '{print \$NF}' | tr -d '%'",
                                 returnStdout: true).trim().toInteger()
                    if (cov < 70) { error "单元测试覆盖率 ${cov}% < 70%，禁止发布" }
                }
            }
        }

        // 并行：镜像构建和安全扫描互不依赖，并行省时间（共享同一工作区）
        stage('Package & Scan') {
            parallel {
                stage('Build Image') {
                    steps {
                        withCredentials([usernamePassword(credentialsId: 'harbor-auth',
                                                          usernameVariable: 'U', passwordVariable: 'P')]) {
                            sh '''
                                echo "$P" | docker login $HARBOR -u "$U" --password-stdin
                                docker build -t $IMAGE:$TAG .
                                docker push $IMAGE:$TAG
                            '''
                        }
                    }
                }
                stage('SAST + Dependency Scan') {
                    steps {
                        sh 'trivy fs --exit-code 1 --severity HIGH,CRITICAL .'
                    }
                }
            }
        }

        // 部署：从当前节点用 SSH 推到目标机（无需切换 agent，避免工作区问题）
        stage('Deploy to DEV') {
            steps {
                sshagent(['deploy-ssh-key']) {
                    sh 'ssh -o StrictHostKeyChecking=no deploy@dev.corp.local "cd /srv/api && IMAGE=$IMAGE:$TAG docker compose pull && docker compose up -d"'
                }
            }
            post { success { echo "DEV 已更新：http://dev-api.corp.local" } }
        }

        stage('API Test') {
            steps {
                sh '. .venv/bin/activate && pytest tests/api --base-url=http://dev-api.corp.local --alluredir=allure'
            }
            post { always { allure includeProperties: false, results: [[path: 'allure']] } }
        }

        stage('Deploy to PROD') {
            // 用 params.BRANCH 判断（BRANCH_NAME 仅在 Multibranch Pipeline 中自动存在）
            when { expression { params.DEPLOY_PROD && params.BRANCH == 'main' } }
            steps {
                // 人工审批 + 超时自动取消
                timeout(time: 24, unit: 'HOURS') {
                    input message: "确认发布 $IMAGE:$TAG 到生产环境？",
                          ok: '发布', submitter: 'release-manager,tech-lead'
                }
                sshagent(['deploy-ssh-key']) {
                    sh 'ssh deploy@prod.corp.local "cd /srv/api && IMAGE=$IMAGE:$TAG docker compose pull && docker compose up -d"'
                }
            }
            post {
                failure {
                    sshagent(['deploy-ssh-key']) {
                        sh 'ssh deploy@prod.corp.local "cd /srv/api && IMAGE=$IMAGE:$LAST_GOOD_TAG docker compose up -d"'
                    }
                    // 通知到钉钉/企微（webhook 地址存 Credentials，不要硬编码）
                    withCredentials([string(credentialsId: 'dingtalk-webhook', variable: 'HOOK')]) {
                        sh 'curl -s -X POST "$HOOK" -H "Content-Type: application/json" -d \'{"msgtype":"text","text":{"content":"生产发布失败，已自动回滚"}}\''
                    }
                }
            }
        }
    }

    post {
        always  { cleanWs(deleteDirs: true, notFailBuild: true) }   // 清理工作区，防磁盘爆
        success { echo '流水线成功' }
        failure { echo '流水线失败，请检查上方日志' }
    }
}
```

> [!note] 什么时候才需要多 agent / 多节点？
> 上面用单一顶层 agent 是最简单可靠的写法。只有当某些 stage **必须**在特定硬件上跑（如 Windows 打包、连接真实设备的 UI 测试、专用部署跳板机）时，才给那个 stage 单独指定 `agent { label 'xxx' }`。此时工作区不共享，**跨节点传文件必须用 `stash`/`unstash`**：
> ```groovy
> // 在 docker 节点上打包并暂存产物
> stage('Package') { steps { sh 'make dist'; stash name: 'dist', includes: 'dist/*' } }
> // 在 windows 节点上取用
> stage('Sign') { agent { label 'windows' } steps { unstash 'dist'; bat 'signtool sign ...' } }
> ```

**Jenkins 使用要点：**

| 要点 | 说明 |
|---|---|
| **一定用 Pipeline（Jenkinsfile），不要用自由风格任务** | 自由风格任务的配置存在 Jenkins 本地，无法评审、无法版本化、迁移即丢失 |
| **顶层给一个 agent，让 stage 共享工作区** | 需要共享 checkout 的代码就别用 `agent none`；跨节点传文件用 `stash/unstash` |
| **别让构建跑在 Controller（master）上** | Controller 只负责调度，构建都下放到 agent 节点，否则会把控制器拖死 |
| **凭据统一走 Credentials** | 代码里绝不出现密码/webhook；用 `withCredentials` / `credentials()` 注入 |
| **装 Shared Library** | 多个项目 80% 的流水线代码是重复的，抽成共享库（`vars/deployToProd.groovy`），业务项目只写 5 行 |
| **控制器定期备份** | `JENKINS_HOME` 就是全部配置，定时打包备份 |
| **插件别乱装** | 插件冲突是 Jenkins 崩溃主因，只装必要的（Git、Pipeline、Docker、Credentials、Allure、HTML Publisher、SSH Agent） |

### 4.7 实战三：GitHub Actions（个人项目/开源项目首选）

零运维、开箱即用，配置写在 `.github/workflows/*.yml`：

```yaml
name: CI/CD
on:
  push: { branches: [main] }
  pull_request: { branches: [main] }
  workflow_dispatch: {}                 # 允许手动触发

concurrency:                            # 同分支新提交自动取消旧的运行，省钱省时间
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

env:
  REGISTRY: ghcr.io
  IMAGE: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    services:                           # 一键起依赖服务（数据库等）
      postgres:
        image: postgres:16-alpine
        env: { POSTGRES_PASSWORD: postgres, POSTGRES_DB: test }
        ports: ['5432:5432']
        options: >-
          --health-cmd pg_isready --health-interval 10s
          --health-timeout 5s --health-retries 5
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11', cache: 'pip' }
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: ruff check . && mypy app/
      - run: pytest tests/ --cov=app --cov-report=xml --junitxml=report.xml
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: coverage, path: coverage.xml }

  build-and-push:
    needs: test                          # 依赖关系：test 通过才构建
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions: { contents: read, packages: write }
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          push: true
          tags: |
            ${{ env.REGISTRY }}/${{ env.IMAGE }}:${{ github.sha }}
            ${{ env.REGISTRY }}/${{ env.IMAGE }}:latest
          cache-from: type=gha            # 用 GitHub 缓存加速构建
          cache-to: type=gha,mode=max

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    environment: production              # 可在此配置"需要审批人"
    steps:
      - name: Deploy via SSH
        uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.DEPLOY_HOST }}
          username: deploy
          key: ${{ secrets.DEPLOY_SSH_KEY }}
          script: |
            cd /srv/api
            docker compose pull
            docker compose up -d
            curl -fsS http://localhost:8000/healthz
```

### 4.8 实战四：GitOps（Argo CD）—— 云原生环境的部署范式

当目标环境是 Kubernetes，"用 SSH 敲命令部署"就不合适了。GitOps 的思路是：

> **Git 仓库里存的是"期望状态"，集群里的控制器持续把"实际状态"拉向期望状态。想改生产，就提一个 PR 改 YAML。**

```mermaid
graph LR
    CI["CI 流水线<br/>构建镜像"] -->|"1. 推镜像"| H["Harbor"]
    CI -->|"2. 改 image tag<br/>并提 PR"| G["GitOps 配置仓库<br/>deploy/prod/api.yaml"]
    G -->|"3. 审批合并"| A["Argo CD<br/>持续比对差异"]
    A -->|"4. 自动同步"| K["Kubernetes 集群"]
    K -->|"5. 健康状态回传"| A
    A -. 偏差告警 .-> N["钉钉通知"]
```

**关键点：CI 不直接操作生产集群**，它只负责"把新镜像 tag 写进配置仓库"。生产集群的变更入口只有一个——Git。这样做的收益：

- 生产环境的每一次变更都有 PR、有评审、有历史、可一键 revert
- 集群权限不需要发给 CI 系统，攻击面小
- 有人手工 `kubectl edit` 改了东西？Argo CD 检测到偏差，自动纠正或告警（配置漂移治理）
- 回滚 = `git revert`，秒级且明确

```yaml
# Argo CD Application 定义
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: api-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: http://gitlab.corp.local/infra/prod-config.git
    targetRevision: main
    path: apps/api
    helm:
      parameters:
        - name: image.tag
          value: "a1b2c3d"        # CI 流水线自动更新这一行
  destination:
    server: https://kubernetes.default.svc
    namespace: prod
  syncPolicy:
    automated:
      prune: true                  # Git 里删了的资源，集群里也删
      selfHeal: true               # 手工改动会被自动纠正回 Git 状态
    syncOptions: [CreateNamespace=true]
```

**渐进式发布（金丝雀）用 Argo Rollouts：**

```yaml
strategy:
  canary:
    steps:
      - setWeight: 5              # 5% 流量到新版本
      - pause: { duration: 5m }   # 观察 5 分钟
      - analysis:                 # 自动分析：错误率、P99 延迟是否劣于基线
          templates:
            - templateName: success-rate
      - setWeight: 25
      - pause: {}                 # 无限期暂停，等人工确认
      - setWeight: 50
      - pause: { duration: 10m }
    analysis:
      templates:
        - templateName: success-rate
      args:
        - name: service-name
          value: api-canary
```

### 4.9 四种发布策略对比

| 策略 | 做法 | 优点 | 缺点 | 适用 |
|---|---|---|---|---|
| **滚动发布** Rolling | 逐个替换实例（K8s 默认） | 无停机、实现简单 | 新旧版本共存一段时间，需保证接口兼容；回滚较慢 | 绝大多数无状态服务 |
| **蓝绿发布** Blue-Green | 备一套全新环境（绿），验证后一次性切流量 | 回滚极快（切回蓝）、无版本共存 | 需要双倍资源；数据库 schema 变更难处理 | 重要发布、需要秒级回滚 |
| **金丝雀** Canary | 先放 1%~5% 真实流量给新版本，指标正常再逐步放量 | 风险最小、可自动化决策 | 需要流量控制能力（Ingress/Service Mesh）、指标体系完善 | 高流量核心服务 |
| **A/B 测试** | 按用户特征分流，对比业务指标 | 能验证业务假设 | 周期长、需要埋点和统计分析 | 产品功能优化 |
| **Feature Flag（特性开关）** | 代码先上线但功能关闭，通过配置开关逐步放开 | **部署与发布解耦**，出问题关开关即可，无需回滚代码 | 开关会积累技术债，需要定期清理 | 与上述任一策略组合使用，强烈推荐 |

> [!tip] 部署 ≠ 发布
> **部署（Deployment）**是把代码放到生产环境；**发布（Release）**是让用户看到这个功能。
> 用 Feature Flag 把两者解耦后：可以周二部署、周五发布；可以对 1% 用户发布、观察三天再全量；出问题关掉开关即可，不用回滚代码、不用重启服务。这是高频发布团队的核心技巧。

### 4.10 环境晋升模型

```
本地 dev → CI 构建 → DEV（自动，每次合并） → TEST/SIT（自动，接口+E2E）
        → STAGING/预发（tag 触发，配置和生产一致） → PROD（审批后发布）
```

**三条铁律：**

1. **同一个制品逐级晋升**：镜像在 DEV 验证过的那个 tag，原封不动推到 STAGING、PROD。**绝不重新构建**。
2. **配置随环境变化，制品不变**：环境变量 / ConfigMap / Vault 注入，代码里不写 `if env == 'prod'`。
3. **环境要尽量对等**：STAGING 的数据库版本、中间件版本、数据量级、网络拓扑应与 PROD 一致，否则"预发过了生产挂了"依然会发生。

### 4.11 质量门禁怎么设（可操作的阈值）

门禁（Quality Gate）是流水线的"关卡"：不达标就不许往下走。设太松没作用，设太严大家会想办法绕过（`allow_failure: true`、`skip tests`），所以**要循序渐进**。

| 门禁项 | 起步阈值（老项目） | 目标阈值（新项目） | 工具 |
|---|---|---|---|
| 编译/构建通过 | 必须 | 必须 | 各语言构建工具 |
| Lint 无 error | 必须（可先只检查改动文件） | 必须（全量） | Ruff/ESLint/Checkstyle |
| 单元测试通过率 | 100% | 100% | pytest/JUnit |
| 行覆盖率（增量） | 新增代码 ≥ 60% | 新增代码 ≥ 80% | JaCoCo/coverage.py + Sonar |
| 行覆盖率（全量） | ≥ 40% 且不下降 | ≥ 70% | 同上 |
| 阻断级漏洞（Blocker/Critical） | 0 | 0 | SonarQube |
| 高危依赖 CVE | 0（可修复的） | 0 | Trivy/Dependency-Check |
| 硬编码密钥 | 0 | 0 | gitleaks/trufflehog |
| 镜像体积 | 不显著增长（如 < 500MB） | < 200MB | docker/trivy |
| 接口 P95 延迟 | 不劣于基线 10% | 不劣于基线 5% | k6/JMeter + 基线对比 |
| 冒烟用例通过率 | 100% | 100% | pytest smoke suite |

**给老项目加门禁的实操路径**（不要一上来就卡 80% 覆盖率，会被开发集体抵制）：

1. 第 1~2 周：只加 **构建 + Lint + 冒烟测试**，且失败只警告不阻断（`allow_failure: true`），让大家先适应
2. 第 3~4 周：把上述改为**阻断**；加入"**增量覆盖率**"门禁（只管新写的代码，存量欠账不追究）——这是最容易被接受的覆盖率策略
3. 第 2 个月：加入安全扫描（高危阻断）、镜像扫描
4. 第 3 个月：加入性能基线对比、E2E 主流程
5. 持续：治理 flaky 测试，把不稳定的用例移出主流水线（放到夜间任务，修好再搬回来）

### 4.12 流水线性能优化（慢到没人用 = 白搭）

| 手段 | 效果 | 做法 |
|---|---|---|
| **依赖缓存** | 省 2~5 分钟 | 缓存 `.venv`/`node_modules`/`.m2`，按 lock 文件 hash 做 key |
| **镜像层缓存** | 省 1~3 分钟 | Dockerfile 里先 COPY 依赖文件再装依赖，最后 COPY 源码；用 buildx `--cache-from` |
| **并行化** | 省 30%~50% | lint/单测/扫描并行；矩阵测试（多 Python 版本、多浏览器）并行；Jenkins `parallel`、GitLab 多 job、Actions `needs` DAG |
| **按变更范围裁剪** | 省 50%+ | 只改了 `docs/` 就跳过测试；只改了前端就跳过后端流水线（`rules: changes:` / `paths-filter`） |
| **拆分测试集** | 省 30%+ | 单测按目录分片；用 pytest-split / `--last-failed` 优先跑上次失败的 |
| **测试分级触发** | 大幅提速 | MR 跑冒烟（<10min），合并主干跑全量，夜间跑性能与全回归 |
| **内网私服代理** | 省 1~5 分钟 | Nexus 代理 PyPI/npm/Maven，避免每次从公网拉包 |
| **Runner 扩容** | 消除排队 | 监控排队时长，超过 2 分钟就加 Runner；用 autoscaler 弹性伸缩 |
| **精简基础镜像** | 省拉取时间 | 用 slim/alpine，多阶段构建，把镜像从 1GB 降到 150MB |

**度量流水线健康度的指标**（建议做成看板）：

- **流水线时长中位数**（目标：MR 门禁 < 10 分钟）
- **排队等待时长**（目标：< 1 分钟，否则加 Runner）
- **失败率**与**失败原因分布**（代码问题 / 环境问题 / flaky 测试 / 平台故障）
- **flaky 用例数**（同一提交重跑结果不一致的用例，目标趋近 0）
- **绕过率**（有多少人用 `skip ci` / 手工部署，这个数字升高说明流水线不好用）

### 4.13 常见坑与排查

| 症状 | 根因 | 解法 |
|---|---|---|
| 本地测试通过，CI 上失败 | 环境不一致（Python 版本、时区、locale、依赖版本浮动、缺文件） | 用同一 Docker 镜像跑本地和 CI；依赖锁死版本；`TZ=Asia/Shanghai` 显式设置 |
| CI 上时好时坏（flaky） | 依赖执行顺序、共享状态、时间等待写死 `sleep`、并发端口冲突、测试数据未隔离 | 用例间数据隔离（每个用例建自己的数据/用事务回滚）；用显式等待替代 sleep；随机顺序跑一遍（pytest-randomly）暴露问题 |
| 流水线越来越慢 | 缓存失效、制品堆积、测试只增不减、日志过多 | 定期审查耗时最长的 job；缓存 key 绑定 lock 文件；把慢用例移到夜间任务 |
| 部署成功但服务起不来 | 健康检查没做、配置缺失、端口冲突、镜像里路径不对 | 部署后必须 `curl /healthz` 验证；容器加 HEALTHCHECK；配置项在流水线里做校验 |
| 密钥泄露到日志 | 环境变量被 `set -x`/`env` 打印出来 | GitLab Variables 勾 Masked；避免 `set -x`；用 gitleaks 扫历史提交；泄露后立即轮换密钥（**光删提交没用，Git 历史里还在**） |
| 镜像越打越大 | 层缓存失效、装了编译工具链没清理、COPY 了 `.git` 和 `node_modules` | 多阶段构建；写 `.dockerignore`；用 `docker history` 分析每层大小 |
| 回滚失败 | 旧镜像被清理策略删了、数据库已迁移无法回退 | 保留最近 N 个"已知良好"镜像并打 `prod-stable` 标签；数据库迁移遵循**向前兼容**（先加列不删列，分两次发布） |
| 生产发布后性能骤降 | 缓存冷启动、连接池未预热、JIT 未预热 | 发布后跑预热脚本；用金丝雀先放小流量 |
| 多人同时发布互相覆盖 | 没有部署锁、并发部署同一环境 | `disableConcurrentBuilds` / GitLab `resource_group` / 部署队列 |

---

## 五、测试人员在 DevOps 中的职责

### 5.1 角色转变：从"守门员"到"质量基础设施工程师"

传统瀑布/敏捷模式下，测试的位置在流程末端：

```
需求 → 开发 → 【测试：接版本、点点点、提 bug、验回归、签字准出】 → 发布
```

这个模式下测试是**质量守门员**——最后一道人工关卡，用"我不签字你就不能发"来保证质量。

DevOps 模式下这条链被压缩到分钟级，"人工准出"这个动作**在物理上已经不可能存在**了（一天发十次，每次都要测试签字？）。于是测试的价值必须换个形式体现：

```
需求（测试参与可测性评审）
  ↓
开发（测试提供用例即代码、契约、mock）
  ↓
提交 →【流水线自动跑测试 → 测试定义的规则决定能否通过】→ 部署
  ↓
线上（测试参与监控、灰度观察、故障复盘）
```

**测试人员不再是"执行测试的人"，而是"定义什么叫做通过，并把这套判断标准写进机器里的人"。**

| 维度 | 传统测试 | DevOps 测试 |
|---|---|---|
| 工作产出 | 测试报告、bug 单 | 自动化用例集、测试框架/工具、质量门禁规则、测试环境即代码、监控与看板 |
| 介入时机 | 版本提测后 | 需求评审阶段（左移）+ 线上运行阶段（右移） |
| 执行方式 | 手工为主，回归靠加班 | 机器自动执行，人只分析失败原因和设计新场景 |
| 质量判断权 | 人签字 | **人定规则，机器执行**（规则本身要评审、要版本化） |
| 价值度量 | 发现了多少 bug | 拦截了多少缺陷在上线前、发布失败率、MTTR、自动化覆盖率、流水线时长 |
| 必备技能 | 用例设计、业务熟悉 | + Python/Shell、Docker、CI 配置、SQL、接口协议、性能分析、可观测性 |
| 风险 | 漏测 | 漏测 + **flaky 用例摧毁团队对流水线的信任** |

### 5.2 全流程职责地图

按流水线阶段逐一列出测试人员的具体职责（这张表可以直接当作岗位说明书用）：

| 阶段 | 测试人员的职责 | 交付物 |
|---|---|---|
| **需求** | 参与需求评审，检查**可测性**（有没有明确的成功标准？异常分支怎么定义？埋点是否齐？）；把验收标准写成 Given-When-Then；识别高风险模块 | 可测性评审意见、验收标准（AC）、测试点清单 |
| **设计** | 参与技术方案评审，明确**测试分层策略**（哪些用单测覆盖、哪些必须走接口、哪些只能 E2E）；推动开发写单测；约定契约（接口定义） | 测试策略文档、分层覆盖矩阵、契约文件（OpenAPI/Protobuf） |
| **编码** | 编写/维护自动化用例（接口、UI、设备端）；造测试数据与 Mock/Stub；搭建按需测试环境；**评审开发的单测是否有效**（不是只看覆盖率数字） | 自动化用例库、测试数据工厂、Mock 服务、环境编排文件（compose/K8s YAML） |
| **CI（提交时）** | 定义并维护门禁规则（阈值、阻断策略）；治理 flaky 用例；分析失败原因并推动修复；优化流水线速度（分片、并行、按变更裁剪） | `.gitlab-ci.yml`/`Jenkinsfile` 中的测试 job、门禁配置、flaky 台账 |
| **CD（部署后）** | 部署后冒烟验证（自动）；发布报告与质量看板；预发环境的验收测试 | 冒烟套件、发布质量报告 |
| **上线后（右移）** | 监控线上质量指标（错误率、崩溃率、慢接口）；参与灰度观察；线上问题的日志分析与根因定位；把线上缺陷**回灌**成新的自动化用例 | 质量监控看板、告警规则、缺陷→用例转化记录 |
| **持续改进** | 缺陷分析（分布、根因、逃逸原因）；覆盖率与质量趋势复盘；推动流程与工具改进 | 质量周报/月报、复盘结论、改进项 |

### 5.3 测试左移：在缺陷产生之前介入

缺陷发现越晚，修复成本越高（业界经验值大致是 10 倍递增：需求期 1 → 设计期 10 → 编码期 100 → 上线后 1000）。左移的具体做法：

| 做法 | 怎么做 | 收益 |
|---|---|---|
| **需求可测性评审** | 用三个问题挑战需求：①怎么判断它做对了（可观测的成功标准）？②异常情况怎么处理（超时、并发、空值、权限不足）？③怎么度量它上线后的效果（埋点）？ | 消灭"需求歧义"这一最大缺陷来源 |
| **验收标准即用例（BDD/ATDD）** | 需求评审时和产品、开发一起写 Given-When-Then，之后直接变成自动化用例（Behave/Cucumber 或手工转 pytest） | 三方对齐，减少"做完发现理解错了" |
| **契约测试** | 前后端/服务间约定接口契约（OpenAPI、Pact），CI 里校验实现是否符合契约 | 联调阶段前发现接口不匹配 |
| **推动单元测试** | 单测**应该由开发写**（他们最懂实现），测试的职责是：定标准（覆盖率阈值）、给框架和脚手架（fixture、测试基类、CI 模板）、抽查有效性（做变异测试或问"这个断言能不能捕获真实 bug"） | 缺陷拦在最便宜的地方 |
| **静态分析参与规则定制** | 把历史上真实踩过的坑变成 Sonar/Semgrep 自定义规则（例如"禁止在循环里查数据库"） | 同类缺陷永不再犯 |
| **测试代码先行（TDD 的实用版）** | 对核心算法/复杂逻辑，先写测试用例骨架（含边界值），开发照着实现 | 逼着把边界想清楚 |

> [!tip] 左移的边界
> 左移不是"测试替开发写单测"。测试的杠杆点是**标准、工具、方法论和抽查**，而不是替别人产出代码。一个测试同学帮开发写完所有单测，是把自己变成了低效的劳动力。

### 5.4 右移：线上也是测试现场

DevOps 让"发布"变得廉价，于是质量的战场有一半移到了线上：

| 做法 | 说明 |
|---|---|
| **发布后自动冒烟** | 部署完立刻跑一组 20~50 条核心用例（登录、下单、查询），失败自动回滚。这是 CD 阶段最重要的安全网 |
| **灰度观察** | 金丝雀发布时，测试负责定义"观察什么指标、看多久、什么阈值算异常"（错误率、P99 延迟、业务转化率） |
| **线上质量监控** | 把客户端崩溃率、接口错误率、慢查询、任务成功率做成看板；测试同学是这些看板的日常使用者和问题发现者 |
| **日志与链路分析** | 出问题时能从 Grafana/Loki/Jaeger 里定位到具体请求和代码路径（不再是"我复现不了"）——这是测试同学技术深度的体现 |
| **混沌工程（Chaos）** | 主动注入故障（杀 Pod、断网、加延迟、磁盘打满），验证系统的容错和告警是否真的有效 |
| **真实用户监控（RUM）与埋点验证** | 上线前验证埋点是否正确上报，上线后核对业务漏斗数据 |
| **缺陷回灌** | 每一个线上问题都必须转成一条自动化用例进回归集——**这是防止同一个坑踩两次的最有效机制** |

### 5.5 用例即代码：自动化资产的分层建设

自动化不是"写一堆脚本"，而是**建一套有结构、可维护、可信的资产**。分层建议（结合 [[Pytest自动化测试框架介绍]] 与 [[YQ接口自动化测试框架]]）：

| 层 | 占比 | 覆盖对象 | 技术选型 | 执行时机 | 稳定性要求 |
|---|---|---|---|---|---|
| **单元测试** | 70% | 函数、类、算法、工具方法 | pytest / JUnit / jest（**开发写，测试定标准**） | 每次提交 | 必须 100% 稳定 |
| **接口/集成测试** | 20% | REST/gRPC 接口、服务间交互、DB 读写 | pytest + requests/httpx + Allure；或 RestAssured、Postman/Newman | 每次提交（冒烟）+ 每次合并（全量） | 必须稳定，数据自隔离 |
| **端到端 / UI** | 8% | 用户核心旅程 | Playwright（Web，首选）/ Selenium / Appium / uiautomator2（安卓） | 合并主干 + 夜间 | 允许少量抖动，需治理 |
| **专项测试** | 2% | 性能、安全、兼容性、稳定性（Monkey）、大模型评测 | JMeter/Locust/k6、OWASP ZAP、Monkey、langfuse 评测集 | 夜间 / 发版前 | 结果看趋势不看单点 |

**框架设计的六条工程要求**（否则自动化会变成负资产）：

1. **配置与代码分离**：环境地址、账号、超时时间放 `config/*.yaml` + 环境变量覆盖，同一套代码能跑 DEV/STAGING/PROD（详见 [[conda+pip+uv管理python虚拟环境和三方库]] 的环境管理）
2. **数据自隔离**：每个用例自己造数据、自己清理（fixture 的 setup/teardown，或事务回滚），**绝不依赖执行顺序和上一个用例留下的数据**——这是 flaky 的最大来源
3. **显式等待替代 sleep**：`page.wait_for_selector()` / 轮询断言，不要 `time.sleep(5)`（既慢又不稳）
4. **失败可诊断**：失败时自动留证据——截图、请求响应报文、日志、trace id。Allure 里用 `@allure.attach` 挂上去。**"失败了但不知道为什么"的用例会被人直接忽略**
5. **分级与打标**：`@pytest.mark.smoke` / `regression` / `slow`，流水线按需选跑（`pytest -m smoke`）
6. **可独立运行**：本地 `pytest tests/api/test_order.py::test_create -v` 能跑通，才能进流水线

```python
# conftest.py：环境与数据隔离的典型写法
import os
from uuid import uuid4
import allure
import pytest
import requests

@pytest.fixture(scope="session")
def base_url():
    return os.getenv("BASE_URL", "http://dev-api.corp.local")

@pytest.fixture
def api(base_url):
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {os.environ['TEST_TOKEN']}"
    return s

@pytest.fixture
def created_case(api):
    """每个用例拿到自己独有的测试数据，用完即删——保证用例间零耦合"""
    resp = api.post("/cases", json={"title": f"auto-{uuid4()}", "priority": "P1"})
    assert resp.status_code == 201
    case = resp.json()
    yield case
    api.delete(f"/cases/{case['id']}")     # teardown：无论用例成败都清理

# test_case_api.py
@allure.feature("用例管理")
@allure.story("创建用例")
@pytest.mark.smoke
def test_create_case_with_required_fields(api, created_case):
    assert created_case["title"].startswith("auto-")
    with allure.step("查询回来验证一致性"):
        got = api.get(f"/cases/{created_case['id']}").json()
        assert got["priority"] == "P1"
```

> [!note] 关于 URL 拼接
> 上面 `api` fixture 拿到了 `base_url` 但示例里为简洁没写出拼接逻辑。实际项目有两种常见做法：① 用 `httpx.Client(base_url=...)`（原生支持相对路径）；② 给 `requests.Session` 封装一个统一的 `request()` 方法自动拼 `base_url`。总之**绝不要在每条用例里手写完整地址**，否则切换环境要改一大片。框架的完整分层设计见 [[Pytest自动化测试框架介绍]] 与 [[YQ接口自动化测试框架]]。

**报告与结果集成**：pytest 用 `--junitxml` 让 CI 平台原生展示失败用例，用 `--alluredir` + Allure Report 生成带步骤/截图/趋势的报告并归档到制品库或对象存储（详见 [[生产环境下的存储方案选择]] 中"报告附件走对象存储"的方案）。

### 5.6 测试环境与测试数据：测试同学最容易做出大价值的地方

"环境不可用"和"数据不好造"是传统测试中最大的时间黑洞，而这两件事恰恰最适合用 DevOps 手段解决：

| 痛点 | DevOps 解法 |
|---|---|
| 环境要等运维排期搭，搭完还不一致 | **环境即代码**：一份 `docker-compose.yml`/Helm Chart，`docker compose up -d` 三十秒拉起完整环境（应用+DB+Redis+MQ） |
| 多人共用一套环境互相干扰 | **按需环境（Ephemeral Env）**：GitLab 的 Review Apps / K8s namespace per MR，每个 MR 自动部署一套独立环境，合并后自动销毁 |
| 环境被玩坏了要重装 | **不可变环境**：环境坏了不修，销毁重建（这就是容器化的最大红利） |
| 测试数据靠手工造，费时且不全 | **数据工厂**：用 Faker + 工厂函数批量造数据；或写 `seed_data.py` 脚本一键灌入；关键场景数据固化成 fixture 文件 |
| 生产数据不能用于测试 | **脱敏管道**：定时从生产导出 → 脱敏（手机号/身份证/姓名哈希或掩码）→ 灌入测试库；自动化脚本 + 审计留痕 |
| 依赖的第三方服务不稳定/收费 | **Mock/Stub 服务**：WireMock、mitmproxy、自建 FastAPI mock；契约测试保证 mock 与真实实现一致 |
| 车载/硬件依赖台架，资源稀缺 | **台架资源池化**：把设备接入统一调度（如 STF/OpenSTF、自研设备农场），流水线按需申请、用完释放；无硬件的纯逻辑部分（NLU、协议解析）优先在 CI 常态跑 |

> [!tip] 测试同学的抓手
> 在一个刚开始做 DevOps 的团队里，**"把测试环境做成一键拉起"是测试同学最容易做出、也最容易被看见的贡献**——它同时解放了开发、测试、运维三方，而且技术难度适中（Docker Compose + 初始化脚本 + 数据 seed）。比"我要写 500 条自动化用例"的投入产出比高得多。

### 5.7 质量门禁：测试人员的话语权所在

门禁是"测试标准"的代码化表达，**这是 DevOps 中测试人员最核心的职责**——你不再是"这次能不能发"的裁判，而是"什么条件下能发"这条规则的立法者。

**以覆盖率门禁为例（Java + Jacoco + SonarQube 的经典组合）：**

```xml
<!-- pom.xml：Jacoco 插件，生成覆盖率报告 -->
<plugin>
    <groupId>org.jacoco</groupId>
    <artifactId>jacoco-maven-plugin</artifactId>
    <version>0.8.12</version>
    <executions>
        <execution><goals><goal>prepare-agent</goal></goals></execution>
        <execution>
            <id>report</id><phase>test</phase>
            <goals><goal>report</goal></goals>
        </execution>
        <execution>
            <id>check</id><phase>verify</phase>
            <goals><goal>check</goal></goals>
            <configuration>
                <rules>
                    <rule>
                        <element>BUNDLE</element>
                        <limits>
                            <limit>
                                <counter>LINE</counter><value>COVEREDRATIO</value>
                                <minimum>0.70</minimum>       <!-- 行覆盖率 ≥ 70% -->
                            </limit>
                            <limit>
                                <counter>BRANCH</counter><value>COVEREDRATIO</value>
                                <minimum>0.60</minimum>       <!-- 分支覆盖率 ≥ 60% -->
                            </limit>
                        </limits>
                    </rule>
                </rules>
            </configuration>
        </execution>
    </executions>
</plugin>
```

**SonarQube 质量门禁（推荐用"增量覆盖率"策略）：**

| 条件 | 阈值 | 说明 |
|---|---|---|
| Coverage on New Code | ≥ 80% | **只考核新增/修改的代码**——存量欠账不追责，最容易推动 |
| Duplicated Lines on New Code | ≤ 3% | 重复代码是缺陷温床 |
| Security Hotspots Reviewed | 100% | 安全热点必须有人看过 |
| Reliability/Security Rating on New Code | A | 新增代码不允许有阻断级问题 |
| Maintainability Rating | ≤ B | 技术债可控 |

**门禁设计的原则：**

- **增量优先于全量**：卡"新代码覆盖率 80%"远比卡"全项目 80%"可行
- **趋势不倒退**：本周覆盖率不能低于上周（棘轮机制，ratchet）
- **门禁要可解释**：失败信息必须告诉开发者"哪个文件哪几行没覆盖"，Sonar 在 MR 上的 diff 标注就是干这个的
- **门禁要有豁免机制**：紧急修复可以走"审批豁免"（有记录、有责任人、事后补齐），但不能靠"改一下阈值"
- **门禁的规则本身要进 Git 评审**：`sonar-project.properties`、`quality-gate.json` 都是代码，改阈值 = 提 MR，需要测试负责人和开发负责人共同 approve

### 5.8 flaky 测试治理：流水线公信力的生死线

**flaky（不稳定）测试是 DevOps 落地失败的头号杀手。** 逻辑很简单：如果流水线红了三次里有两次是"重跑就好了"，那么第四次真出问题时，所有人的反应都是"再跑一次试试"——门禁就名存实亡了。

| 步骤 | 做法 |
|---|---|
| **识别** | 记录每条用例的历史结果，自动标记"同一 commit 重跑结果不一致"的用例；GitLab/Jenkins 都有插件，也可自己写脚本分析 junit xml |
| **隔离** | 立刻把 flaky 用例移出阻断门禁（打 `@pytest.mark.quarantine`，`allow_failure: true` 或放到独立的夜间任务），**先保住主流程的公信力** |
| **归因** | 常见根因：执行顺序依赖、共享测试数据、`sleep` 等待、时间/时区、随机数无种子、并发端口冲突、网络抖动、UI 渲染时机、机器负载 |
| **修复** | 数据隔离（每用例独占）、显式等待、固定随机种子、重试机制（**只对已知抖动的外部依赖重试，且必须记录重试次数**）、提高 Runner 资源 |
| **防复发** | CI 里定期用 `pytest-randomly`（随机顺序）跑一遍；PR 引入新 flaky 用例要能被立刻发现；把"flaky 数量"做成团队看板指标 |
| **兜底** | 允许重试，但重试成功也要**标记为"不稳定通过"**并计入台账，而不是静默放过 |

### 5.9 测试人员的技能栈与成长路径

结合当下测开岗的普遍要求（Python + 自动化框架设计 + Linux/Shell + Docker/CI-CD + 开发者工具或云原生）：

| 层级 | 能力要求 | 典型产出 |
|---|---|---|
| **L1 手工+初级自动化** | 用例设计扎实、业务熟悉、会 SQL、会抓包（Postman/Fiddler）、会 Linux 基本命令与日志查看（[[Linux命令汇总]]） | 高质量 bug 单、脚本化的小工具 |
| **L2 自动化工程师** | Python 熟练、pytest/unittest 框架设计与二次开发、接口自动化、Allure 报告、Git 分支与 MR 流程（[[git基本命令]]、[[git实战]]） | 可维护的接口/UI 自动化框架与用例库 |
| **L3 CI/CD 与效能** | Docker（会写 Dockerfile、compose）、能独立配 `.gitlab-ci.yml`/`Jenkinsfile`、Shell、质量门禁设计、测试环境即代码、flaky 治理 | 端到端流水线、一键环境、质量看板 |
| **L4 质量架构/平台** | K8s 基础、可观测性体系（Prometheus/Grafana/Loki）、性能与安全专项、测试平台建设（用例管理+执行调度+报告+度量）、团队方法论输出 | 测试平台产品、质量度量体系、团队能力建设 |
| **L5 质量与效能负责人** | DORA 指标运营、组织级质量文化、成本与效率平衡、AI 测试能力建设 | 研发效能提升的可量化成果 |

**学习路径建议（针对已经在做测试的同学）：**

1. 先把 **Docker** 玩透（能把自己写的自动化框架打成镜像，在任意机器上一条命令跑起来）——这是进入 CI/CD 的门票，参考 [[容器化技术]]
2. 给**自己的自动化项目**配一条 GitHub Actions/GitLab CI 流水线（提交自动跑 pytest + 出 Allure 报告），亲手踩一遍坑
3. 学会读**别人的流水线**：找一个开源项目的 `.github/workflows/`，逐行看懂它做了什么
4. 把**测试环境做成一键拉起**（compose + seed 数据脚本），推给团队用
5. 补**可观测性**：给被测服务配 Prometheus 指标 + Grafana 看板，学会从监控角度发现质量问题
6. 补**性能与安全**基础（[[性能测试介绍]]、[[安全测试与大模型测试]]），能在流水线里加基线对比

### 5.10 AI 应用/大模型测试在流水线中的形态

如果被测对象是大模型应用或 Agent（越来越常见），测试在 CI/CD 中的职责有一处根本不同：**没有绝对的"对/错"，只有"分布上的好/坏"**。

| 传统测试 | 大模型应用测试 |
|---|---|
| 断言：`assert result == expected` | 评分：`assert score >= threshold`（相似度、LLM-as-judge 打分、规则命中率） |
| 一次通过即通过 | 需要多次采样看稳定性（同 prompt 跑 N 次的方差） |
| 回归 = 重跑用例 | 回归 = 重跑**评测集**，对比基线分数，看是否退化 |
| 缺陷可复现 | 缺陷常不可复现 → 必须留存完整 trace（prompt、上下文、工具调用、输出） |

流水线上的做法（详见 [[用langfuse做agent应用评测]]、[[AI Agent怎么测]]）：

```yaml
llm-eval:
  stage: integration
  script:
    - python evals/run_eval.py --dataset golden_set_v3 --run-name $CI_COMMIT_SHORT_SHA
    # 评测脚本内部：跑评测集 → 打分 → 与基线对比 → 输出 json
    - python evals/assert_no_regression.py --baseline baseline.json --current result.json
        --max-drop 0.03                 # 关键指标下降超过 3% 就阻断
  artifacts:
    paths: [eval-results/]
    reports: { junit: eval-results/report.xml }
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_PIPELINE_SOURCE == "schedule"     # 模型/prompt 变更后夜间全量评测
```

要点：**评测集（golden set）就是大模型应用的"回归用例库"，必须版本化、必须持续补充线上 badcase**；**基线对比要设容忍区间**（模型输出天然有随机性，卡死等号会导致门禁永远红）。

### 5.11 车载/嵌入式行业的特殊性

传统 V 模型行业（汽车、医疗、航空）做 DevOps，会遇到互联网行业没有的约束：

| 约束 | 应对策略 |
|---|---|
| **法规与标准要求文档和评审记录**（ISO 26262、ASPICE、IEC 62304） | 保留 V 模型的流程骨架和文档产出，但让**执行环节自动化**：需求-用例-代码-测试结果的追溯链用工具打通（如 Polarion、Doorstop + Git），文档从代码/流水线自动生成 |
| **必须依赖实物硬件（ECU、台架、整车）** | 分层：纯软件逻辑（协议解析、NLU、状态机）在 CI 常态跑；HIL/SIL 台架资源池化，夜间排队跑；整车路试保留人工 |
| **编译链复杂、交叉编译、耗时长** | 编译缓存（ccache/sccache）、分布式编译、增量构建；把编译产物作为制品版本化管理 |
| **发布受 OTA/刷写窗口限制，不能随时上线** | **开发与发布解耦**：CI/CD 做到"随时可交付的制品"，实际刷写按车型/批次窗口执行；用 Feature Flag 控制功能开关 |
| **变更影响面难评估（一个信号改动影响多个 ECU）** | 强化契约测试与接口矩阵校验；变更影响分析工具化 |
| **测试设备/环境昂贵且稀缺** | 设备农场 + 排队调度 + 使用率度量；虚拟化/仿真（SIL）替代部分实物测试 |

**一句话总结：车载行业不是"要不要 DevOps"，而是"在哪一层 DevOps"——流程与文档保持合规，构建/测试/集成尽可能自动化。**

### 5.12 测试在 DevOps 中的反模式

| 反模式 | 后果 | 正确做法 |
|---|---|---|
| **把 UI 自动化当银弹**，一上来写几百条端到端用例 | 又慢又脆，维护成本爆炸，最后没人跑 | 遵循金字塔：先推单测和接口，UI 只覆盖核心旅程 |
| **测试替开发写单元测试** | 测试被拖成低效劳动力，开发不承担质量 | 测试定标准、给脚手架、抽查有效性 |
| **自动化用例依赖执行顺序/共享数据** | flaky，流水线失去公信力 | 数据自隔离、随机顺序验证 |
| **追求"自动化率 100%"的 KPI** | 为了指标自动化不该自动化的东西（一次性验证、探索性场景） | 度量"缺陷拦截率""回归耗时下降"，而非用例条数 |
| **只写用例不做分析** | 报告没人看，价值无法体现 | 每次跑完做失败归因、缺陷趋势分析、覆盖率盲区分析 |
| **测试环境靠人肉维护** | 环境成了瓶颈，测试同学变运维 | 环境即代码、坏了重建、按需拉起 |
| **不参与流水线建设，只往里面"塞用例"** | 门禁设计不合理、流水线慢、测试被边缘化 | 测试要**共同拥有**流水线（Co-owner），参与阶段划分和门禁设计 |
| **放弃探索性测试** | 自动化只能覆盖"已知场景"，创新缺陷全靠人 | 自动化管回归，人管探索；每次发版留出探索测试时间 |

### 5.13 一个测试同学在 DevOps 团队的一周长什么样

| 时间 | 工作内容 |
|---|---|
| **周一** | 参加迭代计划会，评审本迭代需求的可测性（挑战模糊的验收标准）；把新需求拆成测试点，明确哪些进单测、哪些进接口自动化 |
| **周二~周四 上午** | 写/维护自动化用例（接口为主）；给新接口补契约测试；修复昨天夜里 flaky 的用例 |
| **周二~周四 下午** | 参加开发的 MR 评审（关注可测性和异常分支）；分析 CI 失败报告；对预发环境做探索性测试和新功能验收 |
| **每天固定** | 看一眼质量看板：昨天的流水线通过率、失败 Top5 原因、覆盖率趋势、线上错误率 |
| **周五上午** | 发版日的质量把关：核对门禁结果、审批发布（或复核自动发布结果）、发布后冒烟验证 |
| **周五下午** | 缺陷复盘：本周逃逸到线上的问题 → 转成自动化用例；更新质量周报；处理技术债（比如给某个老模块补测试） |
| **穿插进行** | 平台/工具建设：改进测试数据工厂、优化流水线耗时、维护环境编排文件 |

**手工点点点的时间占比：从传统的 70% 降到 20% 左右**，其中大部分还是无法自动化的探索性测试和新功能首次验收。

---

## 六、落地路线图与全文总结

### 6.1 从 0 到 1 的落地路线（12 个月）

| 阶段 | 时间 | 目标 | 关键动作 | 完成标志 |
|---|---|---|---|---|
| **0. 地基** | 第 1 个月 | 代码有版本、能一键构建 | 全部代码进 Git；写 README 说明"怎么本地跑起来"；统一依赖管理；补 `.gitignore` | 新同事按 README 30 分钟内跑起项目 |
| **1. 最小 CI** | 第 2~3 个月 | 每次提交自动构建 + 冒烟测试 | 搭 GitLab/Gitea + 1 台 Runner；配一条只有 3 个 job 的流水线（build/lint/smoke）；先只警告不阻断 | 每次 push 都自动跑，开发者会主动看结果 |
| **2. 制品与部署** | 第 3~4 个月 | 自动部署到测试环境 | 服务容器化（Dockerfile + compose）；搭 Harbor；流水线自动打镜像并部署 DEV | 合并代码后 10 分钟内测试环境自动更新，不再有人手工 scp |
| **3. 质量门禁** | 第 4~6 个月 | 门禁开始阻断 | 补单元测试到关键模块；接入 SonarQube；设**增量覆盖率**门禁；接口自动化覆盖核心链路 + Allure 报告；门禁改为阻断 | 有人因为门禁不过被拦下并修复问题（说明门禁生效了） |
| **4. 预发与审批** | 第 6~8 个月 | 持续交付成型 | 搭 STAGING 环境（配置与生产一致）；tag 触发预发部署；生产发布走人工审批 job；建立回滚预案并演练一次 | 一次发布从"半天+夜间窗口"变成"点一下+10分钟" |
| **5. 可观测性** | 第 8~10 个月 | 线上质量看得见 | Prometheus + Grafana + Loki；发布后自动冒烟；关键告警规则 + Runbook；缺陷回灌机制 | 线上问题能在用户投诉前被告警发现 |
| **6. 进阶** | 第 10~12 个月 | 高频高质 | K8s + Argo CD（GitOps）；金丝雀发布；Feature Flag；性能基线门禁；flaky 治理常态化 | DORA 四指标可度量且持续改善 |

**给不同角色的启动建议：**

| 角色 | 第一步做什么 |
|---|---|
| **测试同学** | 把自己的自动化项目容器化 + 配一条 CI（提交自动跑 pytest 出 Allure 报告）。这一步不需要任何人批准，一周内可完成，是最好的敲门砖 |
| **开发同学** | 给自己负责的服务写 Dockerfile 和 compose，让"本地能跑"变成"任何机器一条命令能跑"；补关键路径的单测 |
| **技术负责人** | 先定分支策略和 MR 规范（这是零成本的），再决定工具选型；争取一台机器和一个人力做平台 MVP |
| **管理者** | 改考核：不要只考核"功能数量"和"故障数量"的对立指标，引入 DORA 四指标；容忍前 3 个月产出下降 |

### 6.2 全文总结

| 问题 | 答案 |
|---|---|
| 程序开发有哪几种模式 | 瀑布（串行、重文档、适合需求锁死）→ V 模型（测试与设计对应，合规行业主流）→ 原型/增量/迭代（分批交付）→ 敏捷 Scrum/看板（小批量快节奏）→ DevOps（开发运维一体）→ GitOps/平台工程（部署也代码化）。它们是**可叠加的层次而非互斥替代品** |
| DevOps 的特点 | 共享责任（You build it, you run it）、小批量高频次、自动化一切、不可变基础设施、IaC、可观测性与快速反馈；三要素顺序是**文化 → 实践 → 工具** |
| DevOps 的优势 | 交付快、质量高（缺陷早发现）、恢复快（MTTR 短）、环境一致可复现、可追溯可审计、降低个人依赖、支持业务快速试验 |
| DevOps 的劣势 | 前期投入大（3~6 个月才见效）、技术门槛全面抬高、复杂度转移到平台、工具链自身成为单点风险、小团队容易过度工程、组织阻力（KPI 冲突、部门墙） |
| 需要哪些平台工具 | 八环：计划协作（Jira/禅道/GitLab Issues）、代码托管（GitLab CE/Gitea/GitHub）、CI 引擎（GitLab CI/Jenkins/GitHub Actions）、制品仓库（Nexus/Harbor）、CD/GitOps（Argo CD/Ansible）、运行时（Docker/K8s/K3s）、可观测（Prometheus+Grafana+Loki+Sentry）、安全（SonarQube/Trivy/gitleaks） |
| 怎么构建平台 | 三原则：能托管不自建、一体化优于拼装、先跑通最小闭环。四阶段演进：L0（Git+脚本）→ L1（GitLab+Runner+Harbor+Compose）→ L2（+Sonar+Nexus+监控+门禁）→ L3（K8s+Argo CD+Vault+金丝雀） |
| CI/CD 流水线是什么 | CI = 每次提交自动"编译+测试+扫描"产出可信制品；持续交付 = 自动部署到预发，生产发布留人工审批；持续部署 = 全自动上线。五要素：**阶段划分 + 触发条件 + 质量门禁 + 环境晋升 + 回滚预案** |
| 怎么构建流水线 | 按测试金字塔分配时间预算（MR 门禁 < 10 分钟只跑快的，全量放合并后，重量级放夜间）；制品只构建一次、逐级晋升同一 tag；配置外置；密钥走 CI Variables；生产 job 设 manual + 回滚 job；持续做缓存/并行/裁剪优化 |
| 测试人员的职责 | 从"守门员"转为"质量基础设施工程师"：左移（可测性评审、验收标准即用例、契约测试、推动单测）、建资产（分层自动化、测试数据工厂、环境即代码）、**立规则**（质量门禁的定义与治理、flaky 治理）、右移（发布后冒烟、灰度观察、线上监控、缺陷回灌）、度量（覆盖率趋势、缺陷逃逸率、流水线通过率） |
| 测试最该先做什么 | ①把自己的自动化项目容器化并配上 CI；②把测试环境做成一键拉起；③推动增量覆盖率门禁。这三件事技术难度适中、收益立竿见影、不需要等别人批准 |

---

## 附：核心要点速查

**概念层**

- 敏捷解决"开发内部节奏"，DevOps 解决"开发到线上这段路"；只做敏捷不做 DevOps = **敏捷孤岛**
- DevOps 三要素顺序不能颠倒：**文化 → 实践 → 工具**；只上工具 = 用 Jenkins 跑手工流程
- 反直觉但正确：**发布越频繁，发布越安全**（每次爆炸半径小、定位快、回滚易）
- **部署 ≠ 发布**：部署是把代码放上去，发布是让用户看到；用 Feature Flag 解耦
- CI 保证代码是对的，持续交付保证随时能发，持续部署保证发了没事
- 判断真假 DevOps 看三个数：多久发一次、一次发布几个人手工操作、故障多久恢复
- DORA 四指标：部署频率、变更前置时间、变更失败率、恢复时间；**速度和稳定不对立**

**工具层**

- 私有化一体化首选 **GitLab CE**（代码+CI+制品+Issue 全包），轻量替代 **Gitea**
- CI 引擎：已用 GitLab → GitLab CI；流程复杂/老项目多 → Jenkins（**必须用 Jenkinsfile，不要用自由风格**）；个人/开源 → GitHub Actions；K8s 原生 → Tekton
- 镜像仓库 **Harbor**（带 RBAC+Trivy 扫描），多格式包仓库 **Nexus**（proxy 内网加速 + hosted 存自研包）
- 运行时：单机 **Docker Compose** 足够；多机自愈弹性才上 **K8s/K3s**；非容器环境用 **Ansible**；云资源用 **Terraform**
- 云原生部署范式 **GitOps（Argo CD）**：Git 存期望状态，CI 只改 Git 不碰集群，回滚 = `git revert`
- 可观测三支柱：Metrics（Prometheus）+ Logs（Loki/ELK）+ Traces（Jaeger）；告警只报"需要人立刻行动"的事，且必须挂 Runbook
- **镜像 tag 永远不用 `latest`**，用 git sha 或语义化版本，否则无法追溯、无法回滚

**流水线层**

- 时间预算是硬约束：**MR 门禁 < 10 分钟**，否则大家会攒改动、会绕过流水线
- 制品**只构建一次**，DEV/STAGING/PROD 用同一个 tag 晋升，绝不重新编译
- 配置外置（环境变量/ConfigMap/Vault），密钥走 CI Variables 且勾 Masked；**泄露后要轮换密钥，光删提交没用**
- 门禁从"增量覆盖率"起步（只卡新代码），配棘轮机制（不倒退）；规则本身进 Git 评审
- 部署完必须**自动冒烟验证**（`curl /healthz` + 核心用例），失败自动回滚
- 回滚前提：保留最近 N 个"已知良好"镜像（打 `prod-stable` 标签）+ 数据库迁移向前兼容（先加列不删列）
- 优化四板斧：依赖缓存、镜像层缓存、阶段并行、按变更范围裁剪
- 平台运维三大坑：**磁盘（制品/镜像清理策略）、备份（要演练恢复）、单点（Runner 与平台分离）**

**测试职责层**

- 新定位：**定义"什么叫做通过"，并把这套标准写进机器**——立法者而非裁判
- 测试金字塔：单测 70%（开发写，测试定标准）+ 接口 20% + UI 8% + 专项 2%；**把 UI 自动化当银弹是最常见的失败原因**
- 用例工程六要求：配置外置、数据自隔离、显式等待、失败可诊断（截图/报文/trace）、分级打标、可独立运行
- **flaky 测试是流水线公信力的生死线**：识别 → 隔离（quarantine）→ 归因 → 修复 → 用随机顺序防复发
- 左移的边界：测试定标准/给脚手架/抽查有效性，**不替开发写单测**
- 右移的价值：发布后冒烟、灰度指标观察、日志链路定位、混沌演练、**每个线上缺陷回灌成自动化用例**
- 最高性价比的三个切入点：**自动化项目容器化上 CI、测试环境一键拉起、推动增量覆盖率门禁**
- 大模型/Agent 测试的特殊性：断言变成评分（阈值 + 容忍区间）、回归变成评测集基线对比、必须留存完整 trace（详见 [[用langfuse做agent应用评测]]）
- 车载/合规行业：**流程与文档保持 V 模型合规，构建/测试/集成尽可能 DevOps 自动化**；硬件依赖用台架资源池化 + 夜间排队
