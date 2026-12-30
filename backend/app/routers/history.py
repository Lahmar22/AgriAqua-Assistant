from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connexion import get_db
from app.dependencies.auth import get_current_user
from app.models.querie import Query


router = APIRouter(
    prefix="/history",
    tags=["History"]
)


@router.get("/")
def get_history(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    limit = min(max(limit, 1), 100)
    skip = max(skip, 0)

    return db.query(Query).filter(
        Query.user_id == current_user.id
    ).order_by(
        Query.created_at.desc()
    ).offset(skip).limit(limit).all()


@router.get("/{query_id}")
def get_query(
    query_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    query = db.query(Query).filter(
        Query.id == query_id,
        Query.user_id == current_user.id
    ).first()

    if not query:
        raise HTTPException(
            status_code=404,
            detail="Query not found"
        )

    return query