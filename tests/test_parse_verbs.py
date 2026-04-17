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
    # Expect 5 lists: (vocab, phrases, sentences, verbs, clozes)
    assert len(result) == 5
    vocab, phrases, sentences, verbs, clozes = result

    assert vocab == []
    assert phrases == []
    assert sentences == []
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
    # a1/a2 return 3-tuple (vocab, phrases, sentences); verbs returns 5-tuple.
    assert isinstance(result, tuple)
    assert len(result) == 3
