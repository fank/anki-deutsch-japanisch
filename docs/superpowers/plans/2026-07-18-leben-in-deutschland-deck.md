# Leben in Deutschland Deck Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a `leben_in_deutschland.apkg` Anki deck containing the 300 federal "Leben in Deutschland" test questions plus the 10 Baden-Württemberg questions as a subdeck, as multiple-choice cards with Japanese explanations on the back.

**Architecture:** New deck folder `src/lid/` (config + TSV notes + media images) following the repo's existing per-deck pattern. `src/generate.py` gains a `build_lid_deck()` function (modeled on `build_verbs_deck()`, which already shows the subdeck pattern) using a new multiple-choice note model with NO audio. A `fetch_lid.py` script downloads the official BAMF question-catalog PDF and extracts images for the image-based questions.

**Tech Stack:** Python 3.12, genanki, pypdf (new dep, for PDF image extraction), pytest. No gTTS for this deck.

## Global Constraints

- Deck name: `Leben in Deutschland`; subdecks `Leben in Deutschland::01 Allgemein` (questions 1–300) and `Leben in Deutschland::02 Baden-Württemberg` (BW questions 301–310).
- Output filename: `leben_in_deutschland.apkg`.
- Note model fields (exact order): `Nummer`, `Frage`, `Bild`, `A`, `B`, `C`, `D`, `Antwort`, `ErklärungJP`.
- `Antwort` is exactly one of `A`/`B`/`C`/`D`; `ErklärungJP` is non-empty Japanese; `Bild` is empty or `<img src="lid_NNN.png">`.
- No audio generation for this deck.
- Deck ID `2059400114`, model ID `1607392330` (next free IDs after existing decks — verify no collision with `grep -h "_id" src/*/config.json`).
- notes.csv is Anki-native TSV with header comments, 12 columns: notetype, deck, Nummer, Frage, Bild, A, B, C, D, Antwort, ErklärungJP, tags. Notetype literal: `LiD`.
- Question text, options, and official numbering must match the official BAMF Gesamtfragenkatalog verbatim; option order as in the catalog.
- All commits follow conventional commits (`feat:`, `test:`, `docs:`), no AI attribution trailers.

---

### Task 1: LiD card templates and deck scaffolding

**Files:**
- Create: `src/templates/lid_front.html`
- Create: `src/templates/lid_back.html`
- Modify: `src/templates/style.css` (append)
- Create: `src/lid/config.json`

**Interfaces:**
- Produces: templates named `lid_front.html`/`lid_back.html` read via existing `read_template(name)`; `src/lid/config.json` with keys `deck_id`, `model_mc_id`, `name`, `description`, `output_filename` read via existing `read_config("lid")`.

- [ ] **Step 1: Write `src/lid/config.json`**

```json
{
  "level": "LiD",
  "deck_id": 2059400114,
  "model_mc_id": 1607392330,
  "name": "Leben in Deutschland",
  "description": "「Leben in Deutschland」テスト対策デッキ（連邦300問＋バーデン＝ヴュルテンベルク州10問）\nAlle 300 bundesweiten Fragen + 10 Landesfragen Baden-Württemberg.\n解答の裏面に日本語の解説付き。音声なし。",
  "output_filename": "leben_in_deutschland.apkg"
}
```

Before committing, run `grep -h '_id' src/*/config.json` and confirm `2059400114` and `1607392330` appear only in `src/lid/config.json`; if either collides, increment until unique.

- [ ] **Step 2: Write `src/templates/lid_front.html`**

```html
<div class="topic-tag topic-tag-LiD">Frage {{Nummer}}</div>
<div class="lid-question">{{Frage}}</div>
{{#Bild}}<div class="lid-image">{{Bild}}</div>{{/Bild}}
<ol class="lid-options">
  <li data-letter="A">{{A}}</li>
  <li data-letter="B">{{B}}</li>
  <li data-letter="C">{{C}}</li>
  <li data-letter="D">{{D}}</li>
</ol>
```

