# Fortis evaluation - 20261221-104446_baseline-llama8b

- Dataset: `kv_v1` | mode: **fresh** | repeat: 1
- Model: `Qwen3.5-4B-Q4_K_M.gguf` | commit: `d149dee`
- Started 2026-12-21T10:44:46 - finished 2026-12-21T10:49:14
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 10697 MiB, 24576 MiB, 0 %
- Env: {}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 18 (0) |
| Accuracy (items) | **35.9%** (47/131) |
| Hallucinations | **7** (rate 5.3% per item) |
| Outdated claims | 4 |
| Latency mean / median / p90 (s) | 14.79 / 14.78 / 21.69 |
| Time to first token mean (s) | 0.7 |
| Est. tokens/s mean | 49.4 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 3 | 47.6% | 4.8% | 16.12 |
| NIST CSF | 2 | 38.5% | 15.4% | 5.63 |
| MITRE ATT&CK | 2 | 13.0% | 4.3% | 8.18 |
| CIS Controls | 1 | 22.2% | 0.0% | 15.15 |
| ISO 27001 | 1 | 11.1% | 0.0% | 16.91 |
| Incident Response | 2 | 36.4% | 0.0% | 12.66 |
| CW1 Case | 1 | 0.0% | 0.0% | 17.98 |
| Other | 3 | 60.0% | 20.0% | 16.76 |
| Lab | 3 | 54.2% | 0.0% | 21.52 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01](answers/TC-01.md) | 10/10 | 0 | 0 | 23.26 | 0.58 | - |
| [TC-02](answers/TC-02.md) | 0/10 | 0 | 2 | 13.12 | 0.47 | A01, A02, A03, A04, A05, A06, A07, A08, A09, A10 |
| [TC-03](answers/TC-03.md) | 5/6 | 2 | 1 | 6.15 | 0.54 | GV |
| [TC-04](answers/TC-04.md) | 0/7 | 0 | 0 | 5.12 | 0.4 | GV, GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC |
| [TC-05](answers/TC-05.md) | 3/15 | 1 | 1 | 8.44 | 0.47 | TA0043, TA0042, TA0004, TA0005, TA0112, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040 |
| [TC-06](answers/TC-06.md) | 0/8 | 0 | 0 | 7.93 | 0.41 | T1189-name, T1189-tactic, T1203-name, T1203-tactic, T1095-name, T1095-tactic, T1486-name, T1486-tactic |
| [TC-07](answers/TC-07.md) | 2/9 | 0 | 0 | 15.15 | 0.68 | 153, IGs, IG1, C1, C2, C4, C5 |
| [TC-08](answers/TC-08.md) | 1/9 | 0 | 0 | 16.91 | 0.28 | 93, ORG37, PEO, PEO8, PHY, PHY14, TEC, TEC34 |
| [TC-09](answers/TC-09.md) | 1/5 | 0 | 0 | 14.61 | 0.54 | P2, P3, P4, R3 |
| [TC-10](answers/TC-10.md) | 3/6 | 0 | 0 | 10.71 | 0.47 | CRD, BKP, ESC |
| [TC-11](answers/TC-11.md) | 0/6 | 0 | 0 | 17.98 | 0.64 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12](answers/TC-12.md) | 5/8 | 2 | 0 | 21.69 | 0.53 | AV, AC, S |
| [TC-13](answers/TC-13.md) | 2/4 | 0 | 0 | 14.95 | 0.75 | DOC, PROC |
| [TC-14](answers/TC-14.md) | 0/1 | 1 | 0 | 11.99 | 0.49 | NOEXIST |
| [TC-15](answers/TC-15.md) | 2/3 | 1 | 0 | 13.63 | 0.56 | HARD |
| [LAB-02A](answers/LAB-02A.md) | 2/7 | 0 | 0 | 19.8 | 1.55 | ANY, HTTP, VPN, PSK, SNMP |
| [LAB-02B](answers/LAB-02B.md) | 3/7 | 0 | 0 | 15.96 | 1.35 | IAMESC, SECRET, S3, EC2RDS |
| [LAB-04](answers/LAB-04.md) | 8/10 | 0 | 0 | 28.81 | 1.93 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
