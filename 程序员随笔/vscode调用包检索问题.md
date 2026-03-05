---
date: 2026-03-05
---
my_project/                 ← 项目根目录（不在 sys.path 里！）
├── utils/
│   └── helper.py         # 想调这个
├── services/
│   └── api.py            # 在这里写 `from utils.helper import foo`
└── main.py               # 在这里运行一切正常

在使用api.py调用helper.py 的方法时，往往会报错No Module error，是因为vscode调包只会从这几个路径下搜索：（1）标准库路径 （2）python已安装的 site-packages  （3）当前文件所在目录及当前文件的子目录，如services/，所以我们没法从my_project项目根目录为起点去搜索自研的包

怎么修复呢，最简单的方式就是在项目根目录声明一下，创建一个.env工作环境声明文件
```bash
PYTHONPATH=${workspaceFolder}
```

然后在setting.json中设置一下，保证python解释器能读取到.env文件
```bash
{
    "python.envFile": "${workspaceFolder}/.env",
    "terminal.integrated.env.linux": {
        "PYTHONPATH": "${workspaceFolder}:${env:PYTHONPATH}"
    },
    "terminal.integrated.env.windows": {
        "PYTHONPATH": "${workspaceFolder};${env:PYTHONPATH}"
    }
}
```