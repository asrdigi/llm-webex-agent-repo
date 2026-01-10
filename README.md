## Agentic Webex Assistant

An Agentic AI application that reasons about user input using an LLM
and autonomously formats and delivers the conclusion to a Webex room.
Built using LangGraph.

This application is an Agentic AI system implemented using LangGraph, where an LLM performs reasoning and formatting, a state machine governs execution flow, and external tools (Webex) are invoked to perform real-world actions. It is a controlled, task-oriented agent rather than a fully autonomous agent.

cd /Users/srinivasreddy/AIBuilder/LangGraph/llm-webex-agent
pip install -r requirements.txt

---

STEP 1 — Final Project Structure (Expected)

Inside llm-webex-agent/:

llm-webex-agent/
├── api.py
├── main.py
├── llm_reasoner.py
├── formatter.py
├── webex_client.py
├── flow_state.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .env ❌ (NOT copied into image)

🐳 STEP 2 — requirements.txt

Make sure this includes only what’s needed:

langchain
langgraph
langchain-openai
fastapi
uvicorn
python-dotenv
requests

(Do not pin versions yet unless needed.)

🐳 STEP 3 — Create .dockerignore

📄 .dockerignore

venv
**pycache**
.env
.git
.gitignore
README.md

🚨Critical: .env must NOT be baked into Docker image.

🐳 STEP 4 — Dockerfile (Production-Ready)

📄 Dockerfile

# -------------------------------

# Base image

# -------------------------------

FROM python:3.11-slim

# -------------------------------

# Environment

# -------------------------------

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# -------------------------------

# Working directory

# -------------------------------

WORKDIR /app

# -------------------------------

# Install system deps (minimal)

# -------------------------------

RUN apt-get update && apt-get install -y \
 build-essential \
 && rm -rf /var/lib/apt/lists/\*

# -------------------------------

# Install Python deps

# -------------------------------

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# -------------------------------

# Copy application code

# -------------------------------

COPY . .

# -------------------------------

# Expose API port

# -------------------------------

EXPOSE 8000

# -------------------------------

# Run FastAPI

# -------------------------------

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]

✔️ Small
✔️ Secure
✔️ Cloud-ready

🐳 STEP 5 — Build Docker Image

From inside llm-webex-agent/:

docker build -t llm-webex-agent .

Verify:

docker images

🐳 STEP 6 — Run Container (with ENV variables)
🔐 Option A: Pass .env file (recommended)
docker run -p 8000:8000 --env-file .env llm-webex-agent

🔐 Option B: Explicit env vars
docker run -p 8000:8000 \
 -e OPENAI_API_KEY=sk-xxxxx \
 -e WEBEX_ACCESS_TOKEN=xxxx \
 -e WEBEX_ROOM_ID=xxxx \
 llm-webex-agent

🧪 STEP 7 — Test Dockerized App
Health check
curl http://localhost:8000/health

Agent call
curl -X POST http://localhost:8000/run \
 -H "Content-Type: application/json" \
 -d '{"prompt":"Give a short cloud status update"}'

✅ You should see:

API response → status: sent

Message appears in Webex room

🧠 Architecture Recap (Important)

What you’ve built:

Client
↓
FastAPI
↓
LangGraph Agent
↓
LLM Reasoning (OpenAI)
↓
Formatter
↓
Webex API

This is a true Agentic Backend Service.

http://127.0.0.1:8000/docs#/default/run_run_post

---

TARGET BEHAVIOR (What you want)

When a user sends a message in a Webex room,
→ your application receives it automatically,
→ runs LLM + LangGraph reasoning,
→ sends the response back to the SAME Webex room.

This turns your app from a push-based agent into a reactive autonomous agent.

🧠 HIGH-LEVEL ARCHITECTURE (Final)
Webex User
│
│ (message)
▼
Webex Room
│
│ (Webhook Event)
▼
FastAPI Webhook (/webex/webhook)
│
│ extract prompt
▼
LangGraph Agent
│
│ reason + format
▼
Webex API (Send Message)
│
▼
Same Webex Room (reply)

✅ No polling
✅ No cron jobs
✅ Fully event-driven
✅ Real agent loop

🧩 KEY CONCEPT: Webex Webhooks

Webex pushes events to your app.

You do NOT call Webex to “listen”.
Webex calls your API.

🪜 STEP-BY-STEP IMPLEMENTATION
✅ STEP 1 — Add a Webex Webhook Endpoint (FastAPI)

Create a new file:

📄 webex_webhook.py
import requests
import os
from main import run_agent

WEBEX_API = "https://webexapis.com/v1/messages"
TOKEN = os.getenv("WEBEX_ACCESS_TOKEN")

def fetch_message(message_id: str) -> str:
headers = {
"Authorization": f"Bearer {TOKEN}"
}

    r = requests.get(f"{WEBEX_API}/{message_id}", headers=headers, timeout=10)
    r.raise_for_status()

    data = r.json()
    return data.get("text", "")

✅ STEP 2 — Add Webhook Route to FastAPI

Update your api.py:

from fastapi import FastAPI, Request
from webex_webhook import fetch_message
from main import run_agent
from webex_client import send_to_webex

app = FastAPI()

@app.post("/webex/webhook")
async def webex_webhook(request: Request):
payload = await request.json()

    # Ignore non-message events
    if payload.get("resource") != "messages":
        return {"status": "ignored"}

    # Ignore messages from bot itself
    if payload["data"].get("personEmail", "").endswith("@webex.bot"):
        return {"status": "ignored_bot_message"}

    message_id = payload["data"]["id"]
    room_id = payload["data"]["roomId"]

    user_prompt = fetch_message(message_id)

    if not user_prompt.strip():
        return {"status": "empty_message"}

    # Run agent
    result = run_agent(user_prompt)

    # Send response back to same room
    send_to_webex({
        "formatted_message": result["formatted_message"],
        "room_id": room_id
    })

    return {"status": "processed"}

