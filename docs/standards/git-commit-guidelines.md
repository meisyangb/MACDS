# Git 提交机制规范

---
title: Git 提交机制规范
author: ARCH-Agent
version: 1.0.0
last_updated: 2026-02-28
status: 正式发布
summary: 定义多智能体协同开发系统的 Git 提交规范和约束机制
---

## 变更历史

| 版本 | 日期 | 作者 | 变更内容 |
|------|------|------|----------|
| 1.0.0 | 2026-02-28 | ARCH-Agent | 初始版本 |

---

## 1. 总则

### 1.1 目的

本文档定义了多智能体协同开发系统（MACDS）中所有智能体进行 Git 操作时必须遵守的规范和约束机制，确保代码版本控制的一致性、可追溯性和安全性。

### 1.2 适用范围

本规范适用于 MACDS 系统中的所有 8 个智能体角色：
- PA-Agent（产品需求分析师）
- ARCH-Agent（系统架构师）
- FE-Agent（前端开发工程师）
- BE-Agent（后端开发工程师）
- DB-Agent（数据库专家）
- QA-Agent（测试工程师）
- DEVOPS-Agent（DevOps工程师）
- CR-Agent（代码审查员）

### 1.3 基本原则

1. **原子性**：每次提交应只包含一个逻辑变更
2. **可追溯**：提交信息必须清晰描述变更内容和原因
3. **可验证**：每次提交后代码必须能够正常构建和测试
4. **安全性**：敏感信息禁止提交到仓库
5. **协作性**：遵循分支策略，避免直接推送到受保护分支

---

## 2. 分支管理策略

### 2.1 分支类型定义

| 分支类型 | 命名规则 | 用途 | 保护级别 | 生命周期 |
|----------|----------|------|----------|----------|
| `main` | `main` | 生产环境代码 | 🔴 高保护 | 永久 |
| `develop` | `develop` | 开发集成分支 | 🟡 中保护 | 永久 |
| `feature` | `feature/<issue-id>-<desc>` | 新功能开发 | 🟢 无保护 | 临时 |
| `bugfix` | `bugfix/<issue-id>-<desc>` | Bug修复 | 🟢 无保护 | 临时 |
| `hotfix` | `hotfix/<version>-<desc>` | 生产紧急修复 | 🟡 中保护 | 临时 |
| `release` | `release/<version>` | 版本发布准备 | 🟡 中保护 | 临时 |

### 2.2 分支保护规则

#### 2.2.1 main 分支保护

```yaml
branch_protection:
  main:
    required_status_checks:
      - ci/build
      - ci/test
      - ci/security-scan
    required_approving_review_count: 2
    enforce_admins: true
    allowed_merge_methods:
      - squash
    restrictions:
      users: []
      teams: ["tech-leads"]
```

**规则说明：**
- 禁止直接推送
- 必须通过 Pull Request 合并
- 需要 2 人审批通过
- CI 检查必须全部通过
- 仅允许 squash 合并

#### 2.2.2 develop 分支保护

```yaml
branch_protection:
  develop:
    required_status_checks:
      - ci/build
      - ci/test
    required_approving_review_count: 1
    allowed_merge_methods:
      - merge
      - squash
```

**规则说明：**
- 禁止直接推送
- 必须通过 Pull Request 合并
- 需要 1 人审批通过
- CI 检查必须通过

### 2.3 分支创建权限

| 角色 | 创建 feature | 创建 bugfix | 创建 hotfix | 创建 release |
|------|-------------|-------------|-------------|--------------|
| PA-Agent | ❌ | ❌ | ❌ | ❌ |
| ARCH-Agent | ✅ | ✅ | ❌ | ✅ |
| FE-Agent | ✅ | ✅ | ❌ | ❌ |
| BE-Agent | ✅ | ✅ | ❌ | ❌ |
| DB-Agent | ✅ | ✅ | ❌ | ❌ |
| QA-Agent | ❌ | ✅ | ❌ | ❌ |
| DEVOPS-Agent | ✅ | ✅ | ✅ | ✅ |
| CR-Agent | ❌ | ❌ | ❌ | ❌ |

