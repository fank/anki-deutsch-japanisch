"""Upgrading from the old B2 deck keeps progress on notes with pinned GUIDs.

Builds a small old-style package (GUIDs derived from field contents, as in
v0.7.0) and a new-style package (pinned GUIDs, B2_exam tag), imports both
into a real Anki collection with the default options of Anki's import
dialog, and checks what happens to scheduling, fields, tags and obsolete
notes. Needs the `anki` package (pip install anki); skipped otherwise.
"""
import json
import os
import shutil
import sys
import time

import genanki.package
import pytest

anki = pytest.importorskip("anki")
from anki.collection import Collection  # noqa: E402
from anki.import_export_pb2 import (  # noqa: E402
    ImportAnkiPackageOptions,
    ImportAnkiPackageRequest,
    ImportAnkiPackageUpdateCondition as UC,
)

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(SRC, "b2"))
import generate  # noqa: E402
from legacy import legacy_rows  # noqa: E402

REAL_CFG = generate.read_config("b2")
OLD_HEADER = "#separator:Tab\n#html:true\n#notetype column:1\n#deck column:2\n#tags column:14\n"
NEW_HEADER = ("#separator:Tab\n#html:true\n#notetype column:1\n#deck column:2\n"
              "#guid column:13\n#tags column:14\n")
OLD_ROWS = [
    ["Vocabulary", "x", "Abschluss", "der", "die Abschlüsse", "修了資格・学位", "アップシュルス",
     "名詞", "Ohne Abschluss ist es schwer.", "修了資格がないと難しいです。", "男性 (der)",
     "B2 語彙", "", "B2_語彙"],
    ["Vocabulary", "x", "abdanken", "", "", "退位する", "アップダンケン", "動詞",
     "Der König dankte ab.", "王は退位しました。", "", "B2 語彙", "", "B2_語彙"],
]


class FakeTTS:
    def __init__(self, text, lang):
        self.text = text

    def save(self, path):
        with open(path, "wb") as f:
            f.write(b"ID3")


def build(tmp_path, monkeypatch, header, rows, name, extra_tags):
    src = tmp_path / f"src_{name}"
    shutil.copytree(os.path.join(SRC, "templates"), src / "templates")
    (src / "b2").mkdir()
    cfg = REAL_CFG | {"output_filename": f"{name}.apkg", "extra_tags": extra_tags}
    (src / "b2" / "config.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    text = header + "".join("\t".join(r) + "\n" for r in rows)
    (src / "b2" / "notes.csv").write_text(text, encoding="utf-8")
    monkeypatch.setattr(generate, "SRC_DIR", str(src))
    monkeypatch.setattr(generate, "TEMPLATE_DIR", str(src / "templates"))
    monkeypatch.setattr(generate, "OUTPUT_DIR", str(tmp_path / "out"))
    monkeypatch.setattr(generate, "gTTS", FakeTTS)
    monkeypatch.setattr(generate.time, "sleep", lambda s: None)
    generate.build_deck("b2")
    return str(tmp_path / "out" / f"{name}.apkg"), text


def import_pkg(col, path):
    # Defaults of the desktop import dialog for .apkg files
    opts = ImportAnkiPackageOptions(
        merge_notetypes=False,
        update_notes=UC.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
        update_notetypes=UC.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
        with_scheduling=False, with_deck_configs=False)
    log = col.import_anki_package(ImportAnkiPackageRequest(package_path=path, options=opts)).log
    return len(log.new), len(log.updated)


def test_upgrade_keeps_progress_and_isolates_obsolete_notes(tmp_path, monkeypatch):
    old_pkg, old_text = build(tmp_path, monkeypatch, OLD_HEADER, OLD_ROWS, "old", [])
    legacy = {r["german"]: r["guid"] for r in legacy_rows(old_text)}

    col = Collection(str(tmp_path / "collection.anki2"))
    assert import_pkg(col, old_pkg) == (2, 0)
    nid = col.find_notes('"German:Abschluss"')[0]
    assert col.get_note(nid).guid == legacy["Abschluss"], "legacy GUID formula is wrong"
    col.sched.set_due_date([c.id for c in col.get_note(nid).cards()], "20!")
    col.close()

    new_rows = [
        ["Vocabulary", "x", "Abschluss", "der", "die Abschlüsse", "修了・卒業資格", "アップシュルス",
         "名詞", "Nach dem Abschluss möchte ich im Ausland arbeiten.", "修了後は海外で働きたいです。",
         "男性 (der)", "09 教育・学習", legacy["Abschluss"], "x"],
        ["Vocabulary", "x", "Antrag", "der", "die Anträge", "申請", "アントラーク", "名詞",
         "Ich habe den Antrag gestern gestellt.", "昨日申請しました。", "男性 (der)",
         "18 行政・手続き", "new-guid-1", "x"],
    ]
    assert REAL_CFG.get("extra_tags") == ["B2_exam"]
    # A later release: notes in the package must be newer than the user's notes
    # ("Update notes: if newer" is the import default).
    real_time = time.time
    monkeypatch.setattr(genanki.package.time, "time", lambda: real_time() + 60)
    new_pkg, _ = build(tmp_path, monkeypatch, NEW_HEADER, new_rows, "new", REAL_CFG["extra_tags"])

    col = Collection(str(tmp_path / "collection.anki2"))
    assert import_pkg(col, new_pkg) == (1, 1)
    note = col.get_note(nid)
    assert note["Japanese"] == "修了・卒業資格"
    assert set(note.tags) == {"09_教育・学習", "B2_exam"}
    assert all(c.ivl == 20 and c.type == 2 for c in note.cards()), "progress lost"

    obsolete = col.find_notes('"note:German B2*" -tag:B2_exam')
    assert [col.get_note(n)["German"] for n in obsolete] == ["abdanken"]
    col.remove_notes(obsolete)
    assert all(c.ivl == 20 for c in col.get_note(nid).cards())
    assert col.note_count() == 2
    col.close()
