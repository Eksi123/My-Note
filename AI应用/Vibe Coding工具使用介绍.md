---
date: 2026-02-16
---
Vibe Coding，即氛围编程或直觉编程，是AI在编程领域的一个突破性概念。通过vibe coding可以让程序员更专注于功能逻辑本身，以更全局的视角去思考去完成产品研发，AI工具在其中起到的作用从最简单的代码补写 / 代码审查 到复杂的项目生成和框架优化，基本包揽了功能研发阶段的全部工作！当然AI编程工具不是全能的，以现阶段的表现来看，即使是最优先的AI编程工具，仍然难以成熟驾驭大型的项目研发工作，本质上仍然是大模型及AI Agent工具的不足，当然相较于其他领域的AI产品，AI编程工具已经基本形成自己稳定的市场

本人涉猎AI编程工具的时间很短，撰写此文的依据更多是网络上的教程，写文的目的是为了汇总下AI编程工具安装步骤及使用基本操作，方便后续温习

### GitHub Copilot

Github Copliot只是众多vibe coding工具或插件中的一个，类似的还有cursor、codex、trae等等，选择github copliot的原因主要是它和vscode结合的很好。截止到目前，GitHub Copilot 有免费版、10美刀和39美刀三种收费模式，其中免费版只能每个月有限次地调用有限个数的大模型，有没有什么办法让我们免费地无限次地使用Copliot功能呢？如果你所在的公司正好统一配备了大模型key的话，那么最简单的方法就是将GitHub Copilot的大模型替换成公司的大模型，虽然效果不一定见的更好，但至少可以一直用不花钱，Copilot安装及使用方法可参考下面的链接教程

