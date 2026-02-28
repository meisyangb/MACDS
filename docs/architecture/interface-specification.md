# MACDS 接口规范文档

---
title: MACDS 接口规范
author: ARCH-Agent
version: 1.0.0
last_updated: 2026-02-28
status: 已完成
summary: 多智能体协同开发系统接口规范定义
---

## 变更历史

| 版本 | 日期 | 作者 | 变更内容 |
|------|------|------|----------|
| 1.0.0 | 2026-02-28 | ARCH-Agent | 初始版本 |

---

## 1. 概述

本文档定义了 MACDS 系统中各模块间的接口规范，确保智能体间通信的一致性和可扩展性。

---

## 2. 智能体接口 (Agent Interface)

### 2.1 IAgent 协议

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class IAgent(Protocol):
    """智能体接口协议"""
    
    @property
    def id(self) -> str:
        """智能体唯一标识"""
        ...
    
    @property
    def role(self) -> "AgentRole":
        """智能体角色"""
        ...
    
    @property
    def state(self) -> "AgentState":
        """当前状态"""
        ...
    
    async def assign_task(self, task: "Task") -> None:
        """接收任务分配"""
        ...
    
    async def execute(self) -> "TaskResult":
        """执行当前任务"""
        ...
    
    async def handover(self, target: "AgentRole") -> None:
        """任务交接"""
        ...
    
    async def request_review(self) -> None:
        """请求审查"""
        ...
    
    async def receive_feedback(self, feedback: "ReviewFeedback") -> None:
        """接收审查反馈"""
        ...
```

### 2.2 AgentRole 枚举

```python
class AgentRole(str, Enum):
    PA_AGENT = "PA-Agent"          # 产品需求分析师
    ARCH_AGENT = "ARCH-Agent"      # 系统架构师
    FE_AGENT = "FE-Agent"          # 前端开发工程师
    BE_AGENT = "BE-Agent"          # 后端开发工程师
    DB_AGENT = "DB-Agent"          # 数据库专家
    QA_AGENT = "QA-Agent"          # 测试工程师
    DEVOPS_AGENT = "DEVOPS-Agent"  # DevOps工程师
    CR_AGENT = "CR-Agent"          # 代码审查员
```

### 2.3 AgentState 枚举

```python
class AgentState(str, Enum):
    INIT = "init"            # 初始化
    IDLE = "idle"            # 空闲
    WORKING = "working"      # 工作中
    WAITING = "waiting"      # 等待中
    ERROR = "error"          # 错误
    COMPLETED = "completed"  # 已完成
```

---

## 3. 消息接口 (Message Interface)

### 3.1 IMessage 协议

```python
@runtime_checkable
class IMessage(Protocol):
    """消息接口协议"""
    
    @property
    def message_id(self) -> str:
        """消息唯一标识"""
        ...
    
    @property
    def sender(self) -> str:
        """发送者ID"""
        ...
    
    @property
    def receiver(self) -> str:
        """接收者ID"""
        ...
    
    @property
    def message_type(self) -> "MessageType":
        """消息类型"""
        ...
    
    @property
    def priority(self) -> "Priority":
        """优先级"""
        ...
    
    @property
    def payload(self) -> dict:
        """消息负载"""
        ...
    
    @property
    def timestamp(self) -> datetime:
        """时间戳"""
        ...
    
    def to_dict(self) -> dict:
        """序列化为字典"""
        ...
    
    @classmethod
    def from_dict(cls, data: dict) -> "IMessage":
        """从字典反序列化"""
        ...
