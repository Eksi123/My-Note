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


## 三、挑战英语长难句

**句子复杂化**：并列句（连接词连接多个简单句 ）  从句（名词性从句，定语从句和状语从句），从句部分都是为了修饰，丰富句子内容，以及文体高级美观
几类重要的从句：时间/地点/原因状语从句，主语从句，宾语从句



复杂句式
：并列句（简单句+连接词的组合） / 从句 （主从句嵌套） / 倒装句（非重点）  