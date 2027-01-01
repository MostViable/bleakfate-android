"""Check both download pages and the files they describe."""
import hashlib
from pathlib import Path
import re
import sys

CERTIFICATE = "b6fa737b90b114ed4144ee2f0c7d00559fcbc81fbe890f59636d3142e93c51f8"
ROOT = Path(__file__).resolve().parents[2]
DOWNLOAD = "https://github.com/MostViable/bleakfate-android/releases/latest/download/BLEAKFATE.apk"


def verify_docs():
    for name, other in [("README.md", "README.ru.md"), ("README.ru.md", "README.md")]:
        text = (ROOT / name).read_text(encoding="utf-8")
        for value in (DOWNLOAD, CERTIFICATE, "BLEAKFATE.apk.sha256", f'href="{other}"'):
            if value not in text:
                raise SystemExit(f"{name} is missing {value}")
        for path in re.findall(r'(?:src|href)="([^"]+)"', text):
            if path.startswith(("#", "https://")):
                continue
            target = (ROOT / path.split("#")[0]).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                raise SystemExit(f"{name} has a missing or invalid local asset")


def verify_download(folder, report):
    checksum = (folder / "BLEAKFATE.apk.sha256").read_text(encoding="ascii").strip()
    match = re.fullmatch(r"([a-fA-F0-9]{64})[ \t]+\*?BLEAKFATE\.apk", checksum)
    with (folder / "BLEAKFATE.apk").open("rb") as apk:
        actual = hashlib.file_digest(apk, "sha256").hexdigest()
    if not match or actual != match[1].lower():
        raise SystemExit("APK does not match the published checksum")
    signers = re.findall(r"certificate SHA-256 digest: ([0-9a-fA-F]{64})", report)
    if {digest.lower() for digest in signers} != {CERTIFICATE}:
        raise SystemExit("Unexpected signing certificate")


if __name__ == "__main__":
    verify_docs()
    if len(sys.argv) == 2:
        verify_download(Path(sys.argv[1]), sys.stdin.read())
    print("Verification passed")
