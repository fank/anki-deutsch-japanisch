#!/usr/bin/env python3
"""
Shared Anki deck generator.

Reads card data from notes.csv (Anki-native TSV) and deck config from JSON,
generates TTS audio, and builds .apkg decks.

Usage:
    python src/generate.py a1    # Build A1 deck
    python src/generate.py a2    # Build A2 deck
    python src/generate.py all   # Build both
"""

import csv
import genanki
import hashlib
import json
import os
import sys
import time

from gtts import gTTS

# ============================================================
# Paths
# ============================================================
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
TEMPLATE_DIR = os.path.join(SRC_DIR, "templates")
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")


def read_template(name):
    with open(os.path.join(TEMPLATE_DIR, name), "r", encoding="utf-8") as f:
        return f.read()


def read_css():
    return read_template("style.css")


def read_config(level):
    with open(os.path.join(SRC_DIR, level, "config.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def read_notes(level):
    """Read notes.csv (Anki-native TSV) and return (vocab_rows, phrase_rows, sentence_rows)."""
    path = os.path.join(SRC_DIR, level, "notes.csv")
    vocab = []
    phrases = []
    sentences = []

    with open(path, "r", encoding="utf-8") as f:
        # Skip Anki directive lines (start with #)
        rows = []
        for line in f:
            if not line.startswith("#"):
                rows.append(line.rstrip("\n"))

    reader = csv.reader(rows, delimiter="\t")
    for row in reader:
        if not row:
            continue
        notetype = row[0]
        # Columns: notetype, deck, german, article, plural, japanese, reading,
        #          pos, example_de, example_jp, grammar_note, topic, (reserved), tags
        if notetype == "Vocabulary":
            vocab.append({
                "german": row[2], "article": row[3], "plural": row[4],
                "japanese": row[5], "reading": row[6], "pos": row[7],
                "example_de": row[8], "example_jp": row[9],
                "grammar_note": row[10], "topic": row[11],
            })
        elif notetype == "Phrase":
            phrases.append({
                "german": row[2], "japanese": row[5], "reading": row[6],
                "grammar_note": row[10], "topic": row[11],
            })
        elif notetype == "Sentence":
            sentences.append({
                "german": row[2], "grammar_focus": row[3],
                "japanese": row[5], "grammar_note": row[10],
                "topic": row[11], "tts_text": row[8],
            })

    return vocab, phrases, sentences


# ============================================================
# Audio generation
# ============================================================
def make_audio(text, audio_dir, prefix, audio_files):
    clean = text.replace("...", "").replace("\u2026", "").replace("/", " ").strip()
    if not clean or clean == "-":
        return ""

    h = hashlib.md5(f"{clean}_de".encode()).hexdigest()[:12]
    filename = f"{prefix}_{h}.mp3"
    filepath = os.path.join(audio_dir, filename)

    if not os.path.exists(filepath):
        try:
            tts = gTTS(clean, lang="de")
            tts.save(filepath)
            time.sleep(0.15)
        except Exception as e:
            print(f"  \u26a0 Audio failed for '{clean}': {e}")
            return ""

    if filepath not in audio_files:
        audio_files.append(filepath)
    return f"[sound:{filename}]"


# ============================================================
# Deck builder
# ============================================================
def build_deck(level):
    cfg = read_config(level)
    level_dir = os.path.join(SRC_DIR, level)
    audio_dir = os.path.join(level_dir, "media")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    audio_files = []
    audio_prefix = f"de_{level}"
    css = read_css()

    vocab_rows, phrase_rows, sentence_rows = read_notes(level)

    vocab_model = genanki.Model(
        cfg["model_vocab_id"],
        f"German {level.upper()} Vocabulary (JP) + Audio",
        fields=[
            {"name": "German"}, {"name": "Article"}, {"name": "Plural"},
            {"name": "Japanese"}, {"name": "Reading"}, {"name": "PartOfSpeech"},
            {"name": "Example_DE"}, {"name": "Example_JP"}, {"name": "GrammarNote"},
            {"name": "Topic"}, {"name": "Level"}, {"name": "Audio"},
            {"name": "ExampleAudio"},
        ],
        templates=[
            {"name": "DE \u2192 JP", "qfmt": read_template("vocab_front.html"), "afmt": read_template("vocab_back.html")},
            {"name": "JP \u2192 DE", "qfmt": read_template("vocab_reverse_front.html"), "afmt": read_template("vocab_reverse_back.html")},
        ],
        css=css,
    )

    phrase_model = genanki.Model(
        cfg["model_phrase_id"],
        f"German {level.upper()} Phrases (JP) + Audio",
        fields=[
            {"name": "German"}, {"name": "Japanese"}, {"name": "Reading"},
            {"name": "GrammarNote"}, {"name": "Topic"}, {"name": "Level"},
            {"name": "Audio"},
        ],
        templates=[
            {"name": "DE \u2192 JP", "qfmt": read_template("phrase_front.html"), "afmt": read_template("phrase_back.html")},
        ],
        css=css,
    )

    if "model_sentence_id" in cfg:
        sentence_model = genanki.Model(
            cfg["model_sentence_id"],
            f"German {level.upper()} Sentences (JP) + Audio",
            fields=[
                {"name": "German"}, {"name": "Japanese"}, {"name": "GrammarFocus"},
                {"name": "GrammarNote"}, {"name": "Topic"}, {"name": "Level"},
                {"name": "Audio"},
            ],
            templates=[
                {"name": "DE \u2192 JP", "qfmt": read_template("sentence_front.html"), "afmt": read_template("sentence_back.html")},
            ],
            css=css,
        )

    deck = genanki.Deck(cfg["deck_id"], cfg["name"])
    deck.description = cfg["description"]

    note_count = 0
    current_topic = ""

    print(f"\n\U0001f3a7 Building {level.upper()} deck from notes.csv...")

    for row in vocab_rows:
        topic = row["topic"]
        if topic != current_topic:
            current_topic = topic
            print(f"  \U0001f4d6 {topic}")

        german, article = row["german"], row["article"]
        tts_text = f"{article} {german}".strip() if article else german
        audio = make_audio(tts_text, audio_dir, audio_prefix, audio_files)
        ex_audio = make_audio(row["example_de"], audio_dir, audio_prefix, audio_files) if row["example_de"] else ""

        tag = topic.replace(" ", "_").replace("&", "und")
        note = genanki.Note(
            model=vocab_model,
            fields=[german, article, row["plural"], row["japanese"], row["reading"],
                    row["pos"], row["example_de"], row["example_jp"],
                    row["grammar_note"], topic, level, audio, ex_audio],
            tags=[tag],
        )
        deck.add_note(note)
        note_count += 1

    for row in phrase_rows:
        topic = row["topic"]
        if topic != current_topic:
            current_topic = topic
            print(f"  \U0001f4d6 {topic}")

        audio = make_audio(row["german"], audio_dir, audio_prefix, audio_files)
        tag = topic.replace(" ", "_").replace("&", "und")
        note = genanki.Note(
            model=phrase_model,
            fields=[row["german"], row["japanese"], row["reading"],
                    row["grammar_note"], topic, level, audio],
            tags=[tag],
        )
        deck.add_note(note)
        note_count += 1

    if "model_sentence_id" in cfg:
        for row in sentence_rows:
            topic = row["topic"]
            if topic != current_topic:
                current_topic = topic
                print(f"  \U0001f4d6 {topic}")

            audio = make_audio(row["tts_text"], audio_dir, audio_prefix, audio_files)
            tag = topic.replace(" ", "_").replace("&", "und")
            note = genanki.Note(
                model=sentence_model,
                fields=[row["german"], row["japanese"], row["grammar_focus"],
                        row["grammar_note"], topic, level, audio],
                tags=[tag],
            )
            deck.add_note(note)
            note_count += 1

    output_path = os.path.join(OUTPUT_DIR, cfg["output_filename"])
    package = genanki.Package(deck)
    package.media_files = audio_files
    package.write_to_file(output_path)

    file_size = os.path.getsize(output_path)
    print(f"\n  \u2705 {level.upper()} deck: {output_path}")
    print(f"  \U0001f4dd Notes: {note_count}  |  \U0001f3a7 Audio: {len(audio_files)}  |  \U0001f4e6 {file_size / 1024 / 1024:.1f} MB")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("a1", "a2", "all"):
        print("Usage: python src/generate.py <a1|a2|all>")
        sys.exit(1)

    target = sys.argv[1]
    levels = ["a1", "a2"] if target == "all" else [target]
    for level in levels:
        build_deck(level)
    print("\n\U0001f389 Done!")


if __name__ == "__main__":
    main()
