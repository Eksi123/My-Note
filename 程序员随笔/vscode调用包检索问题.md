---
date: 2026-03-05
---
```
my_project/                 ← 项目根目录（不在 sys.path 里！）
├── utils/
│   └── helper.py         # 想调这个
├── services/
│   └── api.py            # 在这里写 `from utils.helper import foo`
└── main.py               # 在这里运行一切正常
```
在使用api.py调用helper.py 的方法时，往往会报错No Module error，是因为python调包只会从这几个路径下搜索：（1）标准库路径 （2）python已安装的 site-packages  （3）当前文件所在目录及当前文件的子目录，如services/，所以我们没法从my_project项目根目录为起点去搜索自研的包

#### 方法一：.env工作环境声明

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

#### 方法二：__ init__文件声明

另一种办法是在每个含py文件的子目录下创建一个__init__.py文件，从而告诉python解释器该目录可以被作为package正常导入，这对于兼容某些旧版python解释器非常有用！具体如下
```
my_project/                 
├── utils/
│   └── __init__.py
│   └── helper.py        
├── services/
│   └── __ init__.py
│   └── api.py            
└── main.py              
```


如果还是存在导入问题，则可以在__init__.py文件中主动声明项目根目录为python解释器的搜索路径：
```
import os 
import sys

root_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if root_path not in sys.path:
	sys.path.insert(0, root_path)
```