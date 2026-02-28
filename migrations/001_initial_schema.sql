-- MACDS Database Schema
-- Multi-Agent Collaborative Development System
-- Version: 1.0.0
-- Author: DB-Agent
-- Date: 2026-02-28

-- ============================================
-- Extensions
-- ============================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";

-- ============================================
-- Enums
-- ============================================

CREATE TYPE project_status AS ENUM (
    'init', 'active', 'paused', 'completed', 'archived'
);

CREATE TYPE agent_role AS ENUM (
    'PA-Agent', 'ARCH-Agent', 'FE-Agent', 'BE-Agent',
    'DB-Agent', 'QA-Agent', 'DEVOPS-Agent', 'CR-Agent'
);

CREATE TYPE agent_state AS ENUM (
    'init', 'idle', 'working', 'waiting', 'error', 'completed'
);

CREATE TYPE task_type AS ENUM (
    'epic', 'story', 'task'
);

CREATE TYPE task_status AS ENUM (
    'pending', 'in_progress', 'completed', 'failed', 'blocked', 'cancelled'
);

CREATE TYPE task_priority AS ENUM (
    'critical', 'high', 'medium', 'low'
);

CREATE TYPE message_type AS ENUM (
    'TASK_ASSIGN', 'TASK_HANDOVER', 'TASK_UPDATE', 'TASK_COMPLETE',
    'REVIEW_REQUEST', 'REVIEW_FEEDBACK', 'BLOCK_NOTIFY', 'ALERT_NOTIFY',
    'QUESTION_ASK', 'ANSWER_PROVIDE', 'STATUS_SYNC', 'DEPLOY_TRIGGER',
    'DECISION_MADE', 'ERROR'
);

CREATE TYPE message_priority AS ENUM (
    'critical', 'high', 'medium', 'low'
);

CREATE TYPE conversation_status AS ENUM (
    'active', 'closed'
);

CREATE TYPE speaker_type AS ENUM (
    'user', 'agent', 'system'
);

CREATE TYPE artifact_type AS ENUM (
    'code', 'document', 'config', 'test', 'other'
);

CREATE TYPE artifact_status AS ENUM (
    'draft', 'reviewed', 'approved', 'rejected'
);

CREATE TYPE knowledge_entry_type AS ENUM (
    'pattern', 'best_practice', 'decision', 'lesson', 'reference'
);

CREATE TYPE actor_type AS ENUM (
    'user', 'agent', 'system'
);

CREATE TYPE decision_type AS ENUM (
    'technical', 'architectural', 'process', 'business'
);

CREATE TYPE decision_status AS ENUM (
    'proposed', 'accepted', 'rejected', 'superseded'
);

CREATE TYPE dependency_type AS ENUM (
    'blocks', 'relates_to', 'duplicate'
);

-- ============================================
-- Tables
-- ============================================

-- Projects Table
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status project_status NOT NULL DEFAULT 'init',
    config JSONB DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMP
);

-- Agents Table
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    role agent_role NOT NULL,
    name VARCHAR(100) NOT NULL,
    state agent_state NOT NULL DEFAULT 'init',
    config JSONB DEFAULT '{}',
    capabilities JSONB DEFAULT '[]',
    current_task_id UUID,
    last_active_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Tasks Table (with self-reference for hierarchy)
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    parent_task_id UUID REFERENCES tasks(id) ON DELETE SET NULL,
    assigned_agent_id UUID REFERENCES agents(id) ON DELETE SET NULL,
    task_type task_type NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    status task_status NOT NULL DEFAULT 'pending',
    priority task_priority NOT NULL DEFAULT 'medium',
    depth INTEGER NOT NULL DEFAULT 0,
    context JSONB DEFAULT '{}',
    result JSONB,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMP,

    CONSTRAINT chk_task_depth CHECK (depth >= 0 AND depth <= 3)
);

-- Add foreign key for agents.current_task_id
ALTER TABLE agents 
    ADD CONSTRAINT fk_agents_current_task 
    FOREIGN KEY (current_task_id) REFERENCES tasks(id) ON DELETE SET NULL;

-- Task Dependencies Table
CREATE TABLE task_dependencies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    depends_on_task_id UUID NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    dependency_type dependency_type NOT NULL DEFAULT 'blocks',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),

    CONSTRAINT chk_no_self_dependency CHECK (task_id != depends_on_task_id),
    CONSTRAINT uq_task_dependency UNIQUE (task_id, depends_on_task_id)
);

-- Messages Table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE SET NULL,
    sender_id VARCHAR(100) NOT NULL,
    receiver_id VARCHAR(100) NOT NULL,
    message_type message_type NOT NULL,
    priority message_priority NOT NULL DEFAULT 'medium',
    payload JSONB NOT NULL DEFAULT '{}',
    correlation_id UUID,
    processed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Conversations Table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    status conversation_status NOT NULL DEFAULT 'active',
    participants TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    closed_at TIMESTAMP
);

