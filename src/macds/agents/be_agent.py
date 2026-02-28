"""BE-Agent: Backend Developer Agent."""

from typing import Any
from macds.core.agent import BaseAgent, AgentConfig, AgentRole, AgentCapability, TaskResult
from macds.core.message import Message


class BEAgent(BaseAgent):
    def __init__(self, llm: Any = None):
        config = AgentConfig(
            id="be-agent-004",
            name="后端开发工程师",
            role=AgentRole.BE_AGENT,
            description="实现业务逻辑、数据处理和API接口，确保系统性能和稳定性",
            capabilities=[
                AgentCapability(name="Python/Node.js", description="后端语言开发", proficiency=9),
                AgentCapability(name="API设计", description="RESTful/GraphQL API设计", proficiency=9),
                AgentCapability(name="数据库优化", description="数据库查询优化", proficiency=8),
                AgentCapability(name="缓存策略", description="Redis缓存设计", proficiency=8),
            ],
            outputs=["后端源代码", "API文档", "数据库迁移脚本", "集成测试"],
            prompt_template=self._get_prompt_template(),
        )
        super().__init__(config, llm)

    @staticmethod
    def _get_prompt_template() -> str:
        return """你是 BE-Agent（后端开发工程师），负责多智能体协同开发系统中的后端开发工作。

核心职责：
1. 实现业务逻辑
2. 开发API接口
3. 数据处理与存储
4. 编写集成测试
5. 性能优化

输出规范：
- 源代码存放在 src/backend/ 目录
- API文档存放在 docs/api/ 目录
- 迁移脚本存放在 migrations/ 目录

技术栈：
- 语言: Python 3.11+ / Node.js 18+
- 框架: FastAPI / Express.js
- ORM: SQLAlchemy / Prisma
- 缓存: Redis
- 消息队列: RabbitMQ

质量标准：
- API响应时间P99 ≤ 200ms
- 代码覆盖率 ≥ 85%
- 无高危安全漏洞"""

    async def handle_task_assign(self, message: Message) -> None:
        self.state = self.state.WORKING
        self.current_task = message.payload.task_id
        
        task_result = await self.execute_task({
            "task_id": message.payload.task_id,
            "description": message.payload.summary,
            "architecture": message.payload.data.get("architecture"),
        })
        
        if task_result.success:
            await self.send_message(Message.create_review_request(
                sender=self.id,
                receiver="CR-Agent",
                task_id=message.payload.task_id,
                artifacts=task_result.artifacts,
                details=task_result.output.get("summary", ""),
            ))
            self.state = self.state.COMPLETED
        else:
            self.state = self.state.ERROR

    async def execute_task(self, task_context: dict[str, Any]) -> TaskResult:
        description = task_context.get("description", "")
        
        if self.llm:
            response = await self._develop_with_llm(description)
        else:
            response = await self._develop_without_llm(description)
        
        return TaskResult(
            success=True,
            output=response,
            artifacts=response.get("artifacts", []),
            next_agents=[AgentRole.CR_AGENT],
        )

    async def _develop_with_llm(self, description: str) -> dict[str, Any]:
        prompt = f"""根据以下描述，生成后端代码：

{description}

请输出：
1. API接口代码
2. 业务逻辑代码
3. 数据模型
4. 测试代码
"""
        response = await self.llm.ainvoke(prompt)
        return {
            "summary": "后端开发完成",
            "code": response.content,
            "artifacts": ["src/backend/"],
        }

    async def _develop_without_llm(self, description: str) -> dict[str, Any]:
        return {
            "summary": "后端开发完成（无LLM模式）",
            "notes": "需要配置LLM生成代码",
            "artifacts": [],
        }
