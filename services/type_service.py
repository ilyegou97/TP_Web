from clients.pokeapi import get_french_name, get_type_from_api
from repositories.pokemon_type_repository import get_type_by_name, save_type
from schemas.pokemon_type import PokemonType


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
