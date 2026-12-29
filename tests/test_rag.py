from evals.run import has
from rag.figures import real_number
from rag.text import only_sentences, split


def test_split_keeps_every_word():
    text = " ".join(f"word{n}" for n in range(600))
    chunks = split(text)
    assert len(chunks) > 1 and all(len(c) <= 900 for c in chunks)
    assert {w for c in chunks for w in c.split()} == set(text.split())


def test_chart_labels_are_left_out():
    line = "In 2025, Singapore led with 4.69% of all job postings that required AI skills."
    assert only_sentences(f"12,609\nPython\n{line}\n2024") == line


def test_footnote_marks_are_cut_off():
    assert real_number("710", 6) == 7
    assert real_number("21", 16) == 21
    assert real_number("8", 7) == 8


def test_numbers_are_checked_exactly():
    assert has("It was 12,609 postings [1].", "12,609")
    assert has("They spent $5.90 billion.", "5.9")
    assert not has("They spent $15.9 billion.", "5.9")
    assert not has("They spent $5.91 billion.", "5.9")
    assert has("A share of 3.00%.", "3%")
    assert not has("It grew 162%.", "16%")
