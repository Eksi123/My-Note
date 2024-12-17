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
cat file: 仅查看文件
grep xxx file: 在文件中查找字符xxx
more/less file: 多行文件分页查看
find file:查找文件（夹）
```

### **文件（夹）创建，删除，复制，移动，查找，解压缩

```powershell
touch file：创建文件 
rm file：删除文件
mkdir dir/dir1：在当前目录下创建文件夹（允许多级创建）
rmdir dir/dir1：删除空文件夹

cp file dir：复制文件至文件夹
cp -r dir1 dir：复制文件夹至另一文件夹
mv file  dir：移动文件至文件夹
mv file  ./file1：将file重命名为file1
mv dir1  dir：移动文件夹至另一文件夹

find -name file/dir：搜索文件（夹）所在路径
grep ‘匹配项’ file：搜索文件内所匹配内容

tar -cvf xx.tar file/dir：把文件（夹）压缩为xx.tar
tar -xvf xx.tar：解压xx.tar
tar -xvf xx.tar -C dir：解压xx.tar至指定文件夹
*类似压缩和解压还有zip, rar等
```

### **软件下载与更新**
```powershell
yum是linux中非常便捷好用的应用管理器，其基本命令如下：
yum list：查看yum中安装的所有应用
yum list
yum -y install 应用名：下载应用并回复yes
yum -y update 应用名：更新应用并回复yes
yum -y remove 应用名：卸载应用并回复yes

ps aux | grep xxx: 查找应用xxx的进程信息
rpm -qa xxx: 查找某软件（应用）包是否安装
rpm -ql xxx: 查找软件（应用）xxx的文件列表
```
### **用户管理、关机重启**
```powershell
su username：切换用户，如果是切换到root用户需要输入密码。Ctrl+d退出当前用户
sudo + 执行命令 + 输入当前用户密码：临时使用root权限
useradd username + passwd username（需重复输入密码）：在root用户或root权限下可创建新用户
userdel -r username：在root用户或root权限下删除用户及文件目录
shutdown -h：关机命令 
	shutdown -h +10：10分钟后关机
	shutdown -h 12:00：指定12:00关机
	shutdown -h now：立刻关机
shutdown -r：重启命令，使用方法同上
```

### 应用控制
```powershell
systemctl status xxx: 查看某服务状态
systemctl start xxx: 开启某服务
systemctl restart xxx: 重启某服务
systemctl stop xxx: 关闭某服务
systemctl enable xxx: 设某服务为开机自启动
systemctl disable xxx: 阻止某服务开机自启动
systemctl reload nginx： 重新加载某服务的配置文件，而不需要停止和重启服务
```
