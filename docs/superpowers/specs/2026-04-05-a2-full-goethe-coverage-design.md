# A2 Deck: Full Goethe Coverage Redesign

## Problem

The A2 deck has 411 notes covering only 19% of the Goethe A2-specific vocabulary (~841 headwords). 681 words are missing. Topic numbering doesn't match file order (topics 1-3 appear at positions 17-19 in the CSV). Grammar-heavy topics are front-loaded before thematic vocabulary. Five dense grammar summary cards at the end are walls of text. No Sentence note type exists for active grammar testing.

## Goals

1. **100% Goethe A2 vocabulary coverage** -- add all 681 missing words
2. **Optimal learning order** -- renumber sub-decks for communicative progression
3. **Active grammar testing** -- enable `Sentence` note type (already built for A1) with ~50 grammar-in-context cards
4. **Proper topic coverage** -- add missing thematic categories (daily life/time, food/cooking, places/directions, official/admin, Konjunktiv II)

## Reference

- Official Goethe A2 Wortliste: https://www.goethe.de/pro/relaunch/prf/de/Goethe-Zertifikat_A2_Wortliste.pdf
- Local PDF copy: /tmp/goethe_a2_v1.pdf
- Goethe A2 list is cumulative (A1+A2): ~1,300 lexical units total, ~841 A2-specific

---

## 1. New Topic Structure & Learning Order

All sub-decks are renumbered. Deck path format: `ドイツ語 A2::<number>. <topic name>`

| # | Topic | Card Types | Status | Est. Cards |
|---|---|---|---|---|
| 1 | 現在完了形 (Perfekt) | Vocab+Phrase+Sentence | Exists, restructure | ~25 |
| 2 | 過去形 (Präteritum) | Vocab+Phrase+Sentence | Exists, restructure | ~18 |
| 3 | 接続詞・副文 (Conjunctions) | Vocab+Sentence | Exists, restructure | ~28 |
| 4 | 再帰動詞 (Reflexive verbs) | Vocab+Sentence | Exists | ~18 |
| 5 | 仕事・職業 (Work & professions) | Vocab+Phrase | Exists + expand | ~47 |
| 6 | 日常・時間表現 (Daily life & time) | Vocab+Phrase | New | ~35 |
| 7 | 食べ物・料理 (Food & cooking) | Vocab+Phrase | New | ~33 |
| 8 | 住居・引っ越し (Housing) | Vocab+Phrase | Exists + expand | ~46 |
| 9 | 旅行・交通 (Travel) | Vocab+Phrase | Exists + expand | ~50 |
| 10 | 買い物・服 (Shopping & clothes) | Vocab+Phrase | Exists + expand | ~41 |
| 11 | 健康・体 (Health & body) | Vocab+Phrase | Exists + expand | ~40 |
| 12 | 趣味・スポーツ (Hobbies & sports) | Vocab+Phrase | Exists + expand | ~47 |
| 13 | 感情・性格 (Emotions & character) | Vocab | Exists + expand | ~49 |
| 14 | 教育・学校 (Education) | Vocab+Phrase | Exists + expand | ~40 |
| 15 | メディア・技術 (Media & tech) | Vocab+Phrase | Exists + expand | ~41 |
| 16 | 社会・行事 (Social & events) | Vocab+Phrase | Exists + expand | ~41 |
| 17 | 場所・方向 (Places & directions) | Vocab+Phrase | New | ~23 |
| 18 | 自然・天気 (Nature & weather) | Vocab | Exists + expand | ~40 |
| 19 | 届出・手続き (Official & admin) | Vocab+Phrase | New | ~24 |
| 20 | 3格・前置詞 (Dative & prepositions) | Vocab+Sentence | Exists, restructure | ~25 |
| 21 | 比較級・最上級 (Comparatives) | Vocab+Sentence | Exists | ~20 |
| 22 | 形容詞・副詞 (Adj. & adverbs) | Vocab | Exists + expand | ~40 |
| 23 | 重要動詞 (Important verbs A2) | Vocab | Exists + expand | ~35 |
| 24 | zu不定詞・受動態 (zu-inf. & passive) | Vocab+Sentence | Exists, restructure | ~18 |
| 25 | 接続法II (Konjunktiv II) | Phrase+Sentence | New (from grammar summary) | ~15 |
| 26 | フォーマルな表現 (Formal expressions) | Phrase | Exists | ~15 |

**Estimated total: ~910 notes** (up from 411).

### Ordering rationale

- Topics 1-4 (Perfekt, Präteritum, conjunctions, reflexive verbs): Core A2 grammar. Unlike A1 where greetings came first, A2 learners already know basics and need grammar tools to express more complex ideas.
- Topics 5-12 (work, daily life, food, housing, travel, shopping, health, hobbies): Major thematic vocabulary for daily situations. Work/professions first as the most common conversation topic at A2.
- Topics 13-19 (emotions, education, media, social, places, nature, admin): Expanding expression across social and practical contexts.
- Topics 20-25 (dative/prepositions, comparatives, adjectives, verbs, passive, Konjunktiv II): Deep grammar and supplementary vocabulary.
- Topic 26 (formal expressions): Reference/supplementary.