- [ ] **Step 3: Write `src/templates/lid_back.html`**

```html
{{FrontSide}}
<hr>
<div class="lid-answer">✅ Richtige Antwort: <b>{{Antwort}}</b></div>
<div class="grammar-note">💡 {{ErklärungJP}}</div>
<script>
  var answer = "{{Antwort}}";
  document.querySelectorAll(".lid-options li").forEach(function (li) {
    if (li.getAttribute("data-letter") === answer) { li.classList.add("lid-correct"); }
  });
</script>
```

(The `lid-answer` line is the no-JS fallback; the script additionally highlights the correct option green.)

- [ ] **Step 4: Append LiD styles to `src/templates/style.css`**

```css
/* Leben in Deutschland (multiple choice) */
.lid-question { font-size: 1.3em; font-weight: bold; margin: 12px 0; }
.lid-image img { max-width: 100%; margin: 8px 0; }
.lid-options { text-align: left; margin: 12px auto; max-width: 480px; padding-left: 0; list-style: none; }
.lid-options li { padding: 6px 10px; margin: 4px 0; border: 1px solid #ccc; border-radius: 6px; }
.lid-options li::before { content: attr(data-letter) ") "; font-weight: bold; }
.lid-options li.lid-correct { background: #d4edda; border-color: #28a745; }
.lid-answer { font-weight: bold; color: #28a745; margin: 10px 0; }
.night_mode .lid-options li.lid-correct { background: #1e4620; }
```

Match the existing CSS file's formatting conventions when appending.

- [ ] **Step 5: Commit**

```bash
git add src/lid/config.json src/templates/lid_front.html src/templates/lid_back.html src/templates/style.css
git commit -m "feat: add LiD deck config and multiple-choice card templates"
```

---

### Task 2: Generator support for the LiD deck

**Files:**
- Modify: `src/generate.py` (add `read_lid_notes()` and `build_lid_deck()`, extend `main()`)
- Modify: `Makefile`
- Test: `tests/test_build_lid.py`
- Create: `tests/fixtures/lid_notes_sample.csv`

**Interfaces:**
- Consumes: `read_config("lid")`, `read_template()`, config/templates from Task 1.
- Produces: `read_lid_notes(path) -> list[dict]` with keys `deck, nummer, frage, bild, a, b, c, d, antwort, erklaerung_jp, tags`; `build_lid_deck()` writing `output/leben_in_deutschland.apkg`; `make lid`.

- [ ] **Step 1: Write failing tests in `tests/test_build_lid.py`**

```python
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import read_lid_notes

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "lid_notes_sample.csv")


def test_read_lid_notes_parses_rows():
    rows = read_lid_notes(FIXTURE)
    assert len(rows) == 2
    first = rows[0]
    assert first["deck"] == "Leben in Deutschland::01 Allgemein"
    assert first["nummer"] == "1"
    assert first["frage"].startswith("In Deutschland dürfen Menschen")
    assert first["antwort"] == "C"
    assert first["bild"] == ""
    assert first["erklaerung_jp"] != ""


def test_read_lid_notes_bw_subdeck_and_image():
    rows = read_lid_notes(FIXTURE)
    bw = rows[1]
    assert bw["deck"] == "Leben in Deutschland::02 Baden-Württemberg"
    assert bw["bild"] == '<img src="lid_301.png">'
```

- [ ] **Step 2: Write `tests/fixtures/lid_notes_sample.csv`**

Tab-separated (real tabs, one line per note):

```
#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:12
LiD	Leben in Deutschland::01 Allgemein	1	In Deutschland dürfen Menschen offen etwas gegen die Regierung sagen, weil …		hier Religionsfreiheit gilt.	die Menschen Steuern zahlen.	die Menschen das Wahlrecht haben.	hier Meinungsfreiheit gilt.	D	ドイツでは基本法5条により意見表明の自由（Meinungsfreiheit）が保障されているため、政府への批判も自由にできます。	LiD_Allgemein
LiD	Leben in Deutschland::02 Baden-Württemberg	301	Welches Wappen gehört zum Bundesland Baden-Württemberg?	<img src="lid_301.png">	Bild 1	Bild 2	Bild 3	Bild 4	A	バーデン＝ヴュルテンベルク州の紋章は黄色地に3頭の黒い獅子です。画像から州章を選ぶ問題です。	LiD_BW
```

