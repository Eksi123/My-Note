# Python 虚拟环境和三方库管理

## 一、Miniconda + Conda + Pip

Conda 是环境管理器也是包管理器，Pip 是 Python 官方包管理器，两者可配合使用。

### 虚拟环境管理

| 操作         | 命令                                     |
| ------------ | ---------------------------------------- |
| 创建         | `conda create -n myenv python=3.11`    |
| 激活         | `conda activate myenv`                 |
| 退出         | `conda deactivate`                     |
| 查看所有环境 | `conda env list`                       |
| 删除         | `conda env remove -n myenv`            |
| 克隆         | `conda create -n newenv --clone myenv` |

### 三方库管理

| 操作     | Conda                   | Pip                             |
| -------- | ----------------------- | ------------------------------- |
| 安装     | `conda install numpy` | `pip install numpy`           |
| 卸载     | `conda remove numpy`  | `pip uninstall numpy`         |
| 查看已装 | `conda list`          | `pip list`                    |
| 搜索     | `conda search numpy`  | `pip index versions numpy`    |
| 升级     | `conda update numpy`  | `pip install --upgrade numpy` |

> 优先用 `conda install`，找不到的包再用 `pip install`。

### 依赖导出与安装

| 操作           | Conda                                                 | Pip                                 |
| -------------- | ----------------------------------------------------- | ----------------------------------- |
| 导出           | `conda env export > environment.yml`                | `pip freeze > requirements.txt`   |
| 仅导出手动安装 | `conda env export --from-history > environment.yml` | —                                  |
| 安装           | `conda env create -f environment.yml`               | `pip install -r requirements.txt` |

---

## 二、UV

UV 是 Rust 编写的超高速 Python 包和环境管理器，兼容 Pip 命令风格，速度提升 10-100 倍。UV 提供了类 Cargo 的项目管理模式，使用 `pyproject.toml` + `uv.lock`。

### 场景一：新建一个 UV 项目

从零开始创建自己的项目，完整管理环境、依赖和 lock 文件。

#### 1. 初始化项目

```bash
# 在当前目录初始化项目（生成 pyproject.toml、.python-version 等）
uv init my-project
cd my-project

# 或在已有目录中初始化
uv init

# 初始化时指定 Python 版本
uv init my-project --python 3.11

# 查看当前项目使用的 Python 版本
uv python find
```

初始化后会生成以下文件：

```
my-project/
├── pyproject.toml      # 项目配置和依赖声明
├── .python-version     # Python 版本锁定文件
├── README.md
└── src/
    └── my_project/
        └── __init__.py
```

> `uv python pin` 会将版本写入 `.python-version` 文件，UV 会自动下载对应的 Python 版本（无需手动安装）。

#### 2. 安装 / 卸载 / 管理依赖

| 操作           | 命令                          |
| -------------- | ----------------------------- |
| 添加依赖       | `uv add numpy`              |
| 添加指定版本   | `uv add "numpy>=1.24,<2.0"` |
| 添加开发依赖   | `uv add --dev pytest ruff`  |
| 移除依赖       | `uv remove numpy`           |
| 查看依赖树     | `uv tree`                   |
| 查看已安装的包 | `uv pip list`               |

> `uv add` / `uv remove` 会自动更新 `pyproject.toml` 和 `uv.lock`。

#### 3. 生成与管理 Lock 文件

```bash
# 手动生成 / 更新 lock 文件
uv lock

# 更新所有依赖到最新兼容版本
uv lock --upgrade

# 更新某个特定依赖
uv lock --upgrade-package numpy

# 导出为 requirements.txt（兼容 pip）
uv export --format requirements-txt > requirements.txt
```

> `uv.lock` 锁定了所有依赖的精确版本和哈希值，确保团队和 CI 环境完全一致。

---

### 场景二：Clone 别人的 UV 项目

从远程仓库克隆一个已有 UV 项目，快速搭建开发环境。

