---
date: 2026-09-17
---
UI自动化测试即通过脚本模拟用户操作界面（点击、输入、滑动等）并校验界面反馈，常见测试对象分为两类：**网页端Web测试**（浏览器中运行的页面）和**客户端App测试**（安卓/iOS原生应用，含App内嵌的H5/WebView页面）。当前主流的技术选型为：

| 工具 | 测试对象 | 说明 |
| --- | --- | --- |
| **Playwright** | Web网页（浏览器） | 微软开源，支持Chromium/Firefox/WebKit，功能最强、稳定性最好 |
| **uiautomator2** | 安卓App（含WebView） | 基于Google UiAutomator的Python封装，轻量、直连手机 |
| Selenium | Web网页 | 老牌工具，生态大但速度、稳定性弱于Playwright |
| Appium | 安卓/iOS App | 跨平台，功能全但环境搭建重、执行慢 |
| Airtest | 安卓App/游戏 | 网易出品，基于图像识别，适合无控件树的游戏 |

本文重点介绍 **Playwright + uiautomator2 + pytest** 的组合方案。

### 一、Playwright介绍

#### 1.1 功能特点
Playwright是微软开源的浏览器自动化框架（支持Python/Node.js/Java/.NET），相比Selenium有如下优势：
- **自动等待**：操作元素前自动等待其可见、可点击，基本告别`sleep()`和`WebDriverWait`，脚本稳定性大幅提升
- **多浏览器内核**：一套API同时驱动Chromium、Firefox、WebKit（Safari内核）
- **网络拦截**：可以拦截/mock接口请求，实现前端与后端解耦测试
- **强大调试能力**：Trace Viewer（录制回放每一步操作的截图+DOM快照）、自动截图、录像
- **codegen录制**：手动操作浏览器即可自动生成测试脚本
- **移动端模拟**：可模拟手机分辨率、UA、地理位置等
- **原生支持iframe、Shadow DOM、多标签页、文件上传下载**

#### 1.2 安装
```bash
pip install playwright
playwright install          # 下载浏览器内核（Chromium/Firefox/WebKit）
# 若只测Chromium：playwright install chromium

# pytest插件（推荐，与pytest无缝集成）
pip install pytest-playwright
```

#### 1.3 基本使用方法
```python
# demo1：Playwright独立脚本（同步API）
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)   # headless=False可见浏览器
    page = browser.new_page()
    page.goto("https://www.baidu.com")

    # 元素定位 + 操作（自动等待元素可用）
    page.locator("#kw").fill("Playwright自动化测试")   # 输入
    page.locator("#su").click()                        # 点击
    page.wait_for_load_state("networkidle")            # 等待网络空闲

    # 断言：校验搜索结果标题
    assert "Playwright" in page.title()

    page.screenshot(path="result.png")   # 截图
    browser.close()
```

常用元素定位方式（**优先级从高到低推荐**）：
```python
page.get_by_role("button", name="登录")     # 按角色+可访问名称（最推荐，贴近用户视角）
page.get_by_text("确认")                     # 按文本
page.get_by_label("用户名")                  # 按表单label
page.get_by_placeholder("请输入手机号")       # 按placeholder
page.locator("#login-btn")                  # CSS选择器
page.locator("//div[@class='item']")        # XPath（最不推荐，脆弱）
```

常用操作与断言API：
```python
# 操作
locator.click() / dblclick() / fill("text") / press("Enter")
locator.check() / select_option("value") / hover() / set_input_files()
page.goto(url) / page.go_back() / page.reload()
page.wait_for_url("**/home") / page.wait_for_selector(".result")

# 断言（expect带自动重试，比裸assert更稳）
from playwright.sync_api import expect
expect(page.locator(".welcome")).to_be_visible()
expect(page.locator(".welcome")).to_have_text("登录成功")
expect(page).to_have_title(re.compile("首页"))
```

#### 1.4 codegen录制与trace调试
```bash
# 录制：打开浏览器，手动操作，右侧实时生成Python代码
playwright codegen https://www.baidu.com

# 带trace运行pytest用例
pytest --tracing on
# 失败后查看trace（可回放每一步的截图、DOM、网络请求）
playwright show-trace test-results/xxx/trace.zip
```

