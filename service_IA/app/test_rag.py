from rag.rag_service import ask_question


def main():

    question = (
        "How can I reduce irrigation water consumption?"
    )

    result = ask_question(question)

    print("\n========== QUESTION ==========")
    print(question)

    print("\n========== ANSWER ==========")
    print(result["answer"])

    print("\n========== SOURCES ==========")

    for source in result["sources"]:
        print(
            f"Document: {source['source']} "
            f"| Page: {source['page']}"
        )


if __name__ == "__main__":
    main()