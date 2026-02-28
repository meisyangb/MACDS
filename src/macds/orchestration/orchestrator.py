"""Orchestrator for MACDS - manages agent coordination and task dispatching."""

import asyncio
from typing import Any, Optional
from datetime import datetime
from uuid import uuid4
from enum import Enum

from pydantic import BaseModel, Field

from macds.core.agent import BaseAgent, AgentRole, AgentState
from macds.core.message import Message, MessageType, Priority
from macds.core.communication import CommunicationHub


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    title: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    priority: Priority = Priority.MEDIUM
    assigned_agent: Optional[AgentRole] = None
    dependencies: list[str] = []
    artifacts: list[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: dict[str, Any] = {}
    errors: list[str] = []


class Project(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    name: str
    description: str = ""
    status: str = "active"
    tasks: list[Task] = []
    created_at: datetime = Field(default_factory=datetime.now)


class Orchestrator:
    def __init__(self, llm: Any = None, config: Optional[dict] = None):
        self.llm = llm
        self.config = config or {}
        self.agents: dict[AgentRole, BaseAgent] = {}
        self.communication_hub = CommunicationHub()
        self.projects: dict[str, Project] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self._running = False
        self._max_concurrent_tasks = self.config.get("max_concurrent_tasks", 10)

    def register_agent(self, agent: BaseAgent) -> None:
        self.agents[agent.role] = agent
        agent.set_message_handler(self.communication_hub)
        self.communication_hub.register_agent(agent.id, agent.receive_message)

    def get_agent(self, role: AgentRole) -> Optional[BaseAgent]:
        return self.agents.get(role)

    def create_project(self, name: str, description: str = "") -> Project:
        project = Project(name=name, description=description)
        self.projects[project.id] = project
        return project

    def create_task(
        self,
        project_id: str,
        title: str,
        description: str,
        priority: Priority = Priority.MEDIUM,
        dependencies: Optional[list[str]] = None,
    ) -> Optional[Task]:
        if project_id not in self.projects:
            return None
        
        task = Task(
            title=title,
            description=description,
            priority=priority,
            dependencies=dependencies or [],
        )
        self.projects[project_id].tasks.append(task)
        return task

    def _determine_agent_for_task(self, task: Task) -> AgentRole:
        title_lower = task.title.lower()
        description_lower = task.description.lower()
        content = f"{title_lower} {description_lower}"
        
        if any(kw in content for kw in ["需求", "prd", "requirement", "产品"]):
            return AgentRole.PA_AGENT
        elif any(kw in content for kw in ["架构", "architecture", "设计", "design"]):
            return AgentRole.ARCH_AGENT
        elif any(kw in content for kw in ["前端", "frontend", "ui", "react", "vue"]):
            return AgentRole.FE_AGENT
        elif any(kw in content for kw in ["后端", "backend", "api", "server"]):
            return AgentRole.BE_AGENT
        elif any(kw in content for kw in ["数据库", "database", "sql", "db"]):
            return AgentRole.DB_AGENT
        elif any(kw in content for kw in ["测试", "test", "qa", "质量"]):
            return AgentRole.QA_AGENT
        elif any(kw in content for kw in ["部署", "deploy", "devops", "ci/cd"]):
            return AgentRole.DEVOPS_AGENT
        elif any(kw in content for kw in ["审查", "review", "代码审查"]):
            return AgentRole.CR_AGENT
        else:
            return AgentRole.PA_AGENT

    async def dispatch_task(self, task: Task, project: Project) -> None:
        if not task.assigned_agent:
            task.assigned_agent = self._determine_agent_for_task(task)
        
        agent = self.agents.get(task.assigned_agent)
        if not agent:
            task.status = TaskStatus.FAILED
            task.errors.append(f"Agent {task.assigned_agent} not found")
            return
        
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now()
        
        message = Message.create_task_assign(
            sender="Orchestrator",
            receiver=agent.id,
            task_id=task.id,
            summary=task.title,
            details=task.description,
            priority=task.priority,
        )
        message.payload.data["project_id"] = project.id
        
        await self.communication_hub.send(message)

    async def run_project(self, project_id: str, initial_requirement: str) -> dict[str, Any]:
        if project_id not in self.projects:
            return {"success": False, "error": "Project not found"}
        
        project = self.projects[project_id]
        
        initial_task = self.create_task(
            project_id=project_id,
            title="需求分析",
            description=initial_requirement,
            priority=Priority.HIGH,
        )
        
        if not initial_task:
            return {"success": False, "error": "Failed to create initial task"}
        
        await self.communication_hub.start()
        
        try:
            await self.dispatch_task(initial_task, project)
            
            max_wait = self.config.get("task_timeout", 3600)
            waited = 0
            interval = 5
            
            while waited < max_wait:
                await asyncio.sleep(interval)
                waited += interval
                
                all_completed = all(
                    t.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]
                    for t in project.tasks
                )
                if all_completed:
                    break
            
            return {
                "success": True,
                "project_id": project_id,
                "tasks": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "status": t.status.value,
                        "artifacts": t.artifacts,
                    }
                    for t in project.tasks
                ],
            }
        finally:
            await self.communication_hub.stop()

    def get_project_status(self, project_id: str) -> Optional[dict[str, Any]]:
        if project_id not in self.projects:
            return None
        
        project = self.projects[project_id]
        return {
            "id": project.id,
            "name": project.name,
            "status": project.status,
            "task_count": len(project.tasks),
            "completed_tasks": sum(
                1 for t in project.tasks if t.status == TaskStatus.COMPLETED
            ),
            "pending_tasks": sum(
                1 for t in project.tasks if t.status == TaskStatus.PENDING
            ),
            "running_tasks": sum(
                1 for t in project.tasks if t.status == TaskStatus.RUNNING
            ),
            "failed_tasks": sum(
                1 for t in project.tasks if t.status == TaskStatus.FAILED
            ),
        }

    def list_agents(self) -> list[dict[str, Any]]:
        return [
            {
                "id": agent.id,
                "name": agent.name,
                "role": agent.role.value,
                "state": agent.state.value,
            }
            for agent in self.agents.values()
        ]

    async def start(self) -> None:
        self._running = True
        await self.communication_hub.start()

    async def stop(self) -> None:
        self._running = False
        await self.communication_hub.stop()
