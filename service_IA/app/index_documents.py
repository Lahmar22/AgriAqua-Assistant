from pathlib import Path

from .chroma_store import create_vectorstore
from .chunking import split_documents
from .pdf_loader import extract_pdf
from .text_cleaner import clean_text


SERVICE_IA_ROOT = Path(__file__).resolve().parents[1]
PDF_FILES = [
    SERVICE_IA_ROOT / "data" / "raw" / "smallfarm-irr-guide.pdf",
    SERVICE_IA_ROOT / "data" / "raw" / "4rs-of-irrigation-management.pdf",
]


def main():

    documents = []

    # 1. Extraction
    for pdf_file in PDF_FILES:
        documents.extend(extract_pdf(str(pdf_file)))

    # 2. Nettoyage
    for document in documents:
        document["content"] = clean_text(
            document["content"]
        )

    # 3. Chunking
    chunks = split_documents(documents)

    # 4. Stockage vectoriel
    create_vectorstore(chunks)

    print(f"Documents extraits : {len(documents)}")
    print(f"Chunks générés : {len(chunks)}")
    print("Indexation terminée !")


if __name__ == "__main__":
    main()