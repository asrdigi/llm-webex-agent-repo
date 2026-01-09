import os
from dotenv import load_dotenv
from webex_client import send_to_webex

# Load environment variables to check them
load_dotenv()

def test_webex_connection():
    print("--- Webex Connection Test ---")
    
    token = os.getenv("WEBEX_ACCESS_TOKEN")
    if not token:
        print("❌ Error: WEBEX_ACCESS_TOKEN is missing from .env")
        return

    # Check for common configuration error
    if token.startswith("Bearer"):
        print("⚠️  Warning: WEBEX_ACCESS_TOKEN in .env starts with 'Bearer'.")
        print("   Please remove 'Bearer ' from the .env file. The code adds it automatically.")
    else:
        print(f"ℹ️  Token loaded: {token[:10]}... (length: {len(token)})")

    state = {
        "formatted_message": "Webex test message from Python (Test Script)"
    }

    print("Sending message...")
    result = send_to_webex(state)
    print("\nResult:")
    print(result)

if __name__ == "__main__":
    test_webex_connection()
