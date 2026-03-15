import asyncio
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.vapi_service import create_assistant
from config import VAPI_API_KEY

async def main():
    if not VAPI_API_KEY or VAPI_API_KEY == "your_vapi_private_key":
        print("❌ Error: VAPI_API_KEY not set in .env")
        return

    print("🤖 Creating Nova Assistant on Vapi.ai...")
    try:
        result = await create_assistant()
        assistant_id = result.get('id')
        print(f"✅ Assistant Created Successfully!")
        print(f"🆔 Assistant ID: {assistant_id}")
        print("\n👇 IMPORTANT: Add this to your .env file:")
        print(f"VAPI_ASSISTANT_ID={assistant_id}")
    except Exception as e:
        print(f"❌ Failed to create assistant: {e}")

if __name__ == "__main__":
    asyncio.run(main())
