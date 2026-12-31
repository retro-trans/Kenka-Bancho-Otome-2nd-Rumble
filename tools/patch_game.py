"""Package verified deltas for a clean PCSG01241 installation."""
import os
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED
from scenario import APP, ASSET, BUILD, SOURCE_SHA, WORK, check, sha
from resources import ORIGINAL
from menu import ATLAS, SOURCE
import prompts
import extra_ui
import tutorials
import name_native

FILES = {ASSET:SOURCE_SHA, Path("archive.psarc"):ORIGINAL, Path(ATLAS):SOURCE,
         prompts.ASSEMBLY:prompts.SOURCE, **extra_ui.FILES, tutorials.ASSET:tutorials.SOURCE}


def main():
    qa = WORK/"qa"/BUILD
    target = WORK/"output"/f"PCSG01241-{BUILD}.zip"
    tool = os.environ.get("XDELTA") or shutil.which("xdelta3") or shutil.which("xdelta") or "D:/Games/xdelta.exe"
    manifest = []
    for rel, expected in FILES.items():
        source = APP/rel
        check(sha(source.read_bytes())==expected,"Wrong source "+str(rel))
        delta = qa/"delta"/rel.with_suffix(rel.suffix+".xdelta")
        dest = qa/"verified"/rel
        for path in [delta,dest]:
            path.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run([tool,"-f","-e","-s",source,qa/rel,delta],check=True)
        subprocess.run([tool,"-f","-d","-s",source,delta,dest],check=True)
        built = (qa/rel).read_bytes()
        check(dest.read_bytes()==built,"Patch mismatch "+str(rel))
        print(rel,delta.stat().st_size,sha(built))
        manifest.append(f"{rel.as_posix()}  {expected}  {sha(built)}")
    plugin = [name_native.PLUGIN,name_native.PLUGIN.with_name("config.txt")]
    for rel in plugin:
        manifest.append(f"{rel.as_posix()}  new file  {sha((qa/rel).read_bytes())}")
    with ZipFile(target,"w",compression=ZIP_DEFLATED) as archive:
        archive.writestr("README.txt",f"PCSG01241 {BUILD} English preview\nApply each xdelta to the matching original file in a test copy of the game, preserving its relative path. Strip the .xdelta suffix for the output name. Use xdelta3 -d -s original delta output. Install all {len(FILES)} changes together. Partial translation. The managed assembly changes only text.\n\nThe name entry screen needs the taiHEN plugin in tai/. Copy kbo2_name.suprx to ux0:tai/ and add the two lines of tai/config.txt to your own ux0:tai/config.txt (or ur0:tai/config.txt). Without the plugin the name keyboard does not work. Restart the console or reload the taiHEN configuration afterwards.\n\nReal Vita hardware compatibility is unverified.\n\nRelative path, source SHA-256, result SHA-256\n"+"\n".join(manifest))
        for rel in FILES:
            delta = qa/"delta"/rel.with_suffix(rel.suffix+".xdelta")
            archive.write(delta,delta.relative_to(qa/"delta"))
        for rel in plugin:
            archive.write(qa/rel,rel)
    with ZipFile(target) as archive:
        check(archive.testzip() is None,"Package error")
    print(target)


if __name__=="__main__":
    main()
