from rag.retriever import get_retriever
from rag.prompt import RAG_PROMPT
from rag.llm import get_llm


def ask_question(question: str):

    # 1. Initialiser les composants
    retriever = get_retriever()
    llm = get_llm()

    # 2. Récupérer les documents pertinents
    documents = retriever.invoke(question)

    # 3. Vérifier les résultats
    if not documents:
        return {
            "answer": "No relevant information found.",
            "sources": []
        }

    # 4. Construire le contexte
    context = "\n\n".join([
        document.page_content
        for document in documents
    ])

    # 5. Construire le prompt
    messages = RAG_PROMPT.format_messages(
        context=context,
        question=question
    )

    # 6. Générer la réponse
    response = llm.invoke(messages)

    # 7. Extraire les sources
    sources = [
        {
            "source": doc.metadata.get("source"),
            "page": doc.metadata.get("page")
        }
        for doc in documents
    ]

    return {
        "answer": response.content,
        "sources": sources
    }