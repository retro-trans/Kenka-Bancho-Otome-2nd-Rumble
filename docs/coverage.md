# PCSG01241 English coverage · 0.8.0

English translation for PCSG01241. All eight deltas reproduced the expected files. All routes have English scripts. See the playtest report for the scenes checked in Vita3K.

## Source

| Field | Observed |
| --- | --- |
| Platform and scope | PlayStation Vita, Japanese base package, English target. No update or DLC supplied in this project. |
| Identity | PCSG01241 / JP0365-PCSG01241_00-KENBANOTOME2ND00 |
| APP_VER / VERSION | 01.00 / 01.01 |
| PSP2_DISP_VER | 03.690 |
| Package bytes | 1,711,690,032 |
| SHA-256 | `ace29ec2c9ac11cfce67c649cfa4fbef7ac4a86c0ca19e3833d6b700e5510f4a` |
| Original metadata SHA-256 | `1824e6c5fb71ccadd39898d4c4f0c9f4d1d7230a99219e7b33e750e8d68ddc72` |
| Standalone title preview SHA-256 | `35b86992cb60bd0508ab212984d46fd1056fdc6f6c95ffbaa5d98d7873823181` |

The package hash matches the project's initialization record. The original PKG and accompanying file remain untouched. The readable header contains a 1,328-byte SFO at 0xC10. The offline preview stays in `work/qa/0.1.0`. It has no installation or hardware validation. Do not substitute it into a package or installation. Changing system metadata can invalidate checks or prevent launch.

## Translation and review

| Surface | Extracted | English | Verification |
| --- | ---: | ---: | --- |
| SFO display titles | 2 | 2 | Rebuilt and read back offline. No platform display check. |
| Scenario text lines | 49,690 candidates | 49,690 | Shared story, conversations, defeat ending, six romances and all three friendship routes |
| Shared story | 7,583 | 7,583 | All 1,457 April, 1,556 May, 1,733 June, 1,171 July and 1,666 August lines |
| Optional conversations | 2,125 | 2,125 | 662 opening lines and 1,463 responses, including repeated and alternate scripts |
| Defeat ending | 4 | 4 | Script readback |
| Managed dialog prompts | 24 selected | 24 | Quick Save confirmed in headless Vita3K. Name prompts added in 0.1.19. |
| Active choice labels | 594 | 594 | 205 distinct labels. Reviewed against their dialogue branches. |
| Individual character events | 2,249 | 2,249 | 73 scripts, including all choice outcomes and alternate scenes. |
| Route groups | 37,729 | 37,729 | Totomaru, Konparu, Kira, Mirako, Houoh and Tenma romances and all three friendship routes complete. |
| Speaker headers | 27,463 | 17,028 display aliases | 10,435 player headers retain runtime names. 34 headers are in tables and notes. |
| Title and Extras menu | 16 sprites | 16 | Eight captions in two states. |
| BattleTalk and BattleLoseTalk | 181 populated fields translated | 181 | First fight speech checked. Empty slots and the numeric placeholder are preserved. |
| Options and confirmation buttons | 80 sprites | 80 | Sound, Voice, System and skip values checked. Two button guides verified in 0.1.34. |
| Map, story menu, skip, help and backlog controls | 54 sprites | 54 | Story menu, school map and backlog tested. City Map is a provisional caption. |
| Calendar and status labels | 10 sprites | 10 | Six time markers and four status labels. |
| Illustrated help screens and mission cards | 15 | 15 | Eleven tutorials and four mission cards. |
| Replay and scenario list titles | 463 | 463 | Display text only. Checked all references and flags. |
| Background lookup keys | 84 | 84 glossary entries | The game uses the Japanese strings for scene loading. All 84 keys match the original table. |
| Battle art | 74 graphics | 74 | Battle countdown, skill gauge and sound effects checked. |
| Name card, replay and gallery graphics | 30 captions | 30 | Name entry has an English keyboard and default name since 0.1.48. Time of day and route names in save slots remain Japanese. |
| Taunt fragments | 2,160 | 2,160 | All nine expression groups. First fight and Entrance mission sampled. |
| Retry menu | 15 | 15 | Five sets of Get Up, Give Up and Count as a Win. |
| Reactions | 579 slots | 478 | Empty slots retained. First fight and Entrance mission sampled. |
| Glare selection and group fights | April 12 | Tested | See playtest report for taunt and gauge issues. |
| Artwork, tutorials, movies, subtitles and credits | Unknown | 0 | Presence and storage need inspection |
| Executable strings, fonts and layout tables | Unknown | 0 | No renderer or VWF work verified |

