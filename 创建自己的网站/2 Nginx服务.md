


```bash
tail -f /var/log/nginx/error.log: 查看错误日志
```

nginx的配置文件为
/etc/nginx/nginx.conf
/etc/nginx/conf.d/default.conf

php的配置文件为
/etc/php-fpm.d/www.conf

`127.0.0.1` 是一个特殊的 IP 地址，称为“回环地址”或“localhost”。


nginx配置文件
server {
    listen 80;
    server_name localhost;
    location / {
        root /usr/share/nginx/html;
        index index.html index.html;
    }
    error_page 500 502 503 504 /50x.html;
    location = /50x.html {
        root /usr/share/nginx/html;
    }
    location ~ \.php$ {
        root /usr/share/nginx/html;
        fastcgi_pass unix:/run/php-fpm/www.sock ;
        fastcgi_index index.php;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
        include fastcgi_params;
    }
}


php配置文件

nginx+php联动出问题，可能的几个原因
（1）fastcgi_pass制定了php的访问方式，需对齐
（2）nginx和php的user需对齐
（3）nginx访问权限问题
（4）/run/php-fpm/www.sock文件不存在
（5）文件权限总是会被复原
