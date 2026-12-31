# Changelog

## 0.8.0 - 2026-12-31
- First public release. The eight patched game files are identical to 0.1.48.
- Fixed the plugin so that a save with the Japanese default name also becomes Hinako when it is loaded from the story menu. Checked the name plate and backlog in Vita3K.
- Added a Vita3K package for Retro Trans Automatic, which builds an English PKG from the original one. The name entry plugin is a separate download.
- Verified all eight deltas. Retro Trans 0.5.30 built the English PKG, installed it in a separate Vita3K and matched all 191 files.

## 0.1.48 - 2026-12-31
- Rebuilt name entry with one English keyboard, following the first game. Letters are typed directly without a popup. Names hold up to 12 letters and cannot start with a space.
- The default name is Hinako. The speaker plate shows Hinako Nakayama, or the given name alone when it is longer than six letters. New saves show the given name. Older saves with the Japanese default load as Hinako.
- Added the English confirmation prompt and the red Kotobuki Girls' High seal. Removed the category captions and the default-name note.
- This build needs the taiHEN plugin in `tai/`. The keyboard does not work without it. The plugin has not been tested on a real Vita.
- Verified all eight deltas. Checked typing, limits, reset, confirm, cancel, dialogue, backlog, save and load in Vita3K.

## 0.1.47 - 2026-12-31
- Removed the 0.1.45 name and route changes. They edited instructions in Assembly-CSharp.dll, but the game runs native code from MonoAssembliesPSP2.suprx, so the edits had no effect and left wrong route names in the save-slot strings.
- New saves use an English title and a numeric date. The heroine's default name, time of day and route names in the slot stay in Japanese.
- Verified all eight deltas. The assembly differs from the original only in its text strings. Checked the April 18 choice, new saves and April 20 in Vita3K.

## 0.1.46 - 2026-12-31
- Shortened 12 choices that were too wide for the choice bar. Withdrawn because it carried the 0.1.45 route-name error.

## 0.1.45 - 2026-12-31
- Centered the two-line prompts. Tried an English default name and save-slot text. Withdrawn. See 0.1.47.

## 0.1.44 - 2026-12-31
- Replaced oversized duplicate expression lettering with colored highlights. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.43 - 2026-12-31
- Removed the original text from the active Kira tab using the surrounding texture. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.42 - 2026-12-31
- Translated the three on-screen defeat menu fields in Media/level3. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.41 - 2026-12-31
- Cleaned the selected Kira tab and still-viewer controls, simplified expression highlights and revised the help illustration. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.40 - 2026-12-31
- Translated the retry menu and Extras cards. Adjusted gallery tabs, map arrows, status gauges, reaction text and expression art. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.39 - 2026-12-31
- Shortened the timed taunts and spaced the fragments. Translated four mission cards, the timer and the skill gauge. Revised map, expression and status illustrations. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.38 - 2026-12-31
- Shortened 117 long dialogue rows and four choices, including Nozomi’s line in the entrance ceremony flashback. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.37 - 2026-12-31
- Revised taunt choices, added nine system prompts and moved the English name guide below the rule. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.36 - 2026-12-31
- Added an English default-name guide, keyboard category labels and calendar graphics. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.35 - 2026-12-31
- Translated eleven illustrated tutorials in cg01. The preview contains 49,690 story lines and 594 choices.
- Verified all eight deltas and 2,390 battle and branch commands.

## 0.1.34 - 2026-12-31
- Restored the 84 background lookup keys after the black screen on 0.1.33. Translated the Options button guides and three tutorial speech bubbles. The preview contains 49,690 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.33 - 2026-12-31
- Added 2,249 individual character event lines and reviewed the 205 distinct choice labels. The preview contains 49,690 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.32 - 2026-12-31
- Added 2,816 lines through both outcomes of Tenma’s final rematch. The preview contains 47,441 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.31 - 2026-12-29
- Added 3,207 lines through Houoh’s ending, including the family history and both letters from Yukie. The preview contains 44,625 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.30 - 2026-12-29
- Added 2,345 lines through the Houoh and Tenma friendship ending. The preview contains 41,418 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.29 - 2026-12-29
- Added 4,366 lines through the Houoh and Tenma Christmas party, including the Shishiku Championship and the warehouse confrontation. The preview contains 39,073 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.28 - 2026-12-29
- Added 3,285 lines through Mirako’s graduation ending. The preview contains 34,707 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.27 - 2026-12-29
- Added 2,987 lines through Kira’s graduation ending. The preview contains 31,422 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.26 - 2026-12-29
- Added 2,764 lines through the Kira and Mirako friendship ending. The preview contains 28,435 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.25 - 2026-12-29
- Added 912 November lines and the first 554 lines of the Kira and Mirako friendship path. The preview contains 25,671 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.24 - 2026-12-29
- Added 1,046 September and 1,381 October lines from the Kira and Mirako group, including all festival alternatives. The preview contains 24,205 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands.

