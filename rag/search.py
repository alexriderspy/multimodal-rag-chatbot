"""Find the pieces that can answer a question: by meaning, by exact words, or both."""
import json
import re

import chromadb
from rank_bm25 import BM25Okapi

from rag.config import INDEX
from rag.llm import embed

SMALL_WORDS = set("a an and are as at be by did do does for from had has how in is it its many much of on or that the "
                  "to was were what when which who with".split())


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in SMALL_WORDS]


class Search:
    def __init__(self, version):
        self.pieces = {p["id"]: p for p in json.loads((INDEX / f"{version}.json").read_text())}
        self.ids = list(self.pieces)
        self.vectors = chromadb.PersistentClient(path=str(INDEX)).get_collection(version)
        self.keywords = BM25Okapi([words(p["text"] + " " + p.get("search", "")) for p in self.pieces.values()])

    def by_meaning(self, question, n=20):
        return self.vectors.query(query_embeddings=embed([question], "query"), n_results=n)["ids"][0]

    def by_words(self, question, n=20):
        scores = self.keywords.get_scores(words(question))
        return [self.ids[i] for i in scores.argsort()[::-1][:n]]

    def both(self, question, n=20):
        """Reciprocal rank fusion: a piece near the top of either list gets a high score."""
        scores = {}
        for ranking in (self.by_meaning(question, n), self.by_words(question, n)):
            for place, name in enumerate(ranking, 1):
                scores[name] = scores.get(name, 0) + 1 / (60 + place)
        return sorted(scores, key=scores.get, reverse=True)

    def find(self, question, k=5, how="both"):
        ranking = {"meaning": self.by_meaning, "words": self.by_words, "both": self.both}[how](question)
        return [self.pieces[name] for name in ranking[:k]]
