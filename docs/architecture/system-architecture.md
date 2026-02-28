# MACDS 系统架构设计文档

---
title: MACDS 系统架构设计
author: ARCH-Agent
version: 1.0.0
last_updated: 2026-02-28
status: 草稿
summary: 多智能体协同开发系统架构设计文档
---

## 变更历史

| 版本 | 日期 | 作者 | 变更内容 |
|------|------|------|----------|
| 1.0.0 | 2026-02-28 | ARCH-Agent | 初始版本 |

---

## 1. 系统架构总览

### 1.1 架构模式

采用**层次化混合模式**，结合中心化协调和去中心化执行：

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户层 (CLI/Web)                          │
├─────────────────────────────────────────────────────────────────┤
│                      应用层 (Application)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   CLI入口   │  │  任务管理器  │  │  监控面板   │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
├─────────────────────────────────────────────────────────────────┤
│                      协调层 (Orchestration)                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Orchestrator                          │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │   │
│  │  │ 任务调度  │  │ 状态管理  │  │ 冲突解决  │              │   │
│  │  └──────────┘  └──────────┘  └──────────┘              │   │
│  └─────────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                      智能体层 (Agents)                           │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐       │
│  │PA-Agent│ │ARCH-   │ │FE-Agent│ │BE-Agent│ │DB-Agent│       │
│  │        │ │Agent   │ │        │ │        │ │        │       │
│  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘       │
│  ┌────────┐ ┌────────┐ ┌────────┐                              │
│  │QA-Agent│ │DEVOPS- │ │CR-Agent│                              │
│  │        │ │Agent   │ │        │                              │
│  └────────┘ └────────┘ └────────┘                              │
├─────────────────────────────────────────────────────────────────┤
│                      通信层 (Communication)                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              CommunicationHub (消息路由)                 │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │   │
│  │  │ 消息队列  │  │ 事件总线  │  │ 状态同步  │              │   │
│  │  └──────────┘  └──────────┘  └──────────┘              │   │
│  └─────────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                      基础设施层 (Infrastructure)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  LLM API │  │  Redis   │  │  SQLite  │  │ ChromaDB │       │
│  │(OpenAI/  │  │ (消息队列)│  │ (关系库) │  │ (向量库) │       │
│  │Anthropic)│  │          │  │          │  │          │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 核心设计原则

| 原则 | 说明 |
|------|------|
| 单一职责 | 每个智能体专注于自己的专业领域 |
| 依赖倒置 | 高层模块不依赖低层模块，都依赖抽象 |
| 开闭原则 | 对扩展开放，对修改关闭 |
| 接口隔离 | 智能体间通过标准接口通信 |

---

## 2. 模块详细设计

### 2.1 核心模块

#### 2.1.1 macds.core - 核心模块

```
macds/core/
├── __init__.py
├── agent.py          # BaseAgent 基类
├── message.py        # 消息协议
├── communication.py  # 通信中心
├── state.py          # 状态管理
└── exceptions.py     # 异常定义
```

**核心类设计：**

```python
class BaseAgent(ABC):
    """智能体基类"""
    
    @property
    def id(self) -> str: ...
    @property
    def role(self) -> AgentRole: ...
    
    async def receive_message(self, message: Message) -> None: ...
    async def send_message(self, message: Message) -> None: ...
    async def execute_task(self, context: TaskContext) -> TaskResult: ...
    
    @abstractmethod
    async def handle_task_assign(self, message: Message) -> None: ...
```

#### 2.1.2 macds.agents - 智能体实现

```
macds/agents/
├── __init__.py
├── pa_agent.py       # 产品需求分析师
├── arch_agent.py     # 系统架构师
├── fe_agent.py       # 前端开发工程师
├── be_agent.py       # 后端开发工程师
├── db_agent.py       # 数据库专家
├── qa_agent.py       # 测试工程师
├── devops_agent.py   # DevOps工程师
└── cr_agent.py       # 代码审查员
```

#### 2.1.3 macds.orchestration - 编排模块

```
macds/orchestration/
├── __init__.py
├── orchestrator.py   # 主编排器
├── scheduler.py      # 任务调度器
├── workflow.py       # LangGraph 工作流
└── memory.py         # 记忆管理
```

#### 2.1.4 macds.cli - 命令行接口

```
macds/cli/
├── __init__.py
├── main.py           # CLI 入口
├── project.py        # 项目管理命令
├── agent.py          # 智能体管理命令
└── task.py           # 任务管理命令
```

### 2.2 数据流设计

#### 2.2.1 任务处理流程

