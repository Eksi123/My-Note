---
date: 2024-12-16
---
## Linux系统下服务器文件架构
![[linux文件架构.jpg]]

## **文件（夹）打开、显示与查找**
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
类似的，还可以安装gedit编辑器来通过图形化窗口编辑文件
	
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

## **文件（夹）创建，删除，复制，移动，查找，解压缩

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

find ./ -name file/dir：搜索文件（夹）所在路径
grep ‘匹配项’ file：搜索文件内所匹配内容

tar -cvf xx.tar file/dir：把文件（夹）压缩为xx.tar
tar -xvf xx.tar：解压xx.tar
tar -xvf xx.tar -C dir：解压xx.tar至指定文件夹

zip -r xx.zip file/dir：把文件（夹）压缩为xx.zip
unzip xx.zip: 解压xx.zip
unzip xx.zip -d dir: 解压xx.zip至指定文件夹
```

## **应用安装与更新**
```powershell
yum是linux-centos7版本中非常便捷好用的应用管理器，其基本命令如下：
yum repolist：查看系统中配置的软件仓库
yum list：查看yum中所有可安装的应用包
yum list installed: 查看已经安装的所有应用
yum -y install 应用名：下载安装应用并回复yes
yum -y update 应用名：更新应用并回复yes
yum -y remove 应用名：卸载应用并回复yes
yum clear all: 清除缓存

rpm -qa:查看已安装的软件（应用）
rpm -qa | grep xxx: 查找某软件（应用）包是否安装
rpm -ql xxx: 查找软件（应用）xxx的文件列表

与yum用法类似的是Linux-centos9及以上版本中的dnf应用管理器, Linux-Ubuntu中的apt应用管理。centos中安装包以.rpm结尾，Ubuntu以.deb结尾

如果是本地下载好的tar安装包，那么安装步骤通常为
tar -xvf 安装包目录/xxx.tar: 解压安装包
cd 安装包目录/xxx: 进入安装包文件下
./configure: 配置软件
make: 编译软件
make install: 安装软件
```

## 关机重启
```powershell
shutdown -h：关机命令 
	shutdown -h +10：10分钟后关机
	shutdown -h 12:00：指定12:00关机
	shutdown -h now：立刻关机
shutdown -r：重启命令，使用方法同上
```

## 应用与进程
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
which mysql: 查找mysql的可执行文件
/usr/bin/mysql: 通过可执行文件启动mysql程序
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

ps -aux | grep xxx: 查看某进程xxx的信息
kill PID: 杀死某进程，PID为进程号


netstat -tunlp：用于查看不同套接字的网络连接状态和端口监听状态

Proto：套接字所属的传输层西协议，如TCP、UDP
Recv-Q：接收队列中的数据包数量
Send-Q：发送队列中的数据包数量
Local Address：本地地址和套接字端口
Foreign Address：远程地址和套接字端口
State：套接字网络连接状态
PID/Program name：监听该套接字端口的服务进程ID和程序名称
```