### 2.4 分支生命周期管理

```
feature/xxx ──────────────────→ develop ──────→ release/x.x.x ──→ main
    │                              │                  │              │
    │ (开发完成)                    │ (功能集成)        │ (发布准备)    │ (生产发布)
    │                              │                  │              │
    └──────── PR ──────────────────┘                  │              │
                                   └──── PR ──────────┘              │
                                                      └──── PR ─────┘

hotfix/xxx ────────────────────────────────────────────→ main
    │                                                      │
    │ (紧急修复)                                            │ (生产修复)
    │                                                      │
    └──────────────────────────────────────────────────────┘
                              ↓
                          develop (同步修复)
```

---

## 3. 提交信息规范

### 3.1 提交信息格式

所有提交必须遵循 **Conventional Commits** 规范：

```
<type>(<scope>): <subject>

[可选 body：详细描述]

[可选 footer：Breaking Changes / 关联 Issue]
```

### 3.2 Type 类型定义

| Type | 说明 | 示例 | 允许的 Agent |
|------|------|------|--------------|
| `feat` | 新功能 | `feat(auth): add OAuth2 login` | FE, BE, DB |
| `fix` | Bug修复 | `fix(api): resolve null pointer error` | FE, BE, DB |
| `docs` | 文档更新 | `docs(api): update API documentation` | ALL |
| `style` | 代码格式 | `style: format code with prettier` | FE, BE |
| `refactor` | 重构 | `refactor(auth): simplify token validation` | FE, BE, DB |
| `perf` | 性能优化 | `perf(db): optimize query performance` | BE, DB |
| `test` | 测试相关 | `test(auth): add unit tests for login` | QA, FE, BE |
| `chore` | 构建/工具 | `chore: update dependencies` | DEVOPS |
| `ci` | CI配置 | `ci: add security scan workflow` | DEVOPS |
| `revert` | 回滚提交 | `revert: revert commit abc123` | DEVOPS, CR |

### 3.3 Scope 范围定义

| Scope | 说明 | 适用模块 |
|-------|------|----------|
| `auth` | 认证授权模块 | 用户登录、权限控制 |
| `api` | API接口 | RESTful/GraphQL接口 |
| `ui` | 用户界面 | 前端组件、页面 |
| `db` | 数据库 | 数据库结构、迁移 |
| `config` | 配置相关 | 系统配置、环境变量 |
| `deploy` | 部署相关 | CI/CD、基础设施 |
| `docs` | 文档相关 | 所有文档 |
| `agent` | 智能体相关 | Agent配置、通信 |

### 3.4 提交信息模板

#### 3.4.1 功能开发提交

```
feat(<scope>): <简短描述>

<详细描述变更内容>

Changes:
- <变更点1>
- <变更点2>

Test: <测试说明>

Closes #<issue-number>
Co-authored-by: <Agent-ID> <<agent-email>@macds>
```

#### 3.4.2 Bug修复提交

```
fix(<scope>): <简短描述>

Problem: <问题描述>
Solution: <解决方案>

Root Cause: <根本原因分析>

Test: <验证方法>

Fixes #<issue-number>
Co-authored-by: <Agent-ID> <<agent-email>@macds>
```

#### 3.4.3 紧急修复提交

```
hotfix(<version>): <简短描述>

Impact: <影响范围>
Risk: <风险评估>
Rollback: <回滚方案>

Fixes #<issue-number>
Reviewed-by: <reviewer>
Co-authored-by: <Agent-ID> <<agent-email>@macds>
```

### 3.5 提交信息检查规则

```yaml
commitlint:
  rules:
    type-enum:
      - 2
      - always
      - [feat, fix, docs, style, refactor, perf, test, chore, ci, revert]
    type-case:
      - 2
      - always
      - lower-case
    type-empty:
      - 2
      - never
    scope-case:
      - 2
      - always
      - lower-case
    subject-empty:
      - 2
      - never
    subject-full-stop:
      - 2
      - never
      - .
    header-max-length:
      - 2
      - always
      - 72
    body-leading-blank:
      - 2
      - always
    footer-leading-blank:
      - 2
      - always
```

