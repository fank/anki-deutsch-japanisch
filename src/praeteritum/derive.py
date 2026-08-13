#!/usr/bin/env python3
"""Derive the Präteritum conjugation deck data (notes.csv) from src/verbs/notes.csv.

One-off generator: the resulting notes.csv is checked in and reviewed;
the deck build reads only the CSV, never this script.

Usage: python src/praeteritum/derive.py
"""

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
VERBS_CSV = os.path.join(HERE, "..", "verbs", "notes.csv")
OUT_CSV = os.path.join(HERE, "notes.csv")

DECK_BASE = "ドイツ語 過去形ドリル"


def conjugate_praeteritum(stem):
    """Expand a 1st/3rd-person Präteritum stem to all six person forms.

    German preterite endings: ich/er –, du -st, wir/sie -en, ihr -t,
    with e-insertion after d/t (du fandest) and after sibilants only in
    the du-form (du lasest, but ihr last). Weak stems already ending in
    -e (brachte, schrie) take -st/-n/-t so no vowel doubles.
    """
    if stem.endswith("e"):
        du, wir, ihr = stem + "st", stem + "n", stem + "t"
    elif stem[-1] in "dt":
        du, wir, ihr = stem + "est", stem + "en", stem + "et"
    elif stem[-1] in "sßzx" or stem.endswith("sch"):
        du, wir, ihr = stem + "est", stem + "en", stem + "t"
    else:
        du, wir, ihr = stem + "st", stem + "en", stem + "t"
    return {"ich": stem, "du": du, "er": stem, "wir": wir, "ihr": ihr, "sie": wir}


def weak_praeteritum_stem(infinitive):
    """Build the weak (regular) Präteritum stem: mach-te, arbeit-ete."""
    if infinitive.endswith("eln") or infinitive.endswith("ern"):
        stem = infinitive[:-1]
    elif infinitive.endswith("en"):
        stem = infinitive[:-2]
    else:
        stem = infinitive[:-1]
    # -ete after d/t, and after m/n preceded by an obstruent (öffnete, regnete)
    # but not after vowels or l/r/m/n/h (wohnte, lernte).
    if stem[-1] in "dt" or (stem[-1] in "mn" and stem[-2] not in "aeiouäöülrmnh"):
        return stem + "ete"
    return stem + "te"


