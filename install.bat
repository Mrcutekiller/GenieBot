@echo off
echo ========================================
echo   GenieBot - Quick Install
echo   "Your video wishes come true!"
echo ========================================
echo.

echo [1/4] Creating folders...
mkdir data 2>nul
mkdir logs 2>nul
mkdir output\videos 2>nul
mkdir credentials 2>nul

echo [2/4] Installing Python dependencies...
pip install -q python-dotenv pydantic openai anthropic python-telegram-bot google-api-python-client google-auth-oauthlib schedule

echo [3/4] Creating .env file...
if not exist .env (
    copy .env.example .env
    echo Created .env file - please edit it with your API keys!
) else (
    echo .env already exists
)

echo [4/4] Done!
echo.
echo ========================================
echo   NEXT STEPS:
echo ========================================
echo 1. Edit .env and add your API keys
echo 2. Get Telegram bot token from @BotFather
echo 3. Run: python main.py
echo.
echo For help, see README.md
echo ========================================
pause