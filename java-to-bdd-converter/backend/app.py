"""
Main Flask Application Entry Point
Java to BDD Converter Web Application

This is the main entry point for the Flask backend server.
The server runs on port 5000 (DO NOT CHANGE).
"""

import sys
import os

# Add the backend directory to Python path for proper imports
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from flask import Flask
from flask_cors import CORS
from services.folder_service import folder_bp
from services.file_service import file_bp
from services.bdd_generator_service import bdd_bp
from services.analysis_service import analysis_bp
from services.rag_service import rag_bp

app = Flask(__name__)

# Enable CORS for frontend communication (frontend runs on port 3000)
# Allow all origins during development
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Register blueprints for different services
app.register_blueprint(folder_bp, url_prefix='/api/folders')
app.register_blueprint(file_bp, url_prefix='/api/files')
app.register_blueprint(bdd_bp, url_prefix='/api/bdd')
app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
app.register_blueprint(rag_bp, url_prefix='/api/rag')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return {'status': 'healthy', 'message': 'Java to BDD Converter API is running'}


if __name__ == '__main__':
    # Backend runs on port 5000 (DO NOT CHANGE)
    app.run(debug=True, port=5000, host='0.0.0.0')
