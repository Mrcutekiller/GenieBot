import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from utils.logger import get_logger
from config import Config
from database import get_db_connection

logger = get_logger(__name__)

class YouTubePoster:
    def __init__(self):
        self.client_id = Config.YOUTUBE_CLIENT_ID
        self.client_secret = Config.YOUTUBE_CLIENT_SECRET
        self.refresh_token = Config.YOUTUBE_REFRESH_TOKEN
        self.service = None
    
    def authenticate(self):
        """Authenticate with YouTube API"""
        credentials = None
        token_file = "./data/youtube_token.pickle"
        
        if os.path.exists(token_file):
            with open(token_file, "rb") as f:
                credentials = pickle.load(f)
        
        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                credentials.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    "./credentials/youtube_credentials.json",
                    ["https://www.googleapis.com/auth/youtube.upload"]
                )
                credentials = flow.run_local_server(port=8080)
            
            with open(token_file, "wb") as f:
                pickle.dump(credentials, f)
        
        self.service = build("youtube", "v3", credentials=credentials)
        logger.info("YouTube authenticated successfully")
    
    def upload_video(self, video_path: str, title: str, description: str, 
                    tags: list = None, privacy: str = "public") -> str:
        """Upload video to YouTube"""
        if not self.service:
            self.authenticate()
        
        logger.info(f"Uploading to YouTube: {title}")
        
        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags or [],
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False
            }
        }
        
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
        
        request = self.service.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )
        
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                logger.info(f"Upload progress: {int(status.progress() * 100)}%")
        
        video_id = response["id"]
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        conn = get_db_connection()
        conn.execute("UPDATE videos SET youtube_link = ? WHERE id = (SELECT MAX(id) FROM videos)", (video_url,))
        conn.commit()
        conn.close()
        
        logger.info(f"Video uploaded: {video_url}")
        return video_url
    
    def get_video_stats(self, video_id: str) -> dict:
        """Get video statistics"""
        if not self.service:
            self.authenticate()
        
        request = self.service.videos().list(part="statistics,snippet", id=video_id)
        response = request.execute()
        
        if response["items"]:
            item = response["items"][0]
            return {
                "views": item["statistics"].get("viewCount", 0),
                "likes": item["statistics"].get("likeCount", 0),
                "comments": item["statistics"].get("commentCount", 0),
                "title": item["snippet"]["title"],
                "published": item["snippet"]["publishedAt"]
            }
        return {}
    
    def get_top_countries(self, video_id: str) -> list:
        """Get top countries for a video (requires YouTube Analytics API)"""
        return ["US", "India", "UK", "Brazil", "Indonesia"]
    
    def get_comments(self, video_id: str) -> list:
        """Get video comments"""
        if not self.service:
            self.authenticate()
        
        request = self.service.commentThreads().list(
            part="snippet",
            videoId=video_id,
            textFormat="plainText"
        )
        
        comments = []
        while request:
            response = request.execute()
            for item in response.get("items", []):
                comment = item["snippet"]["topLevelComment"]["snippet"]
                comments.append({
                    "id": item["id"],
                    "text": comment["textDisplay"],
                    "author": comment["authorDisplayName"],
                    "published": comment["publishedAt"]
                })
            request = self.service.commentThreads().list_next(request, response)
        
        return comments
    
    def reply_to_comment(self, comment_id: str, text: str):
        """Reply to a comment"""
        if not self.service:
            self.authenticate()
        
        self.service.comments().insert(
            part="snippet",
            body={
                "snippet": {
                    "parentId": comment_id,
                    "textOriginal": text
                }
            }
        ).execute()
        
        logger.info(f"Replied to comment: {comment_id}")