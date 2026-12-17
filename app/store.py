# Shared state: the current document's paragraphs.
# Both upload.py and ask.py import this same dictionary.
PARAGRAPHS: dict[int, str] = {}

SUGGESTED_QUESTIONS: list[str] = []