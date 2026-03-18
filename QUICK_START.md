# 🚀 快速启动指南

## 一、立即执行（3步完成）

### 1️⃣ 修复阈值配置
```bash
cd D:\Cursor\Project\DeviceMonitorV3-HLZG
python scripts\fix_threshold_config.py
```
输入 `yes` 确认

### 2️⃣ 配置合并策略
```bash
python scripts\quick_setup_merge.py
```
选择 `1`（所有规则），输入 `yes` 确认

### 3️⃣ 重启服务
```bash
python run.py
```

## 二、验证（可选）

### 检查服务状态
```bash
# 查看最新日志
Get-Content logs\backend_20260308.log -Tail 20
```

应该看到：
- ✅ "应用启动成功"
- ✅ 没有错误

### 检查配置
```bash
python scripts\check_alarm_config.py
```

应该看到：
- 合并策略: time_window
- 时间窗口: 1800秒

## 三、前端操作

1. 打开报警记录页面
2. 找到触发次数很多的旧报警（ID=10）
3. 点击"解决"按钮
4. 填写："阈值配置错误已修复"

## 四、完成！

现在报警系统已优化：
- ✅ 阈值合理（80°C）
- ✅ 每30分钟一个新报警周期
- ✅ 不会跨天合并
- ✅ 可以看清报警时间分布

---

## 📚 详细文档

- `docs/deployment_checklist.md` - 完整部署清单
- `docs/alarm_issue_solution.md` - 问题分析
- `docs/alarm_merge_config.md` - 配置说明

## ❓ 遇到问题？

查看日志：
```bash
Get-Content logs\backend_error_20260308.log
```

或查看 `docs/deployment_checklist.md` 的"常见问题"部分
