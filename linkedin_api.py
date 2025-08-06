import os
import requests
import logging
import json
import time
from urllib.parse import quote

logger = logging.getLogger(__name__)

def refresh_access_token():
    """
    Refresh LinkedIn access token using the refresh token
    Returns the new access token if successful
    """
    client_id = os.environ.get("LINKEDIN_CLIENT_ID")
    client_secret = os.environ.get("LINKEDIN_CLIENT_SECRET")
    refresh_token = os.environ.get("LINKEDIN_REFRESH_TOKEN")
    
    # Check if we have all required credentials
    if not all([client_id, client_secret, refresh_token]):
        logger.warning("Missing LinkedIn OAuth credentials for token refresh")
        return None
    
    # Prepare the token refresh request
    token_url = "https://www.linkedin.com/oauth/v2/accessToken"
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": client_id,
        "client_secret": client_secret
    }
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    try:
        logger.info("Requesting new LinkedIn access token")
        response = requests.post(token_url, data=payload, headers=headers)
        
        if response.status_code == 200:
            token_data = response.json()
            new_access_token = token_data.get("access_token")
            print("Access token : " + new_access_token)
            # We could update LINKEDIN_ACCESS_TOKEN environment variable here
            # but that won't persist beyond the current process
            # Instead, return the token so it can be used directly
            logger.info("Successfully refreshed LinkedIn access token")
            return new_access_token
        else:
            logger.error(f"Failed to refresh token: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        logger.error(f"Error refreshing LinkedIn token: {str(e)}")
        return None

def fetch_linkedin_posts():
    """
    Fetch posts from LinkedIn organization using the provided API parameters
    Uses the LinkedIn API to get posts from a specific organization
    Automatically refreshes access token if available credentials
    """
    # API parameters
    org_id = os.environ.get("LINKEDIN_ORG_ID", "106757109")
    count = os.environ.get("LINKEDIN_POST_COUNT", "10")
    
    # Get the access token, first from environment variable
    access_token = os.environ.get("LINKEDIN_ACCESS_TOKEN")
    
    # Build the API URL with parameters
    base_url = "https://api.linkedin.com/rest/posts"
    query_params = f"q=author&author=urn%3Ali%3Aorganization%3A{org_id}&count={count}&sortBy=LAST_MODIFIED"
    url = f"{base_url}?{query_params}"
    
    # First attempt with existing token
    if access_token:
        try:
            posts = _make_linkedin_request(url, access_token)
            if posts is not None:
                return posts
        except Exception as e:
            # If the request fails, it might be due to an expired token
            logger.warning(f"Request with existing token failed: {str(e)}")
    
    # If we get here, either we had no token or the existing one failed
    # Try to refresh the token and make a new request
    new_token = refresh_access_token()
    if new_token:
        try:
            posts = _make_linkedin_request(url, new_token)
            if posts is not None:
                return posts
        except Exception as e:
            logger.error(f"Request with refreshed token failed: {str(e)}")
    
    # If we still don't have a valid token, raise an error
    if not access_token and not new_token:
        logger.error("No LinkedIn access token available")
        raise ValueError("LinkedIn access token not provided and could not be refreshed. Set LINKEDIN_ACCESS_TOKEN environment variable or provide refresh credentials.")
    
    # If we got here, both attempts failed
    raise Exception("Failed to fetch LinkedIn posts with both existing and refreshed tokens")

def _make_linkedin_request(url, access_token):
    """Helper function to make the actual API request to LinkedIn"""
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
            return None
    
    except requests.RequestException as e:
        logger.error(f"Request failed: {str(e)}")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LinkedIn API response: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise
