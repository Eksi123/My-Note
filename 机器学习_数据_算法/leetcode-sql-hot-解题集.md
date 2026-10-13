# LeetCode SQL Hot 热门题库解题集

> 本解题集精选 LeetCode 数据库题库中最热门的经典题目，按知识点分类整理，提供解题思路、核心技巧和 SQL 代码实现。

---

## 目录

| 章节 | 内容 | 条目 |
|:-----|:-----------|:---------|
| 一、SQL 核心知识点速查 | JOIN 类型、窗口函数、聚合与日期函数 | — |
| 二、基础查询类 | WHERE、LEFT JOIN、自连接、NULL 处理（题 175/176/584/595/183/196/197/181） | 8 题 |
| 三、连接查询类 | INNER/LEFT JOIN、子查询、DENSE_RANK、CASE WHEN（题 184/185/180/626/608/262/1158/1193） | 8 题 |
| 四、窗口函数类 | ROW_NUMBER、RANK、DENSE_RANK、LAG/LEAD（题 178/601/571/550/1225 + LAG/LEAD 应用） | 5 题 + 1 技巧 |
| 五、特殊题型类 | 中位数技巧、连续 N 天模板、TOP N 模板 | 3 模板 |
| 六、SQL 解题技巧总结 | 连续问题、中位数、排名选择、NULL 处理、日期范围 | — |
| 附录 | 常用 SQL 函数速查表 | — |

> 注：本解题集共收录 **21 道** LeetCode 数据库热门题（其中题号 571、1225 为会员题）+ 3 个通用解题模板。

---

## 一、SQL 核心知识点速查

### 1.1 JOIN 连接类型

| 类型 | 说明 | 典型场景 |
|:-----|:-----|:---------|
| `INNER JOIN` | 返回两表匹配的行 | 查询有订单的客户 |
| `LEFT JOIN` | 返回左表所有行，右表无匹配为 NULL | 查询所有客户及其订单（包括无订单的） |
| `RIGHT JOIN` | 返回右表所有行，左表无匹配为 NULL | 较少用，可转换为 LEFT JOIN |
| `CROSS JOIN` | 返回笛卡尔积 | 生成组合 |

### 1.2 窗口函数对比

| 函数 | 排名方式 | 示例输出 |
|:-----|:---------|:---------|
| `ROW_NUMBER()` | 连续排名，无重复 | 1, 2, 3, 4, 5 |
| `RANK()` | 跳跃排名，有重复 | 1, 2, 2, 4, 5 |
| `DENSE_RANK()` | 密集排名，有重复 | 1, 2, 2, 3, 4 |

### 1.3 常用聚合函数

```sql
COUNT()      -- 计数
SUM()        -- 求和
AVG()        -- 平均值
MAX() / MIN() -- 最大/最小值
GROUP_CONCAT() -- 字符串拼接 (MySQL)
```

### 1.4 常用日期函数

```sql
DATEDIFF(date1, date2)           -- 日期差 (天)
DATE_FORMAT(date, '%Y-%m-%d')    -- 格式化日期
DATE_ADD(date, INTERVAL n DAY)   -- 日期加法
TO_DAYS(date)                    -- 转为天数
```

---

## 二、基础查询类

### 1. 组合两个表（题号 175）
**难度**：简单  
**考察点**：LEFT JOIN

**题目**：查询 Person 表中每个人的姓、名、城市和州。如果地址不存在，返回 NULL。

**表结构**：
```
Person(personId, lastName, firstName, city, stateId)
Address(addressId, personId, city, state)
```

**思路**：使用 LEFT JOIN 保证 Person 表的所有记录都被返回，即使 Address 表中没有匹配。

**代码**：
```sql
SELECT 
    p.firstName,
    p.lastName,
    a.city,
    a.state
FROM Person p
LEFT JOIN Address a ON p.personId = a.personId;
```

---

### 2. 第二高的薪水（题号 176）
**难度**：中等  
**考察点**：子查询、LIMIT OFFSET、IFNULL

**题目**：查询 Employee 表中第二高的不同薪水，如果不存在返回 NULL。

**表结构**：
```
Employee(id, salary)
```

**思路**：
1. 使用 DISTINCT 去重
2. ORDER BY DESC 降序排列
3. LIMIT 1 OFFSET 1 跳过第一条取第二条
4. 使用 IFNULL 处理不存在的情况

