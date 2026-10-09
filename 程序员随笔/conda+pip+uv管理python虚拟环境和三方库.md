
> 三者定位一句话总结：
>
> - **conda**：管"环境"最省心（Python 解释器本身也能管）
> - **pip**：管"包"最通用（PyPI 全量生态）
> - **uv**：管"包"最快速（Rust 编写，pip 的现代替代品，速度快 10~100 倍）

---

## 一、Miniconda 虚拟环境管理

### 1.1 查询环境

```bash
# 查看所有虚拟环境（两种方式等价）
conda env list
conda info --envs

# 输出示例：
# base                  *  D:\miniconda3
# py310                    D:\miniconda3\envs\py310
# ml                       D:\miniconda3\envs\ml
# 带 * 号的表示当前激活的环境

# 查看当前环境已安装的包
conda list

# 查看当前环境信息（Python 版本、路径等）
conda info

# 查看某个包的详细信息
conda list numpy
```

### 1.2 创建环境

```bash
# 基本用法：-n 指定环境名，python= 指定 Python 版本
conda create -n py310 python=3.10

# 创建时顺便安装常用库
conda create -n ml python=3.10 numpy pandas scikit-learn

# 在指定路径创建环境（-p 前缀方式，适合把环境放进项目目录）
conda create -p ./envs python=3.10

# 克隆已有环境（复制一份，常用于"怕装坏"的场景）
conda create -n ml_bak --clone ml

# 从 environment.yml 文件创建环境（团队共享/复现环境）
conda env create -f environment.yml
```

### 1.3 激活与退出环境

```bash
# 激活环境
conda activate py310

# Windows 下如果提示需要先初始化，执行一次即可
conda init powershell    # 或 conda init cmd.exe

# 切换到另一个环境（无需先退出）
conda activate ml

# 退出当前环境
conda deactivate
```

### 1.4 删除环境

```bash
# 删除整个环境（-n 按名字删）
conda env remove -n py310
conda remove -n py310 --all    # 等价写法

# 删除指定路径的环境（-p 方式创建的）
conda env remove -p ./envs

# 只删除环境中的某个包，不删环境
conda remove -n ml numpy
```

### 1.5 环境的导出与迁移

```bash
# 导出环境配置到 yml（推荐，跨平台可用）
conda env export > environment.yml

# 只导出自己手动装过的包（不含依赖链，更干净）
conda env export --from-history > environment.yml

# 也可以导出为 pip 风格的要求清单
conda list --explicit > spec-list.txt
conda create -n newenv --file spec-list.txt
```

environment.yml 示例：

```yaml
name: ml
channels:
  - conda-forge
  - defaults
dependencies:
  - python=3.10
  - numpy
  - pandas
  - pip
  - pip:
      - uv
      - requests
```

---

## 二、合理使用 conda、pip、uv

### 2.1 三者的分工与优先级

| 工具  | 包来源                    | 优点                                                  | 缺点                             |
| ----- | ------------------------- | ----------------------------------------------------- | -------------------------------- |
| conda | Anaconda/conda-forge 频道 | 能装非 Python 依赖（CUDA、MKL、gcc 等），环境隔离彻底 | 频道包数量有限，解析慢           |
| pip   | PyPI                      | 包最全最新，通用标准                                  | 不能装 Python 解释器和二进制依赖 |
| uv    | PyPI                      | 极快、自带 venv 管理和项目锁定                        | 较新，个别场景生态仍在完善       |

**推荐实践原则：**

1. **环境用 conda 建**（尤其涉及科学计算、深度学习需要 CUDA 时）
2. **conda 有的包优先用 conda 装**（避免二进制兼容问题）
3. **conda 没有的包再用 pip/uv 装**
4. **同一环境内 pip 和 uv 二选一，不要混用**（两者的安装记录方式一致，但混着来回操作容易乱）
5. **pip/uv 装的包永远放在最后装**，避免 conda 后续操作覆盖掉

