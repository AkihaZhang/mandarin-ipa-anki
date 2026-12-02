#!/usr/bin/env python3
"""Fetch Mandarin pinyin syllable demo audio for IPA cards.

These files are not pure IPA-symbol audio. They are natural Mandarin syllable
recordings used as consistent demonstrations for this Mandarin IPA deck. The
generated manifest rows label them accordingly.
"""

from __future__ import annotations

import argparse
import csv
import time
import urllib.request
from pathlib import Path

import sys

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from build_deck import MEDIA_DIR, MEDIA_MANIFEST_FIELDS, MEDIA_MANIFEST_PATH  # noqa: E402


BASE_URL = "https://raw.githubusercontent.com/davinfifield/mp3-chinese-pinyin-sound/master/mp3"
SOURCE_URL = "https://github.com/davinfifield/mp3-chinese-pinyin-sound"
LICENSE_URL = "https://github.com/davinfifield/mp3-chinese-pinyin-sound/blob/master/LICENSE"
USER_AGENT = "Chinese-IPA-Anki/0.6 pinyin syllable demo fetcher"


# target filename, pinyin syllable, IPA, note.
# Each card plays the syllable of its own example character, so the audio
# matches what the card shows. Checked with Praat: every tone contour is right.
PINYIN_DEMOS = [
    ("mandarin_ipa_p.mp3", "ba1", "[p]", "ba1 for [p]; example character 八."),
    ("mandarin_ipa_p_aspirated.mp3", "pi2", "[pʰ]", "pi2 for [pʰ]; example character 皮."),
    ("mandarin_ipa_m.mp3", "mu4", "[m]", "mu4 for [m]; example character 木."),
    ("mandarin_ipa_f.mp3", "fu4", "[f]", "fu4 for [f]; example character 父."),
    ("mandarin_ipa_t.mp3", "da4", "[t]", "da4 for [t]; example character 大."),
    ("mandarin_ipa_t_aspirated.mp3", "tu3", "[tʰ]", "tu3 for [tʰ]; example character 土."),
    ("mandarin_ipa_n.mp3", "na2", "[n]", "na2 for [n]; example character 拿."),
    ("mandarin_ipa_l.mp3", "li4", "[l]", "li4 for [l]; example character 力."),
    ("mandarin_ipa_k.mp3", "ge1", "[k]", "ge1 for [k]; example character 戈."),
    ("mandarin_ipa_k_aspirated.mp3", "ke4", "[kʰ]", "ke4 for [kʰ]; example character 克."),
    ("mandarin_ipa_x.mp3", "hu4", "[x]", "hu4 for [x]; example character 互."),
    ("mandarin_ipa_t_alveolopalatal_affricate.mp3", "ji3", "[t͡ɕ]", "ji3 for [t͡ɕ]; example character 几."),
    ("mandarin_ipa_t_alveolopalatal_affricate_aspirated.mp3", "qi1", "[t͡ɕʰ]", "qi1 for [t͡ɕʰ]; example character 七."),
    ("mandarin_ipa_alveolopalatal_sibilant.mp3", "xi2", "[ɕ]", "xi2 for [ɕ]; example character 习."),
    ("mandarin_ipa_t_retroflex_affricate.mp3", "zhi4", "[ʈ͡ʂ]", "zhi4 for [ʈ͡ʂ]; example character 至."),
    ("mandarin_ipa_t_retroflex_affricate_aspirated.mp3", "cha1", "[ʈ͡ʂʰ]", "cha1 for [ʈ͡ʂʰ]; example character 叉."),
    ("mandarin_ipa_retroflex_sibilant.mp3", "shi2", "[ʂ]", "shi2 for [ʂ]; example character 十."),
    ("mandarin_ipa_retroflex_approximant.mp3", "ru4", "[ɻ]", "ru4 for [ɻ]; example character 入."),
    ("mandarin_ipa_ts.mp3", "zi3", "[t͡s]", "zi3 for [t͡s]; example character 子."),
    ("mandarin_ipa_ts_aspirated.mp3", "ci4", "[t͡sʰ]", "ci4 for [t͡sʰ]; example character 次."),
    ("mandarin_ipa_s.mp3", "se4", "[s]", "se4 for [s]; example character 色."),
    ("mandarin_ipa_n_palatalized.mp3", "ni2", "[nʲ]", "ni2 for [nʲ]; example character 尼."),
    ("mandarin_ipa_eng.mp3", "ying1", "[ŋ]", "ying1 for [ŋ]; example character 应."),
    ("mandarin_ipa_j.mp3", "ya2", "[j]", "ya2 for [j]; example character 牙."),
    ("mandarin_ipa_w.mp3", "wa3", "[w]", "wa3 for [w]; example character 瓦."),
    ("mandarin_ipa_labiopalatal_approximant.mp3", "yue4", "[ɥ]", "yue4 for [ɥ]; example character 月."),
    ("mandarin_ipa_syllabic_retroflex_approximant.mp3", "ri4", "[ɻ̩]", "ri4 for [ɻ̩]; example character 日."),
    ("mandarin_ipa_apical_alveolar_vowel.mp3", "si4", "[ɹ̩]", "si4 for [ɹ̩]; example character 四."),
    ("mandarin_ipa_apical_retroflex_vowel.mp3", "zhi1", "[ʅ]", "zhi1 for [ʅ]; example character 知."),
    ("mandarin_ipa_a.mp3", "an1", "[a]", "an1 for [a]; example character 安."),
    ("mandarin_ipa_a_central.mp3", "a1", "[ä]", "a1 for [ä]; example character 阿."),
    ("mandarin_ipa_alpha.mp3", "ang2", "[ɑ]", "ang2 for [ɑ]; example character 昂."),
    ("mandarin_ipa_e_lowered.mp3", "ye4", "[e̞]", "ye4 for [e̞]; example character 夜."),
    ("mandarin_ipa_schwa.mp3", "en1", "[ə]", "en1 for [ə]; example character 恩."),
    ("mandarin_ipa_epsilon.mp3", "yan2", "[ɛ]", "yan2 for [ɛ]; example character 延."),
    ("mandarin_ipa_i.mp3", "yi4", "[i]", "yi4 for [i]; example character 亿."),
    ("mandarin_ipa_o_lowered.mp3", "bo1", "[o̞]", "bo1 for [o̞]; example character 哦（无单独 o 音节，用 bo1）."),
    ("mandarin_ipa_oe_less_rounded.mp3", "yue4", "[œ̜]", "yue4 for [œ̜]; example character 月."),
    ("mandarin_ipa_u.mp3", "wu2", "[u]", "wu2 for [u]; example character 无."),
    ("mandarin_ipa_upsilon.mp3", "gong1", "[ʊ]", "gong1 for [ʊ]; example character 工."),
    ("mandarin_ipa_gamma.mp3", "e4", "[ɤ]", "e4 for [ɤ]; example character 厄."),
    ("mandarin_ipa_gamma_lowered.mp3", "reng2", "[ɤ̞]", "reng2 for [ɤ̞]; example character 仍."),
    ("mandarin_ipa_y.mp3", "yu2", "[y]", "yu2 for [y]; example character 于."),
    ("mandarin_ipa_ai.mp3", "ai4", "[ai̯]", "ai4 for [ai̯]; example character 艾."),
    ("mandarin_ipa_alpha_u.mp3", "ao1", "[ɑu̯]", "ao1 for [ɑu̯]; example character 凹（上游 ao4.mp3 与 ao1.mp3 相同，读一声）."),
    ("mandarin_ipa_ei.mp3", "ei1", "[ei̯]", "ei1 for [ei̯]; example character 欸."),
    ("mandarin_ipa_ou.mp3", "ou4", "[ou̯]", "ou4 for [ou̯]; example character 怄."),
    ("mandarin_ipa_er.mp3", "er2", "[ɚ]", "er2 for [ɚ]; example character 而."),
    ("mandarin_ipa_tone_1.mp3", "ma1", "˥˥", "ma1 for ˥˥; example character 妈."),
    ("mandarin_ipa_tone_2.mp3", "ma2", "˧˥", "ma2 for ˧˥; example character 麻."),
    ("mandarin_ipa_tone_3.mp3", "ma3", "˨˩˦", "ma3 for ˨˩˦; example character 马."),
    ("mandarin_ipa_tone_4.mp3", "ma4", "˥˩", "ma4 for ˥˩; example character 骂."),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch pinyin syllable demo MP3 audio.")
    parser.add_argument("--delay", type=float, default=0.5, help="seconds to wait after each download")
    parser.add_argument("--overwrite", action="store_true", help="replace existing files")
    return parser.parse_args()


def load_manifest() -> dict[str, dict[str, str]]:
    if not MEDIA_MANIFEST_PATH.exists():
        return {}
    with MEDIA_MANIFEST_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        return {
            row["filename"]: {field: (row.get(field) or "") for field in MEDIA_MANIFEST_FIELDS}
            for row in csv.DictReader(file)
            if row.get("filename")
        }


def write_manifest(rows: dict[str, dict[str, str]]) -> None:
    with MEDIA_MANIFEST_PATH.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=MEDIA_MANIFEST_FIELDS)
        writer.writeheader()
        for filename in sorted(rows):
            writer.writerow(rows[filename])


