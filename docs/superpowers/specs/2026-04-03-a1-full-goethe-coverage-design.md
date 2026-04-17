# A1 Deck: Full Goethe Coverage Redesign

## Problem

The A1 deck has 349 notes covering 71% of the official Goethe-Institut A1 Wortliste (~650 headwords). 194 words are missing. Sub-deck ordering is suboptimal (question words at #16, negation at #19, possessives at #20). Grammar is only shown as passive footnotes on vocabulary cards — never actively tested. Five dense grammar summary cards at the end are walls of text, not effective as flashcards.

## Goals

1. **100% Goethe A1 vocabulary coverage** — add all 194 missing words
2. **Optimal learning order** — renumber sub-decks for communicative progression
3. **Active grammar testing** — new `Sentence` note type with highlighted grammar focus
4. **Proper topic coverage** — add missing thematic categories (professions, home/furniture, hobbies, travel, connectors)

## Reference

- Official Goethe A1 Wortliste: https://www.goethe.de/pro/relaunch/prf/de/A1_SD1_Wortliste_02.pdf
- Local PDF copy: /tmp/goethe_a1_v1.pdf

---

## 1. New Topic Structure & Learning Order

All sub-decks are renumbered. Deck path format: `ドイツ語 A1::<number>. <topic name>`

| # | Topic | Card Types | Status | Est. Cards |
|---|---|---|---|---|
| 1 | あいさつ (Greetings) | Phrase | Exists | ~15 |
| 2 | 自己紹介 (Self-introduction) | Phrase | Exists | ~14 |
| 3 | 数字 (Numbers) | Phrase | Exists | ~31 |
| 4 | 基本動詞 (Basic verbs) | Vocab+Sentence | Exists + expand | ~38 |
| 5 | 人称代名詞 (Pronouns) | Vocab | Exists | ~10 |
| 6 | 疑問詞 (Question words) | Vocab+Sentence | Was #16, moved | ~14 |
| 7 | 否定表現 (Negation) | Vocab+Sentence | Was #19, moved | ~7 |
| 8 | 家族 (Family) | Vocab | Was #6 | ~15 |
| 9 | 所有冠詞 (Possessives) | Vocab+Sentence | Was #20, moved | ~11 |
| 10 | 職業 (Professions) | Vocab | **New** | ~12 |
| 11 | 食べ物・飲み物 (Food & drinks) | Vocab+Sentence | Exists + expand | ~28 |
| 12 | 形容詞・副詞 (Adj. & adverbs) | Vocab | Exists + expand | ~30 |
| 13 | 接続詞・小さい言葉 (Connectors) | Vocab+Sentence | **New** | ~23 |
| 14 | 時間・曜日・月 (Time) | Vocab+Phrase+Sentence | Exists | ~36 |
| 15 | 日常生活 (Daily life) | Vocab+Sentence | Exists + expand | ~18 |
| 16 | 住居・家具 (Home & furniture) | Vocab | **New** | ~15 |
| 17 | 場所・方向 (Places & directions) | Vocab+Phrase | Exists + expand | ~25 |
| 18 | 買い物・服 (Shopping & clothing) | Vocab+Phrase+Sentence | Exists + expand | ~20 |
| 19 | 色 (Colors) | Vocab | Exists | ~11 |
| 20 | 前置詞 (Prepositions) | Vocab+Sentence | Exists | ~14 |
| 21 | 趣味・自由時間 (Hobbies) | Vocab | **New** | ~12 |
| 22 | 天気 (Weather) | Vocab+Phrase | Exists + expand | ~14 |
| 23 | 体・健康 (Body & health) | Vocab+Phrase | Exists + expand | ~18 |
| 24 | 旅行・交通 (Travel) | Vocab | **New** | ~15 |
| 25 | 重要名詞 (Important nouns) | Vocab | Exists (trimmed) | ~20 |
| 26 | 重要フレーズ (Important phrases) | Phrase | Exists | ~18 |

**Estimated total: ~530 notes** (up from 349).

### Ordering rationale

- Topics 1-3 (greetings, self-intro, numbers): Immediate survival phrases. Learner can communicate on day 1.
- Topics 4-5 (verbs, pronouns): Core building blocks for sentences.
- Topics 6-7 (question words, negation): Moved much earlier — needed for even basic questions and "I don't understand."
- Topics 8-9 (family, possessives): Natural pair — "mein Vater", "deine Schwester."
- Topics 10-13 (professions, food, adjectives, connectors): Expanding expression — describing self, others, things.
- Topics 14-18 (time, daily life, home, places, shopping): Practical daily situations.
- Topics 19-21 (colors, prepositions, hobbies): Supplementary vocabulary.
- Topics 22-24 (weather, health, travel): Situational topics.
- Topics 25-26 (catch-all nouns and phrases): Reference / supplementary.

### Removed

- `文法ポイント` sub-deck (5 dense summary cards) — replaced by distributed Sentence cards.

---

## 2. New `Sentence` Note Type

### Purpose

Grammar-in-context cards that actively test understanding of specific grammar patterns. Each card focuses on ONE grammar point in a natural sentence.

### Fields

| Field | Purpose | Example |
|---|---|---|
| German | Full sentence with `<b>` tags on grammar focus element | `Ich kaufe <b>den</b> Kuchen.` |
| Japanese | Translation | `私はケーキを買います。` |
| GrammarFocus | Short grammar label (shown on front as badge) | `男性4格: der→den` |
| GrammarNote | Detailed explanation (shown on back) | `男性名詞は4格（目的語）でder→denに変わる。` |
| Topic | Sub-deck topic name | `11. 食べ物・飲み物` |
| Level | Deck level | `a1` |
| Audio | TTS of full sentence | `[sound:de_a1_xxx.mp3]` |

### Card template

**Front:**
- Topic tag (blue pill, same as other cards)
- Grammar focus badge (purple pill: `🔑 男性4格: der→den`)
- German sentence with bold/colored highlight on grammar element
- Audio plays automatically

**Back:**
- FrontSide
- hr
- Japanese translation
- Grammar explanation (purple box, same style as existing `.grammar-note`)

**One direction only:** DE→JP.

### Visual styling (additions to style.css)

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

### Distribution (~35 sentence cards)

| Grammar Point | Home Topic | Cards |
|---|---|---|
| Regular verb conjugation | 4. 基本動詞 | 3 |
| Stem-changing verbs (a→ä, e→i) | 4. 基本動詞 | 3 |
| Modal verbs + infinitive at end | 4. 基本動詞 | 3 |
| Question formation (W-Frage) | 6. 疑問詞 | 3 |
| Negation nicht/kein in context | 7. 否定表現 | 3 |
| Possessives in context | 9. 所有冠詞 | 3 |
| Accusative case (4格) | 11. 食べ物 or 18. 買い物 | 4 |
| V2 word order / connectors | 13. 接続詞 | 3 |
| Time expressions (am/im/um) | 14. 時間 | 3 |
| Separable verbs | 15. 日常生活 | 3 |
| Prepositions + Dat/Akk | 20. 前置詞 | 4 |

---

## 3. Code Changes

### `src/generate.py`

**`read_notes()` function:**
- Add parsing for `Sentence` notetype rows
- Return triple: `(vocab_rows, phrase_rows, sentence_rows)`
- Sentence row dict fields: `german`, `grammar_focus`, `japanese`, `grammar_note`, `topic`, `tts_text` (clean German without HTML, read from column 9)

**`build_deck()` function:**
- Read `model_sentence_id` from config
- Create `sentence_model` with 7 fields: German, Japanese, GrammarFocus, GrammarNote, Topic, Level, Audio
- One template: `sentence_front.html` / `sentence_back.html`
- Loop over sentence rows: generate TTS from `tts_text` field, add note to deck

### `src/a1/config.json`

Add:
```json
"model_sentence_id": 1607392321
```

### New template files

- `src/templates/sentence_front.html`
- `src/templates/sentence_back.html`

### `src/templates/style.css`

Add `.grammar-focus`, `.german-sentence`, `.german-sentence b` styles as specified in Section 2.

### No changes to

- `Makefile`
- `requirements.txt`
- `.github/workflows/release.yml`
- A2 deck (separate scope)

---

## 4. `notes.csv` Format

### Existing directives (unchanged)

```
#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:14
```

### Column mapping for Sentence rows

| Col | Content |
|---|---|
| 1 | `Sentence` (notetype) |
| 2 | Deck path, e.g. `ドイツ語 A1::4. 基本動詞` |
| 3 | German sentence with `<b>` HTML tags |
| 4 | GrammarFocus label |
| 5 | (empty) |
| 6 | Japanese translation |
| 7 | (empty) |
| 8 | (empty) |
| 9 | Clean German for TTS (no HTML) |
| 10 | (empty) |
| 11 | GrammarNote explanation |
| 12 | Topic name |
| 13 | (empty) |
| 14 | Tag |

### Row ordering in CSV

All rows for topic 1 first, then topic 2, etc. Within each topic: Vocabulary → Phrase → Sentence. This controls new-card introduction order in Anki — learner sees vocabulary, then phrases using that vocabulary, then grammar sentences testing patterns from that vocabulary.

### Changes to existing rows

- All deck paths (column 2), topic names (column 12), and tags (column 14) renumbered to match new topic structure
- ~194 new Vocabulary/Phrase rows added for missing Goethe words
- ~35 new Sentence rows added for grammar
- 5 grammar summary Phrase rows (`文法ポイント`) removed

---

## 5. Missing Goethe A1 Words to Add

194 words organized by target topic. Key additions per topic:

**4. 基本動詞 (expand):** heißen, helfen, geben, sehen, hören, nehmen, finden, sagen, wissen, kennen, sollen, werden, laufen, halten, bringen, fragen, suchen, warten, treffen, stehen, sitzen, liegen, legen, stellen, öffnen, schließen, fehlen, gehören

Note: context-specific verbs go to their thematic topics instead: bestellen/bezahlen → 18. 買い物, reparieren/telefonieren → 24. 旅行, kosten/gefallen/schmecken/empfehlen → 11. 食べ物 or 18. 買い物, besuchen/schicken → 26. 重要フレーズ

**10. 職業 (new):** Lehrer, Student, Schüler, Chef, Kollege, Kunde, Beamte, Verkäufer, Hausfrau/Hausmann, Job, Stelle, Firma, Beruf (move from #21)

**11. 食べ物・飲み物 (expand):** Banane, Birne, Tomate, Salz, Öl, Hähnchen, Schinken, Getränk, Flasche, Glas, Speisekarte

**12. 形容詞・副詞 (expand):** böse, kaputt, kurz, lang, laut, leise, ruhig, hoch, hell, schwer, leicht, frei, wichtig, lustig, ledig, verheiratet, normal, einfach, besetzt, glücklich, bekannt

**13. 接続詞・小さい言葉 (new):** aber, also, auch, dann, denn, noch, nur, schon, sehr, so, und, oder, bis, seit, da, mehr, wenig, viel, gern(e), sofort, bald, gleich, zusammen, allein, man, bisschen

**15. 日常生活 (expand):** Frühstück, Hausaufgabe, Hobby, Sport, Pause

**16. 住居・家具 (new):** Bad, Bett, Küche, Möbel, Sofa, Schrank, Schlüssel, Treppe, Stock, Balkon, Garten, Herd, Kühlschrank, Miete, Toilette

**17. 場所・方向 (expand):** Ecke, Eingang, Ausgang, Haltestelle, oben, unten, hinten, weit

**18. 買い物・服 (expand):** Kasse, Schuh, Jacke, Kleidung, Tasche, Größe, günstig, Angebot

**21. 趣味・自由時間 (new):** schwimmen, Schwimmbad, tanzen, wandern, Fußball, lachen, Lied, Kino, Disco, Foto, Verein, Freizeit

**22. 天気 (expand):** Grad, scheinen, regnen (verb form)

**23. 体・健康 (expand):** Bein, Arm, Haar, Doktor, Praxis, Termin

**24. 旅行・交通 (new):** Fahrkarte, Fahrrad, Flugzeug, Taxi, S-Bahn, Hotel, Koffer, Gepäck, Reise, Pass, Zoll, Ausflug, Autobahn, Gleis, Bahnsteig, Rezeption

**25. 重要名詞 (adjust):** keep items not redistributed, add: Bild, Formular, Nummer, Papier, Ausweis, Schluss, Foto, Party, Geburtstag, Hochzeit, Geschenk

Remaining words distributed to their natural topics per Goethe thematic categories.

---

## 6. Success Criteria

1. All ~650 Goethe A1 headwords present in the deck
2. `make a1` builds successfully with no errors
3. Sub-deck numbering follows the new 1-26 order
4. Sentence cards render with grammar focus badge and highlighted text
5. All new words have TTS audio generated
6. Existing A2 deck is unaffected
