#!/bin/bash
echo "========================================"
echo "  GenieBot - Quick Install"
echo "  Your video wishes come true!"
echo "========================================"

echo "[1/4] Creating folders..."
mkdir -p data logs output/videos credentials

echo "[2/4] Installing Python dependencies..."
pip install -q python-dotenv pydantic openai anthropic python-telegram-bot google-api-python-client google-auth-oauthlib schedule

echo "[3/4] Creating .env file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env - please edit with your API keys!"
fi

echo "[4/4] Done!"
echo ""
echo "========================================"
echo "  NEXT STEPS:"
echo "========================================"
echo "1. Edit .env with your API keys"
echo "2. Get Telegram bot from @BotFather"
echo "3. Run: python main.py"
echo "========================================"