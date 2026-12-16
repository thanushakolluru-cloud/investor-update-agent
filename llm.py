"""LLM layer: Groq chat call with retries, so a failure never crashes the demo."""
import time

from groq import Groq

import config


def ask_llm(system_prompt, user_prompt, retries=2):
    if not config.GROQ_API_KEY:
        return "[Error: GROQ_API_KEY is missing. Add it to your .env file.]"

    client = Groq(api_key=config.GROQ_API_KEY)
    for attempt in range(retries + 1):
        try:
            response = client.chat.completions.create(
                model=config.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.3,
            )
            return response.choices[0].message.content
        except Exception as error:  # network, rate limit, model errors
            if attempt == retries:
                return f"[LLM error after {retries + 1} tries: {error}]"
            time.sleep(1.5 * (attempt + 1))
