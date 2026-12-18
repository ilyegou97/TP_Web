from fastapi import APIRouter

from schemas.ball import Ball
from services import pokeball_service

router = APIRouter()


# Route : scanner les Balls de Rouge/Bleu sur PokéAPI et les enregistrer (question 22.1)
@router.get("/balls/scan", response_model=list[Ball])
def scan_balls():
    return pokeball_service.scan_balls()
