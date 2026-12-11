from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from core.security import verify_token
from schemas.evolution import EvolutionNode
from schemas.pokemon import Pokemon
from services import pokemon_service, stats_service



app = FastAPI()

# CORS : autoriser les pages HTML (autre origine) à appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Route : vérifier que le serveur fonctionne
@app.get("/health")
def health():
    return {"status": "ok"}


# Route : lister les Pokémon enregistrés
@app.get("/pokemons", response_model=list[Pokemon])
def list_pokemons():
    return pokemon_service.list_pokemons()


# Route : consulter un Pokémon enregistré
@app.get("/pokemons/{number}", response_model=Pokemon)
def get_pokemon(number: int):
    return pokemon_service.get_pokemon(number)


# Route : scanner un Pokémon (le découvrir sur PokéAPI), protégée par le jeton Bearer
@app.get("/pokemons/{number}/scan", response_model=Pokemon, dependencies=[Depends(verify_token)])
def scan_pokemon(number: int):
    return pokemon_service.scan_pokemon(number)


# Route : chaîne d'évolution complète d'un Pokémon (question 20.3)
@app.get("/pokemons/{number}/evolutions", response_model=EvolutionNode)
def get_evolutions(number: int):
    return pokemon_service.get_evolution_chain(number)


# Route : statistiques générales du Pokédex (question 18.1)
@app.get("/stats")
def get_stats():
    return stats_service.get_overview()


# Route : nombre de Pokémon par type (question 18.2)
@app.get("/stats/types")
def get_stats_types():
    return stats_service.get_types_stats()


# Route : records du Pokédex (question 18.3)
@app.get("/stats/records")
def get_stats_records():
    return stats_service.get_records()


@app.get("/search")
def search_pokemons(type: Optional[str] = None, 
                    min_height: Optional[int] = None, 
                    max_height: Optional[int] = None, 
                    min_weight: Optional[float] = None, 
                    max_weight: Optional[float] = None,
                    name: Optional[str] = None):
        
    found=pokemon_service.search(name, type, min_height, max_height, min_weight, max_weight)
    return found