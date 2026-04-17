# A2 Full Goethe Coverage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expand the A2 deck from 19% to 100% Goethe A2 coverage by adding 681 missing words, restructuring 26 topics, and adding 50 grammar Sentence cards.

**Architecture:** The only code change is adding `model_sentence_id` to A2's config.json — the generator (`src/generate.py`) already handles Sentence notes conditionally, and the templates/CSS exist from A1. The entire remaining effort is rewriting `src/a2/notes.csv` with restructured existing content + new words + grammar sentences. The CSV is split into 4 content tasks by topic group to keep each task's output manageable.

**Tech Stack:** Python 3, genanki, gTTS, Anki-native TSV format

---

## File Map

| File | Action | Description |
|---|---|---|
| `src/a2/config.json` | Modify | Add `model_sentence_id` |
| `src/a2/notes.csv` | Rewrite | 5 directives + ~910 data rows (26 topics) |

**No changes to:** `src/generate.py`, `src/templates/*`, `src/templates/style.css`, `Makefile`, `requirements.txt`, `.github/workflows/release.yml`, `src/a1/*`

**Reference files (read-only):**
- `/tmp/goethe_a2_text.txt` — Extracted Goethe A2 Wortliste text (~1300 headwords, cumulative A1+A2)
- `src/a1/notes.csv` — Quality reference for CSV format and content style
- `docs/superpowers/specs/2026-04-05-a2-full-goethe-coverage-design.md` — Full design spec

---

## CSV Format Reference

Every content task produces rows in this exact 14-column TSV format.

### Directives (first 5 lines of file, written once in Task 2)

```
#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:14
```

### Vocabulary row

```
Vocabulary	ドイツ語 A2::<N>. <TopicJP>	<German>	<Article>	<Plural>	<Japanese>	<Reading>	<POS>	<ExampleDE>	<ExampleJP>	<GrammarNote>	<N>. <TopicJP>		<N>._<TopicJP_underscored>
```

- Col 1: `Vocabulary`
- Col 2: Deck path `ドイツ語 A2::<N>. <TopicJP>`
- Col 3: German word (base form)
- Col 4: Article (der/die/das for nouns, empty for verbs/adj)
- Col 5: Plural form (for nouns, empty otherwise)
- Col 6: Japanese translation
- Col 7: Katakana reading
- Col 8: Part of speech (名詞, 動詞, 形容詞, 副詞, 再帰動詞, 分離動詞, 比較級, 形容詞/副詞, 動詞（3格支配）)
- Col 9: Example sentence German (optional but preferred)
- Col 10: Example sentence Japanese (if col 9 has content)
- Col 11: Grammar note (optional, for irregular forms, preposition governance, etc.)
- Col 12: Topic name `<N>. <TopicJP>`
- Col 13: (empty)
- Col 14: Tag `<N>._<TopicJP_underscored>` (spaces→underscores, no special chars)

### Phrase row

```
Phrase	ドイツ語 A2::<N>. <TopicJP>	<GermanPhrase>			<Japanese>	<Reading>			<GrammarNote>	<N>. <TopicJP>		<N>._<TopicJP_underscored>
```

- Cols 4, 5, 8, 9 are empty
- Col 3: Full German phrase/sentence
- Col 11: Grammar explanation (important for Phrase cards — this appears on the back)

### Sentence row

```
Sentence	ドイツ語 A2::<N>. <TopicJP>	<GermanWithBTags>	<GrammarFocus>		<Japanese>			<CleanGermanTTS>		<GrammarNote>	<N>. <TopicJP>		<N>._<TopicJP_underscored>
```

- Col 1: `Sentence`
- Col 3: German sentence with `<b>` tags around grammar focus element
- Col 4: Grammar focus label (short, e.g. `現在完了: sein + 過去分詞`)
- Col 5: (empty)
- Col 6: Japanese translation
- Col 7, 8: (empty)
- Col 9: Clean German for TTS (same sentence WITHOUT `<b>` tags)
- Col 10: (empty)
- Col 11: Grammar explanation (detailed, in Japanese)
- Col 12: Topic name
- Col 13: (empty)
- Col 14: Tag

### Row ordering

Within the file: all rows for topic 1 first, then topic 2, etc. Within each topic: Vocabulary → Phrase → Sentence.

---

## Restructuring Map

This maps existing content (old topics) to new topic numbers. The implementer must:
1. Keep all existing rows listed below (update deck path, topic name, and tag to match new numbering)
2. Add new words from the word lists in each task
3. Add Sentence cards where specified

