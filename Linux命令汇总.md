---
date: 2024-12-16
---
### Linux系统下服务器文件架构
![[linux文件架构.jpg]]

### **文件（夹）打开、显示与查找**
```powershell
pwd: 查看当前文件（夹）路径
cd : 用于切换文件夹路径（注意不能切换到某个文件）
	绝对路径切换：cd  /home/xgq/.cache 即切换至/home/xgq/.lcache 这一文件夹路径下
	相对路径切换：cd  ../.local 即切换至/home/xgq/.local 这一文件夹路径下，其中cd ..用于返回上一级路径  cd.为当前路径
	其他：cd - 返回上次的目录； cd / 返回root目录； cd ~ 返回home目录
ls 查看当前目录下文件
	ls -l 查看当前目录下文件及详细信息（如大小，修改时间等）
	ls -a 查看当前目录下所有文件夹和文件（包括隐藏文件）
vim file: 用于查看编辑文件（目前感觉使用不多），默认进入命令模式，该模式下可对文件内容复制粘贴等
	编辑模式：命令模式下+i (insert) 在光标之前插入内容；命令模式下+a (append) 在光标之后插入内容，esc退出编辑
	退出：输入:wq+enter 保存内容，输入:q! +enter 不保存内容，输入:q +enter退出，输入:! +enter强制退出
	
cat file: 查看并打印文件
tail file: 查看并打印文件的最后几行（常用于查看日志）
more/less file: 多行文件分页查看
ctrl + c：退出查看页面（包括文件，日志等）
grep xxx file: 在文件中查找字符xxx
cat file | grep xxx: 在打印内容中查找字符所在行

find + dir + option: 在指定目录下查找符合要求的文件
find /etc -name xxx: 在/etc目录下查找名字为xxx的文件/文件夹
find / -type d -name "bin": 在根目录下查找名字为bin的文件夹
find . -type f -name "*.conf": 在当前目录下查找后缀为.conf的文件
find /etc -type f -size +100k: 在当前目录下查找大于100k的文件
```

### **文件（夹）创建，删除，复制，移动，查找，解压缩

```powershell
touch file：创建文件 
rm file：删除文件
rm -rf file：无条件删除文件，并且不会询问，不会放入回收站！
mkdir dir/dir1：在当前目录下创建文件夹（允许多级创建）
rmdir dir/dir1：删除空文件夹

cp file dir：复制文件至文件夹
cp -r dir1 dir：复制文件夹至另一文件夹
mv file  dir：移动文件至文件夹
mv file  ./file1：将file重命名为file1
mv dir1  dir：移动文件夹至另一文件夹

find / -name file/dir：搜索文件（夹）所在路径
grep ‘匹配项’ file：搜索文件内所匹配内容

tar -cvf xx.tar file/dir：把文件（夹）压缩为xx.tar
tar -xvf xx.tar：解压xx.tar
tar -xvf xx.tar -C dir：解压xx.tar至指定文件夹
*类似压缩和解压还有zip, rar等
```

### **应用下载与更新**
```powershell
yum是linux中非常便捷好用的应用管理器，其基本命令如下：
yum repolist：查看系统中配置的软件仓库
yum list：查看yum中所有可安装的应用包
yum list inistalled: 查看已经安装的所有应用
yum -y install 应用名：下载应用并回复yes
yum -y update 应用名：更新应用并回复yes
yum -y remove 应用名：卸载应用并回复yes
yum clear all: 清除缓存

与yum用法类似的是Linux中内置的dnf应用管理器

rpm -qa:查看已安装的软件（应用）
rpm -qa xxx: 查找某软件（应用）包是否安装
rpm -ql xxx: 查找软件（应用）xxx的文件列表
```
### 关机重启
```powershell
shutdown -h：关机命令 
	shutdown -h +10：10分钟后关机
	shutdown -h 12:00：指定12:00关机
	shutdown -h now：立刻关机
shutdown -r：重启命令，使用方法同上
```

### 应用与进程
在Linux中，应用、服务和进程的关系为：
- **应用**是指为用户或系统执行特定功能的软件，**服务**是一种特殊的应用，通常在后台运行，提供特定的功能或接口，如Web服务器、数据库服务器等
- **进程**是操作系统进行资源分配和调度的基本单位，是**应用**运行的实体，一个应用可开启多个进程
#### 后台服务管理
```powershell
systemctl status xxx: 查看某服务状态
systemctl start xxx: 开启某服务
systemctl restart xxx: 重启某服务
systemctl stop xxx: 关闭某服务
systemctl enable xxx: 设某服务为开机自启动
systemctl disable xxx: 阻止某服务开机自启动
systemctl reload nginx： 重新加载某服务的配置文件，而不需要停止和重启服务
systemctl list-unit-files --type=service：查看所有服务的启动状态

如果是启动普通的应用，一般通过图形化界面GUI来实现，也可直接命令行输入应用名称或者执行文件来启动
```
#### 进程管理
```Powershell
ps -aux: 显示当前运行的所有进程信息，包括资源使用情况
ps -ef: 显示当前运行的所有进程信息，包括进程的完全命令行

USER：进程所有者的用户名称
PID：进程ID
%CPU：该进程占用的CPU百分比
%MEM：该进程占用的内存百分比
VSZ：该进程使用的虚拟内存大小，单位为KB
RSS：该进程占用的常驻集大小，单位为KB
TTY：该进程所在的终端
STAT：进程状态，常见如R(正在运行)、S(休眠)、T(已停止)、I(多线程)
START：进程启动的时间
TIME：自进程启动以来，累计占用CPU的时间
COMMAND：启动该进程的命令

ps aux | grep xxx: 查看某进程xxx的信息
kill PID: 杀死某进程，PID为进程号
```

### 用户、资源权限和进程所有者
- **用户**指linux系统中的账户，基于自身权限可实现登陆系统、操作应用或编辑文件等，每个用户都有唯一的用户名和用户ID（UID），可以属于一个或多个用户组（Group）
- **资源权限**指linux系统中文件和文件夹的编辑权限，包括读(read)、写(write)和执行(execute)权限，资源权限属于拥有者（关联的**用户**）和所属组（关联的用户组）
- **进程所有者**指启动该进程的**用户**，进程的权限继承于所有者（用户）的权限，每个进程都有一个所有者（用户）
#### 用户及权限管理
```powershell
su username：切换用户，如果是切换到root用户需要输入密码。Ctrl+d退出当前用户
sudo + 执行命令 + 输入当前用户密码：临时使用root权限
useradd username + passwd username（需重复输入密码）：在root用户或root权限下可创建新用户
userdel username：在root用户或root权限下删除用户及文件目录
```


### 防火墙、端口与网关
- 防火墙
- 端口
- 网关
```powershell
systemctl start firewalld：开启防火墙
systemctl stop firewalld：关闭防火墙
firewall-cmd --zone=public --add-port=80/tcp --permanent: 允许80端口的流量通过防火墙
```