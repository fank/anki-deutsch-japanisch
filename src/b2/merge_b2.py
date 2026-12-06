#!/usr/bin/env python3
"""
Merge reviewed B2 work batches into src/b2/notes.csv.

Usage:
    python src/b2/merge_b2.py                # write notes.csv
    python src/b2/merge_b2.py --prune-media  # after `make b2`: delete unused audio

Reads src/b2/work/batch_*.jsonl (see select_b2.py / check_batch.py), then:
  - validates every batch and requires every selected id to be covered,
  - drops entries marked keep=false,
  - re-checks overlap with the A1, A2 and B1 decks (only entries selected
    with an overlap_reason may repeat a lower-level headword; those are
    listed with their reason in overlap_allowed.tsv),
  - merges duplicates,
  - pins each note's Anki GUID (column 13): the legacy GUID when the entry
    is the same word and meaning as a note of the old deck, otherwise a GUID
    derived from notetype + headword + article, so later text edits update
    the note in Anki instead of creating a new one,
  - sorts by topic, then alphabetically, and writes the Anki-native TSV.
"""

import argparse
import csv
import glob
import json
import os
import re
import sys

from genanki import guid_for

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC_DIR)
ROOT_SRC = os.path.dirname(SRC_DIR)
WORK_DIR = os.path.join(SRC_DIR, "work")
NOTES_PATH = os.path.join(SRC_DIR, "notes.csv")
OVERLAP_PATH = os.path.join(SRC_DIR, "overlap_allowed.tsv")
MEDIA_DIR = os.path.join(SRC_DIR, "media")
LOWER_LEVELS = ("a1", "a2", "b1")
DECK = "ドイツ語 B2"
HEADER = ("#separator:Tab", "#html:true", "#notetype column:1", "#deck column:2",
          "#guid column:13", "#tags column:14")
EXTRA_TAG = "B2_exam"


def norm(text: str) -> str:
    return text.strip().rstrip(".!?,").lower()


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


def new_guid(rec: dict) -> str:
    return guid_for("deutsch-b2-exam", rec["type"], rec["german"], rec.get("article", ""))


def load() -> tuple[list[dict], dict[int, dict]]:
    from check_batch import check_file
    paths = sorted(glob.glob(os.path.join(WORK_DIR, "batch_*.jsonl")))
    errs = [e for p in paths for e in check_file(p)]
    if errs:
        print("\n".join(errs))
        sys.exit(f"❌ {len(errs)} validation error(s)")
    recs = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            recs += [json.loads(l) for l in f if l.strip()]
    inputs = {}
    for p in glob.glob(os.path.join(WORK_DIR, "input_*.json")):
        with open(p, encoding="utf-8") as f:
            inputs.update({e["id"]: e for e in json.load(f)})
    missing = set(inputs) - {r["id"] for r in recs}
    if missing:
        sys.exit(f"❌ selected ids without a batch entry: {sorted(missing)[:20]}")
    return recs, inputs


def to_row(r: dict) -> list[str]:
    tags = f"{r['topic'].replace(' ', '_')} {EXTRA_TAG}"
    if r["type"] == "Vocabulary":
        return ["Vocabulary", DECK, r["german"], r["article"], r["plural"],
                r["japanese"], r["reading"], r["pos"], r["example_de"],
                r["example_jp"], r["grammar_note"], r["topic"], r["guid"], tags]
    return ["Phrase", DECK, r["german"], "", "", r["japanese"], r["reading"], "",
            "", "", r["grammar_note"], r["topic"], r["guid"], tags]


def merge():
    recs, inputs = load()
    known = lower_level_words()
    order = {c: i for i, c in enumerate(sorted({r["topic"] for r in recs if r["keep"]}))}

    dropped = [r for r in recs if not r["keep"]]
    kept = [r for r in recs if r["keep"]]
    overlap = [r for r in kept if norm(r["german"]) in known
               and not inputs[r["id"]].get("overlap_reason", "").strip()]
    kept = [r for r in kept if r not in overlap]

    seen, unique, dupes = set(), [], []
    for r in kept:
        k = (r["type"], r["german"].lower(), r.get("article", ""))
        if k in seen:
            dupes.append(r)
            continue
        seen.add(k)
        r["guid"] = r["legacy_guid"] or new_guid(r)
        unique.append(r)
    guids = [r["guid"] for r in unique]
    if len(guids) != len(set(guids)):
        sys.exit("❌ duplicate GUIDs (a legacy GUID was assigned twice)")

    unique.sort(key=lambda r: (order[r["topic"]], r["type"] != "Vocabulary",
                               sort_key(r["german"]), r.get("article", "")))
    with open(NOTES_PATH, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(HEADER) + "\n")
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        for r in unique:
            w.writerow(to_row(r))

    allowed = [(r["german"], inputs[r["id"]]["overlap_reason"].strip())
               for r in unique if norm(r["german"]) in known]
    with open(OVERLAP_PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["german", "reason"])
        w.writerows(sorted(allowed, key=lambda a: sort_key(a[0])))

    vocab = sum(r["type"] == "Vocabulary" for r in unique)
    print(f"  kept A1–B1 overlap:   {len(allowed)} (see overlap_allowed.tsv)")
    print(f"  batch entries:        {len(recs)}")
    print(f"  dropped by review:    {len(dropped)}")
    print(f"  A1–B1 overlap:        {len(overlap)} {[r['german'] for r in overlap][:10]}")
    print(f"  duplicates:           {len(dupes)} {[r['german'] for r in dupes][:10]}")
    print(f"  legacy GUIDs kept:    {sum(bool(r['legacy_guid']) for r in unique)}")
    print(f"  ✅ {vocab} vocabulary + {len(unique) - vocab} phrases → {NOTES_PATH}")


def prune_media():
    import hashlib
    sys.path.insert(0, ROOT_SRC)
    from generate import read_notes
    vocab, phrases, _ = read_notes("b2")
    texts = [f"{v['article']} {v['german']}".strip() for v in vocab]
    texts += [v["example_de"] for v in vocab if v["example_de"]] + [p["german"] for p in phrases]
    used = set()
    for t in texts:
        clean = t.replace("...", "").replace("\u2026", "").replace("/", " ").strip()
        used.add(f"de_b2_{hashlib.md5(f'{clean}_de'.encode()).hexdigest()[:12]}.mp3")
    removed = 0
    for name in os.listdir(MEDIA_DIR):
        if re.match(r"de_b2_[0-9a-f]{12}\.mp3$", name) and name not in used:
            os.remove(os.path.join(MEDIA_DIR, name))
            removed += 1
    print(f"  🧹 removed {removed} unused audio files, {len(used)} in use")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prune-media", action="store_true")
    args = ap.parse_args()
    prune_media() if args.prune_media else merge()


if __name__ == "__main__":
    main()