-- Conversation Turns Table
CREATE TABLE conversation_turns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    speaker VARCHAR(100) NOT NULL,
    speaker_type speaker_type NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Artifacts Table
CREATE TABLE artifacts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE SET NULL,
    created_by_agent_id UUID REFERENCES agents(id) ON DELETE SET NULL,
    artifact_type artifact_type NOT NULL,
    name VARCHAR(500) NOT NULL,
    path VARCHAR(1000),
    content TEXT,
    checksum VARCHAR(128),
    status artifact_status NOT NULL DEFAULT 'draft',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Knowledge Entries Table
CREATE TABLE knowledge_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    entry_type knowledge_entry_type NOT NULL,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    tags TEXT[] DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    embedding VECTOR(1536),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Audit Logs Table
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    actor_id VARCHAR(100) NOT NULL,
    actor_type actor_type NOT NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip_address VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Decisions Table
CREATE TABLE decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    task_id UUID REFERENCES tasks(id) ON DELETE SET NULL,
    decision_type decision_type NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    decision TEXT NOT NULL,
    rationale TEXT,
    alternatives JSONB DEFAULT '[]',
    status decision_status NOT NULL DEFAULT 'proposed',
    decided_by VARCHAR(100),
    decided_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- ============================================
-- Indexes
-- ============================================

-- Foreign Key Indexes
CREATE INDEX idx_agents_project_id ON agents(project_id);
CREATE INDEX idx_agents_current_task ON agents(current_task_id);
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
CREATE INDEX idx_artifacts_created_by_agent ON artifacts(created_by_agent_id);
CREATE INDEX idx_knowledge_entries_project_id ON knowledge_entries(project_id);
CREATE INDEX idx_audit_logs_project_id ON audit_logs(project_id);
CREATE INDEX idx_decisions_project_id ON decisions(project_id);
CREATE INDEX idx_decisions_task_id ON decisions(task_id);

-- Business Indexes
CREATE INDEX idx_tasks_status ON tasks(status) WHERE deleted_at IS NULL;
CREATE INDEX idx_tasks_priority ON tasks(priority) WHERE deleted_at IS NULL;
CREATE INDEX idx_tasks_type_status ON tasks(task_type, status) WHERE deleted_at IS NULL;
CREATE INDEX idx_tasks_project_status ON tasks(project_id, status) WHERE deleted_at IS NULL;
CREATE INDEX idx_tasks_depth ON tasks(depth);

CREATE INDEX idx_messages_sender ON messages(sender_id);
CREATE INDEX idx_messages_receiver ON messages(receiver_id);
CREATE INDEX idx_messages_type ON messages(message_type);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
CREATE INDEX idx_messages_unprocessed ON messages(processed) WHERE processed = FALSE;
CREATE INDEX idx_messages_task_created ON messages(task_id, created_at DESC);
CREATE INDEX idx_messages_correlation ON messages(correlation_id);

CREATE INDEX idx_agents_role ON agents(role);
CREATE INDEX idx_agents_state ON agents(state);
CREATE INDEX idx_agents_last_active ON agents(last_active_at DESC);

CREATE INDEX idx_conversations_status ON conversations(status);
CREATE INDEX idx_conversations_participants ON conversations USING GIN(participants);
CREATE INDEX idx_conversation_turns_created ON conversation_turns(conversation_id, created_at);

CREATE INDEX idx_artifacts_type ON artifacts(artifact_type);
CREATE INDEX idx_artifacts_status ON artifacts(status);

CREATE INDEX idx_knowledge_entries_type ON knowledge_entries(entry_type);
CREATE INDEX idx_knowledge_entries_tags ON knowledge_entries USING GIN(tags);
CREATE INDEX idx_knowledge_embedding ON knowledge_entries 
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
CREATE INDEX idx_audit_logs_actor ON audit_logs(actor_id, actor_type);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_resource ON audit_logs(resource_type, resource_id);

CREATE INDEX idx_decisions_status ON decisions(status);
CREATE INDEX idx_decisions_type ON decisions(decision_type);

-- ============================================
-- Functions
-- ============================================

