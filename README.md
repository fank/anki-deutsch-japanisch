# 🇩🇪🇯🇵 Anki Deutsch für Japanischsprachige

**ドイツ語学習用Ankiデッキ（日本語話者向け）— German Anki Decks for Japanese Speakers**

Comprehensive Anki flashcard decks for learning German from A1 to B2, specifically designed for native Japanese speakers. All cards include German audio pronunciation.

## 📥 Download

Grab the pre-built `.apkg` files from the [Releases](../../releases) page and import them into Anki.

## 📦 Decks

### A1 — 初級 (Anfänger) · 349 notes · 550+ cards

| # | Topic | 内容 |
|---|-------|------|
| 1 | あいさつ | Greetings & basic phrases |
| 2 | 自己紹介 | Self-introduction |
| 3 | 数字 | Numbers 0–1000 |
| 4 | 基本動詞 | Core verbs & modal verbs |
| 5 | 人称代名詞 | Personal pronouns |
| 6 | 家族 | Family |
| 7 | 食べ物・飲み物 | Food & drink |
| 8 | 形容詞 | Basic adjectives |
| 9 | 時間・曜日・月 | Time, days, months |
| 10 | 場所・方向 | Places & directions |
| 11 | 色 | Colors |
| 12 | 日常生活 | Daily routines & separable verbs |
| 13 | 買い物 | Shopping phrases |
| 14 | 天気 | Weather |
| 15 | 体・健康 | Body & health |
| 16 | 疑問詞 | W-questions |
| 17 | 前置詞 | Prepositions with case info |
| 18 | 重要フレーズ | Essential phrases |
| 19 | 否定表現 | Negation (nicht/kein) |
| 20 | 所有冠詞 | Possessive articles |
| 21 | 重要名詞 | Core nouns + grammar summary |

### A2 — 初中級 (Grundstufe) · 406 notes · 600+ cards

| # | Topic | 内容 |
|---|-------|------|
| 1 | 現在完了形 | Perfekt (haben/sein + past participle) |
| 2 | 過去形 | Präteritum (sein/haben/modals) |
| 3 | 接続詞・副文 | Subordinate clauses (weil, dass, wenn, ob…) |
| 4 | 再帰動詞 | Reflexive verbs |
| 5 | 比較級・最上級 | Comparatives & superlatives |
| 6 | 3格（与格） | Dative case & dative verbs |
| 7 | 旅行・交通 | Travel & transport |
| 8 | 仕事・職業 | Work & professions |
| 9 | 住居 | Housing & furniture |
| 10 | 服・買い物 | Clothing & shopping |
| 11 | 健康・医者 | Health & doctor visits |
| 12 | 趣味・余暇 | Hobbies & leisure |
| 13 | 感情・性格 | Feelings & personality |
| 14 | 教育 | Education |
| 15 | メディア・通信 | Media & communication |
| 16 | 自然・環境 | Nature & environment |
| 17 | 重要動詞 | Essential A2 verbs |
| 18 | zu不定詞・受動態 | Infinitive clauses & passive voice |
| 19 | お祝い・行事 | Celebrations & holidays |
| 20 | フォーマルな表現 | Formal writing & letters |
| 21 | 形容詞・副詞 | A2 adjectives & adverbs |
| 22 | 文法ポイント | Grammar summary cards |

### B1 — 中級 (Mittelstufe) · 1,834 notes · 3,600+ cards

The official **Goethe-Zertifikat B1 Wortliste**, fetched from the DWDS API. All German words, articles (for nouns), and part-of-speech tags are populated from the official source.

| Type | Count |
|------|-------|
| 名詞 (Substantive) | 1,032 |
| 動詞 (Verben) | 393 |
| 形容詞 (Adjektive) | 225 |
| 副詞 (Adverbien) | 69 |
| その他 | 115 |

**Note:** Japanese translations, readings, and example sentences are ready to be filled in — see the workflow below.

