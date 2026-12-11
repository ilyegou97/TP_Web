from pydantic import BaseModel


# Question 20.3 : un Pokémon de la chaîne d'évolution et ses évolutions directes.
# Le modèle se contient lui-même : chaque évolution est à son tour un EvolutionNode,
# ce qui permet de représenter toutes les étapes et les ramifications (Évoli).
class EvolutionNode(BaseModel):
    number: int
    name: str                                # nom français, ou "?" si le Pokémon n'est pas enregistré
    evolutions: list["EvolutionNode"] = []   # vide pour la dernière forme
