# 中文显示修复说明

## 问题

Windows控制台中显示中文乱码。

## 原因

Windows默认使用GBK编码，而Python输出使用UTF-8编码。

## 解决方案

### 1. 批处理文件修复

在 `start_single.bat` 开头添加：
```batch
chcp 65001 >nul
```

设置控制台代码页为UTF-8（65001）。

### 2. Python脚本修复

在 `start_all_single.py` 中：

#### a. 设置控制台编码
```python
if os.name == 'nt':
    os.system('chcp 65001 >nul')
```

#### b. 设置Python输出编码
```python
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
```

#### c. 设置子进程环境变量
```python
env = os.environ.copy()
env['PYTHONIOENCODING'] = 'utf-8'
```

#### d. 多编码尝试解码
```python
for encoding in ['utf-8', 'gbk', 'gb2312', 'cp936']:
    try:
        text = line.decode(encoding).strip()
        break
    except:
        continue
```

## 验证

运行 `start_single.bat`，中文应该正常显示。

## 已修复的文件

1. ✅ start_single.bat
2. ✅ start_all_single.py
