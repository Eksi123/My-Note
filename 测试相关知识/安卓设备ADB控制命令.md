---
date: 2024-12-12
---
1. 电脑通过USB口连接台架 
	也可以通过网络ip连接但不建议 : 首先电脑连接台架热点，然后命令控制台 adb connect 172.20.0.36

2.打开车机软件scrcpy-win64-v2.4，车机屏幕投屏到电脑

3.推包（如果需要的话）：打开命令工作台，利用指令adb install -t  -r -d  xxx（xxx为安装包地址）

4.开始测试

5.打印日志：命令工作台 adb shell logcat -v time > 存放路径\log.txt，复现某一BUG操作，然后工作台 ctl C终止日志输入


常用adb命令

adb version ：显示 adb 版本

adb help：帮助信息，查看adb所支持的所有命令

adb connect  ip 通过IP地址连接设备（也可以用USB连接）

adb disconnect ip 断开与某设备的连接

adb devices：查看当前连接的设备，已连接的设备会显示出来

adb root：获取Android管理员（root用户）的权限。

adb shell：登录设备 shell，该命令将登录设备的shell（内核），登录shell后，可以使用 cd，ls，rm 等Linux命令

exit：退出

adb reboot：重启设备

adb shell input text   光标定位后输入文字

adb kill-server：杀死当前adb服务，如果连不上设备时，杀掉重启。（没事不要用它）

adb start-server：杀掉后重启

adb shell pm list packages：列出当前设备/手机，所有的包名

adb shell pm list packages -f：显示包和包相关联的文件(安装路径)

adb install -r -d  -t <文件路径\apk>：覆盖安装包  t表示允许安装测试包（开发过程需要）、d表示允许安装到设备默认位置或更高版本中、
			r表示允许重新安装已存在的应用

adb uninstall <包名>：卸载该软件/app  注意：安装时安装的是apk，卸载时是包名 （卸载不掉的话得加上 --user 10  /  11）

 adb uninstall ltd.qisi.scenemode

adb shell pm clear <包名>：清除应用缓存

adb shell am force-stop  xxx 强制杀死某应用进程 ltd.qisi.scenemode   

adb shell pm disable-user  <包名>   # 禁用某App

adb shell pm disable-user ltd.qisi.scenemode 

adb shell pm enable <包名>   # 解禁某App

adb shell pm enable ltd.qisi.scenemode 

adb  logcat -c ：清除未记录旧日志

adb shell logcat -v time > <存放路径\log.txt>：输出日志并保存在本地文件
	抓取日志的步骤先输入命令启动日志，然后操作 App，复现 bug，再 ctrl+c 停止日志，分析本地保存的文件。：日志是记录手机系统在运行app时有什么异常的事件

adb push <local> <remote> 把本地文件local（含路径）推送到 设备路径remote下

adb logcat | findstr playTtsWithBean  查看语音播报内容

adb shell date 查看设备当前时间

adb shell getprop persist.eol.vin  获取设备Vin码
设置车机VIN
adb shell setprop persist.eol.pdsn 23554365436
adb shell setprop persist.eol.pdsn LFPH3CPP9S2S30111

adb  pull <remote> <local>  把设备内(remote地址)的文件拉取到本地计算机(local地址)，若无local地址，则文件保存地址为cmd工作目录
adb pull /data/misc/logd P301_log/

chcp 65001   将命令控制台输入格式规定为utf-8


Fastboot升级：
1 adb shell qnx_fastboot   --黑屏

2 fastboot devices

3 Windows:Bash xxxx.sh （windows可用gitbash来执行.sh文件）
Mac:./fastboot_flash.sh 

++++++flash_android end++++++

4 fastboot reboot