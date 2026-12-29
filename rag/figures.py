"""Find every chart in the PDF and cut it out as its own picture.

This report always lays a chart out the same way: a title, a line that starts with "Source:",
the chart itself, and then its number, like "Figure 4.4.5". So we cut from the title to the number.
"""
import json
import re

import pypdfium2 as pdfium

from rag.config import FIGURES, PAGES, PDF

ZOOM = 3           # 3 times the page size, so the small labels stay sharp
TITLE_SPACE = 36   # the title sits just above the "Source:" line
TOO_SMALL = 80    # a box shorter than this can't be a whole chart
NUMBER = re.compile(r"Figure (\d\.\d)\.(\d+)")


def lines(page):
    """Every piece of text on the page and where it sits, measured from the top left corner."""
    text, height = page.get_textpage(), page.get_height()
    found = []
    for i in range(text.count_rects()):
        left, bottom, right, top = text.get_rect(i)
        words = text.get_text_bounded(left, bottom, right, top).strip()
        if words:
            found.append({"text": words, "left": left, "right": right, "top": height - top, "bottom": height - bottom})
    return found


def real_number(printed, last):
    """A small footnote mark can stick to the number: "4.4.7" with note 10 reads as "4.4.710".
    The numbers only go up, so take the first digits that are bigger than the last figure."""
    for length in range(1, len(printed) + 1):
        if int(printed[:length]) > last:
            return int(printed[:length])
    return int(printed)


def find_figures(page):
    """Every chart on one page: its number, and the box around it (left, top, right, bottom)."""
    found = lines(page)
    sources = [x for x in found if x["text"].startswith("Source:")]
    numbers = [x for x in found if NUMBER.fullmatch(x["text"])]
    figures, used, last_bottom = [], [], 0
    for number in sorted(numbers, key=lambda x: (round(x["top"], -1), x["left"])):
        name = NUMBER.fullmatch(number["text"]).groups()
        above = [s for s in sources if s not in used and s["top"] < number["top"] - TOO_SMALL and s["left"] < number["right"]]
        if not above:  # a map or a photo: its title isn't text, so start where the last chart ended
            figures.append((name, (0, last_bottom, page.get_width(), number["top"] - 2)))
            last_bottom = number["bottom"]
            continue
        source = max(above, key=lambda s: (s["top"] // 40, s["left"]))
        beside = [s["left"] for s in sources if abs(s["top"] - source["top"]) < 30 and s["left"] > source["right"]]
        right = min(beside, default=page.get_width()) - 8
        used.append(source)
        last_bottom = number["bottom"]
        figures.append((name, (max(source["left"] - 24, 0), source["top"] - TITLE_SPACE, right, number["top"] - 2)))
    return figures


def cut_out(pdf_path=PDF, pages=PAGES, folder=FIGURES):
    """Save every chart as a picture, and a list of which page each one came from."""
    pdf, saved, last = pdfium.PdfDocument(pdf_path), [], {}
    folder.mkdir(parents=True, exist_ok=True)
    for page_number in pages:
        page = pdf[page_number - 1]
        figures = find_figures(page)
        if not figures:
            continue
        picture = page.render(scale=ZOOM).to_pil()
        for (section, printed), box in figures:
            last[section] = real_number(printed, last.get(section, 0))
            name = f"{section}.{last[section]}"
            picture.crop([int(side * ZOOM) for side in box]).save(folder / f"{name}.png")
            saved.append({"figure": name, "page": page_number, "file": f"{name}.png"})
    (folder / "figures.json").write_text(json.dumps(saved, indent=1))
    return saved


if __name__ == "__main__":
    print(f"{len(cut_out())} charts cut out of {len(PAGES)} pages")