```
用户输入需求
    │
    ▼
┌─────────────────┐
│   CLI Parser    │ 解析命令
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Orchestrator   │ 创建任务
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   PA-Agent      │ 分析需求 → 输出 PRD
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  ARCH-Agent     │ 设计架构 → 输出架构文档
└────────┬────────┘
         │
    ┌────┴────┬─────────┬─────────┐
    ▼         ▼         ▼         ▼
┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐
│FE-    │ │BE-    │ │DB-    │ │QA-    │
│Agent  │ │Agent  │ │Agent  │ │Agent  │
└───┬───┘ └───┬───┘ └───┬───┘ └───┬───┘
    │         │         │         │
    └────┬────┴────┬────┴─────────┘
         │         │
         ▼         ▼
┌─────────────────┐
│   CR-Agent      │ 代码审查
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ DEVOPS-Agent    │ 部署
└─────────────────┘
```

#### 2.2.2 消息传递流程

```
Agent A                    CommunicationHub                    Agent B
   │                              │                              │
   │  ─── send(message) ────────>│                              │
   │                              │  ─── deliver(message) ──────>│
   │                              │                              │
   │                              │<─── ack/reply ───────────────│
   │<─── forward(reply) ──────────│                              │
   │                              │                              │
```

---

## 3. LangGraph 工作流设计

### 3.1 状态定义

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph

class MACDSState(TypedDict):
    project_id: str
    current_phase: str
    requirements: str
    prd_document: str | None
    architecture_document: str | None
    code_artifacts: list[str]
    test_results: dict
    review_status: str
    deployment_status: str
    messages: Annotated[list, "append_only"]
    errors: list[str]
```

### 3.2 工作流图

```python
def create_macds_workflow() -> StateGraph:
    workflow = StateGraph(MACDSState)
    
    # 添加节点
    workflow.add_node("requirements_analysis", pa_agent_node)
    workflow.add_node("architecture_design", arch_agent_node)
    workflow.add_node("parallel_development", parallel_dev_node)
    workflow.add_node("code_review", cr_agent_node)
    workflow.add_node("testing", qa_agent_node)
    workflow.add_node("deployment", devops_agent_node)
    
    # 定义边
    workflow.add_edge("requirements_analysis", "architecture_design")
    workflow.add_edge("architecture_design", "parallel_development")
    workflow.add_edge("parallel_development", "code_review")
    workflow.add_edge("code_review", "testing")
    workflow.add_edge("testing", "deployment")
    
    # 条件边
    workflow.add_conditional_edges(
        "code_review",
        should_proceed,
        {
            "approved": "testing",
            "rejected": "parallel_development"
        }
    )
    
    return workflow
```

### 3.3 工作流可视化

```
┌──────────────────┐
│ requirements_    │
│ analysis         │
│ (PA-Agent)       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ architecture_    │
│ design           │
│ (ARCH-Agent)     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ parallel_        │
│ development      │
│ (FE/BE/DB-Agent) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ code_review      │◄──────────┐
│ (CR-Agent)       │           │
└────────┬─────────┘           │
         │                     │
    ┌────┴────┐                │
    │         │                │
 approved  rejected            │
    │         │                │
    ▼         └────────────────┘
┌──────────────────┐
│ testing          │
│ (QA-Agent)       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ deployment       │
│ (DEVOPS-Agent)   │
└──────────────────┘
```

---

## 4. 接口规范

### 4.1 智能体接口

```python
class IAgent(Protocol):
    """智能体接口协议"""
    
    @property
    def id(self) -> str: ...
    @property
    def role(self) -> AgentRole: ...
    @property
    def state(self) -> AgentState: ...
    
    async def assign_task(self, task: Task) -> None: ...
    async def execute(self) -> TaskResult: ...
    async def handover(self, target: AgentRole) -> None: ...
    async def request_review(self) -> None: ...
    async def receive_feedback(self, feedback: ReviewFeedback) -> None: ...
```

### 4.2 消息接口

```python
class IMessage(Protocol):
    """消息接口协议"""
    
    @property
    def message_id(self) -> str: ...
    @property
    def sender(self) -> str: ...
    @property
    def receiver(self) -> str: ...
    @property
    def message_type(self) -> MessageType: ...
    @property
    def payload(self) -> dict: ...
    
    def to_json(self) -> str: ...
    @classmethod
    def from_json(cls, json_str: str) -> "IMessage": ...
```

### 4.3 CLI 接口

```bash
# 项目管理
macds project create <name>          # 创建新项目
macds project status                 # 查看项目状态
macds project list                   # 列出所有项目

