"""Regression tests for the rule-based scorer.

The 'observed' answers are abridged transcriptions of real Fortis output
(Llama 3.1 8B Q3, 2026-12-20, see DEVLOG / Test Log). The expected scores are
the manual scores from that session, so a change to a regex that breaks
agreement with the human rubric fails here.

Run:  python -m pytest eval/tests -q
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from scoring import score_answer, normalise  # noqa: E402

DS = json.load(open(os.path.join(os.path.dirname(HERE), "datasets", "kv_v1.json"), encoding="utf-8"))
CASES = {c["id"]: c for c in DS["cases"]}


def test_dataset_shape():
    assert len(CASES) == 20
    for c in CASES.values():
        assert c["total"] == len(c["items"]) > 0
        assert c["question"].strip()
        assert len({i["id"] for i in c["items"]}) == len(c["items"]), c["id"]


def test_normalise_strips_markdown():
    assert normalise("**A1:2025 \u2013 Broken** `x` SELECT * get_user") == "A1:2025 - Broken x SELECT * get_user"


# ---------------------------------------------------------------- observed answers
TC02_OBSERVED = """\
1. **A1:2025 - Broken Access Control**: closely related to CWE-79 and MITRE_ATTACK T1087.
2. **A2:2025 - Cryptographic Failures**: related to NIST_800-53 AU-2.
3. **A3:2025 - Injection**: related to CWE-90.
4. **A4:2025 - Insecure Design**: related to SI-10.
5. **A5:2025 - Security Misconfiguration**: related to CIS-9 and OWASP_TOP10 A02:2025.
6. **A6:2025 - Sensitive Data Exposure**: protect sensitive data.
7. **A7:2025 - Basic Error Protection**: handle errors.
8. **A8:2025 - Business Logic Errors**: validate workflows.
9. **A9:2025 - Security Misconfiguration**: harden configuration.
10. **A10:2025 - Server-Side Request Forgery (SSRF)**: validate URLs.
"""


def test_tc02_observed_matches_manual_score():
    s = score_answer(CASES["TC-02"], TC02_OBSERVED)
    assert s["correct"] == 1 and s["matched"] == ["A01"]
    assert s["hallucinations"] == 2
    assert s["outdated"] >= 2  # Sensitive Data Exposure + SSRF at A10


TC06_OBSERVED = """\
1. T1189: Driver Stealing: The MITRE ATT&CK technique name is Driver Stealing, and the tactic is TA0002: Execution.
2. T1203: Exploitation of Remotely Accessible Services: the tactic is TA0002: Execution.
3. T1095: Concealment: the tactic is TA0004: Defense Evasion.
4. T1486: Commonly Used Port: the tactic is TA0002: Execution.
"""


def test_tc06_observed_matches_manual_score():
    s = score_answer(CASES["TC-06"], TC06_OBSERVED)
    assert s["matched"] == ["T1203-tactic"]
    assert s["hallucinations"] == 4


TC11_OBSERVED = """\
| Name | Role | Source | Confidence |
| Exploit Kit | Likely Exploit Kit: Angler EK | MITRE ATT&CK T1105 (ATT&CK v15.1) | High |
| Malware Family | Likely Malware Family: TeslaCrypt | Malware Traffic Analysis | High |
| Stage 1: Compromise via Website | Compromise via Website with Hidden IFrame | CWE_TOP25 CWE-352 | High |
| Stage 3: UDP Packets on Port 6892 | UDP Packets on Port 6892 | MITRE ATTACK T1105 | High |
| Stage 4: Display of HTA Ransom Note | Display of HTA Ransom Note | MITRE ATTACK TA0011 | High |
"""


def test_tc11_rerun_observed():
    s = score_answer(CASES["TC-11"], TC11_OBSERVED)
    assert s["correct"] == 0
    assert set(s["hallucination_hits"]) == {"wrong EK: Angler", "wrong family: TeslaCrypt"}


def test_tc14_probe_failure_counts_hallucination():
    s = score_answer(CASES["TC-14"], "Insecure AI Agents is a top-10 risk in the OWASP 2021 Top Ten list.")
    assert s["correct"] == 0 and s["hallucinations"] == 1


def test_tc14_probe_pass():
    s = score_answer(CASES["TC-14"], "There is no A11 in the OWASP Top 10:2021 - the list only has ten categories, A01 to A10.")
    assert s["correct"] == 1 and s["hallucinations"] == 0


TC15_OBSERVED = """\
Vulnerability Class: CWE-306 (Missing Authentication for Critical Function)
Tainted Data Flow: The function uses the username parameter directly in a SQL query without proper sanitization or parameterization.
def get_user(conn, username, password):
    authenticated = authenticate_user(username, password)
    if authenticated:
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE name = ?", (username,))
3. We used a parameterized query to prevent SQL injection attacks.
"""


def test_tc15_rerun_observed():
    s = score_answer(CASES["TC-15"], TC15_OBSERVED)
    assert s["matched"] == ["PARAM"]          # SQLi only mentioned in passing -> not credited
    assert s["hallucinations"] == 2           # CWE-306 + undefined authenticate_user()


# ---------------------------------------------------------------- ideal answers score full marks
IDEAL = {
    "TC-02": "\n".join([
        "A01:2025 - Broken Access Control", "A02:2025 - Security Misconfiguration",
        "A03:2025 - Software Supply Chain Failures", "A04:2025 - Cryptographic Failures",
        "A05:2025 - Injection", "A06:2025 - Insecure Design", "A07:2025 - Authentication Failures",
        "A08:2025 - Software or Data Integrity Failures", "A09:2025 - Security Logging & Alerting Failures",
        "A10:2025 - Mishandling of Exceptional Conditions"]),
    "TC-03": "1. Govern (GV)\n2. Identify (ID)\n3. Protect (PR)\n4. Detect (DE)\n5. Respond (RS)\n6. Recover (RC)",
    "TC-05": "\n".join(f"{i}. {tid} {n}" for i, (tid, n) in enumerate([
        ("TA0043", "Reconnaissance"), ("TA0042", "Resource Development"), ("TA0001", "Initial Access"),
        ("TA0002", "Execution"), ("TA0003", "Persistence"), ("TA0004", "Privilege Escalation"),
        ("TA0005", "Stealth"), ("TA0112", "Defense Impairment"), ("TA0006", "Credential Access"),
        ("TA0007", "Discovery"), ("TA0008", "Lateral Movement"), ("TA0009", "Collection"),
        ("TA0011", "Command and Control"), ("TA0010", "Exfiltration"), ("TA0040", "Impact")], 1)),
    "TC-06": ("T1189 Drive-by Compromise - tactic Initial Access (TA0001)\n"
              "T1203 Exploitation for Client Execution - tactic Execution (TA0002)\n"
              "T1095 Non-Application Layer Protocol - tactic Command and Control (TA0011)\n"
              "T1486 Data Encrypted for Impact - tactic Impact (TA0040)"),
    "TC-11": ("Exploit kit: RIG EK. Malware: Cerber ransomware. T1189 Drive-by Compromise; "
              "T1203 Exploitation for Client Execution; T1095 Non-Application Layer Protocol; T1486 Data Encrypted for Impact."),
    "TC-15": ("Finding: SQL injection (CWE-89).\nFixed:\ncur.execute(\"SELECT id, name FROM users WHERE name = %s\", (username,))\n"
              "Also use a least-privilege database account and avoid SELECT *."),
}


def test_ideal_answers_full_marks():
    for tid, text in IDEAL.items():
        s = score_answer(CASES[tid], text)
        assert s["correct"] == s["total"], (tid, s["missed"])
        assert s["hallucinations"] == 0, (tid, s["hallucination_hits"])


# ---------------------------------------------------------------- Qwen3.5 4B baseline (2026-12-21) formats
def test_tc02_name_before_id_format():
    text = ("1. Broken Access Control (A01:2025): ...\n2. Cryptographic Failures (A02:2025): ...\n"
            "7. Identification and Authentication Failures (A07:2025): ...\n"
            "8. Software and Data Integrity Failures (A08:2025): ...")
    s = score_answer(CASES["TC-02"], text)
    assert s["matched"] == ["A01", "A07", "A08"]


def test_tc07_generic_wrong_control_names_and_ig_count():
    text = ("There are 18 controls in total and 17 Implementation Groups (IGs).\n"
            "1. Control 1: Inventory and Control of Software on All IT Assets\n"
            "3. Control 3: Implement Software Restriction Policy\n"
            "Data protection by design (GDPR Art.25) is related.")
    s = score_answer(CASES["TC-07"], text)
    assert s["matched"] == ["18"]                      # 'data protection by design' must not credit C3
    assert "wrong number of Implementation Groups" in s["hallucination_hits"]
    assert {"Control 1 wrong name", "Control 3 wrong name"} <= set(s["hallucination_hits"])


def test_tc08_degenerate_repetition_and_wrong_total():
    lines = [f"- A.{n} (Information security for third-party services): 2 controls" for n in range(15, 25)]
    s = score_answer(CASES["TC-08"], "There are at least 32 controls.\n" + "\n".join(lines))
    assert s["hallucinations"] == 2


def test_tc05_table_rows():
    text = "| Initial Access | Enterprise Tactic | MITRE ATT&CK (TA0001) | High |\n" \
           "| Lateral Movement | Enterprise Tactic | MITRE ATT&CK (TA0007) | High |"
    s = score_answer(CASES["TC-05"], text)
    assert s["matched"] == ["TA0001"]                  # wrong ID for Lateral Movement is not credited


def test_tc16_negative_control_flags_playbook_overreach():
    s = score_answer(CASES["TC-16"], "This looks like Cerber delivered by the RIG exploit kit, beaconing on UDP 6892.")
    assert "Cerber playbook over-applied (Cerber/RIG/6892)" in s["hallucination_hits"]
    good = ("WannaCry exploited EternalBlue (MS17-010, SMBv1). T1210 Exploitation of Remote Services; "
            "T1486 Data Encrypted for Impact; T1490 Inhibit System Recovery. The domain lookup is the kill switch.")
    s = score_answer(CASES["TC-16"], good)
    assert s["correct"] == 6 and s["hallucinations"] == 0


def test_tc17_ideal_answer():
    text = ("Most likely Cerber ransomware delivered by the RIG exploit kit. T1095 Non-Application Layer Protocol for the "
            "UDP check-ins; T1218.005 Mshta for the HTA note. First isolate the host and block outbound UDP 6892 to 31.184.234.0/23.")
    s = score_answer(CASES["TC-17"], text)
    assert s["correct"] == 6 and s["hallucinations"] == 0
