---
date: 2026-01-13
---
AI的发展日新月异，从模型能力到模型应用，无时无刻不在影响着日常的生活工作。在软件测试领域AI应用也有了一定的发展，本文仅基于个人见识和思考撰写此文（部分idea实际可能已经落地应用）

#### 服务器端AI+测试

简单来讲就是接口Api的测试，测试对象包括显式的url链接和隐式的客户端、小程序网络入口等，本质上都是特定协议的接口。若把接口理解为一个函数，那么访问接口就是调用一个函数，可能最终只调用这一个函数（单链路），也可能过程中会进一步调用其他函数（多链路），函数的入参和返回结果是确定的，也即接口的请求数据和响应数据是确定的，只要输入输出和访问路径是确定的，那么理论上就有可能将接口的测试过程自动化，甚至AI化

接口测试的另一个特点是，在一个web网页或者一个客户端程序中，所用到的核心接口数量总是不多的（相比于客户端交互操作），像电商领域关键接口如用户登陆接口、商品查询接口、商品收藏接口、创建订单接口、订单查询接口、支付接口、物流查询接口等。以上这两个特点保证了接口测试领域的自动化和AI化是可行且成本较低的

接口测试的AI应用包含了从需求分析 -> 用例生成 -> 自动化用例执行 -> 结果断言 -> 缺陷分析 ->报告生成的一条龙服务，其中自动化用例执行可采用Pytest框架来实现

（**1）需求分析+用例生成**：接口测试的需求文档通常即指接口文档，在使用AI生成接口测试用例时，通过给AI输入接口文档（注意数据脱敏）+测试用例模板，同时针对不同类型接口给予对应的prompt提示词，就可以生成一份大致可用的接口测试用例数据（以下脚本仅供参考，不建议直接使用）

```python
# LLM_client

import os  
import openai   
   
class LLMclien():  
    def __init__(self,base_url,api_key,model):  
        self.client = openai.OpenAI(  
            api_key = api_key,  
            base_url = base_url,  
            timeout = 30  
        )  
        self.model = model  
  
    def chat(self,prompt, max_tokens=1000, temperature=0.5):  
        try:  
            response = self.client.chat.completions.create(  
                model=self.model,  # 当前大模型厂商可选model  
                messages=[{"role": "user", "content": prompt}],  # role通常分为user和assistant两种类型  
                max_tokens=max_tokens,   # 最大输出长度  
                temperature=temperature  # temperature越高，模型输出越随机化  
            )  
            return response.choices[0].message.content  
        except Exception as error:  
            self.handle_error(error)  
  
    def handle_error(self, error: Exception):  
        if isinstance(error, openai.APITimeoutError):  
            logger.info("错误！大模型请求超时".format(self.timeout))  
        elif isinstance(error, openai.APIConnectionError):  
            logger.info("错误！大模型连接失败")  
        elif isinstance(error, openai.AuthenticationError):  
            logger.info("错误！大模型api_key错误")  
        else:  
            logger.info("错误!详情为{} ".format(error))  
  
llm_client = LLMclien(base_url=xxx,  
                      api_key=yyy,  
                      model=zzz)  
```

```python
import json

# 登陆接口文档
api_doc = {
    "接口名称": "用户登录",
    "请求方法": "POST",
    "接口路径": "/api/v1/auth/login",
    "请求参数": {
        "username": {"类型": "string", "必填": True, "约束": "5-20位字母数字"},
        "password": {"类型": "string", "必填": True, "约束": "6-20位字符"},
        "captcha": {"类型": "string", "必填": False, "描述": "图形验证码"}
    },
    "响应结构": {
        "成功": {"code": =200, "message": "登陆成功"},
        "失败": {"code": !=200, "message": "用户名或密码错误等"}
    }
}

# AI生成测试用例
def generate_test_cases_byAI(api_doc):
    # 构造Prompt
    prompt = f"""
    根据以下接口文档，生成10条登录接口测试用例（仅需测试数据）：
    {json.dumps(api_doc, ensure_ascii=False, indent=2)}
    
    用例要求：
    1.用例场景要求：覆盖正常场景、异常场景、边界值和安全测试
    2.用例模板要求：用例ID、用例名称、优先级、请求数据、预期结果
    3.输出格式要求：JSON格式
    """
    
    # 调用AI接口并返回生成结果
    response = llm_client.chat(prompt)
    
    # 生成结果转换为JSON
    cases_data = json.loads(response)
    
    # 转换为列表形式的测试用例
    test_cases = []
    for i, case_data in enumerate(cases_data["test_cases"], 1):
        case = LoginTestCase(
            case_id=case_data["id"],
            case_name=case_data["case_name"],
            test_data=case_data["test_data"],
            priority=case_data["priority"]
            expect_result=case_data["expect_result"]
        )
        test_cases.append(case)
    
    return test_cases
```

