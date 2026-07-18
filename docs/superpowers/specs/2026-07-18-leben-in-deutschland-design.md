# Leben in Deutschland Deck (mit Baden-Württemberg) — Design

Date: 2026-07-18

## Goal

Add a "Leben in Deutschland" (LiD) test-preparation deck to the repo: the 300 federal
questions plus the 10 Baden-Württemberg state questions, as one `.apkg` using Anki
subdecks so the BW part acts as an optional addon.

## Deck structure

- New deck folder `src/lid/` following the existing per-deck layout (`config.json`,
  `notes.csv`, `media/`).
- One output package `leben_in_deutschland.apkg` containing:
  - `Leben in Deutschland::01 Allgemein` — federal questions 1–300
  - `Leben in Deutschland::02 Baden-Württemberg` — BW questions 301–310
- Subdeck assignment via the existing per-note deck column in `notes.csv`. Other
  states can be added later as further subdecks without touching the general deck.

## Note model

New multiple-choice model with a stable model ID in `src/lid/config.json`:

- Fields: `Nummer`, `Frage`, `Bild` (empty when text-only), `A`, `B`, `C`, `D`,
  `Antwort` (correct letter), `ErklärungJP`
- Front: question number, question text, image if present, options A–D
- Back: same, correct option highlighted green, plus a short Japanese explanation
  (1–2 sentences: what is asked / why the answer is correct)
- No audio (TTS skipped for this deck), no cloze. Card styling reuses the repo's
  existing template look.
- Option order is kept as in the official catalog (stable order aids review
  consistency even though the real exam shuffles).

## Data & images

- `src/lid/notes.csv`: all 310 questions authored from the official BAMF
  Gesamtfragenkatalog, each with a Japanese explanation on the back.
- `src/lid/fetch_lid.py` (pattern of `src/b1/fetch_b1.py`): downloads the official
  BAMF Gesamtfragenkatalog PDF and extracts the graphics for image-based questions
  into `src/lid/media/` (e.g. `lid_021.png`); also used to spot-check question text.
- Authored data is verified against the fetched PDF before finalizing.

## Build integration

- `src/generate.py` gains support for the multiple-choice note type and for decks
  without TTS audio; behavior stays config/CSV-driven.
- Makefile target `lid`, included in `all`.
- README gains a section describing the new deck and the BW subdeck.

## Testing

- Extend the existing test suite (`tests/`) to cover: CSV completeness (310 notes,
  correct subdeck split), model field integrity (exactly one correct answer letter,
  non-empty Japanese explanation), and that image references in `Bild` resolve to
  files in `src/lid/media/`.
- Build the deck and verify the `.apkg` imports with both subdecks and working
  images.