Source: [DWDS — Wortschatz Goethe-Zertifikat B1](https://www.dwds.de/lemma/wortschatz-goethe-zertifikat/B1)

### B2 — 中上級 (Obere Mittelstufe) · 1,809 notes · 3,552 cards

An exam-oriented B2 deck for adults preparing for **telc Deutsch B2** (primary) or the **Goethe-Zertifikat B2**: 1,743 vocabulary notes (two cards each, DE→JP and JP→DE) and 66 fixed expressions (one card each). Every note has German audio.

The vocabulary was chosen for what the exams ask learners to do. The public model tests ([telc Deutsch B2 Übungstest 1](https://www.telc.net/sprachpruefungen/zertifikatspruefung/deutsch/telc-deutsch-b2/), [Goethe-Zertifikat B2 Modellsatz Erwachsene](https://www.goethe.de/ins/de/de/prf/prf/gzb2/ue9.html)) were used only as a reference for task types and topics. No exam or textbook text is copied, and all examples are original. Selection rules:

- **Understanding the exam**: instruction and question words, and connectors and discourse markers (contrast, cause, sequence, conclusion) that make long listening and reading texts easier to follow.
- **Producing language**: reusable frames for giving an opinion, weighing pros and cons, responding to others, making and negotiating suggestions, structuring a short talk, and writing semi-formal letters (requests and complaints).
- **General topics** with broadly useful words (*ein Attest vorlegen*, *einen Antrag stellen*); narrow professional terms are left out.
- **No repetition of A1–B1**: a headword from the A1–B1 decks appears only when it teaches a distinct meaning, e.g. *laut* (according to) or *abnehmen* (decrease, in statistics). These are listed with their reason in `src/b2/overlap_allowed.tsv`.

Each note is tagged with its topic and with `B2_exam`.

| Topic | Notes |
|-------|-------|
| 01 試験の指示・設問 (exam instructions) | 73 |
| 02 論理展開・談話標識 (connectors, discourse markers) | 108 |
| 03 意見・賛否 (opinions, pros and cons) | 102 |
| 04 提案・計画・合意 (suggestions, planning) | 88 |
| 05 発表・経験を語る (talks, experiences) | 73 |
| 06 手紙・メール (letters, emails) | 95 |
| 07 名詞動詞結合 (Nomen-Verb-Verbindungen) | 87 |
| 08 前置詞と結びつく動詞・形容詞 (fixed prepositions) | 88 |
| 09 教育・学習 (education) | 83 |
| 10 仕事・職業 (work) | 112 |
| 11 住居・生活 (housing) | 88 |
| 12 健康・医療 (health) | 110 |
| 13 メディア・コミュニケーション (media) | 105 |
| 14 テクノロジー・デジタル (technology) | 56 |
| 15 環境・自然 (environment) | 91 |
| 16 社会・共生 (society) | 85 |
| 17 消費・サービス・お金 (consumers, money) | 84 |
| 18 行政・手続き (authorities, forms) | 61 |
| 19 旅行・交通・余暇・文化 (travel, leisure, culture) | 61 |
| 20 ニュース・統計・変化 (news, statistics) | 84 |
| 21 汎用語彙 (general vocabulary) | 75 |

#### Updating from an earlier B2 deck

Earlier releases shipped a different B2 word list. Importing this deck over it keeps the review history of the 144 words that both decks teach with the same meaning: those notes are updated in place. The remaining notes of the earlier deck are not removed by the import. To delete them:

1. Import `deutsch_b2_japanisch.apkg` as usual (File → Import, default options).
2. Open the Browser and search `"note:German B2*" -tag:B2_exam`. The results are exactly the notes that are no longer part of the deck.
3. Select all results and delete them (Notes → Delete).

### 不規則動詞 — Unregelmäßige Verben · 348 notes · 696 cards · A1–C2

Strong and irregular German verbs grouped by language level, with all principal parts (Infinitive, 3.P.Sg., Präteritum, Perfekt with auxiliary), Japanese meanings, katakana, and present- and perfect-tense example sentences.

| Sub-deck | Count | Scope |
|----------|-------|-------|
| A1 | 37 | Core verbs (sein, haben, gehen, …) |
| A2 | 26 | Extended beginner set (laufen, vergessen, …) |
| B1 | 56 | Intermediate (empfehlen, schlagen, …) |
| B2 | 21 | Upper-intermediate (blasen, verderben, …) |
| C1 | 22 | Advanced (gedeihen, schleichen, …) |
| C2 | 12 | Mastery (dreschen, flechten, …) |

Each verb produces 4 cards: Infinitive → meaning+forms, meaning → Infinitive, Partizip → Infinitive (perfect-form drill), and a Cloze card with the auxiliary + participle hidden inside a sentence.

Source: [deutschlernerblog.de — unregelmäßige und starke Verben nach Sprachniveau](https://deutschlernerblog.de/1100-unregelmaessige-und-starke-deutsche-verben-nach-sprachniveau-a1-c2/).

### Leben in Deutschland — 帰化・定住テスト対策 · 310 notes

「Leben in Deutschland」テストの全310問（連邦300問＋バーデン＝ヴュルテンベルク州10問）。
本番同様の4択形式（公式カタログの出題文・選択肢をそのまま使用、画像問題も収録）、裏面に日本語解説付き。音声なし。

| Sub-deck | Count | Scope |
|----------|-------|-------|
| 01 Allgemein | 300 | 連邦共通の問題 (Fragen 1–300) |
| 02 Baden-Württemberg | 10 | BW州の問題（他州の方はこのサブデッキを削除してください） |

Source: [BAMF — Gesamtfragenkatalog zum Test „Leben in Deutschland"](https://www.bamf.de/)

### 過去形ドリル — Präteritum · 204 notes · A1–C2

Full Präteritum conjugation drill: front shows the infinitive with its Japanese meaning, back shows all six person forms (ich/du/er/wir/ihr/sie) with audio. Covers the 174 strong/irregular verbs from the verbs deck plus 30 common weak verbs as regular-conjugation (-te) pattern examples, grouped into A1–C2 sub-decks.

## 🎴 Card Features

- **Bidirectional vocabulary**: DE→JP (listening) and JP→DE (production)
- **German audio** on every card via TTS
- **Katakana readings** for pronunciation guidance
- **Color-coded articles**: 🔵 der · 🔴 die · 🟢 das
- **Grammar notes** in Japanese (conjugations, case requirements, etc.)
- **Plural forms** for all nouns
- **Example sentences** with Japanese translations
- **Topic tags**: blue for A1, orange for A2

## 🏗️ Project Structure

```
├── src/
│   ├── generate.py          # Build logic: notes.csv + audio → .apkg
│   ├── templates/            # Card HTML templates & CSS
│   ├── a1/
│   │   ├── notes.csv         # A1 card data (Anki-native TSV format)
│   │   ├── config.json       # Deck metadata (IDs, name, description)
│   │   └── media/            # A1 audio files
│   ├── a2/
│   │   ├── notes.csv         # A2 card data
│   │   ├── config.json
│   │   └── media/            # A2 audio files
│   ├── b1/
│   │   ├── notes.csv         # B1 card data (from official Goethe Wortliste)
│   │   ├── config.json
│   │   ├── fetch_b1.py       # Fetches official B1 word list from DWDS
│   │   └── media/            # B1 audio files
│   ├── b2/
│   │   ├── notes.csv         # B2 card data (checked in)
│   │   ├── config.json
│   │   ├── categories.json   # Selection spec: exam task types + topic categories
│   │   ├── select_b2.py      # Candidate lists → deduplicated work batches
│   │   ├── check_batch.py    # Validates a filled work batch
│   │   ├── merge_b2.py       # Batches → notes.csv (overlap check, pinned GUIDs)
│   │   ├── legacy.py         # GUIDs of the earlier B2 deck → legacy_guids.tsv
│   │   ├── overlap_allowed.tsv  # A1–B1 headwords kept for a distinct meaning
│   │   └── media/            # B2 audio files
│   ├── verbs/
│   │   ├── notes.csv         # Irregular verbs data (A1–C2)
│   │   ├── config.json
│   │   └── media/            # Verbs audio files
│   ├── lid/
│   │   ├── notes.csv         # Leben-in-Deutschland questions (310, with JP explanations)
│   │   ├── config.json
│   │   ├── fetch_lid.py      # Fetches official BAMF question catalog PDF + images
│   │   └── media/            # Question images (Wappen, Stimmzettel, …)
│   └── praeteritum/
│       ├── notes.csv         # Präteritum conjugation data (derived, checked in)
│       ├── config.json
│       ├── derive.py         # Derives all person forms from verbs/notes.csv
│       └── media/            # Präteritum audio files
├── Makefile
├── requirements.txt
└── .github/workflows/
    └── release.yml           # CI: tag → build → GitHub Release
```

Card data lives in `notes.csv` — a single tab-separated file per level using Anki's native export format. Editable in any spreadsheet or text editor.

## 🔨 Building from Source

```bash
pip install -r requirements.txt

make all    # Build all decks
make a1     # Build A1 only
make a2     # Build A2 only
make b1     # Build B1 only
make b2     # Build B2 only
make verbs  # Build irregular verbs only
make lid    # Build Leben-in-Deutschland deck only
make praeteritum  # Build Präteritum drill deck only
make fetch-b1   # Re-fetch official B1 word list from DWDS → updates notes.csv
make select-b2  # B2 candidate lists → src/b2/work/ batches
make merge-b2   # Merge filled batches → src/b2/notes.csv
make fetch-lid  # Re-fetch official BAMF question catalog PDF + extract images
```

Output goes to `output/`. Audio files are cached in `src/*/media/` — subsequent builds skip existing audio.

## 🗾 Filling in Japanese Translations for B1

The B1 deck's `notes.csv` is generated from the official Goethe B1 Wortliste via DWDS. The German words, articles, and POS tags are complete, but the Japanese columns are empty. To fill them:

1. Re-fetch the latest official word list:
   ```bash
   make fetch-b1
   ```
2. Fill in these columns in `src/b1/notes.csv`:
   - **japanese** — Japanese translation
   - **reading** — Katakana pronunciation guide
   - **example_de** — German example sentence
   - **example_jp** — Japanese translation of example sentence
3. Build the deck:
   ```bash
   make b1
   ```

This separation keeps the word source authoritative (Goethe-Institut) while allowing translations to be added independently.

## 🗾 Regenerating the B2 Deck

`src/b2/notes.csv` is the checked-in result, so a rebuild needs only `make b2`. To regenerate the content (work files live in the gitignored `src/b2/work/`):

1. For each category in `src/b2/categories.json`, write `src/b2/work/candidates_NN.jsonl` with ranked candidate entries. The format is in `src/b2/select_b2.py`; `python src/b2/select_b2.py --check <file>` validates it.
2. `make select-b2` merges duplicates, drops A1–B1 overlap without a reason, keeps priorities 1–2, attaches matching notes of the earlier deck and writes `input_NN.json` batches.
3. For each batch, write `batch_NN.jsonl` with all card fields (format in `src/b2/check_batch.py`) and validate it with `python src/b2/check_batch.py src/b2/work/batch_*.jsonl`. The current data was drafted by an LLM and reviewed entry by entry by a second model.
4. `make merge-b2 && make b2`, then `python src/b2/merge_b2.py --prune-media` removes audio no longer referenced.

## 📱 Importing

1. Download `.apkg` from [Releases](../../releases) (or build from source)
2. Open Anki → File → Import → select the file
3. All three decks use separate deck IDs — they can be imported simultaneously

## 📄 License

MIT
