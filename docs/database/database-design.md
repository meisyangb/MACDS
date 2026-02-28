# MACDS 数据库设计文档

---
title: MACDS 数据库设计
author: DB-Agent
version: 1.0.0
last_updated: 2026-02-28
status: 草稿
summary: 多智能体协同开发系统数据库架构设计
---

## 变更历史

| 版本 | 日期 | 作者 | 变更内容 |
|------|------|------|----------|
| 1.0.0 | 2026-02-28 | DB-Agent | 初始版本 |

---

## 1. 设计概述

### 1.1 设计原则

| 原则 | 说明 |
|------|------|
| 第三范式 | 消除数据冗余，确保数据一致性 |
| 适度反范式化 | 高频查询表添加冗余字段提升性能 |
| 软删除 | 重要数据使用 `deleted_at` 软删除 |
| 审计字段 | 所有表包含 `created_at`, `updated_at` |
| 分区策略 | 大表（消息、日志）按时间分区 |

### 1.2 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| PostgreSQL | 15+ | 主数据库 |
| ChromaDB | latest | 向量数据库（知识库） |
| Redis | 7+ | 缓存、消息队列 |

---

## 2. ER 图

### 2.1 核心实体关系

```mermaid
erDiagram
    projects ||--o{ tasks : contains
    projects ||--o{ agents : has
    projects ||--o{ conversations : contains
    projects ||--o{ artifacts : produces
    
    agents ||--o{ tasks : assigned_to
    agents ||--o{ messages : sends
    agents ||--o{ audit_logs : generates
    
    tasks ||--o{ tasks : "parent-child"
    tasks ||--o{ messages : "triggers"
    tasks ||--o{ artifacts : produces
    tasks ||--o{ task_dependencies : has
    
    conversations ||--o{ conversation_turns : contains
    
    knowledge_entries ||--o{ knowledge_tags : has
    
    projects {
        uuid id PK
        string name
        string description
        string status
        jsonb config
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }
    
    agents {
        uuid id PK
        uuid project_id FK
        string role
        string name
        string state
        jsonb config
        jsonb capabilities
        timestamp last_active_at
        timestamp created_at
        timestamp updated_at
    }
    
    tasks {
        uuid id PK
        uuid project_id FK
        uuid parent_task_id FK
        uuid assigned_agent_id FK
        string task_type
        string title
        text description
        string status
        string priority
        int depth
        jsonb context
        jsonb result
        timestamp started_at
        timestamp completed_at
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }
    
    task_dependencies {
        uuid id PK
        uuid task_id FK
        uuid depends_on_task_id FK
        string dependency_type
        timestamp created_at
    }
    
    messages {
        uuid id PK
        uuid project_id FK
        uuid task_id FK
        string sender_id
        string receiver_id
        string message_type
        string priority
        jsonb payload
        string correlation_id
        timestamp created_at
    }
    
    conversations {
        uuid id PK
        uuid project_id FK
        string title
        string status
        string[] participants
        timestamp created_at
        timestamp updated_at
        timestamp closed_at
    }
    
    conversation_turns {
        uuid id PK
        uuid conversation_id FK
        string speaker
        string speaker_type
        text content
        jsonb metadata
        timestamp created_at
    }
    
    artifacts {
        uuid id PK
        uuid project_id FK
        uuid task_id FK
        uuid created_by_agent_id FK
        string artifact_type
        string name
        string path
        text content
        string checksum
        string status
        timestamp created_at
        timestamp updated_at
    }
    
    knowledge_entries {
        uuid id PK
        uuid project_id FK
        string entry_type
        string title
        text content
        string[] tags
        jsonb metadata
        vector embedding
        timestamp created_at
        timestamp updated_at
    }
    
    audit_logs {
        uuid id PK
        uuid project_id FK
        string actor_id
        string actor_type
        string action
        string resource_type
        string resource_id
        jsonb details
        string ip_address
        timestamp created_at
    }
    
    decisions {
        uuid id PK
        uuid project_id FK
        uuid task_id FK
        string decision_type
        string title
        text description
        string decision
        string rationale
        string[] alternatives
        string status
        string decided_by
        timestamp decided_at
        timestamp created_at
        timestamp updated_at
    }
```

### 2.2 简化关系图

```mermaid
graph TB
    subgraph "项目域"
        P[projects]
    end
    
    subgraph "智能体域"
        A[agents]
        AL[audit_logs]
    end
    
    subgraph "任务域"
        T[tasks]
        TD[task_dependencies]
    end
    
    subgraph "通信域"
        M[messages]
        CV[conversations]
        CT[conversation_turns]
    end
    
    subgraph "产出域"
        AR[artifacts]
        D[decisions]
    end
    
    subgraph "知识域"
        KE[knowledge_entries]
    end
    
    P --> A
    P --> T
    P --> M
    P --> CV
    P --> AR
    P --> KE
    P --> AL
    P --> D
    
    A --> T
    A --> M
    A --> AL
    
    T --> TD
    T --> M
    T --> AR
    T --> D
    
    CV --> CT
```