| Old Topic | Old # | Rows | New Topic | New # |
|---|---|---|---|---|
| 現在完了形 | 1 | 17 Phrase | 現在完了形 | 1 |
| 過去形 | 2 | 10 Phrase | 過去形 | 2 |
| 接続詞・副文 | 3 | 14 Phrase | 接続詞・副文 | 3 |
| 再帰動詞 | 4 | 15 Vocab | 再帰動詞 | 4 |
| 仕事・職業 | 8 | 24 Vocab + 5 Phrase | 仕事・職業 | 5 |
| *(new)* | — | — | 日常・時間表現 | 6 |
| *(new)* | — | — | 食べ物・料理 | 7 |
| 住居 | 9 | 22 Vocab + 4 Phrase | 住居・引っ越し | 8 |
| 旅行・交通 | 7 | 20 Vocab + 5 Phrase | 旅行・交通 | 9 |
| 服・買い物 | 10 | 17 Vocab + 6 Phrase | 買い物・服 | 10 |
| 健康・医者 | 11 | 15 Vocab + 6 Phrase | 健康・体 | 11 |
| 趣味・余暇 | 12 | 17 Vocab + 5 Phrase | 趣味・スポーツ | 12 |
| 感情・性格 | 13 | 20 Vocab | 感情・性格 | 13 |
| 教育 | 14 | 15 Vocab + 3 Phrase | 教育・学校 | 14 |
| メディア・通信 | 15 | 13 Vocab + 4 Phrase | メディア・技術 | 15 |
| お祝い・行事 | 19 | 12 Vocab + 5 Phrase | 社会・行事 | 16 |
| *(new)* | — | — | 場所・方向 | 17 |
| 自然・環境 | 16 | 19 Vocab | 自然・天気 | 18 |
| *(new)* | — | — | 届出・手続き | 19 |
| 3格（与格） | 6 | 11 Vocab + 9 Phrase | 3格・前置詞 | 20 |
| 比較級・最上級 | 5 | 12 Vocab + 5 Phrase | 比較級・最上級 | 21 |
| 形容詞・副詞（A2） | 21 | 30 Vocab | 形容詞・副詞 | 22 |
| 重要動詞（A2） | 17 | 20 Vocab | 重要動詞 | 23 |
| zu不定詞・受動態 | 18 | 9 Phrase | zu不定詞・受動態 | 24 |
| *(new from grammar summary)* | — | — | 接続法II | 25 |
| フォーマルな表現 | 20 | 12 Phrase | フォーマルな表現 | 26 |
| 文法ポイント（A2） | — | 5 Phrase | **REMOVED** | — |

---

## Task 1: Enable Sentence note type for A2

**Files:**
- Modify: `src/a2/config.json`

- [ ] **Step 1: Add model_sentence_id to config**

Add `"model_sentence_id": 1607392421` after `model_phrase_id`. The full file should be:

```json
{
  "level": "A2",
  "deck_id": 2059400220,
  "model_vocab_id": 1607392419,
  "model_phrase_id": 1607392420,
  "model_sentence_id": 1607392421,
  "name": "ドイツ語 A2 - Deutsch A2 für Japanischsprachige",
  "description": "ドイツ語A2レベルの語彙・フレーズ・文法（日本語話者向け）音声付き\nDeutsch A2 Wortschatz & Phrasen für japanische Muttersprachler mit Audio\n\nA1修了者向け。学習順序に沿って整理されています。",
  "output_filename": "deutsch_a2_japanisch.apkg"
}
```

- [ ] **Step 2: Verify A2 still builds with existing notes.csv**

Run: `python3 src/generate.py a2`

Expected: Build succeeds. The existing notes.csv has no Sentence rows, so the sentence loop simply doesn't execute. Note count should be ~406.

- [ ] **Step 3: Verify A1 is unaffected**

Run: `python3 src/generate.py a1`

Expected: A1 build succeeds with same note count as before (~567).

- [ ] **Step 4: Commit**

```bash
git add src/a2/config.json
git commit -m "feat(a2): enable Sentence note type for A2 deck"
```

---

## Task 2: Rewrite notes.csv — Topics 1-9

**Files:**
- Rewrite: `src/a2/notes.csv`

This task creates the new notes.csv from scratch with directives and topics 1-9. It produces a partial file — later tasks append topics 10-26.

**IMPORTANT:** Read the existing `src/a2/notes.csv` first to copy all existing rows that belong to topics 1-9 (see restructuring map). Update their deck paths, topic names, and tags to match the new numbering. Then add new words.

Also read `src/a1/notes.csv` as a quality reference for formatting, Japanese translations, katakana readings, and example sentences.

Consult `/tmp/goethe_a2_text.txt` (the Goethe A2 word list) to ensure you include all A2-level words for each topic. Each word in the Goethe list has example sentences — use these as a reference for example_de/example_jp fields.

### Topic 1: 現在完了形 (Perfekt)

**Existing content to keep:** 17 Phrase rows from old "1. 現在完了形" (lines 288-304 of old file). Update deck path to `ドイツ語 A2::1. 現在完了形`, topic to `1. 現在完了形`, tag to `1._現在完了形`.

**New Vocabulary to add (~8):** Partizip, Vergangenheit, gestern, letzte Woche, letztes Jahr, vorgestern, davor, seitdem

**Sentence cards (6):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Ich `<b>`habe`</b>` gestern ein Buch `<b>`gelesen`</b>`. | 現在完了: haben + 過去分詞 | 昨日本を読みました。 | haben + 過去分詞。過去分詞は文末に置く。lesen → gelesen（不規則） | Ich habe gestern ein Buch gelesen. |
| Er `<b>`hat`</b>` das Essen `<b>`gekocht`</b>`. | 現在完了: haben + 過去分詞 | 彼が料理を作りました。 | 規則動詞の過去分詞: ge- + 語幹 + -t。kochen → gekocht | Er hat das Essen gekocht. |
| Sie `<b>`hat`</b>` den Film nicht `<b>`verstanden`</b>`. | 現在完了: 非分離動詞 | 彼女はその映画がわかりませんでした。 | 非分離動詞はge-なし: verstehen → verstanden | Sie hat den Film nicht verstanden. |
| Wir `<b>`sind`</b>` nach Berlin `<b>`gefahren`</b>`. | 現在完了: sein + 過去分詞 | 私たちはベルリンに行きました。 | 移動の動詞はseinを使う: fahren → gefahren | Wir sind nach Berlin gefahren. |
| Er `<b>`ist`</b>` gestern `<b>`angekommen`</b>`. | 現在完了: sein + 分離動詞 | 彼は昨日到着しました。 | 分離動詞の過去分詞: an + ge + kommen = angekommen。移動動詞 → sein | Er ist gestern angekommen. |
| `<b>`Bist`</b>` du schon einmal in Japan `<b>`gewesen`</b>`? | 現在完了: sein → gewesen | 日本に行ったことがある？ | sein自体の現在完了もseinを使う: sein → gewesen | Bist du schon einmal in Japan gewesen? |

