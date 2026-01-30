from flask import Flask, render_template
from flask_cors import CORS
from app.extensions import mongo, init_db
from app.webhook.routes import webhook
from app.ui.routes import ui
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    # Enable CORS for all routes
    CORS(app)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['MONGO_URI'] = os.getenv('MONGODB_URI')
    
    # Initialize MongoDB
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(webhook)
    app.register_blueprint(ui)
    
    # Root route
    @app.route('/')
    def index():
        return render_template('index.html')
    
    return app