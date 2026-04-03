# A1 Full Goethe Coverage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bring the A1 deck from 71% to 100% Goethe A1 Wortliste coverage with optimal learning order, a new Sentence note type for grammar drilling, and ~530 total notes.

**Architecture:** The deck is a single `notes.csv` (Anki-native TSV) processed by `src/generate.py` into an `.apkg` file. We add a third note type (`Sentence`) alongside `Vocabulary` and `Phrase`, with new HTML templates and CSS. The CSV gets completely reordered and expanded with ~180 new rows.

**Tech Stack:** Python 3.12, genanki, gTTS, Anki TSV format

**Spec:** `docs/superpowers/specs/2026-04-03-a1-full-goethe-coverage-design.md`

---

## File Map

| File | Action | Responsibility |
|---|---|---|
| `src/templates/sentence_front.html` | Create | Front template for Sentence note type |
| `src/templates/sentence_back.html` | Create | Back template for Sentence note type |
| `src/templates/style.css` | Modify | Add grammar-focus and german-sentence styles |
| `src/a1/config.json` | Modify | Add `model_sentence_id` |
| `src/generate.py` | Modify | Parse Sentence rows, create model, build cards |
| `src/a1/notes.csv` | Rewrite | Renumber all topics, add ~180 new rows, add ~35 sentence rows, remove 5 grammar summary rows |

---

### Task 1: Create Sentence card templates and CSS

**Files:**
- Create: `src/templates/sentence_front.html`
- Create: `src/templates/sentence_back.html`
- Modify: `src/templates/style.css:47-67`

- [ ] **Step 1: Create sentence front template**

Create `src/templates/sentence_front.html`:

```html
<div class="topic-tag topic-tag-{{Level}}">{{Topic}}</div>
<div class="grammar-focus">🔑 {{GrammarFocus}}</div>
<div class="german-sentence">{{German}}</div>
{{Audio}}
```

- [ ] **Step 2: Create sentence back template**

Create `src/templates/sentence_back.html`:

```html
{{FrontSide}}
<hr>
<div class="japanese">{{Japanese}}</div>
{{#GrammarNote}}<div class="grammar-note">💡 {{GrammarNote}}</div>{{/GrammarNote}}
```

- [ ] **Step 3: Add CSS styles**

Append to `src/templates/style.css` after the existing `hr` rule (line 67):

```css
.grammar-focus {
  font-size: 13px;
  color: #8e44ad;
  background: #f5eef8;
  padding: 3px 10px;
  border-radius: 12px;
  display: inline-block;
  margin-bottom: 12px;
}
.german-sentence {
  font-size: 26px;
  color: #1a5276;
  margin-bottom: 10px;
  line-height: 1.5;
}
.german-sentence b {
  color: #8e44ad;
  text-decoration: underline;
}
```

- [ ] **Step 4: Commit**

```bash
git add src/templates/sentence_front.html src/templates/sentence_back.html src/templates/style.css
git commit -m "feat: add Sentence note type templates and CSS"
```

---

### Task 2: Update config and generator to support Sentence note type

**Files:**
- Modify: `src/a1/config.json`
- Modify: `src/generate.py:47-80` (read_notes function)
- Modify: `src/generate.py:112-210` (build_deck function)

- [ ] **Step 1: Add model_sentence_id to A1 config**

In `src/a1/config.json`, add after `"model_phrase_id": 1607392320`:

```json
"model_sentence_id": 1607392321
```

Full file becomes:
```json
{
  "level": "A1",
  "deck_id": 2059400110,
  "model_vocab_id": 1607392319,
  "model_phrase_id": 1607392320,
  "model_sentence_id": 1607392321,
  "name": "ドイツ語 A1 - Deutsch für Japanischsprachige",
  "description": "ドイツ語A1レベルの語彙・フレーズ・文法（日本語話者向け）音声付き\nDeutsch A1 Wortschatz & Phrasen für japanische Muttersprachler mit Audio\n\n学習順序に沿って整理されています。",
  "output_filename": "deutsch_a1_japanisch.apkg"
}
```

- [ ] **Step 2: Update read_notes() to parse Sentence rows**

In `src/generate.py`, replace the `read_notes()` function (lines 47-80) with:

```python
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
```

- [ ] **Step 3: Update build_deck() to create Sentence model and cards**

In `src/generate.py`, update `build_deck()`. The changes are:

3a. Update the `read_notes` call (line 123) to unpack three values:

```python
    vocab_rows, phrase_rows, sentence_rows = read_notes(level)
```

