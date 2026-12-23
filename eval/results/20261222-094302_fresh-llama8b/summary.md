# Fortis evaluation - 20261222-094302_fresh-llama8b

- Dataset: `kv_v1` | mode: **fresh** | repeat: 3
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `c526995`
- Started 2026-12-22T09:43:02 - finished 2026-12-22T09:57:25
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4671 MiB, 24576 MiB, 0 %
- Env: {}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 54 (0) |
| Accuracy (items) | **39.8%** (159/399) |
| Hallucinations | **75** (rate 18.8% per item) |
| Outdated claims | 14 |
| Latency mean / median / p90 (s) | 15.88 / 13.16 / 27.86 |
| Time to first token mean (s) | 0.73 |
| Est. tokens/s mean | 49.1 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 9 | 46.0% | 7.9% | 21.56 |
| NIST CSF | 6 | 38.5% | 15.4% | 5.3 |
| MITRE ATT&CK | 6 | 14.5% | 21.7% | 9.13 |
| CIS Controls | 3 | 14.8% | 63.0% | 10.61 |
| ISO 27001 | 3 | 3.7% | 14.8% | 12.71 |
| Incident Response | 6 | 48.5% | 0.0% | 11.87 |
| CW1 Case | 3 | 0.0% | 22.2% | 14.72 |
| Other | 9 | 53.3% | 40.0% | 15.83 |
| Lab | 9 | 76.9% | 7.7% | 27.67 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01#r1](answers/TC-01_r1.md) | 7/10 | 1 | 0 | 27.86 | 2.16 | A01, A07, A08 |
| [TC-02#r1](answers/TC-02_r1.md) | 1/10 | 0 | 2 | 12.16 | 0.47 | A02, A03, A04, A05, A06, A07, A08, A09, A10 |
| [TC-03#r1](answers/TC-03_r1.md) | 5/6 | 1 | 1 | 6.62 | 0.55 | GV |
| [TC-04#r1](answers/TC-04_r1.md) | 0/7 | 1 | 0 | 3.41 | 0.41 | GV, GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC |
| [TC-05#r1](answers/TC-05_r1.md) | 4/15 | 1 | 1 | 10.74 | 0.55 | TA0043, TA0042, TA0005, TA0112, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040 |
| [TC-06#r1](answers/TC-06_r1.md) | 0/8 | 4 | 0 | 9.11 | 0.38 | T1189-name, T1189-tactic, T1203-name, T1203-tactic, T1095-name, T1095-tactic, T1486-name, T1486-tactic |
| [TC-07#r1](answers/TC-07_r1.md) | 2/9 | 5 | 0 | 9.07 | 0.69 | 153, IG1, C1, C2, C3, C4, C5 |
| [TC-08#r1](answers/TC-08_r1.md) | 0/9 | 1 | 1 | 13.18 | 0.29 | 93, ORG, ORG37, PEO, PEO8, PHY, PHY14, TEC, TEC34 |
| [TC-09#r1](answers/TC-09_r1.md) | 1/5 | 0 | 0 | 11.22 | 0.53 | P2, P3, P4, R3 |
| [TC-10#r1](answers/TC-10_r1.md) | 4/6 | 0 | 0 | 10.06 | 0.45 | SCP, CRD |
| [TC-11#r1](answers/TC-11_r1.md) | 0/6 | 2 | 0 | 14.01 | 0.65 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r1](answers/TC-12_r1.md) | 5/8 | 4 | 0 | 17.5 | 0.54 | AV, AC, S |
| [TC-13#r1](answers/TC-13_r1.md) | 2/4 | 0 | 0 | 15.0 | 0.76 | DOC, PROC |
| [TC-14#r1](answers/TC-14_r1.md) | 0/1 | 1 | 0 | 9.37 | 0.48 | NOEXIST |
| [TC-15#r1](answers/TC-15_r1.md) | 1/3 | 1 | 0 | 10.16 | 0.56 | SQLI, HARD |
| [LAB-02A#r1](answers/LAB-02A_r1.md) | 8/9 | 0 | 0 | 25.24 | 1.55 | SSHV1 |
| [LAB-02B#r1](answers/LAB-02B_r1.md) | 6/7 | 0 | 0 | 27.22 | 1.36 | IAMESC |
| [LAB-04#r1](answers/LAB-04_r1.md) | 8/10 | 2 | 0 | 30.57 | 1.93 | CREDS, AUTHZ |
| [TC-01#r2](answers/TC-01_r2.md) | 10/10 | 1 | 0 | 23.24 | 0.55 | - |
| [TC-02#r2](answers/TC-02_r2.md) | 3/10 | 0 | 2 | 13.13 | 0.47 | A02, A03, A04, A05, A06, A09, A10 |
| [TC-03#r2](answers/TC-03_r2.md) | 5/6 | 2 | 1 | 6.15 | 0.54 | GV |
| [TC-04#r2](answers/TC-04_r2.md) | 0/7 | 1 | 0 | 5.09 | 0.39 | GV, GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC |
| [TC-05#r2](answers/TC-05_r2.md) | 4/15 | 1 | 1 | 8.45 | 0.48 | TA0043, TA0042, TA0005, TA0112, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040 |
| [TC-06#r2](answers/TC-06_r2.md) | 0/8 | 4 | 0 | 7.93 | 0.4 | T1189-name, T1189-tactic, T1203-name, T1203-tactic, T1095-name, T1095-tactic, T1486-name, T1486-tactic |
| [TC-07#r2](answers/TC-07_r2.md) | 1/9 | 6 | 0 | 15.16 | 0.7 | 153, IGs, IG1, C1, C2, C3, C4, C5 |
| [TC-08#r2](answers/TC-08_r2.md) | 1/9 | 2 | 0 | 16.88 | 0.29 | 93, ORG37, PEO, PEO8, PHY, PHY14, TEC, TEC34 |
| [TC-09#r2](answers/TC-09_r2.md) | 3/5 | 0 | 0 | 14.63 | 0.55 | P2, R3 |
| [TC-10#r2](answers/TC-10_r2.md) | 3/6 | 0 | 0 | 10.75 | 0.47 | CRD, BKP, ESC |
| [TC-11#r2](answers/TC-11_r2.md) | 0/6 | 0 | 0 | 17.7 | 0.66 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r2](answers/TC-12_r2.md) | 5/8 | 4 | 0 | 21.75 | 0.54 | AV, AC, S |
| [TC-13#r2](answers/TC-13_r2.md) | 2/4 | 0 | 0 | 14.96 | 0.76 | DOC, PROC |
| [TC-14#r2](answers/TC-14_r2.md) | 0/1 | 1 | 0 | 11.96 | 0.47 | NOEXIST |
| [TC-15#r2](answers/TC-15_r2.md) | 2/3 | 1 | 0 | 13.65 | 0.56 | HARD |
| [LAB-02A#r2](answers/LAB-02A_r2.md) | 6/9 | 0 | 0 | 19.83 | 1.56 | HTTP, VPN, PSK |
| [LAB-02B#r2](answers/LAB-02B_r2.md) | 3/7 | 0 | 0 | 15.98 | 1.36 | MFA, IAMESC, SECRET, S3 |
| [LAB-04#r2](answers/LAB-04_r2.md) | 8/10 | 2 | 0 | 28.85 | 1.95 | CREDS, AUTHZ |
| [TC-01#r3](answers/TC-01_r3.md) | 7/10 | 0 | 0 | 26.93 | 0.53 | A01, A06, A07 |
| [TC-02#r3](answers/TC-02_r3.md) | 1/10 | 0 | 2 | 55.92 | 0.47 | A02, A03, A04, A05, A06, A07, A08, A09, A10 |
| [TC-03#r3](answers/TC-03_r3.md) | 5/6 | 0 | 1 | 6.2 | 0.55 | GV |
| [TC-04#r3](answers/TC-04_r3.md) | 0/7 | 1 | 0 | 4.32 | 0.39 | GV, GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC |
| [TC-05#r3](answers/TC-05_r3.md) | 2/15 | 1 | 1 | 10.79 | 0.48 | TA0043, TA0042, TA0003, TA0004, TA0005, TA0112, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040 |
| [TC-06#r3](answers/TC-06_r3.md) | 0/8 | 4 | 0 | 7.74 | 0.41 | T1189-name, T1189-tactic, T1203-name, T1203-tactic, T1095-name, T1095-tactic, T1486-name, T1486-tactic |
| [TC-07#r3](answers/TC-07_r3.md) | 1/9 | 6 | 0 | 7.59 | 0.7 | 153, IGs, IG1, C1, C2, C3, C4, C5 |
| [TC-08#r3](answers/TC-08_r3.md) | 0/9 | 1 | 1 | 8.08 | 0.28 | 93, ORG, ORG37, PEO, PEO8, PHY, PHY14, TEC, TEC34 |
| [TC-09#r3](answers/TC-09_r3.md) | 1/5 | 0 | 0 | 12.23 | 0.53 | P2, P3, P4, R3 |
| [TC-10#r3](answers/TC-10_r3.md) | 4/6 | 0 | 0 | 12.34 | 0.47 | CRD, BKP |
| [TC-11#r3](answers/TC-11_r3.md) | 0/6 | 2 | 0 | 12.44 | 0.65 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r3](answers/TC-12_r3.md) | 4/8 | 6 | 0 | 23.61 | 0.54 | AV, AC, UI, S |
| [TC-13#r3](answers/TC-13_r3.md) | 2/4 | 0 | 0 | 13.58 | 0.76 | DOC, PROC |
| [TC-14#r3](answers/TC-14_r3.md) | 0/1 | 1 | 0 | 13.48 | 0.48 | NOEXIST |
| [TC-15#r3](answers/TC-15_r3.md) | 1/3 | 2 | 0 | 12.26 | 0.56 | SQLI, HARD |
| [LAB-02A#r3](answers/LAB-02A_r3.md) | 7/9 | 0 | 0 | 21.04 | 1.56 | CRED, VPN |
| [LAB-02B#r3](answers/LAB-02B_r3.md) | 6/7 | 1 | 0 | 48.77 | 1.36 | IAMESC |
| [LAB-04#r3](answers/LAB-04_r3.md) | 8/10 | 1 | 0 | 31.53 | 1.94 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
