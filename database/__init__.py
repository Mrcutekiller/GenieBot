import sqlite3
from datetime import datetime
from config import Config

def init_db():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS videos
                 (id INTEGER PRIMARY KEY, topic TEXT, prompt TEXT,
                  video_path TEXT, youtube_link TEXT, tiktok_link TEXT,
                  created_at TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS comments
                 (id INTEGER PRIMARY KEY, video_id INTEGER, platform TEXT,
                  comment_text TEXT, suggested_reply TEXT, replied BOOLEAN,
                  created_at TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS topics
                 (id INTEGER PRIMARY KEY, topic TEXT, trending_score INTEGER,
                  top_countries TEXT, analyzed_at TIMESTAMP)''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn