import operator
from typing import Annotated, List, TypedDict

from backend.agent.prompts import SYSTEM_PROMPT
from backend.rag.vector_store import get_collection
from backend.tools.availability_tool import check_availability
from backend.tools.booking_tool import book_appointment
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode


class AgentState(TypedDict):
    messages: Annotated[List, operator.add]


llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.1)
tools = [check_availability, book_appointment]
model = llm.bind_tools(tools)
tool_node = ToolNode(tools)
collection = get_collection()


def get_user_input(state):
    for msg in reversed(state["messages"]):
        if msg.type == "human":
            return msg.content.lower()
    return ""


def retrieve_faq(query: str):
    results = collection.query(query_texts=[query], n_results=3)
    relevant = [
        doc
        for doc, dist in zip(results["documents"][0], results["distances"][0])
        if dist < 0.38
    ]
    return "\n\n".join(relevant) if relevant else None


def should_use_tool(state):
    last_msg = state["messages"][-1]
    return "tools" if hasattr(last_msg, "tool_calls") and last_msg.tool_calls else END


def agent_logic(state):
    user_input = get_user_input(state)
    faq_keywords = [
        "insurance",
        "billing",
        "payment",
        "cards",
        "hours",
        "parking",
        "location",
        "document",
        "cancel",
        "mask",
        "bring",
        "prepare",
        "first visit",
        "covid",
    ]

    if any(k in user_input for k in faq_keywords):
        context = retrieve_faq(user_input)
        full_prompt = SYSTEM_PROMPT.format(
            context=context or "No specific context available.", question=user_input
        )
        response = llm.invoke([SystemMessage(content=full_prompt)])
        return {"messages": [AIMessage(content=response.content)]}

    response = model.invoke(state["messages"])
    return {"messages": [response]}


workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_logic)
workflow.add_node("tools", tool_node)
workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_use_tool, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")
app = workflow.compile()


def chat(user_message: str, history: list = None):
    if history is None:
        history = [
            {
                "role": "assistant",
                "content": "Hi! Welcome to A2Z Medical Clinic. How can I assist you today?",
            }
        ]

    messages = [
        SystemMessage(content="You are a warm receptionist at A2Z Medical Clinic.")
    ]
    for h in history:
        messages.append(
            HumanMessage(content=h["content"])
            if h["role"] == "user"
            else AIMessage(content=h["content"])
        )
    messages.append(HumanMessage(content=user_message))

    result = app.invoke({"messages": messages})
    return result["messages"][-1].content
