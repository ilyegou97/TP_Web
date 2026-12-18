from clients.pokeapi import get_attack_from_api, get_french_name, number_from_url
from repositories.attack_repository import get_attack_by_id, save_attack, save_pokemon_attack
from services.type_service import get_type


# Question 21.2 : enregistrer les attaques d'un Pokémon et le lien Pokémon <-> attaque
def save_attacks(number, moves):
    for move in moves:                          # 1. chaque attaque de la liste "moves"
        url = move["move"]["url"]
        attack_id = number_from_url(url)        # ".../move/85/" -> 85

        if get_attack_by_id(attack_id) is None:     # 2. pas encore en base ?
            data = get_attack_from_api(url)         # 3. on la récupère sur PokéAPI
            save_attack({
                "id": data["id"],
                "name": data["name"],
                "name_fr": get_french_name(data["names"], data["name"]),
                "type": get_type(data["type"]["name"]).name_fr,   # type traduit en français
                "power": data["power"],
                "accuracy": data["accuracy"],
                "pp": data["pp"],
            })

        save_pokemon_attack(number, attack_id)      # 4. le lien Pokémon <-> attaque
