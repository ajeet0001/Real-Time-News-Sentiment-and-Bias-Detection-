"""
Hybrid media bias and sensational tone detection.
Pure-Python lexicon approach (no NLTK / TextBlob — reliable on Windows).
"""

import re
from typing import Any

from preprocessing import preprocess_text

EMOTIONAL_WORDS = {
    "shocking", "outrage", "outraged", "devastating", "horrific", "terrifying",
    "amazing", "incredible", "unbelievable", "bombshell", "explosive", "slammed",
    "destroyed", "crushed", "disaster", "catastrophe", "chaos", "fury", "furious",
    "scandal", "scandalous", "viral", "breaking", "urgent", "alarming", "panic",
    "fear", "hate", "hatred", "rage", "brutal", "vicious", "nightmare", "miracle",
    "hero", "villain", "traitor", "betrayal", "conspiracy", "propaganda", "biased",
    "corrupt", "corruption", "lie", "lies", "lying", "fake", "hoax", "witch hunt",
    "war", "battle", "attack", "attacks", "destroy", "annihilate", "epic", "historic",
    "unprecedented", "shameful", "disgrace", "embarrassing", "humiliating", "stunning",
    "jaw-dropping", "mind-blowing", "insane", "crazy", "ridiculous", "absurd",
}

POSITIVE_WORDS = {
    "good", "great", "excellent", "positive", "success", "successful", "win",
    "wins", "hope", "hopeful", "progress", "improve", "improved", "best", "love",
    "happy", "peace", "strong", "growth", "benefit", "benefits", "support",
}

NEGATIVE_WORDS = {
    "bad", "worst", "terrible", "negative", "fail", "failed", "failure", "loss",
    "crisis", "danger", "dangerous", "harm", "hurt", "death", "dead", "kill",
    "killed", "violence", "violent", "threat", "threatens", "problem", "problems",
    "wrong", "guilty", "illegal", "corrupt",
}

SUBJECTIVE_MARKERS = {
    "i", "we", "my", "our", "think", "believe", "feel", "suggest", "argue",
    "claim", "clearly", "obviously", "undoubtedly", "should", "must", "always",
    "never", "perhaps", "maybe", "likely", "unlikely", "opinion", "biased",
}

SENSATIONAL_PHRASES = [
    r"\byou won'?t believe\b",
    r"\bwhat happened next\b",
    r"\bshocking truth\b",
    r"\bmust read\b",
    r"\bbreaking news\b",
    r"\bexclusive\b",
    r"\bsecret(s)? revealed\b",
    r"\bthey don'?t want you to know\b",
    r"\bmainstream media\b",
    r"\bfake news\b",
    r"\bdeep state\b",
    r"\bcover[- ]?up\b",
]

SENSATIONAL_REGEX = [re.compile(p, re.IGNORECASE) for p in SENSATIONAL_PHRASES]


def _emotional_keyword_density(text: str) -> float:
    words = re.findall(r"\b[a-zA-Z]+\b", text.lower())
    if not words:
        return 0.0
    hits = sum(1 for w in words if w in EMOTIONAL_WORDS)
    return min(hits / len(words) * 5.0, 1.0)


def _sensational_phrase_score(text: str) -> float:
    if not text:
        return 0.0
    hits = sum(1 for pattern in SENSATIONAL_REGEX if pattern.search(text))
    return min(hits / 3.0, 1.0)


def _subjectivity_score(text: str) -> float:
    """Lexicon-based subjectivity (0 = objective, 1 = opinionated)."""
    words = re.findall(r"\b[a-zA-Z]+\b", text.lower()[:8000])
    if not words:
        return 0.0
    hits = sum(1 for w in words if w in SUBJECTIVE_MARKERS)
    # First-person + modal density, scaled
    return min(hits / len(words) * 8.0, 1.0)


def _tone_extremity_score(text: str) -> float:
    """Polarity extremity from positive vs negative lexicon counts."""
    words = re.findall(r"\b[a-zA-Z]+\b", text.lower()[:8000])
    if not words:
        return 0.0
    pos = sum(1 for w in words if w in POSITIVE_WORDS)
    neg = sum(1 for w in words if w in NEGATIVE_WORDS)
    total = pos + neg
    if total == 0:
        return 0.0
    # Skew toward one side => more extreme tone
    balance = abs(pos - neg) / total
    density = min(total / len(words) * 10.0, 1.0)
    return min(0.6 * balance + 0.4 * density, 1.0)


def _score_to_level(score: float) -> str:
    if score < 0.35:
        return "Low Bias"
    if score < 0.65:
        return "Medium Bias"
    return "High Bias"


def detect_emotional_tone(text: str) -> dict[str, Any]:
    density = _emotional_keyword_density(text)
    sensational = _sensational_phrase_score(text)
    tone = _tone_extremity_score(text)

    combined = 0.4 * density + 0.35 * sensational + 0.25 * tone
    if combined < 0.3:
        tone_label = "Neutral"
    elif combined < 0.55:
        tone_label = "Moderately Emotional"
    else:
        tone_label = "Highly Sensational"

    return {
        "tone": tone_label,
        "emotional_density": round(density, 4),
        "sensational_phrase_score": round(sensational, 4),
        "tone_extremity": round(tone, 4),
        "combined_score": round(combined, 4),
    }


def detect_bias(text: str) -> dict[str, Any]:
    if not text or not text.strip():
        return {"level": "Low Bias", "score": 0.0, "components": {}}

    preprocessed = preprocess_text(text)
    analysis_text = text if len(text) < 12000 else text[:12000]

    subjectivity = _subjectivity_score(analysis_text)
    emotional = _emotional_keyword_density(analysis_text)
    sensational = _sensational_phrase_score(analysis_text)
    tone = _tone_extremity_score(analysis_text)
    keyword_bias = _emotional_keyword_density(preprocessed) if preprocessed else emotional

    bias_score = round(
        min(
            max(
                0.30 * subjectivity
                + 0.25 * emotional
                + 0.20 * sensational
                + 0.15 * tone
                + 0.10 * keyword_bias,
                0.0,
            ),
            1.0,
        ),
        4,
    )

    return {
        "level": _score_to_level(bias_score),
        "score": bias_score,
        "components": {
            "subjectivity": round(subjectivity, 4),
            "emotional_keyword_density": round(emotional, 4),
            "sensational_phrases": round(sensational, 4),
            "tone_extremity": round(tone, 4),
        },
    }
