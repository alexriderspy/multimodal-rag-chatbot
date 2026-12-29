# Multimodal RAG chatbot

Ask questions about a PDF, and get answers from its text **and its charts**. Below every answer you see the chart or the page it came from.

The example PDF is chapter 4 (Economy) of the [AI Index Report 2026](https://hai.stanford.edu/ai-index/2026-ai-index-report) from Stanford HAI. Everything runs on your own laptop with free models.

## How it works

1. `rag/text.py` reads the text and cuts it into chunks
2. `rag/figures.py` finds every chart and cuts it out as a picture
3. `rag/describe.py` lets a vision language model write down every value on a chart, and questions that the chart can answer
4. `rag/index.py` saves everything in Chroma, a vector database
5. `rag/search.py` searches by meaning and by exact words (BM25), and joins both lists
6. `rag/answer.py` gives the best pieces, and the best two charts themselves, to the model
7. `app/main.py` is the chat page

## Results

40 questions while building, and 25 new ones that were asked once at the end. Plain code checks every answer.

| Version | Chart questions | Text questions | Said no when it should |
|---|---|---|---|
| 1. text only | 3 of 24 | 9 of 10 | 6 of 6 |
| 2. with chart notes | 16 of 24 | 10 of 10 | 5 of 6 |
| 3. hybrid search | 16 of 24 | 9 of 10 | 6 of 6 |
| 4. chart questions | 18 of 24 | 9 of 10 | 6 of 6 |
| 5. sees the chart | 22 of 24 | 9 of 10 | 6 of 6 |

On the 25 new questions, version 1 got 14 right and version 5 got 22.

The report sometimes prints a number twice, like 6.2% in the text and 6.18% in the chart. For four questions my answer list had only one of the two, so I added the other one and marked every version again.

## Run it

You need Python 3.11 or newer and [Ollama](https://ollama.com).

```bash
ollama pull qwen3-vl:4b-instruct
ollama pull nomic-embed-text
ollama create chart-reader -f Modelfile

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python data/get_report.py      # downloads the report (42 MB)
python -m rag.figures          # cuts out the charts
python -m rag.describe         # looks at every chart, takes a while
python -m rag.index            # fills the database
streamlit run app/main.py
```

Test it:

```bash
python -m evals.run 1 2 3 4 5
python -m evals.run new 1 5
pytest
```

## Use your own PDF

Put it in `data/`, and change `PDF` and `PAGES` in `rag/config.py`. Every PDF draws its charts in its own way, so you'll probably have to change `find_figures` in `rag/figures.py` too. Then write your own questions in `evals/questions.jsonl`.

## Credit

AI Index Report 2026, Stanford Institute for Human-Centered AI, CC BY-ND 4.0. The report and its charts are not in this repository; `data/get_report.py` downloads the report from Stanford.
