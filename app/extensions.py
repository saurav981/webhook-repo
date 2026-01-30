from flask_pymongo import PyMongo
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize PyMongo
mongo = PyMongo()

def init_db(app):
    """Initialize MongoDB connection"""
    mongo.init_app(app)
    
def get_collection():
    """Get the events collection"""
    db_name = os.getenv('DATABASE_NAME', 'github_webhooks')
    collection_name = os.getenv('COLLECTION_NAME', 'events')
    
    return mongo.cx[db_name][collection_name]