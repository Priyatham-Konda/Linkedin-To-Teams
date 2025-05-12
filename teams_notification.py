import requests
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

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
            return f"https://www.linkedin.com/feed/update/{post_numeric_id}/"
    except Exception as e:
        logger.error(f"Error formatting post URL: {str(e)}")
    
    # Fallback to returning just the ID if we can't format it
    return f"Post ID: {post_id}"

def send_teams_notification(post, webhook_url):
    """
    Send a notification to Microsoft Teams via webhook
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
