"""Pack the current build as a public release. Every patch needs the player's own copy of the game.
usage: release.py inventory RETRO_TRANS_TOOLS PKG LICENCE   once: size and SHA-256 of every file of a clean installation (work/source/inventory.json)
       release.py pack RETRO_TRANS_TOOLS                    after patch_game.py; output in work/output/release-<version>
       release.py test RETRO_TRANS_TOOLS PKG LICENCE [ZIP|live]   build the English PKG with Retro Trans and check it (work/output/release-test)
       release.py finish RETRO_TRANS_TOOLS   after test and commit: README, licences, validation record and checksums"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from scenario import APP, BUILD, WORK, check
from patch_game import FILES
import name_native

TITLE = "PCSG01241"
CONTENT = "JP0365-PCSG01241_00-KENBANOTOME2ND00"
NAME = "Kenka Bancho Otome 2nd Rumble!!"
REPO = "https://github.com/retro-trans/Kenka-Bancho-Otome-2nd-Rumble"
SHORT = f"Kenka-Bancho-Otome-2nd-Rumble-English-v{BUILD}"
PKG = dict(bytes=1711690032,sha256="ace29ec2c9ac11cfce67c649cfa4fbef7ac4a86c0ca19e3833d6b700e5510f4a")
INVENTORY = WORK/"source"/"inventory.json"
OUT = WORK/"output"/f"release-{BUILD}"
PLUGIN = f"""{NAME} English v{BUILD}: name entry plugin

The name screen needs this plugin. Without it you cannot type a name.

1. Copy kbo2_name.suprx to ux0:tai/
   In Vita3K, ux0 is the folder ux0 in the Vita3K data folder. Create tai if it is missing.
2. Add the two lines of config.txt to ux0:tai/config.txt. If you have no such file, copy this one there.
   On a console that uses ur0:tai/config.txt, add them to that file.
3. Restart the game. On a console, restart the console.

Tested in Vita3K only. It has never run on a real Vita.
"""
CREDITS = f"""{NAME} - English translation {BUILD}

Project lead: pow
Translation and tools: made with Claude (Anthropic), directed by pow
Project: {REPO}
Discord: https://discord.gg/nZBZfTDfCP

This patch is free. Do not sell it. The translation is under CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/).
It is an unofficial fan translation. The game belongs to Spike Chunsoft.
"""


def ident(path):
    digest = hashlib.sha256()
    with open(path,"rb") as source:
        while block := source.read(1<<22):
            digest.update(block)
    return dict(bytes=os.path.getsize(path),sha256=digest.hexdigest())


def pack_zip(path, rows):
    with ZipFile(path,"x",ZIP_DEFLATED,compresslevel=9) as archive:
        for name, data in rows:
            info = ZipInfo(name,(2026,1,1,0,0,0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644<<16
            archive.writestr(info,data)


def inventory(pkg, licence):
    from retro_trans import core, vita_pkg
    from retro_trans.vita_downloads import VitaReleaseClient
    cache = core.cache_directory()
    with vita_pkg.decrypted_source(Path(pkg),Path(licence),WORK/"output"/"inventory.pkg",VitaReleaseClient(cache=cache),cache,
                                   None,None,title_id=TITLE,workspace=True,package_identity=PKG) as space:
        source = space["source"]
        rows = [dict(path=f.relative_to(source).as_posix(),**ident(f)) for f in sorted(source.rglob("*")) if f.is_file()]
    INVENTORY.write_text(json.dumps(rows,indent=1))
    print(len(rows),"files")


def pack():
    from retro_trans import vita_translation
    sources = {r["path"]:dict(bytes=r["bytes"],sha256=r["sha256"]) for r in json.loads(INVENTORY.read_text())}
    qa = WORK/"qa"/BUILD
    OUT.mkdir()
    rows, deltas = [], []
    for rel in FILES:
        path = rel.as_posix()
        check(ident(APP/rel)==sources[path],"Not the original "+path)
        delta = qa/"delta"/rel.with_suffix(rel.suffix+".xdelta")
        check(ident(qa/"verified"/rel)==ident(qa/rel),"Unverified "+path)
        name = "VITA-"+path.replace("/","-")+".xdelta"
        deltas.append((name,delta.read_bytes()))
        rows.append(dict(path=path,source=sources[path],target=ident(qa/rel),patch=dict(name=name,**ident(delta))))
    note = CREDITS.encode()
    extra = dict(path="CREDITS/README.txt",name="CREDITS-README.txt",bytes=len(note),sha256=hashlib.sha256(note).hexdigest())
    data = vita_translation.validate(dict(schema=vita_translation.SCHEMA,name=NAME+" - English",build=BUILD,title_id=TITLE,
        content_id=CONTENT,target="Vita3K",minimum_app_version="0.5.24",engine="pfs-v5-pkg-key2",package=PKG,
        source_files=[dict(path=k,**v) for k,v in sources.items()],files=rows,extras=[extra]))
    raw = (json.dumps(data,indent=1)+"\n").encode()
    (OUT/"VITA-PKG.json").write_bytes(raw)
    pack_zip(OUT/f"{SHORT}-Vita-PKG-patches.zip",[("VITA-PKG.json",raw),*deltas,(extra["name"],note)])
    plugin = qa/name_native.PLUGIN
    pack_zip(OUT/f"{SHORT}-name-plugin.zip",[("README.txt",PLUGIN.encode()),("kbo2_name.suprx",plugin.read_bytes()),
                                             ("config.txt",plugin.with_name("config.txt").read_bytes())])
    shutil.copyfile(WORK/"output"/f"{TITLE}-{BUILD}.zip",OUT/f"{SHORT}-file-patches.zip")
    for path in sorted(OUT.iterdir()):
        print(path.stat().st_size,ident(path)["sha256"],path.name)


def test(pkg, licence, patch=None):
    from retro_trans import vita_translation
    from retro_trans.vita_downloads import VitaReleaseClient
    from retro_trans.core import cache_directory
    folder = WORK/"output"/"release-test"
    folder.mkdir(exist_ok=True)
    target = folder/f"{SHORT}.pkg"
    live = patch=="live"
    patch = None if live else patch or OUT/f"{SHORT}-Vita-PKG-patches.zip"
    seen = []
    def progress(message, fraction=None):
        if message not in seen:
            seen.append(message)
            print(message,flush=True)
    client = VitaReleaseClient(cache=cache_directory())
    vita_translation.apply(Path(pkg),Path(licence),target,patch,client,None,None,progress)
    print(target.with_suffix(".validation.json").read_text())


def finish():
    from retro_trans import __version__
    root = WORK.parent
    git = lambda *a: subprocess.run(["git","-C",str(root),*a],capture_output=True,text=True,check=True).stdout.strip()
    check(not git("status","--porcelain"),"Commit first")
    profile = json.loads((OUT/"VITA-PKG.json").read_text())
    result = json.loads((WORK/"output"/"release-test"/f"{SHORT}.validation.json").read_text())
    check(result["native_pkg_install_verified"] and result["version"]==BUILD,"Run the test first")
    sums = "\n".join(f"{r['path']}\n   original  {r['source']['bytes']:,} bytes, SHA-256 {r['source']['sha256']}\n"
                     f"   English   {r['target']['bytes']:,} bytes, SHA-256 {r['target']['sha256']}" for r in profile["files"])
    (OUT/f"README-v{BUILD}.txt").write_text(f"""{NAME}, English v{BUILD}
