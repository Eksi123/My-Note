---
date: 2025-12-15
---
自动化测试是指通过软件工具或脚本代码，来自动执行大量测试用例，有效提高测试效率和覆盖率。但需要注意的是，自动化测试≠智能化测试，自动化测试在技术上主要还是通过预设置的步骤来执行固定动作，而这些步骤的编写往往会花费大量时间，因此自动化测试往往只适合那些**已经开发完成但后期仍会有少量变动维护**的功能产品，针对这些产品做**回归性测试或冒烟测试**。下面简单列出了自动化测试适合与不适合的场景：

**适合自动化**：纯接口测试、Web页面测试、步骤简单的软件UI/UE测试
例1：某电商平台定期会更新网页或App功能，为了不影响核心功能（如登陆，下单，支付），因此必须进行大量测试验证，此时往往就需要自动化测试
例2：基于大模型构建的垂直领域产品，由于大模型会持续训练优化，因此需要定期或者在指定版本对大模型功能进行大量测试验证，此时同样需要用到自动化测试技术

**不适合自动化**：复杂UI/UE测试、需求频繁变更的功能、敏捷阶段的探索性测试、偏向于主观的用户体验性测试、极少需要回归测试的功能
例1：某App刚开发完成提交敏捷测试，此时花费几周的时候来编写自动化测试脚本，不仅仅耗时耗力，影响测试进度，而且编写完的脚本可能只会使用寥寥几次，得不偿失
例2：某App涉及到大量的UI设计，虽然App功能已经开发完成且版本稳定，但采用自动化测试脚本同样不值得，一是UI部分可能长期不会更新迭代，二是复杂UI采用自动化工具来测试，，意味着前期需要花费大量时间来编写脚本

总而言之，**All in 自动化测试的策略肯定是错误的**！是否需要自动化测试，需要兼顾使用场景，前期开发成本，自动化测试效率等多个因素进行考虑。

针对那些适合自动化测试的场景，可使用的工具同样有许多，傻瓜工具如Postman、Apipost；复杂一些的有Jmeter，Airtest；如果想完全把控测试全过程（从用例执行到生成报告），可以采用Python+自动化测试框架来编写自动化测试脚本，下面本文将对主流的Pytest框架进行介绍：

### Pytest框架介绍

下面给出了一个常见的Pytest自动化测试框架，主体部分包括common、core、data、testcase、config以及pytestin

- common ====>> 各种基础工具类方法
    - logger.py ====>> 日志采集器  
    - read_data.py ====>> 文件读取器  
    - llm_clinet.py ====>> 大模型客户端
    - http_client.py ====>> http请求客户端
    - ……
- core ====>> 自动化测试核心方法
    - request.py ====>> 接口请求核心方法
    - assert.py ====>> 断言函数
    - ……
- testcases ====>> 测试用例  
    - conftest.py ====>> Pytest测试框架的核心，为测试用例提供全局管理服务，包括测试前置步骤，修改测试行为，过滤测试用例  
    - test_xx.py ====>> 单测试用例文件，执行run_xx文件可自动识别并执行当前目录下全部单测用例文件
- data ====>> 测试数据文件
    - xx.yml ====>> 存放接口请求所需的数据以及断言关键信息
- test-report ====>> 测试报告  
- config ====>> 测试环境配置文件  
    - setting.ini ====>> 例如存放接口url，登陆信息等
- pytest.ini ====>> pytest测试框架配置文件  
- requirements.txt ====>> 相关依赖包版本记录
- run_testcase.py ====>> 一键执行全部测试用例  
  
**测试逻辑**: 
（1）**单个用例执行**：执行单测文件```test_xx.py```，通过```conftest.py ```调用测试用例数据和钩子函数，通过```setting.ini```调用测试环境数据，  调用```core```和```common```内的函数执行测试并断言，同时在终端打印测试结果
（2）**全部用例执行**：执行run_testcase.py 文件，自动识别testcases下全部形如test_xx.py的单测文件，测试流程同上，最终生成测试报告保存于```test-report ```

此处附上了github仓库中一个pytest测试框架代码以供参考：https://github.com/pytest-dev/pytest

### Pytest、Allure方法介绍

Pytest库提供了一系列服务于自动化测试的手段，包括断言函数、Skip、Fixture函数、钩子函数、自动检索执行用例等等。Allure是一个用于生成并装饰测试报告的工具库，Pytest和Allure两者常常一起使用

Pytest框架下有几个固定的文件：conftest文件、test_xx单测文件、pytest.in配置文件，简单介绍可见上文，此处我们通过这三个文件来介绍Pytest和Allure的基本使用方法：
#### conftest

