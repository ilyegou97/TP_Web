from pydantic import BaseModel


class Ball(BaseModel):
    id: int               # identifiant de l'objet dans PokéAPI
    name: str             # nom anglais ("poke-ball")
    name_fr: str          # nom français ("Poké Ball")
    purchase_price: int   # prix d'achat dans Rouge/Bleu (0 si absent)
    sell_price: int       # prix de vente dans Rouge/Bleu (0 si absent)
