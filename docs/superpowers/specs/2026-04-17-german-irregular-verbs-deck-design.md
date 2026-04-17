# German Irregular Verbs Anki Deck — Design

**Date:** 2026-04-17
**Source data:** [deutschlernerblog.de — 1.100 starke und unregelmäßige Verben nach Sprachniveau A1-C2](https://deutschlernerblog.de/wp-content/uploads/2018/02/Deutsche-Verben-unregelm%C3%A4%C3%9Fige-starke-Verben-Liste-nach-Sprachniveau-Deutsch-deutschlernerblog_2.pdf) (PDF, 7 pages)

## Goal

Add a third Anki deck to the project: **`ドイツ語 不規則動詞 — Unregelmäßige Verben`**. It contains all ~175 strong and irregular German verbs from the source PDF, grouped into six language-level sub-decks (A1–C2), and aimed at Japanese-speaking learners. It complements the existing A1/A2 decks by focusing specifically on the principal parts (Stammformen) that must be memorized.

The sorting follows the PDF: by level, alphabetical inside each level. Variation lives in the card types (4 per verb) and the example sentences, not in the verb order.

## Scope

**In-scope:**
- All 175 verbs from the PDF across A1, A2, B1, B2, C1, C2 (verified counts: 37 + 26 + 57 + 21 + 22 + 12).
- Japanese meanings, katakana readings, grammar notes.
- Two example sentences per verb (present + perfect tense).
- Cloze-deletion cards for perfect-tense usage.
- Audio via gTTS for infinitive, preterite, perfect phrase, and both example sentences.

**Out-of-scope (YAGNI):**
- Matching/multiple-choice drill modes (Anki's SRS is enough).
- Ablaut-class re-sorting (verb order follows PDF; ablaut class is an info field only).
- Frequency/usage statistics.
- Dialect or Swiss variants.
- Native-speaker review of generated JP translations and example sentences (the CSV is editable for later correction).

## Architecture

### File Layout

```
src/
├── a1/             (existing, untouched)
├── a2/             (existing, untouched)
├── verbs/          ← NEW
│   ├── notes.csv            # 175 verbs × 2 notetypes (Verb, VerbCloze)
│   ├── config.json          # deck_id, model IDs, name, description
│   └── media/               # gTTS-generated MP3s (auto-populated, cached)
├── templates/
│   ├── ... (existing)
│   ├── verb_front.html      ← NEW (Infinitive → everything)
│   ├── verb_back.html       ← NEW
│   ├── verb_reverse_front.html   ← NEW (JP → Infinitive)
│   ├── verb_reverse_back.html    ← NEW
│   ├── verb_participle_front.html ← NEW (Partizip → Infinitive)
│   ├── verb_participle_back.html  ← NEW
│   ├── verb_cloze_front.html      ← NEW
│   └── verb_cloze_back.html       ← NEW
└── generate.py     (extended: new build path `build_verbs_deck()`)
```

### Build Targets

Added to `Makefile`:
```make
verbs: ; python src/generate.py verbs
all: a1 a2 verbs
```

`src/generate.py` accepts `verbs` as a third argument besides `a1`, `a2`, `all`.

### Output

`output/deutsch_verben_japanisch.apkg` — a single `.apkg` containing six sub-decks (one per level). Estimated size: 2–5 MB.

## Data Model

### Notetype A: `Verb` (3 card templates)

| Field | Purpose | Example |
|---|---|---|
| `Infinitive` | canonical verb form | `helfen` |
| `ThirdPerson` | 3.P.Sg. Präsens (shows stem-vowel change) | `hilft` |
| `Praeteritum` | 1./3.P.Sg. Präteritum | `half` |
| `Auxiliary` | `hat` / `ist` / `hat/ist` | `hat` |
| `PastParticiple` | Partizip II | `geholfen` |
| `Japanese` | JP meaning | `手伝う・助ける` |
| `Reading` | katakana reading of infinitive | `ヘルフェン` |
| `Example_Present_DE` | sentence using 3.P.Sg. form | `Er hilft seiner Mutter.` |
| `Example_Present_JP` | JP translation | `彼は母を手伝う。` |
| `Example_Perfect_DE` | sentence using aux + Partizip | `Er hat mir geholfen.` |
| `Example_Perfect_JP` | JP translation | `彼は私を助けてくれた。` |
| `GrammarNote` | Japanese-language note about irregularities, case government, etc. | `幹母音変化 e→i。3格目的語 (jemandem helfen)` |
| `Level` | `A1` / `A2` / `B1` / `B2` / `C1` / `C2` | `A1` |
| `AblautClass` | optional info tag, e.g. `e-a-o` | `e-a-o` |
| `Audio_Infinitive` | `[sound:...]` | |
| `Audio_Preterite` | `[sound:...]` | |
| `Audio_Perfect` | `[sound:...]` for "hat/ist + Partizip" phrase | |
| `Audio_ExamplePresent` | `[sound:...]` | |
| `Audio_ExamplePerfect` | `[sound:...]` | |

Generates **3 cards**:
1. **`Infinitive → everything`** — front shows infinitive + audio + optional present-tense example; back shows all forms, JP, both example sentences, grammar note.
2. **`JP → Infinitive`** — front shows JP meaning + katakana; back identical to card 1 back.
3. **`Partizip → Infinitive`** (the "forms drill") — front shows past participle + auxiliary (e.g. `hat geholfen`); back shows infinitive and all other forms.

### Notetype B: `VerbCloze` (1 card template)

| Field | Purpose | Example |
|---|---|---|
| `Text` | sentence with auxiliary + participle cloze-deleted | `Gestern {{c1::bin}} ich nach Berlin {{c1::gefahren}}.` |
| `Japanese` | JP translation | `昨日私はベルリンに行った。` |
| `Infinitive` | shown small as hint | `fahren` |
| `Level`, `GrammarNote`, `Audio_Sentence` | standard fields | |

Both cloze deletions use `c1` (not `c1` + `c2`) so Anki generates **1 card** showing both blanks simultaneously.

### Note totals
- 175 `Verb` notes × 3 cards = 525 cards
- 175 `VerbCloze` notes × 1 card = 175 cards
- **Total: 350 notes, 700 cards**

## Card Templates & Visual Design

All templates live in `src/templates/`. CSS is additive: extends the existing `style.css` (no changes to A1/A2 rendering).

### Card 1 — `Infinitive → everything`

**Front:**
```
┌────────────────────────────┐
│  [A1] badge                │
│                            │
│     helfen    🔊 audio     │
│                            │
│  Er hilft seiner Mutter.   │  ← optional present example, italic
│  🔊                        │
└────────────────────────────┘
```

**Back (appended after `{{FrontSide}}<hr>`):**
```
Präsens (3.P):   hilft        ← vowel change subtly highlighted
Präteritum:      half
Perfekt:         🔵 hat geholfen     ← aux color-coded

手伝う・助ける
ヘルフェン

Er hat mir geholfen.          ← perfect example
彼は私を助けてくれた。        🔊

💡 幹母音変化 e→i。3格目的語
```

### Card 2 — `JP → Infinitive`

Front: JP meaning + katakana + level badge
Back: identical to Card 1 back (all forms + both examples + note)

### Card 3 — `Partizip → Infinitive`

Front: past participle with auxiliary (`hat geholfen`) + level badge + 🔊
Back: infinitive + all forms + perfect example

### Card 4 — `Cloze`

Front: sentence with blanks + tiny infinitive hint + 🔊 for full sentence
Back: filled sentence + JP translation + all forms recap

### Auxiliary color coding (new CSS classes)

| Auxiliary | Color | Meaning |
|---|---|---|
| 🔵 `hat` | blue (`#2471a3`) | transitive / state |
| 🟢 `ist` | green (`#27ae60`) | movement / state change |
| 🟡 `hat/ist` | amber (`#e67e22`) | both, with semantic difference explained in `GrammarNote` |

### Level badges (6 colors)

`.level-badge-a1` through `.level-badge-c2`, subtle gradient from light blue (A1) → deep purple (C2).

## Content Strategy

### Provenance

| Field | Source | Verifiability |
|---|---|---|
| Stammformen (Infinitive, 3.P.Sg., Präteritum, Partizip, Auxiliary, Level) | PDF, verbatim | ✅ deterministic |
| JP meaning, katakana | LLM-generated (standard dictionary senses) | ⚠️ not native-reviewed |
| Example sentences (DE present + DE perfect + JP translations) | LLM-generated | ⚠️ not native-reviewed |
| Cloze sentence | derived from the perfect example by masking auxiliary + participle | ✅ deterministic |
| Grammar note | LLM-generated, only where relevant (vowel change, dative/accusative, strong/weak double forms) | ⚠️ |
| Ablaut class | LLM-classified | ⚠️ informational only |

### Quality guardrails

- **Sentence complexity matches level:** A1 verbs get A1-style sentences (simple SVO, common vocabulary); C2 verbs may use richer constructions.
- **Present example uses the 3.P.Sg. form** when it is irregular, so the learner sees/hears the stem change in context (e.g. `Er hilft…`, not `Ich helfe…`).
- **Perfect example uses the correct auxiliary.** For `hat/ist` double-forms (`fahren`, `fliegen`, `schwimmen`, `ziehen`, etc.), the `GrammarNote` briefly explains the transitive-vs-motion distinction and each example picks the more common auxiliary.
- **Sentence context variety:** examples span daily life, travel, work, nature — not all "Ich … täglich …".
- **Present and perfect sentences use different subjects/objects** so the verb appears in varied slots.

### Cloze construction rule

For every verb, take `Example_Perfect_DE`, find the auxiliary (`hat`/`ist`) and the participle, wrap both in `{{c1::...}}`. Example:
- Input: `Er hat mir geholfen.`
- Output: `Er {{c1::hat}} mir {{c1::geholfen}}.`

One deterministic transformation, done at build time.

### Effort estimate

The entire `notes.csv` is generated once as a single LLM batch (350 rows × ~18 columns). Post-generation, entries are editable in any CSV/TSV editor — the user corrects anything that looks off during study.

## Build Integration

### `src/generate.py` — additive changes

1. **`read_notes(level)` extended:**
   - Recognizes `Verb` and `VerbCloze` notetypes alongside `Vocabulary` and `Phrase`.
   - Parses the wider column set (20 fields instead of 13). Column layout documented at the top of `src/verbs/notes.csv`.
   - Returns `(vocab_rows, phrase_rows, verb_rows, cloze_rows)` tuple — callers updated accordingly.

2. **New function `build_verbs_deck()`:**
   - Defines two genanki models:
     - `verb_model` — 18 fields, 3 card templates loaded from `src/templates/verb_*.html`.
     - `cloze_model` — based on `genanki.CLOZE_MODEL`, with custom fields (Text, Japanese, Infinitive, Level, GrammarNote, Audio_Sentence) and custom CSS.
   - Creates 6 genanki `Deck` objects for the sub-decks (`ドイツ語 不規則動詞::A1`, `::A2`, ..., `::C2`), each with a unique ID (`deck_id + 1` through `deck_id + 6`).
   - Iterates `verb_rows`: generates 5 audio files per verb, routes each note to the sub-deck matching its `Level`.
   - Iterates `cloze_rows`: generates 1 audio per sentence, same routing.
   - Packages all 6 decks + all media into a single `.apkg` via `genanki.Package([deck_a1, deck_a2, ..., deck_c2])`.

3. **`main()` updated:**
   - Accepts `verbs` target.
   - `all` now iterates `["a1", "a2", "verbs"]`.
   - Dispatches `a1`/`a2` to existing `build_deck()`, `verbs` to new `build_verbs_deck()`.

### `src/verbs/config.json`

```json
{
  "level": "verbs",
  "deck_id": 2059400330,
  "model_verb_id": 1607392519,
  "model_cloze_id": 1607392520,
  "name": "ドイツ語 不規則動詞 - Unregelmäßige Verben",
  "description": "ドイツ語の不規則動詞・強変化動詞（日本語話者向け）音声付き — A1-C2 レベル別\nUnregelmäßige und starke Verben des Deutschen, nach Sprachniveau A1-C2, für japanische Muttersprachler mit Audio.\n\nQuelle: deutschlernerblog.de",
  "output_filename": "deutsch_verben_japanisch.apkg"
}
```

### Audio caching

Identical mechanism to existing decks: MD5 hash of the text (with `_de` suffix) → 12-char hex filename in `src/verbs/media/`. Pre-existing files are reused, so re-builds skip TTS calls. First build takes ~3-5 minutes (875 TTS calls with 0.15s throttling); incremental rebuilds are seconds.

### Makefile

```make
.PHONY: all a1 a2 verbs clean install

all: a1 a2 verbs

a1:    ; python src/generate.py a1
a2:    ; python src/generate.py a2
verbs: ; python src/generate.py verbs

clean: ; rm -rf output/
install: ; pip install -r requirements.txt
```

### CI (`.github/workflows/release.yml`)

Verify during implementation: if the workflow calls `make all`, no change needed. If it calls individual targets, add `verbs`.

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| LLM-generated JP translations or example sentences contain errors | CSV is human-editable; obvious A1-verb meanings are reviewed before shipping. The data source for forms (the PDF) is the high-trust layer. |
| Genanki `Cloze` + multiple decks in one package is an untested combination in this project | Post-build sanity check: import the `.apkg` into Anki, verify note counts per sub-deck and that all four card templates render for a sample verb from each level. |
| gTTS rate-limiting on first build (875 calls × 0.15s pause = ~2 min minimum) | One-time cost. MD5 cache makes re-builds fast. `time.sleep(0.15)` already in place. |
| `hat/ist` double-auxiliary verbs render awkwardly | Template handles the string `hat/ist` as a special case — both colors displayed. Grammar note explains the distinction. |
| 700 cards feels overwhelming | Users can disable specific card templates in Anki (Tools → Manage Note Types → Cards). Sub-decks let users study one level at a time. |
| Cloze with two blanks of the same index: does Anki render them as one card? | Yes — Anki's Cloze model groups all `c1` deletions into a single card. Verified behavior in Anki docs. Sanity-check in the post-build test. |

## Verification Plan

Before committing the generated `.apkg`:

1. **Build success:** `make verbs` exits 0.
2. **File sanity:** `output/deutsch_verben_japanisch.apkg` exists, size between 1 MB and 10 MB.
3. **Note/card counts:** After import to a scratch Anki profile, verify:
   - 350 notes total
   - 700 cards total
   - 6 sub-decks with the expected per-level counts (37+26+57+21+22+12 for Verb notes; same for Cloze)
4. **Template rendering:** Open one verb from each level; confirm all four card types render correctly (audio plays, colors applied, JP renders, cloze shows blanks on front / filled on back).
5. **Sample content review:** Manually scan 10 random `notes.csv` rows for glaring JP translation errors, nonsensical examples, or wrong auxiliaries.

## Open Items (none blocking)

All design questions resolved during brainstorming. Implementation can start.

## Appendix: Extracted verb list from PDF (canonical source of Stammformen)

| Level | Count | Verbs (alphabetical) |
|---|---|---|
| A1 | 37 | beginnen, bleiben, bringen, denken, dürfen, essen, fahren, fangen, finden, fliegen, geben, gehen, haben, heißen, helfen, kennen, kommen, können, lesen, mögen, müssen, nehmen, rufen, schlafen, schreiben, schwimmen, sehen, sein, singen, sollen, sprechen, stehen, treffen, trinken, tun, wissen, wollen |
| A2 | 26 | backen, biegen, bieten, bitten, braten, fallen, gefallen, gewinnen, laden, laufen, liegen, nennen, rennen, riechen, schließen, sitzen, steigen, sterben, treiben, vergessen, verlieren, wachsen, waschen, werden, werfen, ziehen |
| B1 | 57 | befehlen, beißen, binden, brechen, brennen, empfehlen, erschrecken, fliehen, fließen, fressen, frieren, gelingen, gelten, genießen, geschehen, gießen, gleichen, graben, greifen, halten, hängen, heben, klingen, lassen, leiden, leihen, lügen, meiden, messen, raten, reiben, reiten, schaffen, scheiden, scheinen, scheißen, schieben, schießen, schlagen, schmeißen, schneiden, schreien, senden, sinken, springen, stehlen, stinken, streiten, tragen, treten, trügen, verzeihen, weisen, werben, wiegen, zwingen |
| B2 | 21 | bergen, blasen, gebären, pfeifen, reißen, ringen, saufen, schmelzen, schreiten, schweigen, schwellen, schwinden, schwören, spinnen, stechen, stoßen, streichen, verderben, weichen, wenden, winden |
| C1 | 22 | bewegen, dringen, erlöschen, fechten, gedeihen, genesen, gleiten, klimmen, kneifen, kriechen, melken, preisen, quellen, rinnen, saugen, schleichen, schleifen, schlingen, schwingen, sinnen, sprießen, wringen |
| C2 | 12 | bersten, bleichen, dreschen, flechten, glimmen, hauen, schelten, scheren, speien, stieben, verdrießen, weben |

**Total: 175 verbs.** Stammformen (3.P.Sg., Präteritum, Auxiliary, Partizip) for each verb come straight from the PDF.
