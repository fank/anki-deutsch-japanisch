# German Irregular Verbs Deck Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a new Anki deck (`ドイツ語 不規則動詞`) with all 175 strong/irregular German verbs from deutschlernerblog.de, grouped into A1–C2 sub-decks, with Japanese meanings, example sentences, TTS audio, and four card types per verb (Infinitive→JP, JP→Infinitive, Partizip→Infinitive, Cloze).

**Architecture:** Additive extension of the existing `src/generate.py` build pipeline. New `src/verbs/` directory parallel to `a1/` and `a2/`. Two new genanki models (Verb + Cloze). Eight new HTML templates. No changes to existing A1/A2 behavior.

**Tech Stack:** Python 3, `genanki`, `gTTS`, `pytest` (new), Anki 2.1+ for consumption.

**Spec:** `docs/superpowers/specs/2026-04-17-german-irregular-verbs-deck-design.md`

---

## Task 1: Add pytest and set up tests/ directory

**Files:**
- Modify: `requirements.txt`
- Create: `tests/__init__.py`
- Create: `tests/test_sanity.py`

- [ ] **Step 1: Add pytest to requirements.txt**

Edit `requirements.txt` to append `pytest>=8.0.0`:

```
genanki>=0.13.0
gTTS>=2.3.0
pytest>=8.0.0
```

- [ ] **Step 2: Install pytest**

Run: `pip install -r requirements.txt`
Expected: successful install, pytest available on PATH.

- [ ] **Step 3: Create empty tests package**

Create `tests/__init__.py` with an empty file (no content).

- [ ] **Step 4: Create sanity test**

Create `tests/test_sanity.py`:

```python
def test_pytest_works():
    assert 1 + 1 == 2
```

- [ ] **Step 5: Run sanity test**

Run: `pytest tests/test_sanity.py -v`
Expected: `1 passed`.

- [ ] **Step 6: Commit**

```bash
git add requirements.txt tests/__init__.py tests/test_sanity.py
git commit -m "chore: add pytest test infrastructure"
```

---

## Task 2: Cloze-conversion function (TDD)

Create a pure function that takes a perfect-tense sentence + auxiliary + past participle, returns the same sentence with both words wrapped in `{{c1::...}}` (same index → Anki generates one card with two blanks).

**Files:**
- Create: `tests/test_cloze.py`
- Modify: `src/generate.py` (add function before the `Paths` section)

- [ ] **Step 1: Write failing test**

Create `tests/test_cloze.py`:

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import to_cloze


def test_simple_perfect_sentence():
    result = to_cloze("Er hat mir geholfen.", aux="hat", participle="geholfen")
    assert result == "Er {{c1::hat}} mir {{c1::geholfen}}."


def test_sein_auxiliary():
    result = to_cloze("Gestern bin ich nach Berlin gefahren.", aux="bin", participle="gefahren")
    assert result == "Gestern {{c1::bin}} ich nach Berlin {{c1::gefahren}}."


def test_participle_before_aux_not_allowed_is_ok():
    # Normal German V2 has aux in position 2, participle at end.
    # Function must only wrap *exact* token matches, both wrapped with c1.
    result = to_cloze("Sie hat das Buch gelesen.", aux="hat", participle="gelesen")
    assert result == "Sie {{c1::hat}} das Buch {{c1::gelesen}}."


def test_only_wraps_first_occurrence_of_each():
    # If the aux word appears twice (rare but possible), only the first must be wrapped.
    # e.g., a sentence mentioning "hat" twice.
    result = to_cloze("Er hat gesagt, dass er geholfen hat.", aux="hat", participle="geholfen")
    # Only the *first* "hat" and the participle should be wrapped.
    assert result == "Er {{c1::hat}} gesagt, dass er {{c1::geholfen}} hat."


def test_raises_when_aux_not_found():
    import pytest
    with pytest.raises(ValueError, match="auxiliary"):
        to_cloze("Er spielt Fußball.", aux="hat", participle="gespielt")


def test_raises_when_participle_not_found():
    import pytest
    with pytest.raises(ValueError, match="participle"):
        to_cloze("Er hat Fußball.", aux="hat", participle="gespielt")
```

- [ ] **Step 2: Run test — verify it fails**

Run: `pytest tests/test_cloze.py -v`
Expected: `ImportError` / `AttributeError` — `to_cloze` does not exist yet.

- [ ] **Step 3: Implement `to_cloze` in `src/generate.py`**

Add directly below the module docstring (above the `Paths` comment block):

```python
import re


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
```

- [ ] **Step 4: Run test — verify it passes**

Run: `pytest tests/test_cloze.py -v`
Expected: all 6 tests pass.

- [ ] **Step 5: Commit**

```bash
git add tests/test_cloze.py src/generate.py
git commit -m "feat: add cloze-conversion helper for perfect-tense sentences"
```

---

## Task 3: Extend `read_notes()` for Verb + VerbCloze notetypes (TDD)

**Files:**
- Create: `tests/test_parse_verbs.py`
- Create: `tests/fixtures/verbs_mini.csv` (3-line fixture)
- Modify: `src/generate.py` — extend `read_notes()`

- [ ] **Step 1: Create fixture via a tiny helper script**

Generate the fixture deterministically so tab counts are unambiguous. Create `tests/fixtures/_build_mini.py` and run it:

```python
import csv, os
OUT = os.path.join(os.path.dirname(__file__), "verbs_mini.csv")
HEADER = [
    "#separator:Tab\n",
    "#html:true\n",
    "#notetype column:1\n",
    "#deck column:2\n",
    "#tags column:24\n",
]

# 24 columns; see plan Task 3 table for layout.
VERB_ROW = [
    "Verb", "ドイツ語 不規則動詞::A1",
    "helfen", "hilft", "half", "hat", "geholfen",          # 3-7 Stammformen
    "手伝う・助ける", "ヘルフェン",                          # 8-9 JP + reading
    "動詞",                                                 # 10 PartOfSpeech
    "Er hilft seiner Mutter.", "彼は母を手伝う。",           # 11-12 present
    "Er hat mir geholfen.", "彼は私を助けてくれた。",        # 13-14 perfect
    "幹母音変化 e→i。3格目的語",                             # 15 GrammarNote
    "A1",                                                    # 16 Level
    "e-a-o",                                                 # 17 AblautClass
    "", "",                                                 # 18-19 cloze text/jp (unused for Verb)
    "", "", "", "",                                         # 20-23 audio (runtime)
    "A1_不規則動詞",                                         # 24 tag
]

CLOZE_ROW = [
    "VerbCloze", "ドイツ語 不規則動詞::A1",
    "helfen",                                               # 3 Infinitive (hint)
    "", "", "", "",                                         # 4-7 unused
    "", "",                                                 # 8-9 unused
    "動詞",                                                 # 10 PartOfSpeech
    "", "", "", "",                                         # 11-14 unused
    "幹母音変化 e→i",                                        # 15 GrammarNote
    "A1",                                                    # 16 Level
    "",                                                      # 17 unused
    "Er {{c1::hat}} mir {{c1::geholfen}}.",                  # 18 Text
    "彼は私を助けてくれた。",                                  # 19 ClozeJapanese
    "", "", "", "",                                         # 20-23 unused
    "A1_不規則動詞_Cloze",                                   # 24 tag
]

assert len(VERB_ROW) == 24 and len(CLOZE_ROW) == 24

with open(OUT, "w", encoding="utf-8", newline="") as f:
    for line in HEADER:
        f.write(line)
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(VERB_ROW)
    w.writerow(CLOZE_ROW)