### Topic 2: 過去形 (Präteritum)

**Existing content to keep:** 10 Phrase rows from old "2. 過去形" (lines 305-314). Update to `2. 過去形`.

**New Vocabulary to add (~4):** Präteritum (grammar term), damals, früher, einmal

**Sentence cards (4):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Ich `<b>`war`</b>` letztes Jahr in Wien. | 過去形: sein → war | 去年ウィーンにいました。 | seinの過去形: ich war, du warst, er/sie war, wir waren | Ich war letztes Jahr in Wien. |
| Er `<b>`hatte`</b>` keine Lust. | 過去形: haben → hatte | 彼はやる気がなかった。 | habenの過去形: ich hatte, du hattest, er/sie hatte | Er hatte keine Lust. |
| Ich `<b>`musste`</b>` früh `<b>`aufstehen`</b>`. | 過去形: 話法の助動詞 | 早く起きなければならなかった。 | 話法の助動詞は会話でも過去形を使う: müssen → musste | Ich musste früh aufstehen. |
| Als Kind `<b>`wollte`</b>` ich Arzt `<b>`werden`</b>`. | 過去形: wollen → wollte | 子供の頃、医者になりたかった。 | wollen → wollte。会話でも話法の助動詞は過去形が自然 | Als Kind wollte ich Arzt werden. |

### Topic 3: 接続詞・副文 (Conjunctions)

**Existing content to keep:** 14 Phrase rows from old "3. 接続詞・副文" (lines 315-328). Update to `3. 接続詞・副文`.

**New Vocabulary to add (~8):** weil, dass, wenn, ob, obwohl, als, bevor, nachdem, damit, deshalb, trotzdem, außerdem (add only those not already covered as phrase examples; these are the conjunction words themselves as vocabulary cards)

**Sentence cards (9):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Ich lerne Deutsch, `<b>`weil`</b>` ich in Deutschland `<b>`arbeiten will`</b>`. | 副文: weil + 動詞文末 | ドイツで働きたいからドイツ語を勉強しています。 | weil（なぜなら）: 副文では動詞が文末に移動する | Ich lerne Deutsch, weil ich in Deutschland arbeiten will. |
| Ich hoffe, `<b>`dass`</b>` du morgen `<b>`kommen kannst`</b>`. | 副文: dass + 動詞文末 | 明日来られるといいのですが。 | dass（〜ということ）: 話法の助動詞がある場合、助動詞が文末 | Ich hoffe, dass du morgen kommen kannst. |
| `<b>`Wenn`</b>` es morgen `<b>`regnet`</b>`, bleibe ich zu Hause. | 副文: wenn + 倒置 | 明日雨が降ったら家にいます。 | wenn（もし）: 副文が先 → 主文は動詞から始まる（倒置） | Wenn es morgen regnet, bleibe ich zu Hause. |
| Ich weiß nicht, `<b>`ob`</b>` er `<b>`kommt`</b>`. | 副文: ob（間接疑問） | 彼が来るかどうかわかりません。 | ob（〜かどうか）: 間接疑問文を作る従属接続詞 | Ich weiß nicht, ob er kommt. |
| `<b>`Obwohl`</b>` ich müde `<b>`bin`</b>`, gehe ich arbeiten. | 副文: obwohl（譲歩） | 疲れているけれど仕事に行きます。 | obwohl（〜にもかかわらず）: 副文 + 主文の倒置 | Obwohl ich müde bin, gehe ich arbeiten. |
| `<b>`Als`</b>` ich in Berlin `<b>`war`</b>`, habe ich das Museum besucht. | 副文: als（過去の一回） | ベルリンにいた時、美術館を訪れました。 | als（〜した時）: 過去の一回限り。繰り返しにはwennを使う | Als ich in Berlin war, habe ich das Museum besucht. |
| `<b>`Bevor`</b>` ich `<b>`gehe`</b>`, mache ich die Hausaufgaben. | 副文: bevor（〜する前に） | 行く前に宿題をします。 | bevor（〜する前に）: 時間的な従属接続詞 | Bevor ich gehe, mache ich die Hausaufgaben. |
| `<b>`Nachdem`</b>` ich `<b>`gefrühstückt habe`</b>`, gehe ich zur Arbeit. | 副文: nachdem（〜した後に） | 朝食を食べた後、仕事に行きます。 | nachdem（〜した後に）: 副文の時制は主文より一つ前 | Nachdem ich gefrühstückt habe, gehe ich zur Arbeit. |
| Das ist der Mann, `<b>`der`</b>` gestern `<b>`gekommen ist`</b>`. | 関係代名詞: der（男性1格） | あれが昨日来た男性です。 | 関係代名詞: 先行詞の性に一致。関係文内では動詞が文末 | Das ist der Mann, der gestern gekommen ist. |

