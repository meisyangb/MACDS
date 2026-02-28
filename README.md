# MACDS - Multi-Agent Collaborative Development System

多智能体协同开发系统 - 让多个 AI 智能体像软件团队一样协作开发软件项目。

## 快速开始

### 安装

```bash
pip install macds
```

### 使用

```bash
# 查看版本
macds version

# 初始化项目
macds init my-project

# 查看可用智能体
macds agents

# 运行项目
macds run "开发一个用户认证系统"

# 查看状态
macds status
```

## 架构

```
MACDS
├── 智能体层 (8个核心角色)
│   ├── PA-Agent (产品需求分析师)
│   ├── ARCH-Agent (系统架构师)
│   ├── FE-Agent (前端开发工程师)
│   ├── BE-Agent (后端开发工程师)
│   ├── DB-Agent (数据库专家)
│   ├── QA-Agent (测试工程师)
│   ├── DEVOPS-Agent (DevOps工程师)
│   └── CR-Agent (代码审查员)
├── 编排层 (Orchestrator)
├── 通信层 (CommunicationHub)
└── 基础设施层 (LLM/Redis/SQLite)
```

## 文档

- [PRD文档](docs/requirements/prd-macds.md)
- [架构设计](docs/architecture/system-architecture.md)
- [数据库设计](docs/database/database-design.md)
- [Git提交规范](docs/standards/git-commit-guidelines.md)

## 许可证

MIT License
