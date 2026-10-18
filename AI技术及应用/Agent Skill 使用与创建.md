---
date: 2026-07-16
---
AI Agent简单理解就是LLM_call + Tool_call，即大模型负责理解、思考、规划和决策；Agent中的各类”泛工具“负责接收决策、干活、输出以及最后反馈给大模型，这套体系已经被证明了它在实践中作用，以QwenCode CLI终端Agent工具为例，它的内置工具包括：

|         工具          |                      作用                       |
| :-----------------: | :-------------------------------------------: |
|     `read_file`     | 读取文件内容（支持文本、图片、PDF、Jupyter Notebook），大文件可分页读取 |
|       `edit`        |             精确替换文件中的指定内容，无需重写整个文件             |
|    `write_file`     |               创建新文件或覆盖写入整个文件内容                |
|       `glob`        |      按文件名模式搜索文件（如 `**/*.py`），返回匹配的文件路径列表      |
|    `grep_search`    |      按正则表达式搜索文件内容（基于 ripgrep），可指定文件类型过滤       |
|  `list_directory`   |                列出指定目录下的文件和子目录                 |
|   `notebook_edit`   |      专门编辑 Jupyter Notebook (.ipynb) 的单元格      |
| `run_shell_command` |          执行终端命令（如 git、npm、python 等）           |
|       `agent`       |            启动子代理去处理复杂的多步骤任务，可并行多个             |
|    `todo_write`     |              创建/更新任务清单，跟踪多步骤工作进度              |
| `ask_user_question` |                向你提问以澄清需求或确认选择                 |
|  `enter_plan_mode`  |              进入规划模式，先做只读调研再制定方案               |
|  `exit_plan_mode`   |             退出规划模式，提交方案供你审批后开始编码              |
|    `tool_search`    |        按需加载延迟注册的 MCP 工具（如浏览器操作、定时任务等）         |
|       `skill`       |               调用已注册的 skill 工作流                |

对于绝大多数用户来说，自主决定Agent能干什么或者拓展Agent的工具能力是非常有吸引力的，而实现这一目标最简单的方式就是了解使用skill

参考链接：[手把手教你在Claude Code中熟练使用SKILL技能！_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV1BFouBYERu/?spm_id_from=333.1007.top_right_bar_window_custom_collection.content.click&vd_source=a28498a2ed8daf78a882503663602007)
#### Skill是什么
现在主流的通用Agent基本都内置了除skill外的其他常用工具（edit、read_file……），如Qwen Code、Claude Code、CodeX等等，因此可以认为skill是“辅助”Agent完成其他特殊操作的独立工具，需要特别强调的是，即使在缺少skill的情况下Agent仍然有可能独立完成任务，比如自己生成skill，生成可执行代码、脚本并执行，当然非必要情况下利用整理好的skill来辅助干活效率更高

