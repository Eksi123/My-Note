---
date: 2024-12-17
---
作为偏底层的应用程序，数据库能够对文件数据的存取，编辑、权限安全等进行高效管理，故而通常被用作服务器级程序部署于计算机上，并作为其他程序，网页开发运营的底层支撑。数据库可分为传统型数据库（如Mysql、Redis、sql server、oracle、MongoDb等）和大数据仓库（如Hadoop）。

SQL(Structured Query Language)是针对关系型数据库的操作语言，适用于Mysql、sql server等数据库，并且SQL在不同数据库上执行命令基本相同。SQL语句大致可分为四类：DDL(Data Definition Language)数据定义语言，用来定义数据库对象：库、表、列等；DML(Data Manipulation Language)数据操作语言，用来定义数据库记录（数据）；DCL(Data Control Language)数据控制语言，用来定义访问权限和安全级别；DQL(Data Query Language)数据查询语言，用来查询记录（数据）。

### DCL命令[[Markdown语法]]
```mysql
1.1 登录mysql客户端，连接本地服务器
Cmd命令框：mysql -hlocalhost -uroot –p187733  （其中h为 服务器所在计算机IP地址 ，服务器在本机上则用localhost。u为user，root为用户名。P为password， 187733为密码）
注1：保险起见，一般先输入用户名mysql  -hlocalhost –uroot -p，回车后匿名输入密码
注2：断开客户端与服务器连接（关闭客户端），可在命令行输入 quit、exit、或\q
注3：通常mysql本地服务器都是默认自启动的，若要手动启动与退出，则在cmd管理员模式下命令为：
	net start mysql  与  net stop mysql
注4：中断某一命令用 \c

1.2 远程连接到其他计算机的mysql服务器
假如远程计算机（IP地址为110.110.110.110）已为本地计算机申请客户端用户，  用户名为root，密码为abcd123，则远程连接方式为：
Mysql -h110.110.110.110 –uroot –pabcd123

注：如果忘记了客户端登录密码，本机上可以使用免密码登录，具体教程网上有许多，可参考CSDN博客（计算机用户名为中文可能会报错）

1.3 修改用户名及密码
修改用户名  update mysql.user set user="new user" where user="old user";
修改密码  update mysql.user set authentication_string=password('new password') where user='username'; (直接编辑user表)
修改密码  set password for 'username' @localhost = password('new password'); (使用set命令)
最后刷新权限  flush privileges;
注：登录mysql客户端后，所有命令要加分号

1.4 增删用户及权限设置
查看用户基本信息：select user, host, authentication_string from mysql.user;
增加用户：create user  'username'@'IP name' identified by 'password';  创建时依次要求登录用户名，主机IP地址（也可以是本机localhost）和登陆密码
注1：本地的mysql客户端默认具有最高权限，可以为服务器增删用户及权限设置
注2：当新建用户主机为localhost本机时，用户名不可以和原先的重名
修改用户密码：alter user 'username'@'IP name' identified by 'new password';
删除用户：drop user 'username'@' IP name';

查看用户权限信息：show grants for 'username'@'IP name';
常见权限信息有：
Usage：无权限
select：可以从数据库中的表中查询数据
insert：可以插入数据到数据库的表中
update：可以对数据库中的表进行更新数据
delete：可以从数据库中的表中删除数据
alter：可以使用 alter table 来改变表的结构
create：可以创建新的数据库或表的语句
drop：能够删除现有数据库，表和视图
grant option：可以向其它用户授予或移除权限
index：可以创建和删除索引
all或all privileges：代表指定权限等级的所有权限
赋予用户权限：grant privilige_name on *.* to 'username'@'IP name';  权限赋予依次要求权限名，作用域和用户
回收用户权限：revoke privilige_name on *.* from 'username'@'IP name';
注：作用域*.*默认为全域，也可指定为某数据库 datadatabase_name.* ，或某数据库下某表database-name.table_name*
注：通常来讲，为避免误操作，应尽量减少使用本机上的root用户，最好的办法是新建一个恰当权限的用户
注：MYSQL中是单句执行并操作的，无法像其他程序语言一样保存临时变量。

最后别忘了刷新权限 flush privileges;
```

