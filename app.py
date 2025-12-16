from flask import Flask, render_template, request, jsonify
from datetime import datetime, timedelta
import json
import os
import random

app = Flask(__name__)

# Base de données en mémoire
games = []
achievements = []
game_id_counter = 1
achievement_id_counter = 1

# Données de référence pour les recommandations
GAME_GENRES = ['Action', 'RPG', 'Strategy', 'Adventure', 'Sports', 'Racing', 'Simulation', 'Puzzle']
PLATFORMS = ['PC', 'PlayStation', 'Xbox', 'Nintendo Switch', 'Mobile']

# Achievements prédéfinis
PREDEFINED_ACHIEVEMENTS = [
    {'name': 'Collector', 'description': 'Add 10 games to your collection', 'icon': '📚', 'requirement': 10},
    {'name': 'Completionist', 'description': 'Finish 5 games', 'icon': '🏆', 'requirement': 5},
    {'name': 'Speedrunner', 'description': 'Play for 100 hours total', 'icon': '⚡', 'requirement': 100},
    {'name': 'Diverse Gamer', 'description': 'Play games from 5 different genres', 'icon': '🎭', 'requirement': 5},
    {'name': 'Platform Master', 'description': 'Own games on 3+ platforms', 'icon': '🎮', 'requirement': 3}
]

def load_data():
    """Charge les données depuis les fichiers JSON"""
    global games, achievements, game_id_counter, achievement_id_counter
    
    if os.path.exists('data/games.json'):
        with open('data/games.json', 'r') as f:
            data = json.load(f)
            games = data.get('games', [])
            game_id_counter = data.get('counter', 1)
    
    if os.path.exists('data/achievements.json'):
        with open('data/achievements.json', 'r') as f:
            data = json.load(f)
            achievements = data.get('achievements', [])
            achievement_id_counter = data.get('counter', 1)

def save_games():
    """Sauvegarde les jeux"""
    os.makedirs('data', exist_ok=True)
    with open('data/games.json', 'w') as f:
        json.dump({'games': games, 'counter': game_id_counter}, f)

def save_achievements():
    """Sauvegarde les achievements"""
    os.makedirs('data', exist_ok=True)
    with open('data/achievements.json', 'w') as f:
        json.dump({'achievements': achievements, 'counter': achievement_id_counter}, f)

def check_achievements():
    """Vérifie et débloque les achievements"""
    total_games = len(games)
    completed_games = len([g for g in games if g['status'] == 'completed'])
    total_hours = sum(g['hours_played'] for g in games)
    unique_genres = len(set(g['genre'] for g in games))
    unique_platforms = len(set(g['platform'] for g in games))
    
    stats = {
        'total_games': total_games,
        'completed_games': completed_games,
        'total_hours': total_hours,
        'unique_genres': unique_genres,
        'unique_platforms': unique_platforms
    }
    
    for preset in PREDEFINED_ACHIEVEMENTS:
        existing = next((a for a in achievements if a['name'] == preset['name']), None)
        if not existing:
            unlocked = False
            if preset['name'] == 'Collector' and stats['total_games'] >= preset['requirement']:
                unlocked = True
            elif preset['name'] == 'Completionist' and stats['completed_games'] >= preset['requirement']:
                unlocked = True
            elif preset['name'] == 'Speedrunner' and stats['total_hours'] >= preset['requirement']:
                unlocked = True
            elif preset['name'] == 'Diverse Gamer' and stats['unique_genres'] >= preset['requirement']:
                unlocked = True
            elif preset['name'] == 'Platform Master' and stats['unique_platforms'] >= preset['requirement']:
                unlocked = True
            
            if unlocked:
                unlock_achievement(preset)

def unlock_achievement(achievement_data):
    """Débloque un achievement"""
    global achievement_id_counter
    achievement = {
        'id': achievement_id_counter,
        'name': achievement_data['name'],
        'description': achievement_data['description'],
        'icon': achievement_data['icon'],
        'unlocked_at': datetime.now().isoformat()
    }
    achievements.append(achievement)
    achievement_id_counter += 1
    save_achievements()

@app.route('/')
def index():
    """Page d'accueil"""
    return render_template('index.html')

@app.route('/api/games', methods=['GET'])
def get_games():
    """Récupère tous les jeux"""
    return jsonify(games)

