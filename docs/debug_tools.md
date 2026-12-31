# PCSG01241 offline tools · 0.1.0

Run with Python 3.11 from the project root. Commands default to dry runs. Review output before using `--write`.

## Verify and preview the title

```powershell
python -B tools/title.py --full
python -B tools/title.py --write
python -B tools/test_localization.py -v
```

The input is the single original PKG in `work/output`. The full check verifies the complete package. Other runs check size, content ID and metadata hash. The tool parses little-endian SFO entries, checks index, key and value bounds, rejects overlaps, and preserves unrelated fields.

| ID | Offset in SFO | Capacity including NUL | English bytes including NUL |
| --- | ---: | ---: | ---: |
| sfo.STITLE | 0x468 | 52 | 32 |
| sfo.TITLE | 0x49C | 128 | 32 |

These are file offsets. Guest addresses are unknown. `--write` exports `work/source/title.json`, seeds the bilingual `work/translation/en/title.json` only when absent, and writes a standalone `work/qa/0.1.0/title-preview.sfo`. The rebuild reads the English export. After editing a bilingual file, refresh that export first.

```powershell
python -B tools/strip_jp.py work/translation/en/title.json
python -B tools/strip_jp.py work/translation/en/title.json --write
python -B tools/title.py
```

The exporter accepts flat records and retains only ID, source hash, English and review stage. Use it for this title schema. Extend it for any new token or layout fields before using it on later formats. Check the English copy manually before committing. Keep source, bilingual files, QA binaries, license material and captures private.

## Package and controller

`tools/patch_game.py` finds xdelta3 on the PATH, or through the `XDELTA` environment variable. `tools/play_vita.py` also needs the Vita3K controller script, which is not in this repository. `tools/smoke_vita.py` works without it.

## Locate assets

```powershell
python -B tools/inventory.py work/qa/0.1.0 --term 'Kenka Bancho Otome 2nd Rumble!!'
python -B tools/inventory.py incoming/PCSG01241
python -B tools/inventory.py incoming/PCSG01241 --write
python -B tools/inventory.py incoming/PCSG01241 --term '獅子吼'
```

The first command reproduces two hits at 1128 and 1180 in the local preview. The other commands need readable files. With a base SFO present, a fingerprint mismatch stops the scan. Without one the manifest marks the revision unverified. The scanner reports file size, SHA-256, signature, extension, exact matches, possible encodings and the first five byte offsets per pattern. The full manifest goes to `work/source/inventory.json`. A single-term run with `--write` uses `work/source/search.json`.

Patterns cover CP932, UTF-8 and both UTF-16 byte orders. Exact byte matches can occur by chance. Compressed archives, control tokens, graphic text and custom encodings require separate inspection. The scanner does not unpack archives, determine dialogue coverage or infer renderer limits.

## Headless Vita3K build

The Windows x64 Release build is in `work/emulator/vita3k-headless`. Its source is in `work/emulator/src`, and Ninja uses `work/emulator/build`. The build uses Visual Studio 2022 Community, Qt 6.11.2 and the fork revision below. Discord Rich Presence is disabled. The build and setup scripts run from the project root.

```powershell
./tools/build_vita.ps1
python -B tools/play_vita.py
```

The build script checks out the pinned source and submodules, fetches the Qt modules when needed, and copies the executable, assets, dependencies and matching clients into the runtime. See `work/emulator/configure.log` and `work/emulator/build.log`. The local executable SHA-256 is `afd552aec074b7f5b1a421d7d1b66b69b2a955dcfed104d03b9f14a92c5951e1`.

