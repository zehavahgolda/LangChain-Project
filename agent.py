import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

load_dotenv()

SYSTEM_PROMPT = """You are a research assistant. Search the web 3 times on different angles of the topic.
Present found sources in this exact format:
[1] Title: <title>
    URL: <url>
    Summary: <one sentence>
"""

llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
search_tool = TavilySearchResults(max_results=2)
tools = [search_tool]
llm_with_tools = llm.bind_tools(tools)
tool_node = ToolNode(tools)
checkpointer = MemorySaver()


def agent_node(state: MessagesState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


def should_continue(state: MessagesState):
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return "hitl"


def hitl_node(state: MessagesState):
    # Interrupt here — LangGraph will pause and wait for human input
    return {}


builder = StateGraph(MessagesState)
builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)
builder.add_node("hitl", hitl_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", should_continue, {"tools": "tools", "hitl": "hitl"})
builder.add_edge("tools", "agent")
builder.add_edge("hitl", END)

graph = builder.compile(checkpointer=checkpointer, interrupt_before=["hitl"])


def run_research(topic: str, thread_id: str) -> list[dict]:
    """Start research on a topic. Returns the agent's collected sources."""
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke(
        {"messages": [HumanMessage(content=f"Research this topic and collect sources: {topic}")]},
        config=config,
    )
    last_message = result["messages"][-1]
    return last_message.content


def resume_with_feedback(approved_sources: str, thread_id: str) -> str:
    """Resume the graph after HITL with user's approved sources."""
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke(
        {"messages": [HumanMessage(content=f"The user approved these sources:\n{approved_sources}\n\nPlease provide a comprehensive summary of the content from these approved sources.")]},
        config=config,
    )
    last_message = result["messages"][-1]
    return last_message.content