#### 1.5 与pytest结合（pytest-playwright插件）
安装插件后，测试函数直接注入`page`fixture即可使用，无需手写浏览器启停代码：
```python
# demo2：pytest + Playwright 网页测试（PO模式简化版）
import pytest
from playwright.sync_api import Page, expect


class LoginPage:
    """ 页面对象：封装登录页的元素与操作 """
    URL = "https://example.com/login"

    def __init__(self, page: Page):
        self.page = page
        self.username_input = page.get_by_label("用户名")
        self.password_input = page.get_by_label("密码")
        self.login_btn = page.get_by_role("button", name="登录")
        self.error_tip = page.locator(".error-tip")

    def open(self):
        self.page.goto(self.URL)
        return self

    def login(self, username, password):
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_btn.click()
        return self


@pytest.mark.parametrize("user,pwd,expect_tip", [
    ("admin", "123456", None),          # 正确账号
    ("admin", "wrong", "密码错误"),      # 错误密码
    ("", "123456", "用户名不能为空"),    # 空用户名
])
def test_login(page: Page, user, pwd, expect_tip):
    """ page fixture由pytest-playwright插件自动提供 """
    login_page = LoginPage(page).open()
    login_page.login(user, pwd)
    if expect_tip:
        expect(login_page.error_tip).to_have_text(expect_tip)
    else:
        expect(page).to_have_url(re.compile(".*/home"))
```
```bash
# 运行参数
pytest test_web_login.py --headed            # 有头模式（可见浏览器）
pytest test_web_login.py --browser chromium --browser firefox   # 多浏览器
pytest test_web_login.py --slowmo 500        # 每步操作放慢500ms，便于观察
pytest --video on --screenshot on            # 失败自动录像截图
```

### 二、uiautomator2介绍

#### 2.1 功能特点
uiautomator2（简称u2）是开源库`openatx/uiautomator2`对谷歌UiAutomator测试框架的Python封装。原理是在手机上部署一个**atx-agent守护进程**，PC端Python脚本通过**HTTP（USB或WiFi）**与手机通信，驱动UiAutomator执行操作。特点：
- **轻量**：pip安装即可，无需像Appium那样搭建Node+SDK环境
- **元素定位丰富**：支持resourceId、text、description、className、xpath等
- **App管理**：安装、启动、停止、清理数据
- **手势操作**：点击、长按、滑动、拖拽、多点触控
- **弹窗看护（watcher）**：后台自动处理"允许/取消"等系统弹窗
- **配套工具weditor**：浏览器中实时查看控件树、获取元素属性

#### 2.2 安装与初始化
```bash
# 前提：手机开启开发者模式+USB调试，PC安装adb并能识别设备（adb devices）
pip install uiautomator2
python -m uiautomator2 init        # 向手机安装atx-agent等组件（新版本连接时会自动初始化）

# 控件查看工具（元素定位神器，类似浏览器F12）
pip install weditor
python -m weditor                  # 浏览器打开 http://localhost:17310
```

#### 2.3 基本使用方法
```python
# demo3：uiautomator2独立脚本（以系统计算器为例）
import uiautomator2 as u2

d = u2.connect()            # USB连接唯一设备；也可 u2.connect("序列号") 或 u2.connect("手机IP")
print(d.info)               # 设备信息
print(d.device_info)

d.app_start("com.android.calculator2")   # 启动App（包名）
d.app_stop("com.android.calculator2")    # 停止App
# d.app_install(url) / d.app_uninstall(pkg) / d.app_clear(pkg)

# 元素定位 + 操作：d(选择器).click()
d(resourceId="com.android.calculator2:id/digit_7").click()
d(text="+").click()
d(text="3").click()
d(description="等于").click()

# 断言：读取控件属性
result = d(resourceId="com.android.calculator2:id/result").get_text()
assert result == "10"

d.screenshot("result.png")               # 截图
xml = d.dump_hierarchy()                 # 导出当前界面控件树（配合weditor定位元素）
```

常用元素定位方式：
```python
d(text="登录")                      # 文本完全匹配
d(textContains="登")                # 文本包含
d(textMatches=r"登录|注册")          # 文本正则
d(resourceId="com.xx:id/btn")      # 资源id（最推荐，需App开发规范）
d(description="更多选项")            # content-description
d(className="android.widget.Button")
d(className="android.widget.Button", instance=2)   # 同类第3个
d.xpath('//android.widget.Button[@text="登录"]')    # xpath
# 组合定位：父子/兄弟关系
d(resourceId="list").child(text="第1项")
```

