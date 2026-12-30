from langchain_chroma import Chroma

from app.embedding_model import get_embedding_model


def get_retriever():

    embedding_model = get_embedding_model()

    vectorstore = Chroma(
        collection_name="irrigation_documents",
        embedding_function=embedding_model,
        persist_directory="./chroma_db"
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )

    return retriever