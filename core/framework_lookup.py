"""Framework-aware lookup: deterministic retrieval for ID and enumeration questions.

Problem (measured with eval/harness.py, Dec 2026): the semantic/BM25 retriever
returns only TOP_K_FRAMEWORK (=4) chunks. Questions such as "list the OWASP
Top 10:2025" or "what are the Categories of the Govern Function?" need the
*complete* list, and questions that quote an ID ("T1203", "GV.OC", "CWE-89")
need *that exact* entry. With only 4 loosely related chunks the model fills the
gaps from memory and invents names and IDs - even though the shipped corpus
(core/frameworks/*.json) already contains the right data.

This module reads the same JSON corpus and adds, before the normal retrieval
results:
  1. Exact entries for every framework ID quoted in the question.
  2. IDs that look valid but are NOT in the local corpus, so the model is told
     to say they could not be verified instead of guessing a name.
  3. The complete list when the question asks to enumerate a framework
     (OWASP Top 10, CSF Functions/Categories, ATT&CK tactics, CIS Controls,
     ISO 27001 Annex A themes, CWE Top 25).

It is pure Python (no embeddings, no LLM call) and can be switched off with
FORTIS_FRAMEWORK_AWARE=0 for A/B evaluation.
"""
from __future__ import annotations

import json
import os
import re
from collections import OrderedDict
from functools import lru_cache
from typing import Dict, List, Optional, Tuple

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frameworks")

_FILES = OrderedDict([
    ("OWASP_TOP10", "owasp_top10.json"),
    ("NIST_CSF", "nist_csf.json"),
    ("MITRE_ATTACK", "mitre_attack.json"),
    ("CIS_CONTROLS", "cis_controls.json"),
    ("ISO_27001", "iso_27001.json"),
    ("CWE_TOP25", "cwe_top25.json"),
    ("NIST_800-53", "nist_800_53.json"),
    ("GDPR", "gdpr.json"),
    ("PCI_DSS", "pci_dss.json"),
    ("FORTIS_PLAYBOOKS", "fortis_playbooks.json"),
])

CSF_FUNCTIONS = OrderedDict([("GV", "Govern"), ("ID", "Identify"), ("PR", "Protect"),
                             ("DE", "Detect"), ("RS", "Respond"), ("RC", "Recover")])

MAX_ENUM_LINES = 40          # hard cap on lines injected for one enumeration
MAX_EXACT_ENTRIES = 8        # hard cap on exact-ID entries per question


# ----------------------------------------------------------------------------- corpus
@lru_cache(maxsize=1)
def corpus() -> Dict[str, "OrderedDict[str, dict]"]:
    data: Dict[str, OrderedDict] = OrderedDict()
    for fw, fname in _FILES.items():
        path = os.path.join(_DIR, fname)
        try:
            with open(path, encoding="utf-8") as f:
                entries = json.load(f)
        except (OSError, ValueError):
            continue
        od = OrderedDict()
        tactic = None
        for e in entries:
            if not e.get("id"):
                continue
            e = dict(e)
            if fw == "MITRE_ATTACK":
                # The corpus lists each technique after the tactic it belongs to.
                if e["id"].startswith("TA"):
                    tactic = f"{e['id']} {e.get('title', '')}".strip()
                elif tactic and "tactic" not in e:
                    e["tactic"] = tactic
            od[e["id"]] = e
        data[fw] = od
    return data


def _name(e: dict) -> str:
    return e.get("title") or e.get("category") or ""


def _version(fw: str) -> str:
    for e in corpus().get(fw, {}).values():
        if e.get("version"):
            return e["version"]
    return ""


# ----------------------------------------------------------------------------- ID detection
# (framework, regex, normaliser). Normalisers map the matched text onto corpus IDs.
def _norm_owasp(m: re.Match) -> str:
    return f"A{int(m.group(1)):02d}:{m.group(2)}"


def _norm_cis(m: re.Match) -> str:
    return f"CIS-{int(m.group(1))}"


def _norm_gdpr(m: re.Match) -> str:
    return f"Art.{int(m.group(1))}"


