---
date: 2026-10-19
---

# Docker 容器化 + K3s 编排——从「我电脑上能跑」到「三台服务器上的生产集群」

> 一篇关于容器化与容器编排的技术科普，回答三个层次的问题：**Docker 为什么诞生、它到底是什么、和镜像/仓库/微服务/云原生是什么关系？K8s 和 K3s 又为什么诞生、它们管的是什么？最后用一个订单平台后端服务的真实部署案例，走完从写代码到跑在三台服务器上的全流程。**
>
> 前置阅读：[[容器化技术]]（Dockerfile 与打包细节）、[[计算机是如何组成的]]（操作系统基础）、[[何为网关]]（流量入口）。

## 目录

1. [第一部分：Docker 容器化](#第一部分docker-容器化)
2. [第二部分：K8s 与 K3s——容器编排](#第二部分k8s-与-k3s容器编排)
3. [第三部分：实战——订单平台后端服务上三台服务器](#第三部分实战订单平台后端服务上三台服务器)
4. [总结](#总结)

---

# 第一部分：Docker 容器化

## 1.1 诞生背景：三个老大难问题

Docker 在 2013 年发布，它不是凭空出现的新技术，而是为了解决软件交付中三个折磨了行业几十年的痛点。

### 痛点一：「在我电脑上明明能跑啊！」

这是软件开发史上最经典的一句话，也是最昂贵的 Bug 来源之一。

```
开发者小王的电脑              测试服务器              生产服务器
─────────────────         ─────────────────       ─────────────────
Ubuntu 22.04              CentOS 7                Ubuntu 20.04
Python 3.11               Python 3.6              Python 3.8
MySQL 8.0                 MySQL 5.7               MySQL 8.0
openssl 3.0               openssl 1.0.2           openssl 1.1.1
glibc 2.35                glibc 2.17              glibc 2.31
```

代码是同一份，运行环境却千差万别。依赖版本差一个小号，程序就可能行为不同甚至直接崩溃。传统做法是写一份几十页的《部署手册》，靠人肉一条条照着配——**慢、易错、不可复现**。

### 痛点二：虚拟机太「重」

为了隔离环境，前辈们的方案是**虚拟机（VM）**：在物理机上装 Hypervisor，每台虚拟机跑一个完整的操作系统。隔离性确实好，但代价高昂：

| | 虚拟机 | 容器 |
| ---- | ---- | ---- |
| 是否含完整 OS | 每个 VM 一套完整 OS（Guest OS） | 共享宿主机内核，只带应用+依赖 |
| 单实例体积 | GB 级（几个 G 很常见） | MB 级（几十 MB ~ 几百 MB） |
| 启动速度 | 分钟级（要走完整开机流程） | 秒级 / 毫秒级（只是启个进程） |
| 资源开销 | 每个 VM 独占内存和 CPU | 共享内核，开销极低 |
| 单机密度 | 几个~十几个 | 几十~几百个 |

一台 16G 内存的机器，装 4 个虚拟机（每个 4G，含各自的 OS）就满了；换成容器，跑 40 个应用轻轻松松——因为容器不需要每个都带一个操作系统。

> [!note] 本质区别：容器不是「小型虚拟机」
> 虚拟机是**硬件级虚拟化**——模拟出 CPU、内存、磁盘，然后在上面装一个真实的 OS；
> 容器是**操作系统级虚拟化**——本质上还是宿主机上的一个**普通进程**，只是被内核「骗」了：让它以为自己独占一台机器。
> 这也解释了容器的隔离为什么不是绝对的：内核崩了，所有容器一起遭殃（详见[[容器化技术]]）。

### 痛点三：资源利用率低 + 交付慢

- **利用率低**：传统部署时代，为了隔离和稳定，一台物理机往往只跑一个应用。CPU 常年 10%，但谁也不敢往上再塞东西——怕互相干扰。
- **交付慢**：从「代码写完」到「用户能用上」，中间要经过开发→测试→预发→生产多套环境，每套都要人肉配置一遍。一次发布动辄半天，还经常「测试环境好的，一上生产就崩」。

**Docker 的答案**：把应用和它的**全部运行环境**（除内核外）打包成一个标准单元，一次构建、处处运行。环境从此不再是变量，而是代码的一部分。

## 1.2 何为 Docker 容器化

### 定义

**容器化 = 把应用程序及其运行所需的一切依赖（代码、运行时、系统库、配置文件、环境变量）打包成一个标准化的、可移植的、相互隔离的运行单元（容器）。**

Docker 是目前最主流的容器化工具，负责**创建、启动、管理单个容器**（注意：集群级的管理是 Kubernetes 的事，见第二部分）。

### 三大隔离维度

容器能做到「独立运行」，靠的是 Linux 内核的三项能力：

| 内核机制 | 作用 | 效果 |
| ---- | ---- | ---- |
| **Namespace（命名空间）** | 隔离「视图」 | 容器看到的 PID、网络、文件系统、主机名都是独立的——它以为自己是一台完整的机器 |
| **Cgroups（控制组）** | 限制「用量」 | 限定容器最多用多少 CPU、内存、磁盘 I/O，防止一个容器吃光整机资源 |
| **UnionFS（联合文件系统）** | 分层「镜像」 | 镜像由多层只读层叠加而成，多个容器可共享同一底层，省空间省传输 |

```
宿主机（一台物理服务器）
┌──────────────────────────────────────────────────────┐
│  容器A (order-service)   容器B (user-service)   容器C   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌─────┐ │
│  │ App + 依赖库      │  │ App + 依赖库      │  │ ... │ │
│  ├──────────────────┤  ├──────────────────┤  ├─────┤ │
│  │ Namespace（隔离视图）│  │ Namespace         │  │     │ │
│  │ Cgroups（限制资源） │  │ Cgroups           │  │     │ │
│  └──────────────────┘  └──────────────────┘  └─────┘ │
├──────────────────────────────────────────────────────┤
│              Docker Engine（containerd）              │
├──────────────────────────────────────────────────────┤
│              宿主机 Linux 内核（共享！）                │
├──────────────────────────────────────────────────────┤
│                 CPU / 内存 / 磁盘 / 网卡                │
└──────────────────────────────────────────────────────┘
```

隔离的具体表现：进程隔离（容器内 PID 从 1 开始，看不到宿主机进程）、网络隔离（各有独立 IP 和端口空间）、文件系统隔离（各有独立根目录）、资源隔离（CPU/内存配额）、用户权限隔离。所以**一个容器随便怎么发疯（崩溃、内存泄漏、死循环），基本不会牵连宿主机和其他容器**——这是容器能高密度部署的前提。

### 一个关键澄清：Docker 打包 vs 应用打包 vs 虚拟环境

| 技术 | 打包了什么 | 目的 | 隔离程度 |
| ---- | ---- | ---- | ---- |
| **APK / IPA / exe** | 应用 + 部分资源 | 方便分发安装 | 无（共享系统环境） |
| **conda / venv** | 语言解释器 + 三方库 | 项目间依赖不打架 | 弱（只是改了 PATH 环境变量） |
| **Docker 容器** | 应用 + 除内核外的**一切**依赖 | 可复现的独立运行环境 | 强（内核级隔离） |

Docker 打包**最彻底**，所以它能承诺「哪都能跑」。

## 1.3 镜像、容器、仓库、Docker Hub 是什么关系

这四个概念是初学者最容易混的。用一组类比一次讲清：

```
Dockerfile  ──(docker build)──▶  镜像 Image  ──(docker run)──▶  容器 Container
   菜谱                            预制菜料理包                     端上桌正在吃的那盘菜

镜像 Image   ──(docker push)──▶   仓库 Registry（Docker Hub / Harbor）
   料理包                            超市货架 / 中央仓库
```

| 概念 | 是什么 | 状态 | 类比 |
| ---- | ---- | ---- | ---- |
| **Dockerfile** | 描述「怎么构建镜像」的文本脚本 | 源码 | 菜谱 |
| **镜像（Image）** | 打包好的**只读模板**：应用 + 依赖 + 配置 + 启动命令 | 静态、不运行 | 预制菜料理包 / 类（class） |
| **容器（Container）** | 镜像的**运行实例**，可读写、有生命周期 | 动态、正在跑 | 加热后端上桌的菜 / 对象（instance） |
| **仓库（Registry）** | 存放和分发镜像的服务器 | 中心化存储 | 超市货架 |
| **Docker Hub** | 全球最大的**公共镜像仓库**（Docker 官方运营） | 公共服务 | 沃尔玛 |

### 关系要点

**① 一个镜像可以跑出 N 个容器**（就像一份料理包能做很多盘，一个类能 new 出很多对象）：

```bash
docker run -d --name order-1 -p 8081:80 order-service:v1.3.0
docker run -d --name order-2 -p 8082:80 order-service:v1.3.0
docker run -d --name order-3 -p 8083:80 order-service:v1.3.0
# 三个容器，同一个镜像，互不干扰
```

**② 镜像是分层的，容器只是在最上面加了一层可写层**：

```
容器层（可读写）      ← 容器运行时的改动都在这层，删容器即消失
─────────────  ← 容器启动时加的
镜像层3: COPY . .             （你的代码）      只读
镜像层2: RUN pip install ...  （三方依赖）      只读
镜像层1: FROM python:3.11-slim（基础环境）      只读
```

分层的好处：**层可以复用和缓存**。改了代码只需重建最上面几层，`pip install` 那层没变就直接用缓存；推送到仓库时也只传变化的层，几个 G 的基础镜像不用重传。这也是 Dockerfile 里「先 COPY requirements.txt 再装依赖，最后才 COPY 代码」这一顺序优化的原理——把不常变的放下面，最大化缓存命中。

**③ Docker Hub 只是众多仓库之一**：

| 仓库类型 | 例子 | 用途 |
| ---- | ---- | ---- |
| **公共仓库** | Docker Hub、Quay.io、阿里云/腾讯云镜像仓库 | 拉取开源镜像（python、nginx、mysql） |
| **私有仓库** | Harbor、Nexus、GitLab Registry、云厂商制品库 | 存放公司内部的业务镜像（含代码，不能公开） |

```bash
# 从 Docker Hub 拉公共镜像（不带域名默认走 Docker Hub）
docker pull python:3.11-slim

# 从公司私有仓库拉业务镜像
docker pull harbor.example.com/order/order-service:v1.3.0
```

> [!tip] 镜像标签（tag）是版本管理的核心
> `order-service:v1.3.0` 中，`order-service` 是镜像名，`v1.3.0` 是标签。
> **生产环境千万别用 `latest`**：它的含义是「今天最新的那个」，明天就变了，无法追溯也无法回滚。永远用明确的版本号或 Git commit SHA。

## 1.4 容器和微服务、云原生是什么关系

### 容器 × 微服务：互相成就

**微服务架构**把一个大型单体应用拆成许多小的、独立部署的服务（用户服务、订单服务、支付服务……）。这个思路早就有，但在容器普及前落地很痛苦：

| 微服务的需求 | 没有容器时的困境 | 容器带来的解法 |
| ---- | ---- | ---- |
| 每个服务独立部署 | 一台机器装多个服务会依赖打架 | 一个服务一个容器，天然隔离 |
| 服务数量多（几十上百） | 人肉维护上百套环境不可能 | 镜像标准化，批量部署 |
| 快速弹性伸缩 | 买机器、装系统，以周计 | 启个容器，以秒计 |
| 技术栈自由（Java/Go/Python 混用） | 环境冲突严重 | 各容器自带自己的运行时 |
| 频繁发布（一天多次） | 发布风险高、回滚慢 | 镜像不可变，回滚=换回旧镜像 |

**一句话：微服务是「拆」的思想，容器是「装」的手段。没有容器，微服务的运维成本会高到让团队放弃微服务。**

### 容器 × 云原生：地基与大厦

**云原生（Cloud Native）** 不是某个具体技术，而是一套「为云而生」的软件设计与交付理念：应用从第一天起就假设自己运行在**弹性、分布式、随时可能故障**的云环境里。它的核心技术栈是：

```
┌───────────────────────────────────────────────────┐
│  云原生应用（弹性、可观测、故障自愈、快速迭代）          │
├───────────────────────────────────────────────────┤
│  服务治理：Service Mesh（Istio）、API 网关、链路追踪    │
├───────────────────────────────────────────────────┤
│  ③ 容器编排：Kubernetes / K3s     ← 集群的「大脑」    │
├───────────────────────────────────────────────────┤
│  ② 容器化：Docker / containerd    ← 标准的「打包单元」 │
├───────────────────────────────────────────────────┤
│  ① 云基础设施：IaaS / 虚拟机 / 物理机                 │
└───────────────────────────────────────────────────┘
       配套：CI/CD 流水线、GitOps、Prometheus 可观测体系
```

四者关系可以这样串起来：

> **微服务**决定「应用怎么拆」→ **Docker 容器化**决定「每个服务怎么打包和运行」→ **Kubernetes/K3s** 决定「几十上百个容器怎么在一堆机器上自动部署、调度、自愈、伸缩」→ 这套组合拳加上 CI/CD 和可观测性，就是**云原生**。

CNCF（云原生计算基金会）托管的项目几乎全部围绕这套体系，其中 Kubernetes 和容器运行时（containerd）是最核心的两块基石。

---

# 第二部分：K8s 与 K3s——容器编排

## 2.1 诞生背景：容器多了，管不过来

Docker 解决了「一个容器怎么跑」，但生产环境的真实需求是：

- 我有 **50 个服务、200 个容器**，分布在 **20 台服务器**上，谁该放哪台？
- 某台服务器**半夜宕机**了，上面 30 个容器怎么办？谁来自动迁走？
- 某个服务**挂了**，谁来自动重启？重启几次还挂呢？
- 双 11 流量暴涨，需要**临时扩容到 100 个副本**，活动结束再缩回来——谁来做？
- 发新版本要**不停机滚动升级**，出问题要**一键回滚**——谁来做？
- 容器 IP 每次重启都变，服务之间**怎么互相找到对方**？
- 外部流量怎么**负载均衡**到一堆容器上？

靠人肉 SSH 上 20 台机器敲 `docker run`？这显然不可能。**「编排（Orchestration）」** 就是为了自动化地回答上述所有问题。

### K8s 的血统：Google Borg 的开源版

Google 内部从 2003 年起就有一套叫 **Borg** 的集群管理系统，管理着全球数据中心里数十亿个容器。2014 年，Google 把 Borg 的设计思想用 Go 重写并开源，就是 **Kubernetes**（希腊语「舵手/领航员」）。2015 年 K8s 1.0 发布，同年 Google 联合 Linux 基金会成立 CNCF。

经历 2015-2017 年与 Docker Swarm、Mesos 的「编排大战」后，**Kubernetes 完胜**，成为容器编排的事实标准——今天所有云厂商的托管容器服务（阿里云 ACK、腾讯 TKE、AWS EKS、Google GKE）本质上都是 K8s。

> [!note] 为什么叫 K8s？
> Kubernetes 这个词，K 和 s 之间正好有 **8 个字母**（ubernete），所以缩写为 K8s。同理 i18n = internationalization，l10n = localization。

## 2.2 什么是 K8s

**Kubernetes 是一个容器编排平台：你告诉它「我想要什么状态」，它负责让集群「一直保持这个状态」。**

### 核心思想：声明式 + 控制器循环

这是理解 K8s 最关键的一点，它和 Docker 的使用范式完全不同：

| | Docker（命令式） | Kubernetes（声明式） |
| ---- | ---- | ---- |
| 你说的话 | 「给我启动一个容器」 | 「我要 3 个订单服务副本一直健康运行」 |
| 关注点 | 执行动作 | 描述目标状态 |
| 容器挂了 | 就挂了，需要人来重启 | 自动补一个新的，直到满足「3 个」 |
| 载体 | `docker run` 命令 | YAML 清单文件（可进 Git，可审计可回滚） |

K8s 通过**控制器循环（Reconcile Loop）** 实现这一点，本质上就是一个死循环：

```
     ┌──────────────────────────────────────────────┐
     │                                              │
     ▼                                              │
读取「期望状态」（你写的 YAML）                        │
     │                                              │
     ▼                                              │
观察「实际状态」（集群里现在真的有什么）                 │
     │                                              │
     ▼                                              │
计算差异（期望 3 个副本，实际只有 2 个？）               │
     │                                              │
     ▼                                              │
执行动作（再启一个 Pod）───────────────────────────────┘
     （永不停歇，7×24 持续对齐）
```

所以「故障自愈」不是什么魔法，只是这个循环的必然结果：Pod 挂了 → 实际状态 ≠ 期望状态 → 控制器立刻补齐。**你在 K8s 里几乎不需要说「重启」，只需要声明「我要几个」。**

### 集群架构：控制面 + 工作节点

```
┌───────────────── K8s / K3s 集群 ─────────────────────────┐
│                                                          │
│  ┌──────────── 控制面（Master，大脑）───────────┐           │
│  │  API Server   ← 唯一入口，所有操作走它（kubectl） │        │
│  │  Scheduler    ← 决定新 Pod 放到哪个节点         │         │
│  │  Controller Manager ← 各种控制器，跑对齐循环      │        │
│  │  etcd         ← 分布式数据库，存全部集群状态      │        │
│  └───────────────────────┬──────────────────────┘         │
│                          │ 下发指令 / 上报状态              │
│      ┌───────────────────┼───────────────────┐            │
│      ▼                   ▼                   ▼            │
│  ┌─────────┐        ┌─────────┐        ┌─────────┐       │
│  │ Node 1  │        │ Node 2  │        │ Node 3  │       │
│  │ kubelet │        │ kubelet │        │ kubelet │       │
│  │ (节点代理)│       │         │        │         │       │
│  │containerd│       │containerd│       │containerd│      │
│  │ [Pod][Pod]│      │ [Pod][Pod][Pod]│  │ [Pod]   │       │
│  │ kube-proxy│      │ kube-proxy│     │ kube-proxy│      │
│  └─────────┘        └─────────┘        └─────────┘       │
│   工作节点（干活的）：真正跑容器的地方                        │
└──────────────────────────────────────────────────────────┘
```

| 组件 | 职责 | 类比 |
| ---- | ---- | ---- |
| **API Server** | 集群唯一入口，所有读写都经它 | 政府办事大厅 |
| **etcd** | 存储集群的期望状态和实际状态 | 档案馆 |
| **Scheduler** | 为新 Pod 挑选合适的节点（看资源余量、亲和性等） | 分房办 |
| **Controller Manager** | 运行各类控制器，持续对齐状态 | 各部门巡查员 |
| **kubelet** | 每个节点上的代理，接收指令、管本地容器、上报健康 | 每栋楼的楼长 |
| **容器运行时** | 真正拉镜像、跑容器（containerd / Docker） | 施工队 |
| **kube-proxy** | 维护节点上的网络规则，实现 Service 负载均衡 | 交通协管 |

### 必须掌握的六个核心对象

| 对象 | 作用 | 订单平台的例子 |
| ---- | ---- | ---- |
| **Pod** | K8s 最小调度单位，装 1 个（或几个紧密协作的）容器 | 一个 order-service 容器 = 一个 Pod |
| **Deployment** | 管理 Pod 的副本数、滚动升级、回滚（**最常用**） | 「order-service 要 3 个副本，用 v1.3.0 镜像」 |
| **Service** | 给一组 Pod 提供一个**固定的**虚拟 IP 和 DNS 名 + 负载均衡 | `order-service` → 后端 3 个 Pod 轮询 |
| **Ingress** | 集群的 HTTP 入口，按域名/路径路由到 Service | `api.shop.com/orders` → order-service |
| **ConfigMap / Secret** | 配置与敏感信息，和镜像解耦 | 日志级别放 ConfigMap，数据库密码放 Secret |
| **HPA** | 按 CPU/内存自动增减副本数 | CPU > 70% 就扩容，最多 10 个 |

> [!tip] 为什么需要 Service？
> Pod 是「牲畜不是宠物」——随时可能被杀掉重建，IP 每次都变。如果订单服务直接写死支付服务的 Pod IP，那支付服务一重启就断连。Service 提供**稳定的虚拟入口**，由 kube-proxy 自动把流量分发到当前健康的 Pod 上。这就是容器世界的「服务发现 + 负载均衡」。

## 2.3 什么是 K3s

**K3s 是 Rancher Labs 推出的轻量级 Kubernetes 发行版**——它是一个**完整、通过 CNCF 一致性认证的 K8s**，但被打包成一个不到 100MB 的二进制文件。

### K3s 做了什么「减法」

| 方面 | 标准 K8s | K3s |
| ---- | ---- | ---- |
| 安装形式 | 十几个组件分别部署，配置复杂 | **单个二进制文件**，一条命令装完 |
| 默认数据库 | etcd 集群（需 3 节点起，运维重） | 内嵌 **SQLite**（也支持 MySQL/PostgreSQL/etcd） |
| 容器运行时 | 需自行安装配置 | 内置 **containerd** |
| 网络插件 | 需自选安装（Calico/Flannel） | 内置 **Flannel** |
| Ingress 控制器 | 需自行安装 | 内置 **Traefik** |
| DNS | 需安装 CoreDNS | 内置 **CoreDNS** |
| 负载均衡 | 依赖云厂商 | 内置 **ServiceLB (Klipper)** |
| 移除的东西 | — | 云厂商驱动、遗留 alpha 特性、in-tree 存储驱动 |
| 资源占用 | Master 建议 2G+ 内存 | **512MB 内存即可跑** |
| 适用场景 | 大规模数据中心、多云复杂环境 | 边缘计算、IoT、开发测试、中小团队生产、树莓派 |

### K3s 保留了什么

**全部核心 API 和概念**：Pod、Deployment、Service、Ingress、ConfigMap、Secret、HPA、RBAC、Namespace……一个都不少。所以：

- `kubectl` 命令完全通用；
- 为 K8s 写的 YAML 清单在 K3s 上原样可用；
- Helm Chart 通用；
- **在 K3s 上学到的东西，换到 K8s 或云托管集群 100% 适用**——这正是它适合学习的原因。

```
K8s  ←──── 功能全集 ────▶  K3s
                            （K3s ⊂ K8s，砍掉的是「大规模才需要」的部分）
```

## 2.4 选型：Docker Compose / K3s / K8s

| 维度 | Docker（单机） | Docker Compose | K3s | 标准 K8s |
| ---- | ---- | ---- | ---- | ---- |
| 管理范围 | 单个容器 | 单机多容器 | **多机**集群 | 多机/多集群 |
| 跨机器调度 | ❌ | ❌ | ✅ | ✅ |
| 故障自愈 | ❌ | 有限（restart 策略） | ✅ | ✅ |
| 自动扩缩容 | ❌ | ❌ | ✅ HPA | ✅ HPA |
| 滚动升级/回滚 | 手工 | 手工 | ✅ | ✅ |
| 学习/运维成本 | 极低 | 低 | **中** | 高 |
| 资源要求 | — | — | 512MB 起 | 2GB+ 起 |
| 典型场景 | 本地开发、CI 构建 | 个人项目、单机部署一整套应用 | **中小团队生产、边缘、自建集群** | 大型企业、多云、超大规模 |

**决策建议**：

- 应用只在一台机器上跑，且不要求高可用 → **Docker Compose** 足矣，别上 K8s；
- 有 2~10 台服务器，需要自愈、滚动升级、弹性伸缩，又不想养专职运维 → **K3s**（本文场景）；
- 几十上百台机器、多团队多租户、多云 → **标准 K8s 或云托管 K8s**；
- 10 人以下小团队从零自建标准 K8s：不划算，用 K3s 或直接买云托管服务。

---

# 第三部分：实战——订单平台后端服务上三台服务器

前两部分讲清了「是什么、为什么」，这一部分完整走一遍「怎么做」。

## 3.0 场景设定

某电商的**订单平台后端服务**（`order-service`，Python + FastAPI 编写，对外提供 RESTful API，见[[RESTful接口设计风格]]），需要部署到公司机房的**三台服务器**上，要求：

- 服务高可用：任意一台服务器宕机，服务不中断；
- 支持不停机发版和快速回滚；
- 流量高峰能自动扩容；
- 配置与代码分离，不同环境用不同配置。

### 服务器规划

| 主机 | IP | 角色 | 配置 | 装什么 |
| ---- | ---- | ---- | ---- | ---- |
| node-01 | 192.168.1.11 | **K3s Server**（控制面 + 工作节点） | 4C8G | K3s server、Traefik Ingress |
| node-02 | 192.168.1.12 | **K3s Agent**（工作节点） | 4C8G | K3s agent |
| node-03 | 192.168.1.13 | **K3s Agent**（工作节点） | 4C8G | K3s agent |
| — | 192.168.1.20 | 数据库（**集群外**） | 8C16G | MySQL 8.0 + Redis |
| — | 192.168.1.30 | 制品仓库 | 2C4G | Harbor（私有镜像仓库） |

> [!note] 为什么 K3s Server 也当工作节点用？
> 只有三台机器时，让 Master 也参与跑业务 Pod（K3s 默认不禁用调度）能充分利用资源。大规模集群才需要把 Master 隔离出来（`--node-taint`）。
>
> **为什么数据库放集群外？** 有状态服务（数据库）对磁盘 I/O 和数据持久性要求极高，跑在集群里需要 StatefulSet + 持久卷 + 备份策略，复杂度和风险都高。**生产环境的通行做法是：数据库用云厂商托管服务（RDS）或独立物理机，K8s 集群只跑无状态的应用服务**。本文遵循这一实践。

### 整体架构图

```
                     用户 / 前端 App
                          │ HTTPS
                          ▼
              ┌───────────────────────┐
              │  公司出口负载均衡 / DNS   │
              └───────────┬───────────┘
                          │ → 192.168.1.11:80/443
        ┌─────────────────┼──────────────────┐
        ▼                 ▼                  ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│   node-01     │ │   node-02     │ │   node-03     │
│ 192.168.1.11  │ │ 192.168.1.12  │ │ 192.168.1.13  │
│               │ │               │ │               │
│ K3s Server    │ │ K3s Agent     │ │ K3s Agent     │
│ (控制面)       │ │               │ │               │
│ Traefik Ingress│ │               │ │               │
│  ┌─────────┐  │ │  ┌─────────┐  │ │  ┌─────────┐  │
│  │ Pod     │  │ │  │ Pod     │  │ │  │ Pod     │  │
│  │ order   │  │ │  │ order   │  │ │  │ order   │  │
│  │ svc #1  │  │ │  │ svc #2  │  │ │  │ svc #3  │  │
│  └─────────┘  │ │  └─────────┘  │ │  └─────────┘  │
└───────────────┘ └───────────────┘ └───────────────┘
        │                 │                  │
        └─────────────────┼──────────────────┘
                          ▼
              ┌───────────────────────┐        ┌──────────────┐
              │ MySQL + Redis (集群外)  │        │ Harbor 镜像仓库│
              │ 192.168.1.20          │        │ 192.168.1.30 │
              └───────────────────────┘        └──────────────┘
```

### 全流程七步

```
① 写 Dockerfile ──▶ ② CI 构建镜像推 Harbor ──▶ ③ 装 K3s 集群
                                                      │
⑦ 可观测与告警 ◀── ⑥ 日常运维（扩缩容/升级/回滚）◀── ⑤ kubectl 部署
                                                      │
                                          ④ 写 K8s YAML 清单
```

---

## Step 1：为订单服务写 Dockerfile

项目结构：

```
order-service/
├── app/
│   ├── main.py            # FastAPI 入口
│   ├── api/               # 路由（/orders, /orders/{id}）
│   ├── models/            # 数据模型
│   └── core/config.py     # 从环境变量读配置
├── requirements.txt
├── Dockerfile             ← 本节主角
├── .dockerignore
└── k8s/                   ← Step 4 的 YAML 清单
```

**Dockerfile（生产级多阶段构建）**：

```dockerfile
# ========== 第一阶段：builder（含编译工具链，体积大）==========
FROM python:3.11-slim AS builder

WORKDIR /build
COPY requirements.txt .

# 把依赖装到独立目录，方便下一阶段整体拷走
RUN pip install --no-cache-dir --prefix=/install \
        -r requirements.txt \
        -i https://mirrors.aliyun.com/pypi/simple/

# ========== 第二阶段：runtime（极简，只带运行时）==========
FROM python:3.11-slim AS runtime

# 创建非 root 用户运行（安全最佳实践：容器被攻破也拿不到 root）
RUN useradd --create-home --shell /bin/bash appuser

WORKDIR /app

# 只从 builder 拷已装好的依赖，不带 pip 缓存和编译工具
COPY --from=builder /install /usr/local

# 只拷应用代码
COPY --chown=appuser:appuser ./app ./app

USER appuser

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

# 健康检查（K8s 探针另有配置，这里是 docker run 时的兜底）
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

# 生产用 uvicorn 多 worker；配置全部来自环境变量（12-Factor 原则）
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
```

**.dockerignore**（不打进镜像的东西）：

```
.git
.gitignore
__pycache__/
*.pyc
.venv/
venv/
tests/
.pytest_cache/
*.md
k8s/            # K8s 清单是部署用的，不需要进应用镜像
Dockerfile
```

> [!tip] 三个生产要点
> 1. **多阶段构建**：编译工具链（gcc 等）不进最终镜像，体积可从 1GB+ 降到 200MB 左右——镜像越小，拉取越快，攻击面越小。
> 2. **非 root 用户**：容器逃逸风险大幅降低。
> 3. **配置走环境变量**：镜像必须**不可变**（immutable）——同一个镜像能在开发/测试/生产跑，只靠注入不同环境变量区分。绝不要把生产数据库密码写死在代码里。

**本地验证一下（可选）**：

```bash
# 构建
docker build -t order-service:v1.3.0 .

# 本地跑起来，注入环境变量
docker run -d --name order-test -p 8000:8000 \
  -e DB_HOST=192.168.1.20 -e DB_NAME=orders \
  -e DB_USER=order_rw -e DB_PASSWORD=local_test_pwd \
  -e REDIS_HOST=192.168.1.20 -e LOG_LEVEL=debug \
  order-service:v1.3.0

# 验证
curl http://localhost:8000/health      # → {"status":"ok","version":"1.3.0"}
docker logs -f order-test              # 看日志
docker stats order-test                # 看资源占用
```

## Step 2：CI 自动构建镜像并推送到 Harbor

生产环境**不会**有人在本地敲 `docker build` 再手动传镜像——全部交给 CI 流水线（详见[[Devops工具和CICD流水线]]）。以 GitLab CI 为例：

```yaml
# .gitlab-ci.yml
stages: [test, build, deploy]

variables:
  REGISTRY: harbor.example.com
  IMAGE: $REGISTRY/order/order-service

# ① 先跑单元测试，不过不给构建
unit-test:
  stage: test
  image: python:3.11-slim
  script:
    - pip install -r requirements.txt -r requirements-dev.txt
    - pytest tests/ -v --cov=app

# ② 构建镜像并推送（tag 用「版本号 + commit 短 SHA」双标签，可追溯）
build-image:
  stage: build
  script:
    - docker login -u $HARBOR_USER -p $HARBOR_PWD $REGISTRY
    - docker build -t $IMAGE:$CI_COMMIT_TAG -t $IMAGE:$CI_COMMIT_SHORT_SHA .
    - docker push $IMAGE:$CI_COMMIT_TAG
    - docker push $IMAGE:$CI_COMMIT_SHORT_SHA
    # 安全扫描：镜像里的漏洞在这一步暴露（见 DevOps 笔记中的 Trivy）
    - trivy image --exit-code 1 --severity HIGH,CRITICAL $IMAGE:$CI_COMMIT_TAG
  only: [tags]        # 打 tag 才发布，避免每个 commit 都产出镜像
```

开发者只需：

```bash
git tag v1.3.0 && git push origin v1.3.0
# 剩下的测试→构建→扫描→推送全自动，几分钟后 Harbor 上就有了
# harbor.example.com/order/order-service:v1.3.0
```

## Step 3：在三台服务器上安装 K3s 集群

### ① node-01：安装 K3s Server（控制面）

```bash
# 国内环境用 Rancher 官方镜像脚本 + 国内源
ssh root@192.168.1.11

curl -sfL https://rancher-mirror.rancher.cn/k3s/k3s-install.sh | \
  INSTALL_K3S_MIRROR=cn \
  INSTALL_K3S_VERSION=v1.28.5+k3s1 \
  sh -s - server \
    --write-kubeconfig-mode 644 \
    --node-ip 192.168.1.11
```

> [!note] 两个参数的含义
> - `--write-kubeconfig-mode 644`：让非 root 用户也能读 kubeconfig，方便日常用 kubectl；
> - `--node-ip`：明确指定节点对外通信的网卡地址（多网卡机器必配，否则可能选错网卡导致节点间不通）。
>
> 这里**故意不加** `--disable servicelb`：K3s 内置的 ServiceLB 会给 Traefik 的 LoadBalancer 类型 Service 自动分配节点 IP，正是外部流量进入集群的入口。裸机环境下没有云厂商 LB，这个内置组件很有用。

```bash
# 检查：服务状态 + 节点就绪
systemctl status k3s
kubectl get nodes
```

```
NAME      STATUS   ROLES                  AGE   VERSION
node-01   Ready    control-plane,master   2m    v1.28.5+k3s1
```

```bash
# 拿到加入集群用的 token（Agent 需要）
cat /var/lib/rancher/k3s/server/node-token
# K10e8f3a2b1c...（一长串，复制备用）
```

> [!note] K3s 装完就自带了一整套东西
> containerd（容器运行时）、Flannel（Pod 网络）、CoreDNS（集群内 DNS）、Traefik（Ingress 控制器）、local-path-provisioner（默认存储）。标准 K8s 这些都要自己一个个装配——这就是 K3s「开箱即用」的含义。

### ② node-02 / node-03：安装 K3s Agent（工作节点）

```bash
ssh root@192.168.1.12   # node-03 同理

curl -sfL https://rancher-mirror.rancher.cn/k3s/k3s-install.sh | \
  INSTALL_K3S_MIRROR=cn \
  INSTALL_K3S_VERSION=v1.28.5+k3s1 \
  sh -s - agent \
    --server https://192.168.1.11:6443 \
    --token 'K10e8f3a2b1c...' \
    --node-ip 192.168.1.12 \
    --node-label env=prod
```

### ③ 回到 node-01 验证集群

```bash
kubectl get nodes -o wide
```

```
NAME      STATUS   ROLES                  AGE   VERSION        INTERNAL-IP
node-01   Ready    control-plane,master   10m   v1.28.5+k3s1   192.168.1.11
node-02   Ready    <none>                 3m    v1.28.5+k3s1   192.168.1.12
node-03   Ready    <none>                 2m    v1.28.5+k3s1   192.168.1.13
```

三台机器成了一个集群。再看看 K3s 自带的系统组件：

```bash
kubectl get pods -n kube-system
```

```
NAME                                      READY   STATUS    NODE
coredns-7c65d6c69-x2k4p                   1/1     Running   node-01
local-path-provisioner-6c79684f77-abcde   1/1     Running   node-01
metrics-server-7cd5fcb6b7-zzzzz           1/1     Running   node-01
traefik-5f8bd7c9bf-yyyyy                  1/1     Running   node-01
```

## Step 4：编写 K8s 部署清单（YAML）

所有清单放在代码仓库的 `k8s/` 目录下，和代码一起版本管理——这是 GitOps 的基础。

### ① 命名空间 `00-namespace.yaml`

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: order-prod
  labels:
    env: prod
```

### ② 数据库凭据 `01-secret.yaml`

```yaml
# 生产环境更推荐用 Sealed Secrets / Vault 管理，避免明文进 Git
apiVersion: v1
kind: Secret
metadata:
  name: order-db-secret
  namespace: order-prod
type: Opaque
stringData:                      # stringData 允许明文写，K8s 自动 base64
  DB_PASSWORD: "Pr0d!Strong#Pwd"
  REDIS_PASSWORD: "R3d!sPwd"
```

### ③ 非敏感配置 `02-configmap.yaml`

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: order-config
  namespace: order-prod
data:
  DB_HOST: "192.168.1.20"
  DB_PORT: "3306"
  DB_NAME: "orders"
  DB_USER: "order_rw"
  REDIS_HOST: "192.168.1.20"
  LOG_LEVEL: "info"
  ORDER_MAX_ITEMS: "50"
  FEATURE_COUPON: "true"         # 灰度开关也能放这里
```

### ④ 拉取私有镜像的凭据

```bash
kubectl create secret docker-registry harbor-cred \
  --namespace order-prod \
  --docker-server=harbor.example.com \
  --docker-username=robot$deploy \
  --docker-password='HarborR0botPwd'
```

### ⑤ 核心：Deployment `03-deployment.yaml`

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-service
  namespace: order-prod
  labels:
    app: order-service
spec:
  replicas: 3                    # ← 期望状态：永远保持 3 个副本
  revisionHistoryLimit: 5        # 保留 5 个历史版本，供回滚
  strategy:
    type: RollingUpdate          # 滚动升级：不停机发版
    rollingUpdate:
      maxSurge: 1                # 升级时最多可临时多出 1 个 Pod（4 个）
      maxUnavailable: 0          # 升级过程中可用 Pod 不得低于 3 个 → 零中断
  selector:
    matchLabels:
      app: order-service
  template:                      # ← Pod 模板
    metadata:
      labels:
        app: order-service
    spec:
      imagePullSecrets:
        - name: harbor-cred      # 拉私有镜像用
      # 把 3 个副本尽量打散到不同节点：一台宕机不会全军覆没
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: DoNotSchedule
          labelSelector:
            matchLabels:
              app: order-service
      containers:
        - name: order-service
          image: harbor.example.com/order/order-service:v1.3.0
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8000
              name: http
          # 配置注入：全部来自环境变量（镜像不可变）
          envFrom:
            - configMapRef:
                name: order-config
            - secretRef:
                name: order-db-secret
          # 资源配额：既是调度依据，也防止一个 Pod 吃光节点
          resources:
            requests:            # 保底，Scheduler 按这个找节点
              cpu: "250m"        # 0.25 核
              memory: "256Mi"
            limits:              # 上限，超 CPU 被限流，超内存被 OOMKilled
              cpu: "1000m"
              memory: "512Mi"
          # ── 三种探针：K8s 判断「健康」的依据 ──
          startupProbe:          # 启动探针：给慢启动应用足够时间
            httpGet: { path: /health, port: 8000 }
            failureThreshold: 30
            periodSeconds: 2
          readinessProbe:        # 就绪探针：不通过 → 从 Service 摘流量（不杀 Pod）
            httpGet: { path: /health, port: 8000 }
            initialDelaySeconds: 5
            periodSeconds: 5
            failureThreshold: 2
          livenessProbe:         # 存活探针：不通过 → 重启容器
            httpGet: { path: /health, port: 8000 }
            periodSeconds: 10
            failureThreshold: 3
          # 优雅退出：收到 SIGTERM 后先停止接新请求，处理完存量再退出
          lifecycle:
            preStop:
              exec:
                command: ["sh", "-c", "sleep 10"]
```

> [!warning] readiness 和 liveness 千万别搞混
> - **readinessProbe 失败** → Pod 被移出 Service 的负载均衡列表（不再接新流量），但**不会被重启**。适合「启动中」「临时过载」「依赖的数据库抖动」等场景。
> - **livenessProbe 失败** → K8s 认为它死了，**直接重启容器**。所以存活探针的检查项要极简（一个不依赖数据库的 `/health` 就够），否则数据库一抖，所有 Pod 会被集体重启，雪上加霜。
> - 两者都失败会怎样？先摘流量，再重启。

### ⑥ Service `04-service.yaml`

```yaml
apiVersion: v1
kind: Service
metadata:
  name: order-service
  namespace: order-prod
spec:
  type: ClusterIP                # 仅集群内可访问，对外靠 Ingress
  selector:
    app: order-service           # ← 靠标签选中上面那 3 个 Pod
  ports:
    - port: 80                   # Service 的端口（集群内其他服务访问用）
      targetPort: 8000           # 转发到 Pod 的 8000
      protocol: TCP
      name: http
```

有了它，集群内任何服务都可以用固定地址访问订单服务：

```
http://order-service.order-prod.svc.cluster.local/api/orders
# 简写（同命名空间内）：http://order-service/api/orders
# 无论后端 3 个 Pod 怎么重建、IP 怎么变，这个地址永远有效
```

### ⑦ Ingress `05-ingress.yaml`

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: order-ingress
  namespace: order-prod
spec:
  ingressClassName: traefik          # 用 K3s 内置的 Traefik 作为入口控制器
  rules:
    - host: api.shop.example.com
      http:
        paths:
          # 一个 Ingress 可按路径把流量分发给不同 Service
          - path: /api/orders          # 订单相关 → order-service
            pathType: Prefix
            backend:
              service:
                name: order-service
                port:
                  number: 80
          - path: /api/users           # 用户相关 → user-service（另一个服务）
            pathType: Prefix
            backend:
              service:
                name: user-service
                port:
                  number: 80
  # 生产环境再配 TLS：
  # tls:
  #   - hosts: [api.shop.example.com]
  #     secretName: shop-tls-cert
```

Ingress 扮演的正是[[何为网关]]中讲的角色：集群的统一 HTTP 入口，按域名和路径把外部流量分发给内部不同的 Service。本文只部署了 order-service，`/api/users` 那条规则是为了说明 Ingress 的路由能力——将来上线 user-service 时，只需加一段 backend，入口地址不变。

### ⑧ 自动扩缩容 `06-hpa.yaml`

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: order-service-hpa
  namespace: order-prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: order-service
  minReplicas: 3
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70      # CPU 超过 limit 的 70% 就扩容
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300  # 缩容前观察 5 分钟，防抖动
```

## Step 5：部署与验证

### ① 一键应用所有清单

```bash
kubectl apply -f k8s/
```

```
namespace/order-prod created
secret/order-db-secret created
configmap/order-config created
deployment.apps/order-service created
service/order-service created
ingress.networking.k8s.io/order-ingress created
horizontalpodautoscaler.autoscaling/order-service-hpa created
```

### ② 观察 Pod 起来的过程

```bash
kubectl get pods -n order-prod -w     # -w 持续观察
```

```
NAME                             READY   STATUS              AGE
order-service-7d9f8b6c5-abcde    0/1     ContainerCreating   0s
order-service-7d9f8b6c5-abcde    0/1     Running             3s
order-service-7d9f8b6c5-abcde    1/1     Running             8s    ← 就绪探针通过
order-service-7d9f8b6c5-fghij    0/1     ContainerCreating   0s
order-service-7d9f8b6c5-fghij    1/1     Running             9s
order-service-7d9f8b6c5-klmno    1/1     Running             10s
```

### ③ 验证副本分布（是否真的打散到三台机器）

```bash
kubectl get pods -n order-prod -o wide
```

```
NAME                             READY  STATUS    NODE      IP
order-service-7d9f8b6c5-abcde    1/1    Running   node-01   10.42.0.15
order-service-7d9f8b6c5-fghij    1/1    Running   node-02   10.42.1.22
order-service-7d9f8b6c5-klmno    1/1    Running   node-03   10.42.2.18
```

三台机器各一个 Pod，任何一台宕机都只损失 1/3 容量。

### ④ 验证 Service 和 Ingress

```bash
kubectl get svc,ingress -n order-prod
```

```
NAME                    TYPE        CLUSTER-IP     PORT(S)
service/order-service   ClusterIP   10.43.112.88   80/TCP

NAME                              CLASS     HOSTS                 ADDRESS        PORTS
ingress.networking.k8s.io/order   traefik   api.shop.example.com  192.168.1.11   80
```

```bash
# 配好 DNS 或本地 hosts 后，从外部访问
curl http://api.shop.example.com/api/orders/1001 -H "X-Api-Key: sk-xxx"
```

```json
{"code":0,"message":"success","data":{"id":1001,"user_id":1,"item":"机械键盘","amount":399.0,"status":"paid"}}
```

流量路径走通了：

```
curl → DNS → 192.168.1.11:80（Traefik Ingress）
     → Service order-service (10.43.112.88:80)
     → 负载均衡到 3 个 Pod 之一 (10.42.x.x:8000)
     → FastAPI 处理 → 查 MySQL(192.168.1.20) → 返回 JSON
```

## Step 6：日常运维——K8s 真正省心的地方

### ① 故障自愈：删掉一个 Pod 试试

```bash
kubectl delete pod order-service-7d9f8b6c5-fghij -n order-prod
```

```
pod "order-service-7d9f8b6c5-fghij" deleted

# 立刻再看
kubectl get pods -n order-prod
NAME                             READY   STATUS              AGE
order-service-7d9f8b6c5-abcde    1/1     Running             25m
order-service-7d9f8b6c5-klmno    1/1     Running             25m
order-service-7d9f8b6c5-pqrst    0/1     ContainerCreating   1s   ← 自动补上了！
```

**没有任何人工干预**。控制器发现「实际 2 个 ≠ 期望 3 个」，立刻新建一个。整台服务器宕机也是同样机制（kubelet 失联超时后，上面的 Pod 会被调度到其他节点重建）。

### ② 手动扩容：应对可预期的流量高峰

```bash
kubectl scale deployment order-service -n order-prod --replicas=6
kubectl get pods -n order-prod    # 几秒后 6 个 Running
```

高峰过后：

```bash
kubectl scale deployment order-service -n order-prod --replicas=3
```

或者交给 HPA 自动做（Step 4 已配好）：

```bash
kubectl get hpa -n order-prod
```

```
NAME                REFERENCE                  TARGETS   MINPODS  MAXPODS  REPLICAS
order-service-hpa   Deployment/order-service   45%/70%   3        10       3
```

### ③ 滚动升级：不停机发新版本

只需改一个数字（镜像 tag），或用命令直接设置：

```bash
# 方式一：改 k8s/03-deployment.yaml 里的 image tag 为 v1.4.0，然后
kubectl apply -f k8s/03-deployment.yaml

# 方式二：命令行直接更新
kubectl set image deployment/order-service \
  order-service=harbor.example.com/order/order-service:v1.4.0 \
  -n order-prod
```

```bash
kubectl rollout status deployment/order-service -n order-prod
```

```
Waiting for deployment "order-service" rollout to finish: 1 out of 3 updated replicas are available...
Waiting for deployment "order-service" rollout to finish: 2 out of 3 updated replicas are available...
deployment "order-service" successfully rolled out
```

内部发生了什么（`maxSurge=1, maxUnavailable=0` 保证零中断）：

```
时刻 T0:  [v1.3.0] [v1.3.0] [v1.3.0]                    ← 3 个旧版，容量 3
时刻 T1:  [v1.3.0] [v1.3.0] [v1.3.0] [v1.4.0启动中]      ← 先起新的（surge）
时刻 T2:  [v1.3.0] [v1.3.0] [v1.4.0✓] [v1.4.0启动中]     ← 新的就绪了，才杀一个旧的
时刻 T3:  [v1.3.0] [v1.4.0✓] [v1.4.0✓] [v1.4.0启动中]
时刻 T4:  [v1.4.0✓] [v1.4.0✓] [v1.4.0✓]                  ← 全部升级完成
           全程可用副本数始终 ≥ 3，用户无感知
```

> [!tip] 为什么能做到零中断？
> 新 Pod 必须**通过 readinessProbe** 才会被加入 Service 的流量列表；只有新 Pod 就绪了，K8s 才会终止一个旧 Pod。所以升级过程中不存在「旧的停了新的还没好」的空档。

### ④ 一键回滚：新版本有 Bug

```bash
# 看历史版本
kubectl rollout history deployment/order-service -n order-prod
```

```
REVISION  CHANGE-CAUSE
3         image: v1.3.0
4         image: v1.4.0
```

```bash
# 回到上一版
kubectl rollout undo deployment/order-service -n order-prod
# 或指定回到第 3 版
kubectl rollout undo deployment/order-service -n order-prod --to-revision=3
```

```
deployment.apps/order-service rolled back
```

几秒钟内全部 Pod 换回 v1.3.0。**回滚之所以如此简单，是因为镜像是不可变的**——旧镜像一直躺在 Harbor 里，换回去就行。这也是前面强调「别用 latest 标签」的原因：用 latest 你就没有「旧版本」可回了。

### ⑤ 常用运维命令速查

```bash
# ── 看状态 ──
kubectl get pods -n order-prod -o wide      # Pod 列表及所在节点
kubectl get all -n order-prod               # 该命名空间下所有资源
kubectl describe pod <pod名> -n order-prod   # 详情+事件（排错第一入口！）

# ── 看日志 ──
kubectl logs <pod名> -n order-prod                    # 当前日志
kubectl logs <pod名> -n order-prod -f                 # 实时跟踪
kubectl logs <pod名> -n order-prod --previous         # 上一次崩溃前的日志（关键！）
kubectl logs -l app=order-service -n order-prod --tail=100   # 所有副本一起看

# ── 进容器 ──
kubectl exec -it <pod名> -n order-prod -- sh          # 进入容器 shell
kubectl exec <pod名> -n order-prod -- env             # 看环境变量（验证配置注入）

# ── 排错 ──
kubectl get events -n order-prod --sort-by='.lastTimestamp' | tail -20
kubectl top pods -n order-prod                        # 实时资源占用
kubectl get pods -n order-prod -o yaml | grep -A5 lastState   # 看上次退出原因
```

## Step 7：可观测性——上线之后的日常

### Pod 状态异常怎么读

```bash
kubectl get pods -n order-prod
```

| STATUS | 含义 | 常见原因与下一步 |
| ---- | ---- | ---- |
| `Running` | 正常 | — |
| `Pending` | 还没被调度 | 资源不足 / 节点亲和性不满足 → `describe` 看 Events |
| `ContainerCreating` | 正在创建 | 拉镜像中 / 挂载卷失败；卡太久看 Events |
| `ImagePullBackOff` | 拉不到镜像 | 镜像名或 tag 写错 / 仓库凭据失效 / 网络不通 |
| `CrashLoopBackOff` | 反复崩溃重启 | 应用启动即报错 → `kubectl logs --previous` |
| `OOMKilled` | 内存超限被杀 | limits 太小或有内存泄漏 → 调大 limits 或查代码 |
| `Error` | 启动失败 | 命令写错 / 配置缺失 |
| `Terminating` | 正在退出 | 卡住多半是 preStop 或 finalizer |

**排查万能三步**（和[[计算机是如何组成的]]里的故障排查思路一致）：

```bash
kubectl describe pod <pod名> -n order-prod    # ① 看 Events，80% 的问题这里就写了
kubectl logs <pod名> -n order-prod --previous # ② 看崩溃前的日志
kubectl exec -it <pod名> -n order-prod -- sh  # ③ 进容器现场排查（配置、依赖连通性）
```

例如数据库连不上时，`describe` 的 Events 里通常直接写着：

```
Warning  Unhealthy  2m  kubelet  Readiness probe failed: HTTP probe failed with statuscode: 503
Warning  BackOff    1m  kubelet  Back-off restarting failed container
```

再 `logs --previous` 就能看到应用自己的报错：`OperationalError: (2003, "Can't connect to MySQL server on '192.168.1.20'")`——一眼定位。

### 生产级监控栈

小集群起步可以只看 `kubectl top`，生产环境建议上标准组合（详见[[Devops工具和CICD流水线]]）：

| 层 | 工具 | 作用 |
| ---- | ---- | ---- |
| 指标 | **Prometheus + Grafana** | 采集 CPU/内存/QPS/延迟，出大盘和告警 |
| 日志 | **Loki** 或 EFK | 集中收集所有 Pod 日志，避免上机器 grep |
| 链路追踪 | **Jaeger / SkyWalking** | 一次请求跨多个服务的完整耗时链路 |
| 告警 | Alertmanager | 阈值触发推送到钉钉/企微/邮件 |

K3s 上一键安装监控栈：

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install kube-prom prometheus-community/kube-prometheus-stack \
  -n monitoring --create-namespace
kubectl port-forward -n monitoring svc/kube-prom-kube-prome-prometheus 9090:9090
# 浏览器打开 http://localhost:9090 即可查询指标
```

## 3.8 全流程回顾与检查清单

```
开发者本地
   │ git push --tag v1.3.0
   ▼
┌──────────────────────────────────────┐
│ CI 流水线（GitLab CI）                  │
│  单元测试 → 构建镜像 → Trivy 安全扫描     │
│  → 打双标签（v1.3.0 + commit SHA）      │
│  → 推送到 Harbor                        │
└──────────────┬───────────────────────┘
               │
               ▼
        Harbor 私有镜像仓库
        harbor.example.com/order/order-service:v1.3.0
               │ kubectl apply（或 Argo CD 自动同步）
               ▼
┌─────────────── K3s 集群（3 台服务器）────────────────┐
│ API Server 收到期望状态：3 副本 / v1.3.0             │
│      │                                              │
│ Scheduler 按资源余量+打散策略分配节点                  │
│      ▼                                              │
│ node-01        node-02        node-03              │
│ [Pod v1.3.0]   [Pod v1.3.0]   [Pod v1.3.0]        │
│      │              │              │               │
│ kubelet 拉镜像 → containerd 起容器 → 探针检查就绪      │
│      └──────────────┼──────────────┘               │
│                     ▼                              │
│         Service (ClusterIP) 负载均衡                 │
│                     ▼                              │
│         Traefik Ingress（域名/路径路由）              │
└─────────────────────┬──────────────────────────────┘
                      ▼
              外部用户 api.shop.example.com
                      
运行时持续发生的事：
  · 控制器循环：Pod 挂了自动补，节点宕了自动迁
  · HPA：CPU > 70% 自动扩容到最多 10 副本
  · Prometheus：采集指标，异常告警
  · 发版：改 tag → 滚动升级 → 有问题一键回滚
```

### 上线检查清单

- [ ] Dockerfile 用多阶段构建，最终镜像不含编译工具链
- [ ] 容器以非 root 用户运行
- [ ] 镜像用明确版本号，**不用 latest**
- [ ] 敏感信息走 Secret，**不在代码和镜像里**
- [ ] 配置走 ConfigMap / 环境变量，同一镜像可跑多环境
- [ ] `.dockerignore` 排除 .git、测试、文档
- [ ] CI 中做了单元测试和镜像漏洞扫描
- [ ] Deployment 设置了 `resources.requests/limits`
- [ ] 配齐三种探针（startup / readiness / liveness），且存活探针不依赖外部服务
- [ ] 副本数 ≥ 2，并用 `topologySpreadConstraints` 打散到不同节点
- [ ] 滚动升级设 `maxUnavailable: 0`，保证零中断
- [ ] `revisionHistoryLimit` ≥ 3，确保能回滚
- [ ] 对外只通过 Ingress 暴露，Service 用 ClusterIP
- [ ] 有状态服务（数据库）放集群外或用托管服务
- [ ] 监控告警就位（CPU / 内存 / 重启次数 / 探针失败 / 5xx 率）
- [ ] 日志集中收集，不用登机器 grep

---

# 总结

## 三个问题的一句话回答

1. **Docker 为何诞生、是什么**：为了解决「环境不一致、虚拟机太重、资源利用率低且交付慢」三大痛点；它用 Linux 内核的 Namespace（隔离视图）+ Cgroups（限制资源）+ UnionFS（分层镜像）把应用和除内核外的全部依赖打包成标准单元，一次构建处处运行。
2. **镜像/容器/仓库的关系**：Dockerfile 是菜谱，镜像是只读的预制料理包（模板/类），容器是加热后端上桌的那盘菜（运行实例/对象），仓库是超市货架，Docker Hub 是全球最大的那家公共超市（公司内部业务镜像放私有仓库 Harbor）。
3. **容器/微服务/云原生的关系**：微服务决定「怎么拆」，容器决定「怎么装和跑」，K8s 决定「一堆容器怎么自动管」，三者加上 CI/CD 与可观测性共同构成云原生。
4. **K8s/K3s 为何诞生、是什么**：Docker 管得了单个容器，管不了 20 台机器上的 200 个容器——调度、自愈、扩缩容、滚动升级、服务发现、负载均衡都需要自动化，于是有了 K8s（源自 Google Borg）。K3s 是它的轻量发行版，砍掉大规模才需要的部件，打包成单个二进制，512MB 内存可跑，但 API 完全兼容——中小团队生产、边缘计算、学习入门的首选。
5. **全流程**：写 Dockerfile → CI 构建并推送镜像 → 装 K3s 集群 → 写 YAML 声明期望状态 → `kubectl apply` → K8s 自动调度、拉起、探针检查、接入流量 → 日常靠 rollout/scale/undo 和监控告警运维。

## 心智模型的三次跃迁

| 阶段 | 你说的话 | 谁来干活 |
| ---- | ---- | ---- |
| **裸机部署** | 「SSH 上去，装 Python，配 Nginx，启动脚本」 | 人 |
| **Docker 容器化** | 「用这个镜像启动一个容器」 | 人下命令，Docker 执行 |
| **K8s/K3s 编排** | 「我要 3 个健康的副本，一直如此」 | **人只声明目标，集群自己维持** |

最后这一步的思维转变最难也最重要：**在 K8s 世界里，你不再操作「动作」，而是维护「状态」**。想改生产环境，不是登机器敲命令，而是改一行 YAML 提个 PR——因为 Git 里的那份 YAML，就是集群唯一的事实来源。

## 相关阅读

- [[容器化技术]] —— Dockerfile 详解、容器化 vs 虚拟化、镜像分层
- [[Devops工具和CICD流水线]] —— CI/CD 工具链选型、Harbor、GitOps（Argo CD）、监控告警体系
- [[计算机是如何组成的]] —— 操作系统与 Linux 故障排查基础
- [[何为网关]] —— Ingress 承担的正是 API 网关的角色
- [[RESTful接口设计风格]] —— 订单服务对外暴露的 API 该怎么设计
- [[2 现代网站架构设计]] —— 从单机 LNMP 到微服务集群的架构演进
- [[后端基础知识]] —— 一次请求的完整旅程