### Topic 4: 再帰動詞 (Reflexive verbs)

**Existing content to keep:** 15 Vocab rows from old "4. 再帰動詞" (lines 6-19 of old file). Update to `4. 再帰動詞`.

**New Vocabulary to add (~5):** sich anmelden, sich gewöhnen, sich kümmern, sich melden, sich vorbereiten

**Sentence cards (3):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Ich interessiere `<b>`mich`</b>` `<b>`für`</b>` deutsche Kultur. | 再帰動詞 + 前置詞: für + 4格 | ドイツ文化に興味があります。 | sich interessieren für + 4格。再帰代名詞は主語に合わせて変化 | Ich interessiere mich für deutsche Kultur. |
| Er hat `<b>`sich`</b>` `<b>`über`</b>` das Essen beschwert. | 再帰動詞 + 前置詞: über + 4格 | 彼は料理について文句を言った。 | sich beschweren über + 4格。現在完了: hat sich beschwert | Er hat sich über das Essen beschwert. |
| Ich muss `<b>`mich`</b>` `<b>`an`</b>` das Wetter gewöhnen. | 再帰動詞 + 前置詞: an + 4格 | 天候に慣れなければなりません。 | sich gewöhnen an + 4格 = 〜に慣れる | Ich muss mich an das Wetter gewöhnen. |

### Topic 5: 仕事・職業 (Work & professions)

**Existing content to keep:** 24 Vocab rows from old "8. 仕事・職業" (lines 63-86). Update deck path to `ドイツ語 A2::5. 仕事・職業`, topic to `5. 仕事・職業`, tag to `5._仕事・職業`. Also keep 5 Phrase rows (lines 348-352), update similarly.

**New Vocabulary to add (~23):** Bäcker/Bäckerin, Friseur/Friseurin, Journalist/Journalistin, Kellner/Kellnerin, Mechaniker, Polizist/Polizistin, Schauspieler/Schauspielerin, Tierarzt, Zahnarzt, Praktikum, Studium, studieren, kündigen, verdieren, Werkstatt, Abteilung, Arbeitsplatz, Stelle, Job, Beruf, arbeitslos, Arbeitslosigkeit, Arbeitgeber

### Topic 6: 日常・時間表現 (Daily life & time) — NEW

**No existing content.** All new.

**Vocabulary to add (~33):** morgens, mittags, abends, nachts, vorher, nachher, später, damals, plötzlich, endlich, inzwischen, Moment, Sekunde, Alltag, Haushalt, aufräumen, putzen, waschen, bügeln, Wäsche, Müll, übermorgen, vorgestern, neulich, täglich, wöchentlich, regelmäßig, Wecker, pünktlich, Verspätung, stattfinden, dauern, Feierabend

Note: some of these words (Müll, pünktlich) may exist in other old topics. Check and move them here instead of duplicating.

### Topic 7: 食べ物・料理 (Food & cooking) — NEW

**No existing content.** All new.

**Vocabulary to add (~31):** backen, braten, grillen, Gabel, Löffel, Messer, Teller, Tasse, Topf, Pfanne, Zucker, Schokolade, Pizza, Nudel, Eis, Pommes, Soße, Rezept (recipe context), Mahlzeit, Frühstück, Mittagessen, Abendessen, Rechnung, Trinkgeld, vegetarisch, Ernährung, Lebensmittel, Portion, Geschmack, süß, sauer

**Phrases (~4):** Ich hätte gern die Speisekarte. / Die Rechnung, bitte. / Ich bin allergisch gegen ... / Schmeckt es dir?

### Topic 8: 住居・引っ越し (Housing)

**Existing content to keep:** 22 Vocab rows from old "9. 住居" (lines 87-109). Update to `8. 住居・引っ越し`. Also keep 4 Phrase rows (lines 353-356).

**New Vocabulary to add (~20):** Baustelle, einziehen, ausziehen, umziehen, Umzug, Garage, Heizung, Nachbar/Nachbarin, renovieren, Schalter, Strom, Dach, Wand, Boden, Keller, Eingang, Fenster, Tür, Schlüssel, Klingel

### Topic 9: 旅行・交通 (Travel)

**Existing content to keep:** 20 Vocab rows from old "7. 旅行・交通" (lines 43-62). Update to `9. 旅行・交通`. Also keep 5 Phrase rows (lines 343-347).

**New Vocabulary to add (~25):** Abfahrt, Anschluss, Fahrplan, einsteigen, aussteigen, umsteigen, Schiff, Straßenbahn, Tour, Tourist, verpassen, Reisebüro, parken, Parkplatz, Stau, Führerschein, Unfall, Grenze, Ausland, Inland, buchen, Jugendherberge, Campingplatz, Flughafen, Bahnhof

Note: some words (Führerschein, Stadtplan) may already exist in other topics. Move don't duplicate.

- [ ] **Step 1: Read existing A2 notes.csv and A1 notes.csv for reference**

Read the full existing `src/a2/notes.csv` and understand which rows map to topics 1-9. Also read `src/a1/notes.csv` to match the content style and quality.

- [ ] **Step 2: Read Goethe A2 word list for completeness**

