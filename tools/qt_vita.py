"""Fetch the Qt SDK components used by Vita3K from Qt's Windows repository."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1] / "work/emulator"
url = "https://download.qt.io/online/qtsdkrepository/windows_x86/desktop/qt6_6112/qt6_6112_msvc2022_64/"


def get(address, *args):
    return subprocess.check_output(["curl.exe", "-fLsS", "--retry", "3", *args, address])


def fetch(item):
    package, filename = item
    address = url + package + "/" + filename
    path = root / filename
    expected = get(address + ".sha256").split()[0].decode()
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        get(address, "-o", str(path))
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Checksum failed: {path}")
    print("Verified", path.name, flush=True)
    return path


def main():
    root.mkdir(parents=True, exist_ok=True)
    xml = ET.fromstring(get(url + "Updates.xml"))
    archives = []
    for entry in xml.findall("PackageUpdate"):
        package = entry.findtext("Name")
        if package not in ("qt.qt6.6112.win64_msvc2022_64", "qt.qt6.6112.addons.qtmultimedia.win64_msvc2022_64"):
            continue
        for name in entry.findtext("DownloadableArchives").split(", "):
            if name.split("-")[0] in {"qtbase", "qttools", "qtsvg", "qtmultimedia", "qtdeclarative", "qttranslations"}:
                archives.append((package, entry.findtext("Version") + name))
    if len(archives) != 6:
        raise ValueError("Unexpected Qt package list")
    target = root / "qt"
    target.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for path in pool.map(fetch, archives):
            subprocess.run(["tar.exe", "-xf", str(path), "-C", str(target)], check=True)


if __name__ == "__main__":
    main()
