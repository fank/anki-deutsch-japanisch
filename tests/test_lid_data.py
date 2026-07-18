import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import read_lid_notes

MEDIA_DIR = os.path.join(os.path.dirname(__file__), "..", "src", "lid", "media")

ALLGEMEIN = "Leben in Deutschland::01 Allgemein"
BW = "Leben in Deutschland::02 Baden-Württemberg"


def test_counts_and_numbering():
    rows = read_lid_notes()
    assert len(rows) == 310
    allgemein = [r for r in rows if r["deck"] == ALLGEMEIN]
    bw = [r for r in rows if r["deck"] == BW]
    assert [r["nummer"] for r in allgemein] == [str(n) for n in range(1, 301)]
    assert [r["nummer"] for r in bw] == [str(n) for n in range(301, 311)]


def test_field_integrity():
    for r in read_lid_notes():
        assert r["antwort"] in ("A", "B", "C", "D"), r["nummer"]
        assert r["frage"].strip(), r["nummer"]
        for opt in ("a", "b", "c", "d"):
            assert r[opt].strip(), f"empty option {opt} in Frage {r['nummer']}"
        assert r["erklaerung_jp"].strip(), f"missing JP explanation in Frage {r['nummer']}"
        # Explanation should actually contain Japanese characters
        assert re.search(r"[぀-ヿ一-鿿]", r["erklaerung_jp"]), r["nummer"]


def test_image_references_resolve():
    for r in read_lid_notes():
        if r["bild"]:
            m = re.search(r'src="(lid_\d+\.png)"', r["bild"])
            assert m, f"malformed Bild field in Frage {r['nummer']}"
            assert os.path.exists(os.path.join(MEDIA_DIR, m.group(1))), m.group(1)


def test_no_pdf_extraction_artifacts():
    for r in read_lid_notes():
        for field in ("frage", "a", "b", "c", "d"):
            # no merged next-question leftovers or leading question numbers
            assert not re.search(r"\bAufgabe \d+", r[field]), r["nummer"]
            assert not re.match(r"^\d+\.", r["frage"]), r["nummer"]
