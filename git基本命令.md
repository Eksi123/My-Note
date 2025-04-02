---
date: 2024-12-16
---
【SSH key登录】

1.生成密钥SSH并复制到gitlab中

ssh-keygen -t rsa -C "xxxxx@xxxxx.com"  #输入个人邮箱

cat ~/.ssh/id_rsa.pub

2.本地连接远程仓库

git config --global user.name "您的 Gitee 账户姓名"

git config --global user.email "您注册/绑定的邮箱地址"

git init 初始化git

git remote add origin 粘贴复制的SSH地址 #建立远程连接

git clone 粘贴复制的SSH地址 #克隆远程仓库

3.远程仓库使用

git pull

git add xxx / commit -m "xx" / git push

git fetch origin /  git reset --hard origin/master   # 强制覆盖