**代码**：
```sql
SELECT IFNULL(
    (SELECT DISTINCT salary 
     FROM Employee 
     ORDER BY salary DESC 
     LIMIT 1 OFFSET 1),
    NULL
) AS SecondHighestSalary;
```

---

### 3. 寻找用户推荐人（题号 584）
**难度**：简单  
**考察点**：WHERE 条件、NULL 处理

**题目**：找出推荐人 id 不等于 2 或者没有推荐人的客户。

**表结构**：
```
Customer(id, name, referee_id)
```

**思路**：NULL 值不能用 `!=` 判断，需要单独用 `IS NULL` 处理。

**代码**：
```sql
SELECT name
FROM Customer
WHERE referee_id != 2 OR referee_id IS NULL;
```

---

### 4. 大的国家（题号 595）
**难度**：简单  
**考察点**：WHERE OR 条件

**题目**：如果一个国家的面积超过 300 万平方公里，或者人口超过 2500 万，则这个国家被称为大国家。查询大国家的名称、人口和面积。

**表结构**：
```
World(name, continent, area, population, gdp)
```

**代码**：
```sql
SELECT name, population, area
FROM World
WHERE area > 3000000 OR population > 25000000;
```

---

### 5. 从不订购的客户（题号 183）
**难度**：简单  
**考察点**：LEFT JOIN + NULL 判断 / NOT IN 子查询

**题目**：找出所有从未下过订单的客户。

**表结构**：
```
Customers(id, name)
Orders(id, customerId)
```

**思路**：两种解法
1. LEFT JOIN 后筛选 Orders.id 为 NULL 的记录
2. 使用 NOT IN 子查询

**代码**：
```sql
-- 解法 1: LEFT JOIN
SELECT c.name AS Customers
FROM Customers c
LEFT JOIN Orders o ON c.id = o.customerId
WHERE o.id IS NULL;

-- 解法 2: NOT IN
SELECT name AS Customers
FROM Customers
WHERE id NOT IN (SELECT DISTINCT customerId FROM Orders);
```

---

### 6. 删除重复的电子邮件（题号 196）
**难度**：简单  
**考察点**：DELETE + 自连接

**题目**：删除 Person 表中所有重复的电子邮件，只保留 id 最小的那条。

**表结构**：
```
Person(id, email)
```

**思路**：使用自连接，删除 id 较大的重复记录。

**代码**：
```sql
DELETE p1
FROM Person p1
JOIN Person p2 ON p1.email = p2.email
WHERE p1.id > p2.id;
```

---

### 7. 上升的温度（题号 197）
**难度**：简单  
**考察点**：DATEDIFF、自连接

**题目**：找出与之前（昨天的）日期相比温度更高的所有日期的 id。

**表结构**：
```
Weather(id, recordDate, temperature)
```

**思路**：使用 DATEDIFF 函数连接昨天的记录，比较温度。

**代码**：
```sql
SELECT w1.id
FROM Weather w1
JOIN Weather w2 ON DATEDIFF(w1.recordDate, w2.recordDate) = 1
WHERE w1.temperature > w2.temperature;
```

---

### 8. 超过经理收入的员工（题号 181）
**难度**：简单  
**考察点**：自连接

**题目**：找出收入超过其经理的员工。

**表结构**：
```
Employee(id, name, salary, managerId)
```

**思路**：将员工表与自身连接，一份作为员工，一份作为经理。

**代码**：
```sql
SELECT e.name AS Employee
FROM Employee e
JOIN Employee m ON e.managerId = m.id
WHERE e.salary > m.salary;
```

---

## 三、连接查询类

### 9. 部门工资最高的员工（题号 184）
**难度**：中等  
**考察点**：子查询 + JOIN / 窗口函数

**题目**：找出每个部门中工资最高的员工。

**表结构**：
```
Employee(id, name, salary, departmentId)
Department(id, name)
```

**思路**：
1. 先找出每个部门的最高工资
2. 再连接员工表找出对应员工

**代码**：
```sql
-- 解法 1: 子查询
SELECT d.name AS Department, e.name AS Employee, e.salary AS Salary
FROM Employee e
JOIN Department d ON e.departmentId = d.id
WHERE (e.departmentId, e.salary) IN (
    SELECT departmentId, MAX(salary)
    FROM Employee
    GROUP BY departmentId
);

-- 解法 2: 窗口函数
SELECT Department, Employee, Salary
FROM (
    SELECT 
        d.name AS Department,
        e.name AS Employee,
        e.salary AS Salary,
        DENSE_RANK() OVER (PARTITION BY e.departmentId ORDER BY e.salary DESC) AS rn
    FROM Employee e
    JOIN Department d ON e.departmentId = d.id
) t
WHERE rn = 1;
```

