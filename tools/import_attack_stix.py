#!/usr/bin/env python3
"""Rebuild core/frameworks/mitre_attack.json from the official MITRE ATT&CK STIX bundle.

Why: the shipped corpus held 39 hand-picked entries from ATT&CK v15.1. It had
no Resource Development / Privilege Escalation / Exfiltration tactics, no
v20 Stealth / Defense Impairment split, and none of T1189 or T1095 (the
drive-by and C2 techniques in the CW1 Cerber case). Fortis therefore had
nothing to ground ATT&CK answers on (eval TC-05, TC-06, TC-11).

What it does:
  * reads the Enterprise ATT&CK STIX 2.1 bundle (downloaded once, or --download)
  * verifies its SHA-256 against a pinned value before parsing (supply-chain
    integrity: a swapped or tampered file is rejected, not silently ingested)
  * keeps tactics (in matrix order), techniques and sub-techniques; drops
    revoked/deprecated objects
  * writes compact entries in the existing corpus schema
    {id, title, text, version, source_url, tactic}

Usage (from the repo root):
  python tools/import_attack_stix.py --download
  python tools/import_attack_stix.py --stix /path/enterprise-attack-20.1.json
  python tools/import_attack_stix.py --stix FILE --sha256 <hex> --version 21.0   # a newer release

Fortis re-seeds the vector store automatically on the next start because the
corpus file's fingerprint changed (core/frameworks/__init__.py).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "core", "frameworks", "mitre_attack.json")

PINNED = {
    # version: (url, sha256) - from https://github.com/mitre-attack/attack-stix-data index.json
    "20.1": ("https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/"
             "enterprise-attack-20.1.json",
             "539a843a7b53ed9749740b2123dddae3726b1a4831841c32aca740b011b910b5"),
}
MAX_BYTES = 200 * 1024 * 1024
MAX_TEXT = 600

_CITATION = re.compile(r"\(Citation:[^)]*\)")
_MD_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_CODE = re.compile(r"</?code>")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, dest: str) -> None:
    if not url.startswith("https://"):
        raise SystemExit("refusing non-HTTPS download")
    with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
        total = 0
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            total += len(block)
            if total > MAX_BYTES:
                raise SystemExit("download larger than expected - aborting")
            f.write(block)


def clean(desc: str) -> str:
    """First paragraph, citations and Markdown links removed, length capped."""
    text = (desc or "").strip().split("\n\n")[0]
    text = _CITATION.sub("", text)
    text = _MD_LINK.sub(r"\1", text)
    text = _CODE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > MAX_TEXT:
        cut = text[:MAX_TEXT]
        text = cut[: cut.rfind(". ") + 1] if ". " in cut else cut.rstrip() + "..."
    return text


def ext(obj: dict):
    for r in obj.get("external_references", []):
        if r.get("source_name") == "mitre-attack":
            return r.get("external_id"), r.get("url")
    return None, None


def build(bundle: dict, version: str) -> list:
    objs = bundle.get("objects")
    if not isinstance(objs, list):
        raise SystemExit("not a STIX bundle (no 'objects' list)")
    live = [o for o in objs if not o.get("revoked") and not o.get("x_mitre_deprecated")]
    tactics = {o["id"]: o for o in live if o.get("type") == "x-mitre-tactic"}
    matrices = [o for o in live if o.get("type") == "x-mitre-matrix"]
    if not matrices:
        raise SystemExit("no x-mitre-matrix object - is this the Enterprise bundle?")
    vlabel = f"ATT&CK v{version}"

    entries, short_to_tactic = [], {}
    for ref in matrices[0]["tactic_refs"]:
        t = tactics[ref]
        tid, url = ext(t)
        short_to_tactic[t["x_mitre_shortname"]] = f"{tid} {t['name']}"
        entries.append({"id": tid, "title": t["name"], "text": clean(t.get("description")),
                        "version": vlabel, "source_url": url})

    techs = []
    for o in live:
        if o.get("type") != "attack-pattern":
            continue
        tid, url = ext(o)
        if not tid or not re.fullmatch(r"T\d{4}(\.\d{3})?", tid):
            continue
        phases = [p["phase_name"] for p in o.get("kill_chain_phases", [])
                  if p.get("kill_chain_name") == "mitre-attack" and p["phase_name"] in short_to_tactic]
        tactic = "; ".join(short_to_tactic[p] for p in phases)
        text = clean(o.get("description"))
        if tactic:
            text = f"{text} Tactic: {tactic}."
        techs.append({"id": tid, "title": o["name"], "text": text, "version": vlabel,
                      "source_url": url, "tactic": tactic})

    techs.sort(key=lambda e: (e["id"].split(".")[0], e["id"]))  # parents before their sub-techniques
    ids = [e["id"] for e in entries + techs]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate IDs in output - aborting")
    return entries + techs


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--stix", help="path to enterprise-attack-<version>.json")
    p.add_argument("--download", action="store_true", help="download the pinned release first")
    p.add_argument("--version", default="20.1")
    p.add_argument("--sha256", default=None, help="expected SHA-256 (defaults to the pinned value)")
    p.add_argument("--out", default=OUT)
    a = p.parse_args(argv)

    url, pinned = PINNED.get(a.version, (None, None))
    expected = (a.sha256 or pinned or "").lower()
    if not expected:
        raise SystemExit(f"no pinned SHA-256 for version {a.version}; pass --sha256 explicitly")

    path = a.stix
    if a.download:
        if not url:
            raise SystemExit(f"no pinned URL for version {a.version}")
        path = path or os.path.join(REPO, f"enterprise-attack-{a.version}.json")
        print(f"Downloading {url}")
        download(url, path)
    if not path or not os.path.exists(path):
        raise SystemExit("give --stix FILE or --download")

    actual = sha256_file(path)
    if actual != expected:
        raise SystemExit(f"SHA-256 mismatch - refusing to import.\n  expected {expected}\n  actual   {actual}")
    print(f"SHA-256 verified: {actual}")

    with open(path, encoding="utf-8") as f:
        bundle = json.load(f)
    entries = build(bundle, a.version)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in entries) + "\n]\n")
    n_tac = sum(1 for e in entries if e["id"].startswith("TA"))
    n_sub = sum(1 for e in entries if "." in e["id"])
    print(f"Wrote {a.out}: {len(entries)} entries ({n_tac} tactics, {len(entries) - n_tac - n_sub} techniques, "
          f"{n_sub} sub-techniques), ATT&CK v{a.version}")


if __name__ == "__main__":
    sys.exit(main())