Read `/tmp/goethe_a2_text.txt`. For each word in the Goethe list that belongs to topics 1-9, ensure it's included either as an existing row or a new addition.

- [ ] **Step 3: Write notes.csv with directives + topics 1-9**

Create `src/a2/notes.csv` with:
- 5 directive lines
- All rows for topics 1-9 in order
- Within each topic: Vocabulary → Phrase → Sentence
- Every Vocabulary row needs: German, article (nouns), plural (nouns), Japanese, katakana reading, POS, example sentence (German+Japanese preferred), grammar note (if relevant)
- Every Phrase row needs: German phrase, Japanese, katakana reading, grammar explanation
- Every Sentence row needs: German with `<b>` tags, grammar focus label, Japanese, clean TTS text, grammar explanation

Quality standards:
- Japanese translations must be natural, not machine-translated
- Katakana readings must be accurate German pronunciation
- Example sentences should use A2-level vocabulary
- Grammar notes should be concise and helpful for Japanese learners

- [ ] **Step 4: Verify partial build**

Run: `python3 src/generate.py a2`

Expected: Build succeeds. Note count should be approximately 200-350 (topics 1-9 only). Some topics will have 0 rows if they're all in later tasks.

- [ ] **Step 5: Commit**

```bash
git add src/a2/notes.csv
git commit -m "feat(a2): rewrite notes.csv topics 1-9 with Goethe coverage"
```

---

## Task 3: Append notes.csv — Topics 10-18

**Files:**
- Modify: `src/a2/notes.csv` (append to existing content from Task 2)

**IMPORTANT:** Read the current `src/a2/notes.csv` (written by Task 2) and APPEND topics 10-18 after the last row. Do NOT overwrite the existing content. Also read the OLD `src/a2/notes.csv` content from git (or the existing rows you already have context for) to copy existing rows for topics that map here.

### Topic 10: 買い物・服 (Shopping & clothes)

**Existing content to keep:** 17 Vocab from old "10. 服・買い物" + 6 Phrase. Update to `10. 買い物・服`.

**New Vocabulary to add (~18):** Anzug, Bluse, Kaufhaus, Kette, Laden, Mode, Parfüm, Ring, Schere, preiswert, bar, Sonderangebot, umtauschen, Quittung, Kreditkarte, Bargeld, Rabatt, Schaufenster

### Topic 11: 健康・体 (Health & body)

**Existing content to keep:** 15 Vocab from old "11. 健康・医者" + 6 Phrase. Update to `11. 健康・体`.

**New Vocabulary to add (~19):** Hals, Körper, Magen, Schmerz, Gesundheit, erkältet, schwanger, untersuchen, wehtun, Allergie, Blut, Pflaster, Salbe, Fieber, husten, Krankenhaus, Notfall, Apotheke, Arztpraxis

Note: some (Notfall, Tablette) may already exist. Don't duplicate.

### Topic 12: 趣味・スポーツ (Hobbies & sports)

**Existing content to keep:** 17 Vocab from old "12. 趣味・余暇" + 5 Phrase. Update to `12. 趣味・スポーツ`.

**New Vocabulary to add (~25):** Basketball, Gitarre, Klavier, joggen, singen, sammeln, Tennis, Volleyball, Zoo, fotografieren, zeichnen, malen, basteln, Spieler, gewinnen, verlieren, Ergebnis, Publikum, Bühne, Karte (ticket), Eintrittskarte, tanzen, Tanz, Lied, Musik

### Topic 13: 感情・性格 (Emotions & character)

**Existing content to keep:** 20 Vocab from old "13. 感情・性格". Update to `13. 感情・性格`.

**New Vocabulary to add (~15):** Angst, Glück, Lust, Spaß, Traum, ärgern, langweilig, lieben, Liebe, spannend, streiten, sich verlieben, weinen, lachen, wunderbar, Stress, Sorge, mutig, gemütlich

Note: many emotion adjectives already exist (nervös, enttäuscht, stolz, etc.). Add only those not present.

### Topic 14: 教育・学校 (Education)

**Existing content to keep:** 15 Vocab from old "14. 教育" + 3 Phrase. Update to `14. 教育・学校`.

**New Vocabulary to add (~15):** Abitur, Biologie, Chemie, Mathematik, Physik, Religion, Kunst, Geschichte, Klasse, Direktor, Stundenplan, Semester, Vorlesung, Universität, Bibliothek, bestehen, durchfallen, Nachhilfe, Note (grade)

### Topic 15: メディア・技術 (Media & tech)

**Existing content to keep:** 13 Vocab from old "15. メディア・通信" + 4 Phrase. Update to `15. メディア・技術`.

Note: Some old "15. メディア・通信" rows (Formular, Unterschrift, Antrag, Dokument, Ausweis, Führerschein, Bescheinigung) are actually admin/official topics. **Move these to Topic 19 (届出・手続き) instead.**

**Remaining existing Vocab after moves (~6):** Internet, E-Mail, Nachricht, Anruf, Telefonnummer, Adresse

**New Vocabulary to add (~24):** Blog, chatten, Datei, Drucker, Homepage, Kamera, Laptop, Tablet, speichern, surfen, herunterladen, löschen, Programm, Sendung, Nachrichten (news), Zeitschrift, Werbung, Artikel, Bericht, Information, Passwort, Bildschirm, Tastatur, drucken

### Topic 16: 社会・行事 (Social & events)