For a new empty portable profile, `./tools/setup_vita.ps1` installs the two verified files in `work/emulator`. The [Sony 3.74 update](https://www.playstation.com/en-us/support/hardware/psvita/system-software/) is saved as `PSVUPDAT.PUP`. The [Sony system-data package](http://fus01.psp2.update.playstation.net/update/psp2/list/us/psp2-updatelist.xml) is saved as `systemdata.PUP`. Both logs reached 100%. The installed profile contains `vs0`, `os0` and `sa0/data/font/pgf/jpn0.pgf`.

## Live debugging status

The project uses the [headless-emu fork](https://github.com/headless-emu/vita3k/blob/baf876a3ce3996eafa95e539369928e3dc0ca731/docs/headless.md). Both Python clients were verified against the fork's Git blob IDs and imported successfully. The controller requires a portable installation with firmware, the headless executable and an installed game.

```powershell
python -B tools/play_vita.py
python -B tools/play_vita.py --launch
```

The first command checks the project profile at `work/emulator/vita3k-headless`. Pass `--root` to select a different portable installation. The launcher checks the base SFO hash and flags an update folder for review. With `--launch` it runs the skill controller using a temporary profile copy and a timestamped capture directory under `work/ui`. Enter `quit` to close the session.

The built executable returned exit code 0 for `--help` and listed `--headless`, `--headless-gdb` and `--api-port`. The test command `Vita3K.exe --headless -r PCSG01241 --api-port 18766` reached the installed-title check and exited with code 4 because `portable/fs/ux0/app/PCSG01241` is absent. A guest session and the live API still need a game installation.

The installed game now passes the launcher checks. No savestates, checkpoints, input breakpoints, safe scratch areas, live addresses or hot reload have been established.

## Managed code

The game executes MonoAssembliesPSP2.suprx, not the instructions in Assembly-CSharp.dll. Decompile the DLL to read the logic, but patch only its text strings in place. Test any change to game text by checking the screen, since an ineffective edit still boots normally.

`python -B tools/name_native.py` builds the plugin that patches the native module in memory. It needs rustc. Output goes to `work/qa/<build>/tai/`. `tools/name_scene.py` holds the name entry layout and is applied by `tools/resources.py`. Run name_native before patch_game. `tools/smoke_vita.py` installs the plugin in the disposable profile. The emulator log lists each change as it is applied.

## Current preview

Run `python -B tools/scenario.py build --write`, `python -B tools/resources.py --write`, `python -B tools/menu.py --write` and `python -B tools/patch_game.py` in that order after exporting English translations. The three deltas are verified against clean originals and bundled under `work/output`. Run `python -B tools/smoke_vita.py` to boot an isolated copy without pausing during the opening movie. The script waits for playback, presses Cross and pauses on the title screen. Enter `CIRCLE 120` to open the menu, then `CIRCLE 120`, `START 60`, `LEFT 30`, `CIRCLE 450` to start with the default name. Commands use a button followed by settling ticks. Enter `quit` to close.

Pausing during playback followed by Cross reproduced an access violation on both original and patched files. The continuous test reached the menu and school gate in 0.1.2. Captures under `work/ui/0.1.2-continuous-20261229T080428.153164Z` include 1801, 1846, 1896 and 1947 for menu states, 3510 for Male Student, 9362 for Hikaru, 14111 for Haruo Sakaguchi and 17170 for Totomaru Minowa. The last label nearly fills the name box. Test longer labels before extending coverage.

## Historical scenario preview 0.1.1

Python 3.11 uses UnityPy 1.25.4 under `work/qa/python`. Run from the project root. Extraction and build commands preview by default. The opening script creates the first working batch only if absent.

```powershell
uv pip install --target work/qa/python UnityPy==1.25.4 --python 3.11
python -B tools/scenario.py extract --write
python -B tools/scenario.py baseline
python -B tools/unity_assets.py --write
python -B tools/opening.py --write
python -B tools/strip_jp.py work/translation/en/scenario.json --write
python -B tools/scenario.py build --write
python -B tools/font_check.py --size 24
$original = 'work/emulator/vita3k-headless/portable/fs/ux0/app/PCSG01241/Media/StreamingAssets/scenario/scenario01'
xdelta3 -e -s $original work/qa/0.1.1/Media/StreamingAssets/scenario/scenario01 work/output/PCSG01241-0.1.1-scenario01.xdelta
xdelta3 -d -s $original work/output/PCSG01241-0.1.1-scenario01.xdelta work/qa/0.1.1/verified-scenario01
$env:SDL_JOYSTICK_DIRECTINPUT='0'
python -B -u tools/play_vita.py --preview --launch
```

Use fresh output paths for xdelta. The launcher checks the decoded bundle against the build and copies it into a disposable profile. The original bundle SHA-256 is `acb3fbfbbea6ab6763327555acf81c00477ea5157e0977b67baf032d1296432d`. The rebuilt and decoded hashes equal `f84de1e01ae240d1baaa5d71819bb499a5796545737de655caeed4caaf9648c1`. UnityFS compression changes the byte stream. The unchanged rebuild preserved all 854 object payloads and container mappings.

The preview run used Vulkan at 960 × 544. Press Cross during the opening movie, then Circle at the title and Circle on New Game. Press Start to accept the default name, select Yes with Left and confirm with Circle. Advance with Circle. See captures 0014, 0018, 0025, 0028, 0030 and 0032. The first 14 translated lines fit. The third line in capture 0030 spans approximately x=210–854 at y=515–535. Keep the advance indicator near x=890 clear. The existing Rodin Pro fonts have proportional Latin widths. The 24 px test is an estimate. Choice widths still need measurement. The game renders Japanese speaker labels separately.

Once an installed test copy is available, use the muted headless Vita3K skill with an isolated profile under `work/emulator`. Check the base and update folders. Capture original screens, the session log and button route under a fresh run ID. Recheck each region in `work/ui/reference.json` at native resolution. Measure short and long lines, player-name expansion, choice widths, battle prompts and inline icons in the actual renderer before scaling up. Keep each branch and ending separate in the coverage report.
