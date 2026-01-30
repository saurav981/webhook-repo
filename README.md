# GitHub Webhook Receiver - webhook-repo

A Flask application that receives GitHub webhook events (Push, Pull Request, Merge) and displays them in a clean, real-time web interface.

## Features

- ✅ Receives GitHub webhooks for Push, Pull Request, and Merge events
- ✅ Stores events in MongoDB with proper schema
- ✅ Clean, modern UI that auto-refreshes every 15 seconds
- ✅ Real-time event monitoring with connection status
- ✅ Responsive design for desktop and mobile

## Tech Stack

- **Backend**: Flask, Flask-PyMongo, Flask-CORS
- **Database**: MongoDB Atlas
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Development**: Python 3.8+

## Project Structure

```
webhook-repo/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── extensions.py            # MongoDB setup
│   ├── webhook/
│   │   ├── __init__.py
│   │   └── routes.py           # Webhook receiver endpoint
│   ├── ui/
│   │   ├── __init__.py
│   │   └── routes.py           # API endpoint for events
│   ├── templates/
│   │   └── index.html          # Main UI template
│   └── static/
│       ├── css/
│       │   └── style.css       # Styles
│       └── js/
│           └── app.js          # Frontend logic
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
├── .env.example                # Environment variables template
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- MongoDB Atlas account (free tier works fine)
- ngrok account (for local testing with GitHub webhooks)
- Git

### 2. Clone the Repository

```bash
git clone <your-webhook-repo-url>
cd webhook-repo
```

### 3. Create Virtual Environment

```bash
# Install virtualenv if you don't have it
pip install virtualenv
OR
py -m pip install virtualenv

# Create virtual environment
virtualenv venv
OR
py -m virtualenv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Set Up MongoDB Atlas

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free account or log in
3. Create a new cluster (free tier M0 is sufficient)
4. Click "Connect" on your cluster
5. Choose "Connect your application"
6. Copy the connection string (it looks like: `mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/`)
7. Replace `<username>` and `<password>` with your database credentials
8. Add your database name at the end: `mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/github_webhooks`

### 6. Configure Environment Variables

1. Copy `.env.example` to `.env`:

   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your MongoDB connection string:
   ```env
   MONGODB_URI=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/github_webhooks?retryWrites=true&w=majority
   DATABASE_NAME=github_webhooks
   COLLECTION_NAME=events
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   ```

### 7. Run the Application

```bash
python run.py
```

The application will start on `http://localhost:5000`

### 8. Set Up ngrok (For GitHub Webhooks)

Since GitHub webhooks need a public URL, you'll need to use ngrok for local development:

1. Download and install [ngrok](https://ngrok.com/download)
2. Sign up for a free ngrok account
3. Authenticate ngrok with your token:
   ```bash
   ngrok config add-authtoken <your-token>
   ```
4. Start ngrok tunnel:
   ```bash
   ngrok http 5000
   ```
5. Copy the HTTPS forwarding URL (e.g., `https://abc123.ngrok.io`)

### 9. Configure GitHub Webhook (in action-repo)

1. Go to your `action-repo` repository on GitHub
2. Navigate to **Settings** → **Webhooks** → **Add webhook**
3. Configure:
   - **Payload URL**: `https://your-ngrok-url.ngrok.io/webhook/receiver`
   - **Content type**: `application/json`
   - **Which events**: Select individual events:
     - ✅ Pushes
     - ✅ Pull requests
   - **Active**: ✅ Checked
4. Click **Add webhook**

## API Endpoints

### Webhook Receiver

```
POST /webhook/receiver
```

Receives GitHub webhook events and stores them in MongoDB.

### Get Events

```
GET /api/events
```

Returns all stored events in JSON format (latest first, limited to 50).

### Home Page

```
GET /
```

Displays the web interface for monitoring events.

## MongoDB Schema

The application stores events with the following schema:

| Field         | Type     | Description                                             |
| ------------- | -------- | ------------------------------------------------------- |
| `_id`         | ObjectID | MongoDB default ID                                      |
| `request_id`  | string   | Git commit hash (for Push) or PR ID (for Pull Requests) |
| `author`      | string   | GitHub username of the person who performed the action  |
| `action`      | string   | Event type: "PUSH", "PULL_REQUEST", or "MERGE"          |
| `from_branch` | string   | Source branch (empty for Push events)                   |
| `to_branch`   | string   | Target branch                                           |
| `timestamp`   | string   | Datetime string in UTC format                           |

## Event Display Formats

### PUSH

```
{author} pushed to {to_branch}
Example: "Travis" pushed to "staging" on 1st April 2021 - 9:30 PM UTC
```

### PULL_REQUEST

```
{author} submitted a pull request from {from_branch} to {to_branch}
Example: "Travis" submitted a pull request from "staging" to "master" on 1st April 2021 - 9:00 AM UTC
```

### MERGE

```
{author} merged branch {from_branch} to {to_branch}
Example: "Travis" merged branch "dev" to "master" on 2nd April 2021 - 12:00 PM UTC
```

## Testing

### Test the Webhook Receiver

1. Make sure your Flask app is running
2. Make sure ngrok is running and connected
3. Perform actions in your `action-repo`:
   - Make a commit and push to GitHub
   - Create a pull request
   - Merge a pull request

4. Check the web interface at `http://localhost:5000` to see events appear

### Test Locally (Without GitHub)

You can test the webhook endpoint using curl:

```bash
# Test PUSH event
curl -X POST http://localhost:5000/webhook/receiver \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: push" \
  -d '{
    "ref": "refs/heads/main",
    "after": "abc123def456",
    "pusher": {"name": "testuser"}
  }'

# Test PULL_REQUEST event
curl -X POST http://localhost:5000/webhook/receiver \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: pull_request" \
  -d '{
    "action": "opened",
    "pull_request": {
      "id": 12345,
      "user": {"login": "testuser"},
      "head": {"ref": "feature-branch"},
      "base": {"ref": "main"}
    }
  }'
```

## Troubleshooting

### MongoDB Connection Issues

- Verify your connection string is correct
- Make sure your IP address is whitelisted in MongoDB Atlas (Network Access)
- Check that your database user has proper permissions

### Webhooks Not Received

- Verify ngrok is running and the URL is correct
- Check GitHub webhook delivery history (Settings → Webhooks → Recent Deliveries)
- Make sure Flask app is running
- Check Flask console for error messages

### UI Not Updating

- Check browser console for JavaScript errors
- Verify the `/api/events` endpoint returns data
- Clear browser cache and refresh

## Production Deployment

For production deployment, consider:

1. **Use a production WSGI server** (Gunicorn):

   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 run:app
   ```

2. **Deploy to a platform**:
   - Heroku
   - Render
   - Railway
   - DigitalOcean App Platform

3. **Environment variables**: Set all environment variables on your hosting platform

4. **Security**:
   - Use strong SECRET_KEY
   - Enable HTTPS
   - Add webhook signature verification (optional but recommended)

## License

This project is created for educational/assessment purposes.

## Support

For issues or questions, please create an issue in the repository.
