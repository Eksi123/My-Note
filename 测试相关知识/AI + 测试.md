---
date: 2026-01-13
---
AI的发展日新月异，从模型能力到模型应用，无时无刻不在影响着日常的生活工作。在软件测试领域AI应用也有了一定的发展，本文仅基于个人见识和思考撰写此文（部分idea实际可能已经落地应用）

#### 服务器端AI+测试

简单来讲就是接口Api的测试，测试对象包括显式的url链接和隐式的客户端、小程序网络入口等，本质上都是特定协议的接口。若把接口理解为一个函数，那么访问接口就是调用一个函数，可能最终只调用这一个函数（单链路），也可能过程中会进一步调用其他函数（多链路），函数的入参和返回结果是确定的，也即接口的请求数据和响应数据是确定的，只要输入输出和访问路径是确定的，那么理论上就有可能将接口的测试过程自动化，甚至AI化

接口测试的另一个特点是，在一个web网页或者一个客户端程序中，所用到的核心接口数量总是不多的（相比于客户端交互操作），像电商领域关键接口如用户登陆接口、商品查询接口、商品收藏接口、创建订单接口、订单查询接口、支付接口、物流查询接口等。以上这两个特点保证了接口测试领域的自动化和AI化是可行且成本较低的

接口测试的AI应用包含了从需求分析 -> 用例生成 -> 自动化用例执行 -> 结果断言 -> 缺陷分析 ->报告生成的一条龙服务，其中自动化用例执行可采用Pytest框架来实现

（**1）需求分析+用例生成**：接口测试的需求文档通常即指接口文档，在使用AI生成接口测试用例时，通过给AI输入接口文档（注意数据脱敏）+测试用例模板，同时针对不同类型接口给予对应的prompt提示词，就可以生成一份大致可用的接口测试用例数据（以下脚本仅供参考）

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

广义的客户端测试对象涵盖了web、小程序、App等，与服务器端接口测试相比，客户端的测试明显更加复杂多样，不仅需要考虑界面交互逻辑、UI设计，还包括界面稳定性、点击或触控的延迟时间、用户的主观体验等等。因此尽管理论上来讲接口测试和界面测试都是给定一个输入，反馈一个输出，但实际上两者的测试复杂程度和断言复杂程度差距很大。综上，客户端测试的自动化建设和AI+建设难度相相较于服务器端测试也更高





#### 其他领域AI+测试
