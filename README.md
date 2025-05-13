# LinkedIn Post Monitor

A Flask application that monitors LinkedIn organization posts and sends notifications to Microsoft Teams when new posts are detected.

## Features

- Monitors LinkedIn organization pages for new posts
- Sends notifications to Microsoft Teams when new posts are detected
- Maintains a simple file-based storage system for tracking posts
- Provides a web dashboard to view tracked posts
- Automatically refreshes LinkedIn access tokens

## Installation and Setup

### Prerequisites

- Python 3.11 or higher
- LinkedIn API credentials (Client ID, Client Secret, Access Token, Refresh Token)
- Microsoft Teams webhook URL

### Local Installation

1. Clone the repository
   ```
   git clone <repository-url>
   cd linkedin-post-monitor
   ```

2. Create a virtual environment and install dependencies
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install flask flask-sqlalchemy gunicorn psycopg2-binary requests email-validator
   ```

3. Set up environment variables (or create a .env file)
   ```
   export LINKEDIN_ACCESS_TOKEN="your_access_token"
   export LINKEDIN_REFRESH_TOKEN="your_refresh_token"
   export LINKEDIN_CLIENT_ID="your_client_id"
   export LINKEDIN_CLIENT_SECRET="your_client_secret"
   export TEAMS_WEBHOOK_URL="your_teams_webhook_url"
   export LINKEDIN_ORG_ID="106757109"  # Default, change if needed
   ```

4. Run the application
   ```
   python main.py
   ```

5. Access the web dashboard at http://localhost:5000

### Using with Gunicorn (Production)

For production deployment, use Gunicorn:

```
gunicorn --bind 0.0.0.0:5000 --reuse-port --reload main:app
```

## API Endpoints

- `GET /`: Main dashboard
- `GET /check-posts`: Trigger a check for new LinkedIn posts
- `POST /check-posts`: Trigger a check with custom webhook URL in request body

## Automatic Token Refresh

The application automatically refreshes LinkedIn access tokens using the refresh token when needed. You'll need to provide:

- LINKEDIN_CLIENT_ID
- LINKEDIN_CLIENT_SECRET
- LINKEDIN_REFRESH_TOKEN

## Teams Notification Format

Notifications sent to Teams include:
- Post content
- Post creation timestamp
- Direct link to the LinkedIn post

## File Storage

The application uses a simple JSON file (`linkedin_posts.json`) to store information about tracked posts. This file is automatically created if it doesn't exist.

## System Requirements

- Minimal CPU usage
- ~100MB of RAM
- Negligible disk space (~1MB)