from flask import request, jsonify
from . import db
from .models import GameScore
import random
from datetime import datetime, timedelta

def init_routes(app):
    @app.route('/')
    def index():
        return jsonify({
            'message': 'Gra Losowa API',
            'version': '1.0.0',
            'endpoints': ['/api/new-game', '/api/guess', '/api/scores', '/api/stats']
        })
    
    @app.route('/api/')
    def api_index():
        return jsonify({
            'message': 'Game API is running',
            'status': 'ok',
            'endpoints': {
                'new_game': '/api/new-game',
                'guess': '/api/guess',
                'scores': '/api/scores',
                'stats': '/api/stats'
            }
        })
    
    @app.route('/api/new-game', methods=['GET'])
    def new_game():
        winning_number = random.randint(0, 9)
        correct_button = random.randint(0, 3)
        
        return jsonify({
            'winning_number': winning_number,
            'correct_button': correct_button,
            'buttons': ['?', '?', '?', '?'],
            'message': 'Wybierz przycisk z poprawną cyfrą!'
        })
    
    @app.route('/api/guess', methods=['POST'])
    def make_guess():
        try:
            data = request.get_json()
            if not data:
                return jsonify({'error': 'No JSON data provided'}), 400
                
            player_name = data.get('player_name', 'Anonim')
            selected_button = data.get('selected_button')
            winning_number = data.get('winning_number')
            correct_button = data.get('correct_button')
            current_score = data.get('current_score', 0)
            current_combo = data.get('current_combo', 0)
            
            if selected_button == correct_button:
                current_combo += 1
                current_score += current_combo
                
                score = GameScore(
                    player_name=player_name,
                    score=current_score,
                    combo=current_combo
                )
                db.session.add(score)
                db.session.commit()
                
                new_winning = random.randint(0, 9)
                new_correct = random.randint(0, 3)
                
                return jsonify({
                    'success': True,
                    'message': 'Trafiony!',
                    'score': current_score,
                    'combo': current_combo,
                    'new_winning_number': new_winning,
                    'new_correct_button': new_correct
                })
            else:
                return jsonify({
                    'success': False,
                    'message': 'Pudło! Spróbuj ponownie.',
                    'score': current_score,
                    'combo': 0
                })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/scores', methods=['GET'])
    def get_scores():
        try:
            top_scores = GameScore.query.order_by(GameScore.score.desc()).limit(10).all()
            
            today = datetime.utcnow().date()
            today_scores = GameScore.query.filter(
                db.func.date(GameScore.created_at) == today
            ).order_by(GameScore.score.desc()).limit(10).all()
            
            return jsonify({
                'top_all_time': [score.to_dict() for score in top_scores],
                'top_today': [score.to_dict() for score in today_scores]
            })
        except Exception as e:
            return jsonify({'error': str(e), 'scores': []})
    
    @app.route('/api/stats', methods=['GET'])
    def get_stats():
        try:
            total_games = GameScore.query.count()
            total_players = GameScore.query.with_entities(GameScore.player_name).distinct().count()
            avg_score = db.session.query(db.func.avg(GameScore.score)).scalar() or 0
            
            return jsonify({
                'total_games': total_games,
                'total_players': total_players,
                'average_score': round(float(avg_score), 2)
            })
        except Exception as e:
            return jsonify({'error': str(e)})
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        try:
            db.session.execute('SELECT 1')
            return jsonify({'status': 'healthy', 'database': 'connected'})
        except Exception as e:
            return jsonify({'status': 'unhealthy', 'database': 'disconnected', 'error': str(e)}), 500