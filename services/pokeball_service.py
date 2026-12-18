from clients.pokeapi import get_pokeball_from_api, number_from_url
from repositories.pokemon_repository import get_pokeball_by_id


def save_pokeball(id, name, name_fr, purchase_price, sell_price):
    for ball in balls:
        url = ball["item"]["url"]
    ball_id=number_from_url(url)

    if get_pokeball_by_id(ball_id) is None:
        data = get_pokeball_from_api(url)
        save_pokeball({
            "id": data["id"],
            "name": data["name"],
            "name_fr": get_french_name(data["names"], data["name"]),
            "purchase_price": data["cost"],
            "sell_price": data["fling_power"],
        })
    save_pokemon_pokeball(id, ball_id)