## 用户、资源权限和进程所有者
- **用户**指linux系统中的账户，基于自身权限可实现登陆系统、操作应用或编辑文件等，每个用户都有唯一的用户名和用户ID（UID），可以属于一个或多个用户组（Group）
- **资源权限**指linux系统中文件和文件夹的编辑权限，包括读(read)、写(write)和执行(execute)权限，资源权限属于拥有者（关联的**用户**）和所属组（关联的用户组）
- **进程所有者**指启动该进程的**用户**，进程的权限继承于所有者（用户）的权限，每个进程都有一个所有者（用户）
#### 用户管理
```powershell
linux系统中的用户主要分为两种：root用户和普通用户，其中root用户为超级管理者，拥有所有权限，基本可执行任意操作；普通用户拥有部分权限，且通常不可任意更改系统底层配置
cat /etc/passwd: 查看所有用户的基本信息
	root:x:0:0:root:/root:/bin/bash 分别为
	用户名:密码占位符x:用户UID:所属用户组GID:用户全名:用户主目录路径:用户默认登陆shell
su xxx：切换用户
	切换到root用户需要输入密码。Ctrl+d退出当前用户
sudo + 执行命令：临时使用root权限
	通常情况下，还需要输入当前用户密码来使用root权限
sudo useradd xxx：创建新用户xxx
	passwd xxx:为新用户xxx设置密码（需二次输入密码）
	usermod -l yyy xxx:修改用户名为yyy
sudo userdel xxx：删除用户及文件目录
```
#### 资源权限管理
```powershell
文件或文件夹权限分为读r、写w、执行x三种，（1）对于文件夹而言，读=浏览文件下文件；写=移动删除文件夹；执行=进入文件夹。（2）对于文件而言，读=打印文件内容；写=移动删除编辑文件；执行=运行文件
ls -l xxx可用于查看xxx文件或xxx目录下所有文件的权限信息
	-rw-r--r-- 1 root root 643 Dec 26 21:41 nginx.conf 表示为
	-：表示当前文件为普通文件，其他还有d(文件夹)、s(套接口文件)等
	rw-:表示当前文件所有者有读、写权限
	r--:表示当前文件所属组有读权限
	r--:表示其他用户有读权限
	1:表示有一个链接指向当前文件
	root:表示当前文件拥有者为root
	root:表示当前文件所属组为root
	643:表示当前文件大小为643Byte
	Dec 26 21:41:表示当前文件最后编辑时间为12月26日 21:41
	nginx.conf:当前文件名

sudo chown user xxx: 修改xxx文件的拥有者为user
sudo chgrp group xxx: 修改xxx文件的所属组为group
sudo chown user:group xxx: 修改xxx文件的所有者:所属组为user:group

权限修改可分为字符模式和数字模式
字符模式： chmod u+rwx g+rx o-x xxx
	指定xxx文件拥有者u增加读写执行权限、所属组g增加读和执行权限、其他用户o减少执行权限
数字模式： chmod 755 xxx
	规定r=4,w=2,x=1，则1表示执行权限，2表示写权限，3表示写和执行权限，4表示读权限，5表示读
	和执行权限，6表示读写权限，7表示所有权限。755表示给xxx文件拥有者所有权限，所属组和其他用
	户读写权限
```

## 防火墙与网关
网络是各计算机、传感器、移动设备间连接与访问的通道，无线网络通过电磁波来传输数据，有线网络通过光缆或电缆中的光信号、电信号来传输数据。以互联网为例，各设备之间根据**IP地址**来确定自己在网络中的位置，利用**路由**来实现IP地址分配、数据转发；利用**网关**来实现不同网络的协议转换和连接；利用**防火墙**来实现IP监控和数据包过滤。关于计算机网络更详细的知识点可见[[网络那些事儿]]
- **IP地址**：计算机在网络中的唯一身份ID，由网络地址和主机地址两部分组成，两类地址间通过子网掩码联系起来。网站域名通过DNS解析为IP地址，IP地址用于确定计算机在网络中的位置，端口用于进一步定位具体的应用程序或服务。
- **网关**：用于确保不同架构或协议的不同网络间的设备通信顺畅。网关按其功能可分为协议网关、应用网关和安全网关三类，其中安全网关可被看作一种更强大的防火墙。
- **防火墙**：用于监控和控制网络间进出的数据流。防火墙为网络安全提供了三个基本服务：数据包过滤、状态检查、充当应用程序代理。firewalld是Linux中应用较多的一款防火墙工具，它允许用户针对不同网络下选择使用不同区域的的防火墙规则。
![[防火墙区域.png]]

