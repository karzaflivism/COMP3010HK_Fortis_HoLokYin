"""Tests for tools/import_attack_stix.py and fingerprint-based re-seeding."""
import hashlib
import importlib.util
import json
import os

import pytest

from core import frameworks as fw_pkg

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_spec = importlib.util.spec_from_file_location("import_attack_stix", os.path.join(REPO, "tools", "import_attack_stix.py"))
imp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(imp)


def _ref(eid):
    return [{"source_name": "mitre-attack", "external_id": eid, "url": f"https://attack.mitre.org/x/{eid}"}]


BUNDLE = {"type": "bundle", "objects": [
    {"type": "x-mitre-matrix", "id": "m1", "tactic_refs": ["t-ia", "t-c2"]},
    {"type": "x-mitre-tactic", "id": "t-ia", "name": "Initial Access", "x_mitre_shortname": "initial-access",
     "description": "The adversary is trying to get into your network.", "external_references": _ref("TA0001")},
    {"type": "x-mitre-tactic", "id": "t-c2", "name": "Command and Control", "x_mitre_shortname": "command-and-control",
     "description": "The adversary is trying to communicate.", "external_references": _ref("TA0011")},
    {"type": "attack-pattern", "id": "a1", "name": "Drive-by Compromise", "external_references": _ref("T1189"),
     "kill_chain_phases": [{"kill_chain_name": "mitre-attack", "phase_name": "initial-access"}],
     "description": "Adversaries may gain access via a website.(Citation: X) See [Exploit](https://e.x).\n\nSecond para."},
    {"type": "attack-pattern", "id": "a2", "name": "Sub", "external_references": _ref("T1189.001"),
     "x_mitre_is_subtechnique": True,
     "kill_chain_phases": [{"kill_chain_name": "mitre-attack", "phase_name": "initial-access"}], "description": "s"},
    {"type": "attack-pattern", "id": "a3", "name": "Old", "external_references": _ref("T1043"), "revoked": True,
     "kill_chain_phases": [{"kill_chain_name": "mitre-attack", "phase_name": "command-and-control"}], "description": "o"},
    {"type": "attack-pattern", "id": "a4", "name": "Deprecated", "external_references": _ref("T1099"),
     "x_mitre_deprecated": True, "kill_chain_phases": [], "description": "d"},
]}


def test_build_keeps_matrix_order_and_drops_revoked():
    entries = imp.build(BUNDLE, "20.1")
    assert [e["id"] for e in entries] == ["TA0001", "TA0011", "T1189", "T1189.001"]
    t = entries[2]
    assert t["title"] == "Drive-by Compromise" and t["tactic"] == "TA0001 Initial Access"
    assert "Citation" not in t["text"] and "Second para" not in t["text"]
    assert "See Exploit." in t["text"] and t["text"].endswith("Tactic: TA0001 Initial Access.")
    assert t["version"] == "ATT&CK v20.1"


def test_sha256_mismatch_is_rejected(tmp_path):
    f = tmp_path / "bundle.json"
    f.write_text(json.dumps(BUNDLE))
    with pytest.raises(SystemExit) as e:
        imp.main(["--stix", str(f), "--sha256", "0" * 64, "--out", str(tmp_path / "out.json")])
    assert "mismatch" in str(e.value)
    good = hashlib.sha256(f.read_bytes()).hexdigest()
    imp.main(["--stix", str(f), "--sha256", good, "--out", str(tmp_path / "out.json")])
    assert len(json.loads((tmp_path / "out.json").read_text())) == 4


def test_shipped_corpus_is_v20_and_complete():
    with open(os.path.join(REPO, "core", "frameworks", "mitre_attack.json"), encoding="utf-8") as f:
        data = json.load(f)
    ids = {e["id"] for e in data}
    assert {"T1189", "T1203", "T1095", "T1486", "TA0042", "TA0112"} <= ids
    assert sum(1 for i in ids if i.startswith("TA")) == 15
    assert all(e["version"] == "ATT&CK v20.1" for e in data)


# ---- fingerprint re-seeding ---------------------------------------------------

@pytest.fixture
def mini_corpus(tmp_path, monkeypatch):
    d = tmp_path / "fw"
    d.mkdir()
    (d / "a.json").write_text(json.dumps([{"id": "X1", "text": "one"}]))
    (d / "b.json").write_text(json.dumps([{"id": "Y1", "text": "two"}]))
    monkeypatch.setattr(fw_pkg, "_DIR", str(d))
    monkeypatch.setattr(fw_pkg, "_FILES", {"FW_A": "a.json", "FW_B": "b.json"})
    monkeypatch.setattr(fw_pkg, "_state_path", lambda: str(tmp_path / "state.json"))
    calls = []
    monkeypatch.setattr(fw_pkg, "seed_framework_chunks", lambda fw, entries, force=False: calls.append((fw, force)))
    monkeypatch.setattr(fw_pkg.vectorstore, "framework_has_verbatim", lambda fw: False)
    return d, calls


def test_reseed_only_when_file_changes(mini_corpus):
    d, calls = mini_corpus
    fw_pkg.seed_all_frameworks()
    assert calls == [("FW_A", True), ("FW_B", True)]          # no state yet -> seed both
    calls.clear()
    fw_pkg.seed_all_frameworks()
    assert calls == [("FW_A", False), ("FW_B", False)]        # unchanged -> no forced re-seed
    calls.clear()
    (d / "a.json").write_text(json.dumps([{"id": "X1", "text": "one, updated"}]))
    fw_pkg.seed_all_frameworks()
    assert calls == [("FW_A", True), ("FW_B", False)]


def test_reseed_never_overwrites_verbatim(mini_corpus, monkeypatch):
    d, calls = mini_corpus
    monkeypatch.setattr(fw_pkg.vectorstore, "framework_has_verbatim", lambda fw: fw == "FW_A")
    fw_pkg.seed_all_frameworks()
    assert calls == [("FW_B", True)]


def test_frameworks_status_endpoint_reports_live_corpus():
    import asyncio
    from server.app import frameworks_status
    status = asyncio.run(frameworks_status())
    assert status["MITRE_ATTACK"]["entries"] == 721
    assert status["MITRE_ATTACK"]["version"] == "ATT&CK v20.1"
    assert status["OWASP_TOP10"]["entries"] == 10
