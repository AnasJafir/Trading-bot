"""
Bot de Trading ICT (Inner Circle Trader)
Application Flask pour l'analyse de marché et le trading automatisé
"""

from flask import Flask
from flask_cors import CORS

def create_app():
    """Factory function pour créer l'application Flask"""
    app = Flask(__name__, 
                template_folder='../frontend/templates',
                static_folder='../frontend/static')
    CORS(app)  # Permet les requêtes cross-origin pour le frontend
    
    # Configuration
    app.config['SECRET_KEY'] = 'ict-trading-bot-secret-key'
    app.config['JSON_SORT_KEYS'] = False
    
    # Enregistrement des blueprints
    from app.routes import main_bp, api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app
