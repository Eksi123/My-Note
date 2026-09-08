---
date: 2026-07-27
---
从2023到2026年，AI Agent已基本完成了从demo到稳定商用的转变，过往那些基于规则分析、模型预测或者脚本自动化等实现的提效工具或手段，如今几乎都可被囊括在AI Agent的框架之下：大模型充当博学理智逻辑化的大脑中枢，Agent-Loop+Tools充当实践的主力手，Memory充当知识库和记忆录，各种Harness技术用来维持AI Agent的稳定可靠运行。截至当下，主流概念是Agent OS，目标是在已有的计算机操作系统(OS)基础上，搭建起一套智能化的、灵活高效的、安全可靠的人机交互和运行环境

参考链接：[AI技术发展概览 - 知乎](https://zhuanlan.zhihu.com/p/2016187327089751316)

关于AI Agent的基本概念可参考上述链接，现在让我们脚踏实地，一起来学习如何实现Agent的基本结构和运行逻辑，最终目标是搭建一个可用于撰写中短篇小说的Writer AI Agent

#### 如何实现Agent-Loop?
Agent-Loop是整个Agent运行的核心框架，无论是LLM思考决策还是工具调用执行都依附于Agent-Loop这一底层框架机制上，目前Agent-Loop的实现普遍参考并结合了ReAct、Reflection、Plan等模式，总体上可概括为 LLM思考 -> LLM决策与工具调用 -> 工具执行与反馈，且在执行完多个Loop后引入 LLM反思 这一步骤。实践证明，即使是在HotpotQA（多跳问答）和 FEVER（事实验证）这些较为简单的任务上，Agent-Loop也比纯CoT或者Act表现要好，这些表明了Agent较高的实用价值。下文给出了一个AI Agent的实现Demo，包含工具注册，Agent-Loop等基本要素


```python
'''
AI Agent Demo实现，重点介绍Agent-Loop，工具注册和调用等实现原理
Agent-Loop:思考 -> 行动 -> 观察
Tool_call:tool定义 -> tool注册 -> tool调用 -> tool执行
'''

import json
import openai

# 1. 大模型封装
class LLM:
    """
    # OpenAI的response 是一个 ChatCompletion 对象
    response = client.chat.completions.create(...)

    response.id                 # "chatcmpl-abc123"
    response.object             # "chat.completion"
    response.created            # 1234567890 (时间戳)
    response.model              # "gpt-3.5-turbo"
    response.usage              # Token 使用统计
    response.choices            # 回复选项列表（通常只有1个）

    进一步
    message = response.choices[0].message

    message.role               # "assistant"
    message.content            # 文本回复内容（字符串或None）
    message.tool_calls         # 工具调用列表（列表或None）
    """
    def __init__(self):
        self.client = openai.OpenAI(
            api_key=xxx,
            base_url=xxx,
            timeout=30
        )
        self.model = xxx

    def chat(self, messages, tools=None):
        """调用大模型，支持工具调用"""
        kwargs = {
            "model": self.model,
            "messages": messages,
            "max_tokens": 512,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message

llm = LLM()


# 2. 工具定义与注册函数
tool_registry_list= {}  # 工具注册表

def register_tool(tool_name, description, parameters, func):
    """注册工具"""
    tool_registry_list[tool_name] = {
        "description": description,
        "parameters": parameters,
        "function": func
    }

def get_tools_schema():
    """获取工具的OpenAI格式schema"""
    return [
        {
            "type": "function",
            "function": {
                "name": tool_name,
                "description": info["description"],
                "parameters": info["parameters"]
            }
        }
        for tool_name, info in tool_registry_list.items()
    ]

  
# 3. 自定义工具(get_weather)注册
def get_weather(city: str) -> str:
    """Mock天气查询"""
    mock_data = {
        "北京": {"天气": "晴", "温度": "25°C", "湿度": "40%", "风力": "微风"},
        "上海": {"天气": "多云", "温度": "22°C", "湿度": "65%", "风力": "东南风3级"},
        "广州": {"天气": "小雨", "温度": "28°C", "湿度": "80%", "风力": "南风2级"},
        "深圳": {"天气": "阴", "温度": "26°C", "湿度": "70%", "风力": "东风2级"},
    }
    data = mock_data.get(city, {"天气": "未知", "温度": "N/A", "湿度": "N/A", "风力": "N/A"})
    result = {"城市": city, **data}
    return json.dumps(result, ensure_ascii=False)

# 工具注册:get_weather
register_tool(  
    tool_name="get_weather",
    description="查询指定城市的天气信息",
    parameters={
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "城市名称，如：北京、上海"
            }
        },
        "required": ["city"]
    },
    func=get_weather
)

  
# 4. Agent-Loop简单实现
def execute_tool(tool_name: str, tool_args: dict) -> str:
    """执行调用的工具"""
    if tool_name not in tool_registry_list:
        return f"错误：工具 {tool_name} 不存在"
    tool_func = tool_registry_list[tool_name]["function"]
    return tool_func(**tool_args)

def agent_loop(user_input: str, max_iterations: int = 5):
    """Agent-Loop：思考 -> 行动 -> 反馈"""
    messages = [
        {"role": "system", "content": "你是一个智能助手，可以使用工具来帮助用户完成任务。"},
        {"role": "user", "content": user_input}
    ]
    
    tools = get_tools_schema()
    
    for _ in range(max_iterations):
        # 1. LLM思考决策（包含了状态评估）
        response = llm.chat(messages, tools=tools)
        
        # 2. 判断是否需要调用工具
        if response.tool_calls:
            messages.append({
                "role": "assistant",
                "content": response.content or "",
                "tool_calls": response.tool_calls
            })

            # 3. 执行工具调用
            for tool_call in response.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                print(f"[调用工具] {tool_name}({tool_args})")
                tool_result = execute_tool(tool_name, tool_args)
                print(f"[工具结果] {tool_result}")

                # 4. 将工具结果反馈给LLM
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })
        else:
            # 没有工具调用，返回最终回答
            return response.content

    return "抱歉，处理过程超出循环次数，请重新尝试。"


# Agent 启动  
if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("AI Agent Demo演示")
    print("已注册工具: get_weather (Mock)")
    print("输入'exit'或'quit' 退出")
    print("=" * 50 + "\n")
    while True:
        try:
            # 输入完成后点击enter回车
            user_input = input("用户: ").strip()
            if user_input.lower() in ["quit", "exit", "q", "byebye", "拜拜", "再见"]:
                print("拜拜！祝您有美好的一天！")
                break

            if not user_input:
                print("请输入有效指令或问题。")
                continue

            response = agent_loop(user_input)
            print(f"\nAgent: {response}\n")

        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"\n发生错误: {e}\n")
```

#### 基于LangChain和LangGraph搭建Agent Writer

参考项目：[Eksi123/AI-Agent-Writer-Dev](https://gitee.com/Eksi/ai-agent-writer-dev)

![[langgraph节点示意图.png]]
LangChain和LangGraph是构建LLM和Agent应用的重要的开源框架，相较于上面通过自定义函数来实现Agent的过程，LangChain直接封装了LLM调用、工具注册、agent-Loop和execute_tool等复杂的流程，提供给了用户简化的开发方式，除此之外，LangChain还提供了Agent接入文档向量库、数据库、MCP服务器等外部数据的手段，关于LangChain的简单用法可参考上述项目中的 （/demo/demo-langchain.py；LangGraph是整个LangChain生态中实现并扩展Agent-Loop最重要的工具！LangChain通常只用于构建LLM和工具之间循环交互这一简单逻辑，如果要在其中插入一些复杂的固定的流程，如不同的工具调用分支、状态和断点管理、人工审批等，就需要用到LangGraph的有向状态图功能（简单如上图），此时LLM、工具或者其他执行操作都被视为节点Node，而节点之间的路由选择（选择下一节点、是否终止Loop或者返回LLM等）则通过条件边Conditional Edge实现，关于LangGraph的简单用法可参考上述项目中的 /demo/demo-langgraph.py


```
ai-agent-writer-dev/
├── core/                              # 核心模块
│   ├── agent_llm.py                  # LLM 客户端封装（支持 OpenAI / Ollama）
│   ├── agent_logger.py               # 日志模块
│   ├── agent_graph.py                # LangGraph Agent 状态图（Agent-Loop 实现）
│   ├── config_manager.py             # 配置管理（运行时动态修改 LLM 配置）
│   ├── project_manager.py            # 小说项目管理器（创建/加载/切换/删除）
│   │
│   ├── agents/                       # Agent 定义
│   │   ├── base_agent.py             # Agent 基类（封装 LangGraph 调用）
│   │   ├── novel_writer.py           # @写作 Agent（执行写作工作流）
│   │   ├── outline_polisher.py       # @大纲润色 Agent
│   │   ├── summary_generator.py      # @汇总说明 Agent
│   │   ├── content_polisher.py       # @小说润色 Agent
│   │   ├── info_query.py             # @信息查询 Agent
│   │   └── chat_agent.py             # 自由对话 Agent（默认，无 @指令时使用）
│   │
│   ├── workflow/                     # 写作工作流引擎
│   │   ├── writing_workflow.py       # 工作流控制器（大纲审查→写作→逻辑审查）
│   │   ├── outline_reviewer.py       # 大纲审查逻辑
│   │   └── logic_reviewer.py         # 正文逻辑审查逻辑
│   │
│   ├── tools/                        # Agent 工具系统
│   │   ├── __init__.py               # 工具注册表（自动加载 + 热加载）
│   │   ├── builtin/                  # 内置工具
│   │   │   ├── read_tool.py          # 文件读取（支持行范围）
│   │   │   ├── write_tool.py         # 文件写入（追加/覆盖模式）
│   │   │   ├── edit_tool.py          # 文件编辑（文本替换）
│   │   │   ├── glob_tool.py          # 文件搜索（glob 模式匹配）
│   │   │   ├── list_tool.py          # 目录列表（文件和文件夹）
│   │   │   ├── todo_tool.py          # 任务清单管理
│   │   │   ├── ask_tool.py           # 向用户提问
│   │   │   └── online_tool.py        # 网络请求（获取网页内容）
│   │   │
│   │   └── custom/                   # 用户自定义工具（Skill 格式，热加载）
│   │       ├── README.md             # 工具开发指南
│   │       ├── example-word-count/   # 示例：字数统计工具
│   │       │   ├── SKILL.md          # 工具描述文档
│   │       │   └── scripts/
│   │       │       └── word_count.py # 工具实现
│   │       └── example-file-info/    # 示例：文件信息工具
│   │           ├── SKILL.md
│   │           └── scripts/
│   │               └── file_info.py
│   │
│   └── prompts/                      # 系统提示词模板（Markdown 格式）
│       ├── being_writer.md           # 写作 Agent 提示词
│       ├── outline_polisher.md       # 大纲润色提示词
│       ├── content_polisher.md       # 内容润色提示词
│       ├── outline_review.md         # 大纲审查提示词
│       └── logic_review.md           # 逻辑审查提示词
│
├── web/                              # Web 界面
│   ├── app.py                        # Flask Web 服务 + REST API
│   ├── index.html                    # 前端页面入口（HTML 结构）
│   ├── css/
│   │   └── style.css                 # 前端样式
│   └── js/                           # 前端 JavaScript 模块
│       ├── app.js                    # 全局状态、初始化、工具函数（必须最先加载）
│       ├── project.js                # 项目 CRUD 与管理
│       ├── chat.js                   # 对话与 Agent 切换
│       ├── outline.js                # 大纲面板管理
│       ├── chapters.js               # 章节目录树与内容管理
│       └── settings.js               # 设置面板与配置向导
│
├── output/                           # 小说产出目录
│   └── {小说名}/
│       ├── outline.md                # 大纲
│       └── chapters/                 # 章节正文
│           └── 第一卷-命运的邂逅/     # 卷目录：第X卷-{卷名}
│               └── 第一卷_第1章_初入江湖.md  # 章节文件：第X卷_第Y章_{章节名}.md
│
├── config.ini                        # 配置文件（LLM / Ollama / Web Server）
├── requirements.txt                  # Python 依赖
└── main.py                           # 命令行入口（支持 --web 参数）

```

上面是参考项目Agent-Writer的项目架构，除去涉及GUI前后端的/web目录下代码，整体代码可分为为分为两部分（1）核心部分的agent-llm、agent-graph、base-agent以及tools/builtin，




#### 基于Pi搭建Agent-Writer