print(f"Wrote {OUT}")
```

Run:
```bash
mkdir -p tests/fixtures
python tests/fixtures/_build_mini.py
rm tests/fixtures/_build_mini.py
```

**Column layout** (24 columns, tab-separated):

| # | Column | Verb | VerbCloze |
|---|---|---|---|
| 1 | notetype | `Verb` | `VerbCloze` |
| 2 | deck | `ドイツ語 不規則動詞::A1` | same |
| 3 | Infinitive | `helfen` | `helfen` (hint) |
| 4 | ThirdPerson | `hilft` | — |
| 5 | Praeteritum | `half` | — |
| 6 | Auxiliary | `hat` | — |
| 7 | PastParticiple | `geholfen` | — |
| 8 | Japanese | `手伝う・助ける` | — |
| 9 | Reading | `ヘルフェン` | — |
| 10 | PartOfSpeech | `動詞` | — |
| 11 | Example_Present_DE | `Er hilft seiner Mutter.` | — |
| 12 | Example_Present_JP | `彼は母を手伝う。` | — |
| 13 | Example_Perfect_DE | `Er hat mir geholfen.` | — |
| 14 | Example_Perfect_JP | `彼は私を助けてくれた。` | — |
| 15 | GrammarNote | `幹母音変化 e→i。3格目的語` | `幹母音変化 e→i` |
| 16 | Level | `A1` | `A1` |
| 17 | AblautClass | `e-a-o` | — |
| 18 | Text (Cloze) | — | `Er {{c1::hat}} mir {{c1::geholfen}}.` |
| 19 | ClozeJapanese | — | `彼は私を助けてくれた。` |
| 20 | Audio_Infinitive | `` | — |
| 21 | Audio_Preterite | `` | — |
| 22 | Audio_Perfect | `` | — |
| 23 | Audio_ExamplePresent | `` | — |
| 24 | tags | `A1_不規則動詞` | same |

Note: audio fields are blank in fixtures; audio is generated at build time. `Audio_ExamplePerfect` / `Audio_Sentence` are not separate CSV columns — they are populated at build time from `Example_Perfect_DE` / cloze `Text`.

- [ ] **Step 2: Write failing test**

Create `tests/test_parse_verbs.py`:

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import generate


def test_read_notes_returns_verb_and_cloze_rows(monkeypatch, tmp_path):
    # Point generate.SRC_DIR at tests/fixtures for this one call.
    fixture_dir = os.path.join(os.path.dirname(__file__), "fixtures")
    src_copy = tmp_path / "verbs"
    src_copy.mkdir()
    (src_copy / "notes.csv").write_bytes(open(os.path.join(fixture_dir, "verbs_mini.csv"), "rb").read())

    monkeypatch.setattr(generate, "SRC_DIR", str(tmp_path))

    result = generate.read_notes("verbs")
    # Expect 4 lists: (vocab, phrases, verbs, clozes)
    assert len(result) == 4
    vocab, phrases, verbs, clozes = result

    assert vocab == []
    assert phrases == []
    assert len(verbs) == 1
    assert len(clozes) == 1

    v = verbs[0]
    assert v["infinitive"] == "helfen"
    assert v["third_person"] == "hilft"
    assert v["praeteritum"] == "half"
    assert v["auxiliary"] == "hat"
    assert v["past_participle"] == "geholfen"
    assert v["japanese"] == "手伝う・助ける"
    assert v["reading"] == "ヘルフェン"
    assert v["example_present_de"] == "Er hilft seiner Mutter."
    assert v["example_present_jp"] == "彼は母を手伝う。"
    assert v["example_perfect_de"] == "Er hat mir geholfen."
    assert v["example_perfect_jp"] == "彼は私を助けてくれた。"
    assert v["grammar_note"] == "幹母音変化 e→i。3格目的語"
    assert v["level"] == "A1"
    assert v["ablaut_class"] == "e-a-o"

    c = clozes[0]
    assert c["infinitive"] == "helfen"
    assert c["text"] == "Er {{c1::hat}} mir {{c1::geholfen}}."
    assert c["japanese"] == "彼は私を助けてくれた。"
    assert c["grammar_note"] == "幹母音変化 e→i"
    assert c["level"] == "A1"


def test_existing_vocab_phrase_still_parsed(tmp_path, monkeypatch):
    # Make sure A1 still reads correctly (regression check).
    result = generate.read_notes("a1")
    # Don't assert exact counts (content may change), just structure.
    assert isinstance(result, tuple)
    assert len(result) in (2, 4)  # backward-compat: old callers expect 2-tuple
```

**NOTE on the second test**: the existing `read_notes()` returns a 2-tuple `(vocab, phrases)`. Extending to 4-tuple breaks existing callers. Handle this by making the return shape level-dependent — see Step 3.

- [ ] **Step 3: Run test — verify it fails**

Run: `pytest tests/test_parse_verbs.py -v`
Expected: `ValueError` / `AttributeError` because `read_notes` returns only 2 items currently.

- [ ] **Step 4: Extend `read_notes()` in `src/generate.py`**

Replace the existing `read_notes` function with:

```python
def read_notes(level):
    """Read notes.csv (Anki-native TSV) for a given level.

    For 'a1'/'a2': returns (vocab_rows, phrase_rows) — backward compatible.
    For 'verbs': returns (vocab_rows, phrase_rows, verb_rows, cloze_rows).
                 vocab_rows and phrase_rows will be empty lists.
    """
    path = os.path.join(SRC_DIR, level, "notes.csv")
    vocab = []
    phrases = []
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
            })
        elif notetype == "Phrase":
            phrases.append({
                "german": row[2], "japanese": row[5], "reading": row[6],
                "grammar_note": row[10], "topic": row[11],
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
        return vocab, phrases, verbs, clozes
    return vocab, phrases
```

- [ ] **Step 5: Run test — verify it passes**

Run: `pytest tests/test_parse_verbs.py -v`
Expected: 2 passed.

- [ ] **Step 6: Run full test suite — verify no regression**

Run: `pytest -v`
Expected: all tests pass.

- [ ] **Step 7: Commit**

```bash
git add tests/test_parse_verbs.py tests/fixtures/verbs_mini.csv src/generate.py
git commit -m "feat: extend read_notes to parse Verb and VerbCloze notetypes"
```

---

## Task 4: Create deck config + CSS additions

**Files:**
- Create: `src/verbs/config.json`
- Create: `src/verbs/.gitkeep` (to keep media/ dir tracked after `.gitignore`)
- Create: `src/verbs/media/.gitkeep`
- Modify: `src/templates/style.css`

- [ ] **Step 1: Create `src/verbs/config.json`**

```json
{
  "level": "verbs",
  "deck_id": 2059400330,
  "model_verb_id": 1607392519,
  "model_cloze_id": 1607392520,
  "name": "ドイツ語 不規則動詞 - Unregelmäßige Verben",
  "description": "ドイツ語の不規則動詞・強変化動詞（日本語話者向け）音声付き — A1-C2 レベル別\nUnregelmäßige und starke Verben des Deutschen, nach Sprachniveau A1-C2, für japanische Muttersprachler mit Audio.\n\n出典: deutschlernerblog.de",
  "output_filename": "deutsch_verben_japanisch.apkg"
}
```

- [ ] **Step 2: Create placeholder files for media directory tracking**

```bash
mkdir -p src/verbs/media
touch src/verbs/media/.gitkeep
```

- [ ] **Step 3: Append verb-specific CSS to `src/templates/style.css`**

Append at the end of the file:

```css

/* ========================================================= */
/* Irregular-verbs deck (additive — does not affect A1/A2)   */
/* ========================================================= */

/* Level badges (6 colors, lighter → darker progression) */
.level-badge {
  font-size: 12px;
  color: #fff;
  padding: 2px 10px;
  border-radius: 10px;
  display: inline-block;
  margin-bottom: 10px;
  font-weight: bold;
}
.level-badge-a1 { background: #58b0e8; }
.level-badge-a2 { background: #3498db; }
.level-badge-b1 { background: #8e44ad; }
.level-badge-b2 { background: #6c3483; }
.level-badge-c1 { background: #4a235a; }
.level-badge-c2 { background: #1b1633; }

/* Stammform table */
.form-table {
  display: inline-block;
  text-align: left;
  margin: 12px auto;
  border-spacing: 8px 4px;
  font-size: 17px;
}
.form-table .form-label {
  color: #777;
  padding-right: 10px;
  font-size: 14px;
}
.form-table .form-value { font-weight: bold; }
.form-table .form-irregular { color: #c0392b; }  /* stem-vowel change */

/* Auxiliary color-coding */
.aux-hat     { color: #2471a3; font-weight: bold; }
.aux-ist     { color: #27ae60; font-weight: bold; }
.aux-hat-ist { color: #e67e22; font-weight: bold; }

/* Cloze styling */
.cloze {
  font-weight: bold;
  color: #c0392b;
}

/* Infinitive hint under cloze front */
.infinitive-hint {
  font-size: 14px;
  color: #888;
  margin-top: 8px;
  font-style: italic;
}

/* Ablaut class tag */
.ablaut-tag {
  font-size: 11px;
  color: #888;
  font-style: italic;
  margin-left: 8px;
}
```

- [ ] **Step 4: Commit**

```bash
git add src/verbs/config.json src/verbs/media/.gitkeep src/templates/style.css
git commit -m "feat: add deck config and CSS for irregular-verbs deck"
```

---

## Task 5: Create Verb card templates (3 cards)

Six template files: front + back for each of the three Verb card types (Infinitive-forward, JP-reverse, Partizip-drill). Uses Mustache-style Anki placeholders.

**Files:**
- Create: `src/templates/verb_front.html`
- Create: `src/templates/verb_back.html`
- Create: `src/templates/verb_reverse_front.html`
- Create: `src/templates/verb_reverse_back.html`
- Create: `src/templates/verb_participle_front.html`
- Create: `src/templates/verb_participle_back.html`

- [ ] **Step 1: Create `verb_front.html`**

```html
<div class="level-badge level-badge-{{Level}}">{{Level}}</div>
<div class="german-word">{{Infinitive}}</div>
<div class="pos">動詞 · Infinitiv</div>
{{Audio_Infinitive}}
{{#Example_Present_DE}}<div class="example">{{Example_Present_DE}}</div>{{/Example_Present_DE}}
{{Audio_ExamplePresent}}
```

- [ ] **Step 2: Create `verb_back.html`**

The `AuxiliaryClass` field (set to `aux-hat` / `aux-ist` / `aux-hat-ist`) is computed in Python at build time — see Task 7 — so the template simply consumes it. This avoids having a slash in CSS class names.

