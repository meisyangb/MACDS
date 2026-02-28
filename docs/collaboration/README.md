# 协作工作流机制

---
title: 协作工作流机制
author: ARCH-Agent
version: 1.0.0
last_updated: 2026-02-28
status: 正式发布
---

## 协作原则

1. **角色分工**：每个任务由对应角色的 Agent 负责
2. **任务驱动**：通过任务清单驱动开发进度
3. **对话协作**：通过协作对话文件进行跨角色沟通
4. **文档留痕**：所有决策和产出记录在文档中

## 协作流程

```
任务清单(TodoWrite) → 角色领取任务 → 执行任务 → 更新状态 → 产出文档 → 下一角色
```

## 文件结构

```
docs/
├── collaboration/           # 协作目录
│   ├── task-board.md       # 任务看板
│   ├── conversations/      # 协作对话
│   │   ├── 001-requirements.md
│   │   ├── 002-architecture.md
│   │   └── ...
│   └── decisions/          # 决策记录
│       └── ADR-xxx.md
├── requirements/           # PRD文档
├── architecture/           # 架构文档
└── ...
```

## 角色切换规则

当完成一个角色任务后，在对话文件中明确标注：
- ✅ 已完成
- 📤 交接给：[下一个角色]
- 📋 产出文件：[文件路径]
