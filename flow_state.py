from typing import TypedDict, Optional

class FlowState(TypedDict):
    prompt: str
    reasoning: Optional[str]
    formatted_message: Optional[str]
    status: Optional[str]
    error: Optional[str]