常用操作、等待与弹窗处理：
```python
# 手势
d.click(0.5, 0.5)                    # 按屏幕比例坐标点击
d.swipe(start_x, start_y, end_x, end_y, duration=0.5)   # 滑动
d.swipe_ext("up", scale=0.8)         # 上滑（翻页常用）
d.long_click(x, y, duration=1.0)     # 长按
d.drag(sx, sy, ex, ey)               # 拖拽
d.press("home") / d.press("back")    # 物理按键
d.send_keys("你好")                   # 输入文本（先click输入框获得焦点）

# 等待（显式等待，避免sleep）
d(text="首页").wait(timeout=10.0)              # 等待元素出现
d(text="加载中").wait_gone(timeout=10.0)       # 等待元素消失
d.implicitly_wait(10.0)                        # 全局隐式等待
d.app_wait("com.xx.app", front=True, timeout=20)  # 等待App启动到前台

# 弹窗看护：后台线程自动点掉弹窗，避免干扰测试
d.watcher.when("允许").click()
d.watcher.when(xpath='//android.widget.Button[@text="取消"]').click()
d.watcher.start(2.0)     # 每2秒检查一次
```

### 三、App内嵌Web页面（H5/WebView）的测试方案

客户端App中经常嵌入H5页面（WebView），常见三种测试方案：

**方案1：直接用uiautomator2操作（最简单，多数场景够用）**
WebView渲染出的H5元素在控件树中表现为`android.webkit.WebView`的子节点，text、content-desc等属性通常可以直接定位；实在定位不到时可退化为坐标点击。
```python
d(text="H5页面里的按钮文字").click()
```

**方案2：切换chromedriver操作WebView（精准，类似Appium切context）**
要求：手机WebView开启调试（App内`WebView.setWebContentsDebuggingEnabled(true)`，一般测试包/Debug包默认开启），且手机Chrome版本与chromedriver版本匹配。
```python
# 列出手机上所有可调试的webview
print(d.shell("cat /proc/net/unix | grep webview_devtools"))
# 切换到webview上下文，之后即可用类selenium语法操作H5元素
d.set_chrome_driver("chromedriver.exe")
web = d.chrome(package="com.xx.app")
web.find_element("css", "#login-btn").click()
d.chrome.close()      # 用完切回native
```

**方案3：Playwright通过CDP连接手机WebView（Web测试技能复用）**
将手机的WebView调试端口通过adb转发到PC，Playwright直接`connect_over_cdp`接管，之后就是纯Web测试写法，可与网页端测试代码共用页面对象。
```bash
# 找到webview的devtools socket名（形如 @webview_devtools_remote_12345）
adb shell cat /proc/net/unix | grep devtools
# 端口转发：把socket映射到PC的9222端口
adb forward tcp:9222 localabstract:webview_devtools_remote_12345
```
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    page = browser.contexts[0].pages[0]     # 拿到App里正在展示的H5页面
    page.get_by_role("button", name="提交").click()
