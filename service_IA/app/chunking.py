from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for document in documents:

        content = document["content"]

        split_texts = splitter.split_text(content)

        for index, chunk in enumerate(split_texts):

            chunks.append({
                "content": chunk,
                "metadata": {
                    **document["metadata"],
                    "chunk_id": index
                }
            })

    return chunks