**Existing content to keep:** 12 Vocab from old "19. お祝い・行事" + 5 Phrase. Update to `16. 社会・行事`.

**New Vocabulary to add (~12):** Cousin, Cousine, Enkel/Enkelin, Geschwister, Onkel, Tante, Mitglied, Kultur, Gesellschaft, Jugend, Erwachsene, Rentner/Rentnerin

Note: Some existing vocab (Verein, Mitglied) may be in old "12. 趣味" — move to 16 if more appropriate, or keep in 12 if the context fits better.

### Topic 17: 場所・方向 (Places & directions) — NEW

**No existing content.** All new.

**Vocabulary to add (~21):** Ampel, Brücke, Kreuzung, Norden, Süden, Osten, Westen, Nähe, Platz, Weg, Zentrum, gegenüber, entlang, geradeaus, abbiegen, Gegend, Umgebung, Parkhaus, Stadion, Hafen, Ecke

**Phrases (~4):** Gehen Sie geradeaus und dann links. / Entschuldigung, wo ist ...? / Ist es weit von hier? / An der nächsten Kreuzung rechts.

### Topic 18: 自然・天気 (Nature & weather)

**Existing content to keep:** 19 Vocab from old "16. 自然・環境". Update to `18. 自然・天気`.

**New Vocabulary to add (~12):** Frühling, Herbst, Sommer, Winter, Gewitter, neblig, sonnig, Wolke, Pflanze, Landschaft, Energie, Klima, Regen, Schnee, Wind, Temperatur

Note: Some may already exist (Meer, See, Berg, etc.). Add only new ones.

- [ ] **Step 1: Read current notes.csv (Task 2 output) and old A2 content**

Read the current `src/a2/notes.csv` to know where to append. Reference the old content for topics 10-18.

- [ ] **Step 2: Consult Goethe A2 word list for topics 10-18**

Read `/tmp/goethe_a2_text.txt` and ensure all A2-level words for these topic areas are included.

- [ ] **Step 3: Append topics 10-18 to notes.csv**

Append all rows for topics 10-18 after the existing content. Same quality standards as Task 2.

- [ ] **Step 4: Verify build**

Run: `python3 src/generate.py a2`

Expected: Build succeeds. Note count should now be approximately 500-700.

- [ ] **Step 5: Commit**

```bash
git add src/a2/notes.csv
git commit -m "feat(a2): add topics 10-18 with Goethe coverage"
```

---

## Task 4: Append notes.csv — Topics 19-26 + remaining Sentence cards

**Files:**
- Modify: `src/a2/notes.csv` (append to existing content from Tasks 2-3)

### Topic 19: 届出・手続き (Official & admin) — NEW

**Moved from old "15. メディア・通信":** Formular, Unterschrift, Antrag, Dokument, Ausweis, Führerschein, Bescheinigung (7 Vocab rows). Update to `19. 届出・手続き`.

**Moved from old "15." Phrase:** "Bitte füllen Sie das Formular aus." and "Ich muss mich anmelden." (2 Phrase rows). Update topic.

**New Vocabulary to add (~15):** Anmeldung, Erlaubnis, Familienname, Rathaus, unterschreiben, übersetzen, überweisen, Genehmigung, Behörde, Versicherung, Konto, Gebühr, Stempel, Visum, Amt

### Topic 20: 3格・前置詞 (Dative & prepositions)

**Existing content to keep:** 11 Vocab from old "6. 3格（与格）" + 9 Phrase. Update to `20. 3格・前置詞`.

**New Vocabulary to add (~5):** Two-way preposition vocab (Wechselpräposition concept): an, auf, hinter, neben, zwischen — as vocabulary cards with dative/accusative usage examples

**Sentence cards (6):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Das Buch liegt `<b>`auf dem Tisch`</b>`. | 3格: auf + Dativ（場所） | 本がテーブルの上にある。 | 場所（どこ？）= 3格: auf dem Tisch。変化なし・静止状態 | Das Buch liegt auf dem Tisch. |
| Ich lege das Buch `<b>`auf den Tisch`</b>`. | 4格: auf + Akkusativ（方向） | 本をテーブルの上に置く。 | 方向（どこへ？）= 4格: auf den Tisch。移動・変化 | Ich lege das Buch auf den Tisch. |
| Das Bild hängt `<b>`an der Wand`</b>`. | 3格: an + Dativ（場所） | 絵が壁にかかっている。 | an + 3格 = 場所。an der Wand（女性3格） | Das Bild hängt an der Wand. |
| Ich `<b>`helfe`</b>` `<b>`meinem Bruder`</b>`. | 3格支配動詞: helfen + Dativ | 兄を手伝います。 | helfen + 3格。meinem = mein の男性3格 | Ich helfe meinem Bruder. |
| Das Kleid `<b>`gefällt`</b>` `<b>`mir`</b>` gut. | 3格支配動詞: gefallen + Dativ | そのワンピースが気に入りました。 | gefallen + 3格（人）。主語は物、3格が「気に入る人」 | Das Kleid gefällt mir gut. |
| Ich fahre `<b>`mit dem Zug`</b>` nach Hamburg. | 3格前置詞: mit + Dativ | 電車でハンブルクに行きます。 | mit は常に3格: mit dem Zug, mit der Bahn, mit dem Auto | Ich fahre mit dem Zug nach Hamburg. |

### Topic 21: 比較級・最上級 (Comparatives)

