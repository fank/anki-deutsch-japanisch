#!/usr/bin/env python3
"""
Fetch the official Goethe-Zertifikat B1 Wortliste from DWDS and convert
it to notes.csv in A1/A2-compatible format.

Usage:
    python src/b1/fetch_b1.py

The script downloads the official B1 word list from the DWDS API (hosted by
the Berlin-Brandenburg Academy of Sciences) and creates notes.csv with all
German words, articles (for nouns), and part-of-speech tags.

Japanese translation fields are left empty — fill them in with a translation
workflow (e.g., JMdict lookup, AI translation, or manual review).

Source: https://www.dwds.de/api/lemma/goethe/B1.csv
License: This word list is copyright-protected by Goethe-Institut e.V.
"""

import csv
import json
import os
import sys
import urllib.request

# DWDS API — official Goethe B1 Wortliste in CSV format
DWDS_B1_CSV = "https://www.dwds.de/api/lemma/goethe/B1.csv"
DWDS_B1_JSON = "https://www.dwds.de/api/lemma/goethe/B1.json"
DWDS_SOURCE_URL = "https://www.dwds.de/lemma/wortschatz-goethe-zertifikat/B1"

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
NOTES_PATH = os.path.join(SRC_DIR, "notes.csv")

# Default deck path for the B1 deck (matches config.json)
DECK_PATH = "ドイツ語 B1::B1 語彙"
DEFAULT_TOPIC = "B1 語彙"
DEFAULT_TAG = "B1_語彙"

# Map DWDS Wortart to our POS field
POS_MAP = {
    "Substantiv": "名詞",
    "Verb": "動詞",
    "Adjektiv": "形容詞",
    "Adverb": "副詞",
    "Konjunktion": "接続詞",
    "Präposition": "前置詞",
    "Pronominaladverb": "代名詞的副詞",
    "Demonstrativpronomen": "指示代名詞",
    "Indefinitpronomen": "不定代名詞",
    "Partikel": "不変化詞",
    "Interjektion": "間投詞",
    "Affix": "接辞",
    "Eigenname": "固有名詞",
    "Mehrwortausdruck": "複数語表現",
    "Komparativ": "比較級",
    "Symbol": "記号",
    "partizipiales Adjektiv": "形容詞",
}


def download_csv(url: str) -> list[dict]:
    """Download the B1 word list CSV from DWDS and parse into dicts."""
    print(f"  ⬇️  Downloading B1 word list from DWDS…")
    print(f"     {url}")
    with urllib.request.urlopen(url) as resp:
        text = resp.read().decode("utf-8-sig")

    reader = csv.DictReader(text.splitlines())
    rows = list(reader)
    print(f"     {len(rows)} entries found")
    return rows


def article_to_full(article: str) -> str:
    """Normalize article: 'der'/'die'/'das' as-is."""
    return article


def normalize_genus(genus: str) -> str:
    """Map DWDS genus to Japanese gender label."""
    mapping = {
        "mask.": "男性",
        "fem.": "女性",
        "neutr.": "中性",
    }
    return mapping.get(genus, genus)


def build_vocab_row(word: str, article: str, pos: str, genus: str) -> list:
    """Build a Vocabulary TSV row.

    Columns (14):
      1: notetype
      2: deck path
      3: german
      4: article
      5: plural
      6: japanese
      7: reading (katakana)
      8: part of speech
      9: example_de (or tts_text for Sentence)
     10: example_jp
     11: grammar_note
     12: topic
     13: (empty)
     14: tags
    """
    return [
        "Vocabulary",            # 1: notetype
        DECK_PATH,               # 2: deck
        word,                    # 3: german
        article,                 # 4: article
        "",                      # 5: plural (not available from DWDS)
        "",                      # 6: japanese ← FILL ME
        "",                      # 7: reading  ← FILL ME
        pos,                     # 8: part of speech
        "",                      # 9: example_de ← FILL ME
        "",                      # 10: example_jp ← FILL ME
        genus,                   # 11: grammar_note (gender info for nouns)
        DEFAULT_TOPIC,           # 12: topic
        "",                      # 13: (unused)
        DEFAULT_TAG,             # 14: tags
    ]


def convert_rows(rows: list[dict]) -> list[list]:
    """Convert DWDS CSV rows to notes.csv TSV rows."""
    out = []
    skipped = 0

    for row in rows:
        lemma = row.get("Lemma", "").strip()
        wortart = row.get("Wortart", "").strip()
        genus = row.get("Genus", "").strip()
        artikel = row.get("Artikel", "").strip()
        nur_plural = row.get("nur_im_Plural", "0").strip()

        if not lemma:
            skipped += 1
            continue

        # Skip affixes (e.g., "-weis", "-weise") — not standalone vocabulary
        if wortart == "Affix":
            skipped += 1
            continue

        # Map POS
        pos = POS_MAP.get(wortart, wortart)

        # Build grammar note
        grammar_parts = []
        if genus:
            gen_lbl = normalize_genus(genus)
            if gen_lbl:
                grammar_parts.append(gen_lbl)
        if nur_plural == "1":
            grammar_parts.append("複数形のみ")
        grammar_note = "／".join(grammar_parts) if grammar_parts else ""
        if wortart == "partizipiales Adjektiv":
            grammar_note = "分詞形容詞"

        # For nouns with an article, include article info in grammar note
        if wortart == "Substantiv" and artikel:
            if grammar_note:
                grammar_note = f"{grammar_note} ({artikel})"
            else:
                grammar_note = f"({artikel})"

        row_out = build_vocab_row(
            word=lemma,
            article=artikel if wortart == "Substantiv" else "",
            pos=pos,
            genus=grammar_note,
        )
        out.append(row_out)

    print(f"     {len(out)} rows generated, {skipped} skipped")
    return out


def write_notes_csv(rows: list[list], path: str):
    """Write notes.csv with the Anki-native TSV header."""
    header = [
        "#separator:Tab",
        "#html:true",
        "#notetype column:1",
        "#deck column:2",
        "#tags column:14",
    ]
    with open(path, "w", encoding="utf-8", newline="") as f:
        for line in header:
            f.write(line + "\n")
        writer = csv.writer(f, delimiter="\t")
        for row in rows:
            writer.writerow(row)


def main():
    print(f"\n📥 Fetching official Goethe-Zertifikat B1 Wortliste")
    print(f"   Source: {DWDS_SOURCE_URL}")

    data = download_csv(DWDS_B1_CSV)
    out_rows = convert_rows(data)
    write_notes_csv(out_rows, NOTES_PATH)

    print(f"\n   ✅ Written: {NOTES_PATH}")
    print(f"   📝 {len(out_rows)} vocabulary rows (Japanese fields empty — fill them in!)")
    print(f"\n💡 Next steps:")
    print(f"   1. Fill in Japanese translations (japanese, reading, example_de, example_jp)")
    print(f"   2. Run: make b1")
    print(f"   3. Find the deck at output/deutsch_b1_japanisch.apkg")


if __name__ == "__main__":
    main()