---

## 3. 表详细设计

### 3.1 projects - 项目表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK, DEFAULT gen_random_uuid() | 主键 |
| name | VARCHAR(255) | NOT NULL | 项目名称 |
| description | TEXT | | 项目描述 |
| status | VARCHAR(50) | NOT NULL, DEFAULT 'init' | 状态: init/active/paused/completed/archived |
| config | JSONB | DEFAULT '{}' | 项目配置 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |
| deleted_at | TIMESTAMP | | 软删除时间 |

### 3.2 agents - 智能体表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id | 所属项目 |
| role | VARCHAR(50) | NOT NULL | 角色: PA-Agent/ARCH-Agent/... |
| name | VARCHAR(100) | NOT NULL | 显示名称 |
| state | VARCHAR(50) | NOT NULL, DEFAULT 'init' | 状态: init/idle/working/waiting/error |
| config | JSONB | DEFAULT '{}' | Agent配置 |
| capabilities | JSONB | DEFAULT '[]' | 能力列表 |
| current_task_id | UUID | FK -> tasks.id | 当前任务 |
| last_active_at | TIMESTAMP | | 最后活跃时间 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |

### 3.3 tasks - 任务表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id, NOT NULL | 所属项目 |
| parent_task_id | UUID | FK -> tasks.id | 父任务（层级结构） |
| assigned_agent_id | UUID | FK -> agents.id | 分配的智能体 |
| task_type | VARCHAR(50) | NOT NULL | 类型: epic/story/task |
| title | VARCHAR(500) | NOT NULL | 任务标题 |
| description | TEXT | | 详细描述 |
| status | VARCHAR(50) | NOT NULL, DEFAULT 'pending' | 状态: pending/in_progress/completed/failed/blocked |
| priority | VARCHAR(20) | NOT NULL, DEFAULT 'medium' | 优先级: critical/high/medium/low |
| depth | INTEGER | NOT NULL, DEFAULT 0 | 层级深度（0=epic） |
| context | JSONB | DEFAULT '{}' | 任务上下文 |
| result | JSONB | | 执行结果 |
| error_message | TEXT | | 错误信息 |
| started_at | TIMESTAMP | | 开始时间 |
| completed_at | TIMESTAMP | | 完成时间 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |
| deleted_at | TIMESTAMP | | 软删除时间 |

### 3.4 task_dependencies - 任务依赖表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| task_id | UUID | FK -> tasks.id, NOT NULL | 任务ID |
| depends_on_task_id | UUID | FK -> tasks.id, NOT NULL | 依赖的任务ID |
| dependency_type | VARCHAR(50) | NOT NULL, DEFAULT 'blocks' | 类型: blocks/relates_to |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

### 3.5 messages - 消息表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id, NOT NULL | 所属项目 |
| task_id | UUID | FK -> tasks.id | 关联任务 |
| sender_id | VARCHAR(100) | NOT NULL | 发送者ID |
| receiver_id | VARCHAR(100) | NOT NULL | 接收者ID |
| message_type | VARCHAR(50) | NOT NULL | 消息类型 |
| priority | VARCHAR(20) | NOT NULL, DEFAULT 'medium' | 优先级 |
| payload | JSONB | NOT NULL, DEFAULT '{}' | 消息内容 |
| correlation_id | UUID | | 关联消息ID |
| processed | BOOLEAN | DEFAULT FALSE | 是否已处理 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

### 3.6 conversations - 协作对话表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id, NOT NULL | 所属项目 |
| title | VARCHAR(500) | NOT NULL | 对话主题 |
| status | VARCHAR(50) | NOT NULL, DEFAULT 'active' | 状态: active/closed |
| participants | TEXT[] | NOT NULL, DEFAULT '{}' | 参与者列表 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |
| closed_at | TIMESTAMP | | 关闭时间 |

### 3.7 conversation_turns - 对话轮次表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| conversation_id | UUID | FK -> conversations.id, NOT NULL | 所属对话 |
| speaker | VARCHAR(100) | NOT NULL | 发言者 |
| speaker_type | VARCHAR(50) | NOT NULL | 类型: user/agent |
| content | TEXT | NOT NULL | 内容 |
| metadata | JSONB | DEFAULT '{}' | 元数据 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

