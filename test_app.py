import pytest
import json
import os
from app import app

@pytest.fixture
def client():
    """Configure le client de test Flask"""
    app.config['TESTING'] = True
    
    if os.path.exists('data/games.json'):
        os.remove('data/games.json')
    if os.path.exists('data/achievements.json'):
        os.remove('data/achievements.json')
    
    with app.test_client() as client:
        yield client
    
    if os.path.exists('data/games.json'):
        os.remove('data/games.json')
    if os.path.exists('data/achievements.json'):
        os.remove('data/achievements.json')

def test_home_page(client):
    """Test de la page d'accueil"""
    response = client.get('/')
    assert response.status_code == 200
    assert b'GameHub' in response.data

def test_health_endpoint(client):
    """Test de l'endpoint de santé"""
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert 'timestamp' in data

def test_get_games_empty(client):
    """Test de récupération des jeux (liste vide)"""
    response = client.get('/api/games')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)
    assert len(data) == 0

def test_add_game(client):
    """Test d'ajout d'un jeu"""
    game_data = {
        'title': 'The Legend of Testing',
        'genre': 'RPG',
        'platform': 'PC',
        'status': 'playing',
        'rating': 5,
        'hours_played': 10.5,
        'notes': 'Excellent game!'
    }
    
    response = client.post('/api/games',
                          data=json.dumps(game_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['title'] == 'The Legend of Testing'
    assert data['genre'] == 'RPG'
    assert data['platform'] == 'PC'
    assert data['rating'] == 5
    assert 'id' in data

def test_add_game_minimal(client):
    """Test d'ajout d'un jeu avec données minimales"""
    game_data = {
        'title': 'Minimal Game',
        'genre': 'Action',
        'platform': 'Xbox'
    }
    
    response = client.post('/api/games',
                          data=json.dumps(game_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['title'] == 'Minimal Game'
    assert data['status'] == 'backlog'
    assert data['hours_played'] == 0

def test_get_games_with_data(client):
    """Test de récupération des jeux avec données"""
    client.post('/api/games',
               data=json.dumps({'title': 'Game 1', 'genre': 'Action', 'platform': 'PC'}),
               content_type='application/json')
    client.post('/api/games',
               data=json.dumps({'title': 'Game 2', 'genre': 'RPG', 'platform': 'PlayStation'}),
               content_type='application/json')
    
    response = client.get('/api/games')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 2

def test_update_game(client):
    """Test de mise à jour d'un jeu"""
    create_response = client.post('/api/games',
                                  data=json.dumps({
                                      'title': 'Original Title',
                                      'genre': 'Action',
                                      'platform': 'PC'
                                  }),
                                  content_type='application/json')
    game = json.loads(create_response.data)
    game_id = game['id']
    
    update_data = {
        'title': 'Updated Title',
        'rating': 4.5,
        'hours_played': 20,
        'status': 'completed'
    }
    
    response = client.put(f'/api/games/{game_id}',
                         data=json.dumps(update_data),
                         content_type='application/json')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['title'] == 'Updated Title'
    assert data['rating'] == 4.5
    assert data['hours_played'] == 20

def test_update_nonexistent_game(client):
    """Test de mise à jour d'un jeu inexistant"""
    response = client.put('/api/games/999',
                         data=json.dumps({'title': 'Test'}),
                         content_type='application/json')
    
    assert response.status_code == 404

def test_delete_game(client):
    """Test de suppression d'un jeu"""
    create_response = client.post('/api/games',
                                  data=json.dumps({
                                      'title': 'To Delete',
                                      'genre': 'Action',
                                      'platform': 'PC'
                                  }),
                                  content_type='application/json')
    game = json.loads(create_response.data)
    game_id = game['id']
    
    response = client.delete(f'/api/games/{game_id}')
    assert response.status_code == 200
    
    get_response = client.get('/api/games')
    games = json.loads(get_response.data)
    assert len(games) == 0

def test_get_stats(client):
    """Test des statistiques"""
    client.post('/api/games',
               data=json.dumps({
                   'title': 'Game 1',
                   'genre': 'RPG',
                   'platform': 'PC',
                   'rating': 5,
                   'hours_played': 50,
                   'status': 'completed'
               }),
               content_type='application/json')
    
    client.post('/api/games',
               data=json.dumps({
                   'title': 'Game 2',
                   'genre': 'Action',
                   'platform': 'PlayStation',
                   'rating': 4,
                   'hours_played': 30,
                   'status': 'playing'
               }),
               content_type='application/json')
    
    response = client.get('/api/stats')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert data['total_games'] == 2
    assert data['total_hours'] == 80
    assert data['average_rating'] == 4.5
    assert data['by_status']['completed'] == 1
    assert data['by_status']['playing'] == 1

def test_get_achievements_empty(client):
    """Test de récupération des achievements (liste vide)"""
    response = client.get('/api/achievements')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)

def test_achievement_unlock_collector(client):
    """Test du débloquage de l'achievement Collector (10 jeux)"""
    for i in range(10):
        client.post('/api/games',
                   data=json.dumps({
                       'title': f'Game {i}',
                       'genre': 'Action',
                       'platform': 'PC'
                   }),
                   content_type='application/json')
    
    response = client.get('/api/achievements')
    achievements = json.loads(response.data)
    
    collector = next((a for a in achievements if a['name'] == 'Collector'), None)
    assert collector is not None
    assert collector['description'] == 'Add 10 games to your collection'

def test_achievement_unlock_completionist(client):
    """Test du débloquage de l'achievement Completionist (5 jeux terminés)"""
    for i in range(5):
        client.post('/api/games',
                   data=json.dumps({
                       'title': f'Game {i}',
                       'genre': 'Action',
                       'platform': 'PC',
                       'status': 'completed'
                   }),
                   content_type='application/json')
    
    response = client.get('/api/achievements')
    achievements = json.loads(response.data)
    
    completionist = next((a for a in achievements if a['name'] == 'Completionist'), None)
    assert completionist is not None

def test_get_recommendations_empty(client):
    """Test des recommandations sans jeux"""
    response = client.get('/api/recommendations')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)

def test_get_recommendations_with_games(client):
    """Test des recommandations avec des jeux"""
    client.post('/api/games',
               data=json.dumps({
                   'title': 'RPG Game',
                   'genre': 'RPG',
                   'platform': 'PC',
                   'rating': 5
               }),
               content_type='application/json')
    
    response = client.get('/api/recommendations')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) > 0
    assert 'title' in data[0]
    assert 'match_score' in data[0]

def test_game_persistence(client):
    """Test de la persistance des jeux"""
    client.post('/api/games',
               data=json.dumps({
                   'title': 'Persistent Game',
                   'genre': 'Action',
                   'platform': 'PC'
               }),
               content_type='application/json')
    
    response = client.get('/api/games')
    games = json.loads(response.data)
    assert len(games) == 1
    assert games[0]['title'] == 'Persistent Game'

def test_multiple_genres_and_platforms(client):
    """Test de jeux avec différents genres et plateformes"""
    genres = ['Action', 'RPG', 'Strategy']
    platforms = ['PC', 'PlayStation', 'Xbox']
    
    for i, (genre, platform) in enumerate(zip(genres, platforms)):
        client.post('/api/games',
                   data=json.dumps({
                       'title': f'Game {i}',
                       'genre': genre,
                       'platform': platform
                   }),
                   content_type='application/json')
    
    response = client.get('/api/games')
    games = json.loads(response.data)
    
    assert len(games) == 3
    assert all(game['genre'] in genres for game in games)
    assert all(game['platform'] in platforms for game in games)

def test_stats_by_genre(client):
    """Test des statistiques par genre"""
    client.post('/api/games',
               data=json.dumps({'title': 'RPG 1', 'genre': 'RPG', 'platform': 'PC'}),
               content_type='application/json')
    client.post('/api/games',
               data=json.dumps({'title': 'RPG 2', 'genre': 'RPG', 'platform': 'PC'}),
               content_type='application/json')
    client.post('/api/games',
               data=json.dumps({'title': 'Action 1', 'genre': 'Action', 'platform': 'PC'}),
               content_type='application/json')
    
    response = client.get('/api/stats')
    data = json.loads(response.data)
    
    assert data['by_genre']['RPG'] == 2
    assert data['by_genre']['Action'] == 1