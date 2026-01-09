from flow_state import FlowState

def format_message(state: FlowState) -> FlowState:
    message = f"""
 **LLM Reasoning Result**

{state['reasoning']}
"""

    return {
        **state,
        "formatted_message": message.strip()
    }
