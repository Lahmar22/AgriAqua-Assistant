from langchain_chroma import Chroma

from embedding_model import get_embedding_model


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

    vectorstore = Chroma.from_texts(
        texts=texts,
        embedding=embedding_model,
        metadatas=metadatas,
        collection_name="irrigation_documents",
        persist_directory="./chroma_db"
    )

    return vectorstore