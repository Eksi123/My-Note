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
![](../我的图库/网站搭建/LNMP网络框架图.png)
在浏览器内，我们点击URL链接访问网页的时候能发现两种页面，一种页面内容万年不变并且加载很快（比如登陆页面，一些老网站的主页面），一种页面内容可变但加载较慢（简单理解指刷新后内容可变），之所以会有这种区别，原因即在于我们点击URL链接，浏览器发出的HTTP请求有静态请求和动态请求之分：

**静态请求**：Nginx收到HTTP请求后，解析URL发现只是为了读取服务器硬盘上某路径下的html、mp4或png等文件，那么作为资源中转站，Nginx索取这些预置资源文件并返回给浏览器，浏览器直接打开或渲染后打开文件，在打开html文件时可能存在并发请求资源文件

**动态请求**：Nginx收到HTTP请求后，解析URL发现目的是为了查询某些内容或执行某个接口函数，那么Ngnix经由FastCGI协议将请求（即.php文件）转发给PHP-FPM进程管理器，PHP-FPM新开一个子进程用于处理该请求（运行.php文件），处理过程中会调取硬盘上某路径下的html模板来拼接生成html主文件（也可只生成json等文件），并将之返回给Nginx，后续操作与静态请求一致

对比两者可知，动态请求和静态请求的区别在于是否调取了PHP等后台服务器或计算器来处理请求，静态请求是为了读取硬盘上现成的文件，而动态请求是为了调用后台程序执行某项操作，实际目的可能并不是为生成文件

LNMP属于传统的网站架构，其特点就是由PHP主导数据查询、程序计算和HTML生成等操作，此时前端（视觉展示）和后台（程序运行）不分家，目前主流网站一般采用**前后端分离架构**，关键即在于将HTML生成的工作交给了JS，PHP等后台服务器专心处理数据和执行程序即可，架构图如下：
![](../我的图库/网站搭建/前后端分离架构.png)

为了更方便更高效地进行web的团队开发，前后端框架应运而生，这些框架往往提供了现成的模板，工具和结构等等，主流的前端框架如React、Vue、Angular；主流的后端框架如Sprint Boot、Express、Lavarel、Django。此外，前端开发不仅仅指网页页面开发，还包括H5、小程序开发，甚至移动端app、游戏开发也借鉴了前端技术栈的特点。

##### 关键名词解释

**URL**：统一资源定位符，也即网址，是互联网上用来标识和定位资源的标准地址格式。一个完整的URL通常包含：*协议*://*主机名(域名)*:*端口*:*资源所在路径*?*查询参数*，如https://www.example.com:80/path?key=value，其中URL的端口号默认为80可省略

**HTTP协议**：超文本传输协议，定义了浏览器与服务器之间请求<->的通信模式，该模式下由浏览器发起请求（包含请求行，请求头和请求体），服务器（也即Nginx）收到请求后作出响应（包含状态行，响应头和响应体），其中请求行指请求方法+URL，状态行包含返回的响应码。HTTPS与HTTP协议相近，相较于HTTP，HTTPS对于通信安全的要求更高，因此逐渐成为网站开发的首选

**代理**：代理通俗来讲就是充当中间商。以浏览器和服务器之间的通信为例，Nginx作为代理器隔绝了两者之间的直接通信，两者之间互不“相识”，所有数据的传输都需要通过Nginx来转发。代理分为正向代理与反向代理，所谓正向代理即为客户端（用户）服务的代理，用户能够对代理器进行配置，正向代理的典型如VPN技术、科学上网；同理反向代理是为目标服务器工作的代理，典型如Nginx、API网关

**同步和异步**：也称作阻塞模式和非阻塞模式，指的是两种调度处理任务的方式。同步模式下调用方必须得等被调用方执行完并返回结果才继续自己的任务（如前台客服热线，必须上一通电话打完才能接下一通电话）；而异步模式下调用方发起请求后立即返回无需等待，先干自己的事儿，监听到回调后再针对性处理（如线上客服，可以同时与多位用户沟通）。在LNMP架构中，Nginx处理多个动态请求的模式是异步的（Nginx <-> PHP），而浏览器接收HTML页面是同步的（browser <-> Nginx）

