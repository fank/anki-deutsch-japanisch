import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "praeteritum"))
from derive import conjugate_praeteritum, weak_praeteritum_stem


def test_strong_plain_stem():
    # begann → regular strong endings
    forms = conjugate_praeteritum("begann")
    assert forms == {
        "ich": "begann", "du": "begannst", "er": "begann",
        "wir": "begannen", "ihr": "begannt", "sie": "begannen",
    }


def test_sein_war():
    forms = conjugate_praeteritum("war")
    assert forms["du"] == "warst"
    assert forms["ihr"] == "wart"
    assert forms["wir"] == "waren"


def test_weak_stem_ending_in_e():
    # brachte → du brachtest, wir brachten (no double e)
    forms = conjugate_praeteritum("brachte")
    assert forms == {
        "ich": "brachte", "du": "brachtest", "er": "brachte",
        "wir": "brachten", "ihr": "brachtet", "sie": "brachten",
    }


def test_ie_stem_schrie():
    # schrie → du schriest, wir schrien, ihr schriet
    forms = conjugate_praeteritum("schrie")
    assert forms["du"] == "schriest"
    assert forms["wir"] == "schrien"
    assert forms["ihr"] == "schriet"


def test_stem_ending_in_d_t_gets_e_insertion():
    # fand → du fandest, ihr fandet; tat → du tatest, ihr tatet
    forms = conjugate_praeteritum("fand")
    assert forms["du"] == "fandest"
    assert forms["ihr"] == "fandet"
    forms = conjugate_praeteritum("tat")
    assert forms["du"] == "tatest"
    assert forms["ihr"] == "tatet"


def test_stem_ending_in_sibilant():
    # las → du lasest, ihr last; saß → du saßest, ihr saßt
    forms = conjugate_praeteritum("las")
    assert forms["du"] == "lasest"
    assert forms["ihr"] == "last"
    forms = conjugate_praeteritum("saß")
    assert forms["du"] == "saßest"
    assert forms["ihr"] == "saßt"


def test_weak_praeteritum_stem_regular():
    assert weak_praeteritum_stem("machen") == "machte"
    assert weak_praeteritum_stem("lernen") == "lernte"


def test_weak_praeteritum_stem_ete_after_t_d():
    assert weak_praeteritum_stem("arbeiten") == "arbeitete"
    assert weak_praeteritum_stem("reden") == "redete"


def test_weak_praeteritum_stem_ete_after_consonant_n():
    assert weak_praeteritum_stem("öffnen") == "öffnete"
    assert weak_praeteritum_stem("regnen") == "regnete"


def test_weak_praeteritum_stem_no_e_after_sonorant():
    assert weak_praeteritum_stem("wohnen") == "wohnte"
    assert weak_praeteritum_stem("lernen") == "lernte"


def test_weak_praeteritum_stem_eln_ern():
    assert weak_praeteritum_stem("sammeln") == "sammelte"
    assert weak_praeteritum_stem("feiern") == "feierte"


def test_weak_praeteritum_stem_sen():
    assert weak_praeteritum_stem("reisen") == "reiste"
