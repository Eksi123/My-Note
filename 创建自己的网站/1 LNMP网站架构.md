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
        root           /usr/share/nginx/html;  # 改动1
        fastcgi_pass   unix:/run/php-fpm/www.sock; # 改动2
        fastcgi_index  index.php;
        fastcgi_param  SCRIPT_FILENAME  $document_root$fastcgi_script_name; #改动3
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

【2】安装并部署Mysql
mysql和mariadb基本一致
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

【3】安装Php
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

step5:启动php服务
systemctl start php-fpm
systemctl enable php-fpm

step6:验证php与nginx联动是否正常
echo "<?php phpinfo(); ?>" >> /usr/share/nginx/html/index.php
采用http://IP地址/index.php的方式访问，如果出现php version就说明正常
```


```


【5】安装WordPress



```python
vim /usr/share/nginx/html/test_php.php
``````python
<?php
phpinfo();
?>
```