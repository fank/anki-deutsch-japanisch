#!/usr/bin/env python3
"""
Validate a B2 work batch (src/b2/work/batch_NN.jsonl) against its input.

Usage:
    python src/b2/check_batch.py src/b2/work/batch_01.jsonl [...]

Each line is one JSON object for one input id:
  {"id": 12, "keep": false, "drop_reason": "..."}
  {"id": 13, "keep": true, "type": "Vocabulary", "german": "Abkehr",
   "article": "die", "plural": "", "japanese": "…", "reading": "アップケーア",
   "pos": "名詞", "example_de": "…", "example_jp": "…", "grammar_note": "女性 (die)"}
  {"id": 14, "keep": true, "type": "Phrase", "german": "auf eigene Faust",
   "japanese": "…", "reading": "…", "grammar_note": "…"}

Exit code 0 = valid. Errors are printed one per line as "<file>:<id>: msg".
"""

import csv
import json
import os
import re
import sys

POS = {"名詞", "動詞", "形容詞", "副詞", "形容詞/副詞", "接続詞", "前置詞",
       "代名詞", "不変化詞", "間投詞"}
ARTICLES = {"der", "die", "das"}
GENDER = {"der": "男性", "die": "女性", "das": "中性"}

JP_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
KATAKANA_RE = re.compile(r"^[\u30a0-\u30ff\u31f0-\u31ff ・＝ー（）()、]+$")
SENTENCE_END_RE = re.compile(r"[.!?…\"“”»«]$")
VOCAB_FIELDS = ["german", "article", "plural", "japanese", "reading", "pos",
                "example_de", "example_jp", "grammar_note"]
PHRASE_FIELDS = ["german", "japanese", "reading", "grammar_note"]


def validate_record(rec: dict) -> list[str]:
    errs = []
    if not isinstance(rec.get("id"), int):
        return ["missing/invalid integer id"]
    keep = rec.get("keep")
    if keep is False:
        if not str(rec.get("drop_reason", "")).strip():
            errs.append("dropped entry needs drop_reason")
        return errs
    if keep is not True:
        return ["keep must be true or false"]

    typ = rec.get("type")
    if typ not in ("Vocabulary", "Phrase"):
        return [f"type must be Vocabulary or Phrase, got {typ!r}"]
    fields = VOCAB_FIELDS if typ == "Vocabulary" else PHRASE_FIELDS
    for k in fields:
        v = rec.get(k)
        if not isinstance(v, str):
            errs.append(f"field {k} must be a string")
            continue
        if "\t" in v or "\n" in v:
            errs.append(f"field {k} contains tab/newline")
        if v != v.strip():
            errs.append(f"field {k} has leading/trailing whitespace")
    if errs:
        return errs

    g = rec["german"]
    if not g:
        errs.append("german is empty")
    if not JP_RE.search(rec["japanese"]):
        errs.append("japanese has no Japanese characters")
    if not KATAKANA_RE.match(rec["reading"]):
        errs.append(f"reading must be katakana only: {rec['reading']!r}")

    if typ == "Vocabulary":
        pos, art = rec["pos"], rec["article"]
        if pos not in POS:
            errs.append(f"pos {pos!r} not in {sorted(POS)}")
        if " " in g and pos != "名詞":
            errs.append("multi-word non-noun entry should be a Phrase")
        if pos == "名詞":
            if art not in ARTICLES:
                errs.append(f"noun needs article der/die/das, got {art!r}")
            if g[:1] != g[:1].upper():
                errs.append("noun must be capitalized")
            if g.split(" ")[0] in ARTICLES:
                errs.append("german must not include the article")
            note = rec["grammar_note"]
            plural_only = note.startswith("複数形のみ")
            if plural_only and (art != "die" or rec["plural"]):
                errs.append("plural-only noun needs article 'die' and empty plural")
            if art in GENDER and not plural_only and not note.startswith(GENDER[art]):
                errs.append(f"noun grammar_note must start with {GENDER[art]} (or 複数形のみ)")
            if rec["plural"] and not rec["plural"].startswith("die "):
                errs.append("plural must be empty or 'die …'")
        else:
            if art:
                errs.append("article only allowed for nouns")
            if rec["plural"]:
                errs.append("plural only allowed for nouns")
        if not rec["example_de"]:
            errs.append("example_de is empty")
        elif not SENTENCE_END_RE.search(rec["example_de"]):
            errs.append("example_de must be a full sentence")
        if not JP_RE.search(rec["example_jp"]):
            errs.append("example_jp has no Japanese characters")
    return errs


def read_input_ids(batch_path: str) -> list[int] | None:
    inp = re.sub(r"batch_(\d+)\.jsonl$", r"input_\1.tsv", batch_path)
    if inp == batch_path or not os.path.exists(inp):
        return None
    with open(inp, encoding="utf-8") as f:
        return [int(r["id"]) for r in csv.DictReader(f, delimiter="\t")]


def check_file(path: str) -> list[str]:
    errs = []
    seen = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                errs.append(f"{path}:line {n}: invalid JSON: {e}")
                continue
            rid = rec.get("id")
            seen.append(rid)
            errs += [f"{path}:{rid}: {m}" for m in validate_record(rec)]
    expected = read_input_ids(path)
    if expected is not None:
        missing = sorted(set(expected) - set(seen))
        extra = sorted(set(seen) - set(expected))
        dup = sorted({i for i in seen if seen.count(i) > 1})
        if missing:
            errs.append(f"{path}: missing ids {missing}")
        if extra:
            errs.append(f"{path}: unexpected ids {extra}")
        if dup:
            errs.append(f"{path}: duplicate ids {dup}")
    return errs


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    errs = []
    for p in sys.argv[1:]:
        errs += check_file(p)
    for e in errs:
        print(e)
    if errs:
        print(f"❌ {len(errs)} error(s)")
        sys.exit(1)
    print("✅ valid")


if __name__ == "__main__":
    main()
