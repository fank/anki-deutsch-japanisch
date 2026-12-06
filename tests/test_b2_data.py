"""Integrity checks for the checked-in src/b2/notes.csv."""
import csv
import hashlib
import json
import os
import re
import sys
from collections import Counter

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(SRC, "b2"))
from generate import read_notes  # noqa: E402
from check_batch import validate_record  # noqa: E402
from legacy import read_legacy  # noqa: E402
from merge_b2 import HEADER, lower_level_words, new_guid, norm  # noqa: E402

B2 = os.path.join(SRC, "b2")
MEDIA_DIR = os.path.join(B2, "media")
VOCAB_KEYS = ("topic", "german", "article", "plural", "japanese", "reading", "pos",
              "example_de", "example_jp", "grammar_note")
PHRASE_KEYS = ("topic", "german", "japanese", "reading", "grammar_note")


def notes():
    vocab, phrases, sentences = read_notes("b2")
    assert sentences == []
    return vocab, phrases


def categories():
    with open(os.path.join(B2, "categories.json"), encoding="utf-8") as f:
        return json.load(f)["categories"]


def test_header_and_columns():
    with open(os.path.join(B2, "notes.csv"), encoding="utf-8") as f:
        lines = f.read().splitlines()
    assert lines[:len(HEADER)] == list(HEADER)
    for line in lines[len(HEADER):]:
        assert len(line.split("\t")) == 14, line[:60]


def test_counts():
    vocab, phrases = notes()
    assert len(vocab) >= 1500
    assert len(phrases) >= 40


def test_rows_pass_batch_validation():
    topics = {c["topic"] for c in categories()}
    vocab, phrases = notes()
    for i, v in enumerate(vocab):
        rec = {"id": i, "keep": True, "type": "Vocabulary", "legacy_guid": "",
               **{k: v[k] for k in VOCAB_KEYS}}
        assert validate_record(rec, topics) == [], (v["german"], validate_record(rec, topics))
    for i, p in enumerate(phrases):
        rec = {"id": i, "keep": True, "type": "Phrase", "legacy_guid": "",
               **{k: p[k] for k in PHRASE_KEYS}}
        assert validate_record(rec, topics) == [], (p["german"], validate_record(rec, topics))


def test_every_category_covered():
    vocab, phrases = notes()
    per_topic = Counter(x["topic"] for x in vocab + phrases)
    for c in categories():
        assert per_topic[c["topic"]] >= 30, (c["topic"], per_topic[c["topic"]])


def test_no_duplicates():
    vocab, phrases = notes()
    keys = [(v["german"].lower(), v["article"]) for v in vocab]
    assert [k for k, n in Counter(keys).items() if n > 1] == []
    pk = [p["german"].lower() for p in phrases]
    assert [k for k, n in Counter(pk).items() if n > 1] == []


def test_lower_level_overlap_only_with_reason():
    with open(os.path.join(B2, "overlap_allowed.tsv"), encoding="utf-8") as f:
        allowed = {r["german"]: r["reason"] for r in csv.DictReader(f, delimiter="\t")}
    assert all(reason.strip() for reason in allowed.values())
    vocab, phrases = notes()
    known = lower_level_words()
    overlap = {x["german"] for x in vocab + phrases if norm(x["german"]) in known}
    assert overlap == set(allowed), overlap ^ set(allowed)


def test_examples_are_original_sentences():
    vocab, _ = notes()
    for v in vocab:
        assert v["example_de"] != v["german"], v["german"]
        assert "…" not in v["example_de"], v["german"]


def test_guids():
    vocab, phrases = notes()
    legacy = {r["guid"]: r for r in read_legacy()}
    assert len(legacy) == 1689
    rows = [("Vocabulary", v) for v in vocab] + [("Phrase", p) for p in phrases]
    guids = [r["guid"] for _, r in rows]
    assert all(guids) and len(guids) == len(set(guids))
    for typ, r in rows:
        old = legacy.get(r["guid"])
        if old:
            # A reused GUID must belong to the same note type and headword.
            assert old["notetype"] == typ and old["german"].lower() == r["german"].lower(), r["german"]
        else:
            assert r["guid"] == new_guid({"type": typ, "german": r["german"],
                                          "article": r.get("article", "")}), r["german"]


def _audio_name(text):
    clean = text.replace("...", "").replace("\u2026", "").replace("/", " ").strip()
    return f"de_b2_{hashlib.md5(f'{clean}_de'.encode()).hexdigest()[:12]}.mp3"


def test_audio_cached_and_no_orphans():
    vocab, phrases = notes()
    texts = [f"{v['article']} {v['german']}".strip() for v in vocab]
    texts += [v["example_de"] for v in vocab] + [p["german"] for p in phrases]
    needed = {_audio_name(t) for t in texts}
    present = {f for f in os.listdir(MEDIA_DIR) if re.match(r"de_b2_[0-9a-f]{12}\.mp3$", f)}
    assert needed - present == set(), f"{len(needed - present)} uncached audio files"
    assert present - needed == set(), f"{len(present - needed)} unused audio files"