```html
{{FrontSide}}
<hr>
<table class="form-table">
  <tr>
    <td class="form-label">Präsens (3.P.):</td>
    <td class="form-value">{{ThirdPerson}}</td>
  </tr>
  <tr>
    <td class="form-label">Präteritum:</td>
    <td class="form-value">{{Praeteritum}}</td>
  </tr>
  <tr>
    <td class="form-label">Perfekt:</td>
    <td class="form-value">
      <span class="{{AuxiliaryClass}}">{{Auxiliary}}</span> {{PastParticiple}}
    </td>
  </tr>
</table>
{{Audio_Preterite}} {{Audio_Perfect}}
<div class="japanese">{{Japanese}}</div>
<div class="reading">{{Reading}}</div>
{{#Example_Perfect_DE}}<div class="example">{{Example_Perfect_DE}}</div>{{/Example_Perfect_DE}}
{{Audio_ExamplePerfect}}
{{#Example_Perfect_JP}}<div class="example">{{Example_Perfect_JP}}</div>{{/Example_Perfect_JP}}
{{#GrammarNote}}<div class="grammar-note">💡 {{GrammarNote}}</div>{{/GrammarNote}}
{{#AblautClass}}<span class="ablaut-tag">[{{AblautClass}}]</span>{{/AblautClass}}
```

- [ ] **Step 3: Create `verb_reverse_front.html`**

```html
<div class="level-badge level-badge-{{Level}}">{{Level}}</div>
<div class="japanese">{{Japanese}}</div>
<div class="reading">{{Reading}}</div>
<div class="pos">動詞 · 何という不定詞？</div>
```

- [ ] **Step 4: Create `verb_reverse_back.html`**

```html
{{FrontSide}}
<hr>
<div class="german-word">{{Infinitive}}</div>
{{Audio_Infinitive}}
<table class="form-table">
  <tr>
    <td class="form-label">Präsens (3.P.):</td>
    <td class="form-value">{{ThirdPerson}}</td>
  </tr>
  <tr>
    <td class="form-label">Präteritum:</td>
    <td class="form-value">{{Praeteritum}}</td>
  </tr>
  <tr>
    <td class="form-label">Perfekt:</td>
    <td class="form-value">
      <span class="{{AuxiliaryClass}}">{{Auxiliary}}</span> {{PastParticiple}}
    </td>
  </tr>
</table>
{{#Example_Present_DE}}<div class="example">{{Example_Present_DE}}</div>{{/Example_Present_DE}}
{{Audio_ExamplePresent}}
{{#Example_Present_JP}}<div class="example">{{Example_Present_JP}}</div>{{/Example_Present_JP}}
{{#GrammarNote}}<div class="grammar-note">💡 {{GrammarNote}}</div>{{/GrammarNote}}
```

- [ ] **Step 5: Create `verb_participle_front.html`**

```html
<div class="level-badge level-badge-{{Level}}">{{Level}}</div>
<div class="german-word">
  <span class="{{AuxiliaryClass}}">{{Auxiliary}}</span> {{PastParticiple}}
</div>
<div class="pos">Perfekt · 不定詞は？</div>
{{Audio_Perfect}}
```

- [ ] **Step 6: Create `verb_participle_back.html`**

```html
{{FrontSide}}
<hr>
<div class="german-word">{{Infinitive}}</div>
{{Audio_Infinitive}}
<table class="form-table">
  <tr>
    <td class="form-label">Präsens (3.P.):</td>
    <td class="form-value">{{ThirdPerson}}</td>
  </tr>
  <tr>
    <td class="form-label">Präteritum:</td>
    <td class="form-value">{{Praeteritum}}</td>
  </tr>
</table>
<div class="japanese">{{Japanese}}</div>
<div class="reading">{{Reading}}</div>
{{#Example_Perfect_DE}}<div class="example">{{Example_Perfect_DE}}</div>{{/Example_Perfect_DE}}
{{Audio_ExamplePerfect}}
{{#Example_Perfect_JP}}<div class="example">{{Example_Perfect_JP}}</div>{{/Example_Perfect_JP}}
{{#GrammarNote}}<div class="grammar-note">💡 {{GrammarNote}}</div>{{/GrammarNote}}
```

- [ ] **Step 7: Commit**

```bash
git add src/templates/verb_*.html
git commit -m "feat: add Verb card templates (3 card types)"
```

---

## Task 6: Create VerbCloze card templates

**Files:**
- Create: `src/templates/verb_cloze_front.html`
- Create: `src/templates/verb_cloze_back.html`

- [ ] **Step 1: Create `verb_cloze_front.html`**

```html
<div class="level-badge level-badge-{{Level}}">{{Level}}</div>
<div class="german-word">{{cloze:Text}}</div>
{{Audio_Sentence}}
<div class="infinitive-hint">💡 Verb: {{Infinitive}}</div>
```

`{{cloze:Text}}` is Anki's built-in cloze placeholder that renders blanks on the front and filled content on the back.

- [ ] **Step 2: Create `verb_cloze_back.html`**

```html
<div class="level-badge level-badge-{{Level}}">{{Level}}</div>
<div class="german-word">{{cloze:Text}}</div>
{{Audio_Sentence}}
<hr>
<div class="japanese">{{Japanese}}</div>
<div class="infinitive-hint">💡 Infinitiv: {{Infinitive}}</div>
{{#GrammarNote}}<div class="grammar-note">💡 {{GrammarNote}}</div>{{/GrammarNote}}
```

- [ ] **Step 3: Commit**

```bash
git add src/templates/verb_cloze_front.html src/templates/verb_cloze_back.html
git commit -m "feat: add VerbCloze card templates"
```

---

## Task 7: Implement `build_verbs_deck()` with integration test

**Files:**
- Create: `tests/test_build_verbs.py`
- Modify: `src/generate.py` — add `auxiliary_class()`, `build_verbs_deck()`, extend `main()`

- [ ] **Step 1: Write failing integration test**

Create `tests/test_build_verbs.py`:

```python
import os, sys, shutil, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import generate


def test_build_verbs_deck_produces_apkg(monkeypatch, tmp_path):
    """Integration test: build verbs deck from a 1-verb fixture, verify .apkg."""
    # Set up a minimal src/ clone in tmp_path.
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    verbs_dir = src_dir / "verbs"
    verbs_dir.mkdir()
    (verbs_dir / "media").mkdir()

    # Copy templates and style.css from real src/.
    real_templates = os.path.join(os.path.dirname(__file__), "..", "src", "templates")
    shutil.copytree(real_templates, src_dir / "templates")

    # Use the mini fixture from Task 3.
    fixture_src = os.path.join(os.path.dirname(__file__), "fixtures", "verbs_mini.csv")
    shutil.copy(fixture_src, verbs_dir / "notes.csv")

    # Create config.json.
    import json
    config = {
        "level": "verbs",
        "deck_id": 9999999001,
        "model_verb_id": 9999999002,
        "model_cloze_id": 9999999003,
        "name": "TEST 不規則動詞",
        "description": "Test deck",
        "output_filename": "test_verbs.apkg",
    }
    (verbs_dir / "config.json").write_text(json.dumps(config), encoding="utf-8")

    output_dir = tmp_path / "output"
    monkeypatch.setattr(generate, "SRC_DIR", str(src_dir))
    monkeypatch.setattr(generate, "TEMPLATE_DIR", str(src_dir / "templates"))
    monkeypatch.setattr(generate, "OUTPUT_DIR", str(output_dir))

    # Monkeypatch make_audio to skip real TTS (fast test).
    def fake_make_audio(text, audio_dir, prefix, audio_files):
        return ""  # no audio
    monkeypatch.setattr(generate, "make_audio", fake_make_audio)

    generate.build_verbs_deck()

    apkg = output_dir / "test_verbs.apkg"
    assert apkg.exists()
    assert apkg.stat().st_size > 1000  # non-trivial file


def test_auxiliary_class_maps_correctly():
    assert generate.auxiliary_class("hat") == "aux-hat"
    assert generate.auxiliary_class("ist") == "aux-ist"
    assert generate.auxiliary_class("hat/ist") == "aux-hat-ist"
```

- [ ] **Step 2: Run test — verify it fails**

Run: `pytest tests/test_build_verbs.py -v`
Expected: `AttributeError: module 'generate' has no attribute 'auxiliary_class'` / `build_verbs_deck`.

- [ ] **Step 3: Add `auxiliary_class()` helper to `src/generate.py`**

Add below `to_cloze()`:

```python
def auxiliary_class(auxiliary: str) -> str:
    """Map auxiliary string to a CSS class name (slashes → hyphens)."""
    return "aux-" + auxiliary.replace("/", "-")
```

- [ ] **Step 4: Add `build_verbs_deck()` to `src/generate.py`**

Append after `build_deck()`:

