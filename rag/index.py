"""Save every piece with its embedding in Chroma, the vector database."""
import json
import sys

import chromadb

from rag.config import INDEX
from rag.describe import read_figures
from rag.llm import embed
from rag.text import read_text


def pieces(version):
    """"text" knows only the words in the PDF. "charts" also has notes about every chart,
    and "questions" finds a chart by the questions it can answer."""
    if version == "text":
        return read_text(skip_labels=False)
    return read_text(skip_labels=True) + read_figures(with_questions=version == "questions")


def build(version):
    found = pieces(version)
    client = chromadb.PersistentClient(path=str(INDEX))
    if version in [c.name for c in client.list_collections()]:
        client.delete_collection(version)
    collection = client.create_collection(version, metadata={"hnsw:space": "cosine"})
    for start in range(0, len(found), 32):
        batch = found[start:start + 32]
        collection.add(
            ids=[p["id"] for p in batch],
            documents=[p["text"] for p in batch],
            embeddings=embed([p.get("search", p["text"]) for p in batch], "document"),
        )
    (INDEX / f"{version}.json").write_text(json.dumps(found, indent=1, ensure_ascii=False))
    return found


if __name__ == "__main__":
    for version in sys.argv[1:] or ["text", "charts", "questions"]:
        print(f"{version}: {len(build(version))} pieces saved")
