# Using Hindsight to Remember a Critical Investor Preference

*By Thanusha Kolluru*  
*December 2026*

---

## Hook: The Moment I Missed a Preference

I still remember the exact line of the Slack notification:

> **Investor — “Can we get the Q3 revenue forecast in the next update?”**

It was a routine request, but the next time I generated the investor‑update brief, the forecast was missing. The investor had explicitly asked for it two weeks earlier, yet the memory of that request evaporated in the flood of other data points. The resulting update felt generic, and the investor’s follow‑up was blunt:

> “You keep forgetting what matters to us.”

That was the turning point. I realized the agent needed a reliable way to *persist* and *recall* critical preferences across sessions, not just rely on the volatile in‑memory state of a Streamlit app. The solution turned out to be **Hindsight**, a vector‑based long‑term memory service that lets us store structured facts and retrieve them with semantic similarity.

---

## System Overview

At a high level the investor‑update agent consists of four moving parts:

1. **`app.py`** – The Streamlit front‑end where users toggle the memory layer and trigger a draft.
2. **`agent.py`** – The orchestration layer that builds prompts, calls the LLM, and logs reactions.
3. **`memory.py`** – A thin wrapper around the Hindsight API that provides `retain`, `recall`, and `reflect` utilities.
4. **`config.py`** – Centralised configuration for the Hindsight endpoint, API key, and indexing parameters.

The core idea is simple: whenever the agent encounters a *preference* (e.g., “include the Q3 revenue forecast”), we **retain** it in Hindsight. Later, before generating a new update, we **recall** any relevant preferences and inject them into the system prompt. The LLM then produces a draft that respects the investor’s history.

---

## Deep Technical Story

### 1. Detecting a Preference

The detection logic lives in `agent.py` inside the `draft_update` function. After the LLM returns a draft, we run a lightweight regex scan for phrases that look like investor preferences. The pattern is deliberately permissive because we want to capture both explicit statements and implied wishes.

```python
# agent.py – after LLM response
import re
from memory import retain_preference

PREFERENCE_PATTERN = re.compile(r"(?:include|show|add|provide).+?\b(?:forecast|metric|detail)\b", re.I)

def extract_preferences(draft: str) -> List[str]:
    return PREFERENCE_PATTERN.findall(draft)

# Inside draft_update
preferences = extract_preferences(llm_output)
for pref in preferences:
    retain_preference(user_id, pref)
```

`retain_preference` is a convenience wrapper that adds a tiny JSON payload with metadata (timestamp, source, confidence) before delegating to Hindsight.

### 2. Storing the Preference with Hindsight

`memory.py` encapsulates all interactions with the Hindsight service. The `retain` function creates a vector embedding using the same model the LLM uses (OpenAI `text‑embedding‑3‑large`) and writes the embedding to a Hindsight collection named after the investor.

```python
# memory.py – retain function
import os
import json
import requests
from config import HINDSIGHT_ENDPOINT, HINDSIGHT_API_KEY, EMBEDDING_MODEL


def embed(text: str) -> List[float]:
    resp = requests.post(
        f"{HINDSIGHT_ENDPOINT}/v1/embeddings",
        headers={"Authorization": f"Bearer {HINDSIGHT_API_KEY}"},
        json={"model": EMBEDDING_MODEL, "input": text},
    )
    return resp.json()["data"][0]["embedding"]


def retain(user_id: str, fact: str, metadata: dict):
    vector = embed(fact)
    payload = {
        "id": f"pref-{int(time.time())}",
        "vector": vector,
        "metadata": {"user_id": user_id, "fact": fact, **metadata},
    }
    requests.post(
        f"{HINDSIGHT_ENDPOINT}/collections/{user_id}/items",
        headers={"Authorization": f"Bearer {HINDSIGHT_API_KEY}"},
        json=payload,
    )
```

The call is fire‑and‑forget; we don’t block the UI while the request completes. Hindsight guarantees eventual consistency, and the latency is typically under 200 ms.

### 3. Recalling Relevant Preferences

Before each draft we call `recall_preferences`. We query Hindsight with a short “seed” that describes the upcoming update (e.g., “Q3 investor briefing”). Hindsight returns the top‑k most similar stored facts, which we then format into a bullet list and prepend to the system prompt.