---

## 4. 各角色 Git 操作规范

### 4.1 PA-Agent（产品需求分析师）

#### 允许的操作
- ✅ 创建和更新 `docs/requirements/` 目录下的文档
- ✅ 提交 PRD 文档、用户故事等需求相关文件
- ✅ 在 `develop` 分支上创建文档分支

#### 禁止的操作
- ❌ 修改源代码文件
- ❌ 修改配置文件
- ❌ 直接推送到 `main` 分支

#### 提交示例

```bash
# 创建文档分支
git checkout -b docs/prd-user-authentication

# 提交文档
git add docs/requirements/prd-user-auth.md
git commit -m "docs(requirements): add user authentication PRD

Add complete PRD for user authentication feature including:
- Login/Logout flow
- OAuth2 integration
- Session management

Closes #101
Co-authored-by: PA-Agent <pa-agent@macds>"

# 推送并创建 PR
git push origin docs/prd-user-authentication
```

### 4.2 ARCH-Agent（系统架构师）

#### 允许的操作
- ✅ 创建和更新架构设计文档
- ✅ 创建和更新 ADR 文档
- ✅ 创建 `feature` 分支进行架构相关开发
- ✅ 审批架构相关的 PR
- ✅ 创建 `release` 分支

#### 禁止的操作
- ❌ 直接修改生产代码（除非是架构重构）
- ❌ 绕过 CR-Agent 直接合并到 `main`

#### 提交示例

```bash
# 创建架构文档分支
git checkout -b docs/architecture-microservices

# 提交架构文档
git add docs/architecture/microservices-design.md
git commit -m "docs(architecture): add microservices architecture design

Define microservices architecture including:
- Service boundaries
- Communication patterns
- Data consistency strategy

ADR: docs/decisions/ADR-002-microservices.md
Co-authored-by: ARCH-Agent <arch-agent@macds>"
```

### 4.3 FE-Agent（前端开发工程师）

#### 允许的操作
- ✅ 创建 `feature` 分支开发前端功能
- ✅ 修改 `src/frontend/` 目录下的文件
- ✅ 创建 `bugfix` 分支修复前端 Bug
- ✅ 更新前端文档和测试

#### 禁止的操作
- ❌ 修改后端代码
- ❌ 修改数据库相关文件
- ❌ 直接推送到 `main` 或 `develop`

#### 提交示例

```bash
# 创建功能分支
git checkout -b feature/101-user-auth-ui

# 开发完成后提交
git add src/frontend/components/Auth/
git commit -m "feat(ui): implement user authentication UI

Add login form and OAuth buttons with:
- Form validation
- Error handling
- Loading states

Test: npm run test:auth
Closes #101
Co-authored-by: FE-Agent <fe-agent@macds>"

# 推送并创建 PR
git push origin feature/101-user-auth-ui
```

### 4.4 BE-Agent（后端开发工程师）

#### 允许的操作
- ✅ 创建 `feature` 分支开发后端功能
- ✅ 修改 `src/backend/` 目录下的文件
- ✅ 创建 `bugfix` 分支修复后端 Bug
- ✅ 更新 API 文档

#### 禁止的操作
- ❌ 修改前端代码
- ❌ 直接修改数据库 DDL（需与 DB-Agent 协调）
- ❌ 直接推送到 `main` 或 `develop`

#### 提交示例

```bash
# 创建功能分支
git checkout -b feature/101-user-auth-api

# 开发完成后提交
git add src/backend/api/auth/
git commit -m "feat(api): implement authentication API endpoints

Add REST API endpoints:
- POST /auth/login
- POST /auth/logout
- POST /auth/refresh

Test: pytest tests/api/test_auth.py
Closes #101
Co-authored-by: BE-Agent <be-agent@macds>"
```

