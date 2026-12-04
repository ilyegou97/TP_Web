import requests

BASE_URL = "https://pokeapi.co/api/v2"
TIMEOUT = 10   # secondes : on n'attend pas indéfiniment une réponse de PokéAPI


# Erreur levée quand PokéAPI est injoignable ou répond en erreur
class PokeApiError(Exception):
    pass


# Appel générique : renvoie le JSON, None si la ressource n'existe pas (404)
def _get_json(url):
    try:
        response = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as error:   # pas de réseau, timeout, ...
        print(f"[PokéAPI] échec de l'appel {url} : {error}")   # détail technique pour le terminal
        raise PokeApiError("PokéAPI est injoignable, réessayez plus tard") from error

    if response.status_code == 404:
        return None
    if response.status_code != 200:
        print(f"[PokéAPI] {url} a répondu {response.status_code}")
        raise PokeApiError("PokéAPI est indisponible, réessayez plus tard")
    return response.json()


# Récupérer la fiche d'un Pokémon sur PokéAPI
def get_pokemon_from_api(number):
    return _get_json(f"{BASE_URL}/pokemon/{number}")


# Récupérer l'espèce d'un Pokémon (nom FR, évolution) sur PokéAPI
def get_species_from_api(number):
    return _get_json(f"{BASE_URL}/pokemon-species/{number}")


# Récupérer une chaîne d'évolution complète (URL donnée par l'espèce)
def get_evolution_chain_from_api(url):
    return _get_json(url)


# Récupérer un type sur PokéAPI
def get_type_from_api(name):
    return _get_json(f"{BASE_URL}/type/{name}")
