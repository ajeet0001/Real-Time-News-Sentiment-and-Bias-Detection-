"""
Text preprocessing — no NLTK required (avoids Windows install issues).
"""

import string
from functools import lru_cache

# English stopwords (NLTK-free; covers common function words)
_STOPWORDS = frozenset(
    """
    a about above after again against all am an and any are as at be because been
    before being below between both but by can could did do does doing don down
    during each few for from further had has have having he her here hers herself
    him himself his how i if in into is it its itself just me more most my myself
    no nor not now of off on once only or other our ours ourselves out over own
    same she should so some such than that the their theirs them themselves then
    there these they this those through to too under until up very was we were
    what when where which while who whom why will with you your yours yourself
    """.split()
)


@lru_cache(maxsize=1)
def _get_stopwords() -> frozenset:
    return _STOPWORDS


def preprocess_text(text: str) -> str:
    """
    Clean and normalize article text for analysis.

    Steps: lowercase, remove punctuation, remove stopwords, collapse whitespace.
    """
    if not text or not text.strip():
        return ""

    stops = _get_stopwords()
    cleaned = text.lower()
    cleaned = cleaned.translate(str.maketrans("", "", string.punctuation))
    tokens = [t for t in cleaned.split() if t and t not in stops]
    return " ".join(tokens)


def truncate_for_model(text: str, max_chars: int = 4000) -> str:
    """Truncate long articles to keep transformer inference within memory limits."""
    if not text:
        return ""
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars]
