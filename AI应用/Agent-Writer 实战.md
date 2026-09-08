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

![[agent-writer web页面.png]]

下面是Agent-Writer的整体项目架构，除去涉及GUI前后端的/web目录和简单演示的/demo目录，整体可分为两部分（1）基础且核心的agent-llm、agent-graph、base-agent以及tools/builtin，

全部代码由AI生成

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                              │
│                     (程序入口)                               │
│   解析命令行参数 → 创建 AgentWriter → 启动 CLI/Web 模式        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    AgentWriter 主类                         │
│   • 管理所有 Agent 实例（通过 @指令切换）                      │
│   • 持有 WritingWorkflow 和 ProjectManager                  │
│   • 解析用户输入，路由到对应 Agent                            │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   普通 Agent    │  │  WritingWorkflow│  │ ProjectManager  │
│ (6个独立Agent)  │  │   (写作工作流)   │  │  (项目管理)       │
│                 │  │                 │  │                 │
│ • ChatAgent     │  │ 三阶段编排：     │  │ • 创建/加载项目   │
│ • NovelWriter   │  │ 1.写作前审查     │  │ • 读写大纲/章节   │
│ • OutlinePolish │  │ 2.章节写作       │  │ • 列出章节       │
│ • ContentPolish │  │ 3.写作后审查     │  │                 │
│ • SummaryGen    │  │   (最多重试3次)  │  │                 │
│ • InfoQuery     │  │                 │  │                 │
└────────┬────────┘  └────────┬────────┘  └─────────────────┘
         │                    │
         │                    ▼
         │          ┌─────────────────────┐
         │          │  PreWritingReviewer │
         │          │  PostWritingReviewer│
         │          │  (使用 ChatOpenAI)   │
         │          └─────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│                      BaseAgent 基类                         │
│   • 封装 AgentGraph 调用                                     │
│   • 管理 SystemPrompt + Tools                               │
│   • 提供统一的 chat() 接口                                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    AgentGraph (核心引擎)                     │
│   • LangGraph StateGraph 实现                               │
│   • Agent-Loop: START → llm_node → (工具调用?) → END         │
│                              ↓ 是                           │
│                         tool_node → llm_node (循环)         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      基础设施层                              │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │config_manager│  │ agent_logger │  │    tools/    │       │
│  │  (配置管理)   │  │  (日志模块)   │  │  (工具系统)   │       │
│  │              │  │              │  │              │       │
│  │• LLM配置     │  │• 统一日志     │  │• builtin/    │       │
│  │• 输出目录    │  │• 调试/错误    │   │• custom/     │       │
│  │• 热更新      │  │              │   │• invoke_skill│       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                   prompts/ (提示词模板)               │   │
│  │  • being_writer.md  • outline_polisher.md            │   │
│  │  • content_polisher.md  • chat_agent.md  ...         │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```


#### 基于Pi搭建Agent-Writer