```python
import pytest

BASE_PATH = xxx
DATA_PATH = yyy

- - -
此处一般用于统一加载测试数据，便于后续单测文件导入
- - -

# Fixture函数
# Fixture函数作用通常为预定义测试环境

@pytest.fixture(scope="session")  
def auth_login(base_url): 
	""" 作用：在整个接口测试前登陆账号 """
	username = xxx
	password = yyy 
	header = {  
	    "Content-Type": "application/x-www-form-urlencoded"  
	}  
	payload = {  
	    "username": username,  
	    "password": password  
	}  
	loginInfo = user.login(data=payload, headers=header)  
	step_login(username, password)  
	yield loginInfo.json()

@pytest.fixture(scope="module")  
def db_connect():  
    """ MySQL连接，在模块结束后自动关闭 """  
    conn = pymysql.connect(  
        host="localhost",  
        user="test",  
        password="test123",  
        database="db_test"  
    )  
    cursor = conn.cursor()   
    yield cursor  
    cursor.close()    
    conn.close()

@pytest.fixture(scope='function')  
def delay_between_cases():  
    """ 每个用例测试执行后等待0.3秒再执行下一个用例 """  
    yield  
    time.sleep(0.3)

""" 
scope为fixture函数的作用域，包括以下四种
function: 默认，每个用例执行一次
class: 每个测试类执行一次
module: 每个测试模块执行一次
session: 测试前执行一次
"""

# 钩子函数
# 钩子函数的作用为控制整个测试流程，包括测试前、测试中、测试结束和报告生成

def pytest_runtest_setup(item):  
    """ 每个测试执行前，自动打印以下信息 """  
    print(f"\n▶️  准备运行: {item.name}")

def pytest_collection_modifyitems(items):  
    """ 收集完测试后，自动添加标记 """    
    for item in items:  
        if "api" in item.nodeid:  
            item.add_marker(pytest.mark.api)

def pytest_terminal_summary(terminalreporter):  
    """ 测试结束后，自动统计 """  
    passed = len(terminalreporter.stats.get('passed', []))  
    print(f"\n📊 总计通过: {passed} 个测试")

"""
钩子函数命名必须是pytest_xx，并且基本圈定为以下几类
会话级：
	pytest_sessionstart(session)  整个测试开始前
	pytest_sessionfinish(session) 整个测试结束后
测试级：
	pytest_runtest_setup(item) 每个测试开始前
	pytest_runtest_call(item) 每个测试执行中
	pytest_runtest_teardown(item) 每个测试结束后
其他
	pytest_collection_modifyitems(items) 收集完测试后
	pytest_terminal_summary(terminalreporter) 测试结束后总结
"""
```
#### test_xx

```python
import pytest  
import allure   
from testcases.conftest import DATA
  
@allure.severity(allure.severity_level.NORMAL)  
@allure.epic("电商平台V2.0")  
@allure.feature("用户模块管理")  
@allure.story("登陆功能") 
class Test_llm():  
    @allure.title("用户登陆-正确账号密码") 
    @allure.description("采用正确的账号密码登陆，账号为xxx，密码为yyy") 
    @pytest.mark.agile  
    @pytest.mark.parametrize("data",DATA)  
    # @pytest.mark.skip(reason="跳过测试")
    def test_llm(self, data):   
        logger.info("***** 开始执行用例 *****")  
		result = request(data)  
        logger.info("***** 根据测试结果断言 *****")  
        assert res_assert(result) 
        logger.info("***** 用例测试结束*****")  
  
if __name__ == '__main__':  
    pytest.main(["-q", "-s", "test_xx.py"])

"""
allure.severity规定了测试用例的优先级，包括BLOCKER, CRITICAL, NORMAL, MINOR, TRIVIAL

从allure.epic到allure.title，测试所属层次逐渐降低；allure.description是对测试用例进一步描述介绍

@pytest.mark.agile 指将当前用例标记为agile类型，标记可自定义

@pytest.mark.parametrize("data",DATA) 为导入测试数据，其中"data",DATA分别为变量名和数据

@pytest.mark.skip(reason="跳过测试") 为跳过当前测试
"""
```
#### pytest.in

下面是常用的一些pytest配置，基本上参照以下配置即可正常使用
```python
[pytest]  
;测试文件路径,测试用例命名  
testpaths = ./testcases  
python_files = test*.py  
  
;测试用例类型标记  
markers =  
    agile : marks tests as agile  
    smoke: marks tests as smoke    
    test : marks tests as test  
;日志配置  
log_cli = False  
  
;测试输出标记  
addopts =  
    -v  
    -s    
    --tb=short    
    --alluredir=test-report/allure-results --clean-alluredir   
    --html=test-report/autotest_report.html --self-contained-html
```

除了上面三个文件外，通常还有一个位于自动化测试项目根目录下的run.py文件，这个文件用于检索执行全部测试用例，并输出测试报告，如下
#### run
```python
# 执行全部测试用例并生成html测试报告  
import pytest  
import subprocess  
  
if __name__ == '__main__':   
    logger.info('正在执行testcases目录下所有测试用例')  
    pytest.main()  
    logger.info('正在生成Allure-html测试报告')  
    subprocess.run('allure generate test-report/allure-results -o test-report/allure-report --clean',  
                   shell=True,  
                   encoding='GBK')  
```
