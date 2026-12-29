"""Every setting in one place."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "data" / "ai_index_2026.pdf"
FIGURES = ROOT / "data" / "figures"
INDEX = ROOT / "data" / "index"

PAGES = range(171, 232)  # chapter 4, Economy: 61 of the report's 425 pages

LLM_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
LLM_KEY = os.getenv("LLM_API_KEY", "ollama")
VISION_MODEL = os.getenv("VISION_MODEL", "chart-reader")  # qwen3-vl:4b, see Modelfile
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
