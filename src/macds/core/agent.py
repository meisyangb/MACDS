"""Base Agent implementation for MACDS."""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field

from macds.core.message import Message, MessageType


class AgentRole(str, Enum):
    PA_AGENT = "PA-Agent"
    ARCH_AGENT = "ARCH-Agent"
    FE_AGENT = "FE-Agent"
    BE_AGENT = "BE-Agent"
    DB_AGENT = "DB-Agent"
    QA_AGENT = "QA-Agent"
    DEVOPS_AGENT = "DEVOPS-Agent"
    CR_AGENT = "CR-Agent"


class AgentState(str, Enum):
    INIT = "init"
    IDLE = "idle"
    WORKING = "working"
    WAITING = "waiting"
    ERROR = "error"
    COMPLETED = "completed"


class AgentCapability(BaseModel):
    name: str
    description: str
    proficiency: int = Field(ge=1, le=10, default=5)


class AgentConfig(BaseModel):
    id: str
    name: str
    role: AgentRole
    description: str
    capabilities: list[AgentCapability] = []
    inputs: list[str] = []
    outputs: list[str] = []
    quality_metrics: dict[str, Any] = {}
    prompt_template: str = ""


class TaskResult(BaseModel):
    success: bool
    output: dict[str, Any] = {}
    artifacts: list[str] = []
    errors: list[str] = []
    warnings: list[str] = []
    next_agents: list[AgentRole] = []
    metadata: dict[str, Any] = {}


class BaseAgent(ABC):
    def __init__(self, config: AgentConfig, llm: Any = None):
        self.config = config
        self.llm = llm
        self.state = AgentState.INIT
        self.current_task: Optional[str] = None
        self.memory: list[Message] = []
        self.created_at = datetime.now()
        self._message_handler: Any = None

    @property
    def id(self) -> str:
        return self.config.id

    @property
    def role(self) -> AgentRole:
        return self.config.role

    @property
    def name(self) -> str:
        return self.config.name

    def set_message_handler(self, handler: Any) -> None:
        self._message_handler = handler

    async def send_message(self, message: Message) -> None:
        if self._message_handler:
            await self._message_handler.send(message)

    async def receive_message(self, message: Message) -> None:
        self.memory.append(message)
        await self.process_message(message)

    async def process_message(self, message: Message) -> None:
        if message.message_type == MessageType.TASK_ASSIGN:
            await self.handle_task_assign(message)
        elif message.message_type == MessageType.TASK_UPDATE:
            await self.handle_task_update(message)
        elif message.message_type == MessageType.QUESTION_ASK:
            await self.handle_question(message)
        elif message.message_type == MessageType.ANSWER_PROVIDE:
            await self.handle_answer(message)
        elif message.message_type == MessageType.REVIEW_REQUEST:
            await self.handle_review_request(message)
        elif message.message_type == MessageType.REVIEW_FEEDBACK:
            await self.handle_review_feedback(message)
        elif message.message_type == MessageType.BLOCK_NOTIFY:
            await self.handle_block(message)
        elif message.message_type == MessageType.ALERT_NOTIFY:
            await self.handle_alert(message)

    @abstractmethod
    async def handle_task_assign(self, message: Message) -> None:
        pass

    @abstractmethod
    async def execute_task(self, task_context: dict[str, Any]) -> TaskResult:
        pass

    async def handle_task_update(self, message: Message) -> None:
        pass

    async def handle_question(self, message: Message) -> None:
        pass

    async def handle_answer(self, message: Message) -> None:
        pass

    async def handle_review_request(self, message: Message) -> None:
        pass

    async def handle_review_feedback(self, message: Message) -> None:
        pass

    async def handle_block(self, message: Message) -> None:
        self.state = AgentState.WAITING

    async def handle_alert(self, message: Message) -> None:
        pass

    def get_system_prompt(self) -> str:
        return self.config.prompt_template

    def get_context(self) -> dict[str, Any]:
        return {
            "agent_id": self.id,
            "agent_role": self.role.value,
            "agent_name": self.name,
            "state": self.state.value,
            "current_task": self.current_task,
            "memory_size": len(self.memory),
        }

    def clear_memory(self) -> None:
        self.memory = []

    def compress_memory(self, keep_last_n: int = 20) -> None:
        if len(self.memory) > keep_last_n:
            important_messages = [
                m for m in self.memory
                if m.message_type in [
                    MessageType.TASK_ASSIGN,
                    MessageType.TASK_HANDOVER,
                    MessageType.DECISION_MADE,
                ]
            ]
            recent_messages = self.memory[-keep_last_n:]
            self.memory = list(set(important_messages + recent_messages))

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.id} role={self.role.value} state={self.state.value}>"