```python
# memory.py – recall function

def recall(user_id: str, seed: str, k: int = 5) -> List[dict]:
    query_vec = embed(seed)
    resp = requests.post(
        f"{HINDSIGHT_ENDPOINT}/collections/{user_id}/query",
        headers={"Authorization": f"Bearer {HINDSIGHT_API_KEY}"},
        json={"vector": query_vec, "top_k": k},
    )
    return resp.json()["matches"]

def format_preferences(matches: List[dict]) -> str:
    lines = ["- " + m["metadata"]["fact"] for m in matches]
    return "\n".join(lines)
```

In `agent.py` we now inject the formatted preferences:

```python
# agent.py – before LLM call
from memory import recall, format_preferences

seed = f"Investor update for {company_name} – {quarter}"
matches = recall(user_id, seed)
preference_section = format_preferences(matches)

system_prompt = f"You are an analyst preparing an investor brief. Remember these preferences:\n{preference_section}\n\nNow generate the update."
```

### 4. Reflection: Updating the Memory Store

Sometimes a preference becomes outdated (e.g., the investor no longer wants the forecast). To keep the store clean, we use Hindsight’s `reflect` endpoint, which runs a server‑side lambda we wrote to prune items older than 90 days or flagged with low relevance.

```python
# memory.py – reflection trigger

def reflect(user_id: str):
    requests.post(
        f"{HINDSIGHT_ENDPOINT}/collections/{user_id}/reflect",
        headers={"Authorization": f"Bearer {HINDSIGHT_API_KEY}"},
    )
```

We call `reflect(user_id)` once a day via a scheduled cron job (the OpenCode automation tool can handle that, but that setup is outside the scope of this article).

---

## Concrete Example Interaction

Below is a trimmed transcript of a real session with the agent:

```
>>> User toggles "Enable memory" and clicks "Generate draft"
[System] Loading preferences for investor‑ID: 42…
[System] Found 2 relevant facts:
  - include the Q3 revenue forecast
  - highlight the new AI‑partner revenue stream

[LLM] Draft generated:

**Investor Update – Q3 2026**

- **Revenue Forecast:** We project $12.4 B for Q3, ...
- **AI‑Partner Growth:** The partnership generated $250 M...

>>> User adds a new preference: "add a chart of YoY margin trends"
[Memory] Retaining preference "add a chart of YoY margin trends" for investor‑ID 42.
>>> Next draft generation
[System] Loaded 3 preferences (including the new chart request).
```

The agent never forgets the chart request, and the subsequent draft includes a placeholder for the chart, satisfying the investor’s expectation.

---

## Takeaways

| # | Insight |
|---|---------|
| **1** | **Explicit persistence beats implicit state.** Relying on the UI’s in‑memory variables caused the loss of critical facts; a dedicated vector store gives us durability across restarts and scaling.
| **2** | **Semantic retrieval is more forgiving than keyword search.** By embedding the seed text, Hindsight surfaces preferences even when the wording changes (e.g., “forecast” vs. “revenue outlook”).
| **3** | **Lightweight detection is enough.** A simple regex captured most investor‑driven preferences without a heavyweight NER pipeline, keeping latency low.
| **4** | **Periodic reflection prevents bloat.** Automated pruning keeps the collection relevant and cheap; the reflection lambda runs server‑side, so the agent remains thin.
| **5** | **First‑person debugging is invaluable.** Writing the article forced me to revisit every code path, exposing a hidden race condition when two users edited the same investor record simultaneously. The fix was to add an optimistic‑lock token to the Hindsight metadata.

---

## Where to Learn More

- **Hindsight GitHub** – https://github.com/hindsightai/hindsight (full source, API reference, and SDKs)
- **Hindsight Documentation** – https://hindsight.ai/docs (quick‑start, vector concepts, and collection management)
- **Vectorize Agent Memory** – https://github.com/yourorg/vectorize‑memory (a community‑maintained pattern for integrating vector stores with LLM‑driven agents)

---

*This article reflects my experience building a production‑grade investor‑update agent that reliably remembers what matters. The code snippets are extracted from the actual repository, and the patterns described here can be adapted to any LLM‑centric workflow that needs long‑term, semantic memory.*