### DDL命令+DML命令
```mysql
2.1 数据库，表的简单查询
展示所有数据库：show databases；
切换某数据库：use database_name;     注：select database(); 可用于查看当前所在数据库
展示该库下所有表：show tables;
展示该库下某表的字段信息：describe table_name;
展示该库下某表某字段记录值：select variable_name from table_name;     注：若variable-name = * 则为展示全部字段的值

2.2 数据库、表的创建
创建数据库：create database database_name character set utf8;   注：考虑到兼容性，通常编码设为UTF8
删除数据库：drop database database_name;

创建表：use database_name;  
create table table_name(variable1  type1,   variable2  type2,   variable3  type3 ……);
注：variable表示字段名，type表示字段类型，常用字段类型有INT、FLOAT、DOUBLE、CHAR(X)、VARCHAR、DATETIME等
注：若要求表含有自增长的一个主键（一般为id号），则可添加字段id Int Unsigned Primary Key Auto_Increment。
注：安全起见，一般不支持修改数据库名称。可修改表名称：alter table old_name rename new_name;
删除表：drop table table_name;

2.3 字段、记录管理
增加字段：alter table table_name add variable1 type1;
删除字段：alter table table_name drop variable1;
修改字段类型：alter table table_name modify variable1 new_type;
修改字段名称类型：alter table table_name change old_variable  new_variable  new_type;
增加记录：insert into table_name(variable1, variable2)  values(value1, value2);  注：为指定字段增加记录。不指定则如下：
		  insert into table_name values(value1, value2, ……);   还可同时插入多条记录，如下：
		  insert into table_name values(……), (……), (……) ……;
修改记录：update table_name set variable1=new_value1, …… where ……;  注：where 后面的内容为v-name=value 用于检索
		  update table_name set variable1=new_value1, ……  若无where条件语句，则相当于无条件修改字段值
删除记录：delete from table_name where …… 注：where作用同上，若无where，则清空整个表

注：若创建表时忘记设置主键，则可设置表中某字段为主键：alter table table_name change variable variable int primary key  auto_increment。
另外，经常还需要修改当前主键值以保持各记录ID连续：alter table table_name auto_increment = xxx
```

