from fastapi import APIRouter

from services import stats_service

router = APIRouter()


# Route : statistiques générales du Pokédex (question 18.1)
@router.get("/stats")
def get_stats():
    return stats_service.get_overview()


# Route : nombre de Pokémon par type (question 18.2)
@router.get("/stats/types")
def get_stats_types():
    return stats_service.get_types_stats()


# Route : records du Pokédex (question 18.3)
@router.get("/stats/records")
def get_stats_records():
    return stats_service.get_records()
