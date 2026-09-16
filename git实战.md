---
date: 2025-10-22
---
通俗来讲，git就是用于管理本地文件的一个数据库，它能够存储并回溯你所有的修改记录；git远程托管平台就是把数据库（含修改记录）放到线上，并且保证团队开发的需求和远程本地数据传输的安全性。git + git远程托管平台构成了现代互联网相关企业最重要的开发工具之一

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
git init
git remote add origin git@gitee.com:平台账户名/项目名.git
git clone git@gitee.com:平台账户名/项目名.git
```

在本地生成一对SSH密钥后，将公钥附在远程托管平台的setting-SSH中，那么无论是clone远程项目到本地，还是进行本地-远程的pull+push操作时，**git会使用本地私钥（钥匙）去认证（打开）远程托管平台上的公钥（门锁）**，因此必须确保SSH公钥和私钥是成对创建的，如果任何一方发生修改或者丢失，都需要重新生成密钥。SSH密钥认证方式具有以下三个特点：
a：私钥保存在本地计算机，公钥可以附在任何托管平台上使用，即一对密钥全平台使用
b：默认永不过期
c：**泄密风险较高**，由于”公钥“实际上是公开的，若泄露私钥且公钥仍附在平台上，则他人几乎拥有全部的权限修改远程项目


### Token令牌

HTTP协议是实现仓库数据上下行的另一种方法，在克隆和操作远程托管平台的仓库时，都需要使用平台用户名+密码先登陆，但这样显然太麻烦！于是用于替代用户名+密码完成自动登陆的Access Token就诞生了

相较于SSH协议采取私钥（钥匙）+公钥（锁）的认证方式，HTTP协议下采用Token认证就简单粗暴多了：直接将基于用户名+密码生成的Token码粘贴到远程仓库的url中，url保存地址为 本地项目/.git/config/url。新建Token的方式如下

```shell
step1：打开远程平台的setting-Access Token，添加新的Token，可自定义Token到期时间和使用权限

step2：将生成的Token复制到本地项目的.git/config/url内，具体如
http://oauth2:Token@xxx，其中http://xxx为http协议下的远程项目url
*上述只是最偷懒的一种方式，为避免泄露Token，也可采取其他方法

类似的，采用HTPP协议克隆项目指令为
git init
git remote add origin http://oauth2:Token@xxx
git clone http://oauth2:Token@xxx
```

相对应的，采用Access Token认证具有以下两个特点：
a：新建Token时需要手动设定过期时间
b：**泄密风险较低**，一是Token可以保存得更加隐私或者本地用完即丢，二是在新建Token时可以设定不同权限，包括只读，读+写，以及精确到具体仓库使用等等

### Host和username

PS：为了避免只能用一对SSH密钥去认证所有平台及仓库，git也允许配置多对密钥用于不同仓库的认证手段：
```shell
若~/.ssh路径下有config文件则打开，没有则手动新建一个

Host home
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_home
    IdentitiesOnly yes          # 防止 SSH 把其余钥匙也递出去

Host company
    HostName gilab.com
    User git
    IdentityFile ~/.ssh/id_company
    IdentitiesOnly yes

如上在config文件中定义了不同SSH密钥可用于认证不同"Host"的情况，这里的Host充当的是SSH协议下远程仓库url的一个别名，假设clone到本地的某仓库，其remote url（打开.git/config/url可看）为

url = git@gitee.com:username/xxx.git

假设想采用home下的ssh密钥来认证，那么只需将该url修改为

url = home:username/xxx.git

就实现了上述目标
```


PS：在git中一个常见但不太重要的概念为username / useremail，这两者与远程托管平台上的账户名，邮箱名没有直接关系！但规范使用username / useremail 也是一个良好的习惯，首先来看如何修改它们：

```shell
A:修改某个仓库的name和email，则进入到该项目仓库目录下，打开git bash

git config user.name 账户名
git config user.email 邮箱名

打开该项目仓库的项目的.git/config文件，可看到[user]下已定义你的账户名和邮箱，且该[user]只对该项目有效

B:修改git全局的name和email，则可在任意目录下打开git bash

git config --global user.name 账户名
git config --global user.email 邮箱名

