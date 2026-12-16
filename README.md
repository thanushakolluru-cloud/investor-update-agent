# InvestorMemory: an Investor Update Agent that remembers every investor

Founders spend hours writing monthly investor updates, and investors feel
ignored when their questions are forgotten. **InvestorMemory** uses
**Hindsight** memory to remember what each investor asks about, how they
react, and how they like to be written to, so every update is tailored.

> Category: memory-augmented AI agent for investor relations.

## How it works

1. The founder picks an investor and enters this month's metrics.
2. The agent **recalls** everything known about that investor from Hindsight.
3. The LLM (Groq, `openai/gpt-oss-120b`) drafts an update tailored to them.
4. The founder logs how the investor reacted.
5. The agent **retains** that reaction, so the next update is sharper.

## How Hindsight memory is used

| Operation | Where in the code | What it does here |
|---|---|---|
| `retain` | `memory.py` → `retain_interaction()` | Saves each investor question, reaction and style preference |
| `recall` | `memory.py` → `recall_investor()` | Pulls that investor's history before drafting |
| `reflect` | `memory.py` → `reflect_lessons()` | Summarizes what each investor cares about across all memories |

The sidebar toggle **Use Hindsight memory** switches memory on or off, which
gives an instant before/after comparison.

## The agent improves over time (example trace)

> Replace these numbers with your own real run before submitting.

| Step | Input | Memory has | Agent output |
|---|---|---|---|
| Update 1 | Priya, monthly update | 0 records | Generic update |
| Reaction | Priya asks about churn | 1 record | Saved |
| Update 3 | Priya | 3 records (churn asked twice) | Leads with churn |
| Update 6 | Priya | 6 records (prefers short emails) | 100-word update opening with churn |

## Setup

Requirements: Python 3.10+, a Groq API key, and a Hindsight instance
(Hindsight Cloud, or the open-source server on `http://localhost:8888`).

```bash
git clone <your-repo-url>
cd investor-update-agent
python -m venv .venv
.venv\Scripts\activate           # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # Mac/Linux: cp .env.example .env
```

Fill in your keys in `.env`, then load the fake investor history (run once):

```bash
python load_data.py
```

Start the demo UI:

```bash
streamlit run app.py
```

## Demo script (about 60 seconds)

1. Turn memory **off** and draft the update for Priya Nair. It is generic.
2. Turn memory **on** and draft it again. It leads with churn, stays short, and the "Memories used" panel shows why.
3. Switch to Tom Reyes. The update becomes under 100 words with one clear ask.
4. Log a reaction, then click **What has the agent learned?** to show the reflected patterns.

## Project structure

```
app.py               Streamlit UI
agent.py             Draft updates and log investor reactions
memory.py            Hindsight retain / recall / reflect
llm.py               Groq call with retries and error handling
config.py            Environment settings
load_data.py         Seeds memory from data/investors.json
data/investors.json  Synthetic investor history (fictional people and firms)
```

## Notes

- All data is synthetic. Investors and firms are fictional.
- LLM calls retry on failure and return a readable error instead of crashing.
- Never commit your `.env` file. Use `.env.example` as the template.
