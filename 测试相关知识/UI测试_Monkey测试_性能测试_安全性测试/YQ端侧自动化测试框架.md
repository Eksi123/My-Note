---
date: 2024-12-17
---

### 项目名称 C100
- common
	- cmd_control.py
	- constants.py
	- utils.py
- data
	- aiqiyi.xml
- PageView
	- BasePage.py
	- AiqiyiPage.py
- testcase
	- test_aiqiyi.py
- log.html

### 文件内容
【1】common目录下存放了测试所需的方法和参数，其中cmd_control.py使用cmd模拟点击中控界面内的功能按键，同时可强制杀死该进程；constants.py存放了中控界面内固定按键的坐标；utils.py存放了测试的基本方法，包括埋点日志获取，xml文件读取和元素定位方法。
【2】data目录下存放了某APP功能界面元素的xml文件，用于元素定位，如aiqiyi.xml。
【3】PageView目录下存放了模拟点击某APP功能按键的操作，以爱奇艺为例，包括了进入退出爱奇艺，点击播放音乐，点击收藏等等。其中BasePage.py存放了基本的点击，退出，双击，滑动操作；AiqiyiPage.py在BasePage.py基础上界定爱奇艺功能按键的专属操作。
【4】testcase目录下存放了爱奇艺功能按键的测试用例，test_aiqiyi.py在AiqiyiPage.py和cmd_control.py的基础上，设计了日志抓取，模拟操作，输出打印等，不过最终能否通过测试还得需要人工判定。
【5】 log.html文件用于存放日志信息，便于bug定位和修复。实际收集日志采用
allure包
### 执行逻辑

![[端侧自动化测试架构.png]]
