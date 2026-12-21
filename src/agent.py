from typing import Annotated 
from typing_extensions import TypedDict 
from langgraph.graph import START, END
from langgraph.graph.state import StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool 
from langchain_core.messages import BaseMessage

import os
from dotenv import load_dotenv

load_dotenv()
from langchain.chat_models import init_chat_model
 

os.environ["LANGSMITH_PROJECT"]="TestProject"
os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")
os.environ["LANGSMITH_API_KEY"]=os.getenv("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"]="true"

llm = init_chat_model("groq:openai/gpt-oss-120b")

class State(TypedDict):
    messages:Annotated[list[BaseMessage], add_messages]


def make_tool_graph():
    ## Graph with tool cell

    @tool
    def add(a:float, b: float):
        """Add two number"""
        return a + b


    tool_node=ToolNode([add])
    llm_with_tools=llm.bind_tools([add])

    def call_llm_model(state:State):
        return {"messages": [llm_with_tools.invoke(state['messages'])]}


    ## Node definition
    def tool_calling_llm(state:State):
        return {"messages": [llm_with_tools.invoke(state['messages'])]}

    ## Graph
    builder=StateGraph(State)
    builder.add_node("tool_calling_llm", tool_calling_llm)
    builder.add_node("tools", tool_node)

    ## Add edges
    builder.add_edge(START, "tool_calling_llm")
    builder.add_conditional_edges(
        "tool_calling_llm",
        tools_condition
    )
    builder.add_edge("tools", END)

    ## compile
    graph=builder.compile()

    return graph

tool_agent=make_tool_graph()