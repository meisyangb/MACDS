# MACDS 运维手册

---
version: 1.0.0
author: DEVOPS-Agent
last_updated: 2026-02-28
---

## 1. 系统概述

MACDS（Multi-Agent Collaborative Development System）是一个多智能体协同开发系统，支持8个专业角色智能体协同工作。

### 1.1 技术栈

| 组件 | 技术 | 版本 |
|------|------|------|
| 运行时 | Python | 3.11+ |
| 核心框架 | LangGraph | 0.2.0+ |
| LLM接口 | LangChain | 0.3.0+ |
| 消息队列 | Redis | 7.0+ |
| 容器化 | Docker | 24.0+ |
| 编排 | Docker Compose | 2.0+ |

### 1.2 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    MACDS System                         │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │   CLI App   │  │  Web API    │  │  Scheduler  │     │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘     │
│         │                │                │            │
│         └────────────────┼────────────────┘            │
│                          ▼                             │
│  ┌─────────────────────────────────────────────────┐   │
│  │              Agent Orchestrator                  │   │
│  │  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐       │   │
│  │  │ PA  │ │ARCH │ │ FE  │ │ BE  │ │ DB  │ ...   │   │
│  │  └─────┘ └─────┘ └─────┘ └─────┘ └─────┘       │   │
│  └─────────────────────────────────────────────────┘   │
│                          │                             │
│         ┌────────────────┼────────────────┐            │
│         ▼                ▼                ▼            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │    Redis    │  │   SQLite    │  │  ChromaDB   │     │
│  │ (消息队列)  │  │  (持久化)   │  │  (向量库)   │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
└─────────────────────────────────────────────────────────┘
```

---

## 2. 环境配置

### 2.1 环境变量

| 变量名 | 说明 | 必需 | 默认值 |
|--------|------|------|--------|
| OPENAI_API_KEY | OpenAI API密钥 | 是* | - |
| ANTHROPIC_API_KEY | Anthropic API密钥 | 是* | - |
| REDIS_URL | Redis连接URL | 否 | redis://localhost:6379/0 |
| LOG_LEVEL | 日志级别 | 否 | INFO |
| DATABASE_URL | 数据库URL | 否 | sqlite:///data/macds.db |

*至少需要配置一个LLM API密钥

### 2.2 配置文件

系统配置文件位于 `config/system.yaml`：

```yaml
llm:
  default_provider: openai
  openai:
    model: gpt-4-turbo-preview
    temperature: 0.7
  anthropic:
    model: claude-3-opus-20240229
    temperature: 0.7

agents:
  max_concurrent: 10
  timeout: 300

