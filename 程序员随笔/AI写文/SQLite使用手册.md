---
date: 2026-09-17
---
数据库的基本概念和MySQL命令详见 [[Mysql基本命令]]，本篇聚焦SQLite，并对比它与MySQL、本地文件存储三种数据管理方式的差异与适用场景。

## 一、SQLite介绍

SQLite是一个**嵌入式（进程内）关系型数据库**，由D. Richard Hipp于2000年发布，是当今世界上部署量最大的数据库引擎（几乎每一部手机、每一个浏览器里都有它）。它的核心特征可以概括为以下几点：

- **零配置、无服务器（Serverless）**：MySQL是C/S架构，需要单独安装、启动mysqld服务进程，客户端通过网络协议连接；SQLite没有服务进程，数据库引擎以**库的形式直接链接进你的应用程序**，读写数据库就是读写一个普通文件，进程内直接调用API，没有任何网络开销。
- **单文件存储**：一个数据库（含所有表、索引、数据）就是磁盘上的**一个 `.db` 文件**，复制该文件即完成备份，删除即完成卸载。
- **零依赖、极轻量**：核心代码就是一个C文件（sqlite3.c），跨平台且字节序无关，编译后体积不到1MB。
- **支持标准SQL**：支持大部分SQL-92标准，包括事务（ACID）、JOIN、子查询、触发器、视图等。
- **动态类型系统**：字段类型只是"建议"，同一列可以存不同类型的数据（详见下文类型亲和性）。
- **公有领域授权**：不是GPL/MIT，而是完全的Public Domain，商用无任何限制。

**谁在用它**：手机App本地存储（Android的`SQLiteDatabase`、iOS的Core Data底层）、浏览器（Chrome/Firefox的Cookie、历史记录）、微信小程序、Python标准库（`sqlite3`内置）、车载系统的本地配置与日志存储、各类桌面软件（如Obsidian的部分插件、Notion早期）等。

**命令行使用**：
```bash
# Windows安装：从 sqlite.org/download.html 下载 sqlite-tools-win-x64 压缩包，
# 解压得到 sqlite3.exe，将其所在目录加入PATH即可

sqlite3 mydata.db          # 打开（不存在则自动创建）数据库文件
sqlite3                    # 不带参数则为纯内存模式（退出即丢失）
```
进入交互命令行后的常用元命令（以`.`开头，SQLite专属，非SQL）：
```sql
.help                -- 查看所有元命令
.databases           -- 列出已附加的数据库文件
.tables              -- 列出所有表
.schema              -- 查看所有建表语句
.schema users        -- 查看users表的建表语句
.headers on          -- 查询结果显示列名
.mode column         -- 以列对齐方式显示结果（还有 .mode line / csv / table）
.import data.csv t   -- 导入CSV到表t
.backup bak.db       -- 热备份数据库
.quit                -- 退出
```

**SQL基本操作**（与MySQL高度一致，可对照 [[Mysql基本命令]]）：
```sql
-- 建表：SQLite自增主键写法为 INTEGER PRIMARY KEY AUTOINCREMENT
CREATE TABLE users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER DEFAULT 0,
    balance REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 增
INSERT INTO users(name, age, balance) VALUES('张三', 25, 100.5);
INSERT INTO users(name, age, balance) VALUES('李四', 30, 200.0), ('王五', 28, 50.0);

-- 查（SELECT/WHERE/ORDER BY/GROUP BY/HAVING 与MySQL完全相同）
SELECT * FROM users WHERE age > 25 ORDER BY balance DESC;
SELECT name, IFNULL(balance, 0) AS bal FROM users WHERE name LIKE '张%';

-- 改 / 删
UPDATE users SET balance = balance + 10 WHERE name = '张三';
DELETE FROM users WHERE id = 3;

-- 索引 / 视图 / 事务
CREATE INDEX idx_age ON users(age);
CREATE VIEW v_adult AS SELECT * FROM users WHERE age >= 18;
BEGIN TRANSACTION;
    UPDATE users SET age = age + 1;
    -- 出错则 ROLLBACK; 正常则 COMMIT;
COMMIT;
```

## 二、MySQL 与 SQLite 的差异对比

### 2.1 架构与部署差异（最根本的区别）

