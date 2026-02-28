# MACDS - Multi-Agent Collaborative Development System

多智能体协同开发系统 - 基于 Trae IDE 的多智能体协作开发框架。

## 概述

MACDS 是一个创新的多智能体协作系统，**完全基于 Trae IDE 运行**。通过读取不同的角色配置文件，Trae 可以"扮演"不同的专业角色，实现像软件团队一样的协作开发。

## 架构

```
MACDS (Trae Native)
├── agents/                    # 智能体角色定义
│   ├── pa-agent.yaml         # 产品需求分析师
│   ├── arch-agent.yaml       # 系统架构师
│   ├── fe-agent.yaml         # 前端开发工程师
│   ├── be-agent.yaml         # 后端开发工程师
│   ├── db-agent.yaml         # 数据库专家
│   ├── qa-agent.yaml         # 测试工程师
│   ├── devops-agent.yaml     # DevOps工程师
│   └── cr-agent.yaml         # 代码审查员
├── config/                    # 配置文件
├── docs/                      # 文档
│   ├── collaboration/        # 协作记录
│   ├── requirements/         # PRD 文档
│   ├── architecture/         # 架构文档
│   └── testing/              # 测试文档
└── README.md
```

## 快速开始

### 方式一：让 Trae 扮演特定角色

1. 在 Trae 中打开 `agents/xxx-agent.yaml` 文件
2. Trae 自动读取角色定义
3. 你可以提问相关问题
4. Trae 会以该角色的身份回答

### 方式二：通过对话文件协作

1. 创建 `docs/collaboration/conversations/xxx.md`
2. 写入需求和任务
3. Trae 识别需要的智能体
4. 智能体完成后自动交接

## 工作流程

```
用户需求
    ↓
PA-Agent (需求分析) → ARCH-Agent (架构设计)
    ↓
DB-Agent (数据库设计)
    ↓
FE-Agent + BE-Agent (并行开发)
    ↓
CR-Agent (代码审查)
    ↓
QA-Agent (测试)
    ↓
DEVOPS-Agent (部署)
```

## 文档

- [PRD文档](docs/requirements/prd-macds.md)
- [架构设计](docs/architecture/system-architecture.md)
- [协作指南](docs/collaboration/README.md)
- [测试计划](docs/testing/test-plan.md)

## 特点

- **无需外部 API** - 直接使用 Trae 的 AI 能力
- **文件驱动** - 所有通信通过文件系统
- **可追溯** - 完整的对话和任务历史
- **灵活扩展** - 添加新角色只需创建 yaml 文件

## 许可证

MIT License
