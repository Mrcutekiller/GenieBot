import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.main_agent import VideoAgent
from database import init_db

def main():
    print("=" * 50)
    print("🧞 GenieBot - Your video wishes come true!")
    print("=" * 50)
    
    init_db()
    
    os.makedirs("./data", exist_ok=True)
    os.makedirs("./output/videos", exist_ok=True)
    os.makedirs("./logs", exist_ok=True)
    os.makedirs("./credentials", exist_ok=True)
    
    agent = VideoAgent()
    
    print("\n📋 Setup Checklist:")
    print("1. Copy .env.example to .env and fill your API keys")
    print("2. Set up Google Cloud project for YouTube API")
    print("3. Set up TikTok Developer app")
    print("4. Create Telegram bot via @BotFather")
    print("5. Run ComfyUI with API enabled")
    print("\nRun: python main.py")
    print("=" * 50)
    
    agent.run()

if __name__ == "__main__":
    main()