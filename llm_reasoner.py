from langchain_openai import ChatOpenAI
from flow_state import FlowState

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

def reason(state: FlowState) -> FlowState:
    prompt = f"""
You are an assistant that reasons carefully and produces
clear actionable content.

User input:
{state['prompt']}

Think step by step and provide a concise conclusion.
"""
    response = llm.invoke(prompt)

    return {
        **state,
        "reasoning": response.content
    }
