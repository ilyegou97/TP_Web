from fastapi import HTTPException

from clients.pokeapi import get_evolution_chain_from_api, number_from_url
from core.config import GEN1_MAX
from repositories.evolution_repository import get_evolution_to, get_evolutions_from
from repositories.pokemon_repository import get_pokemon_by_number


# Question 20 : récupérer toute la chaîne d'évolution et la transformer en relations
def fetch_evolutions(species):
    if species is None or species["evolution_chain"] is None:
        return []

    chain = get_evolution_chain_from_api(species["evolution_chain"]["url"])
    if chain is None:
        return []

    evolutions = []

    # La chaîne est un arbre : chaque maillon a une espèce et une liste "evolves_to"
    def explore(link):
        from_number = number_from_url(link["species"]["url"])
        for child_link in link["evolves_to"]:
            to_number = number_from_url(child_link["species"]["url"])
            # Le Pokédex se limite à la Gen 1 (ex. Pichu #172 -> Pikachu #25 est ignoré)
            if from_number <= GEN1_MAX and to_number <= GEN1_MAX:
                evolutions.append({"from_number": from_number, "to_number": to_number})
            explore(child_link)   # on descend au maillon suivant

    explore(chain["chain"])
    return evolutions


# Question 20.3 : construire l'arbre d'évolution à partir d'un Pokémon (fonction récursive)
#   { "number": 1, "name": "Bulbizarre", "evolutions": [ { "number": 2, ..., "evolutions": [...] } ] }
def evolution_node(number):
    row = get_pokemon_by_number(number)   # présent localement ? -> nom français, sinon "?"
    return {
        "number": number,
        "name": row["name_fr"] if row is not None else "?",
        # chaque évolution directe devient à son tour un nœud, avec ses propres évolutions
        "evolutions": [evolution_node(child["to_number"]) for child in get_evolutions_from(number)],
    }


# Question 20.3 : chaîne d'évolution complète d'un Pokémon, lue UNIQUEMENT dans SQLite
def get_evolution_chain(number):
    # 1. Le Pokémon demandé doit exister localement
    if get_pokemon_by_number(number) is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")

    # 2. Remonter jusqu'à la forme de base : Florizarre (3) -> Herbizarre (2) -> Bulbizarre (1)
    #    Ainsi Bulbizarre, Herbizarre et Florizarre renvoient la même chaîne
    first = number
    parent = get_evolution_to(first)
    while parent is not None:
        first = parent["from_number"]
        parent = get_evolution_to(first)

    # 3. Redescendre depuis la forme de base en construisant l'arbre
    return evolution_node(first)
