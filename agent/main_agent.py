import asyncio
import threading
import time
from datetime import datetime
from typing import Optional, Dict, List
from utils.logger import get_logger
from config import Config
from database import init_db, get_db_connection
from ai.topic_researcher import TopicResearcher
from ai.comment_analyzer import CommentAnalyzer
from video.comfyui_client import ComfyUIClient
from social.youtube_poster import YouTubePoster
from social.tiktok_poster import TikTokPoster
from notifications.telegram_bot import TelegramBot

logger = get_logger(__name__)

class VideoAgent:
    def __init__(self):
        logger.info("Initializing AI Video Agent...")
        
        init_db()
        
        self.topic_researcher = TopicResearcher()
        self.comment_analyzer = CommentAnalyzer()
        self.comfyui = ComfyUIClient()
        self.youtube = YouTubePoster()
        self.tiktok = TikTokPoster()
        self.telegram = TelegramBot()
        
        self.is_running = False
        self.current_video_id = None
        self.last_checked = {}
    
    async def analyze_topic(self, topic: str) -> Dict:
        """Analyze a topic provided by user"""
        logger.info(f"Analyzing topic: {topic}")
        analysis = self.topic_researcher.get_user_topic_analysis(topic)
        
        await self.telegram.send_message(
            f"📊 Topic Analysis: {topic}\n\n"
            f"Trending Score: {analysis['trending_score']}/100\n"
            f"Top Countries: {', '.join(analysis['top_countries'])}\n"
            f"Best Time: {analysis['best_time_to_post']}\n"
            f"Engagement: {analysis['estimated_engagement']}\n\n"
            f"📝 Video Ideas:\n" + "\n".join(f"- {idea}" for idea in analysis['video_ideas'])
        )
        
        return analysis
    
    async def generate_video(self, topic: str) -> Optional[str]:
        """Generate and post a video from topic"""
        logger.info(f"Generating video for topic: {topic}")
        
        await self.telegram.send_message(f"🎬 Generating video for: {topic}")
        
        video_path = self.comfyui.generate_video(topic)
        
        if not video_path:
            await self.telegram.send_message("❌ Video generation failed!")
            return None
        
        await self.telegram.send_message(f"✅ Video generated: {video_path}")
        
        return video_path
    
    async def post_to_platforms(self, video_path: str, title: str, description: str) -> Dict:
        """Post video to YouTube and TikTok"""
        results = {}
        
        if "youtube" in Config.TARGET_PLATFORMS:
            try:
                youtube_link = self.youtube.upload_video(video_path, title, description)
                results["youtube"] = youtube_link
                await self.telegram.send_video_link("YouTube", youtube_link)
            except Exception as e:
                logger.error(f"YouTube upload failed: {e}")
                results["youtube"] = None
        
        if "tiktok" in Config.TARGET_PLATFORMS:
            try:
                tiktok_link = self.tiktok.upload_video(video_path, description[:150])
                results["tiktok"] = tiktok_link
                await self.telegram.send_video_link("TikTok", tiktok_link)
            except Exception as e:
                logger.error(f"TikTok upload failed: {e}")
                results["tiktok"] = None
        
        return results
    
    async def check_comments(self, platform: str, video_id: str):
        """Check for new comments on videos"""
        logger.info(f"Checking comments for {platform} video: {video_id}")
        
        comments = []
        if platform == "youtube":
            comments = self.youtube.get_comments(video_id)
        elif platform == "tiktok":
            comments = self.tiktok.get_comments(video_id)
        
        last_check = self.last_checked.get(f"{platform}_{video_id}", "0")
        
        for comment in comments:
            if comment.get("published", "0") > last_check:
                comment_text = comment.get("text", "")
                analysis = self.comment_analyzer.analyze_comment(comment_text)
                suggested_reply = self.comment_analyzer.suggest_reply(comment_text)
                
                conn = get_db_connection()
                conn.execute(
                    "INSERT INTO comments (video_id, platform, comment_text, suggested_reply) VALUES (?, ?, ?, ?)",
                    (video_id, platform, comment_text, suggested_reply)
                )
                conn.commit()
                conn.close()
                
                await self.telegram.send_comment_notification(
                    comment_text, platform, "Video"
                )
                
                await self.telegram.send_message(
                    f"💡 Suggested reply: {suggested_reply}"
                )
        
        if comments:
            self.last_checked[f"{platform}_{video_id}"] = max(
                c.get("published", "0") for c in comments
            )
    
    async def start_workflow(self, topic: str = None, user_topic: str = None):
        """Main workflow: research -> generate -> post -> notify"""
        logger.info("Starting agent workflow...")
        
        if user_topic:
            await self.analyze_topic(user_topic)
        
        if not topic:
            topics = self.topic_researcher.get_trending_topics()
            topic = topics[0]["topic"] if topics else "AI news"
        
        video_path = await self.generate_video(topic)
        
        if video_path:
            title = f"Video about {topic}"
            description = f"Learn about {topic} in this video!"
            
            await self.post_to_platforms(video_path, title, description)
            
            await self.telegram.send_message("✅ Workflow complete!")
    
    def start_telegram_listener(self):
        """Start Telegram bot in background"""
        def run():
            self.telegram.run()
        
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        logger.info("Telegram listener started")
    
    def run(self):
        """Run the agent"""
        self.is_running = True
        self.start_telegram_listener()
        
        logger.info("Agent running. Send commands via Telegram.")
        
        while self.is_running:
            time.sleep(60)