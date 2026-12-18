# Question 20 : remplir la table pokemon_evolutions pour TOUS les Pokémon déjà scannés
# (y compris ceux scannés avant la question 20).
# Chaque famille n'est téléchargée qu'une seule fois. À lancer avec : python fill_evolutions.py

from clients.pokeapi import PokeApiError, get_species_from_api
from repositories.evolution_repository import get_evolution_to, get_evolutions_from, save_evolutions
from repositories.pokemon_repository import get_all_pokemons
from services.evolution_service import fetch_evolutions

total = 0

for row in get_all_pokemons():                  # tous les Pokémon scannés
    number = row["number"]

    # Déjà une flèche vers lui ou depuis lui ? Sa famille est déjà en base
    if get_evolution_to(number) is not None or get_evolutions_from(number):
        print(f"{number} {row['name_fr']} : déjà en base")
        continue

    try:
        species = get_species_from_api(number)  # 1. l'espèce (contient l'URL de la chaîne)
        evolutions = fetch_evolutions(species)  # 2 + 3. chaîne -> liste de flèches
    except PokeApiError as error:
        print(f"{number} : PokéAPI indisponible ({error})")
        continue                                # on passe au suivant au lieu de tout arrêter

    save_evolutions(evolutions)                 # 4. INSERT OR IGNORE
    total += len(evolutions)
    print(f"{number} {row['name_fr']} : {len(evolutions)} relation(s)")

print(f"Terminé : {total} relation(s) traitée(s)")
