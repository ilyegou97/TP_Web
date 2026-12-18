from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import balls, pokemons, stats

app = FastAPI()

# CORS : autoriser les pages HTML (autre origine) à appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Les routes sont rangées par thème dans le dossier routers/
app.include_router(pokemons.router)
app.include_router(stats.router)
app.include_router(balls.router)


# Route : vérifier que le serveur fonctionne
@app.get("/health")
def health():
    return {"status": "ok"}