redis:
  url: ${REDIS_URL:-redis://localhost:6379/0}

logging:
  level: ${LOG_LEVEL:-INFO}
  format: json
```

---

## 3. 部署指南

### 3.1 本地开发环境

```bash
# 1. 克隆仓库
git clone <repository-url>
cd macds

# 2. 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 3. 安装依赖
pip install -e ".[dev]"

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入API密钥

# 5. 启动Redis（Docker）
docker run -d --name macds-redis -p 6379:6379 redis:7-alpine

# 6. 运行应用
macds --help
```

### 3.2 Docker Compose 部署

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 2. 启动所有服务
docker-compose up -d

# 3. 查看日志
docker-compose logs -f macds

# 4. 停止服务
docker-compose down
```

### 3.3 Kubernetes 部署

```bash
# 1. 创建命名空间
kubectl create namespace macds

# 2. 创建密钥
kubectl create secret generic macds-secrets \
  --from-literal=openai-api-key=$OPENAI_API_KEY \
  --from-literal=anthropic-api-key=$ANTHROPIC_API_KEY \
  -n macds

# 3. 部署应用
kubectl apply -f infra/k8s/ -n macds

# 4. 检查状态
kubectl get pods -n macds
```

---

## 4. CI/CD 流水线

### 4.1 流水线概览

| 环境 | 触发条件 | 部署策略 |
|------|----------|----------|
| DEV | push to develop | 自动部署 |
| QA | 每日定时 (06:00 UTC) | 自动部署 |
| STAGING | 手动触发 | 蓝绿部署 |
| PRODUCTION | 手动触发 + 审批 | 灰度发布 |

### 4.2 工作流文件

```
.github/workflows/
├── ci.yml           # 持续集成（lint, test, security）
├── cd-dev.yml       # DEV环境自动部署
├── cd-qa.yml        # QA环境每日部署
├── cd-staging.yml   # STAGING手动触发
└── cd-production.yml # PRODUCTION人工审批
```

### 4.3 手动部署

```bash
# STAGING环境
gh workflow run cd-staging.yml \
  -f ref=main \
  -f deploy_strategy=blue-green

# PRODUCTION环境
gh workflow run cd-production.yml \
  -f ref=v1.0.0 \
  -f release_notes="Release v1.0.0"
```

---

## 5. 监控与告警

### 5.1 监控组件

| 组件 | 端口 | 用途 |
|------|------|------|
| Prometheus | 9090 | 指标收集 |
| Grafana | 3000 | 可视化仪表盘 |

### 5.2 关键指标

```yaml
# 系统健康指标
- macds_agent_count: 活跃智能体数量
- macds_task_queue_size: 任务队列大小
- macds_task_duration_seconds: 任务执行时间
- macds_llm_tokens_total: LLM token使用量
- macds_error_rate: 错误率

# Redis指标
- redis_connected_clients: 连接数
- redis_memory_used_bytes: 内存使用
- redis_keyspace_hits_total: 缓存命中率
```

### 5.3 告警规则

```yaml
# infra/prometheus/alerts.yml
groups:
  - name: macds-alerts
    rules:
      - alert: HighErrorRate
        expr: rate(macds_errors_total[5m]) > 0.1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "高错误率告警"

      - alert: AgentTimeout
        expr: macds_task_duration_seconds > 300
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "智能体任务超时"
```

### 5.4 访问监控

```bash
# Prometheus
open http://localhost:9090

# Grafana (默认账号: admin/admin)
open http://localhost:3000
```

---

## 6. 日志管理

### 6.1 日志级别

| 级别 | 说明 | 使用场景 |
|------|------|----------|
| DEBUG | 调试信息 | 开发环境 |
| INFO | 一般信息 | 生产环境 |
| WARNING | 警告信息 | 需要关注 |
| ERROR | 错误信息 | 需要处理 |
| CRITICAL | 严重错误 | 紧急处理 |

### 6.2 日志位置

```
logs/
├── macds.log        # 应用日志
├── access.log       # 访问日志
├── agent.log        # 智能体日志
└── error.log        # 错误日志
```

### 6.3 日志查看

```bash
# 实时查看日志
tail -f logs/macds.log

# 查看错误日志
grep ERROR logs/macds.log

# Docker环境
docker-compose logs -f macds
```

---

## 7. 故障排查

### 7.1 常见问题

#### 问题1: Redis连接失败

```bash
# 检查Redis状态
docker ps | grep redis
redis-cli ping

# 重启Redis
docker-compose restart redis
```

#### 问题2: LLM API调用失败

```bash
# 检查API密钥
echo $OPENAI_API_KEY

# 测试API连接
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

#### 问题3: 智能体任务超时

```bash
# 检查任务队列
redis-cli LLEN task_queue

# 清理卡住的任务
redis-cli DEL task_queue
```

### 7.2 健康检查

```bash
# 应用健康检查
curl http://localhost:8000/health

# 检查所有服务状态
docker-compose ps
```

### 7.3 性能调优

```yaml
# 调整并发智能体数量
agents:
  max_concurrent: 20  # 默认10

# 调整任务超时时间
agents:
  timeout: 600  # 默认300秒

# Redis连接池
redis:
  max_connections: 50
```

---

## 8. 备份与恢复

### 8.1 数据备份

```bash
# 备份SQLite数据库
cp data/macds.db backups/macds_$(date +%Y%m%d).db

# 备份Redis数据
redis-cli BGSAVE
cp /var/lib/redis/dump.rdb backups/redis_$(date +%Y%m%d).rdb
```

### 8.2 数据恢复

```bash
# 恢复SQLite数据库
cp backups/macds_20260228.db data/macds.db

# 恢复Redis数据
cp backups/redis_20260228.rdb /var/lib/redis/dump.rdb
docker-compose restart redis
```

---

## 9. 安全加固

### 9.1 API密钥管理

- 不要将API密钥提交到版本控制
- 使用环境变量或密钥管理服务
- 定期轮换API密钥

### 9.2 网络安全

```yaml
# docker-compose.yml 限制网络访问
services:
  macds:
    networks:
      - macds-network
    # 不暴露不必要的端口
    # ports: 仅暴露必需端口
```

### 9.3 访问控制

- 启用Grafana认证
- 配置防火墙规则
- 限制生产环境访问

---

## 10. 联系方式

| 角色 | 联系方式 |
|------|----------|
| 紧急问题 | #devops-alerts Slack频道 |
| 一般问题 | #macds-support Slack频道 |
| 文档更新 | 提交PR到 docs/operations/ |

---

*运维手册 v1.0.0 | DEVOPS-Agent | 2026-02-28*
