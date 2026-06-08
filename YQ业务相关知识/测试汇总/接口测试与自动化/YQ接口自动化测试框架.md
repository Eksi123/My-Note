---
date: 2024-12-17
---
### 项目名称 vehicle-patten-service
- library
	- commons.py
	- constants.py
	- environments.py
- data
	- GET_patten_scene_query.json
- resource
	- 通用工具.robot
- testsuite
	- scenemode.robot
- log.html

### 文件内容
【1】library目录下存放了测试所需的方法和参数，其中commons.py文件存放了接口测试的基本方法，包括获取token，模拟访问，认证登陆，响应结果断言等；constants.py文件记录了测试所需的参数，如车辆vin码，token，测试环境等；environments.py文件主要记录接口测试环境（域名）切换和车主账号信息获取的方法。
【2】data目录下存放了接口访问的请求数据，包含请求行，请求头，请求体等，如 GET_patten_scene_query.json。
【3】resource目录下存放了自定义的Robot Framewor自动化测试关键字，用于模拟访问断言和日志输出的全部过程，如通用工具.robot。
【4】testsuite目录下存放了接口测试用例，可一键式执行。
【5】 log.html文件用于存放日志信息，便于bug定位和修复。

### 执行逻辑
![[接口自动化测试框架.png]]
