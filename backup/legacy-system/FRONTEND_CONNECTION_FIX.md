# 前端连接错误修复

## 问题

前端报错：
```
ERROR [vite] http proxy error: /api/v2/auth/user
Error: connect ECONNREFUSED 127.0.0.1:8001
```

## 原因

后端服务（端口8001）没有启动。

## 诊断

运行诊断脚本：
```bash
python check_status.py
```

结果：
```
Port 8001 (Backend): NOT LISTENING  ← 后端未启动
Port 6379 (Redis):   OK
```

## 解决方案

### 方案1：单独启动后端（推荐）

```bash
start_backend_only.bat
```

或手动：
```bash
cd D:\Cursor\Project\DeviceMonitorV3-HLZG
.venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### 方案2：使用多窗口模式

如果单窗口模式有问题，使用多窗口模式：
```bash
start_all.bat
```

## 验证

1. 运行后端启动脚本
2. 等待看到：
   ```
   INFO:     Uvicorn running on http://0.0.0.0:8001
   INFO:     Application startup complete.
   ```
3. 访问：http://localhost:8001/docs
4. 前端应该能正常连接

## 新增文件

- `start_backend_only.bat` - 单独启动后端
- `check_status.py` - 服务状态检查

## 建议

开发时分别启动：
1. 后端：`start_backend_only.bat`
2. Worker：`start_worker.bat`
3. 前端：`npm run dev`

这样更容易调试和查看日志。
