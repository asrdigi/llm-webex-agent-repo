import os
import requests
from dotenv import load_dotenv

load_dotenv()

def check_room_details():
    token = os.getenv("WEBEX_ACCESS_TOKEN")
    room_id = os.getenv("WEBEX_ROOM_ID")

    if not token:
        print("❌ Error: WEBEX_ACCESS_TOKEN is not set in .env")
        return
    
    if not room_id:
        print("❌ Error: WEBEX_ROOM_ID is not set in .env")
        return

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    print(f"🔍 Checking details for Room ID: {room_id[:20]}...")
    
    url = f"https://webexapis.com/v1/rooms/{room_id}"
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        print("\n✅ Room Found!")
        print(f"   Title: '{data.get('title')}'")
        print(f"   Type:  {data.get('type')} (direct=1:1, group=space)")
    else:
        print(f"\n❌ Failed to find room. API Status: {response.status_code}")
        print(f"   Error: {response.text}")

if __name__ == "__main__":
    check_room_details()