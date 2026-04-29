# 实施执行检查清单

## 📋 执行步骤

### ✅ 步骤1：数据库迁移（必须先执行）

#### 方式A：使用psql命令行
```bash
# 连接到数据库并执行迁移脚本
psql -U your_username -d your_database -f database/migrations/add_card_display_fields.sql
```

#### 方式B：使用数据库客户端（推荐）
1. 打开您的数据库客户端（如DBeaver、pgAdmin、Navicat等）
2. 连接到数据库
3. 打开文件：`database/migrations/add_card_display_fields.sql`
4. 执行整个脚本
5. 查看执行结果，应该看到：
   - 添加了2个新列
   - 更新了4条记录（焊机类型的字段）
   - 查询结果显示焊机类型有4个卡片显示字段

#### 验证数据库迁移是否成功
执行以下SQL查询：
```sql
-- 检查新字段是否存在
SELECT column_name, data_type, column_default 
FROM information_schema.columns 
WHERE table_name = 't_device_field' 
  AND column_name IN ('is_card_visible', 'card_display_order');

-- 应该返回2行结果：
-- is_card_visible | boolean | false
-- card_display_order | integer | 0
```

---

### ✅ 步骤2：重启后端服务（必须）

#### 方式A：如果使用systemd
```bash
sudo systemctl restart your-backend-service
sudo systemctl status your-backend-service
```

#### 方式B：如果使用Docker
```bash
docker-compose restart backend
docker-compose logs -f backend
```

#### 方式C：如果直接运行Python
```bash
# 停止当前运行的后端（Ctrl+C）
# 然后重新启动
python main.py
# 或
uvicorn main:app --reload
```

#### 验证后端是否启动成功
```bash
# 检查后端健康状态
curl http://localhost:8000/health
# 或
curl http://localhost:8000/api/v2/health
```

---

### ✅ 步骤3：清除缓存

#### 3.1 清除后端API缓存
```bash
curl -X POST http://localhost:8000/api/v2/device/config/device-fields/cache/clear
```

#### 3.2 清除浏览器缓存
1. 打开浏览器
2. 按 `Ctrl+Shift+R`（Windows）或 `Cmd+Shift+R`（Mac）硬刷新
3. 或者按 `F12` 打开开发者工具 → Network标签 → 勾选"Disable cache"

---

### ✅ 步骤4：验证功能

#### 4.1 验证字段配置保存功能
1. 打开浏览器，访问系统
2. 进入"设备管理 → 设备分类管理"
3. 点击"焊机"卡片的"编辑"按钮
4. 切换到"显示设置"TAB
5. 勾选/取消勾选监测指标
6. 点击"保存"按钮
7. **预期结果**：保存成功，不再报500错误

#### 4.2 验证卡片显示功能
1. 进入"设备监测 → 设备实时监测"
2. 查看焊机设备卡片
3. **预期结果**：
   - 只显示4个勾选的指标
   - 按照`card_display_order`顺序显示
   - Console日志显示：
     ```
     [DeviceFieldStore] 设备类型 welding: 总字段 6 个, 监测字段 6 个, 卡片显示字段 4 个
     ```

#### 4.3 验证数据库数据
```sql
-- 查看焊机类型的字段配置
SELECT 
    field_code, 
    field_name, 
    is_monitoring_key, 
    is_card_visible, 
    card_display_order 
FROM t_device_field 
WHERE device_type_code = 'welding' 
ORDER BY card_display_order;

-- 预期结果：
-- preset_current  | 预设电流 | true | true  | 1
-- preset_voltage  | 预设电压 | true | true  | 2
-- weld_current    | 焊接电流 | true | true  | 3
-- weld_voltage    | 焊接电压 | true | true  | 4
-- status          | 状态     | true | false | 0
-- ts              | 时间戳   | true | false | 0
```

---

## 🔍 故障排查

### 问题1：数据库迁移失败

**错误信息**：`column "is_card_visible" already exists`

**解决方案**：字段已经存在，跳过添加字段的步骤，只执行UPDATE语句

**SQL**：
```sql
-- 只执行更新部分
UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 1 
WHERE device_type_code = 'welding' AND field_code = 'preset_current';
-- ... 其他UPDATE语句
```

---

### 问题2：后端启动失败

**错误信息**：`AttributeError: 'DeviceField' object has no attribute 'is_card_visible'`

**解决方案**：
1. 确认数据库迁移已执行
2. 确认模型文件已更新（`app/models/device.py`）
3. 重启后端服务

---

### 问题3：前端仍然报错

**错误信息**：`500 Internal Server Error`

**排查步骤**：
1. 查看后端日志，找到具体错误信息
2. 确认后端服务已重启
3. 确认API代码已更新（`app/api/v2/device_field_config.py`）
4. 清除后端缓存

---

### 问题4：卡片显示不正确

**现象**：仍然显示错误的指标

**排查步骤**：
1. 查看浏览器Console日志
2. 检查数据库中的`is_card_visible`和`card_display_order`值
3. 清除浏览器缓存
4. 清除后端API缓存

---

## 📝 执行记录

请在执行每个步骤后打勾：

- [ ] 步骤1：数据库迁移已执行
- [ ] 步骤2：后端服务已重启
- [ ] 步骤3：缓存已清除
- [ ] 步骤4.1：字段配置保存功能验证通过
- [ ] 步骤4.2：卡片显示功能验证通过
- [ ] 步骤4.3：数据库数据验证通过

---

## 🎯 成功标志

当以下所有条件都满足时，说明实施成功：

✅ 数据库中有`is_card_visible`和`card_display_order`字段
✅ 后端服务正常启动，无错误日志
✅ 保存字段配置不再报500错误
✅ 设备卡片只显示勾选的指标
✅ Console日志显示正确的字段数量
✅ 数据库中的数据与界面显示一致

---

## 📞 需要帮助？

如果遇到问题，请提供以下信息：
1. 执行到哪一步
2. 具体的错误信息
3. 后端日志（如果有）
4. 浏览器Console日志（如果有）
5. 数据库查询结果（如果相关）

---

## 下一步

执行完所有步骤后，您可以：
1. 为其他设备类型配置卡片显示字段
2. 优化"显示设置"界面，添加拖拽排序功能
3. 测试不同的显示组合

祝实施顺利！🎉