---

### 10. 部门工资前三高的员工（题号 185）
**难度**：困难  
**考察点**：DENSE_RANK 窗口函数

**题目**：找出每个部门中工资排名前三的员工（并列排名）。

**思路**：使用 DENSE_RANK() 进行密集排名，取前 3 名。

**代码**：
```sql
SELECT Department, Employee, Salary
FROM (
    SELECT 
        d.name AS Department,
        e.name AS Employee,
        e.salary AS Salary,
        DENSE_RANK() OVER (PARTITION BY e.departmentId ORDER BY e.salary DESC) AS dr
    FROM Employee e
    JOIN Department d ON e.departmentId = d.id
) t
WHERE dr <= 3;
```

---

### 11. 连续出现的数字（题号 180）
**难度**：中等  
**考察点**：自连接 / 窗口函数 + 差值分组

**题目**：找出所有至少连续出现三次的数字。

**表结构**：
```
Logs(id, num)
```

**思路**：
1. **自连接法**：连接三条记录，id 连续且 num 相同
2. **窗口函数法**：使用 id - ROW_NUMBER() 差值分组

**代码**：
```sql
-- 解法 1: 自连接
SELECT DISTINCT l1.num AS ConsecutiveNums
FROM Logs l1
JOIN Logs l2 ON l1.id = l2.id - 1 AND l1.num = l2.num
JOIN Logs l3 ON l1.id = l3.id - 2 AND l1.num = l3.num;

-- 解法 2: 窗口函数 + 差值分组
SELECT DISTINCT num AS ConsecutiveNums
FROM (
    SELECT 
        num,
        id - ROW_NUMBER() OVER (PARTITION BY num ORDER BY id) AS grp
    FROM Logs
) t
GROUP BY num, grp
HAVING COUNT(*) >= 3;
```

---

### 12. 换座位（题号 626）
**难度**：中等  
**考察点**：CASE WHEN、MOD、ROW_NUMBER

**题目**：交换相邻学生的座位号。如果最后一个学生是奇数号，不交换。

**表结构**：
```
Seat(id, student)
```

**思路**：
- 奇数 id：如果后面有学生则 id+1，否则不变
- 偶数 id：id-1

**代码**：
```sql
-- 解法 1: CASE WHEN
SELECT 
    CASE 
        WHEN id % 2 = 0 THEN id - 1
        WHEN id % 2 = 1 AND id = (SELECT MAX(id) FROM Seat) THEN id
        ELSE id + 1
    END AS id,
    student
FROM Seat
ORDER BY id;

-- 解法 2: 位运算技巧（XOR）
-- 原理：((id-1) ^ 1) + 1 实现 1<->2、3<->4 的成对交换
-- 注意①：必须用 CASE 兜住"最后一位是奇数 id"的情况，否则会算出不存在的 id
--         （如 5 个学生时，裸 XOR 会把 id=5 算成 6）
-- 注意②：MySQL 中 ^ 的优先级高于 +，所以 (id-1)^1+1 等价于 ((id-1)^1)+1；
--         但其他方言/标准 SQL 优先级不同，显式加括号更可移植
SELECT 
    CASE 
        WHEN id % 2 = 1 AND id = (SELECT MAX(id) FROM Seat) THEN id
        ELSE ((id - 1) ^ 1) + 1
    END AS id,
    student
FROM Seat
ORDER BY id;
```

---

### 13. 树节点（题号 608）
**难度**：中等  
**考察点**：CASE WHEN、UNION

**题目**：判断树中每个节点的类型（Root、Inner、Leaf）。

**表结构**：
```
Tree(id, p_id)  -- p_id 为父节点 id
```

**思路**：
- Root: p_id IS NULL
- Inner: 有父节点且有子节点
- Leaf: 有父节点但没有子节点

**代码**：
```sql
SELECT 
    id,
    CASE 
        WHEN p_id IS NULL THEN 'Root'
        WHEN id IN (SELECT p_id FROM Tree WHERE p_id IS NOT NULL) THEN 'Inner'
        ELSE 'Leaf'
    END AS type
FROM Tree
ORDER BY id;
```

---

### 14. 行程和用户（题号 262）
**难度**：困难  
**考察点**：JOIN、比率计算、日期范围

