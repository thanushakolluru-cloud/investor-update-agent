"""The investor agent: recall each investor's history, draft a tailored update."""
from llm import ask_llm
from memory import recall_investor, retain_interaction

SYSTEM_PROMPT = (
    "You write the monthly investor update for Lumora, a B2B SaaS startup. "
    "Write one email tailored to the named investor. If memories about this "
    "investor are provided, lead with what they care about, match their "
    "preferred length and style, and avoid what they ignored. Use only the "
    "metrics provided. After the email, add a line starting with 'Why:' "
    "explaining which memories shaped it. If no memories are provided, write "
    "a generic update."
)


def draft_update(investor, firm, month, metrics, use_memory=True):
    """Return (draft, memories_used)."""
    memories = recall_investor(investor, firm) if use_memory else []

    if memories:
        history = "\n".join(f"- {m}" for m in memories)
    else:
        history = "(no memories about this investor)"

    user_prompt = (
        f"Investor: {investor} ({firm})\nMonth: {month}\n"
        f"This month's metrics:\n{metrics}\n\nMemories about this investor:\n{history}"
    )
    return ask_llm(SYSTEM_PROMPT, user_prompt), memories


def log_reaction(investor, firm, month, topic, reaction, style_note):
    """Teach the agent: save how the investor reacted to this update."""
    retain_interaction(
        {
            "investor": investor,
            "firm": firm,
            "month": month,
            "topic": topic,
            "reaction": reaction,
            "style_note": style_note,
        }
    )