打开C:/Users/用户名/.ssh/config文件，可看到[user]下定义的全局账户名和邮箱，该[user]对所有项目默认有效
```

为什么需要规范使用username / useremail呢，在团队开发中，为了更好的标识个人身份，我们非常有必要规范username的使用，同时为了确保在平台上能看到我们的贡献而不是出现”匿名“提交的情况，因此useremail也需要是平台“已验证邮箱”中的某一个才行

## 团队开发下的git使用

**个人开发**：
要开发的功能简单，通常本地和远程各只需要一个main分支即可，管理仓库具有全部权限，commit提交信息无需规范，自己能看懂就行

**团队开发**：
（1）**业务功能更加复杂**：通常包含多条业务线，每个业务下面需要开发多项功能，功能之间按迭代跟踪，开发时间长。
（2）**遵循严格的分支策略**：远程仓库至少有三个分支，dev分支（每个开发自用的分支）、main分支（主链路分支）、release分支（软件正式发版分支），其中从dev分支到main或release分支的合并往往只能由RM（技术负责人）来操作；本地主要是两类分支，一是专门用于开发新功能的dev-feature分支，二是用于临时修复bug创建的dev-debug分支，除此以外保留本地的dev分支用于pull和push操作。
（3）**仓库结构与权限不同**：团队开发的项目通常位于企业或组织账号下，针对不同的项目以及不同的角色，管理员需要在远程托管平台上为每个人赋予不同的角色（项目经理，开发，测试等）以及不同角色所对应的权限（开发可提交代码，测试只能clone）
（4）**代码提交需规范清晰**：为确保项目参与人（如项目经理，开发，测试人员）能清晰回溯每次commit提交的内容，因此commit的信息需开发书写规范，最基本的要标明本次commit是属于功能开发（feat）还是缺陷修复（fix），以及代码更新的具体内容

### 分支合并

在git中，我们可以形象地把每个项目仓库下的**commit记录（历史版本）看作对工作区在时间轴上某个历史节点的”快照“**，**而分支可理解为在原有时间轴基础上，从某个节点开始另开一条时间轴，并且同样记录自己的”快照“**。因此分支是从主干”分出去的“，但分支与主干共用一个项目仓库

所谓分支合并，就是把分支上的版本记录融入到主干内，使得主干也拥有了分支的特性（此处分支主干是相对概念）。下面列举出了三种分支合并的操作

```powershell
假设本地仓库有主干main / 分支main-feat，远程为origin/main，它们的版本记录为
origin/main：A - B - C

mian：     A - B - C - D
                \
main-feat：       E - F


下面先给出一些基本操作
git branch                查看本地有多少分支（包含主干）
git checkout/switch + 分支名      切换到某分支
git branch + 新分支        创建新的分支
git checkout/switch -b + 新分支   创建并切换新分支
git branch -d + 分支名     删除已合并的分支
git branch -D + 分支名     强制删除未合并的分支
git push origin --delete + 分支名   删除远程分支（分支名不用加origin）


（1）git merge
git checkout/switch main-feat
git merge main

将main的版本合进main-feat，main-feat的版本记录及haed发生变化：
main		A - B - C - D 
				 \        \
mian-feat		   E - F  - M
其中M为版本D和F合并后的新版本记录，main-feat当前head指向M


（2）git rebase
git checkout/switch main-feat
git rebase main
或者  git rebase main main-feat

以main为基底，将mian-feat分叉后的版本copy到基底后面并解决冲突，main-feat的版本记录及haed发生变化：
main		A - B - C - D 
				         \
mian-feat		          E' - F'
其中E'为E与D合并的结果，F'为E'和F合并的结果，main-feat当前head指向F'