(Note: question 1's correct answer is D per the official catalog — the fixture must match real data conventions but only these two rows are needed.)

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest tests/test_build_lid.py -v`
Expected: FAIL / ERROR with `ImportError: cannot import name 'read_lid_notes'`

- [ ] **Step 4: Implement `read_lid_notes()` in `src/generate.py`**

Add after `read_notes()`:

```python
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
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `python -m pytest tests/test_build_lid.py -v`
Expected: 2 passed

- [ ] **Step 6: Implement `build_lid_deck()` in `src/generate.py`**

Add after `build_verbs_deck()`:

```python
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
```

- [ ] **Step 7: Wire `main()` and Makefile**

In `main()`: add `"lid"` to the accepted targets and usage string, add `"lid"` to the `all` list, and dispatch `build_lid_deck()` when `t == "lid"` (alongside the existing `verbs` special case).

In `Makefile`: add `lid` to `.PHONY` and to `all`, plus:

```makefile
lid:
	python src/generate.py lid
```

- [ ] **Step 8: Run full test suite**

Run: `python -m pytest tests/ -v`
Expected: all pass (existing tests unaffected)

- [ ] **Step 9: Commit**

```bash
git add src/generate.py Makefile tests/test_build_lid.py tests/fixtures/lid_notes_sample.csv
git commit -m "feat: add LiD multiple-choice deck builder with subdeck support"
```

---

### Task 3: fetch_lid.py — download official PDF and extract images

**Files:**
- Create: `src/lid/fetch_lid.py`
- Modify: `requirements.txt` (add `pypdf>=4.0.0`)
- Modify: `Makefile` (add `fetch-lid` target)

**Interfaces:**
- Produces: `python src/lid/fetch_lid.py` downloads the BAMF Gesamtfragenkatalog PDF to `src/lid/gesamtfragenkatalog.pdf` (gitignored) and writes extracted images to `src/lid/media/`. Images for image questions are then manually renamed/cropped to `lid_NNN.png` (NNN = official question number).

- [ ] **Step 1: Add dependency**

Append `pypdf>=4.0.0` to `requirements.txt`, run `pip install -r requirements.txt`.

- [ ] **Step 2: Write `src/lid/fetch_lid.py`**

```python
#!/usr/bin/env python3
"""
Fetch the official BAMF 'Leben in Deutschland' Gesamtfragenkatalog PDF and
extract embedded images for the image-based questions.

Usage:
    python src/lid/fetch_lid.py

Downloads the catalog to src/lid/gesamtfragenkatalog.pdf (not committed) and
dumps every embedded image to src/lid/media/raw/ as pageNNN_imgNN.<ext>.
The relevant images must then be reviewed and saved as lid_NNN.png (NNN =
official question number) in src/lid/media/.

Source: BAMF — Gesamtfragenkatalog zum Test 'Leben in Deutschland'.
The questions are public official material; check the BAMF site if the URL moves.
"""

import os
import urllib.request

from pypdf import PdfReader

BAMF_PDF_URL = (
    "https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Einbuergerung/"
    "gesamtfragenkatalog-lebenindeutschland.pdf?__blob=publicationFile"
)

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH = os.path.join(SRC_DIR, "gesamtfragenkatalog.pdf")
RAW_DIR = os.path.join(SRC_DIR, "media", "raw")


def download_pdf():
    if os.path.exists(PDF_PATH):
        print(f"  ✔ PDF already present: {PDF_PATH}")
        return
    print(f"  ⬇️  Downloading {BAMF_PDF_URL}")
    req = urllib.request.Request(BAMF_PDF_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(PDF_PATH, "wb") as f:
        f.write(resp.read())
    print(f"  ✔ Saved to {PDF_PATH}")


def extract_images():
    os.makedirs(RAW_DIR, exist_ok=True)
    reader = PdfReader(PDF_PATH)
    count = 0
    for page_no, page in enumerate(reader.pages, start=1):
        for img_no, img in enumerate(page.images):
            ext = os.path.splitext(img.name)[1] or ".png"
            out = os.path.join(RAW_DIR, f"page{page_no:03d}_img{img_no:02d}{ext}")
            with open(out, "wb") as f:
                f.write(img.data)
            count += 1
    print(f"  ✔ Extracted {count} images to {RAW_DIR}")


if __name__ == "__main__":
    download_pdf()
    extract_images()
```

- [ ] **Step 3: Add Makefile target and gitignore entries**

Makefile (`.PHONY` too):

```makefile
fetch-lid:
	python src/lid/fetch_lid.py
```

Append to `.gitignore` (create if absent, matching existing repo ignore conventions):

```
src/lid/gesamtfragenkatalog.pdf
src/lid/media/raw/
```

- [ ] **Step 4: Run it**

Run: `python src/lid/fetch_lid.py`
Expected: PDF downloads, images land in `src/lid/media/raw/`. If the URL 404s, find the current link on https://www.bamf.de (search "Gesamtfragenkatalog Leben in Deutschland") and update `BAMF_PDF_URL`.

- [ ] **Step 5: Commit**

```bash
git add src/lid/fetch_lid.py requirements.txt Makefile .gitignore
git commit -m "feat: add fetch script for official LiD question catalog"
```

---

### Task 4: Author question data (notes.csv) + data-integrity tests

**Files:**
- Create: `src/lid/notes.csv`
- Create: `src/lid/media/lid_NNN.png` (for every image question)
- Test: `tests/test_lid_data.py`

**Interfaces:**
- Consumes: `read_lid_notes()` from Task 2; raw images from Task 3.
- Produces: complete `src/lid/notes.csv` (310 `LiD` rows) and all referenced images.

- [ ] **Step 1: Write data-integrity tests in `tests/test_lid_data.py`**

```python
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import read_lid_notes

MEDIA_DIR = os.path.join(os.path.dirname(__file__), "..", "src", "lid", "media")

ALLGEMEIN = "Leben in Deutschland::01 Allgemein"
BW = "Leben in Deutschland::02 Baden-Württemberg"


def test_counts_and_numbering():
    rows = read_lid_notes()
    assert len(rows) == 310
    allgemein = [r for r in rows if r["deck"] == ALLGEMEIN]
    bw = [r for r in rows if r["deck"] == BW]
    assert [r["nummer"] for r in allgemein] == [str(n) for n in range(1, 301)]
    assert [r["nummer"] for r in bw] == [str(n) for n in range(301, 311)]


def test_field_integrity():
    for r in read_lid_notes():
        assert r["antwort"] in ("A", "B", "C", "D"), r["nummer"]
        assert r["frage"].strip(), r["nummer"]
        for opt in ("a", "b", "c", "d"):
            assert r[opt].strip(), f"empty option {opt} in Frage {r['nummer']}"
        assert r["erklaerung_jp"].strip(), f"missing JP explanation in Frage {r['nummer']}"
        # Explanation should actually contain Japanese characters
        assert re.search(r"[぀-ヿ一-鿿]", r["erklaerung_jp"]), r["nummer"]


def test_image_references_resolve():
    for r in read_lid_notes():
        if r["bild"]:
            m = re.search(r'src="(lid_\d+\.png)"', r["bild"])
            assert m, f"malformed Bild field in Frage {r['nummer']}"
            assert os.path.exists(os.path.join(MEDIA_DIR, m.group(1))), m.group(1)
```

Run: `python -m pytest tests/test_lid_data.py -v` — Expected: FAIL (no `src/lid/notes.csv` yet).

- [ ] **Step 2: Author `src/lid/notes.csv` header + questions 1–100**

Header (identical convention to other decks):

```
#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:12
```

Author questions 1–100 from the official BAMF Gesamtfragenkatalog, verbatim German question + 4 options in catalog order, correct letter, and a 1–2-sentence Japanese explanation each. Cross-check every question's text and answer against the fetched PDF (`src/lid/gesamtfragenkatalog.pdf`) — do not rely on memory alone. Tag: `LiD_Allgemein`. Image questions (in the federal part these are the ballot-paper/Wappen-style questions, e.g. 21, 55, 70, 130, 176, 181, 187, 209, 216, 226, 235 — verify the exact set against the PDF) get `<img src="lid_NNN.png">` in `Bild`; export/crop those images from `src/lid/media/raw/` to `src/lid/media/lid_NNN.png`.

- [ ] **Step 3: Author questions 101–200** (same rules)

- [ ] **Step 4: Author questions 201–300** (same rules)

- [ ] **Step 5: Author BW questions 301–310**

Deck `Leben in Deutschland::02 Baden-Württemberg`, tag `LiD_BW`, numbered 301–310, from the Baden-Württemberg section of the catalog (includes the BW Wappen image question — image as `lid_NNN.png`).

- [ ] **Step 6: Run data tests until green**

Run: `python -m pytest tests/test_lid_data.py tests/test_build_lid.py -v`
Expected: all pass

- [ ] **Step 7: Commit**

```bash
git add src/lid/notes.csv src/lid/media/*.png tests/test_lid_data.py
git commit -m "feat: add all 310 LiD questions with Japanese explanations"
```

(Split into multiple commits per authoring batch if preferred.)

---

### Task 5: Build, verify, document

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: everything above.

- [ ] **Step 1: Build the deck**

Run: `make lid`
Expected: `output/leben_in_deutschland.apkg` written, summary line reports 310 notes and the correct image count, no missing-image errors.

- [ ] **Step 2: Sanity-check package contents**

```bash
python - <<'EOF'
import sqlite3, zipfile, tempfile, os, json
with zipfile.ZipFile("output/leben_in_deutschland.apkg") as z:
    names = z.namelist()
    tmp = tempfile.mkdtemp()
    z.extract("collection.anki2", tmp)
    con = sqlite3.connect(os.path.join(tmp, "collection.anki2"))
    (decks,) = con.execute("select decks from col").fetchone()
    deck_names = [d["name"] for d in json.loads(decks).values()]
    (notes,) = con.execute("select count(*) from notes").fetchone()
print("decks:", deck_names)
print("notes:", notes)
print("media entries:", "media" in names)
EOF
```

Expected: both subdeck names present, `notes: 310`.

- [ ] **Step 3: Full test suite**

Run: `python -m pytest tests/ -v`
Expected: all pass

- [ ] **Step 4: Update README.md**

Add a deck section after the existing deck tables, following the README's style:

```markdown
### Leben in Deutschland — 帰化・定住テスト対策 · 310 notes

「Leben in Deutschland」テストの全310問（連邦300問＋バーデン＝ヴュルテンベルク州10問）。
本番同様の4択形式、裏面に日本語解説付き。音声なし。

- `Leben in Deutschland::01 Allgemein` — 連邦共通の300問
- `Leben in Deutschland::02 Baden-Württemberg` — BW州の10問（他州の方はこのサブデッキを削除してください）
```

Also add the deck to any build-instructions list in the README that enumerates `make` targets (check and mirror existing wording).

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: document Leben in Deutschland deck"
```

---

## Self-review notes

- Spec coverage: subdeck structure (T2), MC model/no audio (T1–T2), images (T3–T4), fetch script (T3), data + JP explanations (T4), tests (T2/T4), build integration + README (T2/T5). ✔
- The exact list of image-based federal questions must be verified against the fetched PDF in Task 4 Step 2 — the numbers listed there are a starting hint, not authoritative.
- Type consistency: `read_lid_notes()` dict keys used identically in T2 tests, T2 builder, and T4 tests. ✔
