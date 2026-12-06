#!/usr/bin/env python3
"""
Shared Anki deck generator.

Reads card data from notes.csv (Anki-native TSV) and deck config from JSON,
generates TTS audio, and builds .apkg decks.

Usage:
    python src/generate.py a1     # Build A1 deck
    python src/generate.py a2     # Build A2 deck
    python src/generate.py b1     # Build B1 deck
    python src/generate.py b2     # Build B2 deck
    python src/generate.py verbs  # Build irregular-verbs deck
    python src/generate.py all    # Build all decks
"""

import csv
import genanki
import hashlib
import json
import os
import re
import sys
import time

from gtts import gTTS


# ============================================================
# Cloze conversion
# ============================================================
def auxiliary_class(auxiliary: str) -> str:
    """Map auxiliary string to a CSS class name (slashes → hyphens)."""
    return "aux-" + auxiliary.replace("/", "-")


def ablaut_display(infinitive: str, preterite: str, participle: str, ablaut_class: str) -> str:
    """Render 'infinitive → preterite → participle' with stem vowels highlighted.

    Takes an AblautClass like 'e-a-o' and produces HTML with each stem vowel
    wrapped in <b class="stem-vowel">…</b>. Returns empty string if ablaut_class
    is empty or malformed (e.g. fully-irregular verbs with no ablaut pattern).

    Heuristic: find the LAST occurrence of the stem vowel BEFORE the '-en'
    infinitive/participle ending. This correctly locates the stem vowel even
    for verbs with an inseparable prefix whose own vowel would otherwise be
    matched first (e.g. 'empfehlen' → 'empf<e>hlen', not '<e>mpfehlen').
    Falls back to a full-word search if the stripped form doesn't contain
    the vowel (covers short preterites like 'kam' and participles where the
    digraph straddles the ending like 'geschrien').
    """
    if not ablaut_class:
        return ""
    parts = ablaut_class.split("-")
    if len(parts) != 3:
        return ""
    v_inf, v_pret, v_past = parts

    def highlight(word, vowel):
        stripped = word[:-2] if len(word) > 2 else word
        idx = stripped.rfind(vowel)
        if idx == -1:
            idx = word.rfind(vowel)
        if idx == -1:
            return word
        end = idx + len(vowel)
        return word[:idx] + '<b class="stem-vowel">' + word[idx:end] + '</b>' + word[end:]

    return (
        highlight(infinitive, v_inf)
        + " → " + highlight(preterite, v_pret)
        + " → " + highlight(participle, v_past)
    )


