"""Integrity checks for the checked-in src/praeteritum/notes.csv."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "praeteritum"))
from generate import read_praeteritum_notes
from derive import conjugate_praeteritum

LEVELS = {"A1", "A2", "B1", "B2", "C1", "C2"}


def rows():
    return read_praeteritum_notes()


def test_row_count_and_uniqueness():
    r = rows()
    assert len(r) >= 200
    infs = [x["infinitive"] for x in r]
    assert len(infs) == len(set(infs)), "duplicate infinitives"


def test_required_fields_nonempty():
    for x in rows():
        for key in ("infinitive", "ich", "du", "er", "wir", "ihr", "sie",
                    "japanese", "reading", "deck", "tags"):
            assert x[key], f"empty {key} for {x['infinitive'] or x}"


def test_levels_and_deck_names_consistent():
    for x in rows():
        assert x["level"] in LEVELS
        assert x["deck"].endswith(f"::{x['level']}")
        assert x["tags"] == f"{x['level']}_過去形"


def test_forms_match_derivation():
    # Every row's forms must be re-derivable from its ich-form stem.
    for x in rows():
        forms = conjugate_praeteritum(x["ich"])
        for person in ("ich", "du", "er", "wir", "ihr", "sie"):
            assert x[person] == forms[person], f"{x['infinitive']}: {person}"


def test_examples_come_in_pairs():
    for x in rows():
        assert bool(x["example_de"]) == bool(x["example_jp"]), x["infinitive"]


def test_known_forms():
    by_inf = {x["infinitive"]: x for x in rows()}
    assert by_inf["sein"]["du"] == "warst"
    assert by_inf["sein"]["ihr"] == "wart"
    assert by_inf["machen"]["ich"] == "machte"
    assert by_inf["arbeiten"]["du"] == "arbeitetest"
    assert by_inf["lesen"]["du"] == "lasest"
    assert by_inf["finden"]["ihr"] == "fandet"
