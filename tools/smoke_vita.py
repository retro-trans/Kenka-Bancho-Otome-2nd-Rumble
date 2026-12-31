"""Cold boot through video playback without pausing until the title screen."""
from datetime import datetime,timezone
import argparse
from pathlib import Path
import json
import os
import shutil
import socket
import sys
import tempfile
import time
from scenario import APP, WORK, BUILD, sha, check
from patch_game import FILES
import name_native

root = WORK/"emulator/vita3k-headless"
sys.path.insert(0,str(root))
from vita3k_states import clone
from vita3k_headless import Vita3K


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full-movie", action="store_true")
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--control",choices=["archive","assembly","scenario","original"])
    parser.add_argument("--backend",choices=["Vulkan","OpenGL"])
    args = parser.parse_args()
    suffix = "-control-"+args.control if args.control else ""
    out = WORK/"ui"/(BUILD+"-continuous-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")+suffix)
    out.mkdir()
    os.environ["SDL_JOYSTICK_DIRECTINPUT"]="0"
    with tempfile.TemporaryDirectory(dir=root.parent,prefix="vita3k-preview-") as tmp:
        exe = clone(root/"Vita3K.exe","PCSG01241",Path(tmp)/"runtime")
        if args.checkpoint:
            saves = exe.parent/"portable/fs/ux0/user/00/savedata/PCSG01241"
            shutil.copytree(args.checkpoint, saves, dirs_exist_ok=True)
        for rel,expected in FILES.items():
            check(sha((APP/rel).read_bytes())==expected,"Unexpected original")
            if args.control in ("original",{"archive.psarc":"archive","Assembly-CSharp.dll":"assembly","scenario01":"scenario"}.get(rel.name,"other")):
                continue
            copy = exe.parent/APP.relative_to(root)/rel
            built = WORK/"qa"/BUILD/"verified"/rel
            shutil.copyfile(built,copy)
            check(sha(copy.read_bytes())==sha((WORK/"qa"/BUILD/rel).read_bytes()),"Stale preview")
        if args.control!="original":
            tai = exe.parent/"portable/fs/ux0/tai"
            tai.mkdir(exist_ok=True)
            for rel in (name_native.PLUGIN,name_native.PLUGIN.with_name("config.txt")):
                shutil.copyfile(WORK/"qa"/BUILD/rel,tai/rel.name)
        log = exe.parent/"portable/vita3k.log"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            client = Vita3K(sock.getsockname()[1],timeout=20)
            print("Debug port",sock.getsockname()[1],flush=True)
        process = client.start("PCSG01241",exe,timeout=120,backend=args.backend)
        try:
            print("Running",client.status(),out,flush=True)
            deadline = time.monotonic()+120
            while "Opening file: app0:/Media/StreamingAssets/opening.mp4" not in log.read_text(encoding="utf8",errors="replace"):
                check(process.poll() is None and time.monotonic()<deadline,"Movie did not start")
                time.sleep(.25)
            client.wait_frames(420)
            client.screenshot(out/"movie.png")
            if args.full_movie:
                deadline = time.monotonic()+360
                while " (SceAvPlayer)" not in log.read_text(encoding="utf8",errors="replace"):
                    check(process.poll() is None and time.monotonic()<deadline,"Movie did not finish")
                    time.sleep(.5)
                client.wait_frames(120)
                client.press("CIRCLE",ms=200)
            else:
                client.press("CROSS",ms=350)
            client.wait_frames(240)
            client.pause()
            client.screenshot(out/"title.png")
            print(client.status(),flush=True)
            for cmd in sys.stdin:
                command = cmd.strip()
                if not command:
                    continue
                if command=="quit":
                    break
                if command=="status":
                    print(client.status(),flush=True)
                    continue
                if command=="checkpoint":
                    saves=exe.parent/"portable/fs/ux0/user/00/savedata/PCSG01241"
                    shutil.copytree(saves,out/"checkpoint")
                    print("Copied test saves",flush=True)
                    continue
                key,_,duration = command.partition(" ")
                client.resume()
                if key=="wait":
                    client.wait_frames(int(duration))
                else:
                    client.press(key,ms=180)
                    client.wait_frames(int(duration or 60))
                client.pause()
                file = out/f"{client.status()['frame']}.png"
                client.screenshot(file)
                dialog=client.request("dialog")
                file.with_suffix(".json").write_text(json.dumps(dialog,ensure_ascii=False,indent=2),encoding="utf8")
                print(file,flush=True)
        finally:
            try:
                if process.poll() is None:
                    client.stop()
                    process.wait(timeout=40)
            except (OSError,RuntimeError):
                process.wait(timeout=10)
            finally:
                if log.is_file():
                    shutil.copyfile(log,out/"vita3k.log")


if __name__=="__main__":
    main()