def to_cloze(sentence: str, aux: str, participle: str) -> str:
    """Wrap the auxiliary verb and past participle in {{c1::...}} for Anki Cloze.

    Both use the same cloze index (c1) so Anki renders one card with two blanks.
    Only the first occurrence of each token is wrapped. Tokens must match as
    whole words (word boundaries).
    """
    def wrap_first(text, token):
        pattern = re.compile(r"\b" + re.escape(token) + r"\b")
        match = pattern.search(text)
        if not match:
            return None
        start, end = match.span()
        return text[:start] + "{{c1::" + token + "}}" + text[end:]

    result = wrap_first(sentence, aux)
    if result is None:
        raise ValueError(f"auxiliary '{aux}' not found in sentence: {sentence!r}")

    # Re-search for participle in the *new* string, skipping past the wrapped aux.
    result2 = wrap_first(result, participle)
    if result2 is None:
        raise ValueError(f"participle '{participle}' not found in sentence: {sentence!r}")

    return result2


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
    """Read notes.csv (Anki-native TSV) for a given level.

    For 'a1'/'a2': returns (vocab_rows, phrase_rows, sentence_rows).
    For 'verbs': returns (vocab_rows, phrase_rows, sentence_rows, verb_rows, cloze_rows).
                 vocab_rows, phrase_rows, and sentence_rows will be empty lists.
    """
    path = os.path.join(SRC_DIR, level, "notes.csv")
    vocab = []
    phrases = []
    sentences = []
    verbs = []
    clozes = []

    with open(path, "r", encoding="utf-8") as f:
        rows = [line.rstrip("\n") for line in f if not line.startswith("#")]

    reader = csv.reader(rows, delimiter="\t")
    for row in reader:
        if not row:
            continue
        notetype = row[0]

        if notetype == "Vocabulary":
            vocab.append({
                "german": row[2], "article": row[3], "plural": row[4],
                "japanese": row[5], "reading": row[6], "pos": row[7],
                "example_de": row[8], "example_jp": row[9],
                "grammar_note": row[10], "topic": row[11],
                "guid": row[12] if len(row) > 12 else "",
            })
        elif notetype == "Phrase":
            phrases.append({
                "german": row[2], "japanese": row[5], "reading": row[6],
                "grammar_note": row[10], "topic": row[11],
                "guid": row[12] if len(row) > 12 else "",
            })
        elif notetype == "Sentence":
            sentences.append({
                "german": row[2], "grammar_focus": row[3],
                "japanese": row[5], "grammar_note": row[10],
                "topic": row[11], "tts_text": row[8],
            })
        elif notetype == "Verb":
            verbs.append({
                "infinitive": row[2], "third_person": row[3],
                "praeteritum": row[4], "auxiliary": row[5],
                "past_participle": row[6],
                "japanese": row[7], "reading": row[8], "pos": row[9],
                "example_present_de": row[10], "example_present_jp": row[11],
                "example_perfect_de": row[12], "example_perfect_jp": row[13],
                "grammar_note": row[14], "level": row[15],
                "ablaut_class": row[16],
            })
        elif notetype == "VerbCloze":
            clozes.append({
                "infinitive": row[2],
                "text": row[17], "japanese": row[18],
                "grammar_note": row[14], "level": row[15],
            })

    if level == "verbs":
        return vocab, phrases, sentences, verbs, clozes
    return vocab, phrases, sentences


def read_praeteritum_notes(path=None):
    """Read the Präteritum drill notes.csv (Anki-native TSV)."""
    if path is None:
        path = os.path.join(SRC_DIR, "praeteritum", "notes.csv")
    rows_out = []
    with open(path, "r", encoding="utf-8") as f:
        rows = [line.rstrip("\n") for line in f if not line.startswith("#")]
    reader = csv.reader(rows, delimiter="\t")
    for row in reader:
        if not row:
            continue
        if row[0] != "Praeteritum":
            raise ValueError(f"Unexpected notetype {row[0]!r} in Präteritum notes")
        rows_out.append({
            "deck": row[1], "infinitive": row[2],
            "ich": row[3], "du": row[4], "er": row[5],
            "wir": row[6], "ihr": row[7], "sie": row[8],
            "japanese": row[9], "reading": row[10], "pattern": row[11],
            "example_de": row[12], "example_jp": row[13],
            "level": row[14], "tags": row[15],
        })
    return rows_out


def read_lid_notes(path=None):
    """Read the Leben-in-Deutschland notes.csv (Anki-native TSV)."""
    if path is None:
        path = os.path.join(SRC_DIR, "lid", "notes.csv")
    rows_out = []
    with open(path, "r", encoding="utf-8") as f:
        rows = [line.rstrip("\n") for line in f if not line.startswith("#")]
    reader = csv.reader(rows, delimiter="\t")
    for row in reader:
        if not row:
            continue
        if row[0] != "LiD":
            raise ValueError(f"Unexpected notetype {row[0]!r} in LiD notes")
        rows_out.append({
            "deck": row[1], "nummer": row[2], "frage": row[3], "bild": row[4],
            "a": row[5], "b": row[6], "c": row[7], "d": row[8],
            "antwort": row[9], "erklaerung_jp": row[10], "tags": row[11],
        })
    return rows_out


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
    # Column 13 may pin a note's Anki GUID ("#guid column:13"). Without it,
    # genanki derives the GUID from all field values.
    extra_tags = cfg.get("extra_tags", [])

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
            tags=[tag] + extra_tags,
            guid=row["guid"] or None,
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
            tags=[tag] + extra_tags,
            guid=row["guid"] or None,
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