（2）**测试断言+缺陷分析+报告生成**：特别地，当测试接口生成结果比较复杂且随机性较强时，同样可以通过AI+prompt的方式完成辅助断言，若断言失败，还可根据响应码和输出结果分析其缺陷成因，最后基于报告模板生成测试报告（以下脚本仅供参考）

```python
import json
from datetime import datetime

class AI_Test:
    def __init__(self):
        self.test_results = []
    
    # 1. AI智能断言：自动判断响应是否符合预期
    def ai_assertion(self, test_name, request_data, response_data, expect_result):
        """
        使用AI判断实际响应是否符合预期
        expected_hint: 简单提示，如"应该登录成功"或"应该提示密码错误"
        """
        prompt = f"""
        测试场景: {test_name}
        请求数据: {json.dumps(request_data, ensure_ascii=False)}
        实际响应: {json.dumps(response_data, ensure_ascii=False)}
        预期结果: {expect_result}
        
        请判断测试是否通过，返回JSON格式:
        {{
            "passed": true/false,
            "reason": "判断理由",
            "defect_severity": "严重/一般/轻微" (如果failed)
        }}
        """
        
		# 调用AI接口并返回断言结果
        response = llm_client.chat(prompt)
		# 断言结果转换为JSON
        assert_result = json.loads(response)
        return assert_result
    
    # 2. AI缺陷分析：失败时自动分析根因
    def ai_defect_analysis(self, failed_test_name, request_data, response_data, error_log=""):
        """分析失败测试的可能原因"""
        prompt = f"""
        分析以下测试失败的原因：
        测试名称: {failed_test_name}
        请求: {json.dumps(request_data, ensure_ascii=False)}
        响应: {json.dumps(response_data, ensure_ascii=False)}
        错误日志: {error_log}
        
        可能原因包括：参数错误、业务逻辑bug、性能问题、环境配置错误等。
        返回JSON格式分析结果：
        {{
            "root_cause": "可能根因描述",
            "suspicious_location": "可疑代码模块",
            "suggestions": ["建议1", "建议2"]
        }}
        """
        
		# 调用AI接口并返回缺陷分析结果
        response = llm_client.chat(prompt)
		# 断言结果转换为JSON
        analyse_result = json.loads(response)
        return analyse_result
    
    # 3. 生成测试报告
    def generate_report(self):
        """生成测试报告"""
        total = xxx
        passed = yyy
        failed = zzz
        
	    prompt = f"""
	    根据以下测试结果生成一份简洁的测试报告：
	    
	    测试摘要：
	    - 总用例数: {total}
	    - 通过: {passed}
	    - 失败: {failed}
	    - 通过率: {(passed/total*100):.1f}%
	    
	    详细结果:
	    {json.dumps(test_results, ensure_ascii=False, indent=2)}
	    
	    要求：
	    1. 生成执行摘要
	    2. 列出失败用例及可能原因
	    3. 提供改进建议
	    4. 返回JSON格式
	    
	    返回格式:
	    {{
		    "report_name": "xxx报告"
	        "executive_summary": "测试摘要",
	        "failed_cases": [{{"test_name": "", "analysis": ""}}],
	        "recommendations": ["建议1", "建议2"]
	    }}
	    """
        
		# 调用AI接口并返回报告内容
        response = llm_client.chat(prompt)
		# 报告内容转换为其他格式并报告
        test_report = save_to_word(response)
```

#### 客户端AI+测试

