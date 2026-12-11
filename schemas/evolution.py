from pydantic import BaseModel


# Un Pokémon de la chaîne (découvert ou non)
class EvolutionStep(BaseModel):
    number: int
    name_fr: str | None = None  # connu seulement si le Pokémon a été scanné
    discovered: bool            # True s'il est enregistré dans la table pokemon


# Une relation de la table pivot : "from évolue en to"
class EvolutionLink(BaseModel):
    from_number: int
    to_number: int


# Réponse de GET /pokemons/{number}/evolutions
class EvolutionChain(BaseModel):
    number: int
    previous_evolutions: list[EvolutionStep]   # du plus ancien au plus proche
    next_evolutions: list[EvolutionStep]       # évolutions futures (toutes les branches)
    chain: list[EvolutionLink]                 # toute la famille
