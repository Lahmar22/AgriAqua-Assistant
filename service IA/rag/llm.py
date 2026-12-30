from langchain_ollama import ChatOllama


def get_llm():

    llm = ChatOllama(
        model="qwen2.5:1.5b",
        temperature=0.2
    )

    return llm