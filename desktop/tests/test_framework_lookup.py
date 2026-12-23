"""Tests for framework-aware lookup (core/framework_lookup.py) and its wiring
into rag.build_context_block. Offline: no model, no embeddings needed for the
lookup itself; retrieval is monkeypatched for the integration tests.
"""
from core import config, framework_lookup as fl, rag, vectorstore


# ---- ID detection ------------------------------------------------------------

def test_find_ids_normalises_common_spellings():
    text = ("Map T1189, TA0002 and CWE 89 to A1:2025, GV.OC, A.5.1, AC-2 "
            "and CIS Control 5.")
    assert fl.find_ids(text) == [
        ("MITRE_ATTACK", "T1189"), ("MITRE_ATTACK", "TA0002"), ("CWE_TOP25", "CWE-89"),
        ("OWASP_TOP10", "A01:2025"), ("NIST_CSF", "GV.OC"), ("ISO_27001", "A.5.1"),
        ("NIST_800-53", "AC-2"), ("CIS_CONTROLS", "CIS-5"),
    ]


def test_gdpr_articles_only_with_gdpr_context():
    assert fl.find_ids("See Art. 33 of the contract") == []
    assert ("GDPR", "Art.33") in fl.find_ids("Under GDPR Art. 33, notify within 72 hours")


def test_exact_and_unknown_ids():
    r = fl.lookup("Give the technique name and tactic for T1189, T1203, T1095, T1486 and T9999.")
    assert [e["id"] for _, e in r["exact"]] == ["T1189", "T1203", "T1095", "T1486"]
    assert r["unknown"] == [("MITRE_ATTACK", "T9999")]
    out = fl.render(r)
    assert "T9999] NOT FOUND" in out
    assert "Drive-by Compromise" in out and "Tactic: TA0001 Initial Access" in out
    assert "Exploitation for Client Execution" in out and "Tactic: TA0002 Execution" in out
    assert out.count("Tactic: TA0002 Execution") == 1     # not duplicated by render()


def test_subtechnique_lookup():
    r = fl.lookup("What is T1059.001?")
    assert [e["id"] for _, e in r["exact"]] == ["T1059.001"]
    assert r["exact"][0][1]["title"] == "PowerShell"


def test_nonexistent_owasp_id_is_flagged():
    out = fl.render(fl.lookup("Explain OWASP A11:2021 - Insecure AI Agents"))
    assert "A11:2021] NOT FOUND" in out


# ---- enumerations ------------------------------------------------------------

def _lists(q):
    return {h: rows for _, h, rows in fl.lookup(q)["lists"]}


def test_owasp_list_is_complete_and_ordered():
    lists = _lists("List the OWASP Top 10:2025 categories in order with their IDs.")
    rows = next(v for k, v in lists.items() if "OWASP" in k)
    assert len(rows) == 10
    assert rows[0] == "A01:2025: Broken Access Control"
    assert rows[2] == "A03:2025: Software Supply Chain Failures"


def test_csf_functions_and_govern_categories():
    lists = _lists("Which Function was added in NIST CSF 2.0, and what are its Categories?")
    cats = next(v for k, v in lists.items() if "Govern" in k and "Categories" in k)
    assert [r.split(":")[0] for r in cats] == ["GV.OC", "GV.RM", "GV.RR", "GV.PO", "GV.OV", "GV.SC"]
    fns = next(v for k, v in lists.items() if "6 Functions" in k)
    assert fns[0] == "Govern (GV)" and len(fns) == 6


def test_iso_themes_counted_from_corpus():
    lists = _lists("How many controls are in ISO/IEC 27001:2022 Annex A? List the themes.")
    head = next(k for k in lists if "93 controls in 4 themes" in k)
    rows = lists[head]
    assert "Organizational controls: 37 (A.5.1-A.5.37)" in rows
    assert any(r.startswith("Technological controls: 34") for r in rows)


def test_cis_controls_and_attack_tactics():
    cis = _lists("How are the CIS Critical Security Controls v8.1 structured? Name Controls 1 to 5.")
    rows = next(v for k, v in cis.items() if "18 Controls" in k)
    assert rows[0] == "Control 1: Inventory and Control of Enterprise Assets"
    tac = _lists("List the MITRE ATT&CK Enterprise tactics in order.")
    head, rows = next(iter(tac.items()))
    assert rows[0].startswith("TA0043") and all(r.startswith("TA") for r in rows)
    assert len(rows) == 15 and "TA0005: Stealth" in rows and "TA0112: Defense Impairment" in rows
    assert "may be incomplete" not in head


def test_no_injection_for_unrelated_questions():
    for q in ("How do I harden SSH on Ubuntu?", "Review this Python function for SQL injection",
              "A user's PC shows a ransom note. What should we do first?"):
        assert fl.render(fl.lookup(q)) == "", q


def test_enumeration_is_capped():
    for _, _, rows in fl.lookup("List all CWE Top 25 and OWASP Top 10 and CIS controls and ISO 27001 "
                                "Annex A technological controls")["lists"]:
        assert len(rows) <= fl.MAX_ENUM_LINES


# ---- integration with rag.build_context_block ----------------------------------

def _patch_retrieval(monkeypatch, framework_hits):
    monkeypatch.setattr(vectorstore, "query_user_documents", lambda *a, **k: [])
    monkeypatch.setattr(vectorstore, "query_frameworks", lambda *a, **k: list(framework_hits))
    monkeypatch.setattr(config.settings, "rag_level", "basic")


def test_context_block_includes_authoritative_block_and_dedupes(monkeypatch):
    hits = [
        {"text": "duplicate T1203 text", "metadata": {"framework": "MITRE_ATTACK", "control_id": "T1203"}},
        {"text": "other control text", "metadata": {"framework": "NIST_CSF", "control_id": "PR.PS"}},
    ]
    _patch_retrieval(monkeypatch, hits)
    monkeypatch.setattr(config.settings, "framework_aware", True)
    block = rag.build_context_block("eng", "condensed query without ids", lookup_text="What is T1203?")
    assert "=== Authoritative reference" in block
    assert "duplicate T1203 text" not in block            # already injected exactly
    assert "other control text" in block                  # normal retrieval still present
    assert block.index("=== Authoritative reference") < block.index("=== Relevant framework controls")


def test_switch_off_restores_original_behaviour(monkeypatch):
    hits = [{"text": "duplicate T1203 text", "metadata": {"framework": "MITRE_ATTACK", "control_id": "T1203"}}]
    _patch_retrieval(monkeypatch, hits)
    monkeypatch.setattr(config.settings, "framework_aware", False)
    block = rag.build_context_block("eng", "What is T1203?")
    assert "Authoritative reference" not in block
    assert "duplicate T1203 text" in block


def test_build_chat_messages_passes_original_question(monkeypatch):
    _patch_retrieval(monkeypatch, [])
    monkeypatch.setattr(config.settings, "framework_aware", True)
    msgs = rag.build_chat_messages("eng", "List the OWASP Top 10:2025", retrieval_query="owasp")
    assert "A10:2025: Mishandling of Exceptional Conditions" in msgs[-1]["content"]
