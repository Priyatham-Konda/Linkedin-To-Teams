import os
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class PostStorage:
    """
    A simple file-based storage for LinkedIn posts
    """
    
    def __init__(self, storage_file="linkedin_posts.json"):
        """Initialize the post storage with a file path"""
        self.storage_file = storage_file
        self._ensure_storage_exists()
    
    def _ensure_storage_exists(self):
        """Create the storage file if it doesn't exist"""
        if not os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'w') as f:
                    json.dump({}, f)
                logger.info(f"Created new post storage file: {self.storage_file}")
            except Exception as e:
                logger.error(f"Failed to create storage file: {str(e)}")
    
    def _load_posts(self):
        """Load posts from the storage file"""
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logger.error("Invalid JSON in storage file. Creating new storage.")
            with open(self.storage_file, 'w') as f:
                json.dump({}, f)
            return {}
        except Exception as e:
            logger.error(f"Error loading posts: {str(e)}")
            return {}
    
    def _save_posts(self, posts):
        """Save posts to the storage file"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(posts, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Error saving posts: {str(e)}")
            return False
    
    def post_exists(self, post_id):
        """Check if a post already exists in storage"""
        posts = self._load_posts()
        return post_id in posts
    
    def save_post(self, post_id, post_data):
        """Save a new post to storage"""
        posts = self._load_posts()
        posts[post_id] = {
            "data": post_data,
            "first_seen": datetime.now().isoformat(),
            "notification_sent": True
        }
        return self._save_posts(posts)
    
    def get_post(self, post_id):
        """Get a specific post by ID"""
        posts = self._load_posts()
        return posts.get(post_id)
    
    def get_all_posts(self):
        """Get all stored posts"""
        return self._load_posts()
