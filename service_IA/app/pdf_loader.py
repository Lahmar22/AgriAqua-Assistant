import fitz
from pathlib import Path

def extract_pdf(file_path: str):
    documents = []

    pdf = fitz.open(file_path)

    for page_number, page in enumerate(pdf):

        text = page.get_text("text")

        if text.strip():
            documents.append({
                "content": text,
                "metadata": {
                    "source": Path(file_path).name,
                    "page": page_number + 1
                }
            })

    pdf.close()

    return documents