广义的客户端测试对象涵盖了web页面、小程序、App等，与服务器端接口测试相比，客户端的测试明显更加复杂多样，不仅需要考虑界面交互逻辑、UI设计，还包括界面稳定性、点击或触控的延迟时间、用户的主观体验等等。因此尽管理论上来讲接口测试和界面测试都是给定一个输入，反馈一个输出，但实际上两者的测试复杂程度和断言复杂程度差距很大。综上，客户端测试的自动化建设和AI+建设难度相相较于服务器端测试也更高。同样地，我们从 生成测试用例 —> 用例自动化执行 —> 测试断言（含缺陷分析）—> 生成报告 来讨论AI在客户端测试可能的应用

**用例生成**：在用例生成阶段，接口测试所需输入最大的资料便是接口文档，以如今AI的能力可以非常轻松的针对接口的使用场景来拓展它的用例边界。但客户端测试往往面对的是一个复杂的需求文档+UE交互稿+UI设计图，并且还需要考虑客户端应用所在设备的使用…… 预想的一种需求分析+用例生成的方法为：构建一个AI工具或平台，通过连接设备来识别抓取客户端内应用内各种定义的操作基本的操作可能需要用户来提示录制），然后输入规范的需求文档+UE/UI稿文件，让AI工具来自动生成并覆盖客户端应用内的操作流（或者说测试步骤），最后将这些操作流包装为一条条规范的测试用例。另一种思路是让AI来模拟用户在客户端的操作。客户端使用的基本操作无非是点击、长按、连点、滑动这些，为何不让AI自己来思考应该如何进行下一步呢？AI工具可以拥有自己的“眼睛”，“手”甚至是“嘴巴”，那么理论上也具备自主思考并操作的能力

**用例自动化执行+断言**：AI工具若有生成用例的能力，那么同样便有执行用例的能力，故用例自动化执行不作讨论。用例执行完后如何断言呢？第一个需要参考的便是UE/UI稿，UE中规定了客户端应用不同场景下操作的交互结果，UI则规定应用中各种元素（如图片，文字等）的样式。第二个需要考虑的便是用户的使用体验，如点击或触控是否延迟过长、点击是否卡顿或崩溃等等，通过这两个方面可以基本cover用例执行的断言，若断言失败，还可有依据的给出失败的表层原因

**现有工具**：最基础的客户端自动化测试工具如Selenium、Appium，两者都是通过下发操作指令+界面元素定位断言来实现测试，但缺点很明显！用例的构建维护太复杂（需要写大量代码），当人机交互非常复杂时这种难度会大大增加，很有可能造成测试1分钟，而写代码构建用例需要1天的情况，若是该部分功能不需要后期持续测试，那么便没有任何自动化测试的意义！为了使用例构建更加智能化，目前推出的测试工具还有Testin、Airtest等，这些工具允许使用视觉大模型工具来识别客户端界面内的各种元素并制作为组件库以供调用，用例的制作只需要人工录制一遍即可完成，大大提升了客户端自动化测试的效率！但离构想的AI自动化测试还有很长一段路要走。

#### 大模型AI+测试

是的你没听错！用一个大模型去评估另一个大模型，准确来说是用一个通用大模型去评估一个垂直领域的大模型产品，这在业界已经不足为奇，毕竟大模型产品如雨后春笋般出现，如果缺乏自动化评估手段是很难保障其质量的。大模型产品本质上即算法产品，实际对外暴露的通常也是一个接口Api，因此它的难点不在于如何测试，而在于如何评估。在大模型产品的研发训练阶段，算法工程师有一系列评估指标来对其评价并根据指标结果进行优化；在测试阶段，人工测试自不必说，难点即在于自动化测试的评估，根本原因在于大模型生成的结果是开放式的，很可能没有固定的集合或边界，因此仅依赖固定的若干条规则来评价往往效果不佳，悲观的是，即使我们采用其他的大模型+Prompt提示词+上下文多轮对话也难以完全解决这个问题，核心问题在于现阶段的AI仍缺乏“自主学习”的能力，仍需要算法工程师的数据更新+模型训练来实现“进化”。

综上来看，大模型产品的评估同时依赖算法工程师研发阶段的评估优化+测试阶段的测试（人工+自动化），其中自动化测试阶段可以使用其他的通用大模型对大模型产品进行评价，但效果方面不能报太大希望