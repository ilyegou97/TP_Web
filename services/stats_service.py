from repositories.pokemon_repository import count_pokemons
from services.pokemon_service import list_pokemons
from collections import defaultdict

# Statistique A : vue d'ensemble du Pokédex
def get_overview():
    discovered = count_pokemons()            # Pokémon enregistrés dans SQLite
    remaining = 151 - discovered             # Pokémon encore inconnus
    percentage = discovered / 151 * 100      # pourcentage de complétion

    return {
        "discovered": discovered,
        "remaining": remaining,
        "completion_percentage": round(percentage, 1),   # arrondi à 1 décimale
    }


# Statistique B : nombre de Pokémon par type
def get_types_stats():
    stats = defaultdict(int)                              # dictionnaire vide : {"Eau": 2, "Feu": 1, ...}
    print(stats) 

    for pokemon in list_pokemons():              # chaque Pokémon enregistré
        for type_name in pokemon["types"]:       # chacun de ses types (1 ou 2)
            if type_name in stats:
                stats[type_name] = stats[type_name] + 1   # type déjà vu : on ajoute 1
            else:
                stats[type_name] = 1                      # nouveau type : on commence à 1

    return stats
    