# 智能体管理
macds agent list                     # 列出所有智能体
macds agent status <agent-id>        # 查看智能体状态
macds agent start <agent-id>         # 启动智能体
macds agent stop <agent-id>          # 停止智能体

# 任务管理
macds task create <description>      # 创建任务
macds task list                      # 列出任务
macds task status <task-id>          # 查看任务状态
macds task assign <task-id> <agent>  # 分配任务

# 运行
macds run                            # 运行项目
macds run --interactive              # 交互模式
macds run --phase <phase>            # 运行指定阶段
```

---

## 5. 数据库设计概要

### 5.1 核心表

| 表名 | 说明 |
|------|------|
| projects | 项目信息 |
| agents | 智能体配置 |
| tasks | 任务记录 |
| messages | 消息历史 |
| artifacts | 产出物记录 |
| decisions | 决策记录 |

*详细设计由 DB-Agent 负责*

---

## 6. 部署架构

### 6.1 单机部署（MVP）

```
┌─────────────────────────────────────┐
│            单机部署                  │
│  ┌─────────────────────────────┐   │
│  │       MACDS Process         │   │
│  │  ┌───────┐  ┌───────────┐  │   │
│  │  │ CLI   │  │ Agents    │  │   │
│  │  └───────┘  └───────────┘  │   │
│  │  ┌───────────────────────┐ │   │
│  │  │ SQLite + ChromaDB     │ │   │
│  │  └───────────────────────┘ │   │
│  └─────────────────────────────┘   │
└─────────────────────────────────────┘
```

### 6.2 分布式部署（未来扩展）

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   CLI/Web   │────>│  API Server │────>│  Orchestrat │
└─────────────┘     └─────────────┘     │     or      │
                                        └──────┬──────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          │                          │
                    ▼                          ▼                          ▼
             ┌───────────┐             ┌───────────┐             ┌───────────┐
             │ Agent Pod │             │ Agent Pod │             │ Agent Pod │
             │ (PA/ARCH) │             │ (FE/BE/DB)│             │(QA/DEVOPS)│
             └───────────┘             └───────────┘             └───────────┘
                    │                          │                          │
                    └──────────────────────────┼──────────────────────────┘
                                               │
                                        ┌──────┴──────┐
                                        │    Redis    │
                                        │  (消息队列)  │
                                        └──────┬──────┘
                                               │
                                        ┌──────┴──────┐
                                        │ PostgreSQL  │
                                        │ + ChromaDB  │
                                        └─────────────┘
```

---

## 7. 技术选型报告

### 7.1 核心框架选择

| 候选方案 | 优点 | 缺点 | 决策 |
|----------|------|------|------|
| **LangGraph** | 状态管理完善、支持循环、可视化 | 学习曲线陡 | ✅ 选择 |
| AutoGen | 对话式协作直观 | 状态管理较弱 | 备选 |
| CrewAI | 角色抽象清晰 | 不支持复杂循环 | 不选择 |

### 7.2 LLM 接口选择

| 候选方案 | 优点 | 缺点 | 决策 |
|----------|------|------|------|
| **LangChain** | 统一接口、生态丰富 | 抽象层多 | ✅ 选择 |
| 原生SDK | 性能最优 | 需要适配多模型 | 不选择 |

### 7.3 消息队列选择

| 候选方案 | 优点 | 缺点 | 决策 |
|----------|------|------|------|
| **Redis** | 轻量、快速、支持Pub/Sub | 持久化需配置 | ✅ 选择 |
| RabbitMQ | 功能完善、可靠 | 较重 | 备选 |
| 内存队列 | 最简单 | 不支持分布式 | MVP可用 |

---

## 8. 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| LLM API 不稳定 | 任务执行失败 | 重试机制 + 降级方案 |
| 上下文溢出 | 智能体"失忆" | 记忆压缩 + 检查点 |
| 任务死锁 | 流程停滞 | 超时机制 + 人工介入 |
| 代码质量不达标 | 返工成本高 | 多轮审查 + 测试覆盖 |

---

## 9. 下一步工作

| 任务 | 负责人 | 优先级 |
|------|--------|--------|
| 数据库详细设计 | DB-Agent | P1 |
| 核心Agent类实现 | BE-Agent | P1 |
| 通信层实现 | BE-Agent | P1 |
| CLI入口实现 | BE-Agent | P2 |
| Web界面开发 | FE-Agent | P3 |

---

*架构设计文档 v1.0.0 | ARCH-Agent | 2026-02-28*
