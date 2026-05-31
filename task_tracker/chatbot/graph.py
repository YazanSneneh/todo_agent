from typing import Any

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from app.services.task_service import TaskService

from .schemas import ChatAgentState
from .nodes.intent_classifier import IntentClassifierNode
from .nodes.create_task import CreateTaskNode
from .nodes.update_task import UpdateTaskNode
from .nodes.delete_task import DeleteTaskNode
from .nodes.query_task import QueryTaskNode


class TaskGraph:
    """Intelligent class to handle user request related to task"""

    def __init__(self, data: dict) -> None:
        self.data = data
        self.task_service: TaskService = TaskService()

    async def process_message(self) -> dict[str, Any] | Any:
        """process message request and prepare response and send it to user"""

        state = self.initialize_state()
        final_state = await self.main_graph(state)  # this will be on a separate service file to manage it's complexity
        return final_state["response"]

    def initialize_state(self) -> ChatAgentState:
        """return state based on user input"""
        state = ChatAgentState(
            intent="unknown",
            message=[HumanMessage(content=self.data.get("message", ""))],
            task=None,
            task_id=self.data.get("task_id", None),
            response="",
        )
        return state

    async def main_graph(self, state: ChatAgentState) -> dict[str, Any] | Any:
        """process user input based on intent"""
        graph = StateGraph(ChatAgentState)
        agent_model = ChatOpenAI(name="gpt-4.5-nano", temperature=0)  # this will be moved

        graph.add_node("classify_intent", IntentClassifierNode(agent_model=agent_model))
        graph.add_node("handle_task_creation", CreateTaskNode(agent_model=agent_model, task_service=self.task_service))
        graph.add_node("handle_task_update", UpdateTaskNode(agent_model=agent_model, task_service=self.task_service))
        graph.add_node("handle_task_delete", DeleteTaskNode(task_service=self.task_service))
        graph.add_node("handle_task_query", QueryTaskNode(agent_model=agent_model, task_service=self.task_service))

        graph.add_edge(START, "classify_intent")
        graph.add_edge("handle_task_creation", END)
        graph.add_edge("handle_task_update", END)
        graph.add_edge("handle_task_delete", END)
        graph.add_edge("handle_task_query", END)

        graph.add_conditional_edges(
            "classify_intent",
            lambda state: state["intent"],
            {
                "create": "handle_task_creation",
                "update": "handle_task_update",
                "delete": "handle_task_delete",
                "query": "handle_task_query",
            },
        )

        agent = graph.compile()

        return await agent.ainvoke(state)
