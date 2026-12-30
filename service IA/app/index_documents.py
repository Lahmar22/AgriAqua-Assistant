from pdf_loader import extract_pdf
from text_cleaner import clean_text
from chunking import split_documents

from chroma_store import create_vectorstore


PDF_FILES = [
    "data/raw/smallfarm-irr-guide.pdf",
    "data/raw/4rs-of-irrigation-management.pdf"
]


def main():

    documents = []

    # 1. Extraction
    for pdf_file in PDF_FILES:
        documents.extend(extract_pdf(pdf_file))

    # 2. Nettoyage
    for document in documents:
        document["content"] = clean_text(
            document["content"]
        )

    # 3. Chunking
    chunks = split_documents(documents)

    # 4. Stockage vectoriel
    vectorstore = create_vectorstore(chunks)

    print(f"Documents extraits : {len(documents)}")
    print(f"Chunks générés : {len(chunks)}")
    print("Indexation terminée !")


if __name__ == "__main__":
    main()