✅ STEP 3 — Modify send_to_webex (Dynamic Room Support)

Update webex_client.py:

def send_to_webex(state):
headers = {
"Authorization": f"Bearer {TOKEN}",
"Content-Type": "application/json"
}

    payload = {
        "roomId": state["room_id"],
        "markdown": state["formatted_message"]
    }

    r = requests.post(WEBEX_API, headers=headers, json=payload, timeout=10)
    r.raise_for_status()

    return {
        **state,
        "status": "sent"
    }

✅ STEP 4 — Create Webex Webhook (One-Time)

You must register the webhook once.

Webex API Call
curl -X POST https://webexapis.com/v1/webhooks \
 -H "Authorization: Bearer $WEBEX_ACCESS_TOKEN" \
 -H "Content-Type: application/json" \
 -d '{
"name": "LLM Webex Agent",
"resource": "messages",
"event": "created",
"targetUrl": "https://YOUR_PUBLIC_URL/webex/webhook"
}'

⚠️ Your API must be publicly reachable

ngrok (local)

Cloud Run

EC2

Azure App Service

✅ STEP 5 — Local Testing (ngrok)
ngrok http 8000

Use the HTTPS URL for webhook registration.

🧠 WHAT TYPE OF AI SYSTEM IS THIS NOW?

This is officially:

✅ Reactive Agentic AI
✅ Event-driven LLM system
✅ Tool-augmented conversational agent
✅ Multi-turn capable (next step)
✅ Production-grade AI microservice

This is beyond chatbot — it is a real enterprise AI agent.

How do i do this ? Your API must be publicly reachable

ngrok (local)
Cloud Run
EC2
Azure App Service

Register Webex Webhook (Official Way)

Webex must know:

WHERE to send messages → your public API URL

WHAT to send → new messages

WHO → your bot

🔴 Prerequisites (must be true)

Before registering the webhook:

✅ Your FastAPI app is running publicly
Example:

https://<your-cloud-run-url>/webex/webhook

✅ Your .env has:

WEBEX_ACCESS_TOKEN=xxxxxxxx

✅ Your bot is added to the Webex room

🟢 Step 1: Identify your webhook URL

If using Cloud Run, your URL looks like:

https://llm-webex-agent-xxxxx.a.run.app/webex/webhook

👉 Copy this — you’ll need it exactly.

🟢 Step 2: Create webhook via curl (recommended)

Open terminal and run:

curl -X POST https://webexapis.com/v1/webhooks \
 -H "Authorization: Bearer $WEBEX_ACCESS_TOKEN" \
 -H "Content-Type: application/json" \
 -d '{
"name": "LLM Webex Agent Webhook",
"targetUrl": "https://YOUR-CLOUD-RUN-URL/webex/webhook",
"resource": "messages",
"event": "created"
}'

🔁 Replace:

https://YOUR-CLOUD-RUN-URL/webex/webhook

✅ Expected success response

You should see something like:

{
"id": "Y2lzY29zcGFyazovL3VybjpXRUJIT09LLz...",
"name": "LLM Webex Agent Webhook",
"resource": "messages",
"event": "created",
"targetUrl": "https://...",
"status": "active"
}

🎉 Webhook registered!

🟢 Step 3: Verify webhook exists

Run:

curl -X GET https://webexapis.com/v1/webhooks \
 -H "Authorization: Bearer $WEBEX_ACCESS_TOKEN"

You should see your webhook listed.

🟢 Step 4: Test end-to-end

Open Webex

Go to the room where bot is added

Send message:

Hello agent

What should happen:

Webex sends webhook → your API

API fetches message text

LangGraph reasons

Bot replies in same room

Your Cloud Run service is now successfully pulling code from GitHub and deploying it.

Your screenshot proves it beyond doubt:

🧾 Evidence from your Cloud Build
Item Value
Build status ✅ Successful
Source asrdigi/llm-webex-agent-repo
Branch master
Commit a32532f
Trigger github-connect-service

This means:

GitHub → Cloud Build → Docker → Cloud Run is fully wired and working.

Your pipeline is now:

GitHub Push
↓
Cloud Build Trigger
↓
Dockerfile build
↓
Container pushed
↓
Cloud Run Revision deployed
↓
Live HTTPS endpoint

🧠 Why you got Method Not Allowed

You ran:

curl -X POST https://github-connect-service-531835007512.asia-south1.run.app

But your FastAPI only has:

@app.get("/")
def health():
return {"status": "ok"}

So POST to / returns 405 Method Not Allowed — this is correct behavior.

✅ Test it correctly

Run:

curl https://github-connect-service-531835007512.asia-south1.run.app

You should see:

{"status":"ok"}

That proves your API is live.

🎯 Next Step

Now your Agentic AI Webex service is:

✔ Dockerized
✔ Deployed
✔ GitHub-connected
✔ Auto-updating
✔ Public HTTPS

Next we will:

👉 Register this URL as a Webex Webhook
so Webex messages automatically reach your AI.

Webhooks A webhook is an HTTP callback, or an HTTP POST, to a specified URL that notifies your app when a particular activity or “event” has occurred in one of your resources on the Webex platform...The benefit of using webhooks is that they allow your application to receive real-time data from Webex, so you can keep up with the state of your resources
