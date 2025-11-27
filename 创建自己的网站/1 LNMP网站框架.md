---
date: 2025-11-01
---
### LNMP架构简介
**LNMP**：即Linux、Nginx、Mysql、PHP（也可指Python），是一组用于搭建、运行、维护动态网站或服务器的软件名称组合，LNMP是指在Linux平台下，运行Nginx的web服务器，运行PHP的动态页面解析程序，运行MySQL的数据库组成的网站架构。
**Linux**：最受欢迎的开源操作系统，代表版本如debian、ubuntu、centos
**Nigix**：一种高性能的 HTTP 反向代理服务器，支持高并发连接，用人话说就是处理HTTP请求以及将请求分发给后端的服务器效率嘎嘎高
**Mysql**：关系型数据库管理系统，用于存储和管理数据
**PHP**：服务器端脚本语言，在接收Nigix分发的代理请求后，可与 MySQL 数据库进行交互生成动态内容
**Wordpress**：一个基于PHP语言开发的博客平台，用于创建和管理个人博客，可拓展性较强
**总结**：LNMP架构本质上就是一个请求代理器(Nginx) + 一个数据计算器和HTML生成器(PHP) + 一个数据库(Mysql)，之所以选Linux作为搭载平台是因为性能更强、更稳定，且开源免费！

### LNMP架构的工作原理
![[LNMP网络框架图.png]]
在浏览器内，我们点击URL链接访问网页的时候能发现两种页面，一种页面内容万年不变并且加载很快（比如登陆页面，一些老网站的主页面），一种页面内容可变但加载较慢（简单理解指刷新后内容可变），之所以会有这种区别，原因即在于我们点击URL链接，浏览器发出的HTTP请求有静态请求和动态请求之分：

**静态请求**：Nginx收到HTTP请求后，解析URL发现只是为了读取服务器硬盘上某路径下的html、mp4或png等文件，那么作为资源中转站，Nginx索取这些预置资源文件并返回给浏览器，浏览器直接打开或渲染后打开文件，在打开html文件时可能存在并发请求资源文件

**动态请求**：Nginx收到HTTP请求后，解析URL发现目的是为了查询某些内容或执行某个接口函数，那么Ngnix经由FastCGI协议将请求（即.php文件）转发给PHP-FPM进程管理器，PHP-FPM新开一个子进程用于处理该请求（运行.php文件），处理过程中会调取硬盘上某路径下的html模板来拼接生成html主文件（也可只生成json等文件），并将之返回给Nginx，后续操作与静态请求一致

对比两者可知，动态请求和静态请求的区别在于是否调取了PHP等后台服务器或计算器来处理请求，静态请求是为了读取硬盘上现成的文件，而动态请求是为了调用后台程序执行某项操作，实际目的可能并不是为生成文件

LNMP属于传统的网站架构，其特点就是由PHP主导数据查询、程序计算和HTML生成等操作，此时前端（视觉展示）和后台（程序运行）不分家，目前主流网站一般采用**前后端分离架构**，关键即在于将HTML生成的工作交给了JS，PHP等后台服务器专心处理数据和执行程序即可，架构图如下：
![[前后端分离架构.png]]

为了更方便更高效地进行web的团队开发，前后端框架应运而生，这些框架往往提供了现成的模板，工具和结构等等，主流的前端框架如React、Vue、Angular；主流的后端框架如Sprint Boot、Express、Lavarel、Django。此外，前端开发不仅仅指网页页面开发，还包括H5、小程序开发，甚至移动端app、游戏开发也借鉴了前端技术栈的特点。

##### 关键名词解释

**URL**：统一资源定位符，也即网址，是互联网上用来标识和定位资源的标准地址格式。一个完整的URL通常包含：*协议*://*主机名(域名)*:*端口*:*资源所在路径*?*查询参数*，如https://www.example.com:80/path?key=value，其中URL的端口号默认为80可省略

**HTTP协议**：超文本传输协议，定义了浏览器与服务器之间请求<->的通信模式，该模式下由浏览器发起请求（包含请求行，请求头和请求体），服务器（也即Nginx）收到请求后作出响应（包含状态行，响应头和响应体），其中请求行指请求方法+URL，状态行包含返回的响应码。HTTPS与HTTP协议相近，相较于HTTP，HTTPS对于通信安全的要求更高，因此逐渐成为网站开发的首选

**代理**：代理通俗来讲就是充当中间商。以浏览器和服务器之间的通信为例，Nginx作为代理器隔绝了两者之间的直接通信，两者之间互不“相识”，所有数据的传输都需要通过Nginx来转发。代理分为正向代理与反向代理，所谓正向代理即为客户端（用户）服务的代理，用户能够对代理器进行配置，正向代理的典型如VPN技术、科学上网；同理反向代理是为目标服务器工作的代理，典型如Nginx、API网关

**同步和异步**：也称作阻塞模式和非阻塞模式，指的是两种调度处理任务的方式。同步模式下调用方必须得等被调用方执行完并返回结果才继续自己的任务（如前台客服热线，必须上一通电话打完才能接下一通电话）；而异步模式下调用方发起请求后立即返回无需等待，先干自己的事儿，监听到回调后再针对性处理（如线上客服，可以同时与多位用户沟通）。在LNMP架构中，Nginx处理多个动态请求的模式是异步的（Nginx <-> PHP），而浏览器接收HTML页面是同步的（browser <-> Nginx）

