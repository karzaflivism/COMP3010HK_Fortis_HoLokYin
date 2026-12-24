"""SHA-256 integrity checks for GGUF model files.

A GGUF file is code-adjacent: llama.cpp parses it with native code, and a
swapped or tampered model can change every answer Fortis gives. Before this
module Fortis downloaded models anonymously and never checked them.

  * After a download, the file's SHA-256 is compared with the hash Hugging Face
    publishes for that file (its Git-LFS object id). A mismatch deletes the file.
  * The verified hash, size and mtime are recorded in <models_dir>/manifest.json.
  * Before every load the file is checked against the manifest. When size and
    mtime are unchanged this is instant; otherwise the file is re-hashed and a
    different hash blocks the load.
  * Files with no manifest entry (downloaded before this feature, or copied in
    by hand) follow FORTIS_MODEL_VERIFY:
        tofu   (default) hash once, record as "first-use", warn
        strict refuse to load until verified (tools/verify_models.py --online)
        off    no checks
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from typing import Optional

from core.config import settings

logger = logging.getLogger(__name__)


class ModelIntegrityError(RuntimeError):
    pass


def manifest_path() -> str:
    return os.path.join(settings.models_dir, "manifest.json")


def load_manifest() -> dict:
    try:
        with open(manifest_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_manifest(data: dict) -> None:
    os.makedirs(settings.models_dir, exist_ok=True)
    tmp = manifest_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)
    os.replace(tmp, manifest_path())


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 << 20), b""):
            h.update(block)
    return h.hexdigest()


def record(path: str, sha256: str, source: str, repo: Optional[str] = None) -> dict:
    st = os.stat(path)
    entry = {"sha256": sha256, "size": st.st_size, "mtime": int(st.st_mtime), "source": source,
             "recorded": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if repo:
        entry["repo"] = repo
    data = load_manifest()
    data[os.path.basename(path)] = entry
    _save_manifest(data)
    return entry


def published_sha256(repo: str, filename: str) -> Optional[str]:
    """SHA-256 that Hugging Face publishes for an LFS file (None if unavailable)."""
    try:
        from huggingface_hub import HfApi

        for item in HfApi().get_paths_info(repo, [filename], repo_type="model"):
            lfs = getattr(item, "lfs", None)
            sha = getattr(lfs, "sha256", None) if lfs is not None else None
            if sha is None and isinstance(lfs, dict):
                sha = lfs.get("sha256")
            if sha:
                return str(sha).lower()
    except Exception as e:  # network/API problems must not be mistaken for a mismatch
        logger.warning("Could not fetch published hash for %s/%s: %s", repo, filename, e)
    return None


def verify_download(path: str, repo: str, filename: str) -> dict:
    """Check a freshly downloaded file against the publisher's hash and record it."""
    expected = published_sha256(repo, filename)
    actual = sha256_file(path)
    if expected and actual != expected:
        try:
            os.remove(path)
        except OSError:
            pass
        raise ModelIntegrityError(
            f"{filename}: SHA-256 {actual} does not match the hash published by Hugging Face "
            f"({expected}). The file was deleted.")
    return record(path, actual, "huggingface-lfs" if expected else "download-unverified", repo)


def verify_before_load(path: str) -> str:
    """Raise ModelIntegrityError if `path` must not be loaded. Returns a status word."""
    mode = os.getenv("FORTIS_MODEL_VERIFY", "tofu").strip().lower()
    if mode == "off":
        return "skipped"
    name = os.path.basename(path)
    entry = load_manifest().get(name)
    st = os.stat(path)
    if entry and entry.get("size") == st.st_size and entry.get("mtime") == int(st.st_mtime):
        return entry.get("source", "recorded")
    if entry:
        actual = sha256_file(path)
        if actual != entry.get("sha256"):
            raise ModelIntegrityError(
                f"{name} has changed since it was verified (SHA-256 {actual}, expected {entry.get('sha256')}). "
                "Refusing to load it. Re-download the model or run tools/verify_models.py --online.")
        record(path, actual, entry.get("source", "recorded"), entry.get("repo"))  # only mtime changed
        return entry.get("source", "recorded")
    if mode == "strict":
        raise ModelIntegrityError(
            f"{name} has no verified hash (FORTIS_MODEL_VERIFY=strict). Run tools/verify_models.py --online.")
    logger.warning("%s has no recorded hash - hashing once and trusting it from now on (first use).", name)
    record(path, sha256_file(path), "first-use")
    return "first-use"