### Removed

- `文法ポイント（A2）` sub-deck (5 dense summary cards) -- replaced by distributed Sentence cards.

---

## 2. Sentence Note Type for A2

### Enabling

The Sentence note type already exists from the A1 work (templates, CSS, generator logic). For A2, we just add `model_sentence_id` to config.json. Same fields, same templates, same styling.

### Distribution (~50 sentence cards)

| Grammar Point | Home Topic | Cards |
|---|---|---|
| Perfekt with haben | 1. 現在完了形 | 3 |
| Perfekt with sein (movement/state change) | 1. 現在完了形 | 3 |
| Präteritum (haben/sein/modal verbs) | 2. 過去形 | 4 |
| weil/dass + verb-final | 3. 接続詞・副文 | 3 |
| wenn/ob/obwohl + verb-final | 3. 接続詞・副文 | 3 |
| als/bevor/nachdem (temporal) | 3. 接続詞・副文 | 3 |
| Relative clauses (der/die/das as relative) | 3. 接続詞・副文 | 3 |
| Reflexive verbs with prepositions | 4. 再帰動詞 | 3 |
| Dative case with verbs (helfen, gefallen) | 20. 3格・前置詞 | 3 |
| Two-way prepositions (Wechselpräpositionen) | 20. 3格・前置詞 | 3 |
| Comparatives in sentences | 21. 比較級・最上級 | 3 |
| Superlatives (am ...sten / der ...ste) | 21. 比較級・最上級 | 3 |
| zu-Infinitiv constructions | 24. zu不定詞・受動態 | 3 |
| Passive voice (werden + Partizip II) | 24. zu不定詞・受動態 | 3 |
| Konjunktiv II (hätte, wäre, könnte, würde) | 25. 接続法II | 4 |
| Adjective declension (after definite article) | 22. 形容詞・副詞 | 3 |

---

## 3. Code Changes

### `src/a2/config.json`

Add:
```json
"model_sentence_id": 1607392421
```

### `src/a2/notes.csv`

Complete rewrite: 5 directives + ~910 data rows. Same 14-column TSV format as A1.

### No changes to

- `src/generate.py` -- already handles Sentence type conditionally via `if "model_sentence_id" in cfg`
- `src/templates/` -- `sentence_front.html`, `sentence_back.html` already exist
- `src/templates/style.css` -- `.grammar-focus`, `.german-sentence` styles already exist
- `Makefile`, `requirements.txt`, `.github/workflows/release.yml`
- A1 deck (separate scope)

---

## 4. `notes.csv` Format

### Directives (unchanged)

```
#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:14
```

### Column mapping for Sentence rows

Same as A1:

| Col | Content |
|---|---|
| 1 | `Sentence` (notetype) |
| 2 | Deck path, e.g. `ドイツ語 A2::1. 現在完了形` |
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

All rows for topic 1 first, then topic 2, etc. Within each topic: Vocabulary -> Phrase -> Sentence. This controls new-card introduction order in Anki.

### Changes to existing rows

- All deck paths (column 2), topic names (column 12), and tags (column 14) renumbered to match new topic structure
- ~681 new Vocabulary/Phrase rows added for missing Goethe words
- ~50 new Sentence rows added for grammar
- 5 grammar summary rows (`文法ポイント（A2）`) removed
- 5 empty/malformed rows removed

---

## 5. Missing Goethe A2 Words by Target Topic

681 words organized by target topic:

**4. 再帰動詞 (add ~5):** sich anmelden, sich gewöhnen, sich kümmern, sich melden, sich vorbereiten

**5. 仕事・職業 (expand, add ~23):** Bäcker, Friseur, Journalist, Kellner, Mechaniker, Polizist, Schauspieler, Tierarzt, Zahnarzt, Ingenieur, Beamter, Praktikum, Studium, studieren, kündigen, verdienen, Gehalt, Vertrag, Bewerbung, Erfahrung, Abteilung, Arbeitsplatz, Werkstatt

**6. 日常・時間表現 (new, ~33):** morgens, mittags, abends, nachts, vorher, nachher, später, damals, plötzlich, endlich, inzwischen, Moment, Sekunde, Alltag, Haushalt, aufräumen, putzen, waschen, bügeln, Wäsche, Müll, übermorgen, vorgestern, neulich, täglich, wöchentlich, regelmäßig, Wecker, pünktlich, Verspätung, stattfinden, dauern, Feierabend

**7. 食べ物・料理 (new, ~31):** backen, braten, grillen, Gabel, Löffel, Messer, Teller, Tasse, Topf, Pfanne, Zucker, Schokolade, Pizza, Nudel, Eis, Pommes, Soße, Rezept, Mahlzeit, Frühstück, Mittagessen, Abendessen, Rechnung, Trinkgeld, vegetarisch, Ernährung, Lebensmittel, Portion, Geschmack, süß, sauer

**8. 住居・引っ越し (expand, add ~20):** Baustelle, einziehen, ausziehen, umziehen, Umzug, Garage, Heizung, Nachbar, renovieren, Schalter, Strom, vermieten, Mieter, Vermieter, Erdgeschoss, Aufzug, Klingel, Dach, Wand, Boden

