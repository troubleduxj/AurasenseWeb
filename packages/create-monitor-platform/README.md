# create-monitor-platform

> AurasenseWeb 框架官方脚手架 CLI。

## 安装

```bash
npm install -g create-monitor-platform
```

## 使用

### 创建新项目

```bash
create-monitor-platform my-project
# 或
npx create-monitor-platform my-project
```

CLI 会引导你选择：
- 后端技术栈（FastAPI / 其他）
- 前端技术栈（Vue 3 + Vite）
- 是否包含示例插件

### 创建插件

```bash
cd existing-project
create-monitor-platform plugin:create my-plugin
```

这会在当前项目生成：
- `backend/app/plugins/my_plugin/` — 后端插件骨架
- `frontend/src/features/my-plugin/` — 前端插件骨架

## 模板结构

```
templates/
├── backend/          # 后端模板（FastAPI + SQLAlchemy）
├── frontend/         # 前端模板（Vue 3 + Vite）
├── sample-plugin/    # 示例插件
└── shared/           # 共享配置（docker-compose, .gitignore）
```

## 开发

```bash
cd packages/create-monitor-platform
npm install
npm link
```

## 许可证

MIT
