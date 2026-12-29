"""Download the report we ask questions about: the AI Index Report 2026 from Stanford HAI (42 MB, CC BY-ND 4.0)."""
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag.config import PDF

URL = "https://hai.stanford.edu/assets/files/ai_index_report_2026.pdf"

if __name__ == "__main__":
    if not PDF.exists():
        request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        PDF.write_bytes(urllib.request.urlopen(request).read())
    print(f"{PDF.name}: {PDF.stat().st_size / 1e6:.0f} MB")
