# Kenka Bancho Otome 2nd Rumble!! — translation project

An English translation of **Kenka Bancho Otome 2nd Rumble!!** (喧嘩番長 乙女 2nd Rumble!!, PlayStation Vita, Spike Chunsoft, 2019), and the
tools it is built with. It supports the Japanese release, **PCSG01241**, version 01.00.

![Name entry, dialogue, a staredown and a choice in English](docs/screenshots/overview.png)

The first game has its own project: [Kenka Bancho Otome](https://github.com/retro-trans/Kenka-Bancho-Otome).

## Contribute

The whole script is in English, but no human proofreading has been recorded yet, and only April 3 to 20 has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

A test on a real Vita would help most. See [Status](#status) for what still needs a player.

## Play it

**[Download v0.8.0](https://github.com/retro-trans/Kenka-Bancho-Otome-2nd-Rumble/releases/tag/v0.8.0)**, the first public release. It covers:

- All 49,690 lines of story text and 594 choices, including every route.
- Menus, settings, battle text, taunts, tutorials and the help pictures.
- An English keyboard on the name screen, with names of up to 12 letters.

Voices, the manual and the movies stay in Japanese. So do the time of day and the route name in save slots.

The translation is made by machine and no human has proofread it yet. It has only been tested in the Vita3K emulator.

### Apply

You need the original Japanese PKG and its matching licence (`work.bin` or `.rif`) from your own copy.
[How to get work.bin](https://github.com/retro-trans/retro-trans-tools/blob/main/docs/VITA_WORK_BIN.md) (use the folder `PCSG01241`).

| Required input | Size | SHA-256 |
| --- | --- | --- |
| Japanese PKG, PCSG01241 v01.00 | 1,711,690,032 bytes | `ace29ec2c9ac11cfce67c649cfa4fbef7ac4a86c0ca19e3833d6b700e5510f4a` |

**Vita3K, with Retro Trans (Windows):**

1. Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic** and click **Refresh catalog**.
2. Select your PKG and licence, choose a new file name and click **Patch**. Keep 10 GB free.
3. In Vita3K, choose **File > Install .pkg** and select the English PKG and the same licence.
4. Install the name plugin. **You cannot type a name without it.** Download `Kenka-Bancho-Otome-2nd-Rumble-English-v0.8.0-name-plugin.zip`
   and copy `kbo2_name.suprx` and `config.txt` to `ux0/tai` in your Vita3K data folder. If you already have a `config.txt` there, add the
   two lines to it instead.

**By hand:** select `Kenka-Bancho-Otome-2nd-Rumble-English-v0.8.0-Vita-PKG-patches.zip` under **Local patch** on the **Vita** tab of Retro
Trans. Or patch the eight files of a decrypted copy with xdelta3 and `Kenka-Bancho-Otome-2nd-Rumble-English-v0.8.0-file-patches.zip`. Its
README lists the checksums, and it includes the plugin.

**Real Vita:** never tested. The plugin may not load on a console. See the [hardware risks](docs/coverage.md#name-entry).

**Saves:** keep a copy first. A save from an older English build loaded correctly. Saves from the Japanese version have not been tested.

## Translate it

The English is in [work/translation/en/](work/translation/en). To suggest a fix to the story, change the `en` text in `scenario.en.json` and
leave the other fields alone: they tell the build where the line goes. Keep `[主人公]` where it appears, because the game replaces it with the
player's name. The [glossary](work/glossary/kenka.json) lists the names and terms.

The story and choices build from that file. Menu, battle and tutorial text is stored in the matching scripts in [tools/](tools), which
write the other `.en.json` files as a record.

This repository has no Japanese script. The build reads it from your own copy of the game.

## What is here

| Path | Contents |
| --- | --- |
| [docs/coverage.md](docs/coverage.md) | what is translated, what has been checked, and the hardware risks |
| [docs/debug_tools.md](docs/debug_tools.md) | the inspection, build and test tools |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | every version and what changed |
| [tools/](tools) | extraction, build, packaging and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | notes on the interface, and a capture used in a help picture |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [debug_tools_guide.md](debug_tools_guide.md) | how to plan debugging tools for a translation |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need:

- Python 3.11, with UnityPy 1.25.4 installed into `work/qa/python`.
- Rust (`rustc`), for the name screen plugin.
- xdelta3 on the PATH, or its location in the `XDELTA` environment variable.
- Your own decrypted copy of the game, installed in Vita3K. Put it at `work/emulator/vita3k-headless/portable/fs/ux0/app/PCSG01241`.

```sh
uv pip install --target work/qa/python UnityPy==1.25.4 --python 3.11
python -B tools/scenario.py build --write
python -B tools/resources.py --write
python -B tools/menu.py --write
python -B tools/name_native.py
python -B tools/extra_ui.py
python -B tools/tutorials.py --write
python -B tools/prompts.py
python -B tools/patch_game.py
```

Run them in this order. Each tool checks that your files match the original release, and stops if they don't. The last one creates
`work/output/PCSG01241-0.8.0.zip`; create the `work/output` folder first.

To make the release files, run `tools/release.py`. Its first lines explain the three steps.

## Do not sell this

This translation is free. Do not sell it, and do not sell anything made with it: no pre-patched games, no loaded memory cards or consoles, no
paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The English text and docs
are under [CC BY-NC 4.0](LICENSE-TEXT.txt), and the tools are under [PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Spike Chunsoft. This repository has no game files and no Japanese script. You need your
own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced and then
edited by machine passes.

The project relies on [UnityPy](https://github.com/K0lb3/UnityPy), [taiHEN](https://github.com/yifanlu/taiHEN),
[Vita3K](https://github.com/Vita3K/Vita3K) and the [headless Vita3K fork](https://github.com/headless-emu/vita3k/tree/headless). Thank you to
their contributors.

## Status

| | |
| --- | --- |
| Translation | English for 49,690 of 49,690 story lines and 594 of 594 choices |
| Human proofreading | none recorded |
| Playtesting | partial, in Vita3K only |

**Played in English:** April 3 to 20 on the shared route, with fights won and lost, name entry, saving and loading, the maps, the backlog and
part of the Extras menu.

**Not played yet:** everything after April 20, including every character route and ending, and anything on a real Vita.

**Known problems**

- The game sometimes crashes in Vita3K as the opening movie ends. Skipping the movie can also crash the unpatched game.
- Very wide names are cut off on the speaker's name plate and in the backlog. Twelve W's show only ten.
- The time of day and the route name in save slots are in Japanese.

[docs/CHANGELOG.md](docs/CHANGELOG.md) lists every version.
