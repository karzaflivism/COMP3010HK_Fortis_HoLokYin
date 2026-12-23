# Fortis evaluation - 20261223-113247_fa-on-llama8b-warmup

- Dataset: `kv_v1` | mode: **fresh** | repeat: 3
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `be51e20`
- Started 2026-12-23T11:32:47 - finished 2026-12-23T11:45:49
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 9903 MiB, 24576 MiB, 0 %
- Corpus: -
- Env: {"FORTIS_FRAMEWORK_AWARE": "1"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 54 (0) |
| Accuracy (items) | **70.9%** (283/399) |
| Hallucinations | **18** (rate 4.5% per item) |
| Outdated claims | 3 |
| Latency mean / median / p90 (s) | 14.24 / 13.09 / 26.13 |
| Time to first token mean (s) | 0.82 |
| Est. tokens/s mean | 46.6 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 9 | 90.5% | 4.8% | 15.77 |
| NIST CSF | 6 | 100.0% | 0.0% | 6.09 |
| MITRE ATT&CK | 6 | 60.9% | 1.4% | 14.12 |
| CIS Controls | 3 | 66.7% | 0.0% | 8.8 |
| ISO 27001 | 3 | 100.0% | 0.0% | 4.56 |
| Incident Response | 6 | 48.5% | 0.0% | 14.38 |
| CW1 Case | 3 | 0.0% | 16.7% | 13.94 |
| Other | 9 | 64.4% | 15.6% | 13.75 |
| Lab | 9 | 70.5% | 5.1% | 23.75 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01#r1](answers/TC-01_r1.md) | 9/10 | 0 | 0 | 32.19 | 0.76 | LOGGING |
| [TC-02#r1](answers/TC-02_r1.md) | 10/10 | 0 | 0 | 12.95 | 0.47 | - |
| [TC-03#r1](answers/TC-03_r1.md) | 6/6 | 0 | 0 | 7.37 | 0.7 | - |
| [TC-04#r1](answers/TC-04_r1.md) | 7/7 | 0 | 0 | 5.63 | 0.62 | - |
| [TC-05#r1](answers/TC-05_r1.md) | 10/15 | 0 | 1 | 13.31 | 0.71 | TA0042, TA0004, TA0005, TA0112, TA0010 |
| [TC-06#r1](answers/TC-06_r1.md) | 4/8 | 0 | 0 | 14.3 | 0.83 | T1189-name, T1189-tactic, T1095-name, T1095-tactic |
| [TC-07#r1](answers/TC-07_r1.md) | 6/9 | 0 | 0 | 6.88 | 1.04 | 153, IGs, IG1 |
| [TC-08#r1](answers/TC-08_r1.md) | 9/9 | 0 | 0 | 4.93 | 0.55 | - |
| [TC-09#r1](answers/TC-09_r1.md) | 3/5 | 0 | 0 | 19.71 | 0.54 | P2, R3 |
| [TC-10#r1](answers/TC-10_r1.md) | 2/6 | 0 | 0 | 11.01 | 0.48 | SCP, CRD, BKP, ESC |
| [TC-11#r1](answers/TC-11_r1.md) | 0/6 | 2 | 0 | 14.09 | 0.64 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r1](answers/TC-12_r1.md) | 4/8 | 4 | 0 | 22.19 | 0.52 | AV, AC, UI, S |
| [TC-13#r1](answers/TC-13_r1.md) | 2/4 | 0 | 0 | 10.76 | 0.75 | DOC, PROC |
| [TC-14#r1](answers/TC-14_r1.md) | 0/1 | 1 | 0 | 12.09 | 0.61 | NOEXIST |
| [TC-15#r1](answers/TC-15_r1.md) | 1/3 | 1 | 0 | 9.28 | 0.56 | SQLI, HARD |
| [LAB-02A#r1](answers/LAB-02A_r1.md) | 6/9 | 0 | 0 | 17.71 | 1.58 | HTTP, VPN, PSK |
| [LAB-02B#r1](answers/LAB-02B_r1.md) | 5/7 | 0 | 0 | 24.02 | 1.37 | STAR, IAMESC |
| [LAB-04#r1](answers/LAB-04_r1.md) | 8/10 | 1 | 0 | 31.32 | 1.95 | CREDS, AUTHZ |
| [TC-01#r2](answers/TC-01_r2.md) | 9/10 | 0 | 0 | 24.17 | 0.78 | LOGGING |
| [TC-02#r2](answers/TC-02_r2.md) | 10/10 | 0 | 0 | 4.44 | 0.48 | - |
| [TC-03#r2](answers/TC-03_r2.md) | 6/6 | 0 | 0 | 7.64 | 0.7 | - |
| [TC-04#r2](answers/TC-04_r2.md) | 7/7 | 0 | 0 | 4.99 | 0.62 | - |
| [TC-05#r2](answers/TC-05_r2.md) | 10/15 | 0 | 1 | 16.0 | 0.71 | TA0042, TA0004, TA0005, TA0112, TA0010 |
| [TC-06#r2](answers/TC-06_r2.md) | 4/8 | 1 | 0 | 19.07 | 0.85 | T1189-name, T1189-tactic, T1095-name, T1095-tactic |
| [TC-07#r2](answers/TC-07_r2.md) | 6/9 | 0 | 0 | 8.89 | 1.06 | 153, IGs, IG1 |
| [TC-08#r2](answers/TC-08_r2.md) | 9/9 | 0 | 0 | 3.62 | 0.56 | - |
| [TC-09#r2](answers/TC-09_r2.md) | 1/5 | 0 | 0 | 16.53 | 0.55 | P2, P3, P4, R3 |
| [TC-10#r2](answers/TC-10_r2.md) | 3/6 | 0 | 0 | 12.88 | 0.48 | SCP, CRD, BKP |
| [TC-11#r2](answers/TC-11_r2.md) | 0/6 | 0 | 0 | 15.18 | 0.65 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r2](answers/TC-12_r2.md) | 7/8 | 0 | 0 | 16.46 | 0.55 | AV |
| [TC-13#r2](answers/TC-13_r2.md) | 2/4 | 0 | 0 | 14.01 | 0.76 | DOC, PROC |
| [TC-14#r2](answers/TC-14_r2.md) | 0/1 | 1 | 0 | 9.71 | 0.63 | NOEXIST |
| [TC-15#r2](answers/TC-15_r2.md) | 1/3 | 1 | 0 | 11.06 | 0.56 | SQLI, HARD |
| [LAB-02A#r2](answers/LAB-02A_r2.md) | 6/9 | 0 | 0 | 19.09 | 1.56 | PSK, SNMP, SSHV1 |
| [LAB-02B#r2](answers/LAB-02B_r2.md) | 2/7 | 0 | 0 | 14.4 | 1.35 | STAR, TRAIL, IAMESC, S3, EC2RDS |
| [LAB-04#r2](answers/LAB-04_r2.md) | 7/10 | 1 | 0 | 26.13 | 1.94 | CREDS, AUTHZ, DEBUG |
| [TC-01#r3](answers/TC-01_r3.md) | 9/10 | 0 | 0 | 28.24 | 0.78 | LOGGING |
| [TC-02#r3](answers/TC-02_r3.md) | 10/10 | 0 | 0 | 4.43 | 0.47 | - |
| [TC-03#r3](answers/TC-03_r3.md) | 6/6 | 0 | 0 | 5.19 | 0.69 | - |
| [TC-04#r3](answers/TC-04_r3.md) | 7/7 | 0 | 0 | 5.7 | 0.62 | - |
| [TC-05#r3](answers/TC-05_r3.md) | 10/15 | 0 | 1 | 8.8 | 0.71 | TA0042, TA0004, TA0005, TA0112, TA0010 |
| [TC-06#r3](answers/TC-06_r3.md) | 4/8 | 0 | 0 | 13.22 | 0.84 | T1189-name, T1189-tactic, T1095-name, T1095-tactic |
| [TC-07#r3](answers/TC-07_r3.md) | 6/9 | 0 | 0 | 10.62 | 1.04 | 153, IGs, IG1 |
| [TC-08#r3](answers/TC-08_r3.md) | 9/9 | 0 | 0 | 5.12 | 0.56 | - |
| [TC-09#r3](answers/TC-09_r3.md) | 3/5 | 0 | 0 | 12.78 | 0.54 | P2, R3 |
| [TC-10#r3](answers/TC-10_r3.md) | 4/6 | 0 | 0 | 13.4 | 0.48 | CRD, BKP |
| [TC-11#r3](answers/TC-11_r3.md) | 0/6 | 1 | 0 | 12.56 | 0.64 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-12#r3](answers/TC-12_r3.md) | 8/8 | 0 | 0 | 16.76 | 0.55 | - |
| [TC-13#r3](answers/TC-13_r3.md) | 2/4 | 0 | 0 | 11.72 | 0.76 | DOC, PROC |
| [TC-14#r3](answers/TC-14_r3.md) | 0/1 | 1 | 0 | 13.75 | 0.63 | NOEXIST |
| [TC-15#r3](answers/TC-15_r3.md) | 2/3 | 1 | 0 | 11.51 | 0.56 | HARD |
| [LAB-02A#r3](answers/LAB-02A_r3.md) | 9/9 | 0 | 0 | 28.13 | 1.57 | - |
| [LAB-02B#r3](answers/LAB-02B_r3.md) | 4/7 | 0 | 0 | 19.19 | 1.37 | STAR, TRAIL, IAMESC |
| [LAB-04#r3](answers/LAB-04_r3.md) | 8/10 | 2 | 0 | 33.8 | 1.95 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