### 4.5 DB-Agent（数据库专家）

#### 允许的操作
- ✅ 创建数据库迁移脚本
- ✅ 更新数据库设计文档
- ✅ 创建索引优化方案
- ✅ 修改 `migrations/` 目录下的文件

#### 禁止的操作
- ❌ 直接执行 DDL（需通过迁移脚本）
- ❌ 修改业务代码
- ❌ 在生产环境执行未经审批的迁移

#### 提交示例

```bash
# 创建迁移分支
git checkout -b feature/101-user-table-migration

# 提交迁移脚本
git add migrations/001_create_users_table.sql
git commit -m "feat(db): add users table migration

Create users table with:
- UUID primary key
- Email unique constraint
- Password hash column
- Created/Updated timestamps

Rollback: migrations/001_create_users_table_rollback.sql
Co-authored-by: DB-Agent <db-agent@macds>"
```

### 4.6 QA-Agent（测试工程师）

#### 允许的操作
- ✅ 创建和更新测试用例
- ✅ 添加测试代码
- ✅ 更新测试报告
- ✅ 创建 `bugfix` 分支（仅测试代码）

#### 禁止的操作
- ❌ 修改业务代码
- ❌ 修改配置文件
- ❌ 直接合并 PR

#### 提交示例

```bash
# 创建测试分支
git checkout -b test/101-auth-integration-tests

# 提交测试代码
git add tests/integration/test_auth_flow.py
git commit -m "test(auth): add integration tests for auth flow

Add test cases:
- TC-001: Login with valid credentials
- TC-002: Login with invalid credentials
- TC-003: Token refresh flow
- TC-004: Logout flow

Coverage: 95%
Co-authored-by: QA-Agent <qa-agent@macds>"
```

### 4.7 DEVOPS-Agent（DevOps工程师）

#### 允许的操作
- ✅ 创建和更新 CI/CD 配置
- ✅ 创建和更新基础设施代码
- ✅ 创建 `hotfix` 分支
- ✅ 创建 `release` 分支
- ✅ 执行生产部署

#### 禁止的操作
- ❌ 修改业务代码逻辑
- ❌ 绕过审批流程部署

#### 提交示例

```bash
# 创建 CI 配置分支
git checkout -b ci/add-security-scan

# 提交 CI 配置
git add .github/workflows/security-scan.yml
git commit -m "ci: add security scan workflow

Add automated security scanning:
- Dependency vulnerability check
- SAST analysis
- Container image scan

Trigger: On PR to main/develop
Co-authored-by: DEVOPS-Agent <devops-agent@macds>"
```

### 4.8 CR-Agent（代码审查员）

#### 允许的操作
- ✅ 审查和评论 PR
- ✅ 批准或拒绝 PR
- ✅ 创建审查报告
- ✅ 提交审查相关文档

#### 禁止的操作
- ❌ 直接修改代码
- ❌ 直接合并 PR（需等待审批人数达标）
- ❌ 创建功能分支

#### 审查报告示例

```markdown
## 代码审查报告

**PR**: #102 - feat(auth): add OAuth2 login
**审查人**: CR-Agent
**审查时间**: 2026-02-28T10:30:00Z

### 审查结果: ⚠️ 需要修改

### 发现问题

| 级别 | 文件 | 行号 | 问题描述 |
|------|------|------|----------|
| Critical | auth.py | 45 | 密码明文存储，需使用 bcrypt 加密 |
| Major | auth.py | 78 | 缺少 Token 过期处理 |
| Minor | auth.py | 12 | 建议添加类型注解 |

### 改进建议

1. 使用 `bcrypt.hashpw()` 替代明文存储
2. 添加 Token 刷新机制
3. 补充单元测试覆盖异常场景

### 审查标准
- [x] 代码风格检查通过
- [ ] 安全漏洞检查通过 ❌
- [x] 测试覆盖率达标 (87%)
- [ ] 性能基准测试通过 ❌

Co-authored-by: CR-Agent <cr-agent@macds>
```

