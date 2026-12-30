from pathlib import Path

from langchain_chroma import Chroma

from .embedding_model import get_embedding_model


def test_search():

    embedding_model = get_embedding_model()
    chroma_db_path = Path(__file__).resolve().parents[1] / "chroma_db"

    vectorstore = Chroma(
        collection_name="irrigation_documents",
        embedding_function=embedding_model,
        persist_directory=str(chroma_db_path)
    )

    question = "How can I reduce water consumption?"

    results = vectorstore.similarity_search(
        question,
        k=3
    )

    print("Nombre de résultats :", len(results))
    
    for index, document in enumerate(results):

        print(f"\n--- Résultat {index + 1} ---")

        print("Source:", document.metadata["source"])
        print("Page:", document.metadata["page"])
        print("Content:", document.page_content)


if __name__ == "__main__":
    test_search()