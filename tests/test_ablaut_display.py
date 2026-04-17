import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from generate import ablaut_display


def test_simple_single_vowels():
    result = ablaut_display("kommen", "kam", "gekommen", "o-a-o")
    assert result == 'k<b class="stem-vowel">o</b>mmen → k<b class="stem-vowel">a</b>m → gek<b class="stem-vowel">o</b>mmen'


def test_skips_ge_prefix_on_participle():
    # For participles starting with "ge-", highlight the stem vowel AFTER the prefix.
    # helfen / half / geholfen → e-a-o → should highlight 'e' in helfen, 'a' in half, 'o' in gEholfen (not the 'e' of 'ge')
    result = ablaut_display("helfen", "half", "geholfen", "e-a-o")
    assert result == 'h<b class="stem-vowel">e</b>lfen → h<b class="stem-vowel">a</b>lf → geh<b class="stem-vowel">o</b>lfen'


def test_inseparable_prefix_not_skipped():
    # "begonnen" starts with 'be', not 'ge' — don't skip.
    # beginnen / begann / begonnen → i-a-o
    result = ablaut_display("beginnen", "begann", "begonnen", "i-a-o")
    assert result == 'beg<b class="stem-vowel">i</b>nnen → beg<b class="stem-vowel">a</b>nn → beg<b class="stem-vowel">o</b>nnen'


def test_digraph_ei():
    # schreiben / schrieb / geschrieben → ei-ie-ie
    result = ablaut_display("schreiben", "schrieb", "geschrieben", "ei-ie-ie")
    assert result == 'schr<b class="stem-vowel">ei</b>ben → schr<b class="stem-vowel">ie</b>b → geschr<b class="stem-vowel">ie</b>ben'


def test_digraph_ie():
    # schlafen / schlief / geschlafen → a-ie-a
    result = ablaut_display("schlafen", "schlief", "geschlafen", "a-ie-a")
    assert result == 'schl<b class="stem-vowel">a</b>fen → schl<b class="stem-vowel">ie</b>f → geschl<b class="stem-vowel">a</b>fen'


def test_umlaut_preterite():
    # No stem umlaut in ablaut usually, but handle if present
    # e.g. fahren / fuhr / gefahren → a-u-a
    result = ablaut_display("fahren", "fuhr", "gefahren", "a-u-a")
    assert result == 'f<b class="stem-vowel">a</b>hren → f<b class="stem-vowel">u</b>hr → gef<b class="stem-vowel">a</b>hren'


def test_empty_ablaut_returns_empty():
    # Fully irregular verbs (modals, sein, haben, bringen) have empty AblautClass
    result = ablaut_display("sein", "war", "gewesen", "")
    assert result == ""


def test_malformed_ablaut_returns_empty():
    # Defensive: if AblautClass is not exactly 3 parts, return empty
    result = ablaut_display("foo", "bar", "gebarred", "x-y")
    assert result == ""


def test_vowel_not_found_leaves_form_unchanged():
    # If declared stem vowel isn't in the form (data error), return the form without highlighting
    # This is defensive; shouldn't happen with correct data.
    result = ablaut_display("xyz", "abc", "gexyz", "o-a-o")
    # "xyz" has no 'o', "abc" has 'a' at position 0, "gexyz" has no 'o' after ge-
    assert result == 'xyz → <b class="stem-vowel">a</b>bc → gexyz'


def test_participle_without_ge_prefix():
    # Some participles don't have 'ge-' (inseparable prefixes: be-, ver-, emp-, ent-, er-, zer-, miss-).
    # For these, the stem vowel is AFTER the prefix, not in it.
    # empfehlen / empfahl / empfohlen → e-a-o
    result = ablaut_display("empfehlen", "empfahl", "empfohlen", "e-a-o")
    assert result == 'empf<b class="stem-vowel">e</b>hlen → empf<b class="stem-vowel">a</b>hl → empf<b class="stem-vowel">o</b>hlen'


def test_digraph_straddles_ending():
    # schreien / schrie / geschrien → ei-ie-ie
    # Participle 'geschrien' has 'ie' that straddles the '-en' ending;
    # must still be highlighted correctly via fallback.
    result = ablaut_display("schreien", "schrie", "geschrien", "ei-ie-ie")
    assert result == 'schr<b class="stem-vowel">ei</b>en → schr<b class="stem-vowel">ie</b> → geschr<b class="stem-vowel">ie</b>n'


def test_verb_with_e_in_inseparable_prefix():
    # 'vergessen' starts with 'ver-' prefix; the first 'e' is in the prefix, not the stem.
    # vergessen / vergaß / vergessen → e-a-e
    result = ablaut_display("vergessen", "vergaß", "vergessen", "e-a-e")
    assert result == 'verg<b class="stem-vowel">e</b>ssen → verg<b class="stem-vowel">a</b>ß → verg<b class="stem-vowel">e</b>ssen'


def test_gebären_exception():
    # gebären starts with 'ge' but it's not a participle prefix — it's the root.
    # This is an edge case: 'gebären' should have 'e' (from 'ge') or the second 'ä'?
    # Actually 'gebären' has ablaut 'ä-a-o' (gebärt/gebar/geboren).
    # For this infinitive 'gebären', the 'ä' in 'bär' is the stem vowel.
    # Our algorithm: 'gebären' starts with 'ge', but we ONLY skip ge- for PARTICIPLES.
    # Infinitives are not stripped. So the algorithm looks for 'ä' in 'gebären' → finds 'ä' at index 3.
    # Correct.
    result = ablaut_display("gebären", "gebar", "geboren", "ä-a-o")
    assert result == 'geb<b class="stem-vowel">ä</b>ren → geb<b class="stem-vowel">a</b>r → geb<b class="stem-vowel">o</b>ren'
