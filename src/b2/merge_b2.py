#!/usr/bin/env python3
"""
Merge reviewed B2 work batches into src/b2/notes.csv.

Usage:
    python src/b2/merge_b2.py

Reads src/b2/work/batch_*.jsonl (see fetch_b2.py / check_batch.py), then:
  - validates every batch and requires every source id to be covered,
  - drops entries marked keep=false,
  - drops words already taught in the A1, A2 or B1 decks,
  - merges duplicates (the same lemma from different inflected source forms),
  - sorts vocabulary and phrases alphabetically,
  - writes notes.csv in the same Anki-native TSV format as the other decks.
"""

import csv
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_batch import check_file  # noqa: E402

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_SRC = os.path.dirname(SRC_DIR)
WORK_DIR = os.path.join(SRC_DIR, "work")
NOTES_PATH = os.path.join(SRC_DIR, "notes.csv")
LOWER_LEVELS = ("a1", "a2", "b1")

VOCAB_DECK, VOCAB_TOPIC = "ドイツ語 B2::B2 語彙", "B2 語彙"
PHRASE_DECK, PHRASE_TOPIC = "ドイツ語 B2::B2 表現", "B2 表現"


def norm(text: str) -> str:
    return text.strip().rstrip(".!?").lower()


def sort_key(text: str) -> str:
    t = text.lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss")):
        t = t.replace(a, b)
    return t


def lower_level_words() -> set[str]:
    words = set()
    for level in LOWER_LEVELS:
        with open(os.path.join(ROOT_SRC, level, "notes.csv"), encoding="utf-8") as f:
            for row in csv.reader((l for l in f if not l.startswith("#")), delimiter="\t"):
                if len(row) > 2 and row[0] in ("Vocabulary", "Phrase"):
                    words.add(norm(row[2]))
    return words


def source_ids() -> set[int]:
    with open(os.path.join(WORK_DIR, "source.tsv"), encoding="utf-8") as f:
        return {int(r["id"]) for r in csv.DictReader(f, delimiter="\t")}


def load_batches() -> list[dict]:
    paths = sorted(glob.glob(os.path.join(WORK_DIR, "batch_*.jsonl")))
    errs = [e for p in paths for e in check_file(p)]
    if errs:
        print("\n".join(errs))
        sys.exit(f"❌ {len(errs)} validation error(s)")
    recs = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            recs += [json.loads(l) for l in f if l.strip()]
    missing = source_ids() - {r["id"] for r in recs}
    if missing:
        sys.exit(f"❌ source ids without a batch entry: {sorted(missing)[:20]}…")
    return recs


def to_row(r: dict) -> list[str]:
    if r["type"] == "Vocabulary":
        return ["Vocabulary", VOCAB_DECK, r["german"], r["article"], r["plural"],
                r["japanese"], r["reading"], r["pos"], r["example_de"],
                r["example_jp"], r["grammar_note"], VOCAB_TOPIC, "",
                VOCAB_TOPIC.replace(" ", "_")]
    return ["Phrase", PHRASE_DECK, r["german"], "", "", r["japanese"],
            r["reading"], "", "", "", r["grammar_note"], PHRASE_TOPIC, "",
            PHRASE_TOPIC.replace(" ", "_")]


def main():
    recs = load_batches()
    known = lower_level_words()

    dropped = [r for r in recs if not r["keep"]]
    kept = [r for r in recs if r["keep"]]
    overlap = [r for r in kept if norm(r["german"]) in known]
    kept = [r for r in kept if norm(r["german"]) not in known]

    seen, unique, dupes = set(), [], []
    for r in kept:
        key = (r["type"], r["german"].lower(), r.get("article", ""))
        if key in seen:
            dupes.append(r)
            continue
        seen.add(key)
        unique.append(r)

    vocab = sorted((r for r in unique if r["type"] == "Vocabulary"),
                   key=lambda r: (sort_key(r["german"]), r["article"]))
    phrases = sorted((r for r in unique if r["type"] == "Phrase"),
                     key=lambda r: sort_key(r["german"]))

    with open(NOTES_PATH, "w", encoding="utf-8", newline="") as f:
        for line in ("#separator:Tab", "#html:true", "#notetype column:1",
                     "#deck column:2", "#tags column:14"):
            f.write(line + "\n")
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        for r in vocab + phrases:
            w.writerow(to_row(r))

    print(f"  source entries:         {len(recs)}")
    print(f"  dropped by review:      {len(dropped)}")
    print(f"  already in A1–B1:       {len(overlap)}")
    print(f"  duplicate lemmas:       {len(dupes)}")
    print(f"  ✅ {len(vocab)} vocabulary + {len(phrases)} phrases → {NOTES_PATH}")


if __name__ == "__main__":
    main()