| 维度 | MySQL | SQLite |
| --- | --- | --- |
| 架构 | C/S架构，独立服务进程（默认端口3306） | 进程内嵌入式库，无服务、无端口 |
| 安装部署 | 需安装服务端+客户端，配置用户权限 | 无需安装，一个库文件+一个 `.db` 文件 |
| 数据存储 | 数据目录由服务端管理，多个文件 | 单个 `.db` 文件（附加日志文件 `-wal`/`-journal`） |
| 连接方式 | 需 host/port/user/password/database | 只需一个文件路径（或 `:memory:`） |
| 网络访问 | 支持多客户端跨机器并发访问 | 不支持网络访问，只能同进程或本地文件共享 |
| 权限管理 | 完整的用户、角色、库表级权限体系（DCL） | 无用户无密码，权限=文件系统权限 |
| 并发能力 | 高并发读写（行级锁，InnoDB） | **写操作锁整个库**，同一时刻只能一个写入者 |
| 数据量级 | 适合GB~TB级 | 官方建议单库不超过几百GB，实践多在MB级 |
| 备份 | mysqldump、xtrabackup 等工具 | 直接复制文件，或 `.backup` 命令 |

> **并发是选型的关键分水岭**：SQLite采用库级锁，默认一个写入会阻塞其他所有连接。可通过`PRAGMA journal_mode=WAL;`开启WAL模式，实现"多读+单写"并发，但依然不支持多写并发。如果你的场景是高并发写（如Web后端），必须选MySQL。

### 2.2 语法差异

大部分DDL/DML/DQL语句两者通用，差异集中在以下几点：

**（1）数据类型系统**

MySQL是**静态强类型**，声明什么类型就只能存什么类型；SQLite采用**动态类型 + 类型亲和性（Type Affinity）**，类型声明只是建议，实际存储类型由值决定。SQLite内部只有5种存储类：`NULL`、`INTEGER`、`REAL`、`TEXT`、`BLOB`。

```sql
-- SQLite中下面这些"类型名"最终都被归为5类亲和性之一
INTEGER / INT / BIGINT / TINYINT      --> INTEGER 亲和
REAL / DOUBLE / FLOAT / NUMERIC       --> REAL 亲和
TEXT / VARCHAR(255) / CHAR / CLOB     --> TEXT 亲和
BLOB                                  --> NONE 亲和（原样存储）
```

**（2）自增主键**
```sql
-- MySQL
id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT
-- SQLite（注意：必须写 INTEGER 而非 INT，AUTOINCREMENT可省略）
id INTEGER PRIMARY KEY AUTOINCREMENT
```
SQLite中`INTEGER PRIMARY KEY`本身就是rowid的别名，不写`AUTOINCREMENT`也会自增；写了`AUTOINCREMENT`则保证已删除的id不会被复用，但会额外维护`sqlite_sequence`表，略有性能开销。

**（3）MySQL有而SQLite没有的语法**
```sql
-- 存储过程、函数、触发器中的BEGIN...END复杂逻辑  （SQLite只有简单触发器）
CREATE PROCEDURE / CREATE FUNCTION / DELIMITER
-- 用户与权限管理（DCL整类）
CREATE USER / GRANT / REVOKE
-- 数据库层级的概念
CREATE DATABASE xxx;  USE xxx;   -- SQLite一个文件就是一个库，用 ATTACH 附加多库
-- 全文索引
FULLTEXT INDEX                    -- SQLite用 FTS5 虚拟表替代
-- 部分函数差异
IFNULL(a,b)  -->  SQLite也支持IFNULL，但没有MySQL的 IF(cond,a,b) 函数，用 CASE WHEN 替代
NOW()        -->  SQLite用 datetime('now','localtime') 或 CURRENT_TIMESTAMP
DATE_FORMAT  -->  SQLite用 strftime('%Y-%m-%d', created_at)
GROUP_CONCAT -->  两者都支持，但SQLite默认分隔符是逗号，MySQL可自定义
LIMIT a,b    -->  SQLite不支持 LIMIT 偏移,数量 写法，需写 LIMIT 数量 OFFSET 偏移
```

**（4）ALTER TABLE 能力**

MySQL的`ALTER TABLE`功能齐全（增删改字段、改类型、改列名）；SQLite的`ALTER TABLE`非常受限，**只支持重命名表和增加列**：
```sql
-- SQLite支持
ALTER TABLE users RENAME TO members;
ALTER TABLE users ADD COLUMN email TEXT;
-- SQLite不支持（MySQL支持）
ALTER TABLE users DROP COLUMN age;             -- 删列（3.35+版本已支持DROP COLUMN）
ALTER TABLE users MODIFY COLUMN age TEXT;      -- 改类型
ALTER TABLE users CHANGE old_name new_name INT; -- 改列名+类型
```
需要改结构时，SQLite的传统做法是"建新表→导数据→删旧表→重命名"四步走。

