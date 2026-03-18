# Oh My OpenCode 实际使用演示

## 场景 1: 分析当前项目

```bash
# 分析 DeviceMonitor 项目的架构
oh-my-opencode run "ultrawork: 分析当前 DeviceMonitor 项目的架构，包括：
1. 项目整体结构分析
2. 技术栈识别
3. 模块划分说明
4. 关键组件分析
5. 潜在的改进建议"
```

## 场景 2: 代码审查

```bash
# 审查告警模块的代码
oh-my-opencode run "ulw: 审查 app/api/v2/alarm_records.py 的代码质量，
检查：
1. 代码规范和最佳实践
2. 潜在的错误或漏洞
3. 性能问题
4. 可维护性建议
5. 异常处理是否完善"
```

## 场景 3: 优化性能

```bash
# 优化报警检测性能
oh-my-opencode run "ultrawork: 优化 app/services/alarm_detection.py 的性能，
重点：
1. 分析 N+1 查询问题
2. 建议缓存策略
3. 优化数据库查询
4. 减少不必要的计算
5. 提供优化后的代码示例"
```

## 场景 4: 生成文档

```bash
# 为 API 生成文档
oh-my-opencode run "ulw: 为数据源管理 API (app/api/v2/datasource) 
生成完整的 API 文档，包括：
1. 所有端点列表
2. 请求/响应格式
3. 参数说明
4. 错误码说明
5. 使用示例"
```

## 场景 5: 重构建议

```bash
# 重构异常处理
oh-my-opencode run "ultrawork: 审查并重构 app/core/exceptions.py，
要求：
1. 统一异常处理机制
2. 添加更多特定异常类型
3. 改善错误消息
4. 确保向后兼容
5. 提供重构后的完整代码"
```

## 使用技巧

### 1. 使用 Magic Word (ultrawork/ulw)
在提示词前加上 `ultrawork:` 或 `ulw:` 会：
- 激活并行代理执行
- 启用后台任务
- 进行深度代码探索
- 直到任务完成才停止

### 2. 指定文件或目录
可以直接指定具体的文件或目录：
```bash
oh-my-opencode run "优化 src/components/Button.vue"
oh-my-opencode run "审查 src/utils 目录下的所有文件"
```

### 3. 多任务并行
可以一次提出多个要求：
```bash
oh-my-opencode run "ulw: 
1. 修复 login 页面的 bug
2. 优化 dashboard 的加载速度
3. 添加用户管理的单元测试"
```

### 4. 持续迭代
如果不满意结果，可以继续对话：
```bash
oh-my-opencode run "很好，但是请再优化一下第三部分"
```

## 注意事项

1. **API Keys**: 首次使用需要配置 API keys：
   ```bash
   opencode auth login
   ```

2. **模型选择**: 默认会自动选择最合适的模型，也可以指定：
   ```bash
   oh-my-opencode run --model claude-opus "复杂任务"
   ```

3. **成本考虑**: Opus 和 GPT-4 模型费用较高，简单任务使用 Sonnet 或 GPT-3.5

4. **上下文限制**: 注意代码量不要超过模型的上下文限制

## 推荐工作流程

1. **探索阶段**: 使用 Explore 代理理解代码库
2. **分析阶段**: 使用 Oracle 或 Metis 进行深度分析
3. **实现阶段**: 使用 Sisyphus 或 Hephaestus 生成代码
4. **审查阶段**: 使用 Metis 或 Prometheus 审查代码
5. **测试阶段**: 使用 Momus 生成测试用例