**题目**：计算 2013-10-01 到 2013-10-03 期间，非禁止用户的取消率。

**表结构**：
```
Trips(id, client_id, driver_id, status, request_at)
Users(users_id, banned, role)
```

**思路**：
1. JOIN Users 表过滤非禁止用户
2. 按日期分组
3. 计算取消率 = 取消订单数 / 总订单数

**代码**：
```sql
SELECT 
    t.request_at AS Day,
    ROUND(
        SUM(CASE WHEN t.status != 'completed' THEN 1 ELSE 0 END) * 1.0 / COUNT(*),
        2
    ) AS `Cancellation Rate`
FROM Trips t
JOIN Users u1 ON t.client_id = u1.users_id AND u1.banned = 'No'
JOIN Users u2 ON t.driver_id = u2.users_id AND u2.banned = 'No'
WHERE t.request_at BETWEEN '2013-10-01' AND '2013-10-03'
GROUP BY t.request_at;
```

---

### 15. 市场分析 I（题号 1158）
**难度**：中等  
**考察点**：JOIN、GROUP BY、CASE WHEN、日期函数

**题目**：找出每个用户的注册日期，以及他们在 2019 年的订单数量。

**表结构**：
```
Users(user_id, join_date)
Orders(order_id, order_date, item_id, buyer_id)
```

**代码**：
```sql
SELECT 
    u.user_id AS buyer_id,
    u.join_date,
    SUM(CASE WHEN YEAR(o.order_date) = 2019 THEN 1 ELSE 0 END) AS orders_in_2019
FROM Users u
LEFT JOIN Orders o ON u.user_id = o.buyer_id
GROUP BY u.user_id, u.join_date;
```

---

### 16. 每月交易 I（题号 1193）
**难度**：中等  
**考察点**：DATE_FORMAT、条件聚合

**题目**：按月份和国家分组，统计交易数量、批准数量、总金额、批准总金额。

**表结构**：
```
Transactions(id, country, state, amount, trans_date)
```

**代码**：
```sql
SELECT 
    DATE_FORMAT(trans_date, '%Y-%m') AS month,
    country,
    COUNT(*) AS trans_count,
    SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END) AS approved_count,
    SUM(amount) AS trans_total_amount,
    SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END) AS approved_total_amount
FROM Transactions
GROUP BY DATE_FORMAT(trans_date, '%Y-%m'), country;
```

---

## 四、窗口函数类

### 17. 分数排名（题号 178）
**难度**：中等  
**考察点**：DENSE_RANK 窗口函数

**题目**：查询分数的排名，分数相同则排名相同，排名之间无间隔。

**表结构**：
```
Scores(id, score)
```

**思路**：使用 DENSE_RANK() 实现密集排名。

**代码**：
```sql
SELECT 
    score,
    DENSE_RANK() OVER (ORDER BY score DESC) AS `rank`
FROM Scores;
```

---

### 18. 体育馆的人流量（题号 601）
**难度**：困难  
**考察点**：窗口函数、连续问题

**题目**：找出人流量连续 3 天及以上都大于等于 100 的记录。

**表结构**：
```
Stadium(id, visit_date, people)
```

**思路**：
1. 筛选 people >= 100 的记录
2. 使用 id - ROW_NUMBER() 差值分组找出连续区间
3. 筛选出长度 >= 3 的区间

**代码**：
```sql
SELECT id, visit_date, people
FROM (
    SELECT 
        id,
        visit_date,
        people,
        COUNT(*) OVER (PARTITION BY grp) AS cnt
    FROM (
        SELECT 
            id,
            visit_date,
            people,
            id - ROW_NUMBER() OVER (ORDER BY id) AS grp
        FROM Stadium
        WHERE people >= 100
    ) t
) t2
WHERE cnt >= 3
ORDER BY visit_date;
```

---

### 19. 给定数字的频率查询中位数（题号 571）
**难度**：困难  
**考察点**：窗口函数、累加和、中位数

**题目**：给定数字及其频率，求中位数。

**表结构**：
```
Numbers(num, frequency)
```

**思路**：
1. 计算累加频率
2. 中位数位置在总频率的中间
3. 找到包含中位数位置的数字

**代码**：
```sql
WITH cumulative AS (
    SELECT 
        num,
        frequency,
        SUM(frequency) OVER (ORDER BY num) AS cum_freq,
        SUM(frequency) OVER () AS total_freq
    FROM Numbers
)
SELECT AVG(num) AS median
FROM cumulative
WHERE cum_freq >= (total_freq + 1) / 2
  AND cum_freq - frequency <= total_freq / 2;
```

