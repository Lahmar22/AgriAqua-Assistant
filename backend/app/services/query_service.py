from sqlalchemy.orm import Session

from app.models.querie import Query
from service_IA.rag.rag_service import ask_question


def process_question(
    db: Session,
    user_id: int,
    question: str
):

    # Appel du pipeline RAG
    result = ask_question(question)

    # Enregistrement dans PostgreSQL
    query = Query(
        user_id=user_id,
        question=question,
        answer=result["answer"]
    )

    db.add(query)
    db.commit()
    db.refresh(query)

    return {
        "id": query.id,
        "question": query.question,
        "answer": query.answer,
        "sources": result["sources"],
        "created_at": query.created_at
    }