3b. After the `phrase_model` definition (after line 154), add the sentence model:

```python
    sentence_model = genanki.Model(
        cfg["model_sentence_id"],
        f"German {level.upper()} Sentences (JP) + Audio",
        fields=[
            {"name": "German"}, {"name": "Japanese"}, {"name": "GrammarFocus"},
            {"name": "GrammarNote"}, {"name": "Topic"}, {"name": "Level"},
            {"name": "Audio"},
        ],
        templates=[
            {"name": "DE → JP", "qfmt": read_template("sentence_front.html"), "afmt": read_template("sentence_back.html")},
        ],
        css=css,
    )
```

3c. After the phrase card loop (after line 201), add the sentence card loop:

```python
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
```

- [ ] **Step 4: Verify the build still works with current data**

Run: `python src/generate.py a1`

Expected: Build succeeds (no Sentence rows in CSV yet, so sentences list is empty). Output should show the same notes/audio counts as before (349 notes, 407 audio).

- [ ] **Step 5: Commit**

```bash
git add src/a1/config.json src/generate.py
git commit -m "feat: add Sentence note type support to generator"
```

---

### Task 3: Rewrite notes.csv — renumber existing topics and add missing vocabulary

This is the largest task. The entire `src/a1/notes.csv` file gets rewritten with:
1. All existing rows renumbered to the new topic order
2. ~180 new Vocabulary/Phrase rows for missing Goethe A1 words
3. ~35 new Sentence rows for grammar drilling
4. 5 old grammar summary rows removed
5. Rows ordered: all topic 1 rows first, then topic 2, etc. Within each topic: Vocabulary → Phrase → Sentence

**Files:**
- Rewrite: `src/a1/notes.csv`

**Important:** Each vocabulary row must include accurate Japanese translations, katakana readings, articles (der/die/das), plural forms, part of speech, example sentences (German + Japanese), and grammar notes where relevant. Each sentence row must include the German sentence with `<b>` tags on the grammar focus element, the grammar focus label, Japanese translation, clean TTS text, and grammar explanation.

**Reference for required words:** The Goethe A1 Wortliste gap analysis identified 194 missing words. The spec at `docs/superpowers/specs/2026-04-03-a1-full-goethe-coverage-design.md` Section 5 lists which words go in which topic.

- [ ] **Step 1: Write the complete notes.csv**

Rewrite `src/a1/notes.csv` with all content. The file must start with the 5 Anki directive lines:

```
#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:14
```

Then all data rows in topic order (1→26), with card types within each topic ordered as Vocabulary → Phrase → Sentence.

**Topic mapping (old → new number):**

| Old | New | Topic |
|---|---|---|
| (Phrase) 1. あいさつ | 1 | あいさつ |
| (Phrase) 2. 自己紹介 | 2 | 自己紹介 |
| (Phrase) 3. 数字 | 3 | 数字 |
| 4. 基本動詞 | 4 | 基本動詞 |
| 5. 人称代名詞 | 5 | 人称代名詞 |
| 16. 疑問詞 | 6 | 疑問詞 |
| 19. 否定表現 | 7 | 否定表現 |
| 6. 家族 | 8 | 家族 |
| 20. 所有冠詞 | 9 | 所有冠詞 |
| (new) | 10 | 職業 |
| 7. 食べ物・飲み物 | 11 | 食べ物・飲み物 |
| 8. 形容詞 | 12 | 形容詞・副詞 |
| (new) | 13 | 接続詞・小さい言葉 |
| 9. 時間・曜日・月 | 14 | 時間・曜日・月 |
| 12. 日常生活 | 15 | 日常生活 |
| (new) | 16 | 住居・家具 |
| 10. 場所・方向 | 17 | 場所・方向 |
| 13. 買い物 | 18 | 買い物・服 |
| 11. 色 | 19 | 色 |
| 17. 前置詞 | 20 | 前置詞 |
| (new) | 21 | 趣味・自由時間 |
| 14. 天気 | 22 | 天気 |
| 15. 体・健康 | 23 | 体・健康 |
| (new) | 24 | 旅行・交通 |
| 21. 重要名詞 | 25 | 重要名詞 |
| 18. 重要フレーズ | 26 | 重要フレーズ |
| 文法ポイント | REMOVED | (replaced by distributed Sentence cards) |

For each row, update three columns:
- Column 2 (deck): `ドイツ語 A1::<new#>. <topic name>`
- Column 12 (topic): `<new#>. <topic name>`
- Column 14 (tag): `<new#>._<topic_name_underscored>`

