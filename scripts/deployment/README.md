# Deployment 部署工具

本目录用于维护项目的离线打包、离线验收和版本管理脚本。

## 核心脚本

| 文件 | 作用 | 说明 |
|------|------|------|
| `离线打包.bat` | 生成离线部署包 | 自动递增版本号、生成本地 Git tag、输出离线发布目录 |
| `离线验收.bat` | 验收离线部署包 | 检查关键文件、目录和哈希是否完整 |
| `管理打包版本.bat` | 管理历史离线包 | 支持查看、删除、清理、压缩 |
| `release_automation.py` | 自动化发布辅助 | 适合进一步扩展发布流水线 |
| `setup_git_hooks.py` | 安装 Git Hooks | 约束提交流程 |

## 当前版本规则

`离线打包.bat` 已改为自动版本模式：

- 默认起始版本是 `v0.01`
- 每次打包自动在最新 tag 基础上递增 `0.01`
- 例如：`v0.01 -> v0.02 -> v0.03`
- 打包时会自动创建本地 Git tag
- 打包前会检查 Git 工作区是否干净
- 如果存在未提交修改，脚本会中止，避免错误打 tag

说明：

- 当前只自动创建本地 tag，不自动推送远程
- 如需推送远程，请手动执行 `git push origin --tags`

## 快速开始

### 1. 生成离线部署包

```cmd
scripts\deployment\离线打包.bat
```

输出目录格式：

```text
releases\offline_deploy_{版本号}_{时间戳}\
```

示例：

```text
releases\offline_deploy_0.01_20260412_141500\
releases\offline_deploy_0.02_20260412_153000\
```

### 2. 验收离线部署包

默认验收最新离线包：

```cmd
scripts\deployment\离线验收.bat
```

验收指定离线包：

```cmd
scripts\deployment\离线验收.bat offline_deploy_0.02_20260412_153000
```

验收内容包括：

- `VERSION_INFO.txt`
- `PACKAGE_MANIFEST.txt`
- `CHECKSUMS.txt`
- `完整部署.bat`
- `启动前端.bat`
- `启动后端.bat`
- `.env.example`
- `requirements.txt`
- `offline_packages/`
- `web/dist/index.html`
- 前端依赖压缩包哈希一致性

### 3. 管理历史版本

```cmd
scripts\deployment\管理打包版本.bat
```

支持：

- 查看已有离线包
- 查看离线包详情
- 删除指定版本
- 清理旧版本
- 压缩归档
- 统计空间占用

## 当前离线发布流程

推荐流程如下：

1. 提交代码，确保 `git status` 干净
2. 执行 `scripts\deployment\离线打包.bat`
3. 执行 `scripts\deployment\离线验收.bat`
4. 将生成的 `releases\offline_deploy_xxx\` 目录整体复制到目标服务器
5. 在目标服务器运行 `完整部署.bat`
6. 按需运行 `启动后端.bat` 和 `启动前端.bat`

## 离线包主要内容

离线包目录中通常包含：

- `app/` 后端代码
- `web/` 前端代码和构建产物
- `packages/` 共享代码
- `migrations/` 数据迁移文件
- `offline_packages/` Python 离线依赖
- `web_node_modules.tar.gz` 或 `web_node_modules.zip`
- `完整部署.bat`
- `启动后端.bat`
- `启动前端.bat`
- `VERSION_INFO.txt`
- `PACKAGE_MANIFEST.txt`
- `CHECKSUMS.txt`

## 打包前提

执行 `离线打包.bat` 前，建议确认：

- 已安装 Python 虚拟环境 `.venv`
- 已安装 Node.js 18+
- 当前目录是 Git 仓库
- 当前工作区没有未提交修改

脚本会自动检查其中大部分条件，并在不满足时直接终止。

## 常见命令

查看 tag：

```bash
git tag --sort=-v:refname
```

推送 tag：

```bash
git push origin --tags
```

查看工作区状态：

```bash
git status --short
```

## 相关文档

- [快速开始](d:/Cursor/Project/DeviceMonitorV3-HLZG/scripts/deployment/快速开始.md)
- [使用指南](d:/Cursor/Project/DeviceMonitorV3-HLZG/scripts/deployment/使用指南.md)
- [故障排除](d:/Cursor/Project/DeviceMonitorV3-HLZG/scripts/deployment/故障排除.md)
- [项目根 README](d:/Cursor/Project/DeviceMonitorV3-HLZG/README.md)

## 备注

当前方案重点是“离线可用、可校验、可复制”，不是轻量化发布。

在服务器无法连接外网的前提下，保留以下内容是必要的：

- Python 离线依赖包
- 前端离线依赖包
- 本地部署脚本
- 校验清单

后续如果要继续优化，建议优先做“模拟部署验收”，在打包机上自动验证离线包是否真的能完成安装步骤。
