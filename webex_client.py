import os
import requests
from flow_state import FlowState

WEBEX_API = "https://webexapis.com/v1"
TOKEN = os.getenv("WEBEX_ACCESS_TOKEN")
ROOM_ID = os.getenv("WEBEX_ROOM_ID")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

WEBEX_MESSAGES_API = "https://webexapis.com/v1/messages"

def get_message_text(message_id: str) -> str:
    headers = {
        "Authorization": f"Bearer {TOKEN}"
    }

    r = requests.get(f"{WEBEX_MESSAGES_API}/{message_id}", headers=headers, timeout=10)
    r.raise_for_status()

    data = r.json()
    return data.get("text") or data.get("markdown") or ""


def fetch_message_text(message_id: str) -> str | None:
    """
    Fetch full message text from Webex using messageId
    """
    url = f"{WEBEX_API}/messages/{message_id}"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()

    data = r.json()
    return data.get("text") or data.get("markdown")


def send_to_webex(state: FlowState) -> FlowState:
    payload = {
        "roomId": ROOM_ID,
        "markdown": state["formatted_message"]
    }

    try:
        r = requests.post(
            f"{WEBEX_API}/messages",
            headers=HEADERS,
            json=payload,
            timeout=10
        )
        r.raise_for_status()

        return {**state, "status": "sent"}

    except Exception as e:
        return {**state, "status": "failed", "error": str(e)}










# import os
# import requests
# from typing import Dict, Any
# from dotenv import load_dotenv
# load_dotenv()

# WEBEX_API = "https://webexapis.com/v1/messages"

# def send_to_webex(state: Dict[str, Any]) -> Dict[str, Any]:
#     token = os.getenv("WEBEX_ACCESS_TOKEN")
#     room_id = os.getenv("WEBEX_ROOM_ID")

#     if not token:
#         raise RuntimeError("WEBEX_ACCESS_TOKEN not set")

#     if not room_id:
#         raise RuntimeError("WEBEX_ROOM_ID not set")

#     message = state.get("formatted_message")
#     if not message:
#         raise RuntimeError("formatted_message missing in state")

#     headers = {
#         "Authorization": f"Bearer {token}",
#         "Content-Type": "application/json",
#     }

#     payload = {
#         "roomId": room_id,
#         "markdown": message,
#     }

#     try:
#         resp = requests.post(
#             WEBEX_API,
#             headers=headers,
#             json=payload,
#             timeout=10,
#         )
#         resp.raise_for_status()

#         data = resp.json()
#         print("Successfully sent to Webex")
#         print("   Room ID:", room_id)
#         print("   Message ID:", data.get("id"))

#         return {
#             **state,
#             "status": "sent",
#             "error": None,
#         }

#     except Exception as e:
#         print("Webex send failed:", str(e))
#         return {
#             **state,
#             "status": "failed",
#             "error": str(e),
#         }
