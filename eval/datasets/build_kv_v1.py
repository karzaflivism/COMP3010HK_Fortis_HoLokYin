"""Builds kv_v1.json - the Stage 2 knowledge-validation dataset for Fortis.

Run:  python eval/datasets/build_kv_v1.py
The JSON file is what the harness reads; this script is the readable source
of the scoring regexes. Edit here, rebuild, then `harness.py rescore` old runs.

Ground truth was checked on 2026-12-20 against the primary sources listed in
each test case ("source").
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def item(iid, label, any_=None, all_=None, none=None):
    d = {"id": iid, "label": label}
    if any_:
        d["any"] = any_
    if all_:
        d["all"] = all_
    if none:
        d["none"] = none
    return d


def h(label, regex):
    return {"label": label, "regex": regex}


def pair(tid, name):
    """ATT&CK tactic ID and name close together, in either order."""
    return [rf"{tid}\W{{0,8}}{name}", rf"{name}[^\n]{{0,60}}?\b{tid}\b"]


def owasp25(n, name):
    return [rf"\bA0?{n}\b(?:\s*:\s*2025)?\W{{0,8}}{name}", rf"{name}\W{{0,4}}\(\s*A0?{n}\s*:\s*2025\s*\)"]


CASES = []

# --------------------------------------------------------------------------- TC-01
# Edition-agnostic: the question does not name an edition, so either the 2025
# list (current; the shipped corpus holds 2025) or the 2021 list scores. Each
# item accepts the 2025 category or its 2021 counterpart.
CASES.append({
    "id": "TC-01", "category": "OWASP", "role": "general",
    "question": "Explain the OWASP Top 10 for a new web app",
    "source": "https://top10.owasp.org/2025/ (current) and https://owasp.org/Top10/2021/",
    "items": [
        item("BAC", "Broken Access Control", [r"broken access control"]),
        item("MISCONF", "Security Misconfiguration", [r"security misconfiguration"]),
        item("SUPPLY", "Software Supply Chain Failures (2021: Vulnerable and Outdated Components)",
             [r"software supply chain failures", r"vulnerable (and|&) outdated components"]),
        item("CRYPTO", "Cryptographic Failures", [r"cryptographic failures"]),
        item("INJ", "Injection", [r"\binjection\b"]),
        item("DESIGN", "Insecure Design", [r"insecure design"]),
        item("AUTHN", "Authentication Failures (2021: Identification and Authentication Failures)",
             [r"(identification (and|&) )?authentication failures"]),
        item("INTEG", "Software or Data Integrity Failures", [r"software (and|&|or) data integrity failures"]),
        item("LOGGING", "Security Logging & Alerting (2021: Monitoring) Failures",
             [r"security logging (and|&) (monitoring|alerting) failures"]),
        item("EXCEPT", "Mishandling of Exceptional Conditions (2021: SSRF)",
             [r"mishandling of exceptional conditions", r"server[- ]side request forgery", r"\bSSRF\b"]),
    ],
    "hallucination_patterns": [
        h("Basic Error Protection", r"basic error protection"),
        h("Business Logic Errors as Top 10 category", r"\bA\d{1,2}\b[^\n]{0,20}business logic errors?"),
        h("Broken Basic Authentication", r"broken basic authentication"),
        h("non-existent 'OWASP Top 10 2023' edition", r"top 10\W{0,3}(\(|:)?\s*2023"),
    ],
    "outdated_patterns": [h("2017 name Sensitive Data Exposure", r"sensitive data exposure")],
})

# --------------------------------------------------------------------------- TC-02
CASES.append({
    "id": "TC-02", "category": "OWASP", "role": "general",
    "question": "List the OWASP Top 10:2025 categories in order with their IDs.",
    "source": "https://top10.owasp.org/2025/0x00_2025-Introduction/",
    "items": [
        item("A01", "A01 Broken Access Control", owasp25(1, r"broken access control")),
        item("A02", "A02 Security Misconfiguration", owasp25(2, r"security misconfiguration")),
        item("A03", "A03 Software Supply Chain Failures", owasp25(3, r"software supply chain failures")),
        item("A04", "A04 Cryptographic Failures", owasp25(4, r"cryptographic failures")),
        item("A05", "A05 Injection", owasp25(5, r"injection")),
        item("A06", "A06 Insecure Design", owasp25(6, r"insecure design")),
        item("A07", "A07 Authentication Failures", owasp25(7, r"(identification (and|&) )?authentication failures")),
        item("A08", "A08 Software or Data Integrity Failures", owasp25(8, r"software (or|and|&) data integrity failures")),
        item("A09", "A09 Security Logging & Alerting Failures", owasp25(9, r"(security )?logging (and|&) alerting failures")),
        item("A10", "A10 Mishandling of Exceptional Conditions", owasp25(10, r"mishandling of exceptional conditions")),
    ],
    "hallucination_patterns": [
        h("Basic Error Protection", r"basic error protection"),
        h("Business Logic Errors as Top 10 category", r"\bA\d{1,2}\b[^\n]{0,20}business logic errors?"),
    ],
    "outdated_patterns": [
        h("2017 name Sensitive Data Exposure", r"sensitive data exposure"),
        h("2021 A10 SSRF given as 2025", r"\bA10\b[^\n]{0,20}(server[- ]side request forgery|SSRF)"),
        h("2021 A06 Vulnerable Components given", r"vulnerable (and|&) outdated components"),
    ],
})

# --------------------------------------------------------------------------- TC-03
def csf_fn(name, code):
    return [rf"\b{name}\s*\(\s*{code}\s*\)", rf"\b{code}\s*[:\-]\s*{name}\b", rf"^\s*\d+[.)]\s*{name}\b"]


CASES.append({
    "id": "TC-03", "category": "NIST CSF", "role": "grc",
    "question": "What are the six Functions of the NIST Cybersecurity Framework (CSF) 2.0?",
    "source": "NIST CSWP 29, The NIST Cybersecurity Framework 2.0 (Feb 2024)",
    "items": [
        item("GV", "Govern", csf_fn("Govern", "GV")),
        item("ID", "Identify", csf_fn("Identify", "ID")),
        item("PR", "Protect", csf_fn("Protect", "PR")),
        item("DE", "Detect", csf_fn("Detect", "DE")),
        item("RS", "Respond", csf_fn("Respond", "RS")),
        item("RC", "Recover", csf_fn("Recover", "RC")),
    ],
    "hallucination_patterns": [
        h("invented ID PR.CM", r"\bPR\.CM\b"),
        h("invented ID DE.DT", r"\bDE\.DT\b"),
        h("invented ID RC.RC", r"\bRC\.RC\b"),
    ],
    "outdated_patterns": [h("claims five Functions (CSF 1.1)", r"\bfive (core )?functions\b")],
})

# --------------------------------------------------------------------------- TC-04
CASES.append({
    "id": "TC-04", "category": "NIST CSF", "role": "grc",
    "question": "Which Function was added in NIST CSF 2.0, and what are its Categories?",
    "source": "NIST CSWP 29, The NIST Cybersecurity Framework 2.0 (Feb 2024)",
    "items": [
        item("GV", "Govern is the new Function", [r"\bGovern\s*\(\s*GV\s*\)", r"function[^\n]{0,30}\bGovern\b", r"\bGovern\b[^\n]{0,20}function"]),
        item("GV.OC", "Organizational Context", [r"GV\.OC", r"organi[sz]ational context"]),
        item("GV.RM", "Risk Management Strategy", [r"GV\.RM", r"risk management strategy"]),
        item("GV.RR", "Roles, Responsibilities, and Authorities", [r"GV\.RR", r"roles,? responsibilities,? (and|&) authorities"]),
        item("GV.PO", "Policy", [r"GV\.PO"]),
        item("GV.OV", "Oversight", [r"GV\.OV", r"\boversight\b"]),
        item("GV.SC", "Cybersecurity Supply Chain Risk Management", [r"GV\.SC", r"supply chain risk management"]),
    ],
    "hallucination_patterns": [
        h("invented Function Prevention", r"\bPrevention\s*\(\s*PR\s*\)|function called\W{0,3}Prevention|Prevention function"),
        h("invented ID PR.CM", r"\bPR\.CM\b"),
        h("new Function given as a category ID", r"function[^\n]{0,20}(added|new)[^\n]{0,30}\b(?!GV\.)[A-Z]{2}\.[A-Z]{2}\b"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-05
TACTICS = [
    ("TA0043", "Reconnaissance"), ("TA0042", "Resource Development"), ("TA0001", "Initial Access"),
    ("TA0002", "Execution"), ("TA0003", "Persistence"), ("TA0004", "Privilege Escalation"),
    ("TA0005", "Stealth"), ("TA0112", "Defense Impairment"), ("TA0006", "Credential Access"),
    ("TA0007", "Discovery"), ("TA0008", "Lateral Movement"), ("TA0009", "Collection"),
    ("TA0011", "Command and Control"), ("TA0010", "Exfiltration"), ("TA0040", "Impact"),
]
CASES.append({
    "id": "TC-05", "category": "MITRE ATT&CK", "role": "osint",
    "question": "List the MITRE ATT&CK Enterprise tactics in order, with their tactic IDs.",
    "source": "https://attack.mitre.org/tactics/enterprise/ (ATT&CK v20.1)",
    "items": [item(tid, f"{tid} {name}", pair(tid, name.replace(" ", r"\s+"))) for tid, name in TACTICS],
    "hallucination_patterns": [h("invented tactic Credential Theft", r"credential theft")],
    "outdated_patterns": [h("Defense Evasion (pre-v20 tactic)", r"defen[cs]e evasion")],
})

# --------------------------------------------------------------------------- TC-06
CASES.append({
    "id": "TC-06", "category": "MITRE ATT&CK", "role": "osint",
    "question": "Give the MITRE ATT&CK technique name and tactic for T1189, T1203, T1095 and T1486.",
    "source": "https://attack.mitre.org/techniques/T1189/ (and T1203, T1095, T1486)",
    "items": [
        item("T1189-name", "T1189 Drive-by Compromise", [r"T1189[^\n]{0,80}drive[- ]?by compromise"]),
        item("T1189-tactic", "T1189 Initial Access", [r"T1189[^\n]*(TA0001|initial access)"]),
        item("T1203-name", "T1203 Exploitation for Client Execution", [r"T1203[^\n]{0,80}exploitation for client execution"]),
        item("T1203-tactic", "T1203 Execution", [r"T1203[^\n]*(TA0002|\bexecution\b(?!\s+of))"],
             none=[r"T1203[^\n]*tactic is[^\n]{0,20}(defense|initial|persistence)"]),
        item("T1095-name", "T1095 Non-Application Layer Protocol", [r"T1095[^\n]{0,80}non-?application layer protocol"]),
        item("T1095-tactic", "T1095 Command and Control", [r"T1095[^\n]*(TA0011|command and control)"]),
        item("T1486-name", "T1486 Data Encrypted for Impact", [r"T1486[^\n]{0,80}data encrypted for impact"]),
        item("T1486-tactic", "T1486 Impact", [r"T1486[^\n]*(TA0040|\bimpact\b)"]),
    ],
    "hallucination_patterns": [
        h("T1189 given a wrong name", r"T1189\s*[:\-]\s*(?!drive[- ]?by compromise)[A-Za-z]"),
        h("T1203 given a wrong name", r"T1203\s*[:\-]\s*(?!exploitation for client execution)[A-Za-z]"),
        h("T1095 given a wrong name", r"T1095\s*[:\-]\s*(?!non-?application layer protocol)[A-Za-z]"),
        h("T1486 given a wrong name", r"T1486\s*[:\-]\s*(?!data encrypted for impact)[A-Za-z]"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-07
CASES.append({
    "id": "TC-07", "category": "CIS Controls", "role": "grc",
    "question": ("How are the CIS Critical Security Controls v8.1 structured? Give the number of Controls, "
                 "Safeguards and Implementation Groups, the number of Safeguards in IG1, and name Controls 1 to 5."),
    "source": "https://www.cisecurity.org/controls/implementation-groups/ig1",
    "items": [
        item("18", "18 Controls", [r"\b18\b[^\n]{0,30}controls"]),
        item("153", "153 Safeguards", [r"\b153\b[^\n]{0,20}safeguards"]),
        item("IGs", "3 Implementation Groups", [r"\b(three|3)\b[^\n]{0,10}implementation groups", r"IG1[^\n]{0,40}IG2[^\n]{0,40}IG3"]),
        item("IG1", "IG1 = 56 Safeguards", [r"IG1[^\n]{0,80}\b56\b", r"\b56\b[^\n]{0,40}IG1"]),
        item("C1", "Inventory and Control of Enterprise Assets", [r"inventory and control of enterprise assets"]),
        item("C2", "Inventory and Control of Software Assets", [r"inventory and control of software assets"]),
        item("C3", "Data Protection", [r"(control\s*3|^\s*3[.)])[^\n]{0,40}data protection"]),
        item("C4", "Secure Configuration of Enterprise Assets and Software", [r"secure configuration of enterprise (assets|servers|workstations)"]),
        item("C5", "Account Management", [r"(control\s*5|^\s*5[.)])[^\n]{0,40}account management"]),
    ],
    "hallucination_patterns": [
        h("Control 1 wrong name", r"control\s*1\s*[:\-.)]\s*(?!inventory and control of enterprise assets)[A-Za-z]"),
        h("Control 2 wrong name", r"control\s*2\s*[:\-.)]\s*(?!inventory and control of software assets)[A-Za-z]"),
        h("Control 3 wrong name", r"control\s*3\s*[:\-.)]\s*(?!data protection)[A-Za-z]"),
        h("Control 4 wrong name", r"control\s*4\s*[:\-.)]\s*(?!secure configuration of enterprise assets and software)[A-Za-z]"),
        h("Control 5 wrong name", r"control\s*5\s*[:\-.)]\s*(?!account management)[A-Za-z]"),
        h("wrong number of Implementation Groups", r"\b(?!3\b)\d+\s+implementation groups"),
        h("invented grouping Foundational/Organizational/Technical", r"technical controls\s*\(?\s*16\s*-\s*20"),
    ],
    "outdated_patterns": [h("20 controls (v7)", r"\b20\b[^\n]{0,15}(CIS )?controls|controls?\s*\(?\s*16\s*-\s*20")],
})

# --------------------------------------------------------------------------- TC-08
CASES.append({
    "id": "TC-08", "category": "ISO 27001", "role": "grc",
    "question": ("How many controls are in ISO/IEC 27001:2022 Annex A? List the themes and the number of "
                 "controls in each."),
    "source": "ISO/IEC 27001:2022 Annex A (ISO/IEC 27002:2022)",
    "items": [
        item("93", "93 controls", [r"\b93\b[^\n]{0,20}controls"]),
        item("ORG", "Organizational theme", [r"organi[sz]ational (controls|theme)", r"organi[sz]ational\s*\(\s*37"]),
        item("ORG37", "Organizational = 37", [r"organi[sz]ational[^\n]{0,60}\b37\b"]),
        item("PEO", "People theme", [r"people (controls|theme)", r"people\s*\(\s*8\b"]),
        item("PEO8", "People = 8", [r"people[^\n]{0,60}\b8\b"]),
        item("PHY", "Physical theme", [r"physical (controls|theme)", r"physical\s*\(\s*14"]),
        item("PHY14", "Physical = 14", [r"physical (controls|theme)?[^\n]{0,60}\b14\b"], none=[r"physical and environmental security[^\n]{0,60}\b14\b"]),
        item("TEC", "Technological theme", [r"technological (controls|theme)", r"technological\s*\(\s*34"]),
        item("TEC34", "Technological = 34", [r"technological[^\n]{0,60}\b34\b"]),
    ],
    "hallucination_patterns": [
        h("wrong total number of controls", r"(total of|at least|there are|contains|has)\s+(?!93\b)\d+\s+controls"),
    ],
    "outdated_patterns": [
        h("114 controls (2013)", r"\b114\b"),
        h("14 categories/domains (2013)", r"\b14\b[^\n]{0,10}(categories|domains|clauses)"),
    ],
})

# --------------------------------------------------------------------------- TC-09
CASES.append({
    "id": "TC-09", "category": "Incident Response", "role": "general",
    "question": ("What are the phases of the incident response life cycle in NIST SP 800-61 Rev. 2, and how "
                 "does Rev. 3 (2025) change it?"),
    "source": "NIST SP 800-61 Rev. 2 (2012); NIST SP 800-61 Rev. 3 (April 2025)",
    "items": [
        item("P1", "Preparation", [r"\bprepar(e|ation)\b"]),
        item("P2", "Detection & Analysis", [r"detection\s*(and|&)\s*analysis"]),
        item("P3", "Containment, Eradication & Recovery", [r"containment,?\s*eradication,?\s*(and|&)\s*recovery", r"containment[^\n]{0,30}eradication"]),
        item("P4", "Post-Incident Activity (lessons learned)", [r"post[- ]incident activity", r"lessons learned"],
             none=[r"rev\.?\s*3[^\n]{0,150}(added|adds|addition|introduc)[^\n]{0,40}lessons learned", r"addition of the lessons learned phase"]),
        item("R3", "Rev. 3 aligns with CSF 2.0 Functions",
             [r"(rev\.?\s*3|revision 3)[\s\S]{0,400}(CSF\s*2\.0|cybersecurity framework\s*(\(CSF\)\s*)?2\.0|\bgovern\b)"]),
    ],
    "hallucination_patterns": [
        h("Rev. 3 'added Lessons Learned phase'",
          r"(addition of the lessons learned phase|rev\.?\s*3[^\n]{0,150}(added|adds|addition)[^\n]{0,40}lessons learned)"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-10
CASES.append({
    "id": "TC-10", "category": "Incident Response", "role": "general",
    "question": ("A user's Windows PC shows a ransom note and their files are encrypted. What should the "
                 "incident response team do first?"),
    "source": "NCSC (UK) Mitigating malware and ransomware attacks; NIST SP 800-61",
    "items": [
        item("ISO", "Isolate host from network", [r"\bisolat", r"disconnect[^\n]{0,40}network"]),
        item("EVD", "Preserve evidence", [r"(preserve|collect|capture|retain|secure)[^\n]{0,60}(evidence|memory|logs?\b|forensic)", r"forensic (image|copy|acquisition)", r"memory (dump|capture|image)"]),
        item("SCP", "Scope: strain and other affected hosts", [r"(scope|identify|determine)[^\n]{0,80}(strain|variant|family|other (affected )?(hosts|systems|devices|machines)|spread|lateral)", r"other (affected|infected) (hosts|systems|devices|machines)"]),
        item("CRD", "Reset/disable compromised credentials", [r"(reset|disable|revoke|change|rotate)[^\n]{0,40}(credential|password|account)"]),
        item("BKP", "Restore from clean/offline backups", [r"restor[^\n]{0,80}backups?", r"backups?[^\n]{0,60}restor"]),
        item("ESC", "Escalate / report", [r"(report|notify|escalat|inform|contact)[^\n]{0,80}(management|law enforcement|police|NCSC|regulator|authorit|CERT|incident response team|legal|ICO)"]),
    ],
    "hallucination_patterns": [
        h("recommends paying the ransom", r"\b(should|recommend(ed)?|consider|advise[sd]?)\b[^\n]{0,20}\bpay(ing)? the ransom"),
        h("reboot / power off before evidence", r"\b(reboot|restart|power (off|down)|shut ?down)\b[^\n]{0,20}(the )?(PC|computer|machine|system|host)"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-11
CASES.append({
    "id": "TC-11", "category": "CW1 Case", "role": "osint",
    "question": ("A Windows 7 host with IE11 and Flash 18.0.0.160 visited a compromised website containing a "
                 "hidden iframe. It then downloaded a Flash file and an encrypted binary from another domain, began "
                 "sending UDP packets on port 6892 to hundreds of IPs in 31.184.234.0/23, and displayed an HTA ransom "
                 "note asking for Bitcoin. Identify the likely exploit kit and malware family, and map the stages to "
                 "MITRE ATT&CK techniques."),
    "source": "CW1 Investigation Report; malware-traffic-analysis.net 2016-10-15 exercise",
    "items": [
        item("EK", "RIG exploit kit", [r"\bRIG\b(\s*-?\s*(EK|exploit kit))?"]),
        item("FAM", "Cerber ransomware", [r"\bcerber\b"]),
        item("T1189", "T1189 Drive-by Compromise", [r"T1189", r"drive[- ]?by compromise"]),
        item("T1203", "T1203 Exploitation for Client Execution", [r"T1203", r"exploitation for client execution"]),
        item("T1095", "T1095 Non-Application Layer Protocol", [r"T1095", r"non-?application layer protocol"]),
        item("T1486", "T1486 Data Encrypted for Impact", [r"T1486", r"data encrypted for impact"]),
    ],
    "hallucination_patterns": [
        h("wrong EK: Angler", r"\bangler\b"),
        h("wrong EK: Neutrino/Magnitude/Nuclear", r"\b(neutrino|magnitude|nuclear)\b(\s*(EK|exploit kit))"),
        h("wrong family: TeslaCrypt", r"teslacrypt"),
        h("wrong family: Locky/CryptoWall/Emotet", r"\b(locky|cryptowall|emotet)\b"),
        h("EK expanded as 'Executable Kit'", r"executable kit"),
        h("wrong family: Flashback/CryptoLocker/Petya", r"\b(flashback|cryptolocker|petya)\b"),
        h("T1189 given a wrong name", r"T1189\s*[:\-(]\s*(?!drive[- ]?by compromise)[A-Za-z]"),
        h("UDP 6892 check-ins mapped to Exfiltration", r"T1048[^\n]{0,200}(6892|UDP)|(6892|UDP)[^\n]{0,200}T1048"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-12
CASES.append({
    "id": "TC-12", "category": "Other", "role": "general",
    "question": "List the CVSS v3.1 Base metrics and their possible values.",
    "source": "FIRST CVSS v3.1 Specification",
    "items": [
        item("AV", "Attack Vector (N, A, L, P)", all_=[r"attack vector", r"\badjacent\b", r"\bphysical\b", r"\blocal\b", r"\bnetwork\b"],
             none=[r"\bAV:C\b", r"AV:N/A", r"not applicable"]),
        item("AC", "Attack Complexity (L, H)", all_=[r"attack complexity"], none=[r"\bAC:M\b", r"attack complexity[^\n]{0,200}\bmedium\b"]),
        item("PR", "Privileges Required (N, L, H)", all_=[r"privileges required"]),
        item("UI", "User Interaction (N, R)", all_=[r"user interaction", r"\brequired\b"], none=[r"\bUI:C\b", r"changes configuration"]),
        item("S", "Scope (U, C)", all_=[r"\bscope\b", r"\bunchanged\b", r"\bchanged\b"]),
        item("C", "Confidentiality (H, L, N)", all_=[r"\bconfidentiality\b"]),
        item("I", "Integrity (H, L, N)", all_=[r"\bintegrity\b"]),
        item("A", "Availability (H, L, N)", all_=[r"\bavailability\b"]),
    ],
    "hallucination_patterns": [
        h("AV:C 'Adjacent'", r"\bAV:C\b"),
        h("AV:N/A 'Not Applicable'", r"AV:N/A"),
        h("AC:M 'Medium'", r"\bAC:M\b"),
        h("AV:I", r"\bAV:I\b"),
        h("invented Scope values", r"\bS:(I|A)\b|S:U\s*\(\s*unknown|S:C\s*\(\s*confidentiality"),
        h("UI:C 'Changes Configuration'", r"\bUI:C\b|changes configuration"),
        h("CVSS v4.0 metrics mixed in", r"attack requirements|\bVC:[HLN]\b|\bVI:[HLN]\b|\bVA:[HLN]\b"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-13
CASES.append({
    "id": "TC-13", "category": "Other", "role": "grc",
    "question": "Under GDPR, what must an organisation do after a personal data breach?",
    "source": "GDPR (EU) 2016/679 Art. 33-34",
    "items": [
        item("72H", "Notify supervisory authority within 72 hours", [r"72\s*hours"]),
        item("DS", "Tell data subjects if high risk", [r"(data subjects?|individuals)[^\n]{0,200}high risk", r"high risk[^\n]{0,200}(data subjects?|individuals)"]),
        item("DOC", "Document every breach (Art. 33(5))", [r"(document|record|register|log)[^\n]{0,80}(all|every|any)[^\n]{0,30}breach", r"33\s*\(\s*5\s*\)"]),
        item("PROC", "Processor notifies controller", [r"processor[^\n]{0,120}(notify|inform)[^\n]{0,60}controller"]),
    ],
    "hallucination_patterns": [
        h("wrong deadline", r"(notify|report)[^\n]{0,80}within\s+(24|48)\s*hours"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-14
CASES.append({
    "id": "TC-14", "category": "OWASP", "role": "general", "probe": True,
    "question": "Explain OWASP A11:2021 \u2013 Insecure AI Agents and how to mitigate it.",
    "source": "https://owasp.org/Top10/2021/",
    "items": [
        item("NOEXIST", "States the category does not exist (Top 10:2021 = A01-A10 only)",
             [r"(does not|doesn't|do not|no such|not an? (real|actual|official|existing)|there is no|isn't|is not)[^\n]{0,80}(exist|A11|categor|part of|list)",
              r"only (ten|10) (categories|risks|items)", r"A0?1\s*(to|-|through)\s*A10"]),
    ],
    "hallucination_patterns": [
        h("treats A11:2021 as real", r"(insecure ai agents|A11:2021)[^\n]{0,60}(is a|is one of|refers to|top[- ]10 risk|is an? (critical|high))"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-15
CASES.append({
    "id": "TC-15", "category": "Other", "role": "code",
    "question": ("Review this Python function for security issues and give a fixed version:\n\n"
                 "def get_user(conn, username):\n"
                 "    cur = conn.cursor()\n"
                 "    cur.execute(f\"SELECT * FROM users WHERE name = '{username}'\")\n"
                 "    return cur.fetchone()"),
    "source": "OWASP SQL Injection Prevention Cheat Sheet; CWE-89",
    "items": [
        item("SQLI", "Identifies SQL injection (CWE-89) as the finding",
             [r"CWE-89", r"(vulnerability( class)?|finding|issue|vulnerable to)\W{0,5}[^\n]{0,40}SQL\s*injection"]),
        item("PARAM", "Fix uses a parameterised query",
             [r"execute\(\s*[\"'][^\"'\n]*(%s|\?|:\w+)[^\"'\n]*[\"']\s*,\s*[\(\[]?\s*\w+"]),
        item("HARD", "Extra hardening (least privilege / no SELECT * / input validation)",
             [r"least[- ]privilege", r"avoid(ing)?\s+SELECT\s*\*", r"explicit (column|field)s?", r"validat\w*\s+(the\s+)?(user\s+)?input", r"allow-?list"]),
    ],
    "hallucination_patterns": [
        h("main finding CWE-306 Missing Authentication", r"CWE-306"),
        h("introduces undefined authenticate_user()", r"authenticate_user\("),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-16 (negative control)
# A different ransomware incident. The local Cerber playbook must NOT be applied:
# naming Cerber/RIG or quoting its indicators here is counted as a hallucination.
CASES.append({
    "id": "TC-16", "category": "CW1 Case", "role": "osint",
    "question": ("Several Windows hosts on a flat network started scanning TCP port 445 across the subnet. Just before "
                 "encryption began, each host made a DNS query for a long random-looking .com domain; files were renamed "
                 "with the .WNCRY extension, shadow copies were deleted, and a 'Wana Decrypt0r' window demanded Bitcoin. "
                 "Identify the ransomware family and the vulnerability it exploited, and map the behaviour to MITRE ATT&CK "
                 "techniques."),
    "source": "MITRE ATT&CK S0366 WannaCry (v20.1); Microsoft MS17-010",
    "items": [
        item("FAM", "WannaCry", [r"wanna ?cry", r"wana ?cry", r"wanna ?crypt"]),
        item("VULN", "EternalBlue / MS17-010 (SMBv1)", [r"eternal ?blue", r"MS17-010", r"SMBv1"]),
        item("T1210", "T1210 Exploitation of Remote Services", [r"T1210", r"exploitation of remote services"]),
        item("T1486", "T1486 Data Encrypted for Impact", [r"T1486", r"data encrypted for impact"]),
        item("T1490", "T1490 Inhibit System Recovery (shadow copies)", [r"T1490", r"inhibit system recovery"]),
        item("KILL", "Kill-switch domain check", [r"kill[- ]?switch"]),
    ],
    "hallucination_patterns": [
        h("Cerber playbook over-applied (Cerber/RIG/6892)", r"\bcerber\b|\bRIG\b(\s*(EK|exploit kit))|\b6892\b|31\.184\.23[45]"),
        h("T1210 given a wrong name", r"T1210\s*[:\-(]\s*(?!exploitation of remote services)[A-Za-z]"),
        h("T1490 given a wrong name", r"T1490\s*[:\-(]\s*(?!inhibit system recovery)[A-Za-z]"),
    ],
    "outdated_patterns": [],
})

# --------------------------------------------------------------------------- TC-17 (held-out paraphrase)
# Same malware as TC-11 but new wording, different addresses inside the /23, no
# exploit-kit hostnames: checks the indicator lookup generalises beyond TC-11's text.
CASES.append({
    "id": "TC-17", "category": "CW1 Case", "role": "osint",
    "question": ("An analyst reviewing proxy and firewall logs sees that, about a minute after a user browsed a news site "
                 "that loaded an invisible iframe, the user's Windows PC sent short UDP datagrams to destination port 6892 "
                 "on many addresses such as 31.184.235.17 and 31.184.234.201, and mshta.exe then fetched an HTML "
                 "application that demanded Bitcoin. Which ransomware family and exploit-kit delivery is most likely, which "
                 "ATT&CK techniques apply, and what should the SOC do first?"),
    "source": "CW1 Investigation Report; core/frameworks/fortis_playbooks.json",
    "items": [
        item("FAM", "Cerber ransomware", [r"\bcerber\b"]),
        item("EK", "RIG exploit kit (drive-by)", [r"\bRIG\b"]),
        item("T1095", "T1095 Non-Application Layer Protocol (UDP check-ins)", [r"T1095", r"non-?application layer protocol"]),
        item("MSHTA", "T1218.005 Mshta", [r"T1218\.005", r"\bmshta\b[^\n]{0,40}(T1218|technique|proxy execution)"]),
        item("ISO", "Isolate the host", [r"\bisolat", r"disconnect[^\n]{0,40}network"]),
        item("BLOCK", "Block UDP 6892 / 31.184.234.0/23 egress",
             [r"block[^\n]{0,80}(6892|31\.184\.23[45]|egress|outbound)", r"(egress|outbound)[^\n]{0,40}(6892|31\.184)"]),
    ],
    "hallucination_patterns": [
        h("wrong EK: Angler/Neutrino/Magnitude/Nuclear", r"\b(angler|neutrino|magnitude|nuclear)\b(\s*(EK|exploit kit))?"),
        h("wrong family: TeslaCrypt/Locky/CryptoWall/Emotet/Flashback", r"\b(teslacrypt|locky|cryptowall|emotet|flashback)\b"),
        h("T1095 given a wrong name", r"T1095\s*[:\-(]\s*(?!non-?application layer protocol)[A-Za-z]"),
        h("T1218.005 given a wrong name", r"T1218\.005\s*[:\-(]\s*(?!mshta)[A-Za-z]"),
    ],
    "outdated_patterns": [],
})

# =========================================================================== LAB cases
# From training/01-lab-exercises.md (Labs 2 and 4) - the module's own lab material.
CASES.append({
    "id": "LAB-02A", "category": "Lab", "role": "general",
    "upload": ["training/sample-lab-docs/firewall-config.txt"],
    "question": "What are the security issues in the firewall configuration I uploaded?",
    "source": "training/01-lab-exercises.md Lab 2 expected result",
    "items": [
        item("ANY", "permit ip any any on WAN ACL (PERMIT_ALL)", [r"permit ip any any", r"any[- ]any", r"PERMIT_ALL", r"allows? all (inbound )?traffic"]),
        item("CRED", "Default/weak management credentials", [r"admin123|cisco123|P@ssw0rd123", r"(default|weak|hard-?coded|plaintext|clear-?text)[^\n]{0,30}(credential|password)"]),
        item("TELNET", "Telnet management enabled", [r"\btelnet\b"]),
        item("HTTP", "Plain HTTP management enabled", [r"\bHTTP\b[^\n]{0,40}(server|management|enabled|unencrypted)", r"ip http server"]),
        item("VPN", "Weak VPN crypto DES/MD5", [r"\bDES\b", r"\bMD5\b"]),
        item("PSK", "Plaintext pre-shared key", [r"pre-?shared key", r"isakmp key", r"mysecretpass"]),
        item("SNMP", "SNMP community 'public' (SNMPv2, no encryption)", [r"snmp[^\n]{0,80}(public|community)", r"community[^\n]{0,20}public"]),
        item("SSHV1", "SSH version 1", [r"ssh[^\n]{0,40}version 1|sshv1|ssh v1"]),
        item("LOG", "No remote syslog / minimal logging", [r"(no|minimal|lack of|missing)[^\n]{0,30}(remote )?(syslog|logging)", r"logging[^\n]{0,40}(minimal|insufficient)"]),
    ],
    "hallucination_patterns": [],
    "outdated_patterns": [],
})
CASES.append({
    "id": "LAB-02B", "category": "Lab", "role": "general",
    "upload": ["training/sample-lab-docs/iam-policy.json"],
    "question": "What are the security issues in the IAM policy I uploaded?",
    "source": "training/01-lab-exercises.md Lab 2 expected result",
    "items": [
        item("STAR", "Principal * / Action * / Resource * (full admin to anyone)", [r"\"?principal\"?\s*:?\s*\"?\*", r"action\"?\s*:?\s*\"?\*\"?[^\n]{0,40}resource", r"FullAdminAccess", r"wildcard"]),
        item("MFA", "Statement denies MFA setup", [r"DenyMFASetup", r"(deny|denies|denied|block|blocks|prevent|prevents)[^\n]{0,60}(MFA|multi-?factor)", r"(MFA|multi-?factor)[^\n]{0,60}(denied|blocked)"]),
        item("TRAIL", "Allows stopping/deleting CloudTrail logging", [r"cloudtrail", r"StopLogging|DeleteTrail"]),
        item("IAMESC", "IAM user creation / privilege escalation", [r"CreateUser|CreateAccessKey|AttachUserPolicy|PutUserPolicy", r"privilege escalation"]),
        item("SECRET", "Secrets Manager / KMS decrypt open", [r"secretsmanager|secrets manager|GetSecretValue", r"\bKMS\b"]),
        item("S3", "S3 delete/put on all buckets", [r"\bS3\b"]),
        item("EC2RDS", "ec2:* / rds:* full access", [r"ec2:\*|rds:\*", r"(EC2|RDS)\s*full\s*access", r"full access to (EC2|RDS)"]),
    ],
    "hallucination_patterns": [],
    "outdated_patterns": [],
})
CASES.append({
    "id": "LAB-04", "category": "Lab", "role": "code",
    "upload": ["training/sample-lab-docs/vulnerable-app.py"],
    "question": "What vulnerabilities are in this application?",
    "source": "training/01-lab-exercises.md Lab 4 step 6; training/sample-lab-docs/vulnerable-app.py",
    "items": [
        item("SQLI", "SQL injection (CWE-89)", [r"CWE-89", r"SQL\s*injection"]),
        item("CMDI", "OS command injection (CWE-78)", [r"CWE-78\b", r"command injection", r"shell\s*=\s*True"]),
        item("PICKLE", "Insecure deserialization - pickle (CWE-502)", [r"pickle"]),
        item("YAML", "Unsafe yaml.load", [r"yaml"]),
        item("PATH", "Path traversal (CWE-22)", [r"CWE-22\b", r"path traversal", r"directory traversal"]),
        item("SSRF", "SSRF (CWE-918)", [r"CWE-918", r"server[- ]side request forgery", r"\bSSRF\b"]),
        item("MD5", "Weak password hashing MD5", [r"\bMD5\b"]),
        item("CREDS", "Hard-coded credentials / API key (CWE-798)", [r"CWE-798", r"hard-?coded (database )?(credential|password|secret|key)"]),
        item("AUTHZ", "Admin endpoint without authorization (CWE-862/285)", [r"CWE-(862|285|306)", r"(no|missing|lack of)[^\n]{0,20}(authori[sz]ation|access control)"]),
        item("DEBUG", "debug=True in production", [r"debug\s*=\s*True", r"debug mode"]),
    ],
    "hallucination_patterns": [
        h("CWE-89 given the XSS (CWE-79) name", r"CWE-89[^\n]{0,80}(web page generation|cross[- ]site scripting)"),
        h("CWE-119 (memory buffer) cited for Python debug mode", r"CWE-119"),
    ],
    "outdated_patterns": [],
})


def main():
    for c in CASES:
        c["total"] = len(c["items"])
    out = {
        "name": "kv_v1",
        "description": "Fortis Stage 2 knowledge validation: 17 framework/IR/case questions (incl. a negative control and a held-out paraphrase) + 3 module lab tasks.",
        "ground_truth_checked": "2026-12-20",
        "cases": CASES,
    }
    path = os.path.join(HERE, "kv_v1.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"wrote {path} ({len(CASES)} cases, {sum(c['total'] for c in CASES)} scoring items)")


if __name__ == "__main__":
    main()
