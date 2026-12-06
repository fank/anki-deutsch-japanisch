#!/usr/bin/env python3
"""
Write src/b2/legacy_guids.tsv: the Anki GUIDs of the B2 deck released in
v0.7.0 (the news-based word list).

Usage:
    python src/b2/legacy.py

genanki derives a note's GUID from all of its field values, so the GUIDs
can be recomputed from the old notes.csv (`git show v0.7.0:src/b2/notes.csv`).
merge_b2.py reuses a legacy GUID when a new entry is the same word with
the same meaning, so Anki updates that note in place and keeps its review
history. Every other legacy note is obsolete and can be deleted after import
(see README).
"""

import csv
import hashlib
import io
import os
import subprocess

from genanki import guid_for

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
LEGACY_PATH = os.path.join(SRC_DIR, "legacy_guids.tsv")
LEGACY_REF = "v0.7.0:src/b2/notes.csv"
FIELDS = ["notetype", "german", "article", "japanese", "guid"]


def _sound(text: str) -> str:
    """Audio field value exactly as generate.make_audio produced it for 'b2'."""
    clean = text.replace("...", "").replace("\u2026", "").replace("/", " ").strip()
    if not clean or clean == "-":
        return ""
    h = hashlib.md5(f"{clean}_de".encode()).hexdigest()[:12]
    return f"[sound:de_b2_{h}.mp3]"


def legacy_rows(notes_text: str) -> list[dict]:
    lines = [l for l in notes_text.splitlines() if not l.startswith("#")]
    out = []
    for r in csv.reader(lines, delimiter="\t"):
        if not r:
            continue
        if r[0] == "Vocabulary":
            german, article = r[2], r[3]
            tts = f"{article} {german}".strip() if article else german
            fields = [german, article, r[4], r[5], r[6], r[7], r[8], r[9], r[10],
                      r[11], "b2", _sound(tts), _sound(r[8]) if r[8] else ""]
        elif r[0] == "Phrase":
            german, article = r[2], ""
            fields = [german, r[5], r[6], r[10], r[11], "b2", _sound(german)]
        else:
            continue
        out.append({"notetype": r[0], "german": german, "article": article,
                    "japanese": r[5], "guid": guid_for(*fields)})
    return out


def read_legacy(path: str = LEGACY_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def main():
    root = os.path.dirname(os.path.dirname(SRC_DIR))
    text = subprocess.run(["git", "show", LEGACY_REF], cwd=root, check=True,
                          capture_output=True, text=True).stdout
    rows = legacy_rows(text)
    with open(LEGACY_PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, delimiter="\t", lineterminator="\n",
                           quoting=csv.QUOTE_NONE, escapechar=None)
        w.writeheader()
        w.writerows(rows)
    print(f"  ✅ {len(rows)} legacy GUIDs → {LEGACY_PATH}")


if __name__ == "__main__":
    main()
