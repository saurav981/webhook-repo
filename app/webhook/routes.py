from flask import Blueprint, json, request, jsonify
from app.extensions import get_collection
from datetime import datetime
import traceback

webhook = Blueprint('webhook', __name__, url_prefix='/webhook')

@webhook.route('/receiver', methods=["POST"])
def receiver():
    """
    Receive GitHub webhook events and store them in MongoDB
    """
    try:
        # Get the webhook payload
        payload = request.json
        
        if not payload:
            return jsonify({"error": "No payload received"}), 400
        
        # Determine the event type from headers
        event_type = request.headers.get('X-GitHub-Event', '')
        
        # Extract data based on event type
        event_data = extract_event_data(payload, event_type)
        
        if event_data:
            # Get MongoDB collection
            collection = get_collection()
            
            # Insert the event into MongoDB
            result = collection.insert_one(event_data)
            
            return jsonify({
                "message": "Event stored successfully",
                "id": str(result.inserted_id)
            }), 200
        else:
            return jsonify({"message": "Event type not supported or invalid data"}), 200
            
    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        traceback.print_exc()
        return jsonify({"error": "Internal server error"}), 500


def extract_event_data(payload, event_type):
    """
    Extract relevant data from GitHub webhook payload based on event type
    
    Schema fields:
    - request_id: string (commit hash for push, PR ID for pull requests)
    - author: string (GitHub username)
    - action: string (PUSH, PULL_REQUEST, MERGE)
    - from_branch: string (source branch)
    - to_branch: string (target branch)
    - timestamp: string (datetime in UTC)
    """
    
    try:
        event_data = {}
        
        if event_type == 'push':
            # PUSH event
            event_data = {
                'request_id': payload.get('after', ''),  # commit hash
                'author': payload.get('pusher', {}).get('name', 'Unknown'),
                'action': 'PUSH',
                'from_branch': '',  # Not applicable for push
                'to_branch': payload.get('ref', '').replace('refs/heads/', ''),
                'timestamp': datetime.utcnow().strftime('%d %B %Y - %I:%M %p UTC')
            }
            
        elif event_type == 'pull_request':
            # PULL_REQUEST event
            pr = payload.get('pull_request', {})
            action = payload.get('action', '')
            
            # Check if it's a merge (closed + merged)
            if action == 'closed' and pr.get('merged', False):
                event_data = {
                    'request_id': str(pr.get('id', '')),
                    'author': pr.get('user', {}).get('login', 'Unknown'),
                    'action': 'MERGE',
                    'from_branch': pr.get('head', {}).get('ref', ''),
                    'to_branch': pr.get('base', {}).get('ref', ''),
                    'timestamp': datetime.utcnow().strftime('%d %B %Y - %I:%M %p UTC')
                }
            elif action == 'opened':
                # Regular pull request
                event_data = {
                    'request_id': str(pr.get('id', '')),
                    'author': pr.get('user', {}).get('login', 'Unknown'),
                    'action': 'PULL_REQUEST',
                    'from_branch': pr.get('head', {}).get('ref', ''),
                    'to_branch': pr.get('base', {}).get('ref', ''),
                    'timestamp': datetime.utcnow().strftime('%d %B %Y - %I:%M %p UTC')
                }
        
        return event_data if event_data else None
        
    except Exception as e:
        print(f"Error extracting event data: {str(e)}")
        traceback.print_exc()
        return None