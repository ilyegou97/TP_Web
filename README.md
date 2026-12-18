# Pokédex - API REST

TP Développement Web - GOUGIS, DURU, BOUBEKEUR

API REST d'un Pokédex de la première génération (151 Pokémon), réalisée dans le cadre d'un TP.

Les Pokémon ne sont pas tous téléchargés au départ : un Pokémon est récupéré depuis [PokéAPI](https://pokeapi.co/) uniquement quand un utilisateur demande son scan, puis il est enregistré dans une base SQLite.

## Technologies

- Python
- FastAPI
- Pydantic
- SQLite
- requests
- PokéAPI


## Installation

1. Cloner le projet puis se placer dans le dossier :

```bash
git clone https://github.com/ilyegou97/TP_Web.git
cd TP_Web
```

2. Créer et activer un environnement virtuel :

```bash
python -m venv .venv
```

Sous Windows :

```bash
.venv\Scripts\activate
```

Sous macOS ou Linux :

```bash
source .venv/bin/activate
```

3. Installer les dépendances :

```bash
pip install -r requirements.txt
```

4. Créer la base de données (une seule fois) :

```bash
python create_database.py
```

## Lancer le serveur

```bash
fastapi dev main.py
```

L'API est disponible sur http://127.0.0.1:8000 et la documentation interactive sur http://127.0.0.1:8000/docs.

## Routes

| Méthode | Route | Description |
|---|---|---|
| GET | `/health` | Vérifie que le serveur fonctionne |
| GET | `/pokemons` | Liste les Pokémon enregistrés dans SQLite |
| GET | `/pokemons/{number}` | Renvoie la fiche d'un Pokémon enregistré (404 s'il est absent) |
| GET | `/pokemons/{number}/scan` | Récupère un Pokémon sur PokéAPI et l'enregistre (jeton Bearer requis) |
| GET | `/pokemons/{number}/evolutions` | Chaîne d'évolution complète sous forme d'arbre (404 si absent) |
| GET | `/search` | Recherche par nom, type, taille et poids (paramètres optionnels) |
| GET | `/stats` | Découverts, restants et pourcentage de complétion |
| GET | `/stats/types` | Nombre de Pokémon par type |
| GET | `/stats/records` | Le plus grand, le plus lourd et le plus grand numéro |
| GET | `/balls/scan` | Récupère les Balls de Rouge/Bleu sur PokéAPI et les enregistre |

### Sécurité

La route de scan exige l'en-tête :

```
Authorization: Bearer ENSEA2026
```

Sans jeton ou avec un jeton invalide, l'API répond `401 Unauthorized`. Dans `/docs`, cliquer sur **Authorize** et saisir `ENSEA2026`.

### Codes de retour du scan

| Code | Cas |
|---|---|
| 200 | Pokémon scanné et enregistré |
| 401 | Jeton absent ou invalide |
| 404 | Numéro hors 1–151, inexistant, ou Pokémon déjà enregistré |
| 503 | PokéAPI injoignable ou en erreur |

### Unités

`height` est en centimètres et `weight` en grammes (PokéAPI renvoie des décimètres et des hectogrammes, convertis au scan).

## Pages HTML

Les pages `pokedex.html` et `pokemon_detail.html` sont fournies (non versionnées). Les placer dans un même dossier, lancer l'API, puis ouvrir `pokedex.html` dans le navigateur. Le CORS est ouvert à toutes les origines.

## Structure du projet

```
TP_Web/
├── main.py                          # application FastAPI, CORS, /health et branchement des routers
├── create_database.py               # création de la base SQLite
├── fill_evolutions.py               # remplit les évolutions des Pokémon déjà scannés
├── routers/
│   ├── pokemons.py                  # routes /pokemons, scan, évolutions, /search
│   ├── stats.py                     # routes /stats
│   └── balls.py                     # route /balls/scan
├── core/
│   ├── config.py                    # réglages communs (fichier SQLite, limite Gen 1)
│   └── security.py                  # vérification du jeton Bearer
├── schemas/
│   ├── pokemon.py                   # modèle Pydantic Pokemon
│   ├── pokemon_type.py              # modèle Pydantic PokemonType
│   ├── evolution.py                 # modèle Pydantic EvolutionNode (arbre)
│   └── ball.py                      # modèle Pydantic Ball
├── services/
│   ├── pokemon_service.py           # scan, consultation, liste, recherche
│   ├── type_service.py              # traduction des types (cache)
│   ├── evolution_service.py         # chaîne d'évolution
│   ├── attack_service.py            # attaques d'un Pokémon
│   ├── pokeball_service.py          # scan des Balls
│   └── stats_service.py             # statistiques
├── repositories/                    # requêtes SQL (pokemon, types, évolutions, attaques, balls)
├── clients/
│   └── pokeapi.py                   # appels HTTP à PokéAPI + petits outils de lecture
├── db/
│   └── database.py                  # connexion SQLite
└── requirements.txt                 # dépendances
```


## Avancement

- [x] Route `/health` — commit `17d9d0d`
- [x] Route `/pokemons/{number}` — commit `17d9d0d`
- [x] Modèle Pydantic — commit `b933d32`
- [x] Base SQLite — commits `b933d32` (création) et `d6f9f12` (connexion)
- [x] Repository — commit `d6f9f12`
- [x] Route de scan `/pokemons/{number}/scan` — commit `d6f9f12`
- [x] Nom français — commit `832a1b9`
- [x] Types traduits et évolution précédente — commit `83c4320`
- [x] Cache des types — commit `83c4320`
- [x] Route de liste `/pokemons` — commit `83c4320`
- [x] Sécurité par jeton Bearer
- [x] CORS et intégration avec les pages HTML
- [x] Gestion des erreurs PokéAPI, conversion des unités, nettoyage
- [x] 18.1 Statistique A : vue d'ensemble `/stats`
- [x] 18.2 Statistique B : répartition par type `/stats/types`
- [x] 18.3 Statistique C : records `/stats/records`
- [x] 19 Recherche multicritère `/search` — commit `cb9824a`
- [x] 20 Stockage de la chaîne d'évolution au scan — commit `6847466`
- [x] 20.1 / 20.2 Table pivot `pokemon_evolutions` + script `fill_evolutions.py` — commit `e10d54e`
- [x] 20.3 Route `/pokemons/{number}/evolutions` — commit `11e4110`
- [x] Réorganisation : routes dans `routers/`, réglages dans `core/config.py`, services séparés (types, évolutions)
- [x] 21.2 Tables `attacks` et `pokemon_attacks`, attaques enregistrées au scan
- [x] 22.1 Route `/balls/scan` : Balls de Rouge/Bleu (catégorie `standard-balls`, filtre génération I, prix `red-blue`)


## commande terminal pour push sur github

git status                 # voir les fichiers modifiés
git add README.md          # préparer le fichier pour le commit
git commit -m "Ajout des commits dans l'avancement du README"
git pull                   # récupérer d'abord le travail des autres membres du groupe
git push                   # envoyer ton commit
