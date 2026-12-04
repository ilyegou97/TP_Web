import json

from fastapi import HTTPException

from clients.pokeapi import PokeApiError, get_pokemon_from_api, get_species_from_api, get_type_from_api
from repositories.pokemon_repository import get_all_pokemons, get_pokemon_by_number, save_pokemon
from repositories.pokemon_type_repository import get_type_by_name, save_type
from schemas.pokemon_type import PokemonType
from repositories.pokemon_repository import get_all_pokemons, get_pokemon_by_number, save_pokemon, search_pokemons

GEN1_MAX = 151   # le Pokédex se limite à la première génération


# Chercher le nom français dans un tableau "names" de PokéAPI (secours : valeur par défaut)
def get_french_name(names, default):
    for n in names:
        if n["language"]["name"] == "fr":
            return n["name"]
    return default


# Convertir une ligne SQLite en dictionnaire (le texte JSON des types redevient une liste)
def row_to_pokemon(row):
    pokemon = dict(row)
    pokemon["types"] = json.loads(pokemon["types"])
    return pokemon


# Traduire un type en français (cache SQLite, sinon PokéAPI)
def get_type(name):
    # 1. Le type est déjà dans le cache SQLite : on l'utilise directement
    pokemon_type = get_type_by_name(name)
    if pokemon_type is not None:
        return pokemon_type

    # 2. Sinon, on le demande à PokéAPI
    data = get_type_from_api(name)
    if data is None:
        # type inconnu de PokéAPI : on garde le nom anglais sans le mettre en cache
        return PokemonType(id=0, name=name, name_fr=name)

    # 3. On l'enregistre dans le cache pour les prochains scans
    pokemon_type = PokemonType(id=data["id"], name=name, name_fr=get_french_name(data["names"], name))
    save_type(pokemon_type)
    return pokemon_type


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
        pokemon = fetch_pokemon(number)
    except PokeApiError as error:
        raise HTTPException(status_code=503, detail=str(error))

    save_pokemon(pokemon)
    return pokemon


# Récupérer les données sur PokéAPI et les normaliser au format de l'application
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
        parent_number = int(parent["url"].rstrip("/").split("/")[-1])   # ".../pokemon-species/25/" -> 25
        if parent_number <= GEN1_MAX:
            evolves_from_number = parent_number
            evolves_from_name = parent["name"]

    # Types traduits en français grâce au cache
    types = [get_type(t["type"]["name"]).name_fr for t in data["types"]]

    return {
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

#search = pokemon_repository.search_pokemons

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