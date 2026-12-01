"""Deck and note-type IDs must be unique across all decks.

Anki identifies note types and decks by ID, so two decks sharing an ID clash
when both are imported into the same collection.
"""
import glob
import json
import os
import sys
from collections import Counter

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)
from generate import read_lid_notes  # noqa: E402

LEVEL_SUBDECKS = 6  # verbs / praeteritum: A1–C2 sub-decks at deck_id + 1..6


def configs():
    out = {}
    for path in sorted(glob.glob(os.path.join(SRC, "*", "config.json"))):
        with open(path, encoding="utf-8") as f:
            out[os.path.basename(os.path.dirname(path))] = json.load(f)
    return out


def deck_ids(name, cfg):
    base = cfg["deck_id"]
    if name in ("verbs", "praeteritum"):
        return [base] + [base + i for i in range(1, LEVEL_SUBDECKS + 1)]
    if name == "lid":
        n = len({r["deck"] for r in read_lid_notes()})
        return [base] + [base + i for i in range(1, n + 1)]
    return [base]


def test_model_ids_unique():
    ids = [(v, name) for name, cfg in configs().items()
           for k, v in cfg.items() if k.startswith("model_") and k.endswith("_id")]
    dup = {v for v, n in Counter(v for v, _ in ids).items() if n > 1}
    assert not dup, [x for x in ids if x[0] in dup]


def test_deck_ids_unique():
    ids = [(d, name) for name, cfg in configs().items() for d in deck_ids(name, cfg)]
    dup = {v for v, n in Counter(v for v, _ in ids).items() if n > 1}
    assert not dup, [x for x in ids if x[0] in dup]