**（5）大小写敏感性**

MySQL表名在Linux下大小写敏感（Windows下不敏感），字段名不敏感；SQLite表名和字段名**一律不区分大小写**，但字符串比较默认区分大小写（`LIKE`对ASCII字母默认不区分）。

### 2.3 Python调用方式对比

**MySQL：需安装第三方驱动**
```python
# 需先安装：pip install pymysql   （或 mysql-connector-python / mysqlclient）
import pymysql

# 必须提供服务地址、端口、账号密码
conn = pymysql.connect(
    host="localhost", port=3306,
    user="root", password="123456",
    database="test_db", charset="utf8mb4"
)
cursor = conn.cursor()
cursor.execute("SELECT * FROM users WHERE age > %s", (25,))   # MySQL占位符是 %s
rows = cursor.fetchall()
for row in rows:
    print(row)

cursor.execute("INSERT INTO users(name, age) VALUES(%s, %s)", ("赵六", 22))
conn.commit()          # MySQL的DML同样需要显式commit

cursor.close()
conn.close()           # 必须手动关闭连接，否则占用服务端连接数
```

**SQLite：Python标准库自带，无需安装**
```python
import sqlite3          # Python内置，开箱即用

# 只需一个文件路径；":memory:" 表示纯内存库（测试常用，退出即销毁）
conn = sqlite3.connect("mydata.db")
cursor = conn.cursor()

# 占位符统一为 ?（与MySQL的 %s 不同，这是最常见的迁移坑）
cursor.execute("SELECT * FROM users WHERE age > ?", (25,))
rows = cursor.fetchall()
for row in rows:
    print(row)

# 批量插入：executemany
cursor.executemany("INSERT INTO users(name, age) VALUES(?, ?)",
                   [("张三", 25), ("李四", 30)])
conn.commit()          # SQLite同样默认非自动提交，写操作必须commit

cursor.close()
conn.close()
```

**关键差异小结（Python侧）**：

| 维度 | MySQL（pymysql） | SQLite（sqlite3） |
| --- | --- | --- |
| 依赖 | 需 pip 安装驱动 | 标准库自带 |
| 连接参数 | host/port/user/password/db | 只需文件路径 |
| SQL占位符 | `%s` | `?` |
| 并发/多进程 | 天然支持 | 多进程写同一文件易报 `database is locked` |
| 连接复用 | 需连接池（如DBUtils） | 单进程内可长连接，注意 `check_same_thread=False` 用于多线程 |
| ORM支持 | SQLAlchemy / Django ORM / PyMySQL 全支持 | 同样全支持（SQLAlchemy对SQLite支持完善） |

**SQLite 实用配置（PRAGMA）**：
```python
conn = sqlite3.connect("mydata.db")
conn.execute("PRAGMA journal_mode=WAL;")      # 开启WAL，提升并发读写能力
conn.execute("PRAGMA synchronous=NORMAL;")    # 平衡性能与安全（FULL最安全但慢）
conn.execute("PRAGMA foreign_keys=ON;")       # 默认关闭外键约束，需手动开启
conn.row_factory = sqlite3.Row                # 查询结果可按列名访问：row["name"]
conn.isolation_level = None                   # 设为None则自动提交模式
```

## 三、三种数据存储方式对比：MySQL vs SQLite vs 本地文件

很多小型程序（尤其是脚本、爬虫、桌面工具）会纠结：数据到底是存MySQL、存SQLite，还是直接写本地文件（txt/json/csv/ini）？三者本质上是"重量级服务化数据库 → 轻量级嵌入式数据库 → 无结构裸文件"的递进关系。