**进程和线程**：进程是正在运行的程序实例，是资源分配的最小单位，拥有独立的内存和系统资源供调用。线程是进程的下一级概念，属于某进程下执行流，是CPU调度的最小单位。在LNMP架构中，PHP处理来自Nginx的多个动态请求时，会由PHP-FPM创建多个子进程来处理请求

PS：可以看到，同步和异步属于任务调度的不同方式，而进程和线程是任务处理具体手段，它们的特点可用下表总结
![](../我的图库/网站搭建/线程进程和同步异步.png)

**HTML、CSS和JS**：HTML属于超文本标记语言，作用即在“文本”内标记出标题、段落、图片等内容，以便于浏览器解析；CSS是用于修饰HTML的描述语言，两者都属于被浏览器解析渲染的对象，HTML构建出页面的骨架，而CSS可对页面进一步修饰美化。JS(Javascript)是真正运行于浏览器中的编程语言，拥有查询计算，发起请求的能力，JS的作用是让页面“活”起来，使得人机交互更灵活高效

**服务器性能指标**：评价一个WEB服务器可从业务指标和硬件指标两方面着手，业务指标如 并发连接数、文件吞吐量、响应时间等；硬件指标如CPU占用、内存占用、磁盘I/O速度等。此外在压力测试下考验服务器的稳定性也十分重要

### LNMP部署方法

**前提条件**：有一个自己的Linux服务器，操作系统为centos或ubuntu（此处用的是ubuntu 22.04），权限一般为root

**【1】安装Nginx**
```shell
apt update  # apt是ubuntu中的包管理器，这句命令用于更新linux本地的软件下载列表
sudo apt update  # 如果当前用户不是root，那么可以加上 sudo 临时获得root权限

apt install nginx  # 安装nginx反向代理服务器

# apt remove nginx  # 卸载nginx软件，保留配置信息

nginx --version  # 查看nginx版本信息

ps -aux | grep nginx  # 查看nginx相关进程信息

which nginx  # 查看nginx可执行文件地址

# /usr/sbin/nginx  # 通过可执行文件启动nginx服务
systemctl start nginx  # 启动nginx服务
systemctl stop nginx  # 暂停nginx服务
systemctl restart nginx  # 重启动nginx服务
systemctl enable nginx  # 设nginx为开机自启动
systemctl status nginx  # 查看nginx服务状态

采用http://主机IP地址的方式访问nginx服务，如果看到Welcome to nginx!页面就说明成功了
```


**【2】安装Mysql**
```shell
apt install mysql-server  # 安装mysql数据库 服务器端

mysql --version  # 查看mysql版本信息

# 进入mysql服务器并修改root用户登录密码，密码为123456仅作为示例
mysql
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password by '123456';
FLUSH PRIVILEGES;
exit

# 后续登录需输入密码
mysql -p
ENTER:123456

systemctl status mysql  # 查看msql服务状态
```

**【3】安装php**
```shell
apt install php-fpm  # 安装php后端服务器

php --version  # 查看php服务器版本信息x.y.z，如8.1.2

apt install php8.1-mysql  # 安装php-mysql扩展

systemctl status phpx.y-fpm  # 查看php后端服务状态

php -m | grep mysql  # 查看交互模块是否显示
```


**【4】修改nginx和php配置信息**
```shell
vim /etc/nginx/sites-available/default  # 修改nginx中默认网站default的配置信息
{
修改一：新增index.php，进而nginx能读取index.php文件
	root /var/www/html;

	# Add index.php to the list if you are using PHP
	index index.php index.html index.htm index.nginx-debian.html;

修改二：取消注释，修改php版本为当前版本（如php8.1）
	location ~ \.php$ {
			include snippets/fastcgi-php.conf;
	#
	#       # With php-fpm (or other unix sockets):
			fastcgi_pass unix:/run/php/php8.1-fpm.sock;
	#       # With php-cgi (or other tcp sockets):
	#       fastcgi_pass 127.0.0.1:9000;
	}
}

cat /etc/php/8.1/fpm/pool.d/www.conf  # 查看php-fpm的配置信息是否ok
{
	listen = /run/php/php8.1-fpm.sock  # 版本为php8.1一致则ok
	
	# 确保下面这些用户名和组名均为www.data则ok，即php-fpm的pool用户与nginx的worker process用户进程名一致
	user = www-data
	group = www-data
	
	listen.owner = www-data
	listen.group = www-data
}

# 最后查看nginx和php-fpm联动是否ok
echo "<?php phpinfo(); ?>" >>/var/www/html/index.php  # 在网站文件目录下新建.php文件
采用http://主机IP地址 访问网站首页，若正常显示则说明成功
```

