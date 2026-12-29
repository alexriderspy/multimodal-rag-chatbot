"""Look at every chart once and write down what it shows, so that we can search for it."""
import json

from rag.config import FIGURES
from rag.llm import ask

PROMPT = """Write down what this chart shows, for someone who can't see it.
First line: the title, exactly as printed.
Second line: what kind of chart it is, and what it measures.
Then every value you can read, one per line, like this: label, year: value
Only write numbers that are printed on the chart. If a value isn't printed, don't guess it."""


QUESTIONS = """These are notes about one chart in a report:

{notes}

Write 6 questions that this chart can answer, one per line. Use everyday words, like a person who has never seen the chart.
Write short forms out in full. Ask about different things. Write only the questions."""


def describe_all():
    file = FIGURES / "descriptions.json"
    done = json.loads(file.read_text()) if file.exists() else {}
    figures = json.loads((FIGURES / "figures.json").read_text())
    for n, item in enumerate(figures, 1):
        if item["figure"] in done:
            continue
        done[item["figure"]] = ask(PROMPT, [FIGURES / item["file"]], max_tokens=900)
        file.write_text(json.dumps(done, indent=1, ensure_ascii=False))
        print(f"{n}/{len(figures)}  Figure {item['figure']}: {done[item['figure']].splitlines()[0]}", flush=True)
    return done


def write_questions():
    """The questions a chart can answer sound more like a real question than a list of numbers does."""
    file = FIGURES / "questions.json"
    done = json.loads(file.read_text()) if file.exists() else {}
    for name, notes in json.loads((FIGURES / "descriptions.json").read_text()).items():
        if name not in done:
            done[name] = ask(QUESTIONS.format(notes=notes[:2500]), max_tokens=250)
            file.write_text(json.dumps(done, indent=1, ensure_ascii=False))
            print(f"Figure {name}: {done[name].splitlines()[0]}", flush=True)
    return done


def read_figures(with_questions):
    """The charts as search pieces, in the same shape as the text chunks."""
    words = json.loads((FIGURES / "descriptions.json").read_text())
    figures = json.loads((FIGURES / "figures.json").read_text())
    pieces = [{"id": f"Figure {f['figure']}", "page": f["page"], "figure": f["file"], "text": words[f["figure"]]} for f in figures]
    if with_questions:  # search by the title and the questions, but still give the model all the notes
        questions = json.loads((FIGURES / "questions.json").read_text())
        for f, piece in zip(figures, pieces):
            piece["search"] = piece["text"].splitlines()[0] + "\n" + questions[f["figure"]]
    return pieces


if __name__ == "__main__":
    describe_all()
    write_questions()