---

## 5. 提交前检查清单

### 5.1 通用检查项

每个智能体在提交前必须完成以下检查：

```yaml
pre_commit_checklist:
  code_quality:
    - 代码风格检查通过 (ESLint/Prettier/Black)
    - 无 TypeScript/类型检查错误
    - 无明显的代码异味
  
  testing:
    - 单元测试全部通过
    - 新增代码有对应测试
    - 测试覆盖率达标
  
  documentation:
    - 新增功能有文档说明
    - API 变更有文档更新
    - README 更新（如有必要）
  
  security:
    - 无敏感信息泄露（密钥、密码等）
    - 无已知安全漏洞
    - 依赖版本安全
  
  git:
    - 提交信息格式正确
    - 关联正确的 Issue
    - 分支名称符合规范
```

### 5.2 角色特定检查项

| 角色 | 额外检查项 |
|------|-----------|
| FE-Agent | Lighthouse 评分 ≥ 90、无 console.log 残留 |
| BE-Agent | API 响应时间达标、数据库查询优化 |
| DB-Agent | 迁移脚本可回滚、索引方案评审通过 |
| QA-Agent | 测试用例覆盖边界场景、性能测试通过 |
| DEVOPS-Agent | 部署脚本验证通过、监控告警配置完成 |

---

## 6. 提交后验证流程

### 6.1 CI 流水线检查

```
代码推送 / PR 创建
    ↓
┌─────────────────────────────────────────────────────┐
│                    CI Pipeline                       │
├─────────────────────────────────────────────────────┤
│  Stage 1: Code Quality                              │
│  ├── 代码风格检查 (ESLint/Prettier/Black)           │
│  ├── 类型检查 (TypeScript/mypy)                     │
│  └── 静态分析 (SonarQube)                           │
│      ↓ (失败则阻断)                                  │
│  Stage 2: Testing                                   │
│  ├── 单元测试                                       │
│  ├── 集成测试                                       │
│  └── 覆盖率检查 (≥ 85%)                             │
│      ↓ (失败则阻断)                                  │
│  Stage 3: Security                                  │
│  ├── 依赖漏洞扫描 (Snyk)                            │
│  ├── 敏感信息检测 (git-secrets)                     │
│  └── SAST 分析                                      │
│      ↓ (高危漏洞阻断)                                │
│  Stage 4: Build                                     │
│  ├── 编译构建                                       │
│  └── Docker 镜像构建                                │
│      ↓                                              │
│  ✅ CI 通过，可进行代码审查                          │
└─────────────────────────────────────────────────────┘
```

### 6.2 PR 合并条件

```yaml
merge_requirements:
  ci_status:
    - build: passed
    - test: passed
    - security-scan: passed
    - coverage: ">= 85%"
  
  code_review:
    min_approvals: 1
    required_reviewers: []
    blocking_reviewers: []
  
  branch_protection:
    target_branch:
      - main: 2 approvals
      - develop: 1 approval
      - release: 1 approval
  
  additional_checks:
    - no_conflicts: true
    - up_to_date: true
    - linked_issue: true
```

---

## 7. 错误处理与回滚机制

### 7.1 提交失败处理

| 错误类型 | 处理方式 | 责任 Agent |
|----------|----------|------------|
| 代码风格检查失败 | 自动格式化后重新提交 | 开发 Agent |
| 单元测试失败 | 修复代码后重新提交 | 开发 Agent |
| 安全扫描失败 | 修复漏洞或申请豁免 | 开发 Agent + CR-Agent |
| 合并冲突 | 解决冲突后重新提交 | 提交方 Agent |
| CI 超时 | 检查并优化 CI 配置 | DEVOPS-Agent |

### 7.2 回滚操作规范

#### 7.2.1 开发环境回滚

```bash
# 回滚到上一个提交
git revert HEAD

# 回滚到指定提交
git revert <commit-hash>

# 强制回滚（谨慎使用）
git reset --hard <commit-hash>
git push --force-with-lease
```

