#!/usr/bin/env python3
"""
Select B2 deck entries from per-category candidate lists.

Usage:
    python src/b2/select_b2.py --check src/b2/work/candidates_07.jsonl
    python src/b2/select_b2.py [--include-rare] [--batch-size 50]

Candidates (src/b2/work/candidates_NN.jsonl, NN = category id from
categories.json) hold one proposed entry per line:
  {"german": "einen Antrag stellen", "type": "Vocabulary", "pos": "動詞句",
   "article": "", "sense": "申請する", "priority": 1,
   "tasks": ["Schreiben", "Lesen"], "overlap_reason": ""}

priority: 1 = needed for exam tasks or core to the topic, 2 = useful,
3 = rarer. overlap_reason explains why a headword that the A1–B1 decks
already teach is still worth a B2 card (distinct meaning or expression).

Selection keeps priority 1 and 2 (3 only with --include-rare), merges
duplicates across categories (first category wins), drops A1–B1 overlap
without an overlap_reason, attaches legacy-deck matches (legacy_guids.tsv)
and writes src/b2/work/input_NN.json batches plus selection_report.txt.
"""

import argparse
import glob
import json
import os
import sys

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC_DIR)
from legacy import read_legacy  # noqa: E402
from merge_b2 import lower_level_words, norm  # noqa: E402

WORK_DIR = os.path.join(SRC_DIR, "work")
TYPES = {"Vocabulary", "Phrase"}
TASKS = {"Lesen", "Hören", "Sprachbausteine", "Schreiben", "Sprechen"}


def categories() -> list[dict]:
    with open(os.path.join(SRC_DIR, "categories.json"), encoding="utf-8") as f:
        return json.load(f)["categories"]


def check_candidate(c: dict) -> list[str]:
    errs = []
    for k in ("german", "type", "pos", "article", "sense", "overlap_reason"):
        if not isinstance(c.get(k), str):
            errs.append(f"{k} must be a string")
    if errs:
        return errs
    if not c["german"].strip() or c["german"] != c["german"].strip():
        errs.append("german empty or padded")
    if c["type"] not in TYPES:
        errs.append(f"type must be one of {sorted(TYPES)}")
    if c["article"] not in ("", "der", "die", "das"):
        errs.append("article must be der/die/das or empty")
    if c.get("priority") not in (1, 2, 3):
        errs.append("priority must be 1, 2 or 3")
    tasks = c.get("tasks")
    if not isinstance(tasks, list) or not tasks or not set(tasks) <= TASKS:
        errs.append(f"tasks must be a non-empty subset of {sorted(TASKS)}")
    return errs


def strip_article(c: dict) -> dict:
    """'der Mangel' with article '' or 'der' -> german 'Mangel', article 'der'."""
    head, _, rest = c["german"].partition(" ")
    if head in ("der", "die", "das") and rest and c["type"] == "Vocabulary" \
            and c["article"] in ("", head) and rest[:1].isupper():
        return {**c, "german": rest, "article": head}
    return c


def load(path: str) -> tuple[list[dict], list[str]]:
    recs, errs = [], []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                c = json.loads(line)
            except json.JSONDecodeError as e:
                errs.append(f"{path}:{n}: invalid JSON: {e}")
                continue
            e = check_candidate(c)
            errs += [f"{path}:{n}: {m}" for m in e]
            recs.append(strip_article(c) if not e else c)
    return recs, errs


def key(c: dict) -> tuple[str, str]:
    return norm(c["german"]), c["article"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", nargs="+", help="only validate candidate files")
    ap.add_argument("--include-rare", action="store_true")
    ap.add_argument("--batch-size", type=int, default=50)
    args = ap.parse_args()

    if args.check:
        errs = []
        known = lower_level_words()
        for p in args.check:
            recs, e = load(p)
            errs += e
            for c in recs:
                if not e and norm(c["german"]) in known and not c["overlap_reason"].strip():
                    errs.append(f"{p}: {c['german']!r} is already in A1–B1; drop it or give overlap_reason")
        print("\n".join(errs) if errs else f"✅ valid ({sum(len(load(p)[0]) for p in args.check)} candidates)")
        sys.exit(1 if errs else 0)

    known = lower_level_words()
    legacy = read_legacy()
    report, selected, seen = [], [], {}
    dropped = {"duplicate": [], "overlap": [], "rare": []}
    for cat in categories():
        path = os.path.join(WORK_DIR, f"candidates_{cat['id']}.jsonl")
        if not os.path.exists(path):
            sys.exit(f"❌ missing {path}")
        recs, errs = load(path)
        if errs:
            sys.exit("\n".join(errs))
        kept = 0
        for c in sorted(recs, key=lambda c: c["priority"]):
            k = key(c)
            if k in seen:
                dropped["duplicate"].append(f"{c['german']} ({cat['id']} → {seen[k]})")
                continue
            if norm(c["german"]) in known and not c["overlap_reason"].strip():
                dropped["overlap"].append(c["german"])
                continue
            if c["priority"] == 3 and not args.include_rare:
                dropped["rare"].append(f"{c['german']} ({cat['id']})")
                continue
            seen[k] = cat["id"]
            matches = [{"guid": r["guid"], "japanese": r["japanese"]} for r in legacy
                       if r["notetype"] == c["type"] and r["german"].lower() == c["german"].lower()
                       and r["article"] == c["article"]]
            selected.append({**c, "topic": cat["topic"], "legacy": matches})
            kept += 1
        report.append(f"{cat['topic']}: {kept} selected / {len(recs)} candidates")

    for old in glob.glob(os.path.join(WORK_DIR, "input_*.json")):
        os.remove(old)
    for i, c in enumerate(selected, start=1):
        c["id"] = i
    n = 0
    for start in range(0, len(selected), args.batch_size):
        n += 1
        with open(os.path.join(WORK_DIR, f"input_{n:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(selected[start:start + args.batch_size], f, ensure_ascii=False, indent=1)

    report.append(f"\nselected {len(selected)} entries in {n} batches; "
                  f"{sum(1 for c in selected if c['legacy'])} match a legacy note")
    for why, items in dropped.items():
        report.append(f"\ndropped ({why}): {len(items)}\n  " + "\n  ".join(items))
    text = "\n".join(report)
    with open(os.path.join(WORK_DIR, "selection_report.txt"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text[:3000])


if __name__ == "__main__":
    main()
