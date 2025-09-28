---
date: 2024-12-16
---
1、克隆远程仓库到本地【SSH key登录】

（1）生成密钥SSH并复制到gitlab中

ssh-keygen -t rsa -C "xxxxx@xxxxx.com"  #输入个人邮箱

cat ~/.ssh/id_rsa.pub

（2）本地连接远程仓库

git config --global user.name "您的 Gitee 账户姓名"

git config --global user.email "您注册/绑定的邮箱地址"

git init 初始化git

git remote add origin 粘贴复制的SSH地址 #建立远程连接

git clone 粘贴复制的SSH地址 #克隆远程仓库

2、远程仓库使用

git pull  开发前基本操作

git add xxx / commit -m "xx" / git push  本地-远程仓库版本合并

git fetch origin /  git reset --hard origin/master   # 远程仓库强制覆盖本地仓库（很危险！！）

3、实际工作中git的使用

互联网工作中一个功能、一个项目从立项开发到最终上线产品需要经过一个漫长的代码开发过程，为了更加高效，安全，规范地管理开发过程（尤其是团队开发），需要使用不同的代码仓库分支来管理项目，比如master（

dev分支 -> debug分支 -> release分支 -> master分支

团队开发冲突问题解决

个人开发版本管理