**9. 旅行・交通 (expand, add ~25):** Abfahrt, Ankunft, Anschluss, Fahrplan, einsteigen, aussteigen, umsteigen, Schiff, Straßenbahn, Tour, Tourist, verpassen, Reisebüro, parken, Parkplatz, Stau, Führerschein, Unfall, Grenze, Ausland, Inland, buchen, Unterkunft, Jugendherberge, Campingplatz

**10. 買い物・服 (expand, add ~18):** Anzug, Bluse, Kaufhaus, Kette, Laden, Mode, Parfüm, Ring, Schere, preiswert, bar, Sonderangebot, umtauschen, Quittung, Kreditkarte, Bargeld, Rabatt, Schaufenster

**11. 健康・体 (expand, add ~19):** Hals, Körper, Magen, Schmerz, Gesundheit, erkältet, schwanger, untersuchen, wehtun, Allergie, Blut, Pflaster, Salbe, Tablette, Fieber, husten, Krankenhaus, Notfall, Untersuchung

**12. 趣味・スポーツ (expand, add ~25):** Basketball, Gitarre, Klavier, joggen, singen, sammeln, Tennis, Volleyball, Zoo, fotografieren, zeichnen, malen, basteln, Verein, Mannschaft, Spieler, gewinnen, verlieren, Ergebnis, Publikum, Konzert, Bühne, Ausstellung, Museum, Karte

**13. 感情・性格 (expand, add ~29):** Angst, Glück, Lust, Spaß, Traum, ärgern, langweilig, lieben, romantisch, spannend, streiten, sich verlieben, weinen, wunderbar, ehrlich, freundlich, geduldig, gemütlich, höflich, mutig, neugierig, nervös, stolz, traurig, zufrieden, enttäuscht, überrascht, Sorge, Stress

**14. 教育・学校 (expand, add ~22):** Abitur, Biologie, Chemie, Mathematik, Physik, Religion, Kunst, Geschichte, Klasse, Direktor, Stundenplan, Zeugnis, Semester, Vorlesung, Universität, Bibliothek, Prüfung, bestehen, durchfallen, Nachhilfe, Ausbildung, Note

**15. メディア・技術 (expand, add ~24):** Blog, chatten, Datei, Drucker, Homepage, Kamera, Laptop, Tablet, speichern, surfen, herunterladen, löschen, Programm, Sendung, Nachrichten, Zeitschrift, Werbung, Artikel, Bericht, Information, Passwort, Bildschirm, Tastatur, drucken

**16. 社会・行事 (expand, add ~24):** Einladung, Fest, Festival, Cousin, Cousine, Enkel, Geschwister, Onkel, Tante, feiern, willkommen, wünschen, Mitglied, Kultur, Tradition, Gesellschaft, Hochzeit, Geschenk, gratulieren, Nachbarschaft, Religion, Jugend, Erwachsene, Rentner

**17. 場所・方向 (new, ~21):** Ampel, Brücke, Kreuzung, Norden, Süden, Osten, Westen, Nähe, Platz, Weg, Zentrum, gegenüber, entlang, geradeaus, abbiegen, Gegend, Stadtplan, Umgebung, Parkhaus, Stadion, Hafen

**18. 自然・天気 (expand, add ~21):** Frühling, Herbst, Sommer, Winter, Gewitter, neblig, sonnig, Wolke, Pflanze, Landschaft, Meer, See, Fluss, Berg, Wald, Insel, Luft, Erde, Umwelt, Energie, Klima

**19. 届出・手続き (new, ~22):** Anmeldung, Erlaubnis, Familienname, Rathaus, unterschreiben, übersetzen, überweisen, Formular, Ausweis, Dokument, Bescheinigung, Genehmigung, Antrag, Behörde, Versicherung, Konto, Gebühr, Stempel, Visum, Amt, Einwohner, Staatsbürger

**22. 形容詞・副詞 (expand, add ~29):** aktiv, aktuell, bequem, deutlich, direkt, fremd, ganz, interessant, kostenlos, möglich, nützlich, schwierig, sicher, typisch, wirklich, außerdem, trotzdem, deshalb, eigentlich, wahrscheinlich, ungefähr, mindestens, höchstens, ziemlich, besonders, sogar, fast, kaum, übrigens

**23. 重要動詞 (expand, add ~33):** anbieten, ansehen, aufhören, ausgeben, bedeuten, beginnen, benutzen, beschreiben, bestätigen, bitten, denken, entscheiden, erzählen, holen, lassen, merken, nennen, organisieren, passieren, rufen, schaffen, sparen, stören, tragen, verbieten, vergessen, vergleichen, vermissen, versprechen, versuchen, vorstellen, wählen, ziehen

Remaining words distributed to their natural topics per Goethe thematic categories.

---

## 6. Success Criteria

1. All ~841 Goethe A2-specific headwords present in the deck
2. `make a2` builds successfully with no errors
3. Sub-deck numbering follows the new 1-26 order
4. Sentence cards render with grammar focus badge and highlighted text
5. All new words have TTS audio generated
6. Existing A1 deck is unaffected
