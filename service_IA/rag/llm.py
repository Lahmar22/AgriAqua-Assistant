from langchain_ollama import ChatOllama
from app.config.settings import settings


def get_llm():

    llm = ChatOllama(
        model="qwen2.5:1.5b",
        temperature=0.2,
        base_url=settings.OLLAMA_BASE_URL
    )

    return llm