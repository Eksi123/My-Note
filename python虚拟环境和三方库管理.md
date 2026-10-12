# Python 虚拟环境和三方库管理

## 一、Miniconda + Conda + Pip

Conda 是环境管理器也是包管理器，Pip 是 Python 官方包管理器，两者可配合使用。

### 虚拟环境管理

| 操作 | 命令 |
|------|------|
| 创建 | `conda create -n myenv python=3.11` |
| 激活 | `conda activate myenv` |
| 退出 | `conda deactivate` |
| 查看所有环境 | `conda env list` |
| 删除 | `conda env remove -n myenv` |
| 克隆 | `conda create -n newenv --clone myenv` |

### 三方库管理

| 操作 | Conda | Pip |
|------|-------|-----|
| 安装 | `conda install numpy` | `pip install numpy` |
| 卸载 | `conda remove numpy` | `pip uninstall numpy` |
| 查看已装 | `conda list` | `pip list` |
| 搜索 | `conda search numpy` | `pip index versions numpy` |
| 升级 | `conda update numpy` | `pip install --upgrade numpy` |

> 优先用 `conda install`，找不到的包再用 `pip install`。

### 依赖导出与安装

| 操作 | Conda | Pip |
|------|-------|-----|
| 导出 | `conda env export > environment.yml` | `pip freeze > requirements.txt` |
| 仅导出手动安装 | `conda env export --from-history > environment.yml` | — |
| 安装 | `conda env create -f environment.yml` | `pip install -r requirements.txt` |

---

## 二、UV

UV 是 Rust 编写的超高速 Python 包和环境管理器，兼容 Pip 命令风格，速度提升 10-100 倍。

### 虚拟环境管理

| 操作 | 命令 |
|------|------|
| 创建（当前目录） | `uv venv` |
| 指定 Python 版本 | `uv venv --python 3.11` |
| 指定路径 | `uv venv .venv` |
| 激活 | `source .venv/bin/activate`（Linux）/ `.venv\Scripts\activate`（Windows） |
| 退出 | `deactivate` |
| 删除 | 直接删除 `.venv` 文件夹即可 |

### 三方库管理

| 操作 | 命令 |
|------|------|
| 安装 | `uv pip install numpy` |
| 卸载 | `uv pip uninstall numpy` |
| 查看已装 | `uv pip list` |
| 查看某包信息 | `uv pip show numpy` |
| 升级 | `uv pip install --upgrade numpy` |

> `uv run python script.py` 可直接在项目的虚拟环境中运行脚本，无需手动激活。

### 依赖导出与安装

| 操作 | 命令 |
|------|------|
| 导出 | `uv pip freeze > requirements.txt` |
| 安装 | `uv pip install -r requirements.txt` |

### 项目级依赖管理（uv 原生）

UV 提供了类 Cargo 的项目管理模式，使用 `pyproject.toml` + `uv.lock`：

| 操作 | 命令 |
|------|------|
| 初始化项目 | `uv init` |
| 添加依赖 | `uv add numpy` |
| 移除依赖 | `uv remove numpy` |
| 查看依赖树 | `uv tree` |
| 同步安装（按 lock 文件） | `uv sync` |
| 生成 lock 文件 | `uv lock` |
| 导出为 requirements.txt | `uv export --format requirements-txt > requirements.txt` |

> 新项目推荐用 `uv add/remove` + `uv.lock`，可锁定精确依赖版本，保证环境可复现。
