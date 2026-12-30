import re


def clean_text(text: str) -> str:

    text = re.sub(r"\s+", " ", text)

    text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", text)

    return text.strip()