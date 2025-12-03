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

# 以下命令如发现执行成功但不生效，加上 --user 10   安装到中控屏   （--user 11 安装到副驾屏）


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
1 adb shell qnx_fastboot   -- 进入fastboot模式
可以用fastboot devices  查看是否真的ok了

2 执行 ./fastboot_flash_dev.sh   或者  ./fastboot_flash.sh   （windows可用gitbash来执行.sh文件，首先需进入fastboot刷机文件夹目录下）

3. 在git bash下用 fastboot reboot重启




--------------投屏有问题  
cd C:\Users\XGQ\Desktop\云开发部文件杂项\基本工具\scrcpy-win64-v2.4
投主屏  scrcpy --video-encoder OMX.google.h264.encoder --display-id 0
投副屏  scrcpy --video-encoder OMX.google.h264.encoder --display-id 1
投天幕屏  scrcpy --video-encoder OMX.google.h264.encoder --display-id 2 （也可能是3）

场景模式设置项投屏：adb shell am start -n ltd.qisi.scenemode/.buzi.setting.BuziSwitchActivity  --display  0


在scrcpy.exe文件目录下，打开命令控制台，输入以上指令

-------------------------语音不好使  adb shell am start -n ltd.qisi.sds/.setting.SettingActivity





------------------ 推荐多模安装
前置：另开一个cmd控制台
adb root

第一步：清除旧文件
adb shell
cd /data/user/10/ltd.qisi.recommend
rm -rf *
cd /data/user/10/ltd.qisi.multimodal
rm -rf *

ls -l 可查看是否清完数据，清除完后exit退出shell

第二步：安装包   推荐包+ 多模包 + 其他对手件包（如QQ音乐）
adb install -d -t -r --user 10 xxx

第三步：强制关闭多模和推荐的服务
adb shell am force-stop ltd.qisi.recommend
adb shell am force-stop ltd.qisi.multimodal

 adb shell am force-stop ltd.qisi.sds


第四步：开启多模和推荐服务
adb shell am startservice -n ltd.qisi.multimodal/.service.QisiMultiModalService
adb shell am startservice -n ltd.qisi.recommend/ltd.qisi.recommend.service.QisiRecommendService

第五步：检查服务是否开启
adb shell ps | findstr rec
adb shell ps | findstr multi


------------------------------------------------------------
模拟信号发送
R档
adb shell am start-service --user 0 -n ltd.faw.car/.HQCarService --es valueType "int" --es key "HQP_VehicleState_GearType" --ei count 2 --el interval 1000 --eia value 1

P档：
adb shell am start-service --user 0 -n ltd.faw.car/.HQCarService --es valueType "int" --es key "HQP_VehicleState_GearType" --ei count 2 --el interval 1000 --eia value 0