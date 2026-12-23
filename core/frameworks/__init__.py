import hashlib
import json
import logging
import os

from .. import vectorstore
from ..config import settings
from ..vectorstore import seed_framework_chunks

logger = logging.getLogger(__name__)

_DIR = os.path.dirname(__file__)

_FILES = {
    "NIST_CSF": "nist_csf.json",
    "OWASP_TOP10": "owasp_top10.json",
    "CIS_CONTROLS": "cis_controls.json",
    "MITRE_ATTACK": "mitre_attack.json",
    "CIS_BENCHMARKS": "cis_benchmarks.json",
    "ISO_27001": "iso_27001.json",
    "PCI_DSS": "pci_dss.json",
    "SOC_2": "soc2_tsc.json",
    "GDPR": "gdpr.json",
    "HIPAA": "hipaa_security_rule.json",
    "NIST_800-53": "nist_800_53.json",
    "CWE_TOP25": "cwe_top25.json",
    # Fortis' own local threat-intel / IR playbooks (original dataset, built from
    # the CW1 Cerber investigation). Not a standard: framework_lookup injects it
    # only on indicator matches.
    "FORTIS_PLAYBOOKS": "fortis_playbooks.json",
}


def _state_path() -> str:
    # Kept next to the Chroma store: deleting the store also forgets what was seeded.
    return os.path.join(settings.chroma_persist_dir, "framework_seed_state.json")


def _load_state() -> dict:
    try:
        with open(_state_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_state(state: dict) -> None:
    os.makedirs(os.path.dirname(_state_path()), exist_ok=True)
    tmp = _state_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True)
    os.replace(tmp, _state_path())


def seed_all_frameworks() -> None:
    """Seed the built-in corpora into the vector store.

    Each corpus file's SHA-256 is remembered in framework_seed_state.json. When
    a file changes (e.g. mitre_attack.json rebuilt by tools/import_attack_stix.py)
    that framework is re-seeded instead of silently keeping the stale vectors.
    A framework whose source is a user-loaded official text is never overwritten.
    """
    state = _load_state()
    changed = False
    for framework, filename in _FILES.items():
        path = os.path.join(_DIR, filename)
        with open(path, "rb") as f:
            raw = f.read()
        digest = hashlib.sha256(raw).hexdigest()
        entries = json.loads(raw.decode("utf-8"))
        force = state.get(framework) != digest
        if force and vectorstore.framework_has_verbatim(framework):
            logger.info("%s: corpus file changed but a verbatim official text is loaded; keeping it", framework)
            continue
        if force and framework in state:
            logger.info("%s: corpus file changed, re-seeding %d entries", framework, len(entries))
        seed_framework_chunks(framework, entries, force=force)
        if state.get(framework) != digest:
            state[framework] = digest
            changed = True
    if changed:
        _save_state(state)


FRAMEWORK_NAMES = list(_FILES.keys())