**Accuracy** — Examined both source records. The long and short fields contain the same game title, including the sequel number and doubled punctuation. Both retain separate IDs. No dialogue rows were available.

**Editorial review** — Used the project spelling “Kenka Bancho Otome 2nd Rumble!!” in `sfo.STITLE` and `sfo.TITLE`. Removed the space before the exclamation marks for English typography. No subtitle added.

**Proofreading** — Both rows match the project title. Each uses 31 UTF-8 bytes plus NUL. Source fingerprints match. The unchanged SFO rebuild compares byte-for-byte. The translated preview differs only within permitted length and value fields and parses back to both intended records.

## Reference work

The [glossary](../work/glossary/kenka.json) has ten character profiles and 47 terms. It uses the [sequel roster](https://www.kenkabancho-otome.com/2/character.html), [publisher's cast notes](https://www.spike-chunsoft.co.jp/news/4259/), [supporting characters](https://www.spike-chunsoft.co.jp/news/3629/) and the first game's project spellings. Check Nozomi's reading against the game. Reconcile every proposed term with actual use.

Reviewed 24 additional labels and prompts against the publisher's screens. The map uses short location names. Dialogue controls distinguish hiding the overlay from advancing text. The battle prompt asks for confirmation before skipping. These drafts need a check against the actual script IDs, button bindings and screen widths. [System screens](https://www.kenkabancho-otome.com/2/system.html)

The [UI worksheet](../work/ui/reference.json) identifies 15 regions in six [publisher examples](https://www.kenkabancho-otome.com/2/system.html). Eleven English suggestions are provisional. They do not count as game records. Coordinates are approximate and cannot establish font widths or safe line lengths.

## Playtesting and next input

The original reached the title menu. Earlier previews reached the first flashback and saved and loaded a slot. Version 0.1.33 stalled on a black screen after name confirmation. The control run with the original archive reached the first English line. The local playtest report covers the 0.1.44 retest.

## Scenario review

The 853 TextAssets include 845 scenario files and eight tables or notes. Counts include individual physical lines and continuations. The extractor excludes comments, speaker headers, commands and tables. Check unusual commands and inline substitutions before counting player-facing messages. Filename groups include 180 common files, 191 kai1, 61 kai0, 125 houten, 118 kiramira, 96 totokon, 73 kobe and one battle ending.

Accuracy, editorial and proofreading passes covered 80 of 80 opening lines through `00_04_03_01:277`, plus five selected rows. Lines 57–59 and 123–125 render the school names in English in place of Japanese pronunciation guides. Line 158 renders the rank as “top spot”. Verify the orphanage reading at line 153 against voiced usage. Lines 380, 390 and 402 of `00_05_03_02` preserve the default name and runtime substitution variants. The two `00_04_mob1` choices retain their original branch commands.

The next untranslated line in the ceremony is `00_04_03_03:488`. The 0.1.3 batch covers all 157 text lines in `00_04_03_01`, all 137 in `00_04_03_02`, and the first 80 in `00_04_03_03`. The other five entries are the earlier two choice and three name examples. Additional review covered the twins' argument, the friends' reunion and the entrance ceremony. Preserved interrupted speeches, honorifics and the nickname Oni-Toto-Kon. Confirm the readings of supporting names, including Hebio, and Kone Middle School. The ceremony uses the given name Nozomi provisionally.

The speaker pass preserves the original identity key and supplies an English display alias. Of 27,463 headers, 34 remain in excluded tables or notes. The default player name still appears in Japanese. Confirm secondary names and long labels in the renderer. The battle pass reviewed the spoken and defeat lines against the original table order, including repeated variants, and checked all embedded LF/CR pairs. Battle gameplay, timed taunts and reactions remain untested. The timed taunt table has nine expression groups. The reaction table has 385 slots.

## Release 0.8.0

The patched files are identical to 0.1.48. The plugin has one more change, for old default names in loaded saves, which still needs a boot test. Retro Trans 0.5.30 rebuilt the PKG and matched all 191 installed files. Retro Trans cannot install the taiHEN plugin or make a rePatch overlay for these file types, so the plugin is a manual step and there is no package for a real Vita. The plugin was played in the headless Vita3K fork. Its taiHEN loader is the same source file as in official Vita3K on 2026-12-31.

## Name entry

`tools/name_native.py` builds a taiHEN plugin that changes 18 places in MonoAssembliesPSP2.suprx in memory. The file on disk stays original. The plugin checks the module NID `5D425D55` first and does nothing on a mismatch. `tools/name_scene.py` lays out the keyboard in Media/level12.

Real hardware risks:
- The plugin is required. Without it, the new keyboard layout runs with the original input code and does not work.
- The taiHEN library NID `203D1A28` was computed from the library name and has only been loaded in Vita3K. If it is wrong, a real Vita will refuse to load the plugin.
- The save format is unchanged, but saves made with names longer than the original limit have not been tried in the unpatched game.

Names of 12 average letters fit the plate and backlog. Very wide names are cut off there. Twelve W's show ten on the plate and nine in the backlog. The name inside dialogue text first appears on May 3 and has not been seen in game.

0.1.48 ZIP SHA-256 is `CB126222102CDED68D5CD650A1D0BF59F5670B7AB04CDDB0C290A1EC7ECC4402`.

## Review through 0.1.47

Managed code runs from the precompiled Media/Modules/MonoAssembliesPSP2.suprx. Edits to instructions in Assembly-CSharp.dll never execute, and a string cannot move or grow. Only same-length text edits work. The default name has three characters, so “Hinako” does not fit. An English default name, given-name-first order and route names in save slots would need a patch to the native module, which needs testing on a real Vita. The patch leaves that module unchanged.

Twelve choices measured wider than the choice bar and were shortened. Preview ZIP SHA-256 is `056E00DB689064BAB42D213799F430BCF855666239D326A92C167D272D4595D4`.


The larger highlight sprites use a soft color effect. The center and side labels remain readable. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `AFC1B3548934193ECEC4CC4F1FEB1FA1441DA82A06561C4E9256B15AF405CB5A`.

The gallery tab now uses an intact strip from the same sprite. Only sharedassets4.assets.resS changed since 0.1.42. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `6BD087D8E2DA2A27695AFB03935F6E479935F173F7773B5BF195F77BF8156A15`.

The battle scene contains three serialized retry labels. Confirmed the exact source object IDs and read back each modified field. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `631B154EB73B774B66FE8ADBF804870281B807C4112E7B14BC0CA8E8479F0ECE`.

Rebuilt the Extras and battle graphics and adjusted a Love taunt distractor. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `DE8498DB29E325F0FA80063135E90DC103978791CD0A29AA9EE84341057B1C0D`.

The retry macro has 15 translated display labels with original targets and conditions. Updated the first hallway encounter and the gallery and replay controls. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `D85C9E1BB5CAA43D64B7F454731EAA85FA7FBB66CAEA42FD50D9A17622BDB2EB`.

The battle pass checks all 540 selection columns and preserves 35 hidden taunts. The four mission cards and 11 tutorials share the original CG bundle. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `1D17FB4DA025D9678EFE657171E6D3A057FEC1B71AC15F52E32B381F48669538`.

The 0.1.36 playtest revealed a line running into the right edge of the dialogue box. Measured the complete script against the embedded Rodin font at 24 px and shortened overlong lines. These measurements are estimates until replayed. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `AAC7A3F64BF3A2A421171482D4DE5F4F9FBCF17F88B8D5A0B8E9EFF8F672FAF8`.

The 540 three-part taunt selection columns now offer four distinct choices each. Preserved all original answer and hidden-answer flags. The new prompts cover replay, loading, saving and gallery unlocks. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `46724BDEF63B751530A52D25EAAAE1BF2BB33594B6CB982364E26E4564F6CAD1`.

The name card now includes the romanized default name. The editable name and saved identities still use the native input system. The date card uses month/day order. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `6AD92A3CA42591E580EF25673C6324CFB60CA553AC22CB0B63F9E54CD34AADD8`.

The 11 tutorial pages cover the school and town maps, the taunt sequence, both fight types, outcomes, events, missions and Guts and Grace. The texture stream and all original asset metadata passed readback. Verified eight deltas and 2,390 commands. Preview ZIP SHA-256 is `BAC7EDFCB4576946DDAC2FFB275C6F6E5E07E7314F662E08A88BA8DBBFE9817C`.

The background keys remain in Japanese because 1,138 scenario commands refer to them directly. The English location glossary and displayed map labels remain available. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `CC9656C02FD7849EED2F550DBA834AD2B36C79F212019BE63FC9347387200E66`.

Reviewed the April–July events, both choice outcomes, player-name variants and repeated scenes. Checked all 50,284 scenario records against the extracted inventory. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `64A50C6EA5F79DF4A62E37B78D657C60E3699305BDF56E7D8B44DAD7847BE7E4`.

Reviewed Tenma’s confession, the family photo, and both versions of the player’s name against the corresponding scene branches. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `D000E5737FFDA733F3B9666BC7CFF7704415B32A1752CF693DA452513A87590F`.

Checked the Christmas dialogue against Houoh’s later explanation, reviewed the family relationships and name variants, and matched the two letters to the hospital and engagement scenes. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `5304F64E4CEFD13EE8C30422700C18460A928813A143E9B74E68C63965C2041A`.

Reviewed the Christmas party, Kotobuki rumors, rooftop confrontation and graduation scenes. Checked the repeating dialogue and named variants for the Valentine gifts. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `2B2B0F1B0CAF4BB725240C0B5D516A05EC4F2DDBFF5AB8AF9E49B69D37C742D4`.

Reviewed each branch of the haunted house, tournament challenge, trip souvenirs and party invitations. Matched the overheard restaurant dialogue to the warehouse flashback and verified the alternate player-name lines. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `A8C9F7195DE4713AF98EF534613F71805BB305B3591E1B8AF01FE4120B4ACFB8`.

Checked the drama dialogue against the rehearsals and final cut, including the lines Toshi repeats in the gym. Reviewed the name variants, the change in the film’s cast and the chronology of the school closure. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `D1823CCC3354DB8A272EFFD9BE8FB75001344DCCBC87DDB61E84396AD3FC42FB`.

Checked the orphanage reunion, confectionery training, Valentine exchange, injury and exam against the Japanese. Reviewed the paired name variants and the change from Hikaru to Hinako in private. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `444D498E126032BD364A0DB48ECC188652BD60349EC0AAC4AEE5A9B43768F234`.

Checked the original confrontation against the recorded dialogue, the witnesses and the graduation treasure hunt. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `D4291E2CDC0003AB5B679D1EC88CA11F2A209FFA030464C83C219208D0B26A20`.

Reviewed 912 November lines and 554 December friendship lines. Checked all three ski gear choices and all three message replies, the visit to Suzukaze, the sponsor’s claims about the treasure and the staged interview. Verified seven deltas and 2,390 commands. Preview ZIP SHA-256 is `533B086EE12E5ABF2BA95C8B8EC40BDD92963212E90A2DA17C14AEADC6302E79`.

Reviewed the treasure legend, the family crest, the 300 billion yen estimate and the two billion buns joke. Checked the concert, café and patrol branches and the Miss Shishiku contest. Used Ayanari and Tomikawa provisionally. Verified all seven deltas and 2,390 commands. The preview ZIP SHA-256 is `D29DAD2F47A818D9BA916229B0DBDF24E4E2EC63BEC9793005108C8A4D20EFD9`.

Konparu's path covered 1,729 December, 1,447 January, 194 February and 36 March lines. Reviewed the gym confession, the Christmas party, the Kyoto rematch and the siblings' second welcome. Checked the twin identities and custom-name variants. The Kyoto school misunderstanding uses “Mammoth High” for the description of a large school. MonYan and Karasuma High are provisional. Verified seven deltas and 2,390 commands. The preview ZIP SHA-256 is `A5DD3EBF5B42C10A8CB0749AF6DD69598391ED86C63AE0A4672E67CF21DEE0C3`.

Totomaru's individual path covered 1,180 December, 836 January, 799 February and 135 March lines. Reviewed the twins' name reveal, the rooftop confrontation, the reconciliation and the library ending. Checked the repeated lines for both player names and kept Konparu's joke ambiguous. Used Haseda University and Ushimata High provisionally. Verified all seven deltas and 2,390 battle and branch commands. The preview ZIP SHA-256 is `B9AAD60823431A81A734F9AFB8DE37200D7D555DE65C98AB0C4B62AAAF0235F9`.

The shared December scene covered 81 lines. The friendship path covered 224, 48, 287, 259, 278, 214, 21, 214, 95, 241 and 174 lines. Checked Kotoko's email and the chair's recorded conversation against the earlier festival and hotel scenes. Kept Kotoko's nickname until she gives her real name, Ayame Shinohara. The final scene is the last day of second year. Hinako still hopes to tell her friends who she is.

Verified the three route destinations in the shared December script. The preview ZIP SHA-256 is `D437A17E3D76921E89AAC7E44FFA1B02D7424B276592FE21FBD6A7A5F5DA9745`.

November covered 139, 175, 78, 74, 66, 55, 25, 22, 20, 223 and 74 lines. The two choice scenes include the ping-pong tournament, bath and room alternatives, plus three snowboarding approaches. Checked the 121–122 score and the joke about the players disappearing instead of the ball. Preserved the distinction between the strangers' threats and Hinako's suspicion that they were trying to provoke a fight. Verified all seven deltas. The preview ZIP SHA-256 is `561CD6D4E871A292CD21CCCB9F94FF0F2F6091FB44D5EE81EE19FACE55297E00`.

September covered 977 lines, including the three coed-school responses and three reactions to Hikaru's worries. October covered 1,646 lines, including all three overnight preparation and cleanup alternatives. The haunted house uses “Meow Meow House of Horrors” throughout. Konparu drops “Meow Meow” until Totomaru makes him say the whole name. Preserved the distinction between a suspected act of sabotage and proof of who did it. Checked the alternate custom-name line at `totokon_01_09_02:471`.

The name-entry, replay and gallery sheets keep their original BC3 texture formats and offsets. The managed assembly now has 15 translated string payloads. Checked all seven decoded files and 2,390 battle and branch commands. The preview ZIP SHA-256 is `4F0FCE66676FFB95D73A3B068FBB84C2A3CCA37C1CB8BF44E2F53ACE7B8C152F`.

The replay tables use abbreviated names for paired routes, numeric dates, time of day and numbered scenes. Verified that all text outside the captions is identical to the source. The fight graphics use the nine expression names from the taunt table. The small standalone syllable sprites use provisional punctuation. Their sequence needs a live battle check. Preserved both battle atlases' texture dimensions, formats and offsets. The preview ZIP SHA-256 is `CCD4F70EF45D68469006225B643A1F0ED7C095E7CC4382DF896F89447A005F46`.

The first September scene covered 80/80 and 80/80. Tenma reports a possible discovery, and Totomaru explains why the school might need to investigate. Kept the uncertainty in both lines. Reviewed the contrast between the group's plan to transfer together and Hinako's concern about losing her place among them.

Checked the 61 conversation openings and 191 response scripts for continuity and character voice. The repeated openings share English only where the speaker, source line and substitution tokens agree. The two versions of Tenma's sweets conversation have different endings. Checked the choice wording against each reply, including the distinction between studying in one's sleep and glaring at one's notes. The four defeat lines retain the transition from collapsing to losing consciousness.

The four decoded files matched the build and 2,390 battle and branch commands matched the source. The preview ZIP SHA-256 is `23B3B60B85671917DD4116BFE0D92BC33CCA721721304933E7CC53AAE427B750`.

August covered 124, 130, 14, 118, 89, 82, 23, 81, 63, 47, 57, 2, 63, 63, 83 and 153 lines in the shared scenes and choice branches. The three camping endings covered 141, 156 and 177 lines. Tenma's argument for helping the trapped rabbit turns on keeping a family together. Houoh's final remark brings that back to his own decision to help. Checked speaker attribution, punctuation, name tokens and branch targets.

The August endings lead to `totokon_01_09_01`, `kiramira_02_09_01` and `houten_03_09_01`. The four decoded files match the build byte for byte. The preview ZIP SHA-256 is `3CB3DA3C6BF0DBB20E4A47F20F808360F073DDAA92118817012CA77076EA5B12`.

The ceremony and first four scenes are complete. Reviewed 80/80, 80/80, 80/80 and 30/30 lines in `00_04_03_04`. On lines 177–179 Kira describes the abuse and neglect at home. At 771 Hikaru corrects the form of address mid-word. At 800–801 the narrator explains the shared father. At 1027–1029 the twins argue over feminine charm and muscle. The use of “Nozomi” remains provisional.

The two map detours passed review at 12/12 and 11/11. April 12 passed at 80/80, 39/39 and 23/23. Lines 159–164 of `00_04_12_01` use “field” and “battlefield” for the Japanese wordplay. The first-years mistake Hikaru for a classmate. Verify the class names Peach and Camellia against the map. Battle 43 links the two April 12 scripts.

April 13–20 covered 7/7, 14/14, 8/8, 45/45, 5/5, 12/12 and 15/15 rows. April 21 covered 80/80, 80/80 and 7/7. At line 665 the onlookers identify the throw as a suplex. Lines 820–822 distinguish fear from respect. The threat at 740 establishes the sports festival as the next showdown.

April 28 covered 80/80 and 77/77. Lines 201–202 retain Sakaguchi's delight in Hikaru's insults. Lines 289–301 clarify the costume wager. Lines 440–480 preserve the argument about relying on Hikaru. The April alternate ending covered 27/27. Mission scripts covered 6/6, 5/5, 5/5, 5/5, 6/6 and 6/6. Optional conversations covered 13/13, 13/13 and 12/12. The Cherry Blossom Class label at `00_04_mission3_02:14` needs a consistency check when the other class names appear.

May 1 covered 80/80, 80/80 and 47/47. The move at 408–411 uses “Eight Winds” for Totomaru's game reference. May 2 covered 80/80 and 17/17. Hikaru uses “bias” for his favorite idol, which Hinako fails to understand. May 3 covered 78/78, 80/80, 17/17, 80/80, 80/80 and 32/32. The twins keep their public roles when speaking to Houoh. Lines 369–430 preserve both the default and custom name paths. The custom name substitution remains a runtime token.

May 4–14 covered 52/52, 3/3, 4/4, 3/3, 79/79, 8/8, 6/6, 11/11, 9/9, 15/15 and 4/4. May 15–17 covered 47/47, 41/41, 80/80, 30/30, 80/80, 20/20, 80/80, 8/8 and 48/48. Hebio's apparent betrayal and the later explanation use the same wording for the ambush. At `00_05_17:64` the snake nickname informs the joke about shedding skin. The nail bat training abbreviation at line 87 is NBT.

May 26 covered 80/80 and 62/62. The study session retains the repeated silences and Totomaru's stammer. The alternate ending covered 28/28, missions 14/14, 5/5, 6/6, 5/5, 8/8 and 4/4, and optional conversations 21/21, 11/11 and 13/13. The May alternate ending repeats the Hasu High boss's lines from May 16.

June 1–7 covered 83/83, 9/9, 23/23, 13/13, 44/44, 27/27, 20/20, 41/41 and 29/29. The Death Parade is the lead-up to the sports festival. June 8 covered 61/61, 121/121, 170/170, 218/218, 109/109, 160/160 and 163/163. The joke at `00_06_08_06:690` refers back to the notices folded into paper airplanes. At `00_06_08_07:358` Houoh offers to treat Tenma as a younger brother. The final scenes preserve the contrast between his public role and Hinako's private reaction.

June 16 covered 80/80 and 28/28. Lines 208–209 and 222–223 now place the default or custom name on the same line as in the original. June 19 covered 79/79, 80/80 and 30/30. Tenma asks the others to use his given name at 514. June 26–28 covered 18/18, 4/4 and 27/27. The invitation explicitly gives July 8, and the show has a Tanabata theme. The alternate ending covered 9/9. Mission scripts covered 15/15, 6/6, 17/17, 6/6, 7/7 and 3/3. Optional conversations covered 11/11, 12/12 and 10/10.

July 2 covered 3/3, 80/80 and 48/48. July 5 and 7 covered 5/5, 3/3 and 8/8. The first two concert slices covered 80/80 and 80/80. The wish at `00_07_08_01:440` is about keeping the Shishiku friendships after the closure. The stage effects use projection mapping. The song at lines 385–387 could lead to a From blue To green reunion.

July 8 continued with 79/79, 58/58, 80/80 and 19/19. The Kira brothers' dinner scene keeps Nozomi's reluctance to admit he's friends with Tenma. July 9–16 covered 6/6, 30/30, 79/79, 71/71 and 4/4. July 18 covered 79/79, 80/80, 56/56, 49/49, 8/8, 6/6, 80/80 and 7/7. The “Shishiku Somen Slide” is Totomaru's name for the bamboo noodle course. The contest uses “scoop” for the pun at `00_07_18_02_01:188`. July 22 covered 5/5. The alternate ending covered 17/17 and missions covered 9/9, 7/7, 11/11, 6/6, 12/12 and 6/6.

The managed assembly patch changes 15 existing UTF-16 string payloads. The heap offsets, lengths, code and other metadata remain byte-identical. Spaces fill unused characters. The Vita runtime may handle these strings differently from the emulator. Check the dialogs on hardware before distribution.

The extracted story and choices are complete. Remaining visual checks include the name entry, slot metadata, battle timing, and movie credits. The original texture sizes, BC3 and RGBA formats, and stream offsets are preserved. The PSARC directory changes when blocks are recompressed. Vita hardware loading and display remain unverified.