---

### 20. 游戏玩法分析 IV（题号 550）
**难度**：中等  
**考察点**：窗口函数、日期计算、留存率

**题目**：计算玩家在首次登录后的第二天也登录的比例。

**表结构**：
```
Activity(player_id, device_id, event_date, games_played)
```

**思路**：
1. 使用 ROW_NUMBER 找出每个玩家的首次登录
2. LEFT JOIN 查找第二天是否登录
3. 计算比例

**代码**：
```sql
SELECT 
    ROUND(SUM(CASE WHEN a2.player_id IS NOT NULL THEN 1 ELSE 0 END) * 1.0 / COUNT(*), 2) AS fraction
FROM (
    SELECT 
        player_id,
        event_date,
        ROW_NUMBER() OVER (PARTITION BY player_id ORDER BY event_date) AS rn
    FROM Activity
) a1
LEFT JOIN Activity a2 
    ON a1.player_id = a2.player_id 
    AND DATEDIFF(a2.event_date, a1.event_date) = 1
WHERE a1.rn = 1;
```

---

### 21. 报告系统状态的连续日期（题号 1225）
**难度**：困难  
**考察点**：窗口函数、日期处理、UNION

**题目**：报告系统失败或成功的连续时间段。

**表结构**：
```
Failed(fail_date)
Succeeded(success_date)
```

**思路**：
1. 合并两个表，标记状态
2. 使用日期 - ROW_NUMBER() 差值分组
3. 按组聚合找出起止日期

**代码**：
```sql
WITH all_data AS (
    SELECT fail_date AS date, 'failed' AS state FROM Failed
    UNION ALL
    SELECT success_date AS date, 'succeeded' AS state FROM Succeeded
),
filtered AS (
    SELECT * FROM all_data
    WHERE date BETWEEN '2019-01-01' AND '2019-12-31'
),
grouped AS (
    SELECT 
        date,
        state,
        DATE_SUB(date, INTERVAL ROW_NUMBER() OVER (PARTITION BY state ORDER BY date) DAY) AS grp
    FROM filtered
)
SELECT 
    state AS period_state,
    MIN(date) AS start_date,
    MAX(date) AS end_date
FROM grouped
GROUP BY state, grp
ORDER BY start_date;
```

---

### 22. LAG/LEAD 应用：同比环比

**题目**：计算每个月的销售额环比增长率。

**表结构**：
```
Sales(month, amount)
```

**代码**：
```sql
SELECT 
    month,
    amount,
    LAG(amount) OVER (ORDER BY month) AS prev_amount,
    ROUND(
        (amount - LAG(amount) OVER (ORDER BY month)) * 100.0 / LAG(amount) OVER (ORDER BY month),
        2
    ) AS growth_rate
FROM Sales;
```

---

## 五、特殊题型类

### 23. 寻找中位数的技巧

**方法 1：使用窗口函数**
```sql
WITH ranked AS (
    SELECT 
        salary,
        ROW_NUMBER() OVER (ORDER BY salary) AS rn,
        COUNT(*) OVER () AS total
    FROM Employee
)
SELECT AVG(salary) AS median
FROM ranked
WHERE rn IN ((total + 1) / 2, (total + 2) / 2);
```

**方法 2：自连接（无窗口函数）**
```sql
SELECT AVG(salary) AS median
FROM (
    SELECT e1.salary
    FROM Employee e1, Employee e2
    GROUP BY e1.salary
    HAVING SUM(CASE WHEN e2.salary >= e1.salary THEN 1 ELSE 0 END) >= (SELECT COUNT(*) FROM Employee) / 2
       AND SUM(CASE WHEN e2.salary <= e1.salary THEN 1 ELSE 0 END) >= (SELECT COUNT(*) FROM Employee) / 2
) t;
```

---

### 24. 连续 N 天问题模板

**通用解法**：
```sql
-- 找出连续 N 天以上的记录
SELECT *
FROM (
    SELECT 
        *,
        COUNT(*) OVER (PARTITION BY grp) AS cnt
    FROM (
        SELECT 
            *,
            id - ROW_NUMBER() OVER (ORDER BY id) AS grp
        FROM YourTable
        WHERE your_condition
    ) t
) t2
WHERE cnt >= N;
```

