import requests
import logging
import json
from datetime import datetime
from notification_queue import NotificationQueue

logger = logging.getLogger(__name__)
notification_queue = NotificationQueue()

def process_notification_queue():
    """Process any pending notifications in the queue"""
    pending = notification_queue.get_pending_notifications()
    logger.info(f"Processing {len(pending)} notifications from queue")
    
    for index, item in enumerate(pending):
        post_id = item["post"].get("id", "Unknown ID")
        
        # Attempt to send the notification
        try:
            success = _send_teams_notification(item["post"], item["webhook_url"])
            
            if success:
                logger.info(f"Successfully sent queued notification: {post_id}")
                notification_queue.remove_from_queue(index)
            else:
                logger.warning(f"Failed to send notification from queue: {post_id}")
                # Keep in queue for retry, update attempt count
                notification_queue.update_attempts(index)
                
                # If max attempts reached, log and remove
                if item.get("attempts", 0) >= 3:
                    logger.error(f"Maximum retry attempts reached for notification: {post_id}")
                    notification_queue.remove_from_queue(index)
                    
        except Exception as e:
            logger.error(f"Error processing queued notification {post_id}: {str(e)}")
            notification_queue.update_attempts(index)

def format_post_url(post_id):
    """
    Format a LinkedIn post ID into a shareable URL
    
    LinkedIn post IDs are in the format: urn:li:share:1234567890
    We extract the numeric ID at the end to create a URL
    """
    try:
        # Extract the numeric ID from the URN
        if ":" in post_id:
            post_numeric_id = post_id.split(":")[-1]
            return f"https://www.linkedin.com/feed/update/urn:li:share:{post_numeric_id}/"
    except Exception as e:
        logger.error(f"Error formatting post URL: {str(e)}")
    
    # Fallback to returning just the ID if we can't format it
    return f"Post ID: {post_id}"

def _send_teams_notification(post, webhook_url):
    """
    Internal function to send a notification to Microsoft Teams via webhook
    """
    try:
        # Extract post details
        post_id = post.get('id', 'Unknown ID')
        post_text = post.get('commentary', 'No content')
        created_timestamp = post.get('createdAt')
        
        # Format the creation date if available
        if created_timestamp:
            # LinkedIn timestamps are in milliseconds
            created_date = datetime.fromtimestamp(created_timestamp / 1000).strftime('%Y-%m-%d %H:%M:%S')
        else:
            created_date = 'Unknown'
        
        # Create a shareable URL for the post
        post_url = format_post_url(post_id)
        
        # Format the Teams message card
        teams_message = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": "0076D7",
            "summary": "New LinkedIn Post Detected",
            "sections": [{
                "activityTitle": "New LinkedIn Post Detected",
                "activitySubtitle": f"Posted on: {created_date}",
                "facts": [
                    {
                        "name": "Post ID",
                        "value": post_id
                    },
                    {
                        "name": "Content",
                        "value": post_text
                    }
                ],
                "markdown": True
            }],
            "potentialAction": [
                {
                    "@type": "OpenUri",
                    "name": "View Post",
                    "targets": [
                        { "os": "default", "uri": post_url }
                    ]
                }
            ]
        }
        
        # Send the notification to Teams
        logger.info(f"Sending notification to Teams for post: {post_id}")
        response = requests.post(
            webhook_url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(teams_message)
        )
        
        # Check response
        if response.status_code == 200:
            logger.info(f"Successfully sent Teams notification for post: {post_id}")
            return True
        else:
            logger.error(f"Failed to send Teams notification: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error sending Teams notification: {str(e)}")
        return False

def send_teams_notification(post, webhook_url):
    """
    Public function to send a notification to Microsoft Teams
    First pushes to queue, then processes queue to send to Teams
    """
    # Add to queue first for tracking and fail-safe
    post_id = post.get('id', 'Unknown ID')
    logger.info(f"Adding notification to queue for post: {post_id}")
    notification_queue.add_to_queue(post, webhook_url)
    
    # Process the queue to send notifications
    process_notification_queue()
    
    return True  # Return true since the message is queued successfully
