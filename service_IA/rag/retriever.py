from pathlib import Path

from langchain_chroma import Chroma

from ..app.embedding_model import get_embedding_model


def get_retriever():

    embedding_model = get_embedding_model()
    chroma_db_path = Path(__file__).resolve().parents[1] / "chroma_db"

    vectorstore = Chroma(
        collection_name="irrigation_documents",
        embedding_function=embedding_model,
        persist_directory=str(chroma_db_path)
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    return retriever