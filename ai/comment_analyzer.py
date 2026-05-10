import json
import requests
from typing import List, Dict, Optional
from utils.logger import get_logger
from config import Config

logger = get_logger(__name__)

class CommentAnalyzer:
    def __init__(self):
        self.openai_key = Config.OPENAI_API_KEY
    
    def analyze_comment(self, comment: str) -> Dict:
        """Analyze a comment and determine sentiment"""
        logger.info(f"Analyzing comment: {comment[:50]}...")
        
        if self.openai_key:
            return self._ai_analyze(comment)
        
        return {
            "sentiment": "neutral",
            "is_question": "?" in comment,
            "is_compliment": any(word in comment.lower() for word in ["great", "love", "awesome", "good"]),
            "needs_reply": True
        }
    
    def _ai_analyze(self, comment: str) -> Dict:
        """Use AI to analyze comment"""
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4",
            "messages": [
                {"role": "system", "content": "Analyze this YouTube/TikTok comment. Return JSON with: sentiment (positive/negative/neutral), is_question (bool), is_compliment (bool), needs_reply (bool), key_topics (array)."},
                {"role": "user", "content": comment}
            ],
            "temperature": 0.3
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            result = response.json()
            content = result['choices'][0]['message']['content']
            return json.loads(content)
        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            return {"sentiment": "neutral", "is_question": False, "needs_reply": True}
    
    def suggest_reply(self, comment: str) -> str:
        """Generate a reply suggestion for a comment"""
        logger.info(f"Generating reply suggestion for: {comment[:50]}...")
        
        if self.openai_key:
            return self._ai_suggest_reply(comment)
        
        return "Thanks for watching! 👍"
    
    def _ai_suggest_reply(self, comment: str) -> str:
        """Use AI to suggest a reply"""
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4",
            "messages": [
                {"role": "system", "content": "Generate a short, friendly, engaging reply to this YouTube/TikTok comment. Keep it under 100 characters. Be natural and conversational."},
                {"role": "user", "content": comment}
            ],
            "temperature": 0.7
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            result = response.json()
            return result['choices'][0]['message']['content']
        except Exception as e:
            logger.error(f"AI reply suggestion failed: {e}")
            return "Thanks for the comment! 🙏"
    
    def batch_analyze(self, comments: List[str]) -> List[Dict]:
        """Analyze multiple comments"""
        return [self.analyze_comment(c) for c in comments]