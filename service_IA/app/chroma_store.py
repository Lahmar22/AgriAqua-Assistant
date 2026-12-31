from pathlib import Path

from langchain_chroma import Chroma
import chromadb

from .embedding_model import get_embedding_model
from app.config.settings import settings


def create_vectorstore(chunks):

    embedding_model = get_embedding_model()

    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    metadatas = [
        chunk["metadata"]
        for chunk in chunks
    ]

    chroma_client = chromadb.HttpClient(
        host=settings.CHROMA_HOST,
        port=settings.CHROMA_PORT,
        ssl=False
    )

    vectorstore = Chroma.from_texts(
        texts=texts,
        embedding=embedding_model,
        metadatas=metadatas,
        collection_name="irrigation_documents",
        client=chroma_client
    )

    return vectorstore