import json

from fastapi import HTTPException

from clients.pokeapi import (
    PokeApiError,
    get_french_name,
    get_pokemon_from_api,
    get_species_from_api,
    number_from_url,
)
from core.config import GEN1_MAX
from repositories.evolution_repository import save_evolutions
from repositories.pokemon_repository import get_all_pokemons, get_pokemon_by_number, save_pokemon, search_pokemons
from services.attack_service import save_attacks
from services.evolution_service import fetch_evolutions
from services.type_service import get_type


# Convertir une ligne SQLite en dictionnaire (le texte JSON des types redevient une liste)
def row_to_pokemon(row):
    pokemon = dict(row)
    pokemon["types"] = json.loads(pokemon["types"])
    return pokemon


# Lister les Pokémon présents dans SQLite
def list_pokemons():
    return [row_to_pokemon(row) for row in get_all_pokemons()]


# Consulter un Pokémon dans SQLite (404 s'il n'est pas enregistré)
def get_pokemon(number):
    row = get_pokemon_by_number(number)
    if row is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")
    return row_to_pokemon(row)


# Scanner : récupérer sur PokéAPI, convertir, enregistrer
def scan_pokemon(number):
    if number < 1 or number > GEN1_MAX:
        raise HTTPException(status_code=404, detail="Pokémon introuvable (hors première génération)")

    # Pas de doublon : un Pokémon déjà enregistré renvoie 404 (demandé par le sujet)
    row = get_pokemon_by_number(number)
    if row is not None:
        raise HTTPException(
            status_code=404,
            detail={"message": "Pokémon déjà enregistré", "pokemon": row_to_pokemon(row)},
        )

    try:
        pokemon, evolutions, moves = fetch_pokemon(number)
        save_pokemon(pokemon)
        save_evolutions(evolutions)
        save_attacks(number, moves)
    except PokeApiError as error:
        raise HTTPException(status_code=503, detail=str(error))

    return pokemon


# Récupérer les données sur PokéAPI et les normaliser au format de l'application
# Renvoie le Pokémon, les relations de sa chaîne d'évolution et la liste de ses attaques
def fetch_pokemon(number):
    data = get_pokemon_from_api(number)
    if data is None:
        raise HTTPException(status_code=404, detail="Pokémon introuvable")

    species = get_species_from_api(number)

    # Nom français (secours : nom original)
    name_fr = data["name"]
    if species is not None:
        name_fr = get_french_name(species["names"], data["name"])

    # Évolution précédente, uniquement si elle fait partie de la Gen 1
    evolves_from_number = None
    evolves_from_name = None
    if species is not None and species["evolves_from_species"] is not None:
        parent = species["evolves_from_species"]
        parent_number = number_from_url(parent["url"])
        if parent_number <= GEN1_MAX:
            evolves_from_number = parent_number
            evolves_from_name = parent["name"]

    # Types traduits en français grâce au cache
    types = [get_type(t["type"]["name"]).name_fr for t in data["types"]]

    evolutions = fetch_evolutions(species)

    pokemon = {
        "number": data["id"],
        "name": data["name"],
        "name_fr": name_fr,
        "types": types,
        "image_url": data["sprites"]["front_default"],
        "height": data["height"] * 10,     # PokéAPI : décimètres -> centimètres
        "weight": data["weight"] * 100,    # PokéAPI : hectogrammes -> grammes
        "evolves_from_number": evolves_from_number,
        "evolves_from_name": evolves_from_name,
    }
    return pokemon, evolutions, data["moves"]


# Rechercher des Pokémon enregistrés selon plusieurs critères
def search(name, type, min_height, max_height, min_weight, max_weight):
    rows = search_pokemons(name, type, min_height, max_height, min_weight, max_weight)

    results = []
    for row in rows:
        pokemon = row_to_pokemon(row)    # ligne SQLite → dictionnaire (types en liste)
        results.append({                 # on garde seulement les 5 champs demandés
            "number": pokemon["number"],
            "name_fr": pokemon["name_fr"],
            "types": pokemon["types"],
            "height": pokemon["height"],
            "weight": pokemon["weight"],
        })

    return {"count": len(results), "results": results}
