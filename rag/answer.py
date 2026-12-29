"""Answer a question from the pieces we found, and say where the answer came from."""
import re
import sys

from rag.config import FIGURES
from rag.llm import ask
from rag.search import Search

NOT_FOUND = "I couldn't find that in this report."

PROMPT = """Answer the question using only the sources below. They come from one report.

Rules:
1. Use only facts in the sources. Copy numbers exactly as printed.
2. Check that the label, the year and the place match the question.
3. End with the number of the source you used, like [2].
4. If the sources don't have the answer, reply only: {not_found}
5. Keep it to one or two sentences.

{sources}

Question: {question}"""


def answer(question, found, look=True, pictures=2):
    """With look=True, the model also sees the best charts themselves, not just our notes about them."""
    sources = "\n\n".join(f"[{n}] {p['id']}, page {p['page']}\n{p['text']}" for n, p in enumerate(found, 1))
    charts = [p for p in found if p["figure"]][:pictures] if look else []
    if charts:
        names = ", then ".join(p["id"] for p in charts)
        sources += f"\n\nThe pictures you can see are {names}. If a picture and its text disagree, trust the picture."
    text = ask(PROMPT.format(sources=sources, question=question, not_found=NOT_FOUND), [FIGURES / p["figure"] for p in charts])
    used = [found[int(n) - 1] for n in dict.fromkeys(re.findall(r"\[(\d+)\]", text)) if 0 < int(n) <= len(found)]
    return {"text": text, "used": used, "found": found, "refused": NOT_FOUND.lower() in text.lower().replace("’", "'")}


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "How many AI job postings asked for retrieval augmented generation in 2025?"
    result = answer(question, Search("charts").find(question))
    print(result["text"])
    for piece in result["used"]:
        print(f"  from {piece['id']}, page {piece['page']}")