```

### 3.2 MessageType 枚举

| 消息类型 | 值 | 说明 | 使用场景 |
|----------|-----|------|----------|
| TASK_ASSIGN | TASK_ASSIGN | 任务分配 | Orchestrator → Agent |
| TASK_HANDOVER | TASK_HANDOVER | 任务交接 | Agent → Agent |
| TASK_UPDATE | TASK_UPDATE | 任务进度更新 | Agent → Orchestrator |
| TASK_COMPLETE | TASK_COMPLETE | 任务完成 | Agent → Orchestrator |
| REVIEW_REQUEST | REVIEW_REQUEST | 审查请求 | Agent → CR-Agent |
| REVIEW_FEEDBACK | REVIEW_FEEDBACK | 审查反馈 | CR-Agent → Agent |
| BLOCK_NOTIFY | BLOCK_NOTIFY | 阻塞通知 | Agent → Orchestrator/User |
| QUESTION_ASK | QUESTION_ASK | 提问 | Agent → User/Other Agent |
| ANSWER_PROVIDE | ANSWER_PROVIDE | 回答 | User/Agent → Agent |
| STATUS_SYNC | STATUS_SYNC | 状态同步 | Agent ↔ Orchestrator |
| DEPLOY_TRIGGER | DEPLOY_TRIGGER | 部署触发 | Orchestrator → DEVOPS-Agent |
| ALERT_NOTIFY | ALERT_NOTIFY | 告警通知 | Agent → Orchestrator/User |
| DECISION_MADE | DECISION_MADE | 决策记录 | Agent → Knowledge Base |
| ERROR | ERROR | 错误报告 | Agent → Orchestrator |

### 3.3 Priority 枚举

| 优先级 | 值 | 说明 | 响应时间要求 |
|--------|-----|------|--------------|
| LOW | LOW | 低优先级 | 24小时内 |
| MEDIUM | MEDIUM | 中优先级 | 4小时内 |
| HIGH | HIGH | 高优先级 | 1小时内 |
| CRITICAL | CRITICAL | 紧急 | 立即处理 |

---

## 4. 通信中心接口 (CommunicationHub Interface)

### 4.1 ICommunicationHub 协议

```python
@runtime_checkable
class ICommunicationHub(Protocol):
    """通信中心接口协议"""
    
    def register_agent(self, agent_id: str, handler: Callable) -> None:
        """注册智能体"""
        ...
    
    def unregister_agent(self, agent_id: str) -> None:
        """注销智能体"""
        ...
    
    async def send(self, message: "IMessage") -> None:
        """发送消息"""
        ...
    
    async def broadcast(self, sender: str, message_type: "MessageType", payload: dict) -> None:
        """广播消息"""
        ...
    
    def subscribe(self, message_type: "MessageType", handler: Callable) -> None:
        """订阅消息类型"""
        ...
    
    async def start(self) -> None:
        """启动通信中心"""
        ...
    
    async def stop(self) -> None:
        """停止通信中心"""
        ...
    
    def get_history(self, filters: dict) -> list["IMessage"]:
        """获取消息历史"""
        ...
```

---

## 5. 任务接口 (Task Interface)

### 5.1 ITask 协议

```python
@runtime_checkable
class ITask(Protocol):
    """任务接口协议"""
    
    @property
    def task_id(self) -> str:
        """任务唯一标识"""
        ...
    
    @property
    def task_type(self) -> str:
        """任务类型"""
        ...
    
    @property
    def description(self) -> str:
        """任务描述"""
        ...
    
    @property
    def status(self) -> "TaskStatus":
        """任务状态"""
        ...
    
    @property
    def assignee(self) -> str:
        """分配的智能体"""
        ...
    
    @property
    def dependencies(self) -> list[str]:
        """依赖任务ID列表"""
        ...
    
    @property
    def artifacts(self) -> list[str]:
        """产出物列表"""
        ...
```

### 5.2 TaskStatus 枚举

```python
class TaskStatus(str, Enum):
    PENDING = "pending"        # 待处理
    ASSIGNED = "assigned"      # 已分配
    IN_PROGRESS = "in_progress"  # 进行中
    BLOCKED = "blocked"        # 阻塞
    REVIEW = "review"          # 审查中
    COMPLETED = "completed"    # 已完成
    FAILED = "failed"          # 失败
```

---

## 6. 编排器接口 (Orchestrator Interface)

### 6.1 IOrchestrator 协议

```python
@runtime_checkable
class IOrchestrator(Protocol):
    """编排器接口协议"""
    
    async def create_project(self, name: str, description: str) -> "Project":
        """创建项目"""
        ...
    
    async def submit_requirement(self, requirement: str) -> str:
        """提交需求，返回任务ID"""
        ...
    
    async def get_status(self, task_id: str) -> "TaskStatus":
        """获取任务状态"""
        ...
    
    async def approve(self, decision_id: str, approved: bool) -> None:
        """审批决策"""
        ...
    
    async def intervene(self, task_id: str, action: str) -> None:
        """人工介入"""
        ...
    
    async def run(self) -> None:
        """运行编排器"""
        ...
    
    async def shutdown(self) -> None:
        """关闭编排器"""
        ...
