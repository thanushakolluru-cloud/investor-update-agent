"""Memory layer: a thin wrapper around Hindsight (retain / recall / reflect)."""
from hindsight_client import Hindsight

import config

_client = None


def get_client():
    """Create the Hindsight client once and reuse it."""
    global _client
    if _client is None:
        kwargs = {"base_url": config.HINDSIGHT_BASE_URL}
        if config.HINDSIGHT_API_KEY:
            kwargs["api_key"] = config.HINDSIGHT_API_KEY
        _client = Hindsight(**kwargs)
    return _client


def _to_texts(results):
    """Turn a Hindsight response into a plain list of strings."""
    items = getattr(results, "results", results) or []
    texts = []
    for item in items:
        if isinstance(item, dict):
            text = item.get("text")
        else:
            text = getattr(item, "text", None)
        texts.append(text or str(item))
    return texts


def format_record(record):
    """Write one investor interaction as a clear sentence-style memory."""
    return (
        f"Investor {record['investor']} of {record['firm']}. "
        f"In the {record['month']} update, topic: {record['topic']}. "
        f"Reaction: {record['reaction']}. "
        f"Style note: {record['style_note']}."
    )


def retain_interaction(record):
    """RETAIN: save what an investor asked, cared about, or reacted to."""
    get_client().retain(
        bank_id=config.BANK_ID,
        content=format_record(record),
        context="Investor reaction to a monthly startup update",
    )


def recall_investor(investor, firm):
    """RECALL: find what we know about this investor before drafting."""
    query = f"{investor} {firm} concerns, questions, interests and preferred update style"
    results = get_client().recall(bank_id=config.BANK_ID, query=query)
    return _to_texts(results)


def reflect_lessons():
    """REFLECT: summarize patterns across all investors."""
    answer = get_client().reflect(
        bank_id=config.BANK_ID,
        query=(
            "For each investor, what do they care about most, how long should "
            "their updates be, and what should we avoid?"
        ),
    )
    return getattr(answer, "text", None) or str(answer)