```bash
# 典型的合理安装顺序
conda create -n proj python=3.10
conda activate proj
conda install numpy pandas          # conda 频道有的先装
pip install some-rare-package       # conda 没有的再用 pip/uv
```

### 2.2 pip 常用命令

```bash
# 安装 / 卸载 / 升级
pip install requests
pip install requests==2.31.0        # 指定版本
pip install "requests>=2.28,<3.0"   # 版本范围
pip uninstall requests
pip install --upgrade requests

# 从依赖清单安装（项目复现的核心方式）
pip install -r requirements.txt

# 导出当前环境的依赖清单
pip freeze > requirements.txt

# 查看包信息
pip list                # 列出所有已装包
pip show requests       # 查看某个包的版本、依赖、安装位置
pip list --outdated     # 查看哪些包有新版本

# 使用国内镜像加速（清华源）
pip install requests -i https://pypi.tuna.tsinghua.edu.cn/simple

# 永久配置镜像源
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 检查依赖是否有冲突（排查问题第一步）
pip check
```

### 2.3 uv 常用命令

uv 定位是"一个工具替代 pip + pip-tools + virtualenv + pyenv"，速度极快。

```bash
# 安装 uv 本身
pip install uv
# 或官方脚本（Windows PowerShell）：
# irm https://astral.sh/uv/install.ps1 | iex

# ---------- 虚拟环境管理（可以不用 conda） ----------
uv venv                      # 在当前目录创建 .venv
uv venv --python 3.10        # 指定 Python 版本（没有会自动下载）
.venv\Scripts\activate       # Windows 激活
source .venv/bin/activate    # Linux/Mac 激活

# ---------- 直接当 pip 用 ----------
uv pip install requests              # 安装，速度远快于 pip
uv pip install -r requirements.txt   # 从清单安装
uv pip freeze > requirements.txt     # 导出清单
uv pip list
uv pip show requests
uv pip uninstall requests
uv pip sync requirements.txt   # 同步：让环境和清单完全一致（多删少补）

# ---------- 项目管理模式（推荐用于正式项目） ----------
uv init myproject            # 初始化项目，生成 pyproject.toml
cd myproject
uv add requests pandas       # 添加依赖（自动写入 pyproject.toml + 生成 uv.lock）
uv add "numpy>=1.24"         # 带版本约束
uv remove pandas             # 移除依赖
uv sync                      # 按 uv.lock 精确复现环境（团队协作核心命令）
uv lock                      # 重新生成 uv.lock（修改 pyproject.toml 后）
uv lock --upgrade            # 升级锁文件
uv run python main.py        # 在项目环境中运行脚本（无需手动激活）
uv run pytest                # 跑测试同理

# ---------- 还能管理 Python 版本 ----------
uv python list               # 查看可用 Python 版本
uv python install 3.11       # 安装指定版本 Python
```

### 2.4 uv 项目模式的工作流

```bash
uv init proj && cd proj
uv add fastapi uvicorn        # 依赖自动记录到 pyproject.toml
uv add --dev pytest ruff      # 开发依赖单独分组
uv run uvicorn main:app       # 直接运行，uv 自动保证环境是最新的
```

产出的关键文件：

- `pyproject.toml`：声明"我要什么"（依赖及版本范围），提交到 git
- `uv.lock`：锁定"具体装什么"（精确版本 + 哈希），提交到 git，保证所有人环境完全一致
- `.venv/`：实际的虚拟环境，不提交到 git

> 这套 `pyproject.toml + lock 文件` 的模式和前端 npm 的 `package.json + package-lock.json` 是一个思想。

---

## 三、实战：三方库依赖冲突问题

### 3.1 冲突是怎么产生的

典型报错：

```text
ERROR: pip's dependency resolver does not currently take into account...
some-package 2.0 requires numpy>=1.24, but you have numpy 1.21 which is incompatible.
```

常见原因：

