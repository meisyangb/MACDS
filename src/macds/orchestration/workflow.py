"""LangGraph workflow definition for MACDS."""

from typing import TypedDict, Annotated, Any
from langgraph.graph import StateGraph, END

from macds.core.agent import AgentRole


class MACDSState(TypedDict):
    project_id: str
    current_phase: str
    requirements: str
    prd_document: str | None
    architecture_document: str | None
    database_design: str | None
    frontend_code: list[str]
    backend_code: list[str]
    test_results: dict[str, Any]
    review_status: str
    deployment_status: str
    messages: Annotated[list[str], "append_only"]
    errors: list[str]
    current_agent: str | None
    artifacts: list[str]


def create_macds_workflow() -> StateGraph:
    workflow = StateGraph(MACDSState)
    
    workflow.add_node("requirements_analysis", requirements_analysis_node)
    workflow.add_node("architecture_design", architecture_design_node)
    workflow.add_node("database_design", database_design_node)
    workflow.add_node("parallel_development", parallel_development_node)
    workflow.add_node("code_review", code_review_node)
    workflow.add_node("testing", testing_node)
    workflow.add_node("deployment", deployment_node)
    
    workflow.set_entry_point("requirements_analysis")
    
    workflow.add_edge("requirements_analysis", "architecture_design")
    workflow.add_edge("architecture_design", "database_design")
    workflow.add_edge("database_design", "parallel_development")
    workflow.add_edge("parallel_development", "code_review")
    
    workflow.add_conditional_edges(
        "code_review",
        should_proceed_after_review,
        {
            "approved": "testing",
            "rejected": "parallel_development",
        }
    )
    
    workflow.add_conditional_edges(
        "testing",
        should_proceed_after_testing,
        {
            "passed": "deployment",
            "failed": "parallel_development",
        }
    )
    
    workflow.add_edge("deployment", END)
    
    return workflow


async def requirements_analysis_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "requirements_analysis",
        "current_agent": AgentRole.PA_AGENT.value,
        "messages": state.get("messages", []) + ["PA-Agent: Starting requirements analysis"],
    }


async def architecture_design_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "architecture_design",
        "current_agent": AgentRole.ARCH_AGENT.value,
        "messages": state.get("messages", []) + ["ARCH-Agent: Starting architecture design"],
    }


async def database_design_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "database_design",
        "current_agent": AgentRole.DB_AGENT.value,
        "messages": state.get("messages", []) + ["DB-Agent: Starting database design"],
    }


async def parallel_development_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "parallel_development",
        "current_agent": "FE-Agent/BE-Agent",
        "messages": state.get("messages", []) + ["FE-Agent & BE-Agent: Starting parallel development"],
    }


async def code_review_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "code_review",
        "current_agent": AgentRole.CR_AGENT.value,
        "messages": state.get("messages", []) + ["CR-Agent: Starting code review"],
    }


async def testing_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "testing",
        "current_agent": AgentRole.QA_AGENT.value,
        "messages": state.get("messages", []) + ["QA-Agent: Starting testing"],
    }


async def deployment_node(state: MACDSState) -> dict[str, Any]:
    return {
        "current_phase": "deployment",
        "current_agent": AgentRole.DEVOPS_AGENT.value,
        "messages": state.get("messages", []) + ["DEVOPS-Agent: Starting deployment"],
    }


def should_proceed_after_review(state: MACDSState) -> str:
    review_status = state.get("review_status", "approved")
    return "approved" if review_status == "approved" else "rejected"


def should_proceed_after_testing(state: MACDSState) -> str:
    test_results = state.get("test_results", {})
    passed = test_results.get("passed", True)
    return "passed" if passed else "failed"


def compile_workflow():
    workflow = create_macds_workflow()
    return workflow.compile()
