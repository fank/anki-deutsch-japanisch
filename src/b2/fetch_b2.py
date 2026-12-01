#!/usr/bin/env python3
"""
Fetch the community Goethe-B2 word list and split it into work batches.

Usage:
    python src/b2/fetch_b2.py [--batch-size 80]

Source: https://github.com/magdalena-trivina/goethe-zertifikat-b2-wortliste
(B2_Vocabs_All.csv, German,English). This is a personal collection of words
gathered while preparing for the Goethe B2 exam (Easy German, Tagesschau,
Lage der Nation, Deutschlandfunk). It is NOT an official Goethe-Institut list
(Goethe only publishes A1–B1 Wortlisten).

The raw list is noisy (inflected forms, lowercase nouns, typos, duplicates,
idioms), so it is not converted mechanically. This script only:
  1. downloads the list at a pinned commit,
  2. drops exact duplicates (case-insensitive German + English),
  3. writes src/b2/work/source.tsv and src/b2/work/input_NN.tsv batches.

Each batch is then normalized and translated into src/b2/work/batch_NN.jsonl
(validated by check_batch.py) and merged into notes.csv by merge_b2.py.
src/b2/work/ is not committed.
"""

import argparse
import csv
import io
import os
import urllib.request

SOURCE_COMMIT = "6994ea402c788979afcda448538339fa66cff946"
SOURCE_URL = (
    "https://raw.githubusercontent.com/magdalena-trivina/"
    f"goethe-zertifikat-b2-wortliste/{SOURCE_COMMIT}/B2_Vocabs_All.csv"
)

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = os.path.join(SRC_DIR, "work")


def download() -> list[tuple[str, str]]:
    print(f"  ⬇️  {SOURCE_URL}")
    with urllib.request.urlopen(SOURCE_URL) as resp:
        text = resp.read().decode("utf-8-sig")
    rows = []
    for row in csv.DictReader(io.StringIO(text)):
        de = " ".join((row.get("German") or "").split())
        en = " ".join((row.get("English") or "").split())
        if de:
            rows.append((de, en))
    print(f"     {len(rows)} raw entries")
    return rows


def dedupe(rows):
    seen = set()
    out = []
    for de, en in rows:
        key = (de.lower(), en.lower())
        if key in seen:
            continue
        seen.add(key)
        out.append((de, en))
    print(f"     {len(out)} after exact dedupe")
    return out


def write_tsv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "german", "english"])
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-size", type=int, default=80)
    args = ap.parse_args()

    os.makedirs(WORK_DIR, exist_ok=True)
    rows = dedupe(download())
    numbered = [(i, de, en) for i, (de, en) in enumerate(rows, start=1)]
    write_tsv(os.path.join(WORK_DIR, "source.tsv"), numbered)

    n = 0
    for start in range(0, len(numbered), args.batch_size):
        n += 1
        write_tsv(os.path.join(WORK_DIR, f"input_{n:02d}.tsv"),
                  numbered[start:start + args.batch_size])
    print(f"  ✅ {n} batches in {WORK_DIR}")


if __name__ == "__main__":
    main()
