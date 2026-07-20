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

#### Skill是什么
现在主流的通用Agent基本都内置了除skill外的其他常用工具，如Qwen Code、Claude Code、CodeX等等，因此可以认为Skill是“辅助”Agent完成其他特殊操作的拓展技能，需要特别强调的是




sub-agent工具

#### Skill的下载与创建



#### 常见Skill功能介绍





