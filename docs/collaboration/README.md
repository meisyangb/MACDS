# MACDS 工作流指南

---
version: "1.0.0"
last_updated: 2026-02-28
---

## 🚀 快速开始

### 方式一：通过对话文件触发

1. 在 `docs/collaboration/conversations/` 创建新对话文件
2. Trae 会根据对话内容自动识别需要的智能体
3. 智能体完成任务后自动交接给下一个

### 方式二：通过任务文件触发

1. 在 `docs/collaboration/tasks/` 创建任务文件
2. 系统自动分配给合适的智能体
3. 完成后更新任务状态

---

## 📋 工作流程

```
用户需求 → PA-Agent → ARCH-Agent → DB-Agent
                                    ↓
                              FE-Agent + BE-Agent (并行)
                                    ↓
                              CR-Agent (审查)
                                    ↓
                              QA-Agent (测试)
                                    ↓
                              DEVOPS-Agent (部署)
```

---

## 🎭 智能体角色

| 角色 | 配置文件 | 职责 |
|------|----------|------|
| 产品需求分析师 | [pa-agent.yaml](../../agents/pa-agent.yaml) | 需求分析、PRD编写 |
| 系统架构师 | [arch-agent.yaml](../../agents/arch-agent.yaml) | 架构设计、技术选型 |
| 前端工程师 | [fe-agent.yaml](../../agents/fe-agent.yaml) | 前端开发 |
| 后端工程师 | [be-agent.yaml](../../agents/be-agent.yaml) | 后端开发 |
| 数据库专家 | [db-agent.yaml](../../agents/db-agent.yaml) | 数据库设计 |
| 测试工程师 | [qa-agent.yaml](../../agents/qa-agent.yaml) | 测试策略、用例设计 |
| DevOps工程师 | [devops-agent.yaml](../../agents/devops-agent.yaml) | CI/CD、部署 |
| 代码审查员 | [cr-agent.yaml](../../agents/cr-agent.yaml) | 代码审查 |

---

## 📝 如何让 Trae 扮演特定角色

### 方法：打开对应的配置文件

当你在 Trae 中打开 `agents/xxx-agent.yaml` 文件时，Trae 会读取该文件中的 `prompt_template`，从而"扮演"该角色。

**示例：让 Trae 扮演测试工程师**

1. 打开 `agents/qa-agent.yaml`
2. Trae 自动读取角色定义
3. 你可以提问测试相关问题
4. Trae 会以 QA-Agent 的身份回答

---

## 🔄 任务交接机制

任务交接通过文件系统实现：

1. 当前智能体完成任务后，更新任务状态文件
2. 在对话文件中添加交接记录
3. 下一个智能体读取对话历史和任务状态
4. 继续执行任务

---

## 📂 目录结构

```
docs/
├── collaboration/
│   ├── conversations/    # 对话记录
│   ├── tasks/           # 任务文件
│   ├── outputs/         # 产出物记录
│   └── logs/            # 执行日志
├── requirements/        # PRD 文档
├── architecture/        # 架构文档
├── database/           # 数据库设计
├── testing/            # 测试文档
└── api/                # API 文档

agents/                  # 智能体配置
├── pa-agent.yaml
├── arch-agent.yaml
├── fe-agent.yaml
├── be-agent.yaml
├── db-agent.yaml
├── qa-agent.yaml
├── devops-agent.yaml
└── cr-agent.yaml
```

---

## 💡 使用示例

### 示例 1：启动新项目

1. 创建 `docs/collaboration/conversations/003-new-project.md`
2. 写入需求：

```markdown
# 协作对话 #003 - 新项目

---
conversation_id: "003"
title: 开发博客系统
created: 2026-02-28
status: 进行中
participants: [用户, PA-Agent]
---

## 用户需求

开发一个技术博客系统，支持：
- 文章发布和编辑
- Markdown 支持
- 评论功能
- 用户认证
```

3. Trae 会自动识别需要 PA-Agent 进行需求分析

### 示例 2：继续开发

1. 打开对应的对话文件
2. 查看当前任务状态
3. 继续对话或创建新任务

---

## ⚙️ 配置说明

详见 [trae-integration.yaml](../../config/trae-integration.yaml)
