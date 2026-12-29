"""Read the text of every page and split it into small pieces, called chunks."""
import pypdfium2 as pdfium

from rag.config import PAGES, PDF

SIZE = 900      # letters in one chunk, about one paragraph
OVERLAP = 150   # each chunk repeats the end of the one before, so no sentence is lost at a cut


def split(text, size=SIZE, overlap=OVERLAP):
    chunks, start = [], 0
    while start < len(text):
        end = start + size
        if end < len(text):
            space = text.rfind(" ", start, end)  # cut between words, never inside one
            end = space if space > start + overlap else end
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = text.find(" ", end - overlap) + 1  # start on a whole word too
    return chunks


def only_sentences(text):
    """Leave out short lines. They are chart labels and numbers, torn away from their chart."""
    return "\n".join(line for line in text.splitlines() if len(line.strip()) > 60)


def read_text(skip_labels, pages=PAGES):
    pdf, found = pdfium.PdfDocument(PDF), []
    for page in pages:
        text = pdf[page - 1].get_textpage().get_text_bounded()
        if skip_labels:
            text = only_sentences(text)
        for n, chunk in enumerate(split(" ".join(text.split())), 1):
            found.append({"id": f"page {page}, part {n}", "page": page, "figure": None, "text": chunk})
    return found