def build_verbs_deck():
    """Build the irregular-verbs deck (6 sub-decks A1-C2 in one .apkg)."""
    cfg = read_config("verbs")
    level_dir = os.path.join(SRC_DIR, "verbs")
    audio_dir = os.path.join(level_dir, "media")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    audio_files = []
    audio_prefix = "de_verbs"
    css = read_css()

    _, _, _, verb_rows, cloze_rows = read_notes("verbs")

    # Models
    verb_model = genanki.Model(
        cfg["model_verb_id"],
        "German Irregular Verb (JP) + Audio",
        fields=[
            {"name": "Infinitive"}, {"name": "ThirdPerson"},
            {"name": "Praeteritum"}, {"name": "Auxiliary"},
            {"name": "AuxiliaryClass"}, {"name": "PastParticiple"},
            {"name": "Japanese"}, {"name": "Reading"},
            {"name": "Example_Present_DE"}, {"name": "Example_Present_JP"},
            {"name": "Example_Perfect_DE"}, {"name": "Example_Perfect_JP"},
            {"name": "GrammarNote"}, {"name": "Level"},
            {"name": "AblautClass"}, {"name": "AblautDisplay"},
            {"name": "Audio_Infinitive"}, {"name": "Audio_Preterite"},
            {"name": "Audio_Perfect"}, {"name": "Audio_ExamplePresent"},
            {"name": "Audio_ExamplePerfect"},
        ],
        templates=[
            {"name": "DE → JP",
             "qfmt": read_template("verb_front.html"),
             "afmt": read_template("verb_back.html")},
            {"name": "JP → DE",
             "qfmt": read_template("verb_reverse_front.html"),
             "afmt": read_template("verb_reverse_back.html")},
            {"name": "Partizip → Infinitiv",
             "qfmt": read_template("verb_participle_front.html"),
             "afmt": read_template("verb_participle_back.html")},
        ],
        css=css,
    )

    cloze_model = genanki.Model(
        cfg["model_cloze_id"],
        "German Verb Cloze (JP) + Audio",
        fields=[
            {"name": "Text"}, {"name": "Japanese"}, {"name": "Infinitive"},
            {"name": "Level"}, {"name": "GrammarNote"},
            {"name": "Audio_Sentence"},
        ],
        templates=[
            {"name": "Cloze",
             "qfmt": read_template("verb_cloze_front.html"),
             "afmt": read_template("verb_cloze_back.html")},
        ],
        css=css,
        model_type=genanki.Model.CLOZE,
    )

    # One sub-deck per level, deterministic IDs from base deck_id.
    levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
    level_decks = {}
    for i, lv in enumerate(levels, start=1):
        sub = genanki.Deck(cfg["deck_id"] + i, f"{cfg['name']}::{lv}")
        level_decks[lv] = sub

    print(f"\n🎧 Building verbs deck from notes.csv...")
    current_level = ""

    for row in verb_rows:
        lv = row["level"]
        if lv != current_level:
            current_level = lv
            print(f"  📖 Niveau {lv}")

        infinitive = row["infinitive"]
        prat = row["praeteritum"]
        pastp = row["past_participle"]
        aux = row["auxiliary"]
        # Perfect phrase: strip "/ist" for TTS (pick first aux if double)
        tts_aux = aux.split("/")[0].strip()
        perfect_phrase = f"{tts_aux} {pastp}"

        audio_inf = make_audio(infinitive, audio_dir, audio_prefix, audio_files)
        audio_pret = make_audio(prat, audio_dir, audio_prefix, audio_files)
        audio_perf = make_audio(perfect_phrase, audio_dir, audio_prefix, audio_files)
        audio_ex_pres = make_audio(row["example_present_de"], audio_dir, audio_prefix, audio_files) if row["example_present_de"] else ""
        audio_ex_perf = make_audio(row["example_perfect_de"], audio_dir, audio_prefix, audio_files) if row["example_perfect_de"] else ""

        tag = f"{lv}_不規則動詞"
        ablaut_html = ablaut_display(infinitive, prat, pastp, row["ablaut_class"])
        note = genanki.Note(
            model=verb_model,
            fields=[
                infinitive, row["third_person"], prat, aux,
                auxiliary_class(aux), pastp,
                row["japanese"], row["reading"],
                row["example_present_de"], row["example_present_jp"],
                row["example_perfect_de"], row["example_perfect_jp"],
                row["grammar_note"], lv, row["ablaut_class"], ablaut_html,
                audio_inf, audio_pret, audio_perf, audio_ex_pres, audio_ex_perf,
            ],
            tags=[tag],
        )
        if lv not in level_decks:
            raise ValueError(f"Unknown level {lv!r} for verb {infinitive!r}; expected one of {list(level_decks)}")
        level_decks[lv].add_note(note)

    current_level = ""
    for row in cloze_rows:
        lv = row["level"]
        if lv != current_level:
            current_level = lv
            print(f"  📖 Cloze Niveau {lv}")

        # For cloze audio, synthesise the plain-text (without {{c1::}} wrapping).
        plain = re.sub(r"\{\{c1::([^}]*)\}\}", r"\1", row["text"])
        audio_sentence = make_audio(plain, audio_dir, audio_prefix, audio_files) if plain else ""

        tag = f"{lv}_不規則動詞_Cloze"
        note = genanki.Note(
            model=cloze_model,
            fields=[
                row["text"], row["japanese"], row["infinitive"],
                lv, row["grammar_note"], audio_sentence,
            ],
            tags=[tag],
        )
        if lv not in level_decks:
            raise ValueError(f"Unknown level {lv!r} in cloze row for {row['infinitive']!r}; expected one of {list(level_decks)}")
        level_decks[lv].add_note(note)

    output_path = os.path.join(OUTPUT_DIR, cfg["output_filename"])
    package = genanki.Package(list(level_decks.values()))
    package.media_files = audio_files
    package.write_to_file(output_path)

    file_size = os.path.getsize(output_path)
    total_notes = sum(len(d.notes) for d in level_decks.values())
    print(f"\n  ✅ Verbs deck: {output_path}")
    print(f"  📝 Notes: {total_notes}  |  🎧 Audio: {len(audio_files)}  |  📦 {file_size/1024/1024:.1f} MB")


