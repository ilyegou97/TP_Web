import json

from fastapi import HTTPException

from clients.pokeapi import (
    PokeApiError,
    get_evolution_chain_from_api,
    get_pokemon_from_api,
    get_species_from_api,
    get_type_from_api,
)
from repositories.evolution_repository import get_evolution_to, get_evolutions_from, save_evolutions
from repositories.pokemon_repository import get_all_pokemons, get_pokemon_by_number, save_pokemon, search_pokemons
from repositories.pokemon_type_repository import get_type_by_name, save_type
from schemas.pokemon_type import PokemonType

GEN1_MAX = 151   # le Pokédex se limite à la première génération


# Extraire le numéro d'une URL PokéAPI : ".../pokemon-species/25/" -> 25
def number_from_url(url):
    return int(url.rstrip("/").split("/")[-1])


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

    # Tous les appels PokéAPI sont faits AVANT d'écrire en base :
    # si PokéAPI tombe en cours de route, rien n'est enregistré à moitié
    try:
        pokemon, evolutions = fetch_pokemon(number)
    except PokeApiError as error:
        raise HTTPException(status_code=503, detail=str(error))

    save_pokemon(pokemon)
    save_evolutions(evolutions)   # question 20 : la chaîne complète, même les Pokémon non découverts
    return pokemon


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


# Question 20 : décrire un Pokémon de la chaîne (découvert = présent dans la table pokemon)
def evolution_step(number):
    row = get_pokemon_by_number(number)
    return {
        "number": number,
        "name_fr": row["name_fr"] if row is not None else None,
        "discovered": row is not None,
    }


# Question 20 : toutes les flèches qui partent de "start", étage par étage
# Évoli -> [133->134, 133->135, 133->136]   Carapuce -> [7->8, 8->9]
def links_below(start):
    links = []
    to_visit = [start]
    while to_visit:
        current = to_visit.pop(0)
        for row in get_evolutions_from(current):
            links.append(dict(row))
            to_visit.append(row["to_number"])   # on descendra aussi sous cette évolution
    return links


# Question 20 : explorer la chaîne d'évolution d'un Pokémon depuis la table pokemon_evolutions
def get_evolution_chain(number):
    # 0. Pokémon scanné AVANT la question 20 : sa chaîne n'a jamais été enregistrée,
    #    on va la chercher sur PokéAPI maintenant (une seule fois, ensuite elle est enregistrée)
    already_scanned = get_pokemon_by_number(number) is not None
    chain_missing = get_evolution_to(number) is None and not get_evolutions_from(number)
    if already_scanned and chain_missing:
        try:
            save_evolutions(fetch_evolutions(get_species_from_api(number)))
        except PokeApiError as error:
            raise HTTPException(status_code=503, detail=str(error))

    # 1. Remonter jusqu'au premier de la famille : Tortank -> Carabaffe -> Carapuce
    previous = []
    first = number
    row = get_evolution_to(first)
    while row is not None:
        previous.insert(0, evolution_step(row["from_number"]))   # le plus ancien en premier
        first = row["from_number"]
        row = get_evolution_to(first)

    # 2. Toute la famille, depuis le premier
    chain = links_below(first)

    # 3. Les évolutions futures : seulement ce qui est sous le Pokémon demandé
    next_evolutions = [evolution_step(link["to_number"]) for link in links_below(number)]

    # Inconnu partout : ni scanné, ni présent dans une chaîne déjà enregistrée
    if not chain and get_pokemon_by_number(number) is None:
        raise HTTPException(status_code=404, detail="Pokémon inconnu : aucune chaîne d'évolution enregistrée")

    return {
        "number": number,
        "previous_evolutions": previous,
        "next_evolutions": next_evolutions,
        "chain": chain,
    }


# Récupérer les données sur PokéAPI et les normaliser au format de l'application
# Renvoie le Pokémon et les relations de sa chaîne d'évolution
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
    return pokemon, evolutions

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