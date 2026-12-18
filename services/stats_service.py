from collections import defaultdict

from core.config import GEN1_MAX
from repositories.pokemon_repository import count_pokemons, get_heaviest, get_highest_number, get_tallest
from services.pokemon_service import list_pokemons


# Statistique A : vue d'ensemble du Pokédex
def get_overview():
    discovered = count_pokemons()            # Pokémon enregistrés dans SQLite
    remaining = GEN1_MAX - discovered             # Pokémon encore inconnus
    percentage = discovered / GEN1_MAX * 100      # pourcentage de complétion

    return {
        "discovered": discovered,
        "remaining": remaining,
        "completion_percentage": round(percentage, 1),   # arrondi à 1 décimale
    }


# Statistique B : nombre de Pokémon par type
def get_types_stats():
    stats = defaultdict(int)                              # dictionnaire vide : {"Eau": 2, "Feu": 1, ...}

    for pokemon in list_pokemons():              # chaque Pokémon enregistré
        for type_name in pokemon["types"]:       # chacun de ses types (1 ou 2)
            stats[type_name] += 1   # type déjà vu : on ajoute 1
    return stats


# Transformer une ligne SQLite en dictionnaire (None si la base est vide)
def to_dict(row):
    if row is None:
        return None
    return dict(row)


# Statistique C : records du Pokédex (calculés en SQL dans le repository)
def get_records():
    return {
        "tallest": to_dict(get_tallest()),
        "heaviest": to_dict(get_heaviest()),
        "highest_number": to_dict(get_highest_number()),
    }
