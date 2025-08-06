import os
import logging
from flask import Flask, render_template, request, jsonify
from post_storage import PostStorage
from linkedin_api import fetch_linkedin_posts
from teams_notification import send_teams_notification

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "linkedin-monitor-secret-key")

# Initialize post storage
post_storage = PostStorage()

@app.route('/')
def index():
    """Render the main status page"""   
    stored_posts = post_storage.get_all_posts()
    return render_template('index.html', post_count=len(stored_posts), posts=stored_posts)

@app.route('/check-posts', methods=['GET', 'POST'])
def check_posts():
    """
    Endpoint to check for new LinkedIn posts
    This can be triggered by external services (e.g., cron jobs)
    """
    try:
        # Get Teams webhook URL from environment or request
        teams_webhook_url = os.environ.get("TEAMS_WEBHOOK_URL")
        if request.method == 'POST' and request.json:
            if 'webhook_url' in request.json:
                teams_webhook_url = request.json['webhook_url']
        
        if not teams_webhook_url:
            logger.warning("Teams webhook URL not provided")
            return jsonify({
                "status": "error",
                "message": "Teams webhook URL not provided. Set TEAMS_WEBHOOK_URL environment variable or provide in request body."
            }), 400
        
        # Fetch LinkedIn posts
        logger.info("Fetching LinkedIn posts...")
        posts = fetch_linkedin_posts()
        
        if not posts:
            logger.warning("No posts returned from LinkedIn API")
            return jsonify({
                "status": "warning",
                "message": "No posts returned from LinkedIn API"
            })
        
        # Process posts and detect new ones
        new_posts = []
        for post in posts:
            post_id = post.get('id')
            if post_id and not post_storage.post_exists(post_id):
                logger.info(f"New post detected: {post_id}")
                post_storage.save_post(post_id, post)
                new_posts.append(post)
        
        # Send notifications for new posts
        notification_results = []
        for post in new_posts:
            notification_result = send_teams_notification(post, teams_webhook_url)
            notification_results.append({
                "post_id": post.get('id'),
                "notification_sent": notification_result
            })
        
        return jsonify({
            "status": "success",
            "posts_checked": len(posts),
            "new_posts": len(new_posts),
            "notification_results": notification_results
        })
        
    except Exception as e:
        logger.error(f"Error checking posts: {str(e)}")
        return jsonify({
            "status": "error",
            "message": f"Error checking posts: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
