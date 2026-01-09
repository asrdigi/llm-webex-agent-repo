import os
import requests
from typing import Dict, Any
from dotenv import load_dotenv
load_dotenv()

WEBEX_API = "https://webexapis.com/v1/messages"

def send_to_webex(state: Dict[str, Any]) -> Dict[str, Any]:
    token = os.getenv("WEBEX_ACCESS_TOKEN")
    room_id = os.getenv("WEBEX_ROOM_ID")

    if not token:
        raise RuntimeError("WEBEX_ACCESS_TOKEN not set")

    if not room_id:
        raise RuntimeError("WEBEX_ROOM_ID not set")

    message = state.get("formatted_message")
    if not message:
        raise RuntimeError("formatted_message missing in state")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {
        "roomId": room_id,
        "markdown": message,
    }

    try:
        resp = requests.post(
            WEBEX_API,
            headers=headers,
            json=payload,
            timeout=10,
        )
        resp.raise_for_status()

        data = resp.json()
        print("Successfully sent to Webex")
        print("   Room ID:", room_id)
        print("   Message ID:", data.get("id"))

        return {
            **state,
            "status": "sent",
            "error": None,
        }

    except Exception as e:
        print("Webex send failed:", str(e))
        return {
            **state,
            "status": "failed",
            "error": str(e),
        }
