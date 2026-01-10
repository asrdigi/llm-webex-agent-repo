## Create FastAPI Entry (api.py)

#This file receives messages from Webex and triggers the agent. This gives Human / curl / Swagger access and Webex webhook access

from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from webex_client import fetch_message_text

load_dotenv()

from main import run_agent

app = FastAPI(
    title="Agentic Webex AI",
    description="LangGraph-powered agent with Webex integration",
    version="1.0.0"
)

# --------------------------------------------------
# Models
# --------------------------------------------------

class PromptRequest(BaseModel):
    prompt: str

class AgentResponse(BaseModel):
    status: str
    formatted_message: str | None = None
    error: str | None = None


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.get("/")
@app.get("/health")
def health():
    return {"status": "ok"}


# --------------------------------------------------
# STEP 2: Generic API (Swagger / curl / testing)
# --------------------------------------------------

@app.post("/agent/run", response_model=AgentResponse)
def run_agent_api(req: PromptRequest):
    try:
        result = run_agent(req.prompt)

        return AgentResponse(
            status=result.get("status", "unknown"),
            formatted_message=result.get("formatted_message"),
            error=result.get("error")
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --------------------------------------------------
# STEP 3: Webex Webhook Receiver
# --------------------------------------------------

from webex_client import get_message_text

@app.post("/webex/webhook")
async def webex_webhook(req: Request):
    payload = await req.json()
    data = payload.get("data", {})

    message_id = data.get("id")
    sender_email = data.get("personEmail")

    # Ignore bot messages (prevent infinite loops)
    if sender_email and sender_email.endswith("@webex.bot"):
        return {"status": "ignored"}

    if not message_id:
        return {"status": "ignored"}

    # Fetch actual message text
    message_text = get_message_text(message_id)

    if not message_text:
        return {"status": "ignored"}

    # Run LangGraph agent
    result = run_agent(message_text)

    return {
        "status": result.get("status"),
        "error": result.get("error")
    }




# from webex_client import fetch_message_text

# @app.post("/webex/webhook")
# async def webex_webhook(req: Request):
#     payload = await req.json()
#     data = payload.get("data", {})

#     # STEP 1: Ignore bot's own messages (VERY IMPORTANT)
#     sender_email = data.get("personEmail")
#     if sender_email and sender_email.endswith("@webex.bot"):
#         return {"status": "ignored"}

#     # STEP 2: Get messageId
#     message_id = data.get("id")
#     if not message_id:
#         return {"status": "ignored"}

#     # STEP 3: Fetch actual message text
#     message_text = fetch_message_text(message_id)
#     if not message_text:
#         return {"status": "ignored"}

#     # STEP 4: Run agent
#     result = run_agent(message_text)

#     return {
#         "status": result.get("status"),
#         "error": result.get("error")
#     }





# @app.post("/webex/webhook")
# async def webex_webhook(req: Request):
#     payload = await req.json()

#     # Webex webhook payload structure
#     data = payload.get("data", {})

#     # NOTE:
#     # For real production use, Webex sends only messageId.
#     # Later we will fetch message text via Webex API.
#     message_text = data.get("text") or data.get("markdown")

#     if not message_text:
#         return {"status": "ignored"}

#     result = run_agent(message_text)

#     return {
#         "status": result.get("status"),
#         "error": result.get("error")
#     }





##############################################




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
