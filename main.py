# main.py
"""
Agentic Webex Assistant
-----------------------
An Agentic AI application that reasons about user input using an LLM
and autonomously formats and delivers the conclusion to a Webex room.
Built using LangGraph.
"""
from typing import cast
from dotenv import load_dotenv
load_dotenv()

from langgraph.graph import StateGraph, END
from flow_state import FlowState
from llm_reasoner import reason
from formatter import format_message
from webex_client import send_to_webex

import os
print("OPENAI KEY FOUND:", bool(os.getenv("OPENAI_API_KEY")))

# ======================================================
# BUILD LANGGRAPH
# ======================================================

def build_graph():
    graph = StateGraph(FlowState)

    graph.add_node("reason", reason)
    graph.add_node("format", format_message)
    graph.add_node("send", send_to_webex)

    graph.set_entry_point("reason")

    graph.add_edge("reason", "format")
    graph.add_edge("format", "send")
    graph.add_edge("send", END)

    return graph.compile()


# ======================================================
# PUBLIC ENTRY FUNCTION (API / CLI / Webhook)
# ======================================================

def run_agent(prompt: str) -> FlowState:
    """
    Run the agentic workflow with a user prompt.
    This function can be called from:
    - CLI
    - FastAPI
    - Webhooks
    - Other Python services
    """
    app = build_graph()

    initial_state: FlowState = {
        "prompt": prompt,
        "reasoning": None,
        "formatted_message": None,
        "status": None,
        "error": None,
    }

    return cast(FlowState, app.invoke(initial_state))


# ======================================================
# OPTIONAL CLI ENTRY (for testing)
# ======================================================

if __name__ == "__main__":
    prompt = input("Enter prompt: ").strip()
    result = run_agent(prompt)

    print("\nFINAL RESULT")
    print(f"Status: {result.get('status')}")
    if result.get('error'):
        print(f"Error: {result.get('error')}")
    
    print("-" * 40)
    print(f"Formatted Message (Sent to Webex):\n{result.get('formatted_message')}")
    print("-" * 40)