1. **A 库要求 numpy>=1.24，B 库要求 numpy<1.22**——两个库的版本约束交集为空
2. **conda 和 pip 在同一环境混装**，各自维护的安装记录打架
3. **长期使用一个环境不重建**，历史包层层覆盖，环境"脏"了
4. **requirements.txt 只写了直接依赖没锁版本**，不同时间安装解析出不同结果

### 3.2 排查流程

```bash
# 第 1 步：先看冲突全貌
pip check                     # 列出所有依赖不兼容的地方

# 第 2 步：定位是谁依赖了冲突的包
pip show numpy                # 看 Required-by 字段，谁在用 numpy
pip index versions numpy      # 看该包有哪些可用版本

# 第 3 步：查看两个"打架"的库各自的版本约束
pip show package-a package-b  # 看 Requires 字段

# uv 用户可以直接用解析器试算（不会真的安装）
uv pip compile requirements.in -o /dev/null   # 解析失败会明确指出冲突链
```

### 3.3 解决方案（按优先级）

**方案一：调整版本，找到兼容交集（首选）**

```bash
# 把冲突包降级/升级到双方都接受的版本
pip install "numpy>=1.24,<1.27"

# 或者升级限制太死的那个库，新版可能已放宽约束
pip install --upgrade package-b
```

**方案二：环境隔离——一个项目一个环境（治本）**

冲突的两个库如果服务于不同项目，就不该在同一个环境里：

```bash
conda create -n proj_a python=3.10
conda create -n proj_b python=3.11
# 各自装各自的依赖，永不冲突
```

甚至同一项目的不同模块冲突严重时，也可以拆成两个环境/两个微服务，通过接口通信。

**方案三：用锁文件固化一套能跑通的组合（团队协作必备）**

手工调通一套版本后立刻锁定：

```bash
# pip 路线：用 pip-tools 生成锁定文件
pip install pip-tools
# requirements.in 只写直接依赖：
#   fastapi
#   numpy>=1.24
pip-compile requirements.in -o requirements.txt   # 生成全量锁定版本
pip-sync requirements.txt                          # 精确同步环境

# uv 路线：天然自带锁定
uv lock      # 生成/更新 uv.lock
uv sync      # 所有人、所有机器装出来的环境完全一致
```

**方案四：重建环境（环境已经烂掉时最快）**

```bash
conda env remove -n proj
conda env create -f environment.yml    # 或 uv sync
```

**方案五：实在无法调和时**

- 找冲突库的替代库（功能相似但依赖更轻）
- 查 GitHub issue，通常有人踩过同样的坑，等官方放宽约束或临时用 `--no-deps` 强装（有风险，最后手段）
- 极端场景用容器隔离（Docker），把不同依赖组合放进不同镜像

### 3.4 预防冲突的好习惯

1. **不要在 base 环境装任何三方库**，base 只留 conda 自身
2. **一个项目一个独立环境**，环境跟着项目走
3. **项目必须有依赖声明文件**（`requirements.txt` 或 `pyproject.toml + lock`），并锁定版本
4. **conda 装完再 pip/uv，pip/uv 装完尽量别再 conda install**
5. **升级任何核心库（numpy/torch 等）前先备份环境**：`conda create -n bak --clone proj`
6. 定期用 `pip check` 体检

---

## 四、速查总结

```bash
# ===== conda 环境 =====
conda env list                            # 查
conda create -n env python=3.10           # 增
conda activate env / conda deactivate     # 切换/退出
conda env remove -n env                   # 删
conda env export > environment.yml        # 导出
conda env create -f environment.yml       # 复现

# ===== pip =====
pip install pkg / pip uninstall pkg       # 装/删
pip install -r requirements.txt           # 批量装
pip freeze > requirements.txt             # 导出
pip check                                 # 查冲突
pip list --outdated                       # 查可升级

# ===== uv =====
uv venv --python 3.10                     # 建环境
uv pip install -r requirements.txt        # pip 式用法
uv init / uv add / uv remove              # 项目式用法
uv sync                                   # 按锁文件复现
uv run python main.py                     # 免激活运行
```
