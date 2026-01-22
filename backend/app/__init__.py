from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    # Konfiguracja bazy danych
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL', 
        'postgresql://user:password@db:5432/game_db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        # Importuj i zarejestruj routes
        from . import routes
        routes.init_routes(app)
        
        # Stwórz tabele jeśli nie istnieją
        db.create_all()
    
    return app