**Existing content to keep:** 12 Vocab from old "5. 比較級・最上級" + 5 Phrase. Update to `21. 比較級・最上級`.

**New Vocabulary to add (~3):** besser, am besten, am liebsten (if not already present as comparative forms)

**Sentence cards (6):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Dieses Hotel ist `<b>`teurer`</b>` `<b>`als`</b>` das andere. | 比較級: -er + als | このホテルはあちらより高い。 | 比較級: 形容詞 + -er + als。teuer → teurer | Dieses Hotel ist teurer als das andere. |
| Im Sommer ist es `<b>`wärmer`</b>` `<b>`als`</b>` im Winter. | 比較級: ウムラウト + als | 夏は冬より暖かい。 | ウムラウト比較級: warm → wärmer。a→ä, o→ö, u→ü | Im Sommer ist es wärmer als im Winter. |
| Er spricht `<b>`am besten`</b>` Deutsch. | 最上級: am + -sten | 彼が一番ドイツ語が上手い。 | 不規則最上級: gut → besser → am besten | Er spricht am besten Deutsch. |
| Das ist `<b>`der größte`</b>` Park in der Stadt. | 最上級: der/die/das + -ste | これが市内で一番大きい公園です。 | 定冠詞 + 最上級: groß → größte。名詞の前で使う形 | Das ist der größte Park in der Stadt. |
| Sie ist `<b>`genauso`</b>` groß `<b>`wie`</b>` ich. | 同等比較: so/genauso + wie | 彼女は私と同じ身長です。 | 同等比較: so + 形容詞 + wie = 〜と同じくらい | Sie ist genauso groß wie ich. |
| Ich esse `<b>`lieber`</b>` Pizza `<b>`als`</b>` Pasta. | 比較級: gern → lieber | パスタよりピザの方が好きです。 | 不規則: gern → lieber → am liebsten | Ich esse lieber Pizza als Pasta. |

### Topic 22: 形容詞・副詞 (Adj. & adverbs)

**Existing content to keep:** 30 Vocab from old "21. 形容詞・副詞（A2）". Update to `22. 形容詞・副詞`.

**New Vocabulary to add (~20):** aktiv, aktuell, bequem, deutlich, direkt, fremd, interessant, kostenlos, nützlich, schwierig, sicher, typisch, wirklich, trotzdem, deshalb, eigentlich (check if already exists), mindestens, höchstens, ziemlich, kaum, übrigens, sogar, fast

Note: Many adverbs (besonders, eigentlich, ungefähr, sofort, endlich, plötzlich, wahrscheinlich, bestimmt) already exist. Only add truly missing ones.

**Sentence cards (3):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Er kauft `<b>`einen neuen`</b>` Computer. | 形容詞格変化: 不定冠詞 + 4格男性 | 彼は新しいパソコンを買います。 | 不定冠詞後の形容詞: einen + -en（4格男性）。ein neuer(1格) → einen neuen(4格) | Er kauft einen neuen Computer. |
| Sie trägt `<b>`das rote`</b>` Kleid. | 形容詞格変化: 定冠詞 + 4格中性 | 彼女は赤いワンピースを着ている。 | 定冠詞後: das + -e（1/4格中性）。基本パターン: -e か -en | Sie trägt das rote Kleid. |
| Ich habe `<b>`mit meinem alten`</b>` Freund gesprochen. | 形容詞格変化: 3格 + -en | 旧友と話しました。 | 3格ではすべて -en: mit dem/einem/meinem alten Freund | Ich habe mit meinem alten Freund gesprochen. |

### Topic 23: 重要動詞 (Important verbs A2)

**Existing content to keep:** 20 Vocab from old "17. 重要動詞（A2）". Update to `23. 重要動詞`.

**New Vocabulary to add (~20):** anbieten, ansehen, aufhören, ausgeben, bedeuten, beginnen, benutzen, bestätigen, bitten, denken, erzählen, holen, lassen, merken, nennen, organisieren, passieren, rufen, schaffen, sparen, stören, tragen, verbieten, vergleichen, vermissen, versprechen, wählen, ziehen

### Topic 24: zu不定詞・受動態 (zu-infinitive & passive)

**Existing content to keep:** 9 Phrase from old "18. zu不定詞・受動態". Update to `24. zu不定詞・受動態`.

**Sentence cards (6):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Ich habe keine Lust, heute `<b>`zu arbeiten`</b>`. | zu不定詞: zu + 動詞不定詞 | 今日は働く気がしない。 | zu不定詞: zu + 動詞の不定形。文末に置く | Ich habe keine Lust, heute zu arbeiten. |
| Es ist schwer, Deutsch `<b>`zu lernen`</b>`. | zu不定詞: es ist + 形容詞 + zu | ドイツ語を学ぶのは難しい。 | es ist + 形容詞 + zu不定詞 = 〜することは…だ | Es ist schwer, Deutsch zu lernen. |
| Ich habe vor, morgen `<b>`einzukaufen`</b>`. | zu不定詞: 分離動詞のzu | 明日買い物する予定です。 | 分離動詞のzu: 前綴りとzuが合体。ein + zu + kaufen = einzukaufen | Ich habe vor, morgen einzukaufen. |
| Das Haus `<b>`wird`</b>` gerade `<b>`gebaut`</b>`. | 受動態: werden + 過去分詞 | その家は今建設中です。 | 受動態: werden + 過去分詞。werden の活用: ich werde, du wirst, er wird | Das Haus wird gerade gebaut. |
| Die E-Mail `<b>`wurde`</b>` gestern `<b>`geschickt`</b>`. | 受動態: 過去 wurde + 過去分詞 | そのメールは昨日送られました。 | 過去の受動態: wurde + 過去分詞 | Die E-Mail wurde gestern geschickt. |
| Hier `<b>`darf`</b>` nicht `<b>`geraucht werden`</b>`. | 受動態 + 話法の助動詞 | ここでは喫煙禁止です。 | 話法の助動詞 + 過去分詞 + werden。werden が文末 | Hier darf nicht geraucht werden. |