## 0.1.23 - 2026-12-29
- Finished Konparu's route through the March epilogue. All 12,066 lines of the Totomaru and Konparu group are now in English, including the friendship and individual endings.
- Added 3,406 lines for a total of 21,778 story lines and 594 choices. Verified all seven deltas and 2,390 commands.

## 0.1.22 - 2026-12-29
- Completed Totomaru's individual route, adding 2,950 lines from December through graduation. The preview includes 18,372 story lines and 594 choices.
- Checked the default and custom name paths, verified all seven deltas and compared 2,390 battle and branch commands against the original.

## 0.1.21 - 2026-12-29
- Finished the shared December scene and the friendship branch through the end of the school year. Added 2,136 lines, bringing the preview to 15,422 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands. Retained ten older patch versions.

## 0.1.20 - 2026-12-29
- Added 951 November lines on the Totomaru and Konparu route. Included all six Hokkaido trip choice branches, the hotel confrontation and the return home. The preview contains 13,286 story lines and 594 choices.
- Verified all seven deltas and 2,390 battle and branch commands. Confirmed the English student ID card in headless Vita3K on 0.1.19.

## 0.1.19 - 2026-12-29
- Added 2,463 story lines through the end of October in the Totomaru and Konparu route, including the proposed merger, festival preparation, the haunted house and the aftermath. Verified 12,335 story lines, 594 choices and 2,390 battle and branch commands.
- Added 28 name card, scenario replay and gallery captions, plus three strings for name confirmation and input length. The seven deltas reproduced the expected files. The keyboard still has its original character sets and the default name still displays in Japanese.
- Updated the headless startup test to wait for the movie player to unload by name. Its numerical ID varies between runs.

## 0.1.18 - 2026-12-29
- Localized 323 replay titles, 140 scenario list captions and 84 location names. Checked scene names, flags and replay references against the source.
- Added 66 battle sprite edits for the nine taunt categories, fight objectives, button guide, and impact lettering. Checked the decoded sprite sheets and four deltas. Battle timing and the small punctuation effects need live review.

## 0.1.17 - 2026-12-29
- Added 2,125 optional conversation lines, 160 lines for the first September scene in Totomaru and Konparu's route, and the four-line defeat ending. Reviewed choice wording against the replies, including Mirako's discussion of his group and Tenma's summer plans.
- Verified 9,872 story lines, 594 choices, 2,390 battle and branch commands and all four deltas.

## 0.1.16 - 2026-12-29
- Completed the shared August story with 1,666 more lines, including the camping choices and all three overnight branches. The preview contains 7,583 story lines and 594 choices.
- Verified all four deltas against the rebuilt files and compared 2,390 battle and branch commands. The three campsite endings lead to the September openings for Totomaru and Konparu, Mirako and Kira, and Houoh and Tenma.

## 0.1.15 - 2026-12-29
- Completed July with 819 more story lines. Added the Tanabata dinner, summer plans, Somen Slide, optional fights and alternate ending. Verified 6,511 scenario records and four deltas.
- Adjusted the selected Yes and No sprites to cover the underlying label. Verified the No highlight in headless Vita3K. A slight color variation remains on the brush stroke.

## 0.1.14 - 2026-12-29
- Added 352 story lines covering the July 2 conversation, July 5 and 7 and the first 160 lines of the Tanabata concert and wishes. Verified 5,692 scenario records.
- Translated 12 managed dialog strings, including Quick Save, Quick Load, skip, rewind, settings and return prompts. Added a fourth xdelta for the managed assembly. Verified the English Quick Save prompt and both selection states on a fresh boot.

## 0.1.13 - 2026-12-29
- Finished June with 442 more lines. Added the school closure discussion, Tenma's visit, concert invitation, mission scenes and alternate ending. The patch contains 4,746 story lines and 594 choices.
- Corrected the name substitution at `00_06_16:222` and aligned the default-name variant. Added import-time validation for runtime tokens. Verified all three deltas and 2,390 battle and branch commands.

## 0.1.12 - 2026-12-29
- Added 1,291 lines through June 8, covering the Death Parade, sports festival, Tenma's challenge and the school closure announcement. Verified 4,898 scenario entries and all three xdelta files.
- Compared 2,390 battle, transition and branch commands with the installed original. All matched.

## 0.1.11 - 2026-12-29
- Completed the May scripts with 885 additional story lines, including the Hasu High confrontation, the study session, the alternate ending, missions and conversations. Total coverage is 3,013 story lines and 594 choices.
- Added Vita system dialog capture to the headless test tool. Verified 3,607 scenario records, both resource atlases and all three deltas.
- Saved the opening narration in slot 1, advanced and loaded the original line in headless Vita3K. Slot metadata remains Japanese.

