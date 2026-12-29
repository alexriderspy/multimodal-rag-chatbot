"""Ask every question and check every answer with plain code. No AI grades another AI here.

python -m evals.run 1 2 3 4 5     the 40 questions I used while building
python -m evals.run new 1 5       25 new questions, for the final test
"""
import json
import re
import sys
import time

from rag.answer import answer
from rag.config import ROOT
from rag.search import Search

VERSIONS = {
    "1 text only": {"index": "text", "how": "meaning", "look": False},
    "2 chart notes": {"index": "charts", "how": "meaning", "look": False},
    "3 hybrid search": {"index": "charts", "how": "both", "look": False},
    "4 chart questions": {"index": "questions", "how": "both", "look": False},
    "5 sees the chart": {"index": "questions", "how": "both", "look": True},
}


def has(text, value):
    """Is this exact value in the answer? 5.9 must not match 15.9 or 5.91, but 5.90 is fine."""
    text, value = text.replace(",", ""), value.replace(",", "")
    if not value[0].isdigit():
        return value.lower() in text.lower()
    number = value.rstrip("%")
    zeros = "0*" if "." in number else r"(?:\.0+)?"
    return bool(re.search(rf"(?<![\d.]){re.escape(number)}{zeros}(?![\d]|\.\d)", text))


def grade(question, result):
    if question["kind"] == "not there":
        return result["refused"]
    return not result["refused"] and any(has(result["text"], value) for value in question["answer"])


def run(name, new=False):
    setup, rows = VERSIONS[name], []
    search = Search(setup["index"])
    for line in (ROOT / "evals" / ("unseen.jsonl" if new else "questions.jsonl")).open():
        q = json.loads(line)
        start = time.time()
        found = search.find(q["question"], how=setup["how"])
        result = answer(q["question"], found, look=setup["look"])
        rows.append({
            "id": q["id"], "kind": q["kind"], "question": q["question"], "answer": result["text"],
            "right": grade(q, result), "found_page": q.get("page") in [p["page"] for p in found],
            "sources": [p["id"] for p in found], "seconds": round(time.time() - start, 1),
        })
        print("right" if rows[-1]["right"] else "WRONG", q["id"], q["question"], "|", result["text"][:140], flush=True)
    folder = results(new)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    return rows


def results(new):
    return ROOT / "evals" / "results" / ("new" if new else "building")


def report(new=False):
    print(f"{'version':<18}{'charts':>9}{'text':>8}{'not there':>11}{'right page':>12}{'seconds':>9}")
    for name in VERSIONS:
        file = results(new) / f"{name}.json"
        if not file.exists():
            continue
        rows = json.loads(file.read_text())
        part = {k: [r for r in rows if r["kind"] == k] for k in ("chart", "text", "not there")}
        score = [f"{sum(r['right'] for r in part[k])}/{len(part[k])}" for k in part]
        asked = part["chart"] + part["text"]
        pages = f"{sum(r['found_page'] for r in asked)}/{len(asked)}"
        print(f"{name:<18}{score[0]:>9}{score[1]:>8}{score[2]:>11}{pages:>12}{sum(r['seconds'] for r in rows) / len(rows):>9.1f}")


if __name__ == "__main__":
    new = "new" in sys.argv
    for number in sys.argv[1:]:
        if number != "new":
            run(next(name for name in VERSIONS if name.startswith(number)), new)
    report(new)