_ID_PATTERNS: List[Tuple[str, re.Pattern, callable]] = [
    ("MITRE_ATTACK", re.compile(r"\b(T[A]?\d{4}(?:\.\d{3})?)\b"), lambda m: m.group(1)),
    ("CWE_TOP25", re.compile(r"\bCWE[- ]?(\d{1,4})\b", re.I), lambda m: f"CWE-{int(m.group(1))}"),
    ("OWASP_TOP10", re.compile(r"\bA(\d{1,2})\s*:\s*(20\d\d)\b"), _norm_owasp),
    ("NIST_CSF", re.compile(r"\b((?:GV|ID|PR|DE|RS|RC)\.[A-Z]{2})\b"), lambda m: m.group(1)),
    ("ISO_27001", re.compile(r"\b(A\.\d{1,2}\.\d{1,2})\b"), lambda m: m.group(1)),
    ("NIST_800-53", re.compile(r"\b((?:AC|AT|AU|CA|CM|CP|IA|IR|MA|MP|PE|PL|PM|PS|PT|RA|SA|SC|SI|SR)-\d{1,2})\b"),
     lambda m: m.group(1)),
    ("CIS_CONTROLS", re.compile(r"\bCIS(?:\s+Critical\s+Security)?(?:\s+Controls?)?\s*[- ]?\s*#?(\d{1,2})\b", re.I), _norm_cis),
    ("GDPR", re.compile(r"\bArt(?:icle)?\.?\s*(\d{1,2})\b", re.I), _norm_gdpr),  # only when 'GDPR' is in the text
]


def find_ids(text: str) -> List[Tuple[str, str]]:
    """Return [(framework, normalised_id)] in order of appearance, de-duplicated."""
    found: List[Tuple[int, str, str]] = []
    gdpr_context = re.search(r"\bGDPR\b", text, re.I) is not None
    for fw, rx, norm in _ID_PATTERNS:
        if fw == "GDPR" and not gdpr_context:
            continue
        for m in rx.finditer(text):
            found.append((m.start(), fw, norm(m)))
    found.sort()
    out, seen = [], set()
    for _, fw, i in found:
        if (fw, i) not in seen:
            seen.add((fw, i))
            out.append((fw, i))
    return out


# ----------------------------------------------------------------------------- enumeration detection
_ENUM_INTENT = re.compile(
    r"\b(list|lists|enumerate|all|every|each|what are|which are|name the|name all|give (me )?the|"
    r"how many|how are|structured|structure|categories|tactics|functions|themes|controls in|in order|"
    r"top ?10|top ?25|six|five|ten|eighteen)\b", re.I)


def _enumerations(text: str) -> List[Tuple[str, str, List[str]]]:
    """Return [(framework, heading, lines)] for the lists the question asks for."""
    t = text.lower()
    if not _ENUM_INTENT.search(t):
        return []
    c = corpus()
    out = []

    if "owasp" in t and "OWASP_TOP10" in c and re.search(r"top ?10|top ten|categor|list|risks", t):
        if re.search(r"20(17|21)", t) and "2025" not in t:
            pass  # the corpus only holds 2025; do not present it as an older edition
        else:
            lines = [f"{i}: {_name(e)}" for i, e in c["OWASP_TOP10"].items()]
            out.append(("OWASP_TOP10", f"Complete OWASP Top 10:2025 ({len(lines)} categories, in rank order)", lines))

    if ("csf" in t or "cybersecurity framework" in t) and "NIST_CSF" in c:
        entries = list(c["NIST_CSF"].values())
        fn_asked = [code for code, name in CSF_FUNCTIONS.items() if re.search(rf"\b{name.lower()}\b", t)]
        if not fn_asked and "categor" in t and re.search(r"\b(added|new)\b", t):
            fn_asked = ["GV"]  # "which Function was added in 2.0 and what are its Categories?"
        if "categor" in t and fn_asked:
            for code in fn_asked:
                rows = [f"{e['id']}: {_name(e)}" for e in entries if e["id"].startswith(code + ".")]
                if rows:
                    out.append(("NIST_CSF", f"Categories of the {CSF_FUNCTIONS[code]} ({code}) Function "
                                            f"in the local CSF 2.0 reference ({len(rows)} listed)", rows))
        if re.search(r"function", t):
            present = [code for code in CSF_FUNCTIONS if any(e["id"].startswith(code + ".") for e in entries)]
            rows = [f"{CSF_FUNCTIONS[code]} ({code})" for code in present]
            out.append(("NIST_CSF", f"NIST CSF 2.0 has {len(rows)} Functions; Govern (GV) is the one added in 2.0", rows))

    if re.search(r"att&?ck|mitre", t) and "tactic" in t and "MITRE_ATTACK" in c:
        rows = [f"{i}: {_name(e)}" for i, e in c["MITRE_ATTACK"].items() if i.startswith("TA")]
        caveat = "" if len(rows) >= 14 else " - this subset may be incomplete or outdated; say so"
        out.append(("MITRE_ATTACK", f"Enterprise tactics in the local reference ({_version('MITRE_ATTACK')}, "
                                    f"{len(rows)} tactics, in matrix order{caveat})", rows))

    if re.search(r"\bcis\b", t) and re.search(r"control", t) and "benchmark" not in t and "CIS_CONTROLS" in c:
        rows = [f"Control {i.split('-')[1]}: {_name(e)}" for i, e in c["CIS_CONTROLS"].items()]
        out.append(("CIS_CONTROLS", f"{_version('CIS_CONTROLS')}: {len(rows)} Controls", rows))

    if re.search(r"27001|annex a", t) and "ISO_27001" in c:
        themes: "OrderedDict[str, List[str]]" = OrderedDict()
        for i, e in c["ISO_27001"].items():
            themes.setdefault(e.get("theme") or "Unspecified", []).append(i)
        total = sum(len(v) for v in themes.values())
        rows = [f"{th} controls: {len(ids)} ({ids[0]}-{ids[-1]})" for th, ids in themes.items()]
        out.append(("ISO_27001", f"{_version('ISO_27001')}: {total} controls in {len(themes)} themes", rows))
        for th, ids in themes.items():
            if th.lower() in t and th != "Unspecified":
                out.append(("ISO_27001", f"{th} controls", [f"{i}: {_name(c['ISO_27001'][i])}" for i in ids]))

    if re.search(r"cwe", t) and re.search(r"top ?25|most dangerous", t) and "CWE_TOP25" in c:
        rows = [f"{i}: {e['text'].split('.')[0].split(': ', 1)[-1]}" for i, e in c["CWE_TOP25"].items()]
        out.append(("CWE_TOP25", f"{_version('CWE_TOP25')} ({len(rows)} entries, in rank order)", rows))

    return [(fw, h, rows[:MAX_ENUM_LINES]) for fw, h, rows in out]


