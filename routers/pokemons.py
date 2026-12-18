from typing import Optional

from fastapi import APIRouter, Depends

from core.security import verify_token
from schemas.evolution import EvolutionNode
from schemas.pokemon import Pokemon
from services import evolution_service, pokemon_service

router = APIRouter()


# Route : lister les Pokémon enregistrés
@router.get("/pokemons", response_model=list[Pokemon])
def list_pokemons():
    return pokemon_service.list_pokemons()


# Route : consulter un Pokémon enregistré
@router.get("/pokemons/{number}", response_model=Pokemon)
def get_pokemon(number: int):
    return pokemon_service.get_pokemon(number)


# Route : scanner un Pokémon (le découvrir sur PokéAPI), protégée par le jeton Bearer
@router.get("/pokemons/{number}/scan", response_model=Pokemon, dependencies=[Depends(verify_token)])
def scan_pokemon(number: int):
    return pokemon_service.scan_pokemon(number)


# Route : chaîne d'évolution complète d'un Pokémon (question 20.3)
@router.get("/pokemons/{number}/evolutions", response_model=EvolutionNode)
def get_evolutions(number: int):
    return evolution_service.get_evolution_chain(number)


# Route : rechercher des Pokémon enregistrés selon plusieurs critères
@router.get("/search")
def search_pokemons(type: Optional[str] = None,
                    min_height: Optional[int] = None,
                    max_height: Optional[int] = None,
                    min_weight: Optional[float] = None,
                    max_weight: Optional[float] = None,
                    name: Optional[str] = None):
    return pokemon_service.search(name, type, min_height, max_height, min_weight, max_weight)