# Common weak verbs added as regular-conjugation pattern examples.
# (infinitive, japanese, reading, example_de, example_jp)
WEAK_VERBS = [
    ("machen", "する・作る", "マッヘン", "Er machte seine Hausaufgaben.", "彼は宿題をした。"),
    ("lernen", "学ぶ", "レルネン", "Sie lernte jeden Tag Deutsch.", "彼女は毎日ドイツ語を学んだ。"),
    ("wohnen", "住む", "ヴォーネン", "Wir wohnten damals in Berlin.", "私たちは当時ベルリンに住んでいた。"),
    ("kaufen", "買う", "カウフェン", "Ich kaufte frisches Brot.", "私は新鮮なパンを買った。"),
    ("spielen", "遊ぶ・演奏する", "シュピーレン", "Die Kinder spielten im Garten.", "子供たちは庭で遊んだ。"),
    ("arbeiten", "働く", "アルバイテン", "Er arbeitete bis spät in die Nacht.", "彼は夜遅くまで働いた。"),
    ("fragen", "尋ねる", "フラーゲン", "Sie fragte nach dem Weg.", "彼女は道を尋ねた。"),
    ("sagen", "言う", "ザーゲン", "Er sagte kein Wort.", "彼は一言も言わなかった。"),
    ("hören", "聞く", "ヘーレン", "Wir hörten laute Musik.", "私たちは大きな音楽を聞いた。"),
    ("suchen", "探す", "ズーヘン", "Ich suchte meinen Schlüssel.", "私は鍵を探した。"),
    ("brauchen", "必要とする", "ブラウヘン", "Sie brauchte mehr Zeit.", "彼女はもっと時間が必要だった。"),
    ("leben", "生きる・暮らす", "レーベン", "Meine Großeltern lebten auf dem Land.", "私の祖父母は田舎で暮らしていた。"),
    ("lieben", "愛する", "リーベン", "Sie liebte klassische Musik.", "彼女はクラシック音楽を愛していた。"),
    ("kochen", "料理する", "コッヘン", "Mein Vater kochte am Wochenende.", "父は週末に料理をした。"),
    ("reisen", "旅行する", "ライゼン", "Wir reisten letzten Sommer nach Japan.", "私たちは去年の夏、日本へ旅行した。"),
    ("zeigen", "見せる", "ツァイゲン", "Er zeigte mir die Stadt.", "彼は私に街を見せてくれた。"),
    ("warten", "待つ", "ヴァルテン", "Ich wartete eine Stunde auf den Bus.", "私はバスを1時間待った。"),
    ("öffnen", "開ける", "エフネン", "Sie öffnete langsam die Tür.", "彼女はゆっくりドアを開けた。"),
    ("erklären", "説明する", "エアクレーレン", "Der Lehrer erklärte die Grammatik.", "先生は文法を説明した。"),
    ("erzählen", "物語る・話す", "エアツェーレン", "Oma erzählte eine Geschichte.", "おばあちゃんは物語を話した。"),
    ("bezahlen", "支払う", "ベツァーレン", "Er bezahlte die Rechnung.", "彼は勘定を支払った。"),
    ("besuchen", "訪問する", "ベズーヘン", "Wir besuchten unsere Freunde.", "私たちは友人を訪ねた。"),
    ("glauben", "信じる・思う", "グラウベン", "Ich glaubte ihm nicht.", "私は彼を信じなかった。"),
    ("holen", "取ってくる", "ホーレン", "Sie holte die Kinder von der Schule.", "彼女は学校へ子供たちを迎えに行った。"),
    ("legen", "置く・横たえる", "レーゲン", "Er legte das Buch auf den Tisch.", "彼は本を机の上に置いた。"),
    ("stellen", "立てて置く", "シュテレン", "Ich stellte die Vase ans Fenster.", "私は花瓶を窓際に置いた。"),
    ("setzen", "座らせる・置く", "ゼッツェン", "Sie setzte das Kind auf den Stuhl.", "彼女は子供を椅子に座らせた。"),
    ("führen", "導く・案内する", "フューレン", "Er führte uns durch das Museum.", "彼は私たちを博物館の中を案内した。"),
    ("feiern", "祝う", "ファイアン", "Wir feierten seinen Geburtstag.", "私たちは彼の誕生日を祝った。"),
    ("dauern", "続く・かかる", "ダウアン", "Der Film dauerte drei Stunden.", "映画は3時間続いた。"),
]

HEADER = """#separator:Tab
#html:true
#notetype column:1
#deck column:2
#tags column:16
"""


def read_strong_verbs():
    verbs = []
    with open(VERBS_CSV, "r", encoding="utf-8") as f:
        rows = [line.rstrip("\n") for line in f if not line.startswith("#")]
    for row in csv.reader(rows, delimiter="\t"):
        if not row or row[0] != "Verb":
            continue
        verbs.append({
            "infinitive": row[2], "praeteritum": row[4],
            "japanese": row[7], "reading": row[8],
            "level": row[15], "ablaut_class": row[16],
        })
    return verbs


def make_row(infinitive, stem, japanese, reading, pattern, example_de, example_jp, level):
    forms = conjugate_praeteritum(stem)
    deck = f"{DECK_BASE}::{level}"
    tag = f"{level}_過去形"
    return ["Praeteritum", deck, infinitive,
            forms["ich"], forms["du"], forms["er"],
            forms["wir"], forms["ihr"], forms["sie"],
            japanese, reading, pattern,
            example_de, example_jp, level, tag]


def main():
    out_rows = []
    for v in read_strong_verbs():
        out_rows.append(make_row(
            v["infinitive"], v["praeteritum"], v["japanese"], v["reading"],
            v["ablaut_class"], "", "", v["level"]))
    for inf, jp, reading, ex_de, ex_jp in WEAK_VERBS:
        out_rows.append(make_row(
            inf, weak_praeteritum_stem(inf), jp, reading, "規則変化 (-te)",
            ex_de, ex_jp, "A1"))

    level_order = {lv: i for i, lv in enumerate(["A1", "A2", "B1", "B2", "C1", "C2"])}
    out_rows.sort(key=lambda r: (level_order[r[14]], r[2]))

    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER)
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerows(out_rows)
    print(f"Wrote {len(out_rows)} rows to {OUT_CSV}")


if __name__ == "__main__":
    main()