| 维度 | MySQL | SQLite | 本地文件（json/csv/txt/ini） |
| --- | --- | --- | --- |
| 数据模型 | 关系表，强Schema | 关系表，弱Schema（动态类型） | 无固定模型，自定义结构 |
| 结构化程度 | 高 | 高 | 低~中（json/csv有一定结构） |
| 查询能力 | 完整SQL，复杂JOIN/聚合 | 完整SQL，复杂JOIN/聚合 | 只能全量读入后代码遍历筛选 |
| 并发能力 | 强（多客户端多进程读写） | 中（多读单写，WAL模式） | 弱（多进程同时写易损坏文件） |
| 事务/一致性 | ACID完整支持 | ACID支持 | 无事务，写入中断即损坏 |
| 数据量上限 | TB级 | GB~百GB级 | 受内存限制（全量读入），MB级为宜 |
| 部署成本 | 高（装服务、配用户） | 极低（一个文件） | 零（直接open） |
| 依赖 | 第三方驱动+服务进程 | Python内置 | 无 |
| 可移植性 | 需导出SQL/迁移 | 复制 `.db` 文件即可 | 复制文件即可 |
| 可读性/可手改 | 需客户端工具 | 需工具（DB Browser for SQLite） | 文本编辑器直接打开修改 |
| 数据完整性校验 | 类型约束、外键、唯一索引 | 类型亲和、外键（需开启） | 全靠代码自己保证 |
| 典型场景 | 网站后端、企业系统、多用户共享数据 | App本地存储、桌面软件、单机工具、测试数据、原型验证 | 配置文件、少量日志、简单数据交换、脚本临时结果 |

### 3.1 选型建议（决策路径）

按以下顺序自问，即可快速选型：

1. **数据量是否很小（几百条以内）且几乎只做整体读写、不需要按条件筛选？**
   → 用**本地文件**（json/csv/ini）。例如程序配置文件、爬虫的少量结果、一次性脚本输出。
2. **是否需要复杂查询（条件筛选、排序、聚合、多表关联）或需要事务保证？**
   → 至少要上**SQLite**。哪怕数据量不大，只要涉及"按字段查询""防止写坏"，SQLite的SQL能力和ACID事务远比手动解析文件可靠。
3. **是否有多台机器/多个客户端需要同时访问同一份数据？是否有高并发写？**
   → 必须上**MySQL**（或其他C/S数据库如PostgreSQL）。SQLite无法跨机器共享，多写并发会锁库。
4. **是否是单机桌面/移动应用，数据只在本机本进程内使用？**
   → **SQLite** 是标准答案（这也是它最大的应用场景）。

### 3.2 具体场景举例

- **存程序配置（如API地址、账号、开关）** → ini/yaml/json 本地文件（可读可手改，见 [[各类镜像源（持续更新）]] 这类纯文本记录）
- **爬虫抓取几万条数据，需要去重、按关键词查询** → SQLite（单文件、SQL查询、无需装服务）
- **车载/嵌入式设备的本地日志与用户设置** → SQLite（轻量、抗断电有事务、单文件便于导出）
- **自动化测试的测试数据与结果存储** → SQLite 或直接 yml/json（结合 [[Pytest自动化测试框架介绍]] 中的数据驱动，少量固定数据用yml，大量动态结果用SQLite）
- **多用户网站的用户、订单、商品数据** → MySQL（并发、网络访问、权限体系）
- **临时脚本跑完就丢的中间结果** → `sqlite3.connect(":memory:")` 内存库，或干脆写csv
- **数据分析、需与其他系统交换数据** → csv/json 文件（通用格式，Excel/pandas都能直接读）

### 3.3 三者互转的常见做法

实际开发中，三者常常配合使用而非互斥：
```python
# 场景：csv数据 -> SQLite（获得SQL查询能力）
import sqlite3, csv

conn = sqlite3.connect("data.db")
conn.execute("CREATE TABLE IF NOT EXISTS t(id INTEGER PRIMARY KEY, name TEXT, score REAL)")
with open("data.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    conn.executemany("INSERT INTO t(name, score) VALUES(?, ?)",
                     [(r["name"], r["score"]) for r in reader])
conn.commit()

# SQLite -> csv / json（导出供分析或迁移到MySQL）
rows = conn.execute("SELECT * FROM t").fetchall()
import json
with open("out.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)

# SQLite -> MySQL（数据迁移，通常借助SQLAlchemy的ORM层屏蔽两者方言差异）
# from sqlalchemy import create_engine
# src = create_engine("sqlite:///data.db")
# dst = create_engine("mysql+pymysql://root:123456@localhost/test_db")
```

**一句话总结**：本地文件胜在"零成本、可直接看"，SQLite胜在"有SQL和事务但仍是一个文件"，MySQL胜在"服务化、支持并发与网络共享"。绝大多数单机程序从本地文件起步，数据变复杂后迁到SQLite，需要多端共享时再上MySQL——这是一条平滑且常见的演进路径。