def build_praeteritum_deck():
    """Build the Präteritum conjugation-drill deck (6 sub-decks A1-C2)."""
    cfg = read_config("praeteritum")
    level_dir = os.path.join(SRC_DIR, "praeteritum")
    audio_dir = os.path.join(level_dir, "media")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    audio_files = []
    audio_prefix = "de_praet"
    css = read_css()

    model = genanki.Model(
        cfg["model_praeteritum_id"],
        "German Präteritum Drill (JP) + Audio",
        fields=[
            {"name": "Infinitive"}, {"name": "Ich"}, {"name": "Du"},
            {"name": "Er"}, {"name": "Wir"}, {"name": "Ihr"}, {"name": "Sie"},
            {"name": "Japanese"}, {"name": "Reading"}, {"name": "Pattern"},
            {"name": "Example_DE"}, {"name": "Example_JP"}, {"name": "Level"},
            {"name": "Audio"}, {"name": "ExampleAudio"},
        ],
        templates=[
            {"name": "Präteritum",
             "qfmt": read_template("praeteritum_front.html"),
             "afmt": read_template("praeteritum_back.html")},
        ],
        css=css,
    )

    levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
    level_decks = {lv: genanki.Deck(cfg["deck_id"] + i, f"{cfg['name']}::{lv}")
                   for i, lv in enumerate(levels, start=1)}

    rows = read_praeteritum_notes()
    print("\n🎧 Building Präteritum deck from notes.csv...")
    current_level = ""
    for r in rows:
        lv = r["level"]
        if lv != current_level:
            current_level = lv
            print(f"  📖 Niveau {lv}")
        if lv not in level_decks:
            raise ValueError(f"Unknown level {lv!r} for verb {r['infinitive']!r}; expected one of {list(level_decks)}")

        # Short conjugation audio: infinitive + singular forms.
        tts = f"{r['infinitive']} – ich {r['ich']}, du {r['du']}, er {r['er']}"
        audio = make_audio(tts, audio_dir, audio_prefix, audio_files)
        ex_audio = make_audio(r["example_de"], audio_dir, audio_prefix, audio_files) if r["example_de"] else ""

        note = genanki.Note(
            model=model,
            fields=[r["infinitive"], r["ich"], r["du"], r["er"],
                    r["wir"], r["ihr"], r["sie"],
                    r["japanese"], r["reading"], r["pattern"],
                    r["example_de"], r["example_jp"], lv,
                    audio, ex_audio],
            tags=[r["tags"]],
        )
        level_decks[lv].add_note(note)

    output_path = os.path.join(OUTPUT_DIR, cfg["output_filename"])
    package = genanki.Package(list(level_decks.values()))
    package.media_files = audio_files
    package.write_to_file(output_path)

    file_size = os.path.getsize(output_path)
    total_notes = sum(len(d.notes) for d in level_decks.values())
    print(f"\n  ✅ Präteritum deck: {output_path}")
    print(f"  📝 Notes: {total_notes}  |  🎧 Audio: {len(audio_files)}  |  📦 {file_size/1024/1024:.1f} MB")