```powershell
systemctl start firewalld：开启防火墙
systemctl stop firewalld：关闭防火墙
systemctl enable firewalld：设置防火墙为开机自启
systemctl status firewalld: 查看防火墙状态

firewall-cmd --get-zones：查看所有防火墙区域（每个区域可以理解为一套防火墙规则）
firewall-cmd --get-default-zone：查看默认防火墙区域（未指定区域的网络接口采用默认防火墙区域的规则）
firewall-cmd --set-default-zone=public：设置默认区域为public
firewall-cmd --get-active-zones：查看所有已激活启用的防火墙区域及对应网络接口
firewall-cmd --list-all --zone=public：查看指定区域下的防火墙规则
	public (active) 区域的名称为public，状态为active激活
	target: default	采用流量的默认处理方式，通常为DROP或REJECT，取决于区域配置
	interfaces: eth0 分配给该区域的网络接口（网卡）
	services: cockpit dhcpv6-client ssh 分配给该区域的服务，包括cockpit、ssh等
	ports: 80 除了通过服务允许的端口外，无其他允许端口
	protocols: 除了通过服务允许的协议外，无其他允许协议
	……
firewall-cmd --list-all：查看默认防火墙区域的规则
firewall-cmd --new-zone --zone=myzone：创建新的防火墙区域
firewall-cmd --delete-zone --zone=myzone：删除防火墙区域

ip addr：查看所有网络接口（网卡）
	以太网接口：即有线网络接口或者说物理网络接口，如eth0、eth1、enp3s0等
	无线网络接口：如wlan0、wlp3s0、wlp2s0
	环回接口：用于各进程在本机上的相互通信，接口为lo
	虚拟接口：完全由软件模拟的接口，可用于容器或虚拟机之间的通信，如vethX
	虚拟局域网接口：在以太网基础上创建的虚拟接口，广泛应用于企业网络、校园网络等，如eth0.10
firewall-cmd --get-zone-of-interface=xxx：查看xxx网络接口对应的防火墙区域
firewall-cmd --add-interface=xxx --zone=public：将xxx网络接口添加到public区域下
firewall-cmd --change-interface=xxx --zone=myzone：将xxx网络接口修改到myzone区域下
firewall-cmd --remove-interface=xxx --zone=myzone：将xxx网络接口移出myzone区域下

firewall-cmd --get-services：查看所有可用的服务
	服务是firewalld中用于定义一组特定的网络端口和协议的集，通常对应于特定的应用程序或协议，例如http、https、ssh、ftp等。
firewall-cmd --add-service=http --zone=public：添加http服务到public区域
firewall-cmd --remove-service=http --zone=public：将http服务移出public区域
firewall-cmd --add-port=80/tcp --zone=public : 允许80端口的流量通过public区域
firewall-cmd --remove-port=80/tcp --zone=public : 将80端口移出public区域
firewall-cmd --add-protocol=ipv6-icmp --zone=public：允许ipv6-icmp协议的流量通过 public区域
firewall-cmd --remove-protocol=ipv6-icmp --zone=public：将ipv6-icmp协议移出public区域

firewall-cmd --permanent xxx：以上修改防火墙配置的方法会立即生效，直到防火墙或系统重启后失效。若加上--permanent语句，则在重启防火墙配置后会永久生效
firewall-cmd --reload：修改防火墙配置后，重新加载
```


## Tmux终端复用
在Linux中，当用户打开一个终端窗口并在该窗口内执行指令时，我们称这种临时的人机交互为一次“会话”（session），会话的特点是窗口与其中启动的进程是紧密连接的。打开终端窗口，会话开始；关闭窗口，会话结束，且会话内部的进程也会随之终止。典型代表如通过SSH隧道远程连接服务器后调起的终端窗口，一旦窗口关闭则再也无法找回执行的命令和输出结果，如果是正在运行某些程序或脚本，窗口关闭后也会强行终止

解决该问题最常用的办法就是通过tmux将终端窗口与会话分离，窗口虽然关闭，但会话及会话内进程并不停止，常用指令如下

```powershell
sudo yum install tmux : centos安装tmux
sudo apt-get install tmux : ubuntu安装tmux

tmux new -s session_name : 创建新的会话
tmux ls : 查看所有的tmux会话
tmux kill-session -t session_name : 杀死某会话
tmux switch -t session_name : 切换到某会话

以下是会话接入与分离的必须操作
tmux attach -t session_name : 重新接入某会话(必须！)
tmux detach : 分离窗口与当前会话(必须！！！)
Ctrl + b，松开后按d : 分离窗口会话的快捷方式，适合窗口被进程占用的情况，此时无法用Ctrl + C终止进程
```
