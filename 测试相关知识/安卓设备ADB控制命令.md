---
date: 2024-12-12
---
1.电脑通过USB口连接台架 ，也可以通过网络ip连接但不建议 : 首先电脑连接台架热点，然后命令控制台 adb connect 172.20.0.36

2.打开车机软件scrcpy-win64-v2.4，车机屏幕投屏到电脑

3.推包（如果需要的话）：打开命令工作台，利用指令adb install -t  -r -d --user 10 xxx（xxx为安装包地址）

4.开始测试

5.打印日志：命令工作台 adb shell logcat -v time > 存放路径\log.txt，复现某一BUG操作，然后工作台 ctl C终止日志输入


常用adb命令
adb version ：显示 adb 版本

adb help：帮助信息，查看adb所支持的所有命令

adb connect  ip 通过IP地址连接设备（也可以用USB连接）

adb devices：查看当前连接的设备，已连接的设备会显示出来

adb root：获取Android管理员（root用户）的权限。

adb shell：登录设备 shell，该命令将登录设备的shell（内核），登录shell后，可以使用 cd，ls，rm 等Linux命令

exit：退出

adb reboot：重启设备

adb kill-server：杀死当前adb服务，如果连不上设备时，杀掉重启。（没事不要用它）

adb start-server：杀掉后重启

adb shell pm list packages：列出当前设备/手机，所有的包名

adb shell pm list packages -f：显示包和包相关联的文件(安装路径)

adb install -r -d  -t <文件路径\apk>：覆盖安装包  t表示允许安装测试包（开发过程需要）、d表示允许安装到设备默认位置或更高版本中、
			r表示允许重新安装已存在的应用

adb uninstall <包名>：卸载该软件/app  注意：安装时安装的是apk，卸载时是包名

 adb uninstall ltd.qisi.scenemode

adb shell am force-stop <包名>：强制退出该应用/app

adb shell logcat -v time > <存放路径\log.txt>：输出日志并保存在本地文件
	抓取日志的步骤先输入命令启动日志，然后操作 App，复现 bug，再 ctrl+c 停止日志，分析本地保存的文件。：日志是记录手机系统在运行app时有什么异常的事件

adb shell date 查看当前时间

adb shell getprop persist.eol.vin  获取设备Vin码

adb  pull <remote> <local>  把设备内(remote地址)的文件拉取到本地计算机(local地址)，若无local地址，则文件保存地址为cmd工作目录

E001工程模式老密码  
E001@cchq0431

工程模式密码：
E001：WSr1gbS@yk16!
E202：vZfa66@28t#1D

ADB密码：
E001：zLwbTu8S5WSgCVgQ
E202：55duU3BAzzvW7LLv

input便捷输入
adb shell
input text WSr1gbS@yk16! 
input text vZfa66@28t#1D
input text E001@cchq0431
input text zLwbTu8S5WSgCVgQ

WIFI密码
input text YIbj@12345

13楼台架deviceID
27c481ed