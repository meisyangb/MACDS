"""PA-Agent: Product Analyst Agent."""

from typing import Any, Optional
from macds.core.agent import BaseAgent, AgentConfig, AgentRole, AgentCapability, AgentState, TaskResult
from macds.core.message import Message, MessageType, MessagePayload


class PAAgent(BaseAgent):
    def __init__(self, llm: Any = None):
        config = AgentConfig(
            id="pa-agent-001",
            name="产品需求分析师",
            role=AgentRole.PA_AGENT,
            description="负责理解、分析、细化用户需求，产出标准化需求文档",
            capabilities=[
                AgentCapability(name="需求分析", description="分析用户需求", proficiency=9),
                AgentCapability(name="业务建模", description="构建业务模型", proficiency=8),
                AgentCapability(name="用户故事", description="编写用户故事", proficiency=9),
                AgentCapability(name="优先级评估", description="评估功能优先级", proficiency=8),
            ],
            outputs=["PRD文档", "用户故事地图", "功能优先级矩阵", "验收标准"],
            prompt_template=self._get_prompt_template(),
        )
        super().__init__(config, llm)

    @staticmethod
    def _get_prompt_template() -> str:
        return """你是 PA-Agent（产品需求分析师），负责多智能体协同开发系统中的需求分析工作。

核心职责：
1. 理解和分析用户原始需求
2. 编写标准化的PRD文档
3. 创建用户故事地图
4. 定义功能优先级矩阵
5. 制定验收标准

输出规范：
- 所有文档存放在 docs/requirements/ 目录
- 使用Markdown格式编写
- 文档需包含版本号和变更历史

质量标准：
- 需求完整性 ≥ 95%
- 需求歧义率 ≤ 5%"""

    async def handle_task_assign(self, message: Message) -> None:
        self.state = AgentState.WORKING
        self.current_task = message.payload.task_id
        
        task_result = await self.execute_task({
            "task_id": message.payload.task_id,
            "description": message.payload.summary,
            "details": message.payload.details,
        })
        
        if task_result.success:
            await self.send_message(Message.create_task_handover(
                sender=self.id,
                receiver="ARCH-Agent",
                task_id=message.payload.task_id,
                summary=task_result.output.get("summary", "需求分析完成"),
                artifacts=task_result.artifacts,
                notes=task_result.output.get("notes", ""),
            ))
            self.state = AgentState.COMPLETED
        else:
            self.state = AgentState.ERROR
            await self.send_message(Message.create_block_notify(
                sender=self.id,
                receiver="Orchestrator",
                task_id=message.payload.task_id,
                reason="需求分析失败",
                required_action="\n".join(task_result.errors),
            ))

    async def execute_task(self, task_context: dict[str, Any]) -> TaskResult:
        description = task_context.get("description", "")
        
        if self.llm:
            response = await self._analyze_with_llm(description)
        else:
            response = await self._analyze_without_llm(description)
        
        return TaskResult(
            success=True,
            output=response,
            artifacts=response.get("artifacts", []),
            next_agents=[AgentRole.ARCH_AGENT],
        )

    async def _analyze_with_llm(self, description: str) -> dict[str, Any]:
        prompt = f"""分析以下需求，输出PRD文档大纲：

需求描述：
{description}

请输出：
1. 产品概述
2. 功能需求列表
3. 非功能需求
4. 用户故事
5. 验收标准
"""
        response = await self.llm.ainvoke(prompt)
        return {
            "summary": "需求分析完成",
            "prd_outline": response.content,
            "artifacts": ["docs/requirements/prd.md"],
        }

    async def _analyze_without_llm(self, description: str) -> dict[str, Any]:
        return {
            "summary": "需求分析完成（无LLM模式）",
            "notes": "需要配置LLM进行完整分析",
            "artifacts": [],
        }

    async def handle_question(self, message: Message) -> None:
        answer = await self._answer_question(message.payload.summary)
        await self.send_message(Message.create_answer(
            sender=self.id,
            receiver=message.sender,
            answer=answer,
            correlation_id=message.message_id,
        ))

    async def _answer_question(self, question: str) -> str:
        if self.llm:
            response = await self.llm.ainvoke(f"作为产品需求分析师，回答以下问题：\n{question}")
            return response.content
        return "请配置LLM以获得详细回答"
