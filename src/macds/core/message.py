"""Message protocol for MACDS."""

from enum import Enum
from typing import Any, Optional
from datetime import datetime
from uuid import uuid4
from pydantic import BaseModel, Field


class MessageType(str, Enum):
    TASK_ASSIGN = "TASK_ASSIGN"
    TASK_HANDOVER = "TASK_HANDOVER"
    TASK_UPDATE = "TASK_UPDATE"
    TASK_COMPLETE = "TASK_COMPLETE"
    REVIEW_REQUEST = "REVIEW_REQUEST"
    REVIEW_FEEDBACK = "REVIEW_FEEDBACK"
    BLOCK_NOTIFY = "BLOCK_NOTIFY"
    QUESTION_ASK = "QUESTION_ASK"
    ANSWER_PROVIDE = "ANSWER_PROVIDE"
    STATUS_SYNC = "STATUS_SYNC"
    DEPLOY_TRIGGER = "DEPLOY_TRIGGER"
    ALERT_NOTIFY = "ALERT_NOTIFY"
    DECISION_MADE = "DECISION_MADE"
    ERROR = "ERROR"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class TaskContext(BaseModel):
    task_id: str
    task_type: str
    description: str
    requirements: list[str] = []
    constraints: list[str] = []
    dependencies: list[str] = []
    acceptance_criteria: list[str] = []
    metadata: dict[str, Any] = {}


class MessagePayload(BaseModel):
    task_id: Optional[str] = None
    summary: str = ""
    details: str = ""
    artifacts: list[str] = []
    data: dict[str, Any] = {}
    notes: str = ""


class Message(BaseModel):
    message_id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    sender: str
    receiver: str
    message_type: MessageType
    priority: Priority = Priority.MEDIUM
    correlation_id: Optional[str] = None
    payload: MessagePayload = Field(default_factory=MessagePayload)
    metadata: dict[str, Any] = Field(default_factory=dict)

    class Config:
        use_enum_values = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "message_id": self.message_id,
            "timestamp": self.timestamp.isoformat(),
            "sender": self.sender,
            "receiver": self.receiver,
            "message_type": self.message_type.value,
            "priority": self.priority.value,
            "correlation_id": self.correlation_id,
            "payload": self.payload.model_dump(),
            "metadata": self.metadata,
        }

    @classmethod
    def create_task_assign(
        cls,
        sender: str,
        receiver: str,
        task_id: str,
        summary: str,
        details: str = "",
        priority: Priority = Priority.MEDIUM,
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.TASK_ASSIGN,
            priority=priority,
            payload=MessagePayload(
                task_id=task_id,
                summary=summary,
                details=details,
            ),
        )

    @classmethod
    def create_task_handover(
        cls,
        sender: str,
        receiver: str,
        task_id: str,
        summary: str,
        artifacts: list[str],
        notes: str = "",
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.TASK_HANDOVER,
            payload=MessagePayload(
                task_id=task_id,
                summary=summary,
                artifacts=artifacts,
                notes=notes,
            ),
        )

    @classmethod
    def create_review_request(
        cls,
        sender: str,
        receiver: str,
        task_id: str,
        artifacts: list[str],
        details: str = "",
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.REVIEW_REQUEST,
            payload=MessagePayload(
                task_id=task_id,
                summary="Code review requested",
                details=details,
                artifacts=artifacts,
            ),
        )

    @classmethod
    def create_review_feedback(
        cls,
        sender: str,
        receiver: str,
        task_id: str,
        approved: bool,
        comments: list[str],
        issues: list[dict[str, Any]] = [],
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.REVIEW_FEEDBACK,
            payload=MessagePayload(
                task_id=task_id,
                summary="Approved" if approved else "Changes requested",
                details="\n".join(comments),
                data={"approved": approved, "issues": issues},
            ),
        )

    @classmethod
    def create_block_notify(
        cls,
        sender: str,
        receiver: str,
        task_id: str,
        reason: str,
        required_action: str,
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.BLOCK_NOTIFY,
            priority=Priority.HIGH,
            payload=MessagePayload(
                task_id=task_id,
                summary=f"Blocked: {reason}",
                details=required_action,
            ),
        )

    @classmethod
    def create_question(
        cls,
        sender: str,
        receiver: str,
        question: str,
        context: str = "",
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.QUESTION_ASK,
            payload=MessagePayload(
                summary=question,
                details=context,
            ),
        )

    @classmethod
    def create_answer(
        cls,
        sender: str,
        receiver: str,
        answer: str,
        correlation_id: str,
    ) -> "Message":
        return cls(
            sender=sender,
            receiver=receiver,
            message_type=MessageType.ANSWER_PROVIDE,
            correlation_id=correlation_id,
            payload=MessagePayload(summary=answer),
        )