## DQL命令
```mysql
3.1 基础查询
查询全部字段：select * from table_name;
查询指定字段：select variable1, variable2, …… from table_name;
关系运算符：select variable from table_name where variable(= , != , < , <= , > , >=)value; !=与<>等价
AND OR逻辑：select variable1, variable2 from table_name where variable==value1 and/or variable2<value2;
NOT逻辑：select variable1 from table_name where not variable==value;
IN逻辑：select variable1 from table_name where variable in (value1,value2 ……);
BETWEEN逻辑：select variable1 from table_name where variable between value1 and value2; 在区间[value1,value2]之间
NULL逻辑：select variable1 from table_name where variable is not null; 不为空
LIKE逻辑：select variable1 from table_name where variable like 'xxx'; 字符串匹配

注：LIKE逻辑可用于字符串的模糊查询，SQL提供了%和_两种通配符，如下：
	where variable like '_ _ _ e'; 表示结尾为e，长度为4的字符串
	where variable like 'z%'; 表示开头为z的字符串
	where variable like '%a%'; 表示包含a的字符串


3.2 函数查询
字段别名：select variable1 as variable2 from table_name; variable1字段显示为别名variable2
去除重复记录：select distinct variable1 from table_name;
字段值相加，减，乘，除：select variable1+-*/variable2 from table_name;
NULL值转为0：select ifnull(variable, 0) from table_name;
count统计函数：select count(variable) from table_name; 统计variable不为NULL的行数
max/min函数：select max(variable1), min(variable2) from table_name; 查询variable1最大值，variable2最小值
sum/avg函数：select sum(variable1), avg(variable2) from table_name; 查询variable1总和，variable2平均值
order排序函数：select * from table_name order by variable asc/des; 按variable升序/降序查询
limit函数：select * from table_name limit 3,10; 从第4行开始，共查询10行记录
group分组函数：select variable1, variable2 from table_name group by variable2; 查询variable1,variable2，并按variable2分组
over开窗函数：常用组合为 fun(y) over(partition by x/order by x) 意思为基于partition by x的分组结果，或order by x的排序结果返回fun(y)
	select min(variable2) over(partition by variable1) as variable3 from table_name; 表示基于variable1的分组结果求variable2最小值，并命名为variable3
	其中fun(y)还可以为rank(), desen_rank()，这是基于order by x生成的排序结果


3.3 多表连接查询
(1)内连接（根据条件查询两表中互相匹配的记录)
select table_a.variable1, table_b.variable2 from table_a,table_b 
	where table_a.variable==table_b.variable;  
等价于
select table_a.variable1, table_b.variable2 from table_a inner join table_b
	on table_a.variable==table_b.variable; 

(2)外连接（允许不匹配的记录出现）
左连接：包含左边表中所有的记录，右边表中没有匹配的记录显示为NULL
select table_a.variable1, table_b.variable2 from table_a left join table_b
	on table_a.variable==table_b.variable; 
右连接：包含右边表中所有的记录，左边表中没有匹配的记录显示为NULL
select table_a.variable1, table_b.variable2 from table_a right join table_b
	on table_a.variable==table_b.variable; 
全连接：包含两表中所有的记录，没有相互匹配的记录显示为NULL
select table_a.variable1, table_b.variable2 from table_a full join table_b
	on table_a.variable==table_b.variable; 
```

### 数据库/表导出与导入
```mysql
mysql数据库导入导出有两种常见用途，一是为了备份数据或者迁移数据，二是为了导出数据集用于后续的数据分析，不同的用途决定了mysql中数据库/表导出形式不同，前者实际是导出.sql脚本，而后者则需要导出如csv，json等结构化的数据集

1.导入导出sql脚本：无需进入mysql终端，执行下面的命令后需输入用户密码
若是导出数据库则sql脚本中包含创建数据库的指令，若是导出数据表则sql脚本中
导出数据库：mysqldump -u username -p database_name > output.sql
导出数据库（含建库指令）：mysqldump -u username -p --database database_name > output.sql
导出数据表：mysqldump -u username -p database_name table1 table2 > output.sql
导入至指定数据库：mysql -u username -p database_name < input.sql
导入到新建数据库（脚本需含建库指令）：mysql -u username -p < input.sql

2.导入导出csv等数据集：通常采用GUI工具或结合python等脚本语言使用
from sqlalchemy import create_engine
import pandas as pd

# 1.创建数据库连接
engine = create_engine('mysql+pymysql://username:password@IP:port/base_name')

# 2.读取 MySQL 数据并导出为 CSV 数据集
sql = "SELECT * FROM table_name" 
df = pd.read_sql(sql, con=engine)
df.to_csv('output.csv', index=False, encoding='utf-8-sig')

# 3.读取 CSV 数据集并导入MySql数据库
df = pd.read_csv('data.csv')
df.to_sql( name='table_name', 
		  con=engine, 
		  index=False,
		  if_exists='append',
		  method="multi"
	)
```

### Mysqladmin
`mysqladmin` 是一个命令行工具，用于管理 MySQL 和 MariaDB 数据库服务器（两者几乎一致），在linux终端命令行上，可无需登陆mysql直接利用mysqladmin来控制数据库，常见命令如下
```mysql
mysqladmin -u root -p status 
显示服务器的状态信息，包括运行时间、线程数、创建的临时表等。

mysqladmin -u root -p shutdown
关闭数据库服务器

mysqladmin -u root -p password 'new_password'
设置 root 用户的新密码
```