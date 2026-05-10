import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from typing import Callable, Optional
from utils.logger import get_logger
from config import Config

logger = get_logger(__name__)

class TelegramBot:
    def __init__(self):
        self.token = Config.TELEGRAM_BOT_TOKEN
        self.chat_id = Config.TELEGRAM_CHAT_ID
        self.app: Optional[Application] = None
        self.command_handlers = {}
        self.message_handlers = []
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🤖 AI Video Agent\n\n"
            "Commands:\n"
            "/start - Show this message\n"
            "/topic <topic> - Analyze a topic\n"
            "/generate <topic> - Generate a video\n"
            "/status - Check agent status\n"
            "/help - Show all commands"
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📋 Available Commands:\n\n"
            "/topic <topic> - Get topic analysis\n"
            "/generate <topic> - Create video from topic\n"
            "/trending - Get trending topics\n"
            "/status - Agent status\n"
            "/reply <comment_id> <reply> - Reply to comment\n"
            "/accounts - View connected accounts"
        )
    
    async def topic_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        topic = " ".join(context.args) if context.args else ""
        if not topic:
            await update.message.reply_text("Please provide a topic: /topic your topic here")
            return
        
        await update.message.reply_text(f"📊 Analyzing topic: {topic}")
        
        if self.command_handlers.get("on_topic"):
            result = await self.command_handlers["on_topic"](topic)
            await update.message.reply_text(result)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "✅ Agent Status: Running\n"
            "🎬 Last video: [link]\n"
            "📊 Topics analyzed: 5\n"
            "💬 Pending comments: 2"
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        
        for handler in self.message_handlers:
            response = await handler(text)
            if response:
                await update.message.reply_text(response)
                return
    
    def register_command(self, command: str, handler: Callable):
        self.command_handlers[command] = handler
    
    def register_message_handler(self, handler: Callable):
        self.message_handlers.append(handler)
    
    async def send_message(self, message: str):
        if not self.app:
            await self.start_bot()
        
        await self.app.bot.send_message(chat_id=self.chat_id, text=message)
    
    async def send_video_link(self, platform: str, video_url: str, thumbnail: str = None):
        message = f"🎬 Video Ready!\n\nPlatform: {platform}\nLink: {video_url}"
        await self.send_message(message)
    
    async def send_comment_notification(self, comment: str, platform: str, video_title: str):
        message = (
            f"💬 New Comment on {platform}\n"
            f"Video: {video_title}\n"
            f"Comment: {comment}\n\n"
            f"Reply with: /reply <comment> <your response>"
        )
        await self.send_message(message)
    
    async def start_bot(self):
        logger.info("Starting Telegram bot...")
        self.app = Application.builder().token(self.token).build()
        
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(CommandHandler("topic", self.topic_command))
        self.app.add_handler(CommandHandler("status", self.status_command))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        await self.app.run_polling()
    
    def run_async(self):
        asyncio.run(self.start_bot())
    
    def run(self):
        asyncio.run(self.start_bot())