@app.route('/api/games', methods=['POST'])
def add_game():
    """Ajoute un jeu"""
    global game_id_counter
    data = request.get_json()
    
    game = {
        'id': game_id_counter,
        'title': data.get('title'),
        'genre': data.get('genre'),
        'platform': data.get('platform'),
        'status': data.get('status', 'backlog'),
        'rating': data.get('rating', 0),
        'hours_played': data.get('hours_played', 0),
        'completion': data.get('completion', 0),
        'notes': data.get('notes', ''),
        'added_at': datetime.now().isoformat()
    }
    
    games.append(game)
    game_id_counter += 1
    save_games()
    check_achievements()
    
    return jsonify(game), 201

@app.route('/api/games/<int:game_id>', methods=['PUT'])
def update_game(game_id):
    """Met à jour un jeu"""
    data = request.get_json()
    
    for game in games:
        if game['id'] == game_id:
            game['title'] = data.get('title', game['title'])
            game['genre'] = data.get('genre', game['genre'])
            game['platform'] = data.get('platform', game['platform'])
            game['status'] = data.get('status', game['status'])
            game['rating'] = data.get('rating', game['rating'])
            game['hours_played'] = data.get('hours_played', game['hours_played'])
            game['completion'] = data.get('completion', game['completion'])
            game['notes'] = data.get('notes', game['notes'])
            save_games()
            check_achievements()
            return jsonify(game)
    
    return jsonify({'error': 'Game not found'}), 404

@app.route('/api/games/<int:game_id>', methods=['DELETE'])
def delete_game(game_id):
    """Supprime un jeu"""
    global games
    games = [g for g in games if g['id'] != game_id]
    save_games()
    return jsonify({'message': 'Game deleted'}), 200

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Récupère les statistiques"""
    total_games = len(games)
    total_hours = sum(g['hours_played'] for g in games)
    avg_rating = sum(g['rating'] for g in games) / total_games if total_games > 0 else 0
    
    by_status = {
        'backlog': len([g for g in games if g['status'] == 'backlog']),
        'playing': len([g for g in games if g['status'] == 'playing']),
        'completed': len([g for g in games if g['status'] == 'completed'])
    }
    
    by_genre = {}
    for game in games:
        genre = game['genre']
        by_genre[genre] = by_genre.get(genre, 0) + 1
    
    by_platform = {}
    for game in games:
        platform = game['platform']
        by_platform[platform] = by_platform.get(platform, 0) + 1
    
    stats = {
        'total_games': total_games,
        'total_hours': round(total_hours, 1),
        'average_rating': round(avg_rating, 1),
        'by_status': by_status,
        'by_genre': by_genre,
        'by_platform': by_platform,
        'achievements_unlocked': len(achievements)
    }
    
    return jsonify(stats)

@app.route('/api/achievements', methods=['GET'])
def get_achievements():
    """Récupère les achievements"""
    return jsonify(achievements)

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """Génère des recommandations basées sur les jeux existants"""
    if not games:
        return jsonify([])
    
    # Analyse des préférences
    genre_counts = {}
    platform_counts = {}
    
    for game in games:
        if game['rating'] >= 4:  # Jeux bien notés
            genre_counts[game['genre']] = genre_counts.get(game['genre'], 0) + 1
            platform_counts[game['platform']] = platform_counts.get(game['platform'], 0) + 1
    
    # Genres préférés
    favorite_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    favorite_platforms = sorted(platform_counts.items(), key=lambda x: x[1], reverse=True)[:2]
    
    # Génère des recommandations fictives
    recommendations = []
    sample_games = [
        {'title': 'Cyber Knights 2077', 'genre': 'RPG'},
        {'title': 'Shadow Warriors', 'genre': 'Action'},
        {'title': 'Strategy Empire', 'genre': 'Strategy'},
        {'title': 'Mystery Island', 'genre': 'Adventure'},
        {'title': 'Racing Thunder', 'genre': 'Racing'},
        {'title': 'Sports Champion', 'genre': 'Sports'}
    ]
    
    for game in sample_games[:5]:
        recommendations.append({
            'title': game['title'],
            'genre': game['genre'],
            'reason': f"Based on your love for {favorite_genres[0][0] if favorite_genres else 'gaming'}",
            'match_score': random.randint(75, 98)
        })
    
    return jsonify(recommendations)

@app.route('/health')
def health():
    """Endpoint de santé"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'games_count': len(games)
    })

if __name__ == '__main__':
    load_data()
    app.run(host='0.0.0.0', port=5000, debug=False)