#!/usr/bin/env python3
"""Hash every GGUF model in the Fortis models folder and check it.

  python tools/verify_models.py            offline: compare with models/manifest.json
  python tools/verify_models.py --online   also compare with the SHA-256 Hugging Face
                                           publishes, and upgrade "first-use" entries
                                           to "huggingface-lfs" when they match

Exit code 1 if any file fails. Use it after copying models between machines,
or to verify models downloaded before integrity checking existed.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import settings  # noqa: E402  (applies the network policy)
from engine import model_integrity as mi  # noqa: E402
from engine import model_manager  # noqa: E402


def repo_for(filename: str):
    name = filename.lower()
    for info in model_manager.TIERS.values():
        if any(m in name for m in info.get("match", [])):
            return info.get("repo")
    return None


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--online", action="store_true", help="also check the hash published on Hugging Face")
    a = p.parse_args(argv)

    manifest = mi.load_manifest()
    files = sorted(f for f in os.listdir(settings.models_dir) if f.lower().endswith(".gguf"))
    if not files:
        print(f"No .gguf files in {settings.models_dir}")
        return 0
    failed = 0
    for fn in files:
        path = os.path.join(settings.models_dir, fn)
        print(f"{fn}: hashing {os.path.getsize(path) / 1e9:.1f} GB ...", flush=True)
        actual = mi.sha256_file(path)
        entry = manifest.get(fn)
        status = "not in manifest"
        if entry:
            status = "OK (manifest)" if entry["sha256"] == actual else "CHANGED since recorded"
            failed += entry["sha256"] != actual
        repo = (entry or {}).get("repo") or repo_for(fn)
        if a.online and repo:
            with model_manager.allow_network():
                published = mi.published_sha256(repo, fn)
            if published is None:
                status += "; published hash unavailable"
            elif published == actual:
                status += "; matches Hugging Face"
                mi.record(path, actual, "huggingface-lfs", repo)
            else:
                status += f"; DOES NOT MATCH Hugging Face ({published})"
                failed += 1
        elif not entry:
            mi.record(path, actual, "first-use", repo)
            status += " -> recorded as first-use"
        print(f"  sha256 {actual}  {status}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
