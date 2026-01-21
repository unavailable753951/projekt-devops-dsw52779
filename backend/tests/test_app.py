import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models import GameScore, db

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_new_game_endpoint(client):
    """Test /api/new-game endpoint"""
    response = client.get('/api/new-game')
    assert response.status_code == 200
    data = response.get_json()
    
    assert 'winning_number' in data
    assert 'correct_button' in data
    assert isinstance(data['winning_number'], int)
    assert isinstance(data['correct_button'], int)
    assert 0 <= data['winning_number'] <= 9
    assert 0 <= data['correct_button'] <= 3

def test_guess_endpoint_correct(client):
    """Test correct guess"""
    # First get game state
    game_response = client.get('/api/new-game')
    game_data = game_response.get_json()
    
    # Make correct guess
    guess_data = {
        'player_name': 'TestPlayer',
        'selected_button': game_data['correct_button'],
        'winning_number': game_data['winning_number'],
        'correct_button': game_data['correct_button'],
        'current_score': 0,
        'current_combo': 0
    }
    
    response = client.post('/api/guess', json=guess_data)
    assert response.status_code == 200
    
    data = response.get_json()
    assert data['success'] == True
    assert 'new_winning_number' in data
    assert 'new_correct_button' in data

def test_guess_endpoint_incorrect(client):
    """Test incorrect guess"""
    # Make incorrect guess
    guess_data = {
        'player_name': 'TestPlayer',
        'selected_button': 0,
        'winning_number': 5,
        'correct_button': 1,  # Different button
        'current_score': 10,
        'current_combo': 3
    }
    
    response = client.post('/api/guess', json=guess_data)
    assert response.status_code == 200
    
    data = response.get_json()
    assert data['success'] == False
    assert data['combo'] == 0  # Combo should reset

def test_scores_endpoint(client):
    """Test /api/scores endpoint"""
    # Add some test scores
    with client.application.app_context():
        scores = [
            GameScore(player_name='Player1', score=100, combo=10),
            GameScore(player_name='Player2', score=90, combo=9),
            GameScore(player_name='Player3', score=80, combo=8),
        ]
        db.session.add_all(scores)
        db.session.commit()
    
    response = client.get('/api/scores')
    assert response.status_code == 200
    
    data = response.get_json()
    assert 'top_all_time' in data
    assert 'top_today' in data
    assert len(data['top_all_time']) == 3

def test_stats_endpoint(client):
    """Test /api/stats endpoint"""
    # Add test data
    with client.application.app_context():
        scores = [
            GameScore(player_name='Player1', score=100, combo=10),
            GameScore(player_name='Player2', score=200, combo=20),
        ]
        db.session.add_all(scores)
        db.session.commit()
    
    response = client.get('/api/stats')
    assert response.status_code == 200
    
    data = response.get_json()
    assert 'total_games' in data
    assert 'total_players' in data
    assert 'average_score' in data
    assert data['total_games'] == 2
    assert data['total_players'] == 2
    assert data['average_score'] == 150.0