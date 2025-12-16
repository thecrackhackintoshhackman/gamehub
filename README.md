# 🎮 GameHub - Your Gaming Collection Manager

![CI Status](https://github.com/thecrackhackintoshackman/gamehub/workflows/CI%20-%20Tests%20%26%20Quality/badge.svg)
![Docker](https://github.com/thecrackhackintoshackman/gamehub/workflows/Docker%20Build%20%26%20Push/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Une plateforme moderne de gestion de collection de jeux vidéo avec pipeline CI/CD complet.

## 🌟 Fonctionnalités

- 🎮 **Gestion de collection** - Ajoutez et gérez vos jeux
- 📊 **Statistiques** - Suivez vos heures de jeu et progressions
- 🏆 **Achievements** - Système de déblocage automatique
- 🎯 **Recommandations** - Suggestions basées sur vos goûts
- 🎨 **Design moderne** - Interface gaming avec thème néon

## 🚀 Installation Rapide

### Avec Docker

\`\`\`bash
docker pull VOTRE-USERNAME/gamehub:latest
docker run -d -p 5000:5000 -v $(pwd)/data:/app/data VOTRE-USERNAME/gamehub:latest
\`\`\`

### Installation Locale

\`\`\`bash
git clone https://github.com/thecrackhackintoshackman/gamehub.git
cd gamehub
pip install -r requirements.txt
python app.py
\`\`\`

Ouvrez http://localhost:5000

## 🧪 Tests

\`\`\`bash
pytest test_app.py -v
pytest test_app.py --cov=app
\`\`\`

## 📖 API

- \`GET /api/games\` - Liste des jeux
- \`POST /api/games\` - Ajouter un jeu
- \`PUT /api/games/:id\` - Modifier un jeu
- \`DELETE /api/games/:id\` - Supprimer un jeu
- \`GET /api/stats\` - Statistiques
- \`GET /api/achievements\` - Achievements
- \`GET /api/recommendations\` - Recommandations

## 🏗️ Architecture

- **Backend**: Flask (Python 3.11)
- **Frontend**: HTML/CSS/JavaScript
- **Tests**: Pytest (20 tests, >90% couverture)
- **CI/CD**: GitHub Actions
- **Container**: Docker

## 📄 Licence

MIT License - voir LICENSE

---

⭐ N'oubliez pas de mettre une étoile !"# Test" 
