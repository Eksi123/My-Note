---
date: 2025-10-22
---
通俗来讲，git就是用于管理本地文件的一个数据库，它能够存储并回溯你所有的修改记录；git远程托管平台就是把数据库（含修改记录）放到线上，并且保证团队开发的需求和远程本地数据传输的安全性。git + git远程托管平台构成了现代互联网相关企业最重要的开发工具之一。

## 如何保证数据传输的安全性

在git中，一个项目的全部数据及其版本修改记录用一个git仓库（repository）来汇总管理。在实战中，我们一般先在远程托管平台上新建一个空仓库，然后将其clone下载到本地，开发人员在本地这个仓库内进行开发，由于本地仓库内包含了远程仓库的url等信息，因此基于远程访问可通过pull+commit+push等操作实现本地和远程的数据传输，具体操作可参考[Git基本概念与使用 - 知乎](https://zhuanlan.zhihu.com/p/585264829)

如何保证数据传输的安全性呢？最直接的方式就是要求每次本地（local）到远程（remote）数据的上下行都需要通过认证，在git中通常有两种手段，一是SSH密钥认证，二是Access token（令牌）

### SSH密钥

通常，SSH密钥本地存放在C:\Users\用户名\\.ssh路径下，默认包含id_rsa.pub（公钥）和id_rsa（私钥）两个文件，而远程则保存在Github、Gitee等平台的setting-SSH中，并且只保留**公钥**。新建一对密钥操作如下

```shell
step1：打开git bash命令控制台

step2：查看.ssh目录下是否已有公钥和私钥，若有则可直接将公钥copy到平台上
ls ~/.ssh

step3：若无公钥私钥，则可采取如下方式新建
ssh-keygen -t ed25519 -C "email"  # email建议写当前项目所在git托管平台的邮箱

Enter file in which to save the key (/c/Users/用户名/.ssh/id_ed25519): 
若，直接Enter回车  # 生成的一对公钥私钥保存在/c/Users/用户名/.ssh/id_ed25519中
若，/c/Users/用户名/.ssh/id_work  # 保存在/c/Users/用户名/.ssh/id_work中（需存在该文件）

Enter passphrase (empty for no passphrase):
若，直接两次Enter回车  # 不为SSH密钥设置密码
若，两次输入密码回车 # 设置密码

即可设置成功

采用SSH密钥认证，则clone远程项目需通过SSH协议（可在平台项目下copy克隆指令）
git clone git@gitee.com:平台账户名/项目名.git
```

在本地生成一对SSH密钥后，将公钥附在远程托管平台的setting-SSH中，那么无论是clone远程项目到本地，还是进行本地-远程的pull+push操作时，**git会使用本地私钥（钥匙）去认证（打开）远程托管平台上的公钥（门锁）**，因此必须确保SSH公钥和私钥是成对创建的，如果任何一方发生修改或者丢失，都需要重新生成密钥。SSH密钥认证方式具有以下三个特点：
a：私钥保存在本地计算机，公钥可以附在任何托管平台上使用，即一对密钥全平台使用
b：默认永不过期
c：**泄密风险较高**，由于”公钥“实际上是公开的，若泄露私钥且公钥仍附在平台上，则他人几乎拥有全部的权限修改远程项目

### Token令牌





### Git账号

