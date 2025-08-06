import os
import json
import logging
from datetime import datetime

# Configure logging specifically for the notification queue
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Create a file handler
queue_handler = logging.FileHandler('notification_queue.log')
queue_handler.setLevel(logging.DEBUG)

# Create a formatter
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
queue_handler.setFormatter(formatter)

# Add the handler to the logger
logger.addHandler(queue_handler)

class NotificationQueue:
    def __init__(self, queue_file="notification_queue.json"):
        self.queue_file = queue_file
        logger.info(f"Initializing notification queue with file: {queue_file}")
        self._ensure_queue_exists()
    
    def _ensure_queue_exists(self):
        """Create the queue file if it doesn't exist"""
        if not os.path.exists(self.queue_file):
            try:
                with open(self.queue_file, 'w') as f:
                    json.dump([], f)
                logger.info(f"Created new notification queue file: {self.queue_file}")
            except Exception as e:
                logger.error(f"Failed to create queue file: {str(e)}")
    
    def _load_queue(self):
        """Load queued notifications from file"""
        try:
            with open(self.queue_file, 'r') as f:
                queue = json.load(f)
                logger.debug(f"Loaded queue with {len(queue)} items")
                return queue
        except json.JSONDecodeError:
            logger.error("Invalid JSON in queue file. Creating new queue.")
            with open(self.queue_file, 'w') as f:
                json.dump([], f)
            return []
        except Exception as e:
            logger.error(f"Error loading queue: {str(e)}")
            return []
    
    def _save_queue(self, queue):
        """Save queue to file"""
        try:
            with open(self.queue_file, 'w') as f:
                json.dump(queue, f, indent=2)
            logger.debug(f"Saved queue with {len(queue)} items")
            return True
        except Exception as e:
            logger.error(f"Error saving queue: {str(e)}")
            return False
    
    def add_to_queue(self, post, webhook_url):
        """Add a notification to the queue"""
        queue = self._load_queue()
        post_id = post.get('id', 'Unknown ID')
        queue_item = {
            "post": post,
            "webhook_url": webhook_url,
            "timestamp": datetime.now().isoformat(),
            "attempts": 0,
            "status": "pending"
        }
        queue.append(queue_item)
        logger.info(f"Added notification for post {post_id} to queue")
        return self._save_queue(queue)
    
    def get_pending_notifications(self):
        """Get all pending notifications in the queue"""
        queue = self._load_queue()
        pending_count = len(queue)
        logger.debug(f"Retrieved {pending_count} pending notifications from queue")
        return queue
    
    def remove_from_queue(self, index):
        """Remove a notification from the queue"""
        queue = self._load_queue()
        if 0 <= index < len(queue):
            removed_item = queue.pop(index)
            post_id = removed_item["post"].get("id", "Unknown ID")
            logger.info(f"Removed notification for post {post_id} from queue")
            return self._save_queue(queue)
        logger.warning(f"Attempted to remove invalid index {index} from queue")
        return False
    
    def update_attempts(self, index):
        """Update the attempt count for a notification"""
        queue = self._load_queue()
        if 0 <= index < len(queue):
            queue[index]["attempts"] = queue[index].get("attempts", 0) + 1
            post_id = queue[index]["post"].get("id", "Unknown ID")
            attempts = queue[index]["attempts"]
            logger.info(f"Updated attempts for post {post_id} to {attempts}")
            return self._save_queue(queue)
        logger.warning(f"Attempted to update attempts for invalid index {index}")
        return False
    
    def clear_queue(self):
        """Clear all notifications from the queue"""
        logger.info("Clearing all notifications from queue")
        return self._save_queue([])
    
    def get_queue_status(self):
        """Get the current status of the queue"""
        queue = self._load_queue()
        status = {
            "total": len(queue),
            "pending": sum(1 for item in queue if item.get("status") == "pending"),
            "failed": sum(1 for item in queue if item.get("attempts", 0) >= 3)
        }
        logger.debug(f"Queue status: {status}")
        return status
