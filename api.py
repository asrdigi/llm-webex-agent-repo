## Create FastAPI Entry (api.py)

#This file receives messages from Webex and triggers the agent

from fastapi import FastAPI, Request
from main import run_agent
import os

app = FastAPI()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/webex/webhook")
async def webex_webhook(req: Request):
    payload = await req.json()

    # Webex sends message ID, not text
    data = payload.get("data", {})
    message_text = data.get("text") or data.get("markdown")

    if not message_text:
        return {"status": "ignored"}

    result = run_agent(message_text)

    return {
        "status": result.get("status"),
        "error": result.get("error")
    }







# from fastapi import FastAPI
# from pydantic import BaseModel
# from main import run_agent

# app = FastAPI(title="Agentic Webex Assistant")

# class PromptRequest(BaseModel):
#     prompt: str

# class AgentResponse(BaseModel):
#     status: str | None = None
#     error: str | None = None
#     formatted_message: str | None = None

# @app.post("/run", response_model=AgentResponse)
# def run(prompt_req: PromptRequest):
#     result = run_agent(prompt_req.prompt)

#     return {
#         "status": result.get("status"),
#         "error": result.get("error"),
#         "formatted_message": result.get("formatted_message"),
#     }
