# 单窗口启动模式

## 问题

原来的启动方式会打开多个窗口，且窗口标题无法区分服务。

## 解决方案

### 新增文件

1. **start_all_single.py** - 单窗口启动脚本
2. **start_single.bat** - 单窗口启动批处理

### 特点

- ✅ 所有服务在同一个窗口中启动
- ✅ 日志统一输出，带服务标识
- ✅ 窗口标题：Device Monitor V3 - All Services
- ✅ 日志格式：[时间] [服务名] [级别] 消息

## 使用方法

### 单窗口模式（推荐）

```bash
start_single.bat
```

日志示例：
```
[17:30:15] [Backend        ] [INFO ] Starting FastAPI service...
[17:30:15] [Backend        ] [INFO ] Started (PID: 12345)
[17:30:17] [Worker         ] [INFO ] Starting Celery Worker...
[17:30:17] [Worker         ] [INFO ] Started (PID: 12346)
```

### 多窗口模式

```bash
start_all.bat
```

每个服务独立窗口。

## 对比

| 特性 | 单窗口模式 | 多窗口模式 |
|------|-----------|-----------|
| 窗口数量 | 1个 | 2-4个 |
| 日志查看 | 统一输出 | 分散在各窗口 |
| 服务标识 | 清晰标注 | 窗口标题相同 |
| 停止服务 | Ctrl+C一次 | 关闭多个窗口 |
| 推荐场景 | 开发调试 | 生产部署 |

## 推荐

开发环境使用：**start_single.bat**
