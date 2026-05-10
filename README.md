# GenieBot - AI Video Agent

GenieBot - Your video wishes come true! Autonomous AI agent that finds trending topics, generates videos using ComfyUI + AnimateDiff, posts to YouTube/TikTok, and manages comments via Telegram.

## Features

- **Topic Research**: Find trending topics or analyze user-provided topics
- **Video Generation**: Generate videos using ComfyUI + AnimateDiff
- **Multi-platform Posting**: Upload to YouTube and TikTok
- **Telegram Notifications**: Get links, analyze videos, receive comments
- **Comment Analysis**: Analyze comments and suggest replies

## Project Structure

```
GenieBot/
├── agent/           # Main agent orchestration
├── ai/              # AI modules (topic research, comment analysis)
├── video/           # ComfyUI integration
├── social/          # YouTube/TikTok posting
├── notifications/   # Telegram bot
├── browser/         # Browser automation (optional)
├── database/        # SQLite database
├── utils/           # Logger and helpers
├── config.py        # Configuration
├── main.py          # Entry point
└── requirements.txt # Dependencies
```

## Quick Install (Copy & Paste)

### Windows (one command):
```cmd
curl -L -o install.bat https://raw.githubusercontent.com/Mrcutekiller/GenieBot/master/install.bat && install.bat
```

Or manually:
```cmd
git clone https://github.com/Mrcutekiller/GenieBot.git
cd GenieBot
install.bat
```

### Mac/Linux:
```bash
git clone https://github.com/Mrcutekiller/GenieBot.git
cd GenieBot
chmod +x setup.sh && ./setup.sh
```

## Setup (Manual)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
```

Fill in your `.env`:
- **OpenAI** or **Anthropic** API key (for AI features)
- **Telegram Bot** token (from @BotFather)
- **YouTube API** credentials (Google Cloud Console)
- **TikTok API** credentials (TikTok Developers)
- **ComfyUI** host (default: http://127.0.0.1:8188)

### 3. Set Up APIs

**Telegram:**
1. Message @BotFather on Telegram
2. Create new bot with /newbot
3. Get the token
4. Start the bot and send it a message to get your chat_id

**YouTube:**
1. Go to Google Cloud Console
2. Create project, enable YouTube Data API v3
3. Create OAuth credentials
4. Download credentials.json to ./credentials/

**TikTok:**
1. Apply at developers.tiktok.com
2. Create app, get Client Key/Secret

### 4. Run ComfyUI
```bash
# Start ComfyUI with API enabled
python main.py --listen 0.0.0.0 --port 8188
```

### 5. Run the Agent
```bash
python main.py
```

## Usage

Send commands to your Telegram bot:

- `/topic <topic>` - Analyze a topic
- `/generate <topic>` - Generate video from topic
- `/trending` - Get trending topics
- `/status` - Check agent status
- `/reply <comment> <response>` - Reply to comment

## Running ComfyUI

Make sure ComfyUI is running with AnimateDiff workflow loaded. The agent will:
1. Connect to ComfyUI API
2. Queue video generation prompts
3. Download completed videos
4. Upload to social platforms