-- Update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Log task status changes
CREATE OR REPLACE FUNCTION log_task_status_change()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        INSERT INTO audit_logs (
            project_id, actor_id, actor_type, action,
            resource_type, resource_id, details
        ) VALUES (
            NEW.project_id,
            COALESCE(NEW.assigned_agent_id::TEXT, 'system'),
            CASE WHEN NEW.assigned_agent_id IS NOT NULL THEN 'agent'::actor_type ELSE 'system'::actor_type END,
            'task_status_change',
            'task',
            NEW.id,
            jsonb_build_object(
                'old_status', OLD.status::TEXT,
                'new_status', NEW.status::TEXT,
                'task_title', NEW.title
            )
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Update task depth based on parent
CREATE OR REPLACE FUNCTION update_task_depth()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.parent_task_id IS NULL THEN
        NEW.depth := 0;
    ELSE
        SELECT depth + 1 INTO NEW.depth
        FROM tasks
        WHERE id = NEW.parent_task_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- Triggers
-- ============================================

-- Auto-update updated_at
CREATE TRIGGER update_projects_updated_at 
    BEFORE UPDATE ON projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agents_updated_at 
    BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at 
    BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_conversations_updated_at 
    BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_artifacts_updated_at 
    BEFORE UPDATE ON artifacts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_knowledge_entries_updated_at 
    BEFORE UPDATE ON knowledge_entries
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_decisions_updated_at 
    BEFORE UPDATE ON decisions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Task status change audit
CREATE TRIGGER log_task_status_change_trigger 
    AFTER UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION log_task_status_change();

-- Task depth calculation
CREATE TRIGGER update_task_depth_trigger
    BEFORE INSERT OR UPDATE OF parent_task_id ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_task_depth();

-- ============================================
-- Views
-- ============================================

-- Active tasks view
CREATE VIEW v_active_tasks AS
SELECT 
    t.id,
    t.project_id,
    t.title,
    t.task_type,
    t.status,
    t.priority,
    t.depth,
    t.assigned_agent_id,
    a.name AS assigned_agent_name,
    a.role AS assigned_agent_role,
    t.created_at,
    t.started_at,
    EXTRACT(EPOCH FROM (NOW() - t.started_at))/3600 AS hours_in_progress
FROM tasks t
LEFT JOIN agents a ON t.assigned_agent_id = a.id
WHERE t.deleted_at IS NULL
  AND t.status IN ('pending', 'in_progress', 'blocked');

-- Agent workload view
CREATE VIEW v_agent_workload AS
SELECT 
    a.id AS agent_id,
    a.role,
    a.name,
    a.state,
    a.project_id,
    COUNT(t.id) AS total_tasks,
    COUNT(CASE WHEN t.status = 'in_progress' THEN 1 END) AS in_progress_tasks,
    COUNT(CASE WHEN t.status = 'pending' THEN 1 END) AS pending_tasks,
    COUNT(CASE WHEN t.status = 'blocked' THEN 1 END) AS blocked_tasks
FROM agents a
LEFT JOIN tasks t ON a.id = t.assigned_agent_id AND t.deleted_at IS NULL
GROUP BY a.id, a.role, a.name, a.state, a.project_id;

-- Project statistics view
CREATE VIEW v_project_stats AS
SELECT 
    p.id AS project_id,
    p.name AS project_name,
    p.status,
    COUNT(DISTINCT t.id) AS total_tasks,
    COUNT(DISTINCT CASE WHEN t.status = 'completed' THEN t.id END) AS completed_tasks,
    COUNT(DISTINCT a.id) AS total_agents,
    COUNT(DISTINCT m.id) AS total_messages,
    COUNT(DISTINCT ar.id) AS total_artifacts
FROM projects p
LEFT JOIN tasks t ON p.id = t.project_id AND t.deleted_at IS NULL
LEFT JOIN agents a ON p.id = a.project_id
LEFT JOIN messages m ON p.id = m.project_id
LEFT JOIN artifacts ar ON p.id = ar.project_id
WHERE p.deleted_at IS NULL
GROUP BY p.id, p.name, p.status;

-- ============================================
-- Initial Data
-- ============================================

-- Insert default agent templates (for reference)
-- These will be created per-project via application logic

-- ============================================
-- Grants (adjust as needed for your environment)
-- ============================================

-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO macds_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO macds_user;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO macds_user;

-- ============================================
-- Comments
-- ============================================

COMMENT ON TABLE projects IS '项目表，支持多项目隔离';
COMMENT ON TABLE agents IS '智能体配置表，存储Agent角色和状态';
COMMENT ON TABLE tasks IS '任务表，支持Epic/Story/Task三级层级';
COMMENT ON TABLE task_dependencies IS '任务依赖关系表';
COMMENT ON TABLE messages IS '智能体间消息记录表';
COMMENT ON TABLE conversations IS '协作对话记录表';
COMMENT ON TABLE conversation_turns IS '对话轮次详情表';
COMMENT ON TABLE artifacts IS '产出物表，存储代码、文档等';
COMMENT ON TABLE knowledge_entries IS '知识库条目表，支持向量检索';
COMMENT ON TABLE audit_logs IS '审计日志表';
COMMENT ON TABLE decisions IS '决策记录表，类似ADR';

-- End of Schema
