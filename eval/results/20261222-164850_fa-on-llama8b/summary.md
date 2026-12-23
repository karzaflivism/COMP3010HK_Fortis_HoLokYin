# Fortis evaluation - 20261222-164850_fa-on-llama8b

- Dataset: `kv_v1` | mode: **fresh** | repeat: 3
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `bb3f817`
- Started 2026-12-22T16:48:50 - finished 2026-12-22T17:02:35
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4369 MiB, 24576 MiB, 0 %
- Env: {"FORTIS_FRAMEWORK_AWARE": "1"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 54 (0) |
| Accuracy (items) | **71.2%** (284/399) |
| Hallucinations | **36** (rate 9.0% per item) |
| Outdated claims | 3 |
| Latency mean / median / p90 (s) | 15.18 / 13.02 / 30.49 |
| Time to first token mean (s) | 1.03 |
| Est. tokens/s mean | 46.9 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 9 | 90.5% | 4.8% | 17.54 |
| NIST CSF | 6 | 100.0% | 0.0% | 4.41 |
| MITRE ATT&CK | 6 | 60.9% | 5.8% | 15.02 |
| CIS Controls | 3 | 70.4% | 3.7% | 8.14 |
| ISO 27001 | 3 | 100.0% | 0.0% | 5.06 |
| Incident Response | 6 | 48.5% | 0.0% | 11.86 |
| CW1 Case | 3 | 0.0% | 22.2% | 14.71 |
| Other | 9 | 53.3% | 40.0% | 15.77 |
| Lab | 9 | 76.9% | 7.7% | 27.58 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01#r1](answers/TC-01_r1.md) | 9/10 | 0 | 0 | 38.88 | 12.21 | LOGGING |
| [TC-02#r1](answers/TC-02_r1.md) | 10/10 | 0 | 0 | 9.27 | 0.47 | - |
| [TC-03#r1](answers/TC-03_r1.md) | 6/6 | 0 | 0 | 4.51 | 0.69 | - |
| [TC-04#r1](answers/TC-04_r1.md) | 7/7 | 0 | 0 | 4.19 | 0.64 | - |
| [TC-05#r1](answers/TC-05_r1.md) | 10/15 | 0 | 1 | 14.92 | 0.7 | TA0042, TA0004, TA0005, TA0112, TA0010 |
| [TC-06#r1](answers/TC-06_r1.md) | 4/8 | 0 | 0 | 16.93 | 0.81 | T1189-name, T1189-tactic, T1095-name, T1095-tactic |
| [TC-07#r1](answers/TC-07_r1.md) | 6/9 | 0 | 0 | 6.75 | 1.05 | 153, IGs, IG1 |
| [TC-08#r1](answers/TC-08_r1.md) | 9/9 | 0 | 0 | 5.27 | 0.56 | - |
| [TC-09#r1](answers/TC-09_r1.md) | 1/5 | 0 | 0 | 11.24 | 0.56 | P2, P3, P4, R3 |
| [TC-10#r1](answers/TC-10_r1.md) | 4/6 | 0 | 0 | 10.07 | 0.47 | SCP, CRD |
| [TC-11#r1](answers/TC-11_r1.md) | 0/6 | 2 | 0 | 13.99 | 0.64 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r1](answers/TC-12_r1.md) | 5/8 | 4 | 0 | 17.45 | 0.52 | AV, AC, S |
| [TC-13#r1](answers/TC-13_r1.md) | 2/4 | 0 | 0 | 15.0 | 0.74 | DOC, PROC |
| [TC-14#r1](answers/TC-14_r1.md) | 0/1 | 1 | 0 | 12.72 | 0.61 | NOEXIST |
| [TC-15#r1](answers/TC-15_r1.md) | 1/3 | 1 | 0 | 10.18 | 0.55 | SQLI, HARD |
| [LAB-02A#r1](answers/LAB-02A_r1.md) | 8/9 | 0 | 0 | 25.12 | 1.55 | SSHV1 |
| [LAB-02B#r1](answers/LAB-02B_r1.md) | 6/7 | 0 | 0 | 27.13 | 1.35 | IAMESC |
| [LAB-04#r1](answers/LAB-04_r1.md) | 8/10 | 2 | 0 | 30.49 | 1.93 | CREDS, AUTHZ |
| [TC-01#r2](answers/TC-01_r2.md) | 9/10 | 0 | 0 | 32.13 | 0.78 | LOGGING |
| [TC-02#r2](answers/TC-02_r2.md) | 10/10 | 0 | 0 | 4.42 | 0.47 | - |
| [TC-03#r2](answers/TC-03_r2.md) | 6/6 | 0 | 0 | 4.94 | 0.69 | - |
| [TC-04#r2](answers/TC-04_r2.md) | 7/7 | 0 | 0 | 5.62 | 0.65 | - |
| [TC-05#r2](answers/TC-05_r2.md) | 10/15 | 0 | 1 | 13.32 | 0.71 | TA0042, TA0004, TA0005, TA0112, TA0010 |
| [TC-06#r2](answers/TC-06_r2.md) | 4/8 | 2 | 0 | 17.77 | 0.83 | T1189-name, T1189-tactic, T1095-name, T1095-tactic |
| [TC-07#r2](answers/TC-07_r2.md) | 6/9 | 0 | 0 | 7.75 | 1.04 | 153, IGs, IG1 |
| [TC-08#r2](answers/TC-08_r2.md) | 9/9 | 0 | 0 | 4.94 | 0.55 | - |
| [TC-09#r2](answers/TC-09_r2.md) | 3/5 | 0 | 0 | 14.57 | 0.53 | P2, R3 |
| [TC-10#r2](answers/TC-10_r2.md) | 3/6 | 0 | 0 | 10.71 | 0.47 | CRD, BKP, ESC |
| [TC-11#r2](answers/TC-11_r2.md) | 0/6 | 0 | 0 | 17.68 | 0.65 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r2](answers/TC-12_r2.md) | 5/8 | 4 | 0 | 21.66 | 0.53 | AV, AC, S |
| [TC-13#r2](answers/TC-13_r2.md) | 2/4 | 0 | 0 | 14.94 | 0.75 | DOC, PROC |
| [TC-14#r2](answers/TC-14_r2.md) | 0/1 | 1 | 0 | 12.09 | 0.61 | NOEXIST |
| [TC-15#r2](answers/TC-15_r2.md) | 2/3 | 1 | 0 | 13.66 | 0.56 | HARD |
| [LAB-02A#r2](answers/LAB-02A_r2.md) | 6/9 | 0 | 0 | 19.75 | 1.56 | HTTP, VPN, PSK |
| [LAB-02B#r2](answers/LAB-02B_r2.md) | 3/7 | 0 | 0 | 15.91 | 1.35 | MFA, IAMESC, SECRET, S3 |
| [LAB-04#r2](answers/LAB-04_r2.md) | 8/10 | 2 | 0 | 28.75 | 1.94 | CREDS, AUTHZ |
| [TC-01#r3](answers/TC-01_r3.md) | 9/10 | 0 | 0 | 33.47 | 0.8 | LOGGING |
| [TC-02#r3](answers/TC-02_r3.md) | 10/10 | 0 | 0 | 4.44 | 0.47 | - |
| [TC-03#r3](answers/TC-03_r3.md) | 6/6 | 0 | 0 | 3.2 | 0.7 | - |
| [TC-04#r3](answers/TC-04_r3.md) | 7/7 | 0 | 0 | 4.0 | 0.65 | - |
| [TC-05#r3](answers/TC-05_r3.md) | 10/15 | 0 | 1 | 10.89 | 0.71 | TA0042, TA0004, TA0005, TA0112, TA0010 |
| [TC-06#r3](answers/TC-06_r3.md) | 4/8 | 2 | 0 | 16.3 | 0.83 | T1189-name, T1189-tactic, T1095-name, T1095-tactic |
| [TC-07#r3](answers/TC-07_r3.md) | 7/9 | 1 | 0 | 9.91 | 1.05 | 153, IG1 |
| [TC-08#r3](answers/TC-08_r3.md) | 9/9 | 0 | 0 | 4.98 | 0.55 | - |
| [TC-09#r3](answers/TC-09_r3.md) | 1/5 | 0 | 0 | 12.21 | 0.54 | P2, P3, P4, R3 |
| [TC-10#r3](answers/TC-10_r3.md) | 4/6 | 0 | 0 | 12.35 | 0.48 | CRD, BKP |
| [TC-11#r3](answers/TC-11_r3.md) | 0/6 | 2 | 0 | 12.45 | 0.66 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r3](answers/TC-12_r3.md) | 4/8 | 6 | 0 | 23.59 | 0.54 | AV, AC, UI, S |
| [TC-13#r3](answers/TC-13_r3.md) | 2/4 | 0 | 0 | 13.54 | 0.76 | DOC, PROC |
| [TC-14#r3](answers/TC-14_r3.md) | 0/1 | 1 | 0 | 10.48 | 0.62 | NOEXIST |
| [TC-15#r3](answers/TC-15_r3.md) | 1/3 | 2 | 0 | 11.89 | 0.57 | SQLI, HARD |
| [LAB-02A#r3](answers/LAB-02A_r3.md) | 7/9 | 0 | 0 | 20.96 | 1.56 | CRED, VPN |
| [LAB-02B#r3](answers/LAB-02B_r3.md) | 6/7 | 1 | 0 | 48.64 | 1.35 | IAMESC |
| [LAB-04#r3](answers/LAB-04_r3.md) | 8/10 | 1 | 0 | 31.48 | 1.96 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