# ----------------------------------------------------------------------------- playbook indicators
# Local threat-intel playbooks (core/frameworks/fortis_playbooks.json) carry typed
# indicators. A playbook family is injected only when the question shares at least
# MIN_WEAK_MATCHES weak indicators (port, CIDR membership) or one strong indicator
# (exact domain, IP, hash, Bitcoin address, victim ID) - so a different incident
# that merely mentions "ransomware" does not pull in the Cerber case.
MIN_WEAK_MATCHES = 2
_STRONG = {"domain", "ip", "sha256", "btc", "victim"}

_RX_IP = re.compile(r"\b((?:\d{1,3}\.){3}\d{1,3})(?:/(\d{1,2}))?\b")
_RX_PORT = re.compile(r"\b(?:port|udp|tcp)s?\s*(?:/|:|number)?\s*(\d{2,5})\b|:(\d{2,5})\b", re.I)
_RX_DOMAIN = re.compile(r"\b((?:[a-z0-9-]+\.)+[a-z]{2,10})\b", re.I)
_RX_SHA256 = re.compile(r"\b([a-f0-9]{64})\b", re.I)
_RX_BTC = re.compile(r"\b([13][a-km-zA-HJ-NP-Z1-9]{25,34})\b")
_RX_VICTIM = re.compile(r"\b([0-9A-F]{4}(?:-[0-9A-F]{4}){3,4})\b")


def _question_indicators(text: str) -> Dict[str, set]:
    import ipaddress

    found = {"ip": set(), "net": set(), "port": set(), "domain": set(), "sha256": set(), "btc": set(), "victim": set()}
    for m in _RX_IP.finditer(text):
        try:
            if m.group(2):
                found["net"].add(ipaddress.ip_network(f"{m.group(1)}/{m.group(2)}", strict=False))
            else:
                found["ip"].add(ipaddress.ip_address(m.group(1)))
        except ValueError:
            pass
    for m in _RX_PORT.finditer(text):
        found["port"].add(int(m.group(1) or m.group(2)))
    for m in _RX_DOMAIN.finditer(text):
        d = m.group(1).lower()
        if not re.fullmatch(r"[\d.]+", d):
            found["domain"].add(d)
    found["sha256"] = {m.lower() for m in _RX_SHA256.findall(text)}
    found["btc"] = set(_RX_BTC.findall(text))
    found["victim"] = {m.upper() for m in _RX_VICTIM.findall(text)}
    return found