### Topic 25: 接続法II (Konjunktiv II) — NEW

**Content extracted from old grammar summary (lines 425-429):** Convert to proper Phrase and Sentence cards.

**Vocabulary (~5):** hätte, wäre, könnte, würde, sollte

**Phrases (~6):** Ich hätte gern einen Kaffee. / Das wäre schön. / Könnten Sie mir helfen? / Ich würde gern kommen. / Wenn ich reich wäre, würde ich reisen. / An deiner Stelle würde ich ...

**Sentence cards (4):**

| German (with `<b>` tags) | GrammarFocus | Japanese | GrammarNote | Clean TTS |
|---|---|---|---|---|
| Ich `<b>`hätte`</b>` gern `<b>`einen Kaffee`</b>`. | 接続法II: hätte gern | コーヒーをいただきたいのですが。 | hätte = haben の接続法II。hätte gern = 丁寧な注文。Ich hätte, du hättest | Ich hätte gern einen Kaffee. |
| Das `<b>`wäre`</b>` `<b>`sehr nett`</b>`. | 接続法II: wäre | それはとても親切ですね。 | wäre = sein の接続法II。丁寧な表現や仮定に使う | Das wäre sehr nett. |
| `<b>`Könnten`</b>` Sie mir bitte `<b>`helfen`</b>`? | 接続法II: könnten（丁寧な依頼） | 手伝っていただけますか？ | könnten = können の接続法II。können より丁寧な依頼 | Könnten Sie mir bitte helfen? |
| Ich `<b>`würde`</b>` gern nach Japan `<b>`fliegen`</b>`. | 接続法II: würde + 不定詞 | 日本に行きたいのですが。 | würde + 不定詞: 接続法IIの一般形。ich würde, du würdest | Ich würde gern nach Japan fliegen. |

### Topic 26: フォーマルな表現 (Formal expressions)

**Existing content to keep:** 12 Phrase from old "20. フォーマルな表現" (lines 395-406). Update to `26. フォーマルな表現`.

No new content needed — this topic is already well-covered.

- [ ] **Step 1: Read current notes.csv and old content for topics 19-26**

- [ ] **Step 2: Consult Goethe A2 word list for remaining topics**

- [ ] **Step 3: Append topics 19-26 to notes.csv**

Append all rows for topics 19-26 after the existing content. Include all Sentence cards for these topics (dative, comparatives, adjective declension, zu-infinitive, passive, Konjunktiv II).

- [ ] **Step 4: Verify full build**

Run: `python3 src/generate.py a2`

Expected: Build succeeds. Note count should be approximately 850-950.

- [ ] **Step 5: Verify A1 is unaffected**

Run: `python3 src/generate.py a1`

Expected: A1 build succeeds with ~567 notes.

- [ ] **Step 6: Commit**

```bash
git add src/a2/notes.csv
git commit -m "feat(a2): complete topics 19-26, full Goethe A2 coverage"
```

---

## Task 5: Build verification and coverage check

**Files:** None modified — verification only.

- [ ] **Step 1: Full build**

```bash
python3 src/generate.py all
```

Expected: Both A1 and A2 build successfully.

- [ ] **Step 2: Verify note counts**

A2 should have approximately 850-950 notes. A1 should still have ~567 notes.

- [ ] **Step 3: Verify topic structure**

```bash
awk -F'\t' 'NR>5 && $1!="" {print $2}' src/a2/notes.csv | sort -u
```

Expected: 26 topics from `ドイツ語 A2::1. 現在完了形` through `ドイツ語 A2::26. フォーマルな表現`. No `文法ポイント` topic.

- [ ] **Step 4: Verify note type distribution**

```bash
awk -F'\t' 'NR>5 {print $1}' src/a2/notes.csv | sort | uniq -c
```

Expected: ~700+ Vocabulary, ~110+ Phrase, ~50 Sentence. No empty or malformed rows.

- [ ] **Step 5: Verify no duplicate German words**

```bash
awk -F'\t' 'NR>5 && $1=="Vocabulary" {print $3}' src/a2/notes.csv | sort | uniq -d
```

Expected: Very few duplicates (some legitimate duplicates like Rezept which has both "recipe" and "prescription" meanings).

- [ ] **Step 6: Spot-check Sentence cards**

```bash
awk -F'\t' '$1=="Sentence" {print $3 "\t" $4}' src/a2/notes.csv | head -10
```

Expected: German sentences with `<b>` tags and grammar focus labels. Approximately 50 Sentence rows total.

- [ ] **Step 7: Commit verification (if any fixes needed)**

If any issues were found and fixed:
```bash
git add src/a2/notes.csv
git commit -m "fix(a2): correct issues found during verification"
```