PlayStation Vita, Japan, {TITLE} version 01.00

YOU NEED
Your own copy of the game as the original Japanese PKG, and its matching licence (work.bin or .rif).
   Size     {PKG['bytes']:,} bytes
   SHA-256  {PKG['sha256']}
The licence is never uploaded and is not included. How to get it:
https://github.com/retro-trans/retro-trans-tools/blob/main/docs/VITA_WORK_BIN.md (use the folder {TITLE})

VITA3K, WITH RETRO TRANS (WINDOWS)
1. Get Retro Trans: https://github.com/retro-trans/retro-trans-tools/releases/latest
2. Open Automatic and click Refresh catalog.
3. Select the PKG and the licence, choose a new file name and click Patch. Keep 10 GB free.
4. In Vita3K, choose File > Install .pkg and select the English PKG and the same licence.
5. Install the name plugin (below).
To use a downloaded patch, select {SHORT}-Vita-PKG-patches.zip under Local patch on the Vita tab.

NAME PLUGIN (REQUIRED)
You cannot type a name without it. Unzip {SHORT}-name-plugin.zip.
Copy kbo2_name.suprx and config.txt to ux0/tai in the Vita3K data folder. If there is already a config.txt, add the two lines to it instead.

BY HAND, WITH XDELTA3
{SHORT}-file-patches.zip has one patch for each of the eight files of a decrypted copy, and the plugin.
   xdelta3 -d -s original patch.xdelta output

REAL VITA
Never tested on a console. The plugin may not load there.

SAVES
Keep a copy first. Saves made in the Japanese version have not been tested.

CHECKSUMS OF THE CHANGED FILES
{sums}

HELP AND FEEDBACK
Discord: https://discord.gg/nZBZfTDfCP
Project: {REPO}

This patch is free. Do not sell it. License terms are in LICENSES-v{BUILD}.txt.
""",encoding="utf8",newline="\n")
    parts = [(root/n).read_text(encoding="utf8") for n in ("LICENSE.md","LICENSE-TOOLS.md","LICENSE-TEXT.txt")]
    (OUT/f"LICENSES-v{BUILD}.txt").write_text(("\n\n"+"="*78+"\n\n").join(parts),encoding="utf8",newline="\n")
    (OUT/"VITA-VALIDATION.json").write_text(json.dumps(dict(schema=1,version=BUILD,title_id=TITLE,content_id=CONTENT,source_commit=git("rev-parse","HEAD"),
        source_package=PKG,retro_trans=dict(minimum_app_version="0.5.24",tested_version=__version__,route="local patch ZIP, before publication"),
        vita3k=dict(components=len(profile["files"]),native_pkg_install_verified=True,verified_game_files=result["verified_files"],
                    booted=True,save_loaded=True,plugin_loaded=True,played="April 3 to 20",full_playthrough=False),
        console=dict(tested_on_console=False)),indent=1)+"\n")
    names = sorted(p.name for p in OUT.iterdir() if p.name!="SHA256SUMS.txt")
    (OUT/"SHA256SUMS.txt").write_text("".join(f"{ident(OUT/n)['sha256']}  {n}\n" for n in names),newline="\n")
    print("\n".join(names))


if __name__=="__main__":
    sys.path.insert(0,os.path.abspath(sys.argv[2]))
    dict(inventory=inventory,pack=pack,test=test,finish=finish)[sys.argv[1]](*sys.argv[3:])
