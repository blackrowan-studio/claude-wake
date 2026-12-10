"""Updates from GitHub Releases.

Checks the newest release of this one repository. A setup program is downloaded over HTTPS from that
release only, and run only if its SHA-256 matches the digest GitHub computed for that file.
"""

import hashlib
import json
import os
import re
import subprocess
import tempfile
import urllib.error
import urllib.request

from common import REPO, VERSION, log

API_LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"
DOWNLOAD_PREFIX = f"https://github.com/{REPO}/releases/download/"
ASSET_RE = re.compile(r"^ClaudeWake-Setup-[0-9.]+\.exe$")


def parse_version(text):
    t = (text or "").strip().lstrip("vV")
    if not re.fullmatch(r"\d+(\.\d+){0,3}", t):
        return None
    parts = [int(p) for p in t.split(".")]
    return tuple(parts + [0] * (4 - len(parts)))


def check():
    """The newest release if it's newer than this version and has a setup program with a digest, else None."""
    req = urllib.request.Request(API_LATEST, headers={
        "Accept": "application/vnd.github+json", "User-Agent": f"ClaudeWake/{VERSION}"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            rel = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:           # no release published yet
            log.info("Update check: no release published yet.")
            return None
        raise
    tag = rel.get("tag_name", "")
    newest = parse_version(tag)
    if not newest:
        log.info(f"Update check: couldn't read the version in release tag {tag!r}")
        return None
    if newest <= parse_version(VERSION):
        return None
    asset = next((a for a in rel.get("assets", []) if ASSET_RE.match(a.get("name", ""))), None)
    if not asset:
        log.info(f"Update check: release {tag} has no setup program attached yet")
        return None
    m = re.fullmatch(r"sha256:([0-9a-fA-F]{64})", asset.get("digest") or "")
    if not m:
        log.info(f"Update check: {asset.get('name')} has no SHA-256 digest from GitHub - ignored")
        return None
    return {"version": tag.lstrip("vV"), "url": asset.get("browser_download_url", ""),
            "name": asset["name"], "sha256": m.group(1).lower(), "page": rel.get("html_url", "")}


def download_verified(cand):
    """Download the setup program and check it. Returns its path; raises if anything doesn't match."""
    if not cand["url"].startswith(DOWNLOAD_PREFIX):
        raise RuntimeError(f"Refusing to download an update from an unexpected address: {cand['url']}")
    folder = os.path.join(tempfile.gettempdir(), "ClaudeWake-update")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, os.path.basename(cand["name"]))
    sha = hashlib.sha256()
    req = urllib.request.Request(cand["url"], headers={"User-Agent": f"ClaudeWake/{VERSION}"})
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
            sha.update(chunk)
    got = sha.hexdigest()
    if got != cand["sha256"]:
        os.remove(path)
        log.info(f"Update {cand['version']} REFUSED: SHA-256 {got} doesn't match GitHub's digest {cand['sha256']}")
        raise RuntimeError("The downloaded update didn't match the checksum GitHub published for it, "
                           "so it was deleted and nothing was installed.")
    log.info(f"Update {cand['version']}: {cand['name']} matches GitHub's SHA-256 digest ({got})")
    return path


def run_installer(path):
    # /SILENT shows only a progress window; setup starts Claude Wake again when it's done.
    subprocess.Popen([path, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART"])