---

### 25. TOP N 问题模板

**使用窗口函数（推荐）**：
```sql
SELECT *
FROM (
    SELECT 
        *,
        DENSE_RANK() OVER (PARTITION BY group_col ORDER BY order_col DESC) AS rn
    FROM YourTable
) t
WHERE rn <= N;
```

**使用子查询**：
```sql
SELECT *
FROM YourTable t1
WHERE (
    SELECT COUNT(DISTINCT order_col) 
    FROM YourTable t2 
    WHERE t2.group_col = t1.group_col 
      AND t2.order_col >= t1.order_col
) <= N;
```

---

## 六、SQL 解题技巧总结

### 6.1 连续问题解题模板

```
核心公式：id - ROW_NUMBER() OVER (ORDER BY id) = 常数（连续区间）
```

**步骤**：
1. 筛选符合条件的记录
2. 计算 `id - ROW_NUMBER()` 差值
3. 按差值分组
4. 使用 HAVING 筛选组大小

---

### 6.2 中位数解题模板

```
奇数个元素：中间位置 = (n+1)/2
偶数个元素：中间位置 = n/2 和 n/2+1 的平均值
```

**技巧**：使用 `(total + 1) / 2` 和 `(total + 2) / 2` 兼容奇偶情况

---

### 6.3 排名问题选择

| 需求 | 函数 |
|:-----|:-----|
| 需要唯一排名 | `ROW_NUMBER()` |
| 允许并列，排名有间隔 | `RANK()` |
| 允许并列，排名无间隔 | `DENSE_RANK()` |

---

### 6.4 NULL 值处理技巧

```sql
-- 判断 NULL
WHERE col IS NULL / IS NOT NULL

-- 替换 NULL
IFNULL(col, default_value)
COALESCE(col1, col2, default_value)

-- NULL 参与运算结果为 NULL，使用 COALESCE 处理
```

---

### 6.5 日期范围查询

```sql
-- 方法 1: BETWEEN
WHERE date BETWEEN '2024-01-01' AND '2024-12-31'

-- 方法 2: 比较运算符
WHERE date >= '2024-01-01' AND date <= '2024-12-31'

-- 方法 3: 年份提取
WHERE YEAR(date) = 2024

-- 方法 4: 日期格式化
WHERE DATE_FORMAT(date, '%Y-%m') = '2024-01'
```

---

## 附录：常用 SQL 函数速查表

### 字符串函数
| 函数 | 说明 |
|:-----|:-----|
| `CONCAT(str1, str2)` | 拼接字符串 |
| `SUBSTRING(str, start, len)` | 截取子串 |
| `LENGTH(str)` | 字符串长度 |
| `UPPER(str) / LOWER(str)` | 大小写转换 |
| `TRIM(str)` | 去除空格 |

### 数值函数
| 函数 | 说明 |
|:-----|:-----|
| `ROUND(num, decimals)` | 四舍五入 |
| `FLOOR(num)` | 向下取整 |
| `CEIL(num)` | 向上取整 |
| `ABS(num)` | 绝对值 |
| `POWER(base, exp)` | 幂运算 |

### 聚合函数
| 函数 | 说明 |
|:-----|:-----|
| `COUNT(*)` | 计数（含 NULL） |
| `COUNT(col)` | 计数（不含 NULL） |
| `COUNT(DISTINCT col)` | 去重计数 |
| `SUM(col)` | 求和 |
| `AVG(col)` | 平均值 |
| `GROUP_CONCAT(col)` | 字符串拼接 |

### 窗口函数
| 函数 | 说明 |
|:-----|:-----|
| `ROW_NUMBER()` | 行号 |
| `RANK()` | 跳跃排名 |
| `DENSE_RANK()` | 密集排名 |
| `LAG(col, n)` | 前 n 行的值 |
| `LEAD(col, n)` | 后 n 行的值 |
| `FIRST_VALUE(col)` | 第一个值 |
| `LAST_VALUE(col)` | 最后一个值 |
| `SUM(col) OVER()` | 累加和 |
| `AVG(col) OVER()` | 移动平均 |

---

> **学习建议**：
> 1. 先掌握基础 JOIN 和聚合函数
> 2. 重点练习窗口函数（LeetCode SQL 高频考点）
> 3. 熟练运用连续问题、中位数、TOP N 等经典模板
> 4. 多做题，总结规律，形成自己的解题套路

---

*最后更新：2026 年 4 月*
