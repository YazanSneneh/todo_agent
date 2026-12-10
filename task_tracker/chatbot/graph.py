from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from task_tracker.services.task_service import TaskService

from .nodes.create_task import CreateTaskNode
from .nodes.delete_task import DeleteTaskNode
from .nodes.intent_classifier import IntentClassifierNode
from .nodes.query_task import QueryTaskNode
from .nodes.update_task import UpdateTaskNode
from .schemas import ChatAgentState


async def handle_unknown(_: ChatAgentState) -> dict:
    return {"response": "I can create, update, delete or look up tasks. What do you need?"}


def build_graph(model: BaseChatModel, service: TaskService) -> CompiledStateGraph:
    """classify intent -> one handler per intent -> end"""
    handlers = {
        "create": CreateTaskNode(model, service),
        "update": UpdateTaskNode(model, service),
        "delete": DeleteTaskNode(service),
        "query": QueryTaskNode(model, service),
        "unknown": handle_unknown,
    }

    graph = StateGraph(ChatAgentState)
    graph.add_node("classify_intent", IntentClassifierNode(model))
    graph.add_edge(START, "classify_intent")
    for name, node in handlers.items():
        graph.add_node(name, node)
        graph.add_edge(name, END)
    graph.add_conditional_edges("classify_intent", lambda state: state["intent"], list(handlers))
    return graph.compile()
