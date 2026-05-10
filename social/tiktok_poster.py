import os
import requests
from utils.logger import get_logger
from config import Config
from database import get_db_connection

logger = get_logger(__name__)

class TikTokPoster:
    def __init__(self):
        self.client_key = Config.TIKTOK_CLIENT_KEY
        self.client_secret = Config.TIKTOK_CLIENT_SECRET
        self.access_token = None
    
    def authenticate(self):
        """Authenticate with TikTok API"""
        url = "https://open.tiktokapis.com/v2/oauth/token/"
        
        data = {
            "client_key": self.client_key,
            "client_secret": self.client_secret,
            "grant_type": "client_credentials"
        }
        
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            self.access_token = response.json().get("access_token")
            logger.info("TikTok authenticated successfully")
        else:
            logger.error(f"TikTok auth failed: {response.text}")
    
    def upload_video(self, video_path: str, caption: str) -> str:
        """Upload video to TikTok"""
        if not self.access_token:
            self.authenticate()
        
        logger.info(f"Uploading to TikTok: {caption[:30]}...")
        
        upload_url = "https://open.tiktokapis.com/v2/video/upload/"
        
        with open(video_path, "rb") as f:
            files = {"video": f}
            data = {"caption": caption}
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            response = requests.post(upload_url, files=files, data=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            video_id = result.get("video_id")
            video_url = f"https://www.tiktok.com/@user/video/{video_id}"
            
            conn = get_db_connection()
            conn.execute("UPDATE videos SET tiktok_link = ? WHERE id = (SELECT MAX(id) FROM videos)", (video_url,))
            conn.commit()
            conn.close()
            
            logger.info(f"Video uploaded to TikTok: {video_url}")
            return video_url
        else:
            logger.error(f"TikTok upload failed: {response.text}")
            return None
    
    def get_video_info(self, video_id: str) -> dict:
        """Get video information"""
        if not self.access_token:
            self.authenticate()
        
        url = f"https://open.tiktokapis.com/v2/video/info/?fields=id,description,like_count,comment_count,share_count"
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            return response.json().get("data", {})
        return {}
    
    def get_comments(self, video_id: str) -> list:
        """Get video comments"""
        if not self.access_token:
            self.authenticate()
        
        url = f"https://open.tiktokapis.com/v2/video/comments/?fields=id,text,create_time"
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            return response.json().get("data", {}).get("comments", [])
        return []
    
    def reply_to_comment(self, comment_id: str, text: str):
        """Reply to a comment"""
        logger.info(f"Would reply to TikTok comment {comment_id}: {text}")
        pass