访问x.php文件显示错误，常见问题及解决思路：
（1）访问失败，提示无网络：可能是Nginx服务器未正常启动
（2）文件不存在：x.php文件被删除  或  x.php文件不在/var/www/html/下 
（3）错误页面：nginx和php配置文件中用户名不统一（一般都是www.data）
	nginx配置文件中fastcgi_pass和php配置文件中listen要一致
	php-fpm的pool用户与nginx的worker process用户进程名要一致，同时x.php权限足够


**【5】安装并配置Wordpress**
现在LNMP框架已经搭建完了，接下来的内容就是将个人网站部（比如个人博客）部署到这个框架上，结合我们前面的知识，试想一下需要干那些工作：
（1）下载博客网站的文件，且其中必须有一个网站主页文件，如index.php, index.html
（2）将博客网站里的的文件移动到/var/www/html/下，或者自己创建一个目录var/www/blog保存博客文件
（3）Mysql创建一个博客网站专用的database数据库（如blog），同时最好新建一个专门的用户来访问这个数据库（用root访问权限太高）
（4）修改各种配置：nginx最好不要用默认的default，新建一个blog用于存放配置信息，修改里面的/var/www/html/ -> var/www/blog；然后是blog文件下配置php访问Mysql数据库的各种信息，包括登陆用户，密码等

```shell
Step1: mysql新建数据库，新建用户并赋权
CREATE DATABASE wordpress;  # 新建数据库wordpress

CREATE USER 'wordpress_user'@'localhost' IDENTIFIED BY '123456';  # 新建用户wordpress_user

GRANT ALL PRIVILEGES ON wordpress.* TO 'wordpress_user'@'localhost';  # 赋予wordpress_user用户在wordpress数据库的全部权限

FLUSH PRIVILEGES;  # 刷新数据库

Step2: 下载wordpress博客网站文件，解压到/var/www目录下
cd /tmp  # 进入到临时目录下
wget https://wordpress.org/latest.tar.gz  # 下载wordpress压缩包
tar -zxvf latest.tar.gz  # 解压压缩包得到wordpress文件夹
# cd wordpress  # 查看wordpress目录下文件
# ls
mv wordpress /var/www/wordpress  # 把wordpress文件夹中内容移到/var/www/wordpress下
chown www-data:www-data /var/www/wordpress  # 设置文件夹所有者和组为www-data
chown 755 /var/www/wordpress  # 设置文件夹的访问权限为全部权限

Step3-1: 修改nginx配置信息
cd /etc/nginx/sites-available
cp default wordpress.conf  # 把default的配置信息拷贝到wordpress.conf文件中
vim wordpress.conf  # 修改网站主页文件的访问路径
{
	root /var/www/wordpress;
}
ln -s /etc/nginx/sites-available/wordpress.conf /etc/nginx/sites-enabled/  # 链接到/etc/nginx/sites-enabled/下

rm /etc/nginx/sites-enabled/default  # 删除原配置信息的链接

Step3-2: 修改wordpress配置信息
cd /var/www/wordpress  
cp wp-config-sample.php wp-config.php  # 复制并创建配置文件wp-config.php
vim wp-config.php  # 修改wordpress连接数据库的配置信息
{
	define('DB_NAME', 'wordpress');
	define('DB_USER', 'wordpress_user');
	define('DB_PASSWORD', '123456');
	define('DB_HOST', 'localhost');
	define('DB_CHARSET', 'utf8mb4');
	define('DB_COLLATE', 'utf8mb4_unicode_ci');
}
```


**【6】用户注册并登陆博客**
现在用http://主机IP地址访问就可以看到wordpress博客页面了，需要完成注册登陆过程，然后就可以进入博客了

**登陆界面**
![](../我的图库/网站搭建/登陆界面.png)

**博客后台**
![](../我的图库/网站搭建/博客后台.png)

**博客前台**
![](../我的图库/网站搭建/博客前台.png)

需知当前网站只是挂在自己的服务器下，其他用户还没法通过网络访问这个网站，因此后续还需要购买一个域名（如http://www.xgq_blog.com），并配置域名解析，最后网站还需要做备案审查。