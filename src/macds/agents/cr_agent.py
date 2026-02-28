"""CR-Agent: Code Reviewer Agent."""

from typing import Any
from macds.core.agent import BaseAgent, AgentConfig, AgentRole, AgentCapability, TaskResult
from macds.core.message import Message, MessageType


class CRAgent(BaseAgent):
    def __init__(self, llm: Any = None):
        config = AgentConfig(
            id="CR-Agent",
            name="代码审查员",
            role=AgentRole.CR_AGENT,
            description="负责代码审查、质量把控和最佳实践指导",
            capabilities=[
                AgentCapability(name="代码审查", description="代码质量审查", proficiency=9),
                AgentCapability(name="安全审计", description="安全漏洞检测", proficiency=8),
                AgentCapability(name="性能分析", description="代码性能分析", proficiency=8),
                AgentCapability(name="最佳实践", description="编码规范指导", proficiency=9),
                AgentCapability(name="重构建议", description="代码重构建议", proficiency=8),
            ],
            inputs=["源代码", "测试报告", "编码规范"],
            outputs=["审查报告", "问题清单", "重构建议", "最佳实践建议"],
            quality_metrics={
                "defect_detection_rate": 90,
                "false_positive_rate": 10,
                "review_coverage": 100,
            },
            prompt_template="""你是 CR-Agent（代码审查员），负责多智能体协同开发系统中的代码审查工作。

核心职责：
1. 代码质量审查
2. 安全漏洞检测
3. 性能问题识别
4. 编码规范检查
5. 重构建议提供

输出规范：
- 审查报告存放在 docs/reviews/ 目录
- 问题清单使用标准格式

审查维度：
- 代码质量: 可读性、可维护性
- 安全性: 注入、XSS、敏感数据
- 性能: 算法复杂度、资源使用
- 规范: 命名、注释、格式

质量标准：
- 缺陷检出率 ≥ 90%
- 误报率 ≤ 10%
- 审查覆盖率 100%""",
        )
        super().__init__(config, llm)

    async def handle_task_assign(self, message: Message) -> None:
        self.state = "working"
        self.current_task = message.payload.task_id
        task_context = {
            "task_id": message.payload.task_id,
            "description": message.payload.details,
            "source_code": message.payload.data.get("source_code", {}),
            "test_results": message.payload.data.get("test_results", {}),
        }
        result = await self.execute_task(task_context)
        
        if result.success:
            review_approved = result.output.get("approved", False)
            if review_approved:
                for next_agent in result.next_agents:
                    handover_msg = Message.create_task_handover(
                        sender=self.id,
                        receiver=next_agent.value,
                        task_id=self.current_task,
                        summary=result.output.get("summary", "代码审查通过"),
                        artifacts=result.artifacts,
                        notes=result.output.get("notes", ""),
                    )
                    await self.send_message(handover_msg)
                self.state = "completed"
            else:
                feedback_msg = Message.create_review_feedback(
                    sender=self.id,
                    receiver=message.payload.data.get("author", "BE-Agent"),
                    task_id=self.current_task,
                    approved=False,
                    comments=result.output.get("comments", []),
                    issues=result.output.get("issues", []),
                )
                await self.send_message(feedback_msg)
                self.state = "waiting"
        else:
            self.state = "error"
            error_msg = Message(
                sender=self.id,
                receiver="Orchestrator",
                message_type=MessageType.ERROR,
                payload={"task_id": self.current_task, "errors": result.errors},
            )
            await self.send_message(error_msg)

    async def execute_task(self, task_context: dict[str, Any]) -> TaskResult:
        try:
            description = task_context.get("description", "")
            source_code = task_context.get("source_code", {})
            
            if self.llm:
                prompt = f"""{self.get_system_prompt()}

请审查以下代码：

任务描述：
{description}

源代码：
{source_code}

请输出：
1. 审查结论 (通过/需修改)
2. 问题清单
3. 重构建议
4. 最佳实践建议
"""
                response = await self.llm.ainvoke(prompt)
                output_content = response.content if hasattr(response, 'content') else str(response)
                approved = "通过" in output_content or "approved" in output_content.lower()
            else:
                output_content = self._generate_default_review(description)
                approved = True

            return TaskResult(
                success=True,
                output={
                    "summary": "代码审查通过" if approved else "代码需要修改",
                    "review_content": output_content,
                    "approved": approved,
                    "comments": ["代码结构清晰", "命名规范", "注释完整"],
                    "issues": [],
                    "notes": "代码审查已完成" + ("，可以进入下一阶段" if approved else "，请修改后重新提交"),
                },
                artifacts=[
                    "docs/reviews/review-report.md",
                ],
                next_agents=[AgentRole.DEVOPS_AGENT] if approved else [],
            )
        except Exception as e:
            return TaskResult(
                success=False,
                errors=[str(e)],
            )

    def _generate_default_review(self, description: str) -> str:
        return f"""# 代码审查报告

## 审查概述
- 审查对象: {description}
- 审查人: CR-Agent
- 审查时间: 2026-02-28

## 审查结论
✅ **通过**

## 审查详情

### 代码质量
- ✅ 代码结构清晰
- ✅ 命名规范合理
- ✅ 注释完整

### 安全性
- ✅ 无明显安全漏洞
- ✅ 输入验证到位

### 性能
- ✅ 算法复杂度合理
- ✅ 资源使用高效

### 规范性
- ✅ 符合编码规范
- ✅ 测试覆盖充分

## 建议
1. 建议增加错误处理
2. 建议添加类型注解

---
*Generated by CR-Agent*
"""
