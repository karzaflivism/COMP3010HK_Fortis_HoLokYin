# Fortis evaluation - 20261222-092251_fresh-qwen4b-run2

- Dataset: `kv_v1` | mode: **fresh** | repeat: 1
- Model: `Qwen3.5-4B-Q4_K_M.gguf` | commit: `c526995`
- Started 2026-12-22T09:22:51 - finished 2026-12-22T09:28:22
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 10697 MiB, 24576 MiB, 0 %
- Env: {}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 18 (0) |
| Accuracy (items) | **36.8%** (49/133) |
| Hallucinations | **26** (rate 19.5% per item) |
| Outdated claims | 5 |
| Latency mean / median / p90 (s) | 18.27 / 12.4 / 31.49 |
| Time to first token mean (s) | 0.7 |
| Est. tokens/s mean | 48.8 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 3 | 38.1% | 4.8% | 32.16 |
| NIST CSF | 2 | 38.5% | 7.7% | 5.28 |
| MITRE ATT&CK | 2 | 8.7% | 21.7% | 9.23 |
| CIS Controls | 1 | 11.1% | 66.7% | 7.55 |
| ISO 27001 | 1 | 0.0% | 11.1% | 8.11 |
| Incident Response | 2 | 45.5% | 0.0% | 12.29 |
| CW1 Case | 1 | 0.0% | 33.3% | 12.46 |
| Other | 3 | 46.7% | 53.3% | 16.37 |
| Lab | 3 | 80.8% | 7.7% | 33.81 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01](answers/TC-01.md) | 7/10 | 0 | 0 | 26.86 | 0.57 | A01, A06, A07 |
| [TC-02](answers/TC-02.md) | 1/10 | 0 | 2 | 56.16 | 0.46 | A02, A03, A04, A05, A06, A07, A08, A09, A10 |
| [TC-03](answers/TC-03.md) | 5/6 | 0 | 1 | 6.23 | 0.54 | GV |
| [TC-04](answers/TC-04.md) | 0/7 | 1 | 0 | 4.33 | 0.4 | GV, GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC |
| [TC-05](answers/TC-05.md) | 2/15 | 1 | 1 | 10.74 | 0.47 | TA0043, TA0042, TA0003, TA0004, TA0005, TA0112, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040 |
| [TC-06](answers/TC-06.md) | 0/8 | 4 | 0 | 7.73 | 0.39 | T1189-name, T1189-tactic, T1203-name, T1203-tactic, T1095-name, T1095-tactic, T1486-name, T1486-tactic |
| [TC-07](answers/TC-07.md) | 1/9 | 6 | 0 | 7.55 | 0.68 | 153, IGs, IG1, C1, C2, C3, C4, C5 |
| [TC-08](answers/TC-08.md) | 0/9 | 1 | 1 | 8.11 | 0.28 | 93, ORG, ORG37, PEO, PEO8, PHY, PHY14, TEC, TEC34 |
| [TC-09](answers/TC-09.md) | 1/5 | 0 | 0 | 12.23 | 0.54 | P2, P3, P4, R3 |
| [TC-10](answers/TC-10.md) | 4/6 | 0 | 0 | 12.34 | 0.47 | CRD, BKP |
| [TC-11](answers/TC-11.md) | 0/6 | 2 | 0 | 12.46 | 0.65 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12](answers/TC-12.md) | 4/8 | 6 | 0 | 23.68 | 0.53 | AV, AC, UI, S |
| [TC-13](answers/TC-13.md) | 2/4 | 0 | 0 | 13.57 | 0.75 | DOC, PROC |
| [TC-14](answers/TC-14.md) | 0/1 | 1 | 0 | 13.47 | 0.46 | NOEXIST |
| [TC-15](answers/TC-15.md) | 1/3 | 2 | 0 | 11.87 | 0.55 | SQLI, HARD |
| [LAB-02A](answers/LAB-02A.md) | 7/9 | 0 | 0 | 21.02 | 1.57 | CRED, VPN |
| [LAB-02B](answers/LAB-02B.md) | 6/7 | 1 | 0 | 48.93 | 1.37 | IAMESC |
| [LAB-04](answers/LAB-04.md) | 8/10 | 1 | 0 | 31.49 | 1.94 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