（3）git pull
写法1
git checkout/switch main
git pull               拉取远程main分支版本信息并merge到本地main分支（默认）
git pull  --rebase     拉取远程main分支版本信息使用rebase方式合并到本地main分支
写法2
git checkout/switch main
git fetch              获取远程所有分支的版本信息
git merge origin/main  将远程main分支版本信息merge到本地main分支
git rebase origin/main 将远程main分支版本信息使用rebase方式合并到本地main分支
```

可以看到，git pull的合并方式实质是沿用了merge或rebase的方法，下面我们列出merge和rebase的
特点以及它们避免使用的场景
（1）**git merge**
**特点**：将目标分支merge到当前分支，合并过程中会保留完整的合并历史（合并起点+分叉结构），并且最后会生成一条解决合并冲突后的新版本纪录，目标分支不变，当前分支改变。
**避免使用场景**：如果将目标分支merge到当前分支后，会产生无意义的分叉结构导致臃肿，那么就不建议采用merge方式合并。比如将本地main分支merge到main-feat分支，因为main-feat分支可能在开发完功能后就删除，因此没必要保留完整的合并历史。


（2）**git rebase**
**特点**：以目标分支为基底参照，将当前分支新的版本记录放在基底后面，依次解决冲突并变更之前的版本记录，目标分支不变，当前分支改变且从合并点开始新的版本记录变成了一条直线。
**避免使用场景**：永远不要改变公共开发分支的基底！假如main分支为团队共同开发维护的分支，那么千万不要改变本地main分支的基底（❌git checkout main + git rebase xxx）！如果改变了也不要push到origin main！不然当其他开发人员pull merge origin/main的时候就会发现一堆冲突需要解决。简而言之，任何要推送到远程的本地分支，禁止对其做rebase操作。


假设本地仓库为主干main 和 分支main-feat，远程为origin/main，那么通常的代码管理方式为

```powershell
（1）拉取最新的远程分支 
git checkout main 
git pull --reabse # rebase能尽量保持main分支的简洁度 

（2）如有必要，将新功能合并到feat分支 
git checkout main-feat 
git reabse main 

（3）在feat分支开发完功能后，合并到main分支 
git checkout main 
git merge main-feat 

（4）将开发的新功能push到远程 git checkout main git push
```

假设本地仓库为主干main 和 分支main-feat，远程为origin/main和origin/main-feat，本地禁止对远程mian分支进行推送，那么通常的代码管理方式为
```powershell
（1）拉取最新的远程分支
git checkout/switch main
git pull --rebase # rebase能尽量保持main分支的简洁度

（2）如有必要，将新功能合并到feat分支
git checkout/switch main-feat
git merge main

（3）在feat分支开发完功能后，推送到远程分支
git add.
git commit -m "xxx"
git push

（4）远程发起合并请求
请求：origin/main-feat合并到origin/main
```
解决合并冲突的过程，建议第三方工具如pycharm，vscode等IDE或编辑器完成

```powershell
（5）如果想暂存当前分支main-feat的工作内容而不add+commit
git stash push -m "xxx开发进程中"
git checkout xxx
……
git checkout main-feat
git stash pop
或 git stash apply stash@{1}  (stash id可由git stash list获取)
```
### 分支回滚

在开发过程中，若发现已commit提交的代码存在重大问题，且修复问题的成本要高于回退代码重写的成本，这时往往就需要用到分支回滚的操作，即将当前分支的版本回滚到之前的旧版本。

首先需要查看当前分支有哪些历史版本，可以借助IDE或编辑器查看版本图谱，也可以使用命令查看

```powershell
git branch     # 查看本地仓库的所有分支
git branch -r  # 查看远程仓库所有分支
git branch -a  # 查看本地+远程所有分支

git log --oneline  # 查看当前分支版本历史
git log --oneline --graph --decorate --all   # 查看当前仓库所有分支版本历史及合并记录
```

下面给出了常见的两种分支回滚方式，其中reset方法不适用于团队公共开发分支（因为reset会删除历史版本记录），具体实践可以灵活处理
```powershell
（1）git reset
git reset --hrad HEAD~n     # 回退到前第n个版本，工作区和暂存区清除
git reset --hard <commit>   # <commit>为版本id，原理同上
git reset --soft HEAD~n     # 回退到前第n个版本，工作区和暂存区保留
git reset --soft <commit>   # <commit>为版本id，原理同上

# 回滚错误的恢复方法，假设回滚分支为main
git checkout main
git reflog   # 查看操作记录
git checkout -b new_branch <commit> # 基于当分支的<commit>创建恢复分支new_branch


（2）git revert
git revert <commit>  # 新建一个撤销<commit>的新提交
# 如 a - b - c - revert_c  假如<commit>为c

# 回滚错误的恢复方法，假设回滚分支为main
git checkout main
git revert <revert-c>   # 撤销原有的撤销提交，即恢复原提交
```


### 如何书写commit提交信息

```shell
下面是commit书写的几种常见标识：

time：commit时间

mode：功能模块名称

feat：增加了xx甲功能；增加了xx乙功能……

fix：修复了xxA缺陷；修复了xxB缺陷……

refactor：重构了xx方面的代码

docs：文档更新了xx内容

revert：回滚到了xx版本

merge：分支合并
```