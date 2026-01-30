from flask import Blueprint, jsonify
from app.extensions import get_collection
from bson import json_util
import json

ui = Blueprint('ui', __name__, url_prefix='/api')

@ui.route('/events', methods=['GET'])
def get_events():
    """
    Get all events from MongoDB, sorted by most recent first
    """
    try:
        collection = get_collection()
        
        # Fetch all events, sorted by _id descending (most recent first)
        events = list(collection.find().sort('_id', -1).limit(50))
        
        # Convert MongoDB documents to JSON-serializable format
        events_json = json.loads(json_util.dumps(events))
        
        return jsonify(events_json), 200
        
    except Exception as e:
        print(f"Error fetching events: {str(e)}")
        return jsonify({"error": "Failed to fetch events"}), 500