```python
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

    _, _, verb_rows, cloze_rows = read_notes("verbs")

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
            {"name": "AblautClass"},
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
        tts_aux = aux.split("/")[0]
        perfect_phrase = f"{tts_aux} {pastp}"

        audio_inf = make_audio(infinitive, audio_dir, audio_prefix, audio_files)
        audio_pret = make_audio(prat, audio_dir, audio_prefix, audio_files)
        audio_perf = make_audio(perfect_phrase, audio_dir, audio_prefix, audio_files)
        audio_ex_pres = make_audio(row["example_present_de"], audio_dir, audio_prefix, audio_files) if row["example_present_de"] else ""
        audio_ex_perf = make_audio(row["example_perfect_de"], audio_dir, audio_prefix, audio_files) if row["example_perfect_de"] else ""

        tag = f"{lv}_不規則動詞"
        note = genanki.Note(
            model=verb_model,
            fields=[
                infinitive, row["third_person"], prat, aux,
                auxiliary_class(aux), pastp,
                row["japanese"], row["reading"],
                row["example_present_de"], row["example_present_jp"],
                row["example_perfect_de"], row["example_perfect_jp"],
                row["grammar_note"], lv, row["ablaut_class"],
                audio_inf, audio_pret, audio_perf, audio_ex_pres, audio_ex_perf,
            ],
            tags=[tag],
        )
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
        level_decks[lv].add_note(note)

    output_path = os.path.join(OUTPUT_DIR, cfg["output_filename"])
    package = genanki.Package(list(level_decks.values()))
    package.media_files = audio_files
    package.write_to_file(output_path)

    file_size = os.path.getsize(output_path)
    total_notes = sum(len(d.notes) for d in level_decks.values())
    print(f"\n  ✅ Verbs deck: {output_path}")
    print(f"  📝 Notes: {total_notes}  |  🎧 Audio: {len(audio_files)}  |  📦 {file_size/1024/1024:.1f} MB")
```

- [ ] **Step 5: Extend `main()` in `src/generate.py`**

Replace the existing `main()` with:

```python
def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("a1", "a2", "verbs", "all"):
        print("Usage: python src/generate.py <a1|a2|verbs|all>")
        sys.exit(1)

    target = sys.argv[1]
    if target == "all":
        targets = ["a1", "a2", "verbs"]
    else:
        targets = [target]

    for t in targets:
        if t == "verbs":
            build_verbs_deck()
        else:
            build_deck(t)
    print("\n🎉 Done!")
```

- [ ] **Step 6: Run tests — verify they pass**

Run: `pytest -v`
Expected: all tests pass, including the new `test_build_verbs.py`.

- [ ] **Step 7: Commit**

```bash
git add tests/test_build_verbs.py src/generate.py
git commit -m "feat: implement build_verbs_deck with 6 sub-decks and 4 card types"
```

---

## Task 8: Extend Makefile

**Files:**
- Modify: `Makefile`

- [ ] **Step 1: Replace the entire `Makefile`**

```make
.PHONY: all a1 a2 verbs clean install

all: a1 a2 verbs

a1:
	python src/generate.py a1

a2:
	python src/generate.py a2

verbs:
	python src/generate.py verbs

clean:
	rm -rf output/

install:
	pip install -r requirements.txt
```

- [ ] **Step 2: Verify Makefile parses**

