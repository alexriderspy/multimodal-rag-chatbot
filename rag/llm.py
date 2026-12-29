"""The two models we use: one turns text into numbers for search, one reads text and pictures."""
import base64
from pathlib import Path

from openai import OpenAI

from rag.config import EMBED_MODEL, LLM_KEY, LLM_URL, VISION_MODEL

client = OpenAI(base_url=LLM_URL, api_key=LLM_KEY)


def embed(texts, kind):
    """kind is "document" when we save text, and "query" when someone asks a question."""
    marked = [f"search_{kind}: {text}" for text in texts]
    reply = client.embeddings.create(model=EMBED_MODEL, input=marked)
    return [item.embedding for item in reply.data]


def as_picture(path):
    """Pictures travel to the model as text, in a format called base64."""
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}}


def ask(prompt, pictures=(), max_tokens=400):
    content = [as_picture(p) for p in pictures] + [{"type": "text", "text": prompt}]
    reply = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[{"role": "user", "content": content}],
        temperature=0,
        max_tokens=max_tokens,
    )
    return reply.choices[0].message.content.strip()