```

> 车机场景补充：车机的中控WebView同理可用方案2/3；若车机系统限制无法开调试，可用方案1或ADB坐标模拟（参考[[YQ端侧自动化测试框架]]）。

### 四、pytest + Playwright + uiautomator2 统一测试项目架构

一个同时覆盖"网页端Web + 客户端App（含H5）"的UI自动化项目，推荐如下架构（延续接口自动化框架的分层思想，见[[Pytest自动化测试框架介绍]]）：

```
ui-auto-test/
├── common/                    # 基础工具类
│   ├── logger.py              # 日志采集器
│   ├── config_reader.py       # 配置文件读取器
│   └── file_util.py           # 文件/截图处理
├── core/                      # 自动化核心基类
│   ├── web_base_page.py       # Web页面基类（封装Playwright通用操作）
│   ├── app_base_page.py       # App页面基类（封装u2通用操作）
│   └── asserts.py             # 通用断言（失败自动截图/trace）
├── pages/                     # 页面对象层（POM模式）
│   ├── web/
│   │   ├── login_page.py      # 网页登录页
│   │   └── home_page.py       # 网页首页
│   └── app/
│       ├── home_page.py       # App首页
│       └── h5_activity.py     # App内嵌H5页面
├── testcases/                 # 测试用例层
│   ├── conftest.py            # 全局fixture：浏览器/设备初始化、失败截图钩子
│   ├── web/
│   │   └── test_web_login.py
│   └── app/
│       ├── test_app_home.py
│       └── test_app_h5.py
├── data/                      # 测试数据（yml/json，用例数据驱动）
│   ├── web_login_data.yml
│   └── app_data.yml
├── config/
│   └── setting.ini            # 环境配置：url、账号、设备序列号等
├── reports/                   # Allure测试报告输出目录
├── pytest.ini                 # pytest配置（标记、路径、日志）
├── requirements.txt           # pytest/playwright/uiautomator2/allure-pytest/PyYAML
└── run_test.py                # 一键执行入口（可分web/app批次执行）
```

**分层职责与测试逻辑**：
（1）`core`基类封装"点击、输入、等待、断言"等原子能力，屏蔽Playwright/u2的API差异；
（2）`pages`页面对象（POM）继承基类，把每个页面的**元素定位和操作**集中维护——UI一改，只需改对应page文件，用例不动；
（3）`testcases`用例只描述**业务步骤和校验点**，通过conftest的fixture拿到初始化好的page/设备对象；
（4）Web与App用例共用同一套pytest执行、数据驱动、Allure报告体系，通过`@pytest.mark.web` / `@pytest.mark.app`标记区分批次。

**conftest.py 核心示例**：
```python
import pytest
import uiautomator2 as u2
from playwright.sync_api import sync_playwright


# ========== Web端fixture（若装了pytest-playwright插件，可直接用官方page fixture） ==========
@pytest.fixture(scope="session")
def browser():
    """ 整个测试会话只启动一次浏览器 """
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True)
    yield browser
    browser.close()
    pw.stop()


@pytest.fixture(scope="function")
def web_page(browser):
    """ 每条用例一个新页面，互不干扰；失败自动截图 """
    page = browser.new_page()
    yield page
    if page.context.pages:  # 用例失败时截图
        pass
    page.close()


# ========== App端fixture ==========
@pytest.fixture(scope="session")
def android_device():
    """ 连接安卓设备/车机，开启弹窗看护 """
    d = u2.connect()               # 多设备时从setting.ini读序列号：u2.connect(SERIAL)
    d.implicitly_wait(10.0)
    d.watcher.when("允许").click()
    d.watcher.when("取消").click()
    d.watcher.start(2.0)
    yield d
    d.watcher.stop()
    d.press("home")


# ========== 失败自动截图/附加到Allure ==========
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        # App用例失败截图
        d = item.funcargs.get("android_device")
        if d:
            import allure
            allure.attach(d.screenshot(), name="失败截图",
                          attachment_type=allure.attachment_type.PNG)
```

**core基类示例（App端）**：
```python
# core/app_base_page.py
class AppBasePage:
    """ App页面基类，所有页面对象继承它 """

    def __init__(self, d):
        self.d = d

    def click(self, **kwargs):
        self.d(**kwargs).click()

    def input_text(self, text, **locator):
        self.d(**locator).click()
        self.d.send_keys(text)

    def swipe_up(self, times=1):
        for _ in range(times):
            self.d.swipe_ext("up", scale=0.8)

    def wait_and_assert_exist(self, timeout=10, **kwargs):
        assert self.d(**kwargs).wait(timeout=timeout), f"元素未出现: {kwargs}"

    def start_app(self, package):
        self.d.app_start(package, stop=True)   # stop=True先杀进程冷启动
```

### 五、完整Demo示例

#### demo4：pytest + u2 App测试（POM模式）
```python
# pages/app/home_page.py
from core.app_base_page import AppBasePage


class HomePage(AppBasePage):
    PKG = "com.android.settings"

    def open(self):
        self.start_app(self.PKG)
        return self

    def click_menu(self, name):
        self.click(text=name)
        return self

    def swipe_find_menu(self, name):
        """ 列表页滑动查找目标菜单 """
        self.d(scrollable=True).scroll.to(text=name)
        self.click(text=name)
        return self


