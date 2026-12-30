from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connexion import get_db
from app.dependencies.auth import get_current_user
from app.schemas.querie import QueryCreate
from app.services.query_service import process_question


router = APIRouter(tags=["RAG"])


@router.post("/query")
def query(
    data: QueryCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return process_question(
        db,
        current_user.id,
        data.question
    )