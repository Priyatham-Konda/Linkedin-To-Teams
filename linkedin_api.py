import os
import requests
import logging
import json
from urllib.parse import quote

logger = logging.getLogger(__name__)

def fetch_linkedin_posts():
    """
    Fetch posts from LinkedIn organization using the provided API parameters
    Uses the LinkedIn API to get posts from a specific organization
    """
    # API parameters
    org_id = os.environ.get("LINKEDIN_ORG_ID", "106757109")
    count = os.environ.get("LINKEDIN_POST_COUNT", "10")
    
    # Authorization token should be provided as environment variable
    access_token = os.environ.get("LINKEDIN_ACCESS_TOKEN")
    if not access_token:
        logger.error("LinkedIn access token not provided")
        raise ValueError("LinkedIn access token not provided. Set LINKEDIN_ACCESS_TOKEN environment variable.")
    
    # Build the API URL with parameters
    base_url = "https://api.linkedin.com/rest/posts"
    query_params = f"q=author&author=urn%3Ali%3Aorganization%3A{org_id}&count={count}&sortBy=LAST_MODIFIED"
    url = f"{base_url}?{query_params}"
    
    # Set up headers
    headers = {
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": "202411",
        "X-RestLi-Method": "FINDER",
        "Authorization": f"Bearer {access_token}"
    }
    
    try:
        logger.info(f"Making request to LinkedIn API: {url}")
        response = requests.get(url, headers=headers)
        
        # Handle API response
        if response.status_code == 200:
            data = response.json()
            posts = data.get("elements", [])
            logger.info(f"Successfully fetched {len(posts)} posts from LinkedIn")
            return posts
        else:
            logger.error(f"LinkedIn API error: {response.status_code} - {response.text}")
            raise Exception(f"LinkedIn API returned {response.status_code}: {response.text}")
    
    except requests.RequestException as e:
        logger.error(f"Request failed: {str(e)}")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LinkedIn API response: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise
