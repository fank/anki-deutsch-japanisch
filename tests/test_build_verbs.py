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
