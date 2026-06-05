# Three guardrail checks:
#   1. Input - is the query safe and meaningful?
#   2. Retrieval - are the retrieved chunks relevant?
#   3. Output - is the answer grounded in the sources?

import re
from rag.config import (
    MIN_QUERY_WORDS, RETRIEVAL_MIN_SCORE,
    BLOCKED_TOPICS, GITLAB_TOPICS
)


# ==================================================
# GUARDRAIL 1 — INPUT VALIDATION
# ==================================================

def check_input(question: str) -> dict:
    """
    Validates the user query before hitting the DB.

    Returns:
        {
            "allowed": bool,
            "reason":  "relevant" | "uncertain" | "too_short" | "blocked",
            "message": str | None   # human-readable rejection message
        }
    """
    q_lower = question.lower().strip()

    # Block harmful queries
    if any(word in q_lower for word in BLOCKED_TOPICS):
        return {
            "allowed": False,
            "reason":  "blocked",
            "message": "I can only answer questions related to GitLab's Handbook and processes."
        }

    # Reject very short queries
    if len(q_lower.split()) < MIN_QUERY_WORDS:
        return {
            "allowed": False,
            "reason":  "too_short",
            "message": "Please ask a more specific question about GitLab."
        }

    # Check if GitLab-related 
    is_relevant = any(topic in q_lower for topic in GITLAB_TOPICS)

    return {
        "allowed": True,
        "reason":  "relevant" if is_relevant else "uncertain",
        "message": None
    }


# ==================================================
# GUARDRAIL 2 — RETRIEVAL RELEVANCE
# ==================================================

STOPWORDS = {
    "what", "how", "does", "is", "are", "the", "a", "an",
    "in", "of", "to", "and", "or", "for", "do", "can",
    "tell", "me", "about", "explain", "describe", "gitlab",
    "please", "could", "would", "should", "when", "where",
    "who", "which", "why", "has", "have", "their", "its",
    "you", "your", "i", "my", "am", "be", "was", "were",
    "this", "that", "it", "we", "our", "us", "they", "them"
}


def check_retrieval(query: str, chunks: list[dict], input_reason: str = "relevant") -> dict:
    """
    Keyword overlap between the query and retrieved chunks.
    Low overlap = likely off-topic retrieval.

    Uses a stricter threshold when the input guardrail only rated the
    query as "uncertain" (not clearly GitLab-related).

    Returns:
        {
            "relevant": bool,
            "score":    float  # avg keyword overlap ratio
        }
    """
    if not chunks:
        return {"relevant": False, "score": 0.0}

    query_words = set(re.sub(r"[^a-z\s]", "", query.lower()).split()) - STOPWORDS

    # If query is all stopwords, can't judge
    if not query_words:
        return {
            "relevant": False,
            "score": 0.0
        }

    scores = []
    for chunk in chunks:
        text        = chunk.get("text", "").lower()
        chunk_words = set(re.sub(r"[^a-z\s]", "", text).split())
        overlap     = query_words & chunk_words
        scores.append(len(overlap) / max(len(query_words), 1))

    avg_score = sum(scores) / len(scores)

    # uncertain input gets a stricter bar
    threshold = RETRIEVAL_MIN_SCORE if input_reason == "relevant" else RETRIEVAL_MIN_SCORE * 1.5

    return {
        "relevant": avg_score >= threshold,
        "score":    round(avg_score, 3)
    }


# ==================================================
# GUARDRAIL 3 — OUTPUT GROUNDING
# ==================================================

NOT_FOUND_PHRASE = "i couldn't find relevant information"


def check_output(answer: str, chunks: list[dict]) -> dict:
    """
    Checks if the LLM answer is grounded in the retrieved context.

    Returns:
        {
            "grounded": bool,
            "flag":     None | "no_information" | "no_citation",
            "message":  str | None
        }
    """
    # LLM returned the fallback message
    if NOT_FOUND_PHRASE in answer.lower():
        return {
            "grounded": False,
            "flag":     "no_information",
            "message":  answer
        }

    # Check answer cites at least one source
    has_citation = bool(re.search(r"\[Source\s*\d+", answer))

    if not has_citation:
        return {
            "grounded": False,     # return answer but flag it
            "flag":     "no_citation",
            "message":  None
        }

    return {"grounded": True, "flag": None, "message": None}