### 3.8 artifacts - 产出物表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id, NOT NULL | 所属项目 |
| task_id | UUID | FK -> tasks.id | 关联任务 |
| created_by_agent_id | UUID | FK -> agents.id | 创建者 |
| artifact_type | VARCHAR(50) | NOT NULL | 类型: code/document/config/other |
| name | VARCHAR(500) | NOT NULL | 名称 |
| path | VARCHAR(1000) | | 文件路径 |
| content | TEXT | | 内容 |
| checksum | VARCHAR(128) | | 内容校验 |
| status | VARCHAR(50) | NOT NULL, DEFAULT 'draft' | 状态: draft/reviewed/approved |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |

### 3.9 knowledge_entries - 知识库条目表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id | 所属项目（NULL=全局） |
| entry_type | VARCHAR(50) | NOT NULL | 类型: pattern/best_practice/decision/lesson |
| title | VARCHAR(500) | NOT NULL | 标题 |
| content | TEXT | NOT NULL | 内容 |
| tags | TEXT[] | DEFAULT '{}' | 标签 |
| metadata | JSONB | DEFAULT '{}' | 元数据 |
| embedding | VECTOR(1536) | | 向量嵌入（OpenAI ada-002） |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |

### 3.10 audit_logs - 审计日志表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id | 所属项目 |
| actor_id | VARCHAR(100) | NOT NULL | 操作者ID |
| actor_type | VARCHAR(50) | NOT NULL | 类型: user/agent/system |
| action | VARCHAR(100) | NOT NULL | 操作类型 |
| resource_type | VARCHAR(100) | NOT NULL | 资源类型 |
| resource_id | UUID | | 资源ID |
| details | JSONB | DEFAULT '{}' | 详情 |
| ip_address | VARCHAR(50) | | IP地址 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |

### 3.11 decisions - 决策记录表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| project_id | UUID | FK -> projects.id, NOT NULL | 所属项目 |
| task_id | UUID | FK -> tasks.id | 关联任务 |
| decision_type | VARCHAR(50) | NOT NULL | 类型: technical/architectural/process |
| title | VARCHAR(500) | NOT NULL | 决策标题 |
| description | TEXT | | 问题描述 |
| decision | TEXT | NOT NULL | 决策内容 |
| rationale | TEXT | | 决策理由 |
| alternatives | JSONB | DEFAULT '[]' | 备选方案 |
| status | VARCHAR(50) | NOT NULL, DEFAULT 'proposed' | 状态: proposed/accepted/rejected/superseded |
| decided_by | VARCHAR(100) | | 决策者 |
| decided_at | TIMESTAMP | | 决策时间 |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | 更新时间 |

---

## 4. 索引设计

### 4.1 主键索引（自动创建）

所有表的 `id` 字段自动创建主键索引。

### 4.2 外键索引

```sql
-- 所有外键字段创建索引
CREATE INDEX idx_agents_project_id ON agents(project_id);
CREATE INDEX idx_tasks_project_id ON tasks(project_id);
CREATE INDEX idx_tasks_parent_task_id ON tasks(parent_task_id);
CREATE INDEX idx_tasks_assigned_agent_id ON tasks(assigned_agent_id);
CREATE INDEX idx_task_dependencies_task_id ON task_dependencies(task_id);
CREATE INDEX idx_task_dependencies_depends_on ON task_dependencies(depends_on_task_id);
CREATE INDEX idx_messages_project_id ON messages(project_id);
CREATE INDEX idx_messages_task_id ON messages(task_id);
CREATE INDEX idx_conversations_project_id ON conversations(project_id);
CREATE INDEX idx_conversation_turns_conversation_id ON conversation_turns(conversation_id);
CREATE INDEX idx_artifacts_project_id ON artifacts(project_id);
CREATE INDEX idx_artifacts_task_id ON artifacts(task_id);
CREATE INDEX idx_knowledge_entries_project_id ON knowledge_entries(project_id);
CREATE INDEX idx_audit_logs_project_id ON audit_logs(project_id);
CREATE INDEX idx_decisions_project_id ON decisions(project_id);
```

### 4.3 业务索引

```sql
-- 任务状态查询
CREATE INDEX idx_tasks_status ON tasks(status) WHERE deleted_at IS NULL;
CREATE INDEX idx_tasks_priority ON tasks(priority) WHERE deleted_at IS NULL;
CREATE INDEX idx_tasks_type_status ON tasks(task_type, status) WHERE deleted_at IS NULL;

-- 消息查询
CREATE INDEX idx_messages_sender ON messages(sender_id);
CREATE INDEX idx_messages_receiver ON messages(receiver_id);
CREATE INDEX idx_messages_type ON messages(message_type);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
CREATE INDEX idx_messages_unprocessed ON messages(processed) WHERE processed = FALSE;

-- 智能体状态
CREATE INDEX idx_agents_role ON agents(role);
CREATE INDEX idx_agents_state ON agents(state);

-- 知识库向量索引（pgvector）
CREATE INDEX idx_knowledge_embedding ON knowledge_entries 
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- 审计日志时间索引
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
CREATE INDEX idx_audit_logs_actor ON audit_logs(actor_id, actor_type);

-- 决策状态
CREATE INDEX idx_decisions_status ON decisions(status);
CREATE INDEX idx_decisions_type ON decisions(decision_type);
```

