from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# Jeton fixe attendu pour le TP (suffisant ici, pas pour une vraie application publique)
API_TOKEN = "ENSEA2026"

# auto_error=False : on gère nous-mêmes le refus pour toujours renvoyer 401
bearer_scheme = HTTPBearer(auto_error=False)


# Dépendance FastAPI : vérifier l'en-tête "Authorization: Bearer <jeton>"
def verify_token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if credentials is None or credentials.credentials != API_TOKEN:
        raise HTTPException(
            status_code=401,
            detail="Jeton absent ou invalide",
            headers={"WWW-Authenticate": "Bearer"},
        )
