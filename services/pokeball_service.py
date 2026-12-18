from fastapi import HTTPException

from clients.pokeapi import (
    PokeApiError,
    get_ball_category_from_api,
    get_ball_from_api,
    get_french_name,
    number_from_url,
)
from repositories.pokeball_repository import get_all_pokeballs, get_pokeball_by_id, save_pokeball


# Question 22.1 : récupérer les Balls de Rouge/Bleu sur PokéAPI et les enregistrer
def scan_balls():
    try:
        # 1. La catégorie "standard-balls" donne la liste des Balls (pas tout le catalogue d'objets)
        category = get_ball_category_from_api()

        for item in category["items"]:
            ball_id = number_from_url(item["url"])     # ".../item/4/" -> 4
            if get_pokeball_by_id(ball_id) is not None:
                continue                               # 2. déjà enregistrée : rien à faire

            data = get_ball_from_api(item["url"])      # 3. détail de la Ball

            # 4. on garde seulement les Balls qui existent en première génération
            generations = [g["generation"]["name"] for g in data["game_indices"]]
            if "generation-i" not in generations:
                continue

            purchase_price, sell_price = get_red_blue_prices(data["prices"])
            save_pokeball({
                "id": data["id"],
                "name": data["name"],
                "name_fr": get_french_name(data["names"], data["name"]),
                "purchase_price": purchase_price,
                "sell_price": sell_price,
            })
    except PokeApiError as error:
        raise HTTPException(status_code=503, detail=str(error))

    # On renvoie toutes les Balls enregistrées
    return [dict(row) for row in get_all_pokeballs()]


# Lire les prix de la version Rouge/Bleu ("red-blue") ; 0 si absents
def get_red_blue_prices(prices):
    for price in prices:
        if price["version_group"]["name"] == "red-blue":
            return price["purchase_price"] or 0, price["sell_price"] or 0
    return 0, 0

