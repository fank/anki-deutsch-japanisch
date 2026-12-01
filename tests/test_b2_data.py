"""Integrity checks for the checked-in src/b2/notes.csv."""
import glob
import hashlib
import json
import os
import sys

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(SRC, "b2"))
from generate import read_config, read_notes  # noqa: E402
from check_batch import validate_record  # noqa: E402
from merge_b2 import lower_level_words, norm  # noqa: E402

MEDIA_DIR = os.path.join(SRC, "b2", "media")


def notes():
    vocab, phrases, sentences = read_notes("b2")
    return vocab, phrases, sentences


def test_counts():
    vocab, phrases, sentences = notes()
    assert len(vocab) >= 1200
    assert len(phrases) >= 100
    assert sentences == []


def test_rows_pass_batch_validation():
    vocab, phrases, _ = notes()
    for i, v in enumerate(vocab):
        rec = {"id": i, "keep": True, "type": "Vocabulary",
               **{k: v[k] for k in ("german", "article", "plural", "japanese", "reading",
                                    "pos", "example_de", "example_jp", "grammar_note")}}
        assert validate_record(rec) == [], (v["german"], validate_record(rec))
    for i, p in enumerate(phrases):
        rec = {"id": i, "keep": True, "type": "Phrase",
               **{k: p[k] for k in ("german", "japanese", "reading", "grammar_note")}}
        assert validate_record(rec) == [], (p["german"], validate_record(rec))


def test_no_duplicates_and_no_lower_level_overlap():
    vocab, phrases, _ = notes()
    keys = [(v["german"].lower(), v["article"]) for v in vocab]
    assert len(keys) == len(set(keys)), "duplicate vocabulary entries"
    pk = [p["german"].lower() for p in phrases]
    assert len(pk) == len(set(pk)), "duplicate phrases"
    known = lower_level_words()
    overlap = [x["german"] for x in vocab + phrases if norm(x["german"]) in known]
    assert overlap == [], f"already taught in A1–B1: {overlap[:10]}"


def test_topics():
    vocab, phrases, _ = notes()
    assert {v["topic"] for v in vocab} == {"B2 語彙"}
    assert {p["topic"] for p in phrases} == {"B2 表現"}


def _audio_name(text):
    clean = text.replace("...", "").replace("\u2026", "").replace("/", " ").strip()
    return f"de_b2_{hashlib.md5(f'{clean}_de'.encode()).hexdigest()[:12]}.mp3"


def test_audio_cached():
    vocab, phrases, _ = notes()
    texts = [f"{v['article']} {v['german']}".strip() for v in vocab]
    texts += [v["example_de"] for v in vocab] + [p["german"] for p in phrases]
    missing = [t for t in texts if not os.path.exists(os.path.join(MEDIA_DIR, _audio_name(t)))]
    assert missing == [], f"{len(missing)} uncached audio files, e.g. {missing[:5]}"


def test_ids_unique_across_decks():
    b2 = read_config("b2")
    b2_ids = {b2["deck_id"], b2["model_vocab_id"], b2["model_phrase_id"]}
    for path in glob.glob(os.path.join(SRC, "*", "config.json")):
        if os.path.basename(os.path.dirname(path)) == "b2":
            continue
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        other = {v for k, v in cfg.items() if k.endswith("_id")}
        assert not b2_ids & other, f"B2 ids collide with {path}"