**进程和线程**：进程是正在运行的程序实例，是资源分配的最小单位，拥有独立的内存和系统资源供调用。线程是进程的下一级概念，属于某进程下执行流，是CPU调度的最小单位。在LNMP架构中，PHP处理来自Nginx的多个动态请求时，会由PHP-FPM创建多个子进程来处理请求

PS：可以看到，同步和异步属于任务调度的不同方式，而进程和线程是任务处理具体手段，它们的特点可用下表总结
![[线程进程和同步异步.png]]

**HTML、CSS和JS**：HTML属于超文本标记语言，作用即在“文本”内标记出标题、段落、图片等内容，以便于浏览器解析；CSS是用于修饰HTML的描述语言，两者都属于被浏览器解析渲染的对象，HTML构建出页面的骨架，而CSS可对页面进一步修饰美化。JS(Javascript)是真正运行于浏览器中的编程语言，拥有查询计算，发起请求的能力，JS的作用是让页面“活”起来，使得人机交互更灵活高效

**服务器性能指标**：评价一个WEB服务器可从业务指标和硬件指标两方面着手，业务指标如 并发连接数、文件吞吐量、响应时间等；硬件指标如CPU占用、内存占用、磁盘I/O速度等。此外在压力测试下考验服务器的稳定性也十分重要




### LNMP部署方法

**前提条件**：有一个自己的Linux服务器，操作系统一般为centos或unbuntu，权限为root

【1】安装并配置Nginx
```mysql
step1: yum安装nginx软件
dnf -y install http://nginx.org/packages/centos/8/x86_64/RPMS/nginx-1.18.0-1.el8.ngx.x86_64.rpm
nginx -v

step2：修改/etc/nginx/conf.d/nginx.conf 文件，进而与php联动
vim /etc/nginx/conf.d/default.conf
{修改一}
    location / {
        root   /usr/share/nginx/html;
        index  index.html index.htm index.php;  # 增加index.php
    }

{修改二} 取消下面这段代码的注释
    location ~ \.php$ {  
        root           /usr/share/nginx/html;  # 项目文件存储地址 # 改动1
        # fastcgi_pass   127.0.0.1:9000; # 端口监听
        fastcgi_pass   unix:/var/run/php-fpm/www.sock; # 套接字监听 # 改动2
        fastcgi_index  index.php;
        fastcgi_param  SCRIPT_FILENAME  $document_root$fastcgi_script_name; # 改动3
        include        fastcgi_params;
    }

step4：修改/etc/nginx/nginx.conf文件中的user为www
vim /etc/nginx/nginx.conf 
	user  www;

step4：启动nginx服务,检查服务是否正常
systemctl start nginx
systemctl enable nginx
采用http://IP地址的方式访问nginx服务，如果有Welcome to nginx!就说明成功了
```

【2】安装并配置Mysql
```mysql
step1: 安装数据库软件
yum install mariadb-server mariadb -y

step2: 启动数据库服务
systemctl start mariadb.service 
systemctl enable mariadb.service

step3: 给mysql数据库服务设置密码
mysqladmin -u root  password '123456' # 设置密码   
mysql -u root -p123456
```

【3】安装并配置Php
```mysql
step1: 添加并更新 epel 源
dnf -y install epel-release
dnf update epel-release

step2:删除缓存的无用软件包并更新软件源
dnf clean all
dnf makecache

step3:启动 PHP 7.3 模块，安装所需 PHP 应用
dnf module enable php:7.3
dnf install php php-curl php-dom php-exif php-fileinfo php-fpm php-gd php-hash php-json php-mbstring php-mysqli php-openssl php-pcre php-xml libsodium

step4:编写配置文件,修改php进程所有者为www
vim /etc/php-fpm.d/www.conf
user = www
group = www
……
;listen = 127.0.0.1:9000
listen = /var/run/php-fpm/www.sock

step5:启动php服务
systemctl start php-fpm
systemctl enable php-fpm

step6:验证php与nginx联动是否正常
echo "<?php phpinfo(); ?>" >> /usr/share/nginx/html/index.php
采用http://IP地址/index.php的方式访问，如果出现php version就说明正常
```

访问.php动态页面文件，常见问题及解决思路：
（1）访问失败，提示无网络：可能是Nginx服务器未正常启动 / 网关被卡住
（2）文件不存在：资源文件被删除或迁移 / 资源访问路径不对 / 资源访问权限不对
（3）错误页面：nginx和php配置文件中用户名不统一 / fastcgi_pass和listen未对应上 / 配置文件访问权限不对

访问报错时，首先应该
（1）查看nginx和php服务器是否正常启动  systemctl status nginx / php-fpm
（2）未启动，查看配置文件是否有误  nginx -t / php-fpm -t
（3）已启动，查看日志提示信息 
tail -f /var/log/nginx/error.log     /   tail -f /var/log/php-fpm/www-error.log

php监听端口或套接字文件
（1）监听端口：通过网络来实现nginx和php联动，适用于多台计算机间的服务器联动，但需要考虑网络延迟、网络安全和防火墙设置
（2）监听套接字文件：通过Unix 域套接字来实现nginx和php联动，适用于一台计算机内的服务器联动，但需要确保文件权限正确设置


【4】安装并配置Wordpress
```
step1: 下载并解压Wordpress至/usr/bin目录下
cd /usr/bin
wget https://wordpress.org/latest-zh_CN.tar.gz
tar -xzf latest-zh_CN.tar.gz


```