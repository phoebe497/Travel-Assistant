import os
import sys

# Ép hệ thống đọc và in tiếng Việt chuẩn UTF-8 (Đặc biệt cho PowerShell Windows)
if hasattr(sys.stdout, 'reconfigure') and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stdin, 'reconfigure') and sys.stdin.encoding.lower() != 'utf-8':
    sys.stdin.reconfigure(encoding='utf-8')
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from tools import search_hotels, search_attractions, search_restaurants, calculate_budget
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv()) 

# 1. Đọc System Prompt
current_dir = os.path.dirname(os.path.abspath(__file__))
prompt_path = os.path.join(current_dir, "system_prompt.txt")
with open(prompt_path, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

# 2. Khai báo State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# 3. Khởi tạo LLM và Tools
tools_list = [search_hotels, search_attractions, search_restaurants, calculate_budget]
groq_api_key = os.getenv("GROQ_API_KEY")
llama_model = os.getenv("LLAMA_MODEL")

if not groq_api_key:
    raise ValueError("Missing GROQ_API_KEY in environment variables.")

llm = ChatGroq(
    model_name=llama_model,
    temperature=float(os.getenv("TEMPERATURE", 0.2)),
    groq_api_key=groq_api_key,
)
llm_with_tools = llm.bind_tools(tools_list)

# 4. Agent Node
def agent_node(state: AgentState):
    messages = state["messages"]
    if not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm_with_tools.invoke(messages)
    
    if response.tool_calls:
        for tc in response.tool_calls:
            print(f"Gọi tool: {tc['name']}({tc['args']})")
    else:
        pass # Trả lời trực tiếp
    return {"messages": [response]}

# 5. Xây dựng Graph 
builder = StateGraph(AgentState)
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools_list))

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent") 

graph = builder.compile()

def get_graph():
    return graph

# 6. Chat loop (Để test)
if __name__ == "__main__":
    conversation_messages = []
    max_history_messages = 20

    print("=" * 60)
    print("TravelBuddy Agent - Llama + Groq")
    print("Gõ 'quit' hoặc 'exit' để thoát.")
    print("=" * 60)
    
    while True:
        user_input = input("\nBạn: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            break
            
        print("\nTravelBuddy đang thiết kế lịch trình...")
        conversation_messages.append(("human", user_input))

        context_messages = conversation_messages[-max_history_messages:]
        result = graph.invoke({"messages": context_messages})
        conversation_messages = result["messages"]

        final_msg = result["messages"][-1]
        print(f"\nTravelBuddy:\n{final_msg.content}")