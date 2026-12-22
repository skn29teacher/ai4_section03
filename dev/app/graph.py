from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from .nodes import finalize, human_review, reviewer, rewriter, writer
from .schemas import NextNode
from .state import ReviewState


def route(state: ReviewState) -> NextNode:
    return state["review_history"][-1]["next_node"]


builder = StateGraph(ReviewState)
builder.add_node("writer", writer)
builder.add_node("reviewer", reviewer)
builder.add_node("rewriter", rewriter)
builder.add_node("human_review", human_review)
builder.add_node("finalize", finalize)
builder.add_edge(START, "writer")
builder.add_edge("writer", "reviewer")
builder.add_conditional_edges("reviewer", route, ["finalize", "rewriter", "human_review"])
builder.add_edge("rewriter", "reviewer")
builder.add_edge("human_review", "finalize")
builder.add_edge("finalize", END)

graph = builder.compile(checkpointer=InMemorySaver())


def config_for(request_id: str):
    return {"configurable": {"thread_id": request_id}}
