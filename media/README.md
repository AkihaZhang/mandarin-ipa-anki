# media/

本目录保存会被打包进 Anki 卡组的 MP3 音频。`build_deck.py` 中的 `INCLUDE_AUDIO = True`，但卡片正面模板不包含 `Audio` 字段，音频只出现在背面。

音频来源策略：

1. 优先使用卡片例字的普通话音节录音（`scripts/fetch_pinyin_syllable_audio.py`）。
2. 普通话里没有单独音节的音，才用 Wikimedia Commons 的 IPA 录音（`scripts/fetch_ipa_audio.py`），卡背标明“非普通话发音”。
3. 卡背会说明音节是否只有这个音，见根目录 README 的“音频”一节。
4. 每个 MP3 都必须在 `audio_manifest.csv` 中登记来源、作者和许可信息。
5. 找不到准确的录音时不放音频，不用“最接近的音节”凑数。儿化韵、`[ɉ]` 和轻声目前没有音频，原因见根目录 README 的“音频”一节。

`audio_manifest.csv` 字段：

```text
filename,source_project,source_title,source_url,author,license,license_url,notes
```

重新抓取音频：

```bash
.venv/bin/python scripts/fetch_ipa_audio.py --clear-media --overwrite --delay 25
```

这个脚本对在线音频下载使用单线程和 25 秒间隔。普通话音节示范音频从本地 `_sources/` zip 文件读取。