```

---

## 7. CLI 接口

### 7.1 命令规范

```bash
macds <command> [options] [arguments]
```

### 7.2 项目管理命令

| 命令 | 说明 | 参数 |
|------|------|------|
| `macds project create <name>` | 创建新项目 | `--description`, `--template` |
| `macds project status` | 查看项目状态 | `--verbose` |
| `macds project list` | 列出所有项目 | `--format` |
| `macds project delete <name>` | 删除项目 | `--force` |

### 7.3 智能体管理命令

| 命令 | 说明 | 参数 |
|------|------|------|
| `macds agent list` | 列出所有智能体 | `--status`, `--role` |
| `macds agent status <agent-id>` | 查看智能体状态 | `--verbose` |
| `macds agent start <agent-id>` | 启动智能体 | `--config` |
| `macds agent stop <agent-id>` | 停止智能体 | `--graceful` |
| `macds agent logs <agent-id>` | 查看智能体日志 | `--follow`, `--lines` |

### 7.4 任务管理命令

| 命令 | 说明 | 参数 |
|------|------|------|
| `macds task create <description>` | 创建任务 | `--priority`, `--assignee` |
| `macds task list` | 列出任务 | `--status`, `--assignee` |
| `macds task status <task-id>` | 查看任务状态 | `--verbose` |
| `macds task assign <task-id> <agent>` | 分配任务 | - |
| `macds task cancel <task-id>` | 取消任务 | `--reason` |

### 7.5 运行命令

| 命令 | 说明 | 参数 |
|------|------|------|
| `macds run` | 运行项目 | `--interactive`, `--phase` |
| `macds run --interactive` | 交互模式运行 | - |
| `macds run --phase <phase>` | 运行指定阶段 | - |

---

## 8. LLM 接口

### 8.1 ILLMAdapter 协议

```python
@runtime_checkable
class ILLMAdapter(Protocol):
    """LLM适配器接口协议"""
    
    @property
    def provider(self) -> str:
        """提供商名称 (openai/anthropic)"""
        ...
    
    @property
    def model(self) -> str:
        """模型名称"""
        ...
    
    async def ainvoke(self, prompt: str) -> str:
        """异步调用"""
        ...
    
    async def ainvoke_with_history(
        self, 
        prompt: str, 
        history: list[dict]
    ) -> str:
        """带历史记录的异步调用"""
        ...
    
    def set_temperature(self, temperature: float) -> None:
        """设置温度参数"""
        ...
    
    def set_max_tokens(self, max_tokens: int) -> None:
        """设置最大token数"""
        ...
```

### 8.2 支持的 LLM 提供商

| 提供商 | 模型 | 说明 |
|--------|------|------|
| OpenAI | gpt-4-turbo | 主力模型 |
| OpenAI | gpt-3.5-turbo | 快速响应 |
| Anthropic | claude-3-opus | 高质量输出 |
| Anthropic | claude-3-sonnet | 平衡性能 |

---

## 9. 存储接口

### 9.1 IStorage 协议

```python
@runtime_checkable
class IStorage(Protocol):
    """存储接口协议"""
    
    async def save(self, key: str, value: Any) -> None:
        """保存数据"""
        ...
    
    async def load(self, key: str) -> Any:
        """加载数据"""
        ...
    
    async def delete(self, key: str) -> None:
        """删除数据"""
        ...
    
    async def exists(self, key: str) -> bool:
        """检查是否存在"""
        ...
    
    async def list_keys(self, prefix: str) -> list[str]:
        """列出键"""
        ...
```

### 9.2 IVectorStore 协议

```python
@runtime_checkable
class IVectorStore(Protocol):
    """向量存储接口协议"""
    
    async def add_documents(
        self, 
        documents: list[str], 
        metadatas: list[dict]
    ) -> list[str]:
        """添加文档，返回ID列表"""
        ...
    
    async def similarity_search(
        self, 
        query: str, 
        k: int = 5
    ) -> list[tuple[str, float]]:
        """相似性搜索，返回(文档, 分数)列表"""
        ...
    
    async def delete(self, ids: list[str]) -> None:
        """删除文档"""
        ...
```

---

## 10. 人机协作接口

### 10.1 审批流程

```python
class ApprovalRequest(BaseModel):
    request_id: str
    requester: str              # 发起请求的智能体
    request_type: str           # 审批类型
    title: str
    description: str
    options: list[str]          # 可选操作
    timeout: int                # 超时时间(秒)
    metadata: dict = {}
```

### 10.2 人工介入触发条件

| 触发场景 | 触发者 | 处理方式 |
|----------|--------|----------|
| 需求澄清 | PA-Agent | 发起 QUESTION_ASK |
| 架构决策 | ARCH-Agent | 提交 ApprovalRequest |
| 安全操作 | Any Agent | 强制人工确认 |
| 生产部署 | DEVOPS-Agent | 必须人工批准 |
| 任务阻塞 | Any Agent | 发起 BLOCK_NOTIFY |

---

## 11. 错误码定义

| 错误码 | 说明 | 处理建议 |
|--------|------|----------|
| E001 | LLM调用失败 | 重试或降级 |
| E002 | 消息投递失败 | 检查接收者状态 |
| E003 | 任务执行超时 | 检查任务复杂度 |
| E004 | 依赖任务未完成 | 等待依赖完成 |
| E005 | 资源不足 | 扩容或排队 |
| E006 | 配置错误 | 检查配置文件 |
| E007 | 权限不足 | 检查权限设置 |
| E008 | 数据验证失败 | 检查输入数据 |

---

## 12. 版本兼容性

| 接口版本 | 兼容的 MACDS 版本 | 说明 |
|----------|-------------------|------|
| 1.0.0 | 1.0.x | 初始版本 |

---

*接口规范文档 v1.0.0 | ARCH-Agent | 2026-02-28*