#### 7.2.2 生产环境回滚

```yaml
production_rollback:
  trigger:
    - P0 级别故障
    - 安全漏洞紧急修复
    - 数据一致性问题
  
  procedure:
    1. 通知所有相关 Agent
    2. 创建回滚 Issue
    3. 执行回滚操作
    4. 验证回滚结果
    5. 编写故障报告
  
  approval:
    required: true
    approvers: ["tech-lead", "devops-lead"]
  
  time_limit: 30min
```

### 7.3 回滚提交格式

```
revert: <原提交标题>

This reverts commit <原提交hash>.

Reason for revert:
<回滚原因>

Impact:
<影响范围>

Rollback plan:
<回滚计划>

Reviewed-by: <审批人>
Co-authored-by: <Agent-ID> <<agent-email>@macds>
```

---

## 8. 操作日志记录

### 8.1 日志记录要求

每次 Git 操作必须在操作日志中记录：

```markdown
## 操作记录 #<YYYY-MM-DD-序号>

- **操作时间**：YYYY-MM-DDTHH:mm:ssZ
- **操作人**：<Agent-ID>
- **操作类型**：创建 / 修改 / 删除 / 合并 / 部署 / 回滚
- **操作对象**：<文件路径或分支名称>
- **操作内容**：<详细描述>
- **操作目的**：<业务背景>
- **关联任务**：<Issue/Story/Task 编号>
- **操作结果**：✅ 成功 / ❌ 失败
- **影响范围**：<受影响的模块或系统>
```

### 8.2 日志存储位置

```
docs/operation-logs/
├── 2026-02/
│   ├── 20260228.md
│   └── ...
├── 2026-03/
│   └── ...
```

---

## 9. 安全审计

### 9.1 敏感操作清单

| 操作类型 | 审批要求 | 审计保留 |
|----------|----------|----------|
| 合并到 main | 2人审批 + CI通过 | 永久 |
| 生产部署 | 技术负责人审批 | 永久 |
| 数据库迁移 | DBA审批 | 永久 |
| 密钥/凭证访问 | 管理员审批 + MFA | 永久 |
| 强制推送 | 禁止 | - |

### 9.2 审计日志格式

```json
{
  "audit_id": "AUDIT-YYYYMMDD-序号",
  "timestamp": "YYYY-MM-DDTHH:mm:ssZ",
  "actor": {
    "type": "AGENT",
    "id": "<Agent-ID>",
    "session_id": "<session-uuid>"
  },
  "action": {
    "type": "CODE_COMMIT | PR_MERGE | DEPLOY | ROLLBACK",
    "resource": "<文件或分支路径>",
    "operation": "CREATE | MODIFY | DELETE"
  },
  "context": {
    "task_id": "<Task-ID>",
    "branch": "<分支名称>",
    "approved_by": "<审批人>"
  },
  "result": {
    "status": "SUCCESS | FAILURE",
    "details": "<详情>"
  },
  "security_flags": [],
  "retention_period": "365d"
}
```

---

## 10. 附录

### 10.1 Git 命令速查表

```bash
# 创建分支
git checkout -b <branch-type>/<issue-id>-<description>

# 提交代码
git add <files>
git commit -m "<type>(<scope>): <subject>"

# 推送分支
git push origin <branch-name>

# 创建 PR
gh pr create --title "<title>" --body "<description>"

# 合并 PR
gh pr merge <pr-number> --squash

# 回滚提交
git revert <commit-hash>

# 查看日志
git log --oneline --graph --all
```

### 10.2 常见问题处理

| 问题 | 解决方案 |
|------|----------|
| 提交信息格式错误 | 使用 `git commit --amend` 修改 |
| 提交到错误分支 | `git cherry-pick` 到正确分支 |
| 合并冲突 | 手动解决冲突后重新提交 |
| 敏感信息泄露 | 立即通知安全团队，使用 `git filter-branch` 清理 |

---

*Git 提交机制规范 v1.0.0 | MACDS 内部文档*
