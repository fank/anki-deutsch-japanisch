import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import read_lid_notes

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "lid_notes_sample.csv")


def test_read_lid_notes_parses_rows():
    rows = read_lid_notes(FIXTURE)
    assert len(rows) == 2
    first = rows[0]
    assert first["deck"] == "Leben in Deutschland::01 Allgemein"
    assert first["nummer"] == "1"
    assert first["frage"].startswith("In Deutschland dürfen Menschen")
    assert first["antwort"] == "D"
    assert first["bild"] == ""
    assert first["erklaerung_jp"] != ""


def test_read_lid_notes_bw_subdeck_and_image():
    rows = read_lid_notes(FIXTURE)
    bw = rows[1]
    assert bw["deck"] == "Leben in Deutschland::02 Baden-Württemberg"
    assert bw["bild"] == '<img src="lid_301.png">'
