# game-backend

Back-end pour jeux indés, pensé d'abord pour Godot : comptes joueurs, classements, sauvegardes cloud, succès et statistiques.
Les développeurs gèrent leurs jeux et leurs clés d'API depuis un tableau de bord, et les joueurs s'y connectent directement depuis le jeu grâce à un plugin Godot, chaque jeu ayant ses données strictement isolées.
Construit avec Django REST Framework, PostgreSQL et Redis, le tout lancé en local avec Docker Compose.
