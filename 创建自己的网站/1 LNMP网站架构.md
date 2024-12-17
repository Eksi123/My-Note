---
date: 2024-12-16
---
### LNMP架构
**LNMP**：即Linux、Nginx、Mysql、Php，是一组用于搭建、运行、维护动态网站或服务器的软件名称组合，LNMP网站架构是指在Linux平台下，由运行Nginx的web服务器，运行PHP的动态页面解析程序和运行MySQL的数据库组成的网站架构
**Linux**：最受欢迎的开源操作系统，代表版本如debian、ubuntu、centos
**Nigix**：一种高性能的 HTTP 和反向代理服务器，支持高并发连接
**Mysql**：关系型数据库管理系统，用于存储和管理数据
**Php**：服务器端脚本语言，用于生成动态内容，并与 MySQL 数据库进行交互

### LNMP工作原理
![[LNMP工作原理.png]]
**第一步**：用户在浏览器输入 域名或者IP 访问网站
**第二步**：用户在访问网站的时候，向 Web 服务器 发出 http request 请求，服务器响应并处理 Web 请求，返回静态网页资源，如 CSS、Picture、Video 等，然后缓存在用户主机上。
**第三步**：服务器调用动态资源，PHP 脚本调用 fastCGI 传输给 php-fpm，然后 php-fpm 调用 PHP 解释器进程解析 PHP 脚本。
**第四步**：出现大流量高并发情况，PHP 解析器也可以开启多进程处理高并发，将解析后的脚本返回给 php-fpm，然后 php-fpm 再调给 Fast-cgi 将脚本解析信息传送给 Nginx，服务器再通过 http response 传送给用户浏览器。
**第五步**：浏览器再将服务器传送的信息进行解析与渲染，呈现给用户。

### LNMP部署方法

**前提条件**：有一个自己的Linux服务器，操作系统一般为centos或unbuntu，权限为root

【1】安装并部署Nginx
```mysql
step1: 更新nginx官方yum源
vim /etc/yum.repos.d/nginx.repo
	[nginx-stable]
	name=nginx stable repo
	baseurl=http://nginx.org/packages/centos/$releasever/$basearch/
	gpgcheck=1
	enabled=1
	gpgkey=https://nginx.org/keys/nginx_signing.key

step2: yum安装nginx软件
yum install -y nginx

step3: 启动nginx服务,检查服务是否安装正确
systemctl start nginx
systemctl enable nginx
采用ip地址访问nginx服务

step4：修改nginx进程所有者为xxx
useradd -s /sbin/nologin -M xxx
vim /etc/nginx/nginx.conf 
	user  xxx;

step5：重新加载nginx配置文件
systemctl reload nginx
```

【2】安装并部署Mysql
mysql和mariadb基本一致
```mysql
step1: 安装数据库软件
yum install mariadb-server mariadb -y

step2: 启动数据库服务
systemctl start mariadb.service 
systemctl enable mariadb.service

step3: 给mysql数据库服务设置密码
mysqladmin -u root  password '123456' --- 设置密码   
mysql -u root -p123456
```

【3】安装Php

【4】安装WordPress