# testcases/app/test_app_home.py
import allure
import pytest
from pages.app.home_page import HomePage


@allure.epic("客户端App测试")
@allure.feature("设置应用")
@pytest.mark.app
class TestSettings:

    @allure.title("打开设置-进入关于本机")
    def test_about_phone(self, android_device):
        home = HomePage(android_device).open()
        home.swipe_find_menu("关于手机")
        home.wait_and_assert_exist(textContains="版本信息")

    @allure.title("打开设置-进入WLAN页面")
    def test_wlan(self, android_device):
        home = HomePage(android_device).open()
        home.click_menu("WLAN")
        home.wait_and_assert_exist(text="WLAN")


if __name__ == '__main__':
    pytest.main(["-s", "-v", __file__, "--alluredir", "./reports"])
```

#### demo5：App内H5页面测试（u2定位 + 失败时adb转发切Playwright）
```python
# testcases/app/test_app_h5.py
import pytest


@pytest.mark.app
def test_app_h5_page(android_device):
    """ 打开App内嵌H5活动页，填写表单并提交 """
    d = android_device
    d.app_start("com.xx.app", stop=True)
    d(text="活动中心").click()               # native入口
    d(textContains="活动").wait(timeout=15)  # 等待H5加载（WebView渲染完成）

    # H5内元素直接按text/description定位（方案1）
    d(className="android.widget.EditText", instance=0).click()
    d.send_keys("13800000000")
    d(text="立即提交").click()
    d(text="提交成功").wait(timeout=10)
    assert d(text="提交成功").exists
```

#### demo6：Web与App混合业务流测试（一条用例跨端）
```python
# testcases/test_mix_flow.py
# 场景：Web管理后台创建一条数据 -> App端刷新校验数据同步
import pytest


@pytest.mark.web
@pytest.mark.app
def test_create_on_web_show_on_app(web_page, android_device):
    # 1. Web端：管理后台创建数据
    web_page.goto("https://admin.example.com")
    web_page.get_by_label("名称").fill("自动化测试数据001")
    web_page.get_by_role("button", name="保存").click()
    web_page.get_by_text("保存成功").wait_for()

    # 2. App端：下拉刷新校验同步
    android_device.app_start("com.xx.app", stop=True)
    android_device.swipe_ext("down")                      # 下拉刷新
    assert android_device(text="自动化测试数据001").wait(timeout=20)
```

#### run_test.py 一键执行
```python
import os
import pytest

if __name__ == '__main__':
    # 全部执行；也可按标记分批：-m web / -m app；-n auto为pytest-xdist并行
    pytest.main([
        "testcases/",
        "-v", "-s",
        "--alluredir", "./reports",
        "--clean-alluredir",
    ])
    os.system("allure serve ./reports")
```

### 六、最佳实践与常见问题

1. **元素定位优先级**：Web端优先`get_by_role`/`get_by_text`（贴近用户视角、抗改版），其次id/css，最后xpath；App端优先`resourceId`，其次text/description，尽量避免坐标点击（分辨率一变就失效）
2. **杜绝sleep，使用显式等待**：Playwright自动等待；u2用`wait()/wait_gone()/implicitly_wait()`
3. **POM页面对象模式是UI自动化的灵魂**：元素定位与业务用例分离，UI变更维护成本从"改N条用例"降为"改1个page文件"
4. **用例独立性**：每条用例不依赖其他用例的执行结果和执行顺序，fixture中做好前置状态准备（如App冷启动`app_start(pkg, stop=True)`）
5. **失败现场保留**：失败自动截图（u2的`screenshot()`）、录屏，Playwright开trace（`--tracing on`），并attach到Allure报告，这是UI自动化排查问题的关键
6. **弹窗与不确定性**：App测试用u2的`watcher`全局看护系统弹窗；Web测试用`page.on("dialog")`处理alert
7. **执行效率**：Web端用`pytest-xdist`多进程并行；App端受限于物理设备数量，可用多台设备+`--dist loadscope`分流；CI上Web跑headless，App接入设备农场（如STF、云真机平台）
8. **适用性提醒**：UI自动化脚本编写和维护成本高，只应覆盖**核心主流程的回归测试**（登录、支付等），不要追求全量UI覆盖，详见[[Pytest自动化测试框架介绍]]中关于自动化适用场景的讨论