**New vocabulary rows** must follow the exact same TSV column format as existing Vocabulary rows:
```
Vocabulary	ドイツ語 A1::<#>. <topic>	<german>	<article>	<plural>	<japanese>	<reading>	<pos>	<example_de>	<example_jp>	<grammar_note>	<#>. <topic>		<#>._<topic_tag>
```

**New sentence rows** must follow this TSV column format:
```
Sentence	ドイツ語 A1::<#>. <topic>	<german_with_b_tags>	<grammar_focus>		<japanese>			<clean_german_for_tts>		<grammar_note>	<#>. <topic>		<#>._<topic_tag>
```

**Words to add per topic** (from spec Section 5 + full gap analysis):

**4. 基本動詞:** heißen, helfen, geben, sehen, hören, nehmen, finden, sagen, wissen, kennen, sollen, werden, laufen, halten, bringen, fragen, suchen, warten, treffen, stehen, sitzen, liegen, legen, stellen, öffnen, schließen, fehlen, gehören

**10. 職業:** Lehrer, Student, Schüler, Chef, Kollege, Kunde, Beamte, Verkäufer, Hausfrau, Job, Stelle, Firma (move Beruf and Arbeit from 重要名詞)

**11. 食べ物・飲み物:** Banane, Birne, Tomate, Salz, Öl, Hähnchen, Schinken, Getränk, Flasche, Glas, Speisekarte, kosten, schmecken, bestellen

**12. 形容詞・副詞:** böse, kaputt, kurz, lang, laut, leise, ruhig, hoch, hell, schwer, leicht, frei, wichtig, lustig, ledig, verheiratet, normal, einfach, glücklich, bekannt

**13. 接続詞・小さい言葉:** aber, also, auch, dann, denn, noch, nur, schon, sehr, so, und, oder, bis, seit, da, mehr, wenig, viel, gern(e), sofort, bald, gleich, zusammen, allein, man, bisschen

**15. 日常生活:** Frühstück, Hausaufgabe, Pause

**16. 住居・家具:** Bad, Bett, Küche, Möbel, Sofa, Schrank, Schlüssel, Treppe, Stock, Balkon, Garten, Herd, Kühlschrank, Miete, Toilette

**17. 場所・方向:** Ecke, Eingang, Ausgang, Haltestelle, oben, unten, hinten, weit

**18. 買い物・服:** Kasse, Schuh, Jacke, Kleidung, Tasche, Größe, günstig, Angebot, bezahlen, gefallen

**21. 趣味・自由時間:** schwimmen, Schwimmbad, tanzen, wandern, Fußball, lachen, Lied, Kino, Disco, Foto, Verein, Freizeit, Sport, Hobby

**22. 天気:** Grad, scheinen (verb form), regnen (verb form)

**23. 体・健康:** Bein, Arm, Haar, Doktor, Praxis, Termin

**24. 旅行・交通:** Fahrkarte, Fahrrad, Flugzeug, Taxi, S-Bahn, Hotel, Koffer, Gepäck, Reise, Pass, Zoll, Ausflug, Autobahn, Gleis, Bahnsteig, Rezeption, reisen, fliegen, telefonieren, reparieren

**25. 重要名詞:** Bild, Formular, Nummer, Papier, Ausweis, Party, Geburtstag, Hochzeit, Geschenk (remove items redistributed to other topics)

**26. 重要フレーズ:** besuchen, empfehlen, schicken (add as phrase-style entries)

**Sentence cards to add (~35)** distributed as specified in the spec:

Topic 4 (基本動詞) — 9 sentences:
- Regular conjugation: "Ich **lerne** Deutsch." / "Du **lernst** Deutsch." / "Er **lernt** Deutsch."
- Stem-changing: "Er **fährt** nach Berlin." / "Sie **liest** ein Buch." / "Er **spricht** Deutsch."
- Modal verbs: "Ich **kann** Deutsch **sprechen**." / "Du **musst** um 8 Uhr **aufstehen**." / "Ich **möchte** einen Kaffee **bestellen**."

Topic 6 (疑問詞) — 3 sentences:
- W-questions: "**Woher** kommst du?" / "**Was** kostet das?" / "**Wann** fängt der Kurs an?"

Topic 7 (否定表現) — 3 sentences:
- "Ich trinke **keinen** Kaffee." / "Das ist **nicht** richtig." / "Ich habe **nichts** verstanden."