def build_lid_deck():
    """Build the Leben-in-Deutschland deck (2 sub-decks, images, no audio)."""
    cfg = read_config("lid")
    media_dir = os.path.join(SRC_DIR, "lid", "media")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    css = read_css()

    mc_model = genanki.Model(
        cfg["model_mc_id"],
        "Leben in Deutschland (Multiple Choice, JP)",
        fields=[
            {"name": "Nummer"}, {"name": "Frage"}, {"name": "Bild"},
            {"name": "A"}, {"name": "B"}, {"name": "C"}, {"name": "D"},
            {"name": "Antwort"}, {"name": "ErklärungJP"},
        ],
        templates=[
            {"name": "Multiple Choice",
             "qfmt": read_template("lid_front.html"),
             "afmt": read_template("lid_back.html")},
        ],
        css=css,
    )

    rows = read_lid_notes()
    subdeck_names = sorted({r["deck"] for r in rows})
    subdecks = {name: genanki.Deck(cfg["deck_id"] + i, name)
                for i, name in enumerate(subdeck_names, start=1)}

    media_files = []
    print("\n📋 Building LiD deck from notes.csv...")
    for r in rows:
        if r["bild"]:
            m = re.search(r'src="([^"]+)"', r["bild"])
            img_path = os.path.join(media_dir, m.group(1))
            if not os.path.exists(img_path):
                raise FileNotFoundError(f"Image missing for Frage {r['nummer']}: {img_path}")
            if img_path not in media_files:
                media_files.append(img_path)
        note = genanki.Note(
            model=mc_model,
            fields=[r["nummer"], r["frage"], r["bild"],
                    r["a"], r["b"], r["c"], r["d"],
                    r["antwort"], r["erklaerung_jp"]],
            tags=[r["tags"]],
        )
        subdecks[r["deck"]].add_note(note)

    output_path = os.path.join(OUTPUT_DIR, cfg["output_filename"])
    package = genanki.Package(list(subdecks.values()))
    package.media_files = media_files
    package.write_to_file(output_path)

    total = sum(len(d.notes) for d in subdecks.values())
    print(f"\n  ✅ LiD deck: {output_path}")
    print(f"  📝 Notes: {total}  |  🖼 Images: {len(media_files)}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("a1", "a2", "b1", "b2", "verbs", "lid", "praeteritum", "all"):
        print("Usage: python src/generate.py <a1|a2|b1|b2|verbs|lid|praeteritum|all>")
        sys.exit(1)

    target = sys.argv[1]
    if target == "all":
        targets = ["a1", "a2", "b1", "b2", "verbs", "lid", "praeteritum"]
    else:
        targets = [target]

    for t in targets:
        if t == "verbs":
            build_verbs_deck()
        elif t == "lid":
            build_lid_deck()
        elif t == "praeteritum":
            build_praeteritum_deck()
        else:
            build_deck(t)
    print("\n🎉 Done!")


if __name__ == "__main__":
    main()