#### 1. 克隆并初始化项目

```bash
# 克隆仓库
git clone https://github.com/user/project.git
cd project

# 一键同步：自动下载 Python 版本 + 创建虚拟环境 + 安装所有依赖
uv sync
```

> `uv sync` 会根据 `.python-version` 自动下载 Python，根据 `uv.lock` 安装精确版本的依赖，一条命令搞定环境搭建。

#### 2. 常用同步操作

| 操作                       | 命令                     |
| -------------------------- | ------------------------ |
| 基础同步（安装所有依赖）   | `uv sync`              |
| 包含开发依赖               | `uv sync --dev`        |
| 仅安装生产依赖（排除 dev） | `uv sync --no-dev`     |
| 安装特定依赖组             | `uv sync --extra docs` |
| 强制重新同步               | `uv sync --reinstall`  |

#### 3. 日常开发

```bash
# 拉取最新代码后，同步依赖
git pull
uv sync

# 运行项目
uv run python main.py

# 需要新增依赖时
uv add requests
```

---

### 场景三：切换 Python 版本

项目中途需要更换 Python 版本（比如从 3.11 切到 3.12），操作步骤如下：

#### 1. 切换 Python 版本

```bash
# 方法一：修改 .python-version 文件（推荐）
uv python pin 3.12

# 方法二：同时修改 pyproject.toml 中的 requires-python
# 手动编辑 pyproject.toml，修改 requires-python 字段
requires-python = ">=3.12"
```

> `uv python pin` 只修改 `.python-version`，影响当前项目的 Python 解释器选择。
> 如果依赖有版本范围限制，还需要同步修改 `pyproject.toml` 中的 `requires-python`。

#### 2. 处理依赖

切换 Python 版本后，原有的虚拟环境和 lock 文件可能不兼容，需要重新同步：

```bash
# 删除旧的虚拟环境
uv python pin 3.12       # 先切换版本
rm -rf .venv             # 删除旧虚拟环境（Windows: rmdir /s .venv）

# 重新锁定依赖（生成适配新 Python 版本的 lock 文件）
uv lock --upgrade

# 重新同步安装
uv sync
```

| 情况                              | 操作                                                                           |
| --------------------------------- | ------------------------------------------------------------------------------ |
| 小版本升级（如 3.11.8 → 3.11.9） | `uv python pin 3.11` → `uv sync` 即可，依赖通常兼容                       |
| 大版本升级（如 3.11 → 3.12）     | `uv python pin 3.12` → 删 `.venv` → `uv lock --upgrade` → `uv sync` |
| 某个包不兼容新版本                | `uv add "package@latest"` 升级到兼容版本，或锁定到兼容的旧版本               |

#### 3. 查看可用和已安装的 Python 版本

```bash
# 查看 UV 已安装的 Python 版本
uv python list --only-installed

# 查看所有可安装的 Python 版本
uv python list

# 手动安装某个 Python 版本
uv python install 3.12

# 查看当前项目使用的 Python
uv python find
```

> UV 会自动管理 Python 版本的下载和安装，不需要借助 pyenv 或其他工具。

---

### UV 常用命令速查

| 操作                     | 命令                                                       |
| ------------------------ | ---------------------------------------------------------- |
| 初始化项目               | `uv init`                                                |
| 指定 Python 版本         | `uv python pin 3.11`                                     |
| 添加依赖                 | `uv add numpy`                                           |
| 移除依赖                 | `uv remove numpy`                                        |
| 生成 lock 文件           | `uv lock`                                                |
| 同步安装（按 lock 文件） | `uv sync`                                                |
| 在环境中运行             | `uv run python main.py`                                  |
| 查看依赖树               | `uv tree`                                                |
| 导出为 requirements.txt  | `uv export --format requirements-txt > requirements.txt` |

> **核心原则**：新建项目用 `uv init` → `uv add` → `uv lock`；克隆项目用 `uv sync` 一步到位。