### 4.4 复合索引

```sql
-- 项目任务列表查询
CREATE INDEX idx_tasks_project_status ON tasks(project_id, status) 
    WHERE deleted_at IS NULL;

-- 消息按任务查询
CREATE INDEX idx_messages_task_created ON messages(task_id, created_at DESC);

-- 对话参与者查询
CREATE INDEX idx_conversations_participants ON conversations USING GIN(participants);
```

---

## 5. 分区策略

### 5.1 消息表分区（按月）

```sql
CREATE TABLE messages (
    id UUID NOT NULL,
    project_id UUID NOT NULL,
    task_id UUID,
    sender_id VARCHAR(100) NOT NULL,
    receiver_id VARCHAR(100) NOT NULL,
    message_type VARCHAR(50) NOT NULL,
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    payload JSONB NOT NULL DEFAULT '{}',
    correlation_id UUID,
    processed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

-- 创建分区
CREATE TABLE messages_2026_02 PARTITION OF messages
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
```

### 5.2 审计日志分区（按月）

```sql
CREATE TABLE audit_logs (
    id UUID NOT NULL,
    project_id UUID,
    actor_id VARCHAR(100) NOT NULL,
    actor_type VARCHAR(50) NOT NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip_address VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);
```

---

## 6. 触发器设计

### 6.1 自动更新 updated_at

```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 应用到所有需要的表
CREATE TRIGGER update_projects_updated_at BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_conversations_updated_at BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_artifacts_updated_at BEFORE UPDATE ON artifacts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_knowledge_entries_updated_at BEFORE UPDATE ON knowledge_entries
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_decisions_updated_at BEFORE UPDATE ON decisions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

### 6.2 任务状态变更审计

```sql
CREATE OR REPLACE FUNCTION log_task_status_change()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        INSERT INTO audit_logs (
            project_id, actor_id, actor_type, action,
            resource_type, resource_id, details
        ) VALUES (
            NEW.project_id,
            NEW.assigned_agent_id::TEXT,
            'agent',
            'task_status_change',
            'task',
            NEW.id,
            jsonb_build_object(
                'old_status', OLD.status,
                'new_status', NEW.status,
                'task_title', NEW.title
            )
        );
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER log_task_status_change_trigger AFTER UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION log_task_status_change();
```

---

## 7. 数据安全策略

### 7.1 敏感数据加密

```sql
-- API密钥等敏感配置加密存储
-- 使用 pgcrypto 扩展
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 示例：加密列
-- 实际应用中应在应用层加密
```

### 7.2 行级安全策略（可选）

```sql
-- 多租户场景下的数据隔离
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;

CREATE POLICY project_isolation ON projects
    USING (id = current_setting('app.current_project_id')::UUID);
```

---

## 8. 备份策略

### 8.1 备份计划

| 备份类型 | 频率 | 保留时间 | 恢复时间 |
|----------|------|----------|----------|
| 全量备份 | 每日 02:00 | 30天 | ~1小时 |
| 增量备份 | 每小时 | 7天 | ~30分钟 |
| WAL归档 | 实时 | 7天 | ~5分钟 |

### 8.2 备份命令

```bash
# 全量备份
pg_dump -Fc macds > backup_$(date +%Y%m%d).dump

# 恢复
pg_restore -d macds backup_20260228.dump
```

---

## 9. 性能优化建议

### 9.1 连接池配置

```yaml
# 推荐连接池配置
pool_size: 20
max_overflow: 10
pool_timeout: 30
pool_recycle: 3600
```

### 9.2 查询优化

- 使用 `EXPLAIN ANALYZE` 分析慢查询
- 避免 `SELECT *`，只查询需要的字段
- 大数据量查询使用分页
- 合理使用 `JOIN`，避免子查询

### 9.3 监控指标

| 指标 | 阈值 | 处理 |
|------|------|------|
| 查询响应时间 | > 100ms | 分析优化 |
| 连接数 | > 80% | 扩容连接池 |
| 表膨胀率 | > 20% | VACUUM |
| 索引命中率 | < 95% | 检查索引 |

---

*数据库设计文档 v1.0.0 | DB-Agent | 2026-02-28*
