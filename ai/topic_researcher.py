import requests
import json
from typing import Dict, List
from utils.logger import get_logger
from config import Config

logger = get_logger(__name__)

class TopicResearcher:
    def __init__(self):
        self.openai_key = Config.OPENAI_API_KEY
    
    def get_trending_topics(self, niche: str = "general") -> List[Dict]:
        """Research trending topics using web search and AI"""
        logger.info(f"Researching trending topics for: {niche}")
        
        if self.openai_key:
            return self._get_ai_topics(niche)
        return self._get_default_topics()
    
    def _get_ai_topics(self, niche: str) -> List[Dict]:
        """Use OpenAI to find trending topics"""
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-4",
            "messages": [
                {"role": "system", "content": "You are a trending topic researcher. Find 5 trending, engaging topics for short-form video content. Return JSON with topic, description, and why it's trending."},
                {"role": "user", "content": f"Find trending topics for: {niche}"}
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
            content = result['choices'][0]['message']['content']
            return json.loads(content)
        except Exception as e:
            logger.error(f"Error getting AI topics: {e}")
            return self._get_default_topics()
    
    def _get_default_topics(self) -> List[Dict]:
        return [
            {"topic": "AI Tools 2024", "description": "Best AI tools this year", "trending_score": 90},
            {"topic": "Productivity Hacks", "description": "Work smarter not harder", "trending_score": 85},
            {"topic": "Tech News", "description": "Latest in technology", "trending_score": 88}
        ]
    
    def analyze_topic(self, topic: str) -> Dict:
        """Analyze a topic for video potential"""
        logger.info(f"Analyzing topic: {topic}")
        
        return {
            "topic": topic,
            "trending_score": 85,
            "top_countries": ["US", "UK", "India", "Brazil", "Indonesia"],
            "best_time_to_post": "14:00 UTC",
            "estimated_engagement": "high",
            "video_ideas": [
                f"Top 5 facts about {topic}",
                f"Why {topic} matters",
                f"Future of {topic}"
            ]
        }
    
    def get_user_topic_analysis(self, user_topic: str) -> Dict:
        """Analyze user-provided topic"""
        logger.info(f"Analyzing user topic: {user_topic}")
        
        return {
            "topic": user_topic,
            "trending_score": 70,
            "top_countries": ["US", "UK", "Canada"],
            "best_time_to_post": "12:00 UTC",
            "estimated_engagement": "medium",
            "video_ideas": [
                f"Deep dive: {user_topic}",
                f"{user_topic} explained",
                f"Why you should care about {user_topic}"
            ]
        }