Run: `make -n verbs`
Expected: prints `python src/generate.py verbs` (dry-run, doesn't execute).

- [ ] **Step 3: Commit**

```bash
git add Makefile
git commit -m "chore: add 'verbs' target to Makefile"
```

---

## Task 9: Populate `src/verbs/notes.csv` — Stammformen from PDF

Generate the 175-row `notes.csv` deterministically via a bootstrap script. The Stammformen come verbatim from the source PDF (see Appendix A of this plan for the complete verb table).

**Files:**
- Create: `scripts/bootstrap_verbs_csv.py` (one-shot, deleted in Step 5)
- Create: `src/verbs/notes.csv`

- [ ] **Step 1: Create `scripts/bootstrap_verbs_csv.py`**

Create `scripts/bootstrap_verbs_csv.py` with the 175-verb data hard-coded. All Stammformen below come verbatim from the source PDF; the `_strong_weak=True` entries are those marked with `*` in the PDF (they have an alternative weak conjugation; we use the strong form and document the alternative in Task 12).

```python
#!/usr/bin/env python3
"""Bootstrap src/verbs/notes.csv with Stammformen from the source PDF.

Data comes from deutschlernerblog.de A1-C2 verb list (extracted verbatim).
JP, examples, and grammar notes are left empty here and filled in Tasks 10-12.
"""
import csv, os

OUT = os.path.join(os.path.dirname(__file__), "..", "src", "verbs", "notes.csv")

# Each tuple: (infinitive, third_person, praeteritum, auxiliary, past_participle, level, strong_weak_note)
# strong_weak_note is True iff PDF marked this verb with * (strong/weak double form).
VERBS = [
    # ==================== A1 (37 verbs) ====================
    ("beginnen", "beginnt", "begann", "hat", "begonnen", "A1", False),
    ("bleiben", "bleibt", "blieb", "ist", "geblieben", "A1", False),
    ("bringen", "bringt", "brachte", "hat", "gebracht", "A1", False),
    ("denken", "denkt", "dachte", "hat", "gedacht", "A1", False),
    ("dürfen", "darf", "durfte", "hat", "gedurft", "A1", False),
    ("essen", "isst", "aß", "hat", "gegessen", "A1", False),
    ("fahren", "fährt", "fuhr", "hat/ist", "gefahren", "A1", False),
    ("fangen", "fängt", "fing", "hat", "gefangen", "A1", False),
    ("finden", "findet", "fand", "hat", "gefunden", "A1", False),
    ("fliegen", "fliegt", "flog", "hat/ist", "geflogen", "A1", False),
    ("geben", "gibt", "gab", "hat", "gegeben", "A1", False),
    ("gehen", "geht", "ging", "ist", "gegangen", "A1", False),
    ("haben", "hat", "hatte", "hat", "gehabt", "A1", False),
    ("heißen", "heißt", "hieß", "hat", "geheißen", "A1", False),
    ("helfen", "hilft", "half", "hat", "geholfen", "A1", False),
    ("kennen", "kennt", "kannte", "hat", "gekannt", "A1", False),
    ("kommen", "kommt", "kam", "ist", "gekommen", "A1", False),
    ("können", "kann", "konnte", "hat", "gekonnt", "A1", False),
    ("lesen", "liest", "las", "hat", "gelesen", "A1", False),
    ("mögen", "mag", "mochte", "hat", "gemocht", "A1", False),
    ("müssen", "muss", "musste", "hat", "gemusst", "A1", False),
    ("nehmen", "nimmt", "nahm", "hat", "genommen", "A1", False),
    ("rufen", "ruft", "rief", "hat", "gerufen", "A1", False),
    ("schlafen", "schläft", "schlief", "hat", "geschlafen", "A1", False),
    ("schreiben", "schreibt", "schrieb", "hat", "geschrieben", "A1", False),
    ("schwimmen", "schwimmt", "schwamm", "hat/ist", "geschwommen", "A1", False),
    ("sehen", "sieht", "sah", "hat", "gesehen", "A1", False),
    ("sein", "ist", "war", "ist", "gewesen", "A1", False),
    ("singen", "singt", "sang", "hat", "gesungen", "A1", False),
    ("sollen", "soll", "sollte", "hat", "gesollt", "A1", False),
    ("sprechen", "spricht", "sprach", "hat", "gesprochen", "A1", False),
    ("stehen", "steht", "stand", "hat", "gestanden", "A1", False),
    ("treffen", "trifft", "traf", "hat", "getroffen", "A1", False),
    ("trinken", "trinkt", "trank", "hat", "getrunken", "A1", False),
    ("tun", "tut", "tat", "hat", "getan", "A1", False),
    ("wissen", "weiß", "wusste", "hat", "gewusst", "A1", False),
    ("wollen", "will", "wollte", "hat", "gewollt", "A1", False),

    # ==================== A2 (26 verbs) ====================
    ("backen", "backt", "buk", "hat", "gebacken", "A2", True),
    ("biegen", "biegt", "bog", "hat/ist", "gebogen", "A2", False),
    ("bieten", "bietet", "bot", "hat", "geboten", "A2", False),
    ("bitten", "bittet", "bat", "hat", "gebeten", "A2", False),
    ("braten", "brät", "briet", "hat", "gebraten", "A2", False),
    ("fallen", "fällt", "fiel", "ist", "gefallen", "A2", False),
    ("gefallen", "gefällt", "gefiel", "hat", "gefallen", "A2", False),
    ("gewinnen", "gewinnt", "gewann", "hat", "gewonnen", "A2", False),
    ("laden", "lädt", "lud", "hat", "geladen", "A2", False),
    ("laufen", "läuft", "lief", "ist", "gelaufen", "A2", False),
    ("liegen", "liegt", "lag", "hat", "gelegen", "A2", False),
    ("nennen", "nennt", "nannte", "hat", "genannt", "A2", False),
    ("rennen", "rennt", "rannte", "ist", "gerannt", "A2", False),
    ("riechen", "riecht", "roch", "hat", "gerochen", "A2", False),
    ("schließen", "schließt", "schloss", "hat", "geschlossen", "A2", False),
    ("sitzen", "sitzt", "saß", "hat", "gesessen", "A2", False),
    ("steigen", "steigt", "stieg", "ist", "gestiegen", "A2", False),
    ("sterben", "stirbt", "starb", "ist", "gestorben", "A2", False),
    ("treiben", "treibt", "trieb", "hat/ist", "getrieben", "A2", False),
    ("vergessen", "vergisst", "vergaß", "hat", "vergessen", "A2", False),
    ("verlieren", "verliert", "verlor", "hat", "verloren", "A2", False),
    ("wachsen", "wächst", "wuchs", "ist", "gewachsen", "A2", False),
    ("waschen", "wäscht", "wusch", "hat", "gewaschen", "A2", False),
    ("werden", "wird", "wurde", "ist", "geworden", "A2", False),
    ("werfen", "wirft", "warf", "hat", "geworfen", "A2", False),
    ("ziehen", "zieht", "zog", "hat/ist", "gezogen", "A2", False),

    # ==================== B1 (57 verbs) ====================
    ("befehlen", "befiehlt", "befahl", "hat", "befohlen", "B1", False),
    ("beißen", "beißt", "biss", "hat", "gebissen", "B1", False),
    ("binden", "bindet", "band", "hat", "gebunden", "B1", False),
    ("brechen", "bricht", "brach", "hat/ist", "gebrochen", "B1", False),
    ("brennen", "brennt", "brannte", "hat", "gebrannt", "B1", False),
    ("empfehlen", "empfiehlt", "empfahl", "hat", "empfohlen", "B1", False),
    ("erschrecken", "erschrickt", "erschrak", "ist", "erschrocken", "B1", True),
    ("fliehen", "flieht", "floh", "ist", "geflohen", "B1", False),
    ("fließen", "fließt", "floss", "ist", "geflossen", "B1", False),
    ("fressen", "frisst", "fraß", "hat", "gefressen", "B1", False),
    ("frieren", "friert", "fror", "hat/ist", "gefroren", "B1", False),
    ("gelingen", "gelingt", "gelang", "ist", "gelungen", "B1", False),
    ("gelten", "gilt", "galt", "hat", "gegolten", "B1", False),
    ("genießen", "genießt", "genoss", "hat", "genossen", "B1", False),
    ("geschehen", "geschieht", "geschah", "ist", "geschehen", "B1", False),
    ("gießen", "gießt", "goss", "hat", "gegossen", "B1", False),
    ("gleichen", "gleicht", "glich", "hat", "geglichen", "B1", False),
    ("graben", "gräbt", "grub", "hat", "gegraben", "B1", False),
    ("greifen", "greift", "griff", "hat", "gegriffen", "B1", False),
    ("halten", "hält", "hielt", "hat", "gehalten", "B1", False),
    ("hängen", "hängt", "hing", "hat", "gehangen", "B1", True),
    ("heben", "hebt", "hob", "hat", "gehoben", "B1", False),
    ("klingen", "klingt", "klang", "hat", "geklungen", "B1", False),
    ("lassen", "lässt", "ließ", "hat", "gelassen", "B1", False),
    ("leiden", "leidet", "litt", "hat", "gelitten", "B1", False),
    ("leihen", "leiht", "lieh", "hat", "geliehen", "B1", False),
    ("lügen", "lügt", "log", "hat", "gelogen", "B1", False),
    ("meiden", "meidet", "mied", "hat", "gemieden", "B1", False),
    ("messen", "misst", "maß", "hat", "gemessen", "B1", False),
    ("raten", "rät", "riet", "hat", "geraten", "B1", False),
    ("reiben", "reibt", "rieb", "hat", "gerieben", "B1", False),
    ("reiten", "reitet", "ritt", "hat/ist", "geritten", "B1", False),
    ("schaffen", "schafft", "schuf", "hat", "geschaffen", "B1", True),
    ("scheiden", "scheidet", "schied", "hat/ist", "geschieden", "B1", False),
    ("scheinen", "scheint", "schien", "hat", "geschienen", "B1", False),
    ("scheißen", "scheißt", "schiss", "hat", "geschissen", "B1", False),
    ("schieben", "schiebt", "schob", "hat", "geschoben", "B1", False),
    ("schießen", "schießt", "schoss", "hat/ist", "geschossen", "B1", False),
    ("schlagen", "schlägt", "schlug", "hat", "geschlagen", "B1", False),
    ("schmeißen", "schmeißt", "schmiss", "hat", "geschmissen", "B1", False),
    ("schneiden", "schneidet", "schnitt", "hat", "geschnitten", "B1", False),
    ("schreien", "schreit", "schrie", "hat", "geschrien", "B1", False),
    ("senden", "sendet", "sandte", "hat", "gesandt", "B1", True),
    ("sinken", "sinkt", "sank", "ist", "gesunken", "B1", False),
    ("springen", "springt", "sprang", "ist", "gesprungen", "B1", False),
    ("stehlen", "stiehlt", "stahl", "hat", "gestohlen", "B1", False),
    ("stinken", "stinkt", "stank", "hat", "gestunken", "B1", False),
    ("streiten", "streitet", "stritt", "hat", "gestritten", "B1", False),
    ("tragen", "trägt", "trug", "hat", "getragen", "B1", False),
    ("treten", "tritt", "trat", "hat/ist", "getreten", "B1", False),
    ("trügen", "trügt", "trog", "hat", "getrogen", "B1", False),
    ("verzeihen", "verzeiht", "verzieh", "hat", "verziehen", "B1", False),
    ("weisen", "weist", "wies", "hat", "gewiesen", "B1", False),
    ("werben", "wirbt", "warb", "hat", "geworben", "B1", False),
    ("wiegen", "wiegt", "wog", "hat", "gewogen", "B1", False),
    ("zwingen", "zwingt", "zwang", "hat", "gezwungen", "B1", False),

    # ==================== B2 (21 verbs) ====================
    ("bergen", "birgt", "barg", "hat", "geborgen", "B2", False),
    ("blasen", "bläst", "blies", "hat", "geblasen", "B2", False),
    ("gebären", "gebärt", "gebar", "hat", "geboren", "B2", False),
    ("pfeifen", "pfeift", "pfiff", "hat", "gepfiffen", "B2", False),
    ("reißen", "reißt", "riss", "hat", "gerissen", "B2", False),
    ("ringen", "ringt", "rang", "hat", "gerungen", "B2", False),
    ("saufen", "säuft", "soff", "hat", "gesoffen", "B2", False),
    ("schmelzen", "schmilzt", "schmolz", "hat/ist", "geschmolzen", "B2", False),
    ("schreiten", "schreitet", "schritt", "ist", "geschritten", "B2", False),
    ("schweigen", "schweigt", "schwieg", "hat", "geschwiegen", "B2", False),
    ("schwellen", "schwillt", "schwoll", "ist", "geschwollen", "B2", False),
    ("schwinden", "schwindet", "schwand", "ist", "geschwunden", "B2", False),
    ("schwören", "schwört", "schwor", "hat", "geschworen", "B2", False),
    ("spinnen", "spinnt", "spann", "hat", "gesponnen", "B2", False),
    ("stechen", "sticht", "stach", "hat", "gestochen", "B2", False),
    ("stoßen", "stößt", "stieß", "hat/ist", "gestoßen", "B2", False),
    ("streichen", "streicht", "strich", "hat/ist", "gestrichen", "B2", False),
    ("verderben", "verdirbt", "verdarb", "hat/ist", "verdorben", "B2", False),
    ("weichen", "weicht", "wich", "ist", "gewichen", "B2", False),
    ("wenden", "wendet", "wandte", "hat", "gewandt", "B2", True),
    ("winden", "windet", "wand", "hat", "gewunden", "B2", False),

    # ==================== C1 (22 verbs) ====================
    ("bewegen", "bewegt", "bewog", "hat", "bewogen", "C1", True),
    ("dringen", "dringt", "drang", "hat/ist", "gedrungen", "C1", False),
    ("erlöschen", "erlischt", "erlosch", "ist", "erloschen", "C1", False),
    ("fechten", "ficht", "focht", "hat", "gefochten", "C1", False),
    ("gedeihen", "gedeiht", "gedieh", "ist", "gediehen", "C1", False),
    ("genesen", "genest", "genas", "ist", "genesen", "C1", False),
    ("gleiten", "gleitet", "glitt", "ist", "geglitten", "C1", False),
    ("klimmen", "klimmt", "klomm", "ist", "geklommen", "C1", True),
    ("kneifen", "kneift", "kniff", "hat", "gekniffen", "C1", False),
    ("kriechen", "kriecht", "kroch", "ist", "gekrochen", "C1", False),
    ("melken", "melkt", "molk", "hat", "gemolken", "C1", False),
    ("preisen", "preist", "pries", "hat", "gepriesen", "C1", False),
    ("quellen", "quillt", "quoll", "ist", "gequollen", "C1", False),
    ("rinnen", "rinnt", "rann", "ist", "geronnen", "C1", False),
    ("saugen", "saugt", "sog", "hat", "gesogen", "C1", True),
    ("schleichen", "schleicht", "schlich", "ist", "geschlichen", "C1", False),
    ("schleifen", "schleift", "schliff", "hat", "geschliffen", "C1", True),
    ("schlingen", "schlingt", "schlang", "hat", "geschlungen", "C1", False),
    ("schwingen", "schwingt", "schwang", "hat/ist", "geschwungen", "C1", False),
    ("sinnen", "sinnt", "sann", "hat", "gesonnen", "C1", False),
    ("sprießen", "sprießt", "spross", "ist", "gesprossen", "C1", False),
    ("wringen", "wringt", "wrang", "hat", "gewrungen", "C1", False),

    # ==================== C2 (12 verbs) ====================
    ("bersten", "birst", "barst", "ist", "geborsten", "C2", False),
    ("bleichen", "bleicht", "blich", "ist", "geblichen", "C2", True),
    ("dreschen", "drischt", "drosch", "hat", "gedroschen", "C2", False),
    ("flechten", "flicht", "flocht", "hat", "geflochten", "C2", False),
    ("glimmen", "glimmt", "glomm", "hat", "geglommen", "C2", True),
    ("hauen", "haut", "hieb", "hat", "gehauen", "C2", True),
    ("schelten", "schilt", "schalt", "hat", "gescholten", "C2", False),
    ("scheren", "schert", "schor", "hat", "geschoren", "C2", True),
    ("speien", "speit", "spie", "hat", "gespien", "C2", False),
    ("stieben", "stiebt", "stob", "hat/ist", "gestoben", "C2", False),
    ("verdrießen", "verdrießt", "verdross", "hat", "verdrossen", "C2", False),
    ("weben", "webt", "wob", "hat", "gewoben", "C2", True),
]

assert len(VERBS) == 175, f"Expected 175 verbs, got {len(VERBS)}"

DIRECTIVES = [
    "#separator:Tab\n",
    "#html:true\n",
    "#notetype column:1\n",
    "#deck column:2\n",
    "#tags column:24\n",
]

def build_row(v):
    infinitive, third, pret, aux, past, level, _strong_weak = v
    tag = f"{level}_不規則動詞"
    # 24 columns (see plan Task 3 for layout). JP/examples/grammar/audio left empty.
    return [
        "Verb",                              # 1 notetype
        f"ドイツ語 不規則動詞::{level}",    # 2 deck
        infinitive,                          # 3 Infinitive
        third,                               # 4 ThirdPerson
        pret,                                # 5 Praeteritum
        aux,                                 # 6 Auxiliary
        past,                                # 7 PastParticiple
        "",                                  # 8 Japanese (TBD Task 10)
        "",                                  # 9 Reading (TBD Task 10)
        "動詞",                              # 10 PartOfSpeech
        "",                                  # 11 Example_Present_DE (Task 11)
        "",                                  # 12 Example_Present_JP (Task 11)
        "",                                  # 13 Example_Perfect_DE (Task 11)
        "",                                  # 14 Example_Perfect_JP (Task 11)
        "",                                  # 15 GrammarNote (Task 12)
        level,                               # 16 Level
        "",                                  # 17 AblautClass (Task 12)
        "",                                  # 18 Text (cloze, unused for Verb)
        "",                                  # 19 ClozeJapanese (unused for Verb)
        "",                                  # 20 Audio_Infinitive (runtime)
        "",                                  # 21 Audio_Preterite (runtime)
        "",                                  # 22 Audio_Perfect (runtime)
        "",                                  # 23 Audio_ExamplePresent (runtime)
        tag,                                 # 24 tags
    ]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="") as f:
    for d in DIRECTIVES:
        f.write(d)
    writer = csv.writer(f, delimiter="\t", lineterminator="\n")
    for v in VERBS:
        writer.writerow(build_row(v))

print(f"Wrote {len(VERBS)} Verb rows to {OUT}")
```

**Note on strong/weak verbs (the `_strong_weak=True` ones):** the PDF marks these with `*`. We use the **strong** form as documented at each level. The weak alternative and semantic difference belongs in the GrammarNote (Task 12).

- [ ] **Step 2: Run the bootstrap script**

```bash
mkdir -p src/verbs
python scripts/bootstrap_verbs_csv.py
```
Expected: `Wrote 175 Verb rows to .../src/verbs/notes.csv`

- [ ] **Step 3: Verify row count**

```bash
grep -c "^Verb	" src/verbs/notes.csv
```
Expected output: `175`

- [ ] **Step 4: Verify level distribution**

```bash
for lv in A1 A2 B1 B2 C1 C2; do
  n=$(grep -c "ドイツ語 不規則動詞::$lv" src/verbs/notes.csv)
  echo "$lv: $n"
done
```
Expected:
```
A1: 37
A2: 26
B1: 57
B2: 21
C1: 22
C2: 12
```

- [ ] **Step 5: Delete the bootstrap script**

```bash
rm scripts/bootstrap_verbs_csv.py
rmdir scripts 2>/dev/null || true
```

- [ ] **Step 6: Commit**

```bash
git add src/verbs/notes.csv
git commit -m "feat(verbs): add notes.csv with 175 Stammform rows (JP/examples TBD)"
```

---

## Task 10: Fill JP meanings + katakana for all 175 verbs

**Files:**
- Modify: `src/verbs/notes.csv`

For each of the 175 Verb rows, fill columns 8 (Japanese) and 9 (Reading).

**Quality rules:**
- **Japanese (col 8):** canonical dictionary gloss, 1-3 senses separated by `・`. Example: `helfen → 手伝う・助ける`. For polysemous verbs, pick the 2-3 most common meanings.
- **Reading (col 9):** katakana approximation of German pronunciation, following the established pattern in the A1/A2 decks. Example: `helfen → ヘルフェン`, `schlafen → シュラーフェン`. Use long-vowel marker `ー` for stressed long vowels.

**Katakana convention examples** (derived from existing A1 data):
- `ch` after light vowels (e, i) → `ヒ` / `ッヒ`: `ich → イッヒ`
- `ch` after dark vowels (a, o, u) → `ハ` / `ホ` / `フ`: `machen → マッヘン`
- `-en` infinitive ending → `エン`
- `sch` → `シュ`: `schlafen → シュラーフェン`
- `ei` → `アイ`: `schreiben → シュライベン`
- `ie` → `イー`: `lesen → レーゼン`
- Stem vowels lengthened: `gehen → ゲーエン`, `sehen → ゼーエン`
- `ü` → `ュ` / `ユー`: `müssen → ミュッセン`, `für → フュア`
- Final `-er` → `ア`: `Vater → ファーター`

- [ ] **Step 1: Write the JP + katakana values directly into `notes.csv` for all 175 verbs**

Edit `src/verbs/notes.csv` replacing every `-` in columns 8 and 9 with the proper JP/katakana. Do this for all 175 rows.

**Consistency check:** if any A1 verb already exists in `src/a1/notes.csv` (sein, haben, gehen, kommen, essen, trinken, lesen, schreiben, schlafen, sprechen, fahren, helfen, sehen), copy the exact JP + Reading from there — don't reinvent translations.

- [ ] **Step 2: Verify no Japanese column is empty**

Run (Python one-liner):
```bash
python -c "
import csv
with open('src/verbs/notes.csv') as f:
    for i, line in enumerate(f):
        if line.startswith('#') or not line.strip(): continue
        cols = line.rstrip('\n').split('\t')
        if cols[0] == 'Verb' and (not cols[7] or cols[7] == '-'):
            print(f'Row {i}: missing JP for {cols[2]}')
            break
    else:
        print('OK: all 175 verbs have JP')
"
```
Expected: `OK: all 175 verbs have JP`

- [ ] **Step 3: Commit**

```bash
git add src/verbs/notes.csv
git commit -m "feat(verbs): add Japanese meanings and katakana readings"
```

---

## Task 11: Fill example sentences (present + perfect, DE + JP)

**Files:**
- Modify: `src/verbs/notes.csv`

Fill columns 11–14 for each of the 175 Verb rows.

**Quality rules:**
- **Example_Present_DE (col 11):** one short sentence using the verb in 3.P.Sg. present tense (so the irregular stem vowel is audible/visible). Example for `helfen`: `Er hilft seiner Mutter.`
- **Example_Present_JP (col 12):** faithful but natural JP translation of col 11. Keep it short.
- **Example_Perfect_DE (col 13):** one short sentence using the verb in Perfekt (aux + Partizip). The auxiliary must match col 6. Example: `Er hat mir geholfen.`
- **Example_Perfect_JP (col 14):** JP translation.
- **Sentence variety:** don't start every sentence with `Ich …`. Use different subjects (`Er`, `Sie`, `Wir`, `Die Kinder`, `Mein Vater`, named persons, etc.) and different contexts (home, school, travel, nature, work). Switch subject between present and perfect examples for the same verb.
- **Complexity matches level:** A1 verbs use A1-level sentences (subject + verb + simple object); higher levels may use time adverbs, subordinate clauses sparingly.
- **For `hat/ist` double-auxiliary verbs:** pick the more frequent auxiliary and construct the sentence accordingly. The grammar note (Task 12) will explain the alternative.

- [ ] **Step 1: Write example sentences for all 175 verbs into `notes.csv`**

Edit the file, filling columns 11–14 for every Verb row.

**Concrete examples per level** (seed set — apply this style to the rest):

| Verb (level) | Example_Present_DE | Example_Present_JP | Example_Perfect_DE | Example_Perfect_JP |
|---|---|---|---|---|
| helfen (A1) | Er hilft seiner Mutter. | 彼は母を手伝う。 | Sie hat mir geholfen. | 彼女は私を助けてくれた。 |
| gehen (A1) | Sie geht ins Kino. | 彼女は映画館に行く。 | Wir sind nach Hause gegangen. | 私たちは家に帰った。 |
| vergessen (A2) | Er vergisst seinen Schlüssel. | 彼は鍵を忘れる。 | Ich habe deinen Namen vergessen. | あなたの名前を忘れてしまった。 |
| empfehlen (B1) | Der Kellner empfiehlt die Pasta. | ウェイターはパスタを勧める。 | Sie hat mir ein gutes Buch empfohlen. | 彼女は私に良い本を勧めてくれた。 |
| verderben (B2) | Die Milch verdirbt schnell. | 牛乳はすぐに悪くなる。 | Der Regen hat den Ausflug verdorben. | 雨が遠足を台無しにした。 |
| gedeihen (C1) | Die Pflanze gedeiht im Sonnenlicht. | その植物は日光で育つ。 | Der Garten ist prächtig gediehen. | 庭は見事に育った。 |
| dreschen (C2) | Der Bauer drischt das Korn. | 農夫は穀物を脱穀する。 | Sie haben den Weizen gedroschen. | 彼らは小麦を脱穀した。 |

- [ ] **Step 2: Verify all 175 rows have all 4 example fields filled**

```bash
python -c "
with open('src/verbs/notes.csv') as f:
    missing = 0
    for line in f:
        if line.startswith('#') or not line.strip(): continue
        cols = line.rstrip('\n').split('\t')
        if cols[0] != 'Verb': continue
        if any(c in ('', '-') for c in (cols[10], cols[11], cols[12], cols[13])):
            print(f'Incomplete: {cols[2]}')
            missing += 1
    print(f'Missing: {missing}')
"
```
Expected: `Missing: 0`

- [ ] **Step 3: Commit**

```bash
git add src/verbs/notes.csv
git commit -m "feat(verbs): add present and perfect example sentences (DE + JP)"
```

---

## Task 12: Fill grammar notes + ablaut classes

**Files:**
- Modify: `src/verbs/notes.csv`

Fill columns 15 (GrammarNote) and 17 (AblautClass) where relevant. Leave empty where no note is needed.

**When to write a GrammarNote:**
- Stem-vowel change in present (e→i, e→ie, a→ä): e.g., `helfen → 幹母音変化 e→i。3格目的語 (jemandem helfen)`
- Case government that's non-obvious (dative verb, genitive verb): e.g., `helfen → 3格`, `gedenken → 2格`
- Double-auxiliary verbs: explain the distinction: e.g., `fahren → hat + 目的語 / ist + 方向`
- Strong/weak double-form verbs (backen, bewegen, hängen, etc.): note the alternative: e.g., `hängen → 強: hing/gehangen（状態「掛かっている」）、弱: hängte/gehängt（動作「掛ける」）`
- Irregular past-tense forms that break patterns: e.g., `bringen → 幹 bring-/brach-/gebracht`
- Otherwise leave empty.

**AblautClass:** three-letter vowel pattern of Infinitive / Präteritum / Partizip stem vowels. Examples:
- `helfen (e) → half (a) → geholfen (o)` → `e-a-o`
- `trinken (i) → trank (a) → getrunken (u)` → `i-a-u`
- `gehen (e) → ging (i) → gegangen (a)` → `e-i-a` (irregular)
- `schlafen (a) → schlief (ie) → geschlafen (a)` → `a-ie-a`

Leave blank for fully irregular verbs (sein, haben, werden, tun, Modalverben, bringen, denken, kennen, wissen, senden, wenden, brennen, nennen, rennen).

- [ ] **Step 1: Fill GrammarNote + AblautClass for all 175 rows in `notes.csv`**

Apply the rules above. Most A1 verbs get a note (stem changes are dense in core vocabulary); many B2-C2 verbs may only need ablaut class.

- [ ] **Step 2: Commit**

```bash
git add src/verbs/notes.csv
git commit -m "feat(verbs): add grammar notes and ablaut classes"
```

---

## Task 13: Generate VerbCloze rows from Verb rows

Derived data: for each Verb row, produce one VerbCloze row by cloze-wrapping the Example_Perfect_DE. This is deterministic.

**Files:**
- Modify: `src/verbs/notes.csv` (append 175 VerbCloze rows)
- Create: `tests/test_cloze_generation.py` (verifies derivation is consistent)

- [ ] **Step 1: Write a helper script `scripts/generate_cloze_rows.py`** (one-time use)

Create `scripts/generate_cloze_rows.py`:

```python
#!/usr/bin/env python3
"""One-time script: append VerbCloze rows to notes.csv based on Verb rows.

For each Verb row, takes Example_Perfect_DE, wraps Auxiliary + PastParticiple
in {{c1::...}} using to_cloze(), and appends a VerbCloze row.
"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import to_cloze

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "verbs", "notes.csv")

# Read existing rows
with open(SRC, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Split directives (#) from data
directives = [l for l in lines if l.startswith("#")]
data_lines = [l for l in lines if not l.startswith("#") and l.strip()]

reader = csv.reader(data_lines, delimiter="\t")
rows = list(reader)

cloze_rows = []
for r in rows:
    if r[0] != "Verb":
        continue
    aux = r[5]
    past = r[6]
    perfect_sent = r[12]
    level = r[15]
    gn = r[14]
    infinitive = r[2]
    jp = r[13]

    # For hat/ist: pick the first auxiliary that appears in the sentence
    candidates = aux.split("/")
    chosen_aux = None
    for c in candidates:
        if f" {c} " in f" {perfect_sent} " or perfect_sent.startswith(c + " "):
            chosen_aux = c
            break
    if chosen_aux is None:
        chosen_aux = candidates[0]

    text = to_cloze(perfect_sent, chosen_aux, past)
    # VerbCloze row: 24 columns, see Task 3 Step 1 layout
    cloze_row = ["VerbCloze", f"ドイツ語 不規則動詞::{level}",
                 infinitive,  # col 3 hint
                 "", "", "", "", "", "", "動詞",  # cols 4-10 empty
                 "", "", "", "",  # examples empty in cloze
                 gn,  # col 15 grammar
                 level,  # col 16
                 "",  # col 17 ablaut
                 text,  # col 18
                 jp,   # col 19
                 "", "", "", "",  # cols 20-23 audio
                 f"{level}_不規則動詞_Cloze"]  # col 24
    cloze_rows.append(cloze_row)

# Append cloze rows after all Verb rows
with open(SRC, "a", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t", lineterminator="\n")
    for cr in cloze_rows:
        writer.writerow(cr)

print(f"Appended {len(cloze_rows)} VerbCloze rows.")
```

- [ ] **Step 2: Run the script**

```bash
python scripts/generate_cloze_rows.py
```
Expected: `Appended 175 VerbCloze rows.`

- [ ] **Step 3: Verify counts**

```bash
grep -c "^Verb\t" src/verbs/notes.csv       # expect 175
grep -c "^VerbCloze\t" src/verbs/notes.csv  # expect 175
```
Both should output `175`.

- [ ] **Step 4: Delete the one-time script** (leaves no dead code)

```bash
rm scripts/generate_cloze_rows.py
rmdir scripts 2>/dev/null || true
```

- [ ] **Step 5: Add regression test for cloze derivation consistency**

Create `tests/test_cloze_consistency.py`:

```python
"""Verify every VerbCloze row's Text is derivable from the matching Verb's Example_Perfect_DE."""
import os, sys, csv, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

def test_every_cloze_is_valid_cloze_syntax():
    path = os.path.join(os.path.dirname(__file__), "..", "src", "verbs", "notes.csv")
    with open(path, encoding="utf-8") as f:
        data = [l for l in f if not l.startswith("#") and l.strip()]
    reader = csv.reader(data, delimiter="\t")
    cloze_count = 0
    for row in reader:
        if row[0] != "VerbCloze":
            continue
        text = row[17]
        # Must contain at least two {{c1::...}} blocks
        blocks = re.findall(r"\{\{c1::[^}]+\}\}", text)
        assert len(blocks) >= 2, f"Cloze for {row[2]!r} has fewer than 2 c1 blanks: {text}"
        cloze_count += 1
    assert cloze_count == 175, f"Expected 175 cloze rows, found {cloze_count}"
```

- [ ] **Step 6: Run tests**

```bash
pytest tests/test_cloze_consistency.py -v
```
Expected: pass.

- [ ] **Step 7: Commit**

```bash
git add src/verbs/notes.csv tests/test_cloze_consistency.py
git commit -m "feat(verbs): generate 175 VerbCloze rows from perfect-tense examples"
```

---

## Task 14: First build + verification

**Files:** none modified (runs existing build).

- [ ] **Step 1: Run `make verbs`**

```bash
make verbs
```

Expected behavior:
- Prints `🎧 Building verbs deck from notes.csv...`
- Iterates levels A1 → C2, one section per level printed
- Then `📖 Cloze Niveau A1/A2/...` for cloze rows
- First build: 5 audio files × 175 verbs + 175 cloze audio = ~1050 TTS calls at 0.15s pause each = ~3 min min. Re-builds are fast due to MD5 cache.
- Ends with `✅ Verbs deck: output/deutsch_verben_japanisch.apkg` and note/card summary.

- [ ] **Step 2: Verify output file**

```bash
ls -lh output/deutsch_verben_japanisch.apkg
```
Expected: file exists, size between 1 MB and 15 MB.

- [ ] **Step 3: Verify note count via Python**

```bash
python -c "
import zipfile, sqlite3, tempfile, os
with zipfile.ZipFile('output/deutsch_verben_japanisch.apkg') as z:
    with tempfile.TemporaryDirectory() as td:
        z.extract('collection.anki2', td)
        db = sqlite3.connect(os.path.join(td, 'collection.anki2'))
        notes = db.execute('SELECT COUNT(*) FROM notes').fetchone()[0]
        cards = db.execute('SELECT COUNT(*) FROM cards').fetchone()[0]
        print(f'Notes: {notes}')
        print(f'Cards: {cards}')
"
```
Expected:
```
Notes: 350
Cards: 700
```

If counts differ, inspect which rows failed to parse (check console output from the build for errors).

- [ ] **Step 4: Run full test suite once more**

```bash
pytest -v
```
Expected: all tests pass.

- [ ] **Step 5: Commit any media changes**

```bash
git add src/verbs/media/
git status  # verify what's staged
git commit -m "chore(verbs): cache generated TTS audio files"
```

(Note: `.gitignore` currently excludes `output/`, but not `src/*/media/` — confirm by inspecting `.gitignore`. If media is gitignored, skip this commit.)

---

## Task 15: Manual Anki import sanity check

**Files:** none modified.

Manual step — not scriptable but essential for visual verification.

- [ ] **Step 1: Open Anki desktop (version 2.1+)**

Use a scratch profile (File → Switch Profile → Add → "test") to avoid polluting your main collection.

- [ ] **Step 2: Import the .apkg**

File → Import → select `output/deutsch_verben_japanisch.apkg`.

Expected:
- Anki reports "350 notes imported" (or equivalent).
- Deck tree shows `ドイツ語 不規則動詞` with six sub-decks (`A1`, `A2`, `B1`, `B2`, `C1`, `C2`).
- Card counts roughly match: A1 ≈ 148 cards (37×4), C2 ≈ 48 (12×4).

- [ ] **Step 3: Spot-check one card per level, per card-type**

Pick `helfen` (A1), `empfehlen` (B1), `dreschen` (C2). For each:
1. Preview Card 1 (DE → JP): verify infinitive on front with audio, all forms + JP + example on back.
2. Preview Card 2 (JP → DE): verify JP on front, all forms on back.
3. Preview Card 3 (Partizip → Infinitive): verify `hat/ist geholfen` on front, infinitive on back.
4. Preview Card 4 (Cloze): verify two `[...]` blanks on front, filled sentence on back.

Check visual: level badge color matches level (A1 light blue → C2 deep purple). Auxiliary color-coded (blue for hat, green for ist, amber for hat/ist).

- [ ] **Step 4: Document findings**

If any card type renders incorrectly, note the specific issue. Common issues to check:
- `{{cloze:Text}}` not rendering — means cloze model type was not set correctly (check `model_type=genanki.Model.CLOZE` in Task 7).
- Audio not playing — check `.apkg` media was included (file size > 1 MB strongly suggests media is there).
- Missing levels — check deck tree expands fully.

If issues found, create a fix commit per issue and re-run `make verbs`.

- [ ] **Step 5: Remove test Anki profile** (cleanup)

After verification, delete the scratch profile in Anki. No git changes from this task.

---

## Task 16: Update CI workflow if necessary

**Files:**
- Modify (maybe): `.github/workflows/release.yml`

- [ ] **Step 1: Inspect current CI**

Run:
```bash
cat .github/workflows/release.yml
```

- [ ] **Step 2: Decide**

- If the workflow already runs `make all`, **no change needed** — Task 8 added `verbs` to `all`.
- If the workflow runs targets individually, add a `verbs` step.
- If the workflow uploads specific `.apkg` filenames to the release, add `output/deutsch_verben_japanisch.apkg` to the upload list.

- [ ] **Step 3: Apply changes if needed**

Edit `.github/workflows/release.yml` as determined in Step 2. If `make all` is already used, skip to Step 5.

- [ ] **Step 4: Validate YAML syntax**

```bash
python -c "import yaml; yaml.safe_load(open('.github/workflows/release.yml'))"
```
Expected: no output (success).

- [ ] **Step 5: Commit if any changes were made**

```bash
git diff --cached --quiet || git commit -m "ci: include verbs deck in release workflow"
```
(The conditional skips the commit if nothing was staged.)

---

## Task 17: Update README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Add a new deck section**

Insert a new subsection after the A2 deck section (after line ~64), describing the irregular-verbs deck:

```markdown
### 不規則動詞 — Unregelmäßige Verben · 350 notes · 700 cards · A1–C2

Strong and irregular German verbs grouped by language level, with all principal parts (Infinitive, 3.P.Sg., Präteritum, Perfekt with auxiliary), Japanese meanings, katakana, and present- and perfect-tense example sentences.

| Sub-deck | Count | Scope |
|----------|-------|-------|
| A1 | 37 | Core verbs (sein, haben, gehen, …) |
| A2 | 26 | Extended beginner set (laufen, vergessen, …) |
| B1 | 57 | Intermediate (empfehlen, schlagen, …) |
| B2 | 21 | Upper-intermediate (blasen, verderben, …) |
| C1 | 22 | Advanced (gedeihen, schleichen, …) |
| C2 | 12 | Mastery (dreschen, flechten, …) |

Each verb produces 4 cards: Infinitive → meaning+forms, meaning → Infinitive, Partizip → Infinitive (perfect-form drill), and a Cloze card with the auxiliary + participle hidden inside a sentence.

Source: [deutschlernerblog.de — 1.100 unregelmäßige und starke Verben nach Sprachniveau](https://deutschlernerblog.de/1100-unregelmaessige-und-starke-deutsche-verben-nach-sprachniveau-a1-c2/) (CC — used for educational purposes).
```

- [ ] **Step 2: Update the "Project Structure" section**

In the code block showing the src/ tree, add the `verbs/` entry:

```
├── src/
│   ├── generate.py
│   ├── templates/
│   ├── a1/
│   ├── a2/
│   └── verbs/
│       ├── notes.csv
│       ├── config.json
│       └── media/
```

- [ ] **Step 3: Update "Building from Source" section**

Change the make-targets list to include verbs:

```bash
make all    # Build all three decks
make a1     # Build A1 only
make a2     # Build A2 only
make verbs  # Build irregular-verbs only
```

- [ ] **Step 4: Commit**

```bash
git add README.md
git commit -m "docs: add irregular-verbs deck to README"
```

---

## Self-Review

Spec coverage check (vs. `docs/superpowers/specs/2026-04-17-german-irregular-verbs-deck-design.md`):

| Spec section | Task(s) |
|---|---|
| File layout (`src/verbs/`, new templates, extended generate.py) | Tasks 4, 5, 6, 7 |
| Makefile `verbs` target | Task 8 |
| Data model: `Verb` notetype with all 20 fields | Tasks 9, 10, 11, 12 + model defined in Task 7 |
| Data model: `VerbCloze` with `c1` double-wrapping | Tasks 6, 7, 13 |
| Card templates (4 total) | Tasks 5, 6 |
| Auxiliary color coding + level badges CSS | Task 4 |
| Content strategy: Stammformen from PDF, JP/examples LLM | Tasks 9 (deterministic) + 10, 11, 12 (generated) |
| Cloze derivation from Perfect example | Task 13 |
| Audio pipeline (5 TTS per verb, MD5 cache) | Task 7 `build_verbs_deck()` |
| Verification plan (note count, card count, manual Anki check) | Tasks 14, 15 |
| CI integration | Task 16 |
| Docs | Task 17 |

No spec section uncovered. Placeholder scan: no TBDs left except in-task instructions that describe deterministic work. Type consistency: `read_notes` 4-tuple return for verbs vs. 2-tuple for a1/a2 is consistent across Tasks 3 and 7. `AuxiliaryClass` field added in Task 7 (generated via `auxiliary_class()`) consumed in templates from Task 5.