## 0.1.10 - 2026-12-29
- Added 668 story lines through May 3. Finished the sparring scene, Golden Week plans, the shopping trip and Houoh's conversation with the twins. Verified the default and custom name variants, all 2,722 scenario records and the three patch files.

## 0.1.9 - 2026-12-29
- Completed the April scripts with 255 lines, including the April 28 scene, the alternate ending, six mission scripts and three conversations. Added English controls, map headings and navigation arrows. Verified 2,054 scenario entries and 128 UI sprites alongside the eight title sprites.

## 0.1.8 - 2026-12-29
- Added 273 lines through the April 21 duel, including the April 17 map detour. Localized 30 map bubbles, 12 story menu states, two skip indicators and the backlog controls. Verified the two streamed atlases and all three patch files.

## 0.1.7 - 2026-12-29
- Added 165 lines across two map detours and the April 12 scenes before and after battle 43. Repositioned the Options heading. Verified three deltas and 1,526 scenario records.

## 0.1.6 - 2026-12-29
- Finished the fourth opening scene with 110 lines covering Tenma's challenge, Houoh's visit and the twins' argument. Added 18 sprites for the Options heading, skip values, system voices and confirmation buttons.
- Verified Read and All selection, the Totomaru voice selector and the Options heading in headless Vita3K. The heading touched the left edge.

## 0.1.5 - 2026-12-29
- Added 160 story lines, the remaining 592 choice labels and 60 settings sprites. Checked all three settings pages in headless Vita3K. Choice wording awaits contextual review.

## 0.1.4 - 2026-12-29
- Finished the entrance ceremony with 120 lines. Added 2,160 taunt fragments and 478 populated reactions, preserving score flags and voice IDs. Verified table readback and reached Sound settings in headless Vita3K.

## 0.1.3 - 2026-12-29
- Added 205 lines through the school gate and entrance ceremony. Rebuilt 379 scenario records and verified all three xdelta files against the installed base.
- Cold booted the preview in headless Vita3K and confirmed the English title menu and opening narration. The latest addition still needs in-game review.

## 0.1.2 - 2026-12-29
- Added 89 lines, English speaker labels and four title menu captions in both highlight states.
- Translated BattleTalk and BattleLoseTalk. Preserved empty fields, voice identifiers and embedded line breaks. Verified the PSARC and Unity object round trips.
- Added a continuous headless startup test after reproducing a video shutdown fault on the original game. Verified all title menu states and the story through the school gate.

## 0.1.1 - 2026-12-29
- Verified the installed revision, extracted 853 scenario TextAssets and inventoried Unity resources and fonts.
- Translated 80 opening lines, two choices and three player-name variants. Verified the xdelta against the installed original and checked the first 14 English lines in headless Vita3K.
- Speaker names, menus, later scenes and hardware compatibility remain pending.

## 0.1.0 - 2026-12-29
- Added 24 provisional English UI terms for map locations, dialogue controls, options and battle prompts. All five offline tests passed. Game record coverage remains limited to the two title fields.
- Built headless Vita3K from source at `baf876a3ce3996eafa95e539369928e3dc0ca731` and installed Vita firmware 3.74 and system fonts in the portable profile. Verified the executable, clients and installer logs. The headless launch reached the missing PCSG01241 check.
- Added the headless Vita3K launcher and checked both Python clients. The controller stopped before boot because the portable profile lacks the installed game, executable and firmware.
- Verified the JP PCSG01241 package size and SHA-256. Recorded APP_VER 01.00 and VERSION 01.01.
- Added offline title extraction, English export, SFO rebuild and readback tests. Both title records fit. The standalone metadata preview is for local QA only.
- Added a provisional English glossary, six UI reference screens with region notes, readable-asset inventory and [debugging commands](debug_tools.md).
- [Coverage report](coverage.md) records the missing readable game assets. No in-game translation, playable patch, playtest or publication yet.
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Fetched via NoPayStation (cached PSV_GAMES.tsv): Kenka Banchou Otome 2nd Rumble!! [PCSG01241, JP, PS Vita], sequel to Kenka Bancho Otome (PCSG00829).
- PKG from Sony CDN, expected 1,711,690,032 bytes; SHA256 to verify: ace29ec2c9ac11cfce67c649cfa4fbef7ac4a86c0ca19e3833d6b700e5510f4a.
- License: zRIF decoded to work.bin (512-byte NoNpDrm RIF); CONTENT_ID JP0365-PCSG01241_00-KENBANOTOME2ND00 verified.
- Required FW: 3.69.

