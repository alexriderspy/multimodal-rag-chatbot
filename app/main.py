"""The chat page: ask a question, get a short answer, and see the page or chart it came from."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pypdfium2 as pdfium
import streamlit as st

from rag.answer import answer
from rag.config import FIGURES, PDF, ROOT
from rag.search import Search

st.set_page_config(page_title="Ask the report", layout="wide")


@st.cache_resource
def load_search():
    return Search("questions")


@st.cache_data
def page_picture(number):
    return pdfium.PdfDocument(PDF)[number - 1].render(scale=1.5).to_pil()


def show_source(piece):
    if piece["figure"]:
        st.image(str(FIGURES / piece["figure"]), caption=f"{piece['id']}, page {piece['page']}")
    else:
        st.image(page_picture(piece["page"]), caption=f"Page {piece['page']}", width=420)


chat, tests = st.tabs(["Chat", "Tests"])

with chat:
    st.title("Ask the AI Index report")
    st.caption("Chapter 4 of the AI Index Report 2026, Stanford HAI, CC BY-ND 4.0")
    question = st.chat_input("Ask about AI jobs, skills or money")
    if question:
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"), st.spinner("Reading the charts..."):
            result = answer(question, load_search().find(question))
            st.write(result["text"])
            for piece in result["used"]:
                show_source(piece)

with tests:
    st.title("How often is it right?")
    for file in sorted((ROOT / "evals" / "results" / "building").glob("*.json")):
        rows = json.loads(file.read_text())
        st.subheader(f"{file.stem}: {sum(r['right'] for r in rows)} of {len(rows)}")
        st.progress(sum(r["right"] for r in rows) / len(rows))
        with st.expander("See the wrong answers"):
            st.table([{"question": r["question"], "answer": r["answer"]} for r in rows if not r["right"]])