Topic 9 (所有冠詞) — 3 sentences:
- "Das ist **mein** Bruder." / "Wo ist **deine** Tasche?" / "**Sein** Auto ist neu."

Topic 11 (食べ物) — 4 sentences (Akkusativ):
- "Ich kaufe **den** Kuchen." / "Er trinkt **einen** Kaffee." / "Sie isst **das** Brot." / "Wir brauchen **die** Kartoffeln."

Topic 13 (接続詞) — 3 sentences (V2 + connectors):
- "**Morgen** lerne **ich** Deutsch." / "Ich komme nicht, **denn** ich bin krank." / "Er hat Zeit, **also** muss er helfen."

Topic 14 (時間) — 3 sentences:
- "**Am** Montag gehe ich schwimmen." / "**Im** Januar ist es kalt." / "**Um** 8 Uhr fängt die Schule an."

Topic 15 (日常生活) — 3 sentences (separable verbs):
- "Ich **stehe** um 7 Uhr **auf**." / "Er **kauft** im Supermarkt **ein**." / "Ich muss jetzt **aufstehen**."

Topic 20 (前置詞) — 4 sentences (Dat/Akk):
- "Ich bin **in der** Schule." / "Ich gehe **in die** Schule." / "Er fährt **mit dem** Bus." / "Das Buch liegt **auf dem** Tisch."

- [ ] **Step 2: Verify the build works**

Run: `python src/generate.py a1`

Expected: Build succeeds. Output should show ~530 notes, increased audio count, new topics listed.

- [ ] **Step 3: Verify A2 is unaffected**

Run: `python src/generate.py a2`

Expected: Build succeeds with same output as before (406 notes).

- [ ] **Step 4: Verify total card count and topic coverage**

Run: `python -c "import csv; lines=[l for l in open('src/a1/notes.csv') if not l.startswith('#')]; print(f'Total rows: {len(lines)}'); types={}; [types.__setitem__(l.split('\t')[0], types.get(l.split('\t')[0],0)+1) for l in lines]; print(types)"`

Expected: Total rows ~530, with Vocabulary ~350+, Phrase ~110+, Sentence ~35.

- [ ] **Step 5: Commit**

```bash
git add src/a1/notes.csv
git commit -m "feat: rewrite A1 deck with 100% Goethe coverage, new topic order, and grammar sentences"
```

---

### Task 4: Build and verify the final deck

**Files:**
- None modified — verification only

- [ ] **Step 1: Clean and rebuild both decks**

Run: `make clean && make all`

Expected: Both A1 and A2 decks build successfully.

- [ ] **Step 2: Verify A1 deck stats**

Check the build output for A1:
- Notes count should be ~530
- Audio count should be higher than 407 (new TTS files generated)
- All 26 topics should be listed in order
- File size should be larger than 3.9 MB

- [ ] **Step 3: Verify A2 deck is unchanged**

Check the build output for A2:
- Notes: 406 (unchanged)
- Audio: 458 (unchanged)

- [ ] **Step 4: Run gap analysis to confirm Goethe coverage**

Run the gap analysis script to verify all 194 previously missing words are now present:

```bash
python3 -c "
import csv
deck_words = set()
with open('src/a1/notes.csv', 'r', encoding='utf-8') as f:
    for line in f:
        if line.startswith('#'): continue
        parts = line.strip().split('\t')
        if len(parts) >= 3 and parts[0] in ('Vocabulary', 'Phrase', 'Sentence'):
            deck_words.add(parts[2].strip().lower().replace('<b>','').replace('</b>',''))
print(f'Unique German entries: {len(deck_words)}')
# Spot-check previously missing critical words
critical = ['geben', 'nehmen', 'helfen', 'sehen', 'hören', 'wissen', 'aber', 'auch', 'noch', 'sehr', 'küche', 'bett', 'jacke', 'schwimmen', 'taxi', 'fahrkarte']
missing = [w for w in critical if not any(w in dw for dw in deck_words)]
if missing:
    print(f'STILL MISSING: {missing}')
else:
    print('All critical words present!')
"
```

Expected: All critical words present, unique entries ~500+.

- [ ] **Step 5: Commit the generated audio and output**

The new TTS audio files in `src/a1/media/` need to be committed:

```bash
git add src/a1/media/
git commit -m "feat: add TTS audio for new A1 vocabulary and sentence cards"
```

- [ ] **Step 6: Final commit with docs**

```bash
git add docs/
git commit -m "docs: add A1 Goethe coverage design spec and implementation plan"
```