def _match_playbooks(text: str) -> List[Tuple[str, List[str], List[dict]]]:
    """Return [(family, matched_indicators, entries_to_inject)]."""
    import ipaddress

    pbs = corpus().get("FORTIS_PLAYBOOKS")
    if not pbs or not text:
        return []
    q = _question_indicators(text)
    families: "OrderedDict[str, dict]" = OrderedDict()
    for e in pbs.values():
        fam = families.setdefault(e.get("family") or e["id"], {"entries": [], "hits": OrderedDict()})
        fam["entries"].append(e)
        for ind in e.get("indicators", []):
            kind, _, val = ind.partition(":")
            hit = False
            if kind == "cidr":
                net = ipaddress.ip_network(val, strict=False)
                hit = any(ip in net for ip in q["ip"]) or any(n.overlaps(net) for n in q["net"])
            elif kind == "ip":
                hit = ipaddress.ip_address(val) in q["ip"]
            elif kind == "port":
                hit = int(val) in q["port"]
            elif kind == "domain":
                hit = val.lower() in q["domain"]
            elif kind in ("sha256", "btc", "victim"):
                hit = (val.lower() if kind == "sha256" else val) in q[kind]
            if hit:
                fam["hits"][ind] = kind in _STRONG
    out = []
    for fam_id, fam in families.items():
        hits = fam["hits"]
        if any(hits.values()) or len(hits) >= MIN_WEAK_MATCHES:
            inject = [e for e in fam["entries"] if e.get("inject")]
            out.append((fam_id, list(hits), inject))
    return out


# ----------------------------------------------------------------------------- public API
def lookup(text: str, playbooks: bool = True) -> Dict:
    """Analyse a question. Returns {"exact": [entry...], "unknown": [(fw,id)...],
    "lists": [(fw, heading, lines)...], "ids": set of 'FW::ID' already covered}."""
    c = corpus()
    exact, unknown, covered = [], [], set()
    for fw, i in find_ids(text or ""):
        entry = c.get(fw, {}).get(i)
        if entry is not None:
            if len(exact) < MAX_EXACT_ENTRIES:
                exact.append((fw, entry))
                covered.add(f"{fw}::{i}")
        elif fw in c:
            unknown.append((fw, i))
    playbooks = _match_playbooks(text or "") if playbooks else []
    for fam, _, entries in playbooks:
        covered.update(f"FORTIS_PLAYBOOKS::{e['id']}" for e in entries)
    return {"exact": exact, "unknown": unknown, "lists": _enumerations(text or ""), "ids": covered,
            "playbooks": playbooks}


def render(result: Dict) -> str:
    """Render a lookup result as a prompt block ('' when nothing matched)."""
    playbooks = result.get("playbooks") or []
    if not (result["exact"] or result["unknown"] or result["lists"] or playbooks):
        return ""
    parts = ["=== Authoritative reference (exact matches from Fortis' local framework data) ===",
             "Use these IDs, names, counts and orderings exactly. Do not add, rename or renumber "
             "items in a complete list. If an ID is marked NOT FOUND, say it could not be verified "
             "against the local reference instead of guessing its name."]
    for fw, e in result["exact"]:
        ver = f" ({e['version']})" if e.get("version") else ""
        title = f" - {_name(e)}" if _name(e) else ""
        tactic = f" Tactic: {e['tactic']}." if e.get("tactic") and "Tactic:" not in e.get("text", "") else ""
        parts.append(f"[{fw} {e['id']}{title}{ver}] {e.get('text', '')}{tactic}")
    for fw, i in result["unknown"]:
        ver = _version(fw)
        parts.append(f"[{fw} {i}] NOT FOUND in the local reference{f' ({ver})' if ver else ''}.")
    for fw, heading, lines in result["lists"]:
        parts.append(f"[{fw}] {heading}:")
        parts.extend(f"  - {ln}" for ln in lines)
    for fam, hits, entries in playbooks:
        parts.append(f"[FORTIS_PLAYBOOKS {fam}] Local threat-intel playbook from a previous investigation. "
                     f"Indicators in this question that match it: {', '.join(hits)}. Base conclusions only on "
                     f"observations that match; say which observations the playbook does not cover.")
        for e in entries:
            parts.append(f"  [{e['id']} - {e.get('title', '')}] {e.get('text', '')}")
    return "\n".join(parts)
