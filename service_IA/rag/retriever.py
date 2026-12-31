from pathlib import Path

from langchain_chroma import Chroma
import chromadb

from ..app.embedding_model import get_embedding_model
from app.config.settings import settings


def get_retriever():

    embedding_model = get_embedding_model()
    chroma_client = chromadb.HttpClient(
        host=settings.CHROMA_HOST,
        port=settings.CHROMA_PORT,
        ssl=False
    )

    vectorstore = Chroma(
        collection_name="irrigation_documents",
        embedding_function=embedding_model,
        client=chroma_client
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    return retriever