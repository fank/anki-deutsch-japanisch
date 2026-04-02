#!/usr/bin/env python3
"""
Shared Anki deck generator.

Usage:
    python src/generate.py a1    # Build A1 deck
    python src/generate.py a2    # Build A2 deck
    python src/generate.py all   # Build both
"""

import genanki
import hashlib
import importlib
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


def read_template(name: str) -> str:
    """Read an HTML template file from src/templates/."""
    path = os.path.join(TEMPLATE_DIR, name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_css() -> str:
    """Read the shared stylesheet."""
    return read_template("style.css")


# ============================================================
# Audio generation
# ============================================================
def make_audio(text: str, audio_dir: str, prefix: str, audio_files: list) -> str:
    """Generate a TTS audio file and return an Anki [sound:...] tag."""
    clean = text.replace("...", "").replace("…", "").replace("/", " ").strip()
    if not clean or clean == "-":
        return ""

    h = hashlib.md5(f"{clean}_de".encode()).hexdigest()[:12]
    filename = f"{prefix}_{h}.mp3"
    filepath = os.path.join(audio_dir, filename)

    if not os.path.exists(filepath):
        try:
            tts = gTTS(clean, lang="de")
            tts.save(filepath)
            time.sleep(0.15)  # Rate limiting
        except Exception as e:
            print(f"  ⚠ Audio failed for '{clean}': {e}")
            return ""

    if filepath not in audio_files:
        audio_files.append(filepath)
    return f"[sound:{filename}]"


# ============================================================
# Deck builder
# ============================================================
def build_deck(level: str) -> None:
    """Build an Anki deck for the given level (a1 or a2)."""
    # Import the data module for this level
    level_dir = os.path.join(SRC_DIR, level)
    sys.path.insert(0, level_dir)
    data = importlib.import_module("data")
    sys.path.pop(0)

    cfg = data.DECK_CONFIG
    audio_dir = os.path.join(level_dir, "media")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    audio_files: list[str] = []
    audio_prefix = f"de_{level}"

    # Load templates
    css = read_css()

    vocab_model = genanki.Model(
        cfg["model_vocab_id"],
        f'German {level.upper()} Vocabulary (JP) + Audio',
        fields=[
            {"name": "German"}, {"name": "Article"}, {"name": "Plural"},
            {"name": "Japanese"}, {"name": "Reading"}, {"name": "PartOfSpeech"},
            {"name": "Example_DE"}, {"name": "Example_JP"}, {"name": "GrammarNote"},
            {"name": "Topic"}, {"name": "Level"}, {"name": "Audio"},
            {"name": "ExampleAudio"},
        ],
        templates=[
            {
                "name": "DE → JP",
                "qfmt": read_template("vocab_front.html"),
                "afmt": read_template("vocab_back.html"),
            },
            {
                "name": "JP → DE",
                "qfmt": read_template("vocab_reverse_front.html"),
                "afmt": read_template("vocab_reverse_back.html"),
            },
        ],
        css=css,
    )

    phrase_model = genanki.Model(
        cfg["model_phrase_id"],
        f'German {level.upper()} Phrases (JP) + Audio',
        fields=[
            {"name": "German"}, {"name": "Japanese"}, {"name": "Reading"},
            {"name": "GrammarNote"}, {"name": "Topic"}, {"name": "Level"},
            {"name": "Audio"},
        ],
        templates=[
            {
                "name": "DE → JP",
                "qfmt": read_template("phrase_front.html"),
                "afmt": read_template("phrase_back.html"),
            },
        ],
        css=css,
    )

    deck = genanki.Deck(cfg["deck_id"], cfg["name"])
    deck.description = cfg["description"]

    note_count = 0

    # Process vocabulary
    print(f"\n🎙️  Building {level.upper()} deck...")
    current_topic = ""

    for v in data.VOCAB:
        german, article, plural, japanese, reading, pos, ex_de, ex_jp, grammar, topic = v
        if topic != current_topic:
            current_topic = topic
            print(f"  📖 {topic}")

        tts_text = f"{article} {german}".strip() if article else german
        audio = make_audio(tts_text, audio_dir, audio_prefix, audio_files)
        ex_audio = make_audio(ex_de, audio_dir, audio_prefix, audio_files) if ex_de else ""

        tag = topic.replace(" ", "_").replace("&", "und")
        note = genanki.Note(
            model=vocab_model,
            fields=[german, article, plural, japanese, reading, pos,
                    ex_de, ex_jp, grammar, topic, level, audio, ex_audio],
            tags=[tag],
        )
        deck.add_note(note)
        note_count += 1

    # Process phrases
    for p in data.PHRASES:
        german, japanese, reading, grammar, topic = p
        if topic != current_topic:
            current_topic = topic
            print(f"  📖 {topic}")

        audio = make_audio(german, audio_dir, audio_prefix, audio_files)

        tag = topic.replace(" ", "_").replace("&", "und")
        note = genanki.Note(
            model=phrase_model,
            fields=[german, japanese, reading, grammar, topic, level, audio],
            tags=[tag],
        )
        deck.add_note(note)
        note_count += 1

    # Package
    output_path = os.path.join(OUTPUT_DIR, cfg["output_filename"])
    package = genanki.Package(deck)
    package.media_files = audio_files
    package.write_to_file(output_path)

    file_size = os.path.getsize(output_path)
    print(f"\n  ✅ {level.upper()} deck created: {output_path}")
    print(f"  📝 Notes: {note_count}")
    print(f"  🎙️  Audio files: {len(audio_files)}")
    print(f"  📦 Size: {file_size / 1024 / 1024:.1f} MB")


# ============================================================
# CLI
# ============================================================
def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("a1", "a2", "all"):
        print("Usage: python src/generate.py <a1|a2|all>")
        sys.exit(1)

    target = sys.argv[1]
    levels = ["a1", "a2"] if target == "all" else [target]

    for level in levels:
        build_deck(level)

    print("\n🎉 Done!")


if __name__ == "__main__":
    main()
