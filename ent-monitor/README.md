# 🎓 ENT Notes Monitor

Un système automatisé qui vérifie régulièrement les notes sur l'Espace Numérique de Travail (ENT) et envoie une notification Telegram en temps réel dès qu'une nouvelle note est publiée.

## 🛠️ Technologies
- **Python 3.11** (asyncio, httpx, BeautifulSoup4)
- **GitHub Actions** pour l'automatisation (CRON)
- **Firebase Realtime Database** pour le stockage d'état
- **Telegram Bot API** pour les notifications

## 🚀 Fonctionnement
Le script est exécuté toutes les 5 minutes via GitHub Actions. Il se connecte à l'ENT, scrape le tableau des notes, et compare les résultats avec la dernière sauvegarde sur Firebase. En cas de différence, un message est envoyé sur Telegram.