有别于edit、read_file这些内置工具，skill在Agent中是以“手册”的形式独立存在的，用户可以自由地“安装”或“卸载”skill，Agent通过注册skill来完成后续的任务，具体内容可参考[AI技术发展概览 - 知乎](https://zhuanlan.zhihu.com/p/2016187327089751316) ，下面本文简单介绍一下skill的文件结构：

```
my-skill/              # 技能文件夹（必须使用小写字母+连字符命名，如 pdf-processing）
├── SKILL.md           # 【必需】技能说明书与操作指令
├── scripts/           # 【可选】可执行脚本（Python、Shell 等）
│   └── utils.py
├── references/        # 【可选】参考文档与知识材料
│   └── reference.md
└── assets/            # 【可选】静态资源与模板文件
    └── resource.md
```

skill示例可参考[Skill-creator技能手册介绍 - 知乎](https://zhuanlan.zhihu.com/p/2062950604679426538)
![[SKILL_md.png]]
（1）**SKILL.md**：唯一必需的核心文件！由YAML 前置元数据（Frontmatter）和 Markdown 操作正文组成，用于skill注册扫描以及具体技能介绍，对于绝大部分简单的skill来讲，只有一个SKILL.md就足够了
（2）**scripts**：可执行脚本，如果需要在使用skil的时候执行某些复杂的脚本或代码，那么可以将其整备好放在scipts目录下，并在SKILL.md中加以说明。scripts的作用就是为了避免AI产生幻觉，生成并执行错误的脚本代码
（3）**references/assets**：参考材料/模板文件，两者本质上就是一个小的知识库，用于存放特殊的文档、资源和模板，同样需要在SKILL.md中加以说明

除上面常见的文件目录，部分skill（如skill-creator）下还包含agents这一目录，agents内是类似SKILL.md的markdown文件，用于规定Agent在使用skill时按照 agents/xxx.md 的要求调起对应的sub-agent来完成任务，此时Agent会将agents/xxx.md 作为prompt注入到新建的sub-agent中

#### Skill的下载与创建
在刚下载并安装完AI Agent后，Agent中skills目录往往是空的，这就需要我们自己去创造所需的skills。skill本质上只是一份标准化的文件夹（由开源社区和AI大厂共同提出skill标准），因此最简单的方法就是模仿并撰写skill，为避免格式化出错导致skill不可用，此处建议通过Aegnt来帮助我们生成对应的文档，或者执行skill-creator来完成skill创建
![[skill-creator.png]]

另一种更受欢迎的方法是从skill市场下载所需的skill，常见skill市场如skill.sh、skillsmp.com、skill hub等等，此处用户还可以从Agent自身的插件市场进行安装（如Claude Code），安装方式就是将skill文件夹拷贝到Agent系统或项目目录的skill路径下（如.qwen/skills 或 my_program/.qwen/skills）。除下载拷贝文件夹外，用户也可以通过skill市场的命令进行下载安装，下载好的skills会自动分发到正确目录
![[skillsmp.png]]

#### 常见Skill功能介绍

（1）**编程与开发类**
- **skill-creator**
    - **功能作用**：这是一个“元技能”（Meta-Skill），专门指导用户如何创建、组织和打包高效的 Skills。它帮助用户将重复性的工作流转化为标准化的 AI 指令集。
    - **核心价值**：授人以渔，提升用户自定义工具的能力。
- **superpowers**
    - **功能作用**：为编码代理提供一套完整的软件开发工作流。它建立在一系列可组合的“技能”和初始指令之上，确保代理能够系统性地执行复杂的开发任务。
    - **核心价值**：提供结构化的开发思维框架，避免 AI 写代码时“东一榔头西一棒子”。
- **ecc-agent-harness-os**
    - **功能作用**：这是一个跨平台的 Agent 工作流操作系统，兼容 Claude Code、Codex、Cursor 等工具。它负责管理 skills、agents、hooks、MCP 配置和记忆等底层逻辑。
    - **核心价值**：相当于 AI 开发环境的“操作系统”，统一管理各种复杂的配置和插件。
- **mcp-builder**
    - **功能作用**：专门用来创建 MCP (Model Context Protocol) 的 Skill。MCP 是连接 AI 模型与外部数据/工具的通用标准。
    - **核心价值**：帮助开发者快速构建符合行业标准的连接器，让 AI 能读取本地数据库或调用外部 API。

（2） **设计与创意类**
- **frontend-design**
    - **功能作用**：为用户创建具有高品质设计、可用于生产的独特前端界面。适用于构建网页组件、页面、工件或应用程序（如网站、着陆页、仪表板）。
    - **核心价值**：弥补 AI 在审美上的短板，确保生成的代码不仅能动，而且好看。
- **remotion-best-practices**
    - **功能作用**：专注于 Remotion（一个用 React 制作视频的库）的最佳实践。指导 AI 如何使用 React 进行视频创作。
    - **核心价值**：针对特定的“代码生成视频”技术栈提供专业规范，减少报错。
- **ui-ux-pro-max**
    - **功能作用**：这是一个 UI/UX 设计专家 Skill。它让 AI 在写前端代码时，自动遵循成熟产品的设计规范，直接产出商用级别的精致界面。
    - **核心价值**：强调“商用级别”和“Pro Max”体验，通常包含更细腻的交互细节和视觉规范。
- **brainstorming**
    - **功能作用**：在进行任何创意工作之前必须使用的 Skill。用于创建功能、构建组件、添加功能或修改行为前的意图探索。
    - **核心价值**：强制 AI 在动手前先“思考”，通过头脑风暴明确需求和设计方向，避免盲目执行。

（3）**办公生产力类**
- **pptx**
    - **功能作用**：全能的 PPT 处理工具。支持创建、编辑、分析 PPT，处理布局、添加评论或演讲者笔记，以及执行其他 PPT 任务。
    - **核心价值**：将繁琐的 PPT 排版和内容填充工作自动化。
- **browser-use**
    - **功能作用**：浏览器交互自动化工具。用于网页测试、表单填写、截图和数据提取。当需要浏览网站、与网页交互时使用。
    - **核心价值**：赋予 AI “手”和“眼”，让它能像人一样操作浏览器完成 repetitive tasks（重复性任务）。

（4）**文档与数据处理类**
- **pdf**
    - **功能作用**：全面的 PDF 操作工具包。用于提取文本和表格、创建新的 PDF 文件、合并/拆分文档以及处理表单。
    - **核心价值**：解决非结构化文档（PDF）难以被机器读取和编辑的痛点。
- **xlsx**
    - **功能作用**：全面支持公式、格式设置、数据分析和可视化的电子表格工具。支持 .xlsx, .xlsm, .csv, .tsv 等格式，包括创建带有复杂逻辑的表格。
    - **核心价值**：让 AI 具备 Excel 专家的能力，不仅能读数据，还能写复杂的公式和生成图表。