参考链接：[(3 封私信 / 17 条消息) VSCode Copilot 也能支持其他OpenAI兼容接口啦，可以使用其他模型（DeepSeek、Kimi、Qwen）和第三方转发API - 知乎](https://zhuanlan.zhihu.com/p/1951238505524093197)

参考链接：[VSCode Copilot 终极魔改：以智谱 GLM-4.6 为例，一文搞定任意大模型接入 - 海冰1992 - 博客园](https://www.cnblogs.com/haibing1992/p/19173013)

参考链接：[VSCode GitHub Copilot 完整基础教程_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV15BSYBgEnx/?spm_id_from=333.1387.favlist.content.click&vd_source=a28498a2ed8daf78a882503663602007)

![[github copliot工作区.png]]
Github Copliot基本使用只需要考虑1-7即可，其中1为在代码编辑区用ctl + i调出大模型交互窗口；2为开启关闭侧边大模型窗口；3为侧边大模型窗口，如果用过网页或手机版的AI工具对这个应该不陌生；4为添加上下文辅助大模型理解；6为切换其他基座大模型（免费版只有GPT寥寥几个模型，可以自行按教程添加），7为Agent工具选择；咦，是不是忘了5？5其实内置vibe coding工具常见的几种使用模式：（1）Ask模式，只回答问题不修改代码，也就是常见的AI聊天框；（2）Plan模式，同样只回答问题，但不同在于Plan模式下大模型会全面扫描项目文件，通过多轮思考给出一个详尽的规格化的任务或方案清单；（3）Agent模式，通过给AI终端授权，vibe coding工具可以修改或重构代码，执行甚至部署项目

### Claude Code

作为最近风头无二的vibe coding“编程”工具，Claude Code通过直接与终端集成，借助各类skills工具真正做到了零代码开发，在众多vibe coding脱颖而出，理论上claude code根据用户指令可以直接或间接操纵计算机和网络请求。关于Claude Code下载安装可参考下面的一些教程，同样地如果只是想用Claude Code工具而不用官方的claude大模型，可以在环境变量修改模型url和key，如果只有openai协议的模型key而无anthropic的key，那么可通过ccNexus工具转换协议

参考链接：[(3 封私信 / 21 条消息) Claude code 保姆级入门教程，不用学命令行（2025.12 月更新） - 知乎](https://zhuanlan.zhihu.com/p/1985832650116715724)

参考链接：[claudecode安装教程国内使用绕过登录实现模型自【超详细安装步骤】_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV19vc5zUEeQ/?spm_id_from=333.1387.favlist.content.click&vd_source=a28498a2ed8daf78a882503663602007)

参考链接：[lich0821/ccNexus: Intelligent API gateway for Claude Code and Codex CLI - rotate endpoints, monitor usage, and seamlessly integrate OpenAI, Gemini, and other platforms.](https://github.com/lich0821/ccNexus)

![[claude终端.png]]

在powershell等终端使用Claude Code会用到一些常用的快捷操作和命令，如下所示：
- shift + tab：切换权限模式，含默认模式（谨慎使用权限+询问），accept模式（大胆使用权限+询问少），plan模式（只做规划不执行）
- !：切换到终端命令框，注意是英文!
- ctrl + 回车：换行输入
- enter：提交输入
- escape 或 ctrl + C：取消生成
- /clear：清空所有历史对话
- /compact：压缩历史对话内容，保留关键信息
- /exit：退出当前会话

参考链接：[Claude Code 从 0 到 1 全攻略：MCP / SubAgent / Agent Skill / Hook / 图片 / 上下文处理/ 后台任务_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV14rzQB9EJj/?spm_id_from=333.1387.favlist.content.click&vd_source=a28498a2ed8daf78a882503663602007)

参考链接：[Claude Code 完整使用指南一、常用命令 斜杠命令 命令 说明 /help 查看帮助 /config 配置设置（ - 掘金](https://juejin.cn/post/7594398051721396262)


### OpenClaw

最近在工位是不是经常听到”龙虾“这个词？嗯~是开饭了吗？nonono，龙虾指代的是最近另一款出名的AI工具 —— openclaw（之前也叫 clawdbot、Mlotbot），它的定位虽然不是vibe coding工具，而是全天候个人办公助手，但鉴于太太太出名了，我们同样还是简单介绍介绍吧，首先openclaw在github上有自己的开源项目，其活跃度是非常高的，再者openclaw有中文社区[OpenClaw 中文社区 - 开源免费 AI 助手 | WhatsApp/Telegram/微信自动化](https://clawd.org.cn/)，一些安装使用上的问题，以及openclaw的使用小妙招也可以参考这里。下文简单介绍在 linux云服务器上安装openclaw中文版的方法

一键安装链接（国内镜像）：
```
curl -fsSL https://clawd.org.cn/install.sh | bash -s -- --registry https://registry.npmmirror.com
```

安装过程中的一些引导操作可参考下面的视频

参考链接：[openclaw中文版安装教程_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV18bAazeEqy/?spm_id_from=333.337.search-card.all.click&vd_source=a28498a2ed8daf78a882503663602007)

参考链接：[【保姆级】OpenClaw 全网最细教学：安装→Skills实战→多Agent协作，1 小时全精通！_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV1TpAZzeEiZ/?spm_id_from=333.337.search-card.all.click&vd_source=a28498a2ed8daf78a882503663602007)

![[openclaw dashboard.png]]

openclaw自带web服务器，安装的openclaw可以通过openclaw-cn dashboard命令或者http://localhost:18789/?token=xxx(自己设置的密码)直接在浏览器内打开UI页面；如果想远程访问该云服务器来使用openclaw，一种简单的操作是本地计算机先通过SSH隧道访问云服务器，再通过浏览器访问，如下
```
step1：建立SSH隧道
ssh -N -L 18789:127.0.0.1:18789 root@云服务器公网IP
root@云服务器公网IP's password: # 输入root用户密码

step2：本地计算机访问openclaw
浏览器输入 http://localhost:18789/?token=xxx
```
另一种比较安全的操作是将openclaw的请求由云服务器上的nginx代理转发，那么在本地计算机浏览器应输入http://服务器公网IP地址，后续输入token即可访问openclaw

参考链接：[OpenClaw 局域网访问配置指南 - 进化概率论](https://www.normdist.com/2026/02/25/OpenClaw-LAN-Access-Guide/)

如果只打算在终端命令行与openclaw沟通，下面也提供了一些简单的指令：
- openclaw-cn onboard : 交互式配置引导，一般用于首次更改配置
- openclaw-cn configure :  交互式配置引导，已有配置下修改
- openclaw-cn status --all : openclaw服务状态
- openclaw-cn tui :  在终端打开openclaw对话框  —> /exit：退出当前会话
- openclaw-cn dashboard : 在web页面打开openclaw平台（也可通过ip+端口访问）
- openclaw-cn uninstall --all --yes : 完全卸载openclaw
- openclaw-cn gateway start : 启动openclaw服务
- openclaw-cn gateway stop : 暂停openclaw服务
- openclaw-cn gateway restart : 重启openclaw服务
- vim ~/.openclaw/openclaw.json : 修改配置文件
- clawhub install "xxx" : 安装xxx skill


关于Vibe Coding工具使用经验，可参考链接：[(23 封私信 / 83 条消息) 如何看待现阶段坚持不用 AI 的 「古法编程」？ - 知乎](https://www.zhihu.com/question/1924453356719543095/answer/1945274892372115675)
![[vibecoding擅长.png]]
![[vibecoding不擅长.png]]