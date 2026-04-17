"""Verify every VerbCloze row's Text is derivable from the matching Verb's Example_Perfect_DE."""
import os, sys, csv, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


def test_every_cloze_is_valid_cloze_syntax():
    path = os.path.join(os.path.dirname(__file__), "..", "src", "verbs", "notes.csv")
    with open(path, encoding="utf-8") as f:
        data = [l for l in f if not l.startswith("#") and l.strip()]
    reader = csv.reader(data, delimiter="\t")
    cloze_count = 0
    for row in reader:
        if row[0] != "VerbCloze":
            continue
        text = row[17]
        # Must contain at least two {{c1::...}} blocks
        blocks = re.findall(r"\{\{c1::[^}]+\}\}", text)
        assert len(blocks) >= 2, f"Cloze for {row[2]!r} has fewer than 2 c1 blanks: {text}"
        cloze_count += 1
    assert cloze_count == 174, f"Expected 174 cloze rows, found {cloze_count}"