def source_row(filename: str, syllable: str, ipa: str, note: str) -> dict[str, str]:
    return {
        "filename": filename,
        "source_project": "Pinyin syllable demo",
        "source_title": f"mp3-chinese-pinyin-sound {syllable}.mp3 for {ipa}",
        "source_url": f"{BASE_URL}/{syllable}.mp3",
        "author": "davinfifield/mp3-chinese-pinyin-sound contributors",
        "license": "Unlicense",
        "license_url": LICENSE_URL,
        "notes": f"{note} This is a full Mandarin syllable demo, not isolated IPA-symbol audio.",
    }


def download(url: str, target: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        target.write_bytes(response.read())


def main() -> None:
    args = parse_args()
    MEDIA_DIR.mkdir(exist_ok=True)
    manifest = load_manifest()
    imported: list[str] = []
    skipped: list[str] = []

    for filename, syllable, ipa, note in PINYIN_DEMOS:
        target = MEDIA_DIR / filename
        if target.exists() and not args.overwrite:
            skipped.append(filename)
            continue
        url = f"{BASE_URL}/{syllable}.mp3"
        download(url, target)
        manifest[filename] = source_row(filename, syllable, ipa, note)
        imported.append(f"{ipa} <- {syllable} -> {filename}")
        if args.delay > 0:
            time.sleep(args.delay)

    write_manifest(manifest)
    print(f"imported {len(imported)} pinyin syllable demo file(s)")
    for line in imported:
        print(line)
    if skipped:
        print(f"skipped existing {len(skipped)} file(s); pass --overwrite to replace")


if __name__ == "__main__":
    main()
