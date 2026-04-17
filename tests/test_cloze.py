import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import to_cloze


def test_simple_perfect_sentence():
    result = to_cloze("Er hat mir geholfen.", aux="hat", participle="geholfen")
    assert result == "Er {{c1::hat}} mir {{c1::geholfen}}."


def test_sein_auxiliary():
    result = to_cloze("Gestern bin ich nach Berlin gefahren.", aux="bin", participle="gefahren")
    assert result == "Gestern {{c1::bin}} ich nach Berlin {{c1::gefahren}}."


def test_participle_before_aux_not_allowed_is_ok():
    # Normal German V2 has aux in position 2, participle at end.
    # Function must only wrap *exact* token matches, both wrapped with c1.
    result = to_cloze("Sie hat das Buch gelesen.", aux="hat", participle="gelesen")
    assert result == "Sie {{c1::hat}} das Buch {{c1::gelesen}}."


def test_only_wraps_first_occurrence_of_each():
    # If the aux word appears twice (rare but possible), only the first must be wrapped.
    # e.g., a sentence mentioning "hat" twice.
    result = to_cloze("Er hat gesagt, dass er geholfen hat.", aux="hat", participle="geholfen")
    # Only the *first* "hat" and the participle should be wrapped.
    assert result == "Er {{c1::hat}} gesagt, dass er {{c1::geholfen}} hat."


def test_raises_when_aux_not_found():
    import pytest
    with pytest.raises(ValueError, match="auxiliary"):
        to_cloze("Er spielt Fußball.", aux="hat", participle="gespielt")


def test_raises_when_participle_not_found():
    import pytest
    with pytest.raises(ValueError, match="participle"):
        to_cloze("Er hat Fußball.", aux="hat", participle="gespielt")
