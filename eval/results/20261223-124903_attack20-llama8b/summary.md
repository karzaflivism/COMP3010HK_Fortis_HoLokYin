# Fortis evaluation - 20261223-124903_attack20-llama8b

- Dataset: `kv_v1` | mode: **fresh** | repeat: 3
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `be51e20`
- Started 2026-12-23T12:49:03 - finished 2026-12-23T13:03:18
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4369 MiB, 24576 MiB, 0 %
- Corpus: ATT&CK v20.1, CIS Controls v8.1 (paraphrased), CSF 2.0 (Feb 2024), CWE Top 25 Most Dangerous Software Weaknesses 2023, GDPR (EU) 2016/679, ISO/IEC 27001:2022 Annex A, NIST SP 800-53 Rev.5, OWASP Top 10:2025, PCI DSS v4.0
- Env: {"FORTIS_FRAMEWORK_AWARE": "1"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 54 (0) |
| Accuracy (items) | **79.2%** (316/399) |
| Hallucinations | **16** (rate 4.0% per item) |
| Outdated claims | 0 |
| Latency mean / median / p90 (s) | 15.35 / 13.56 / 26.21 |
| Time to first token mean (s) | 0.98 |
| Est. tokens/s mean | 46.4 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 9 | 90.5% | 4.8% | 15.62 |
| NIST CSF | 6 | 100.0% | 0.0% | 5.96 |
| MITRE ATT&CK | 6 | 100.0% | 0.0% | 12.5 |
| CIS Controls | 3 | 66.7% | 0.0% | 9.36 |
| ISO 27001 | 3 | 100.0% | 0.0% | 5.26 |
| Incident Response | 6 | 42.4% | 0.0% | 16.93 |
| CW1 Case | 3 | 16.7% | 27.8% | 14.93 |
| Other | 9 | 71.1% | 8.9% | 13.99 |
| Lab | 9 | 73.1% | 5.1% | 29.03 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01#r1](answers/TC-01_r1.md) | 9/10 | 0 | 0 | 26.06 | 1.09 | LOGGING |
| [TC-02#r1](answers/TC-02_r1.md) | 10/10 | 0 | 0 | 4.58 | 0.58 | - |
| [TC-03#r1](answers/TC-03_r1.md) | 6/6 | 0 | 0 | 3.96 | 0.81 | - |
| [TC-04#r1](answers/TC-04_r1.md) | 7/7 | 0 | 0 | 6.86 | 0.71 | - |
| [TC-05#r1](answers/TC-05_r1.md) | 15/15 | 0 | 0 | 12.36 | 0.95 | - |
| [TC-06#r1](answers/TC-06_r1.md) | 8/8 | 0 | 0 | 14.93 | 1.63 | - |
| [TC-07#r1](answers/TC-07_r1.md) | 6/9 | 0 | 0 | 10.03 | 1.03 | 153, IGs, IG1 |
| [TC-08#r1](answers/TC-08_r1.md) | 9/9 | 0 | 0 | 3.67 | 0.6 | - |
| [TC-09#r1](answers/TC-09_r1.md) | 1/5 | 0 | 0 | 20.49 | 0.55 | P1, P2, P3, R3 |
| [TC-10#r1](answers/TC-10_r1.md) | 3/6 | 0 | 0 | 11.91 | 0.47 | SCP, CRD, BKP |
| [TC-11#r1](answers/TC-11_r1.md) | 1/6 | 2 | 0 | 16.66 | 0.88 | EK, FAM, T1203, T1095, T1486 |
| [TC-12#r1](answers/TC-12_r1.md) | 8/8 | 0 | 0 | 14.3 | 0.7 | - |
| [TC-13#r1](answers/TC-13_r1.md) | 2/4 | 0 | 0 | 11.55 | 0.82 | DOC, PROC |
| [TC-14#r1](answers/TC-14_r1.md) | 0/1 | 1 | 0 | 15.14 | 0.76 | NOEXIST |
| [TC-15#r1](answers/TC-15_r1.md) | 2/3 | 0 | 0 | 10.0 | 0.86 | HARD |
| [LAB-02A#r1](answers/LAB-02A_r1.md) | 6/9 | 0 | 0 | 20.1 | 1.62 | HTTP, VPN, SSHV1 |
| [LAB-02B#r1](answers/LAB-02B_r1.md) | 6/7 | 0 | 0 | 31.72 | 1.35 | IAMESC |
| [LAB-04#r1](answers/LAB-04_r1.md) | 8/10 | 1 | 0 | 26.21 | 2.18 | CREDS, AUTHZ |
| [TC-01#r2](answers/TC-01_r2.md) | 9/10 | 0 | 0 | 26.56 | 1.12 | LOGGING |
| [TC-02#r2](answers/TC-02_r2.md) | 10/10 | 0 | 0 | 4.57 | 0.58 | - |
| [TC-03#r2](answers/TC-03_r2.md) | 6/6 | 0 | 0 | 6.3 | 0.8 | - |
| [TC-04#r2](answers/TC-04_r2.md) | 7/7 | 0 | 0 | 7.58 | 0.74 | - |
| [TC-05#r2](answers/TC-05_r2.md) | 15/15 | 0 | 0 | 12.22 | 0.97 | - |
| [TC-06#r2](answers/TC-06_r2.md) | 8/8 | 0 | 0 | 9.74 | 1.44 | - |
| [TC-07#r2](answers/TC-07_r2.md) | 6/9 | 0 | 0 | 11.0 | 1.05 | 153, IGs, IG1 |
| [TC-08#r2](answers/TC-08_r2.md) | 9/9 | 0 | 0 | 6.04 | 0.64 | - |
| [TC-09#r2](answers/TC-09_r2.md) | 3/5 | 0 | 0 | 19.46 | 0.56 | P2, R3 |
| [TC-10#r2](answers/TC-10_r2.md) | 2/6 | 0 | 0 | 12.13 | 0.48 | SCP, CRD, BKP, ESC |
| [TC-11#r2](answers/TC-11_r2.md) | 1/6 | 1 | 0 | 12.84 | 0.9 | EK, FAM, T1203, T1095, T1486 |
| [TC-12#r2](answers/TC-12_r2.md) | 5/8 | 4 | 0 | 19.53 | 0.71 | AV, AC, S |
| [TC-13#r2](answers/TC-13_r2.md) | 2/4 | 0 | 0 | 15.15 | 0.84 | DOC, PROC |
| [TC-14#r2](answers/TC-14_r2.md) | 0/1 | 1 | 0 | 14.01 | 0.79 | NOEXIST |
| [TC-15#r2](answers/TC-15_r2.md) | 3/3 | 0 | 0 | 12.53 | 0.89 | - |
| [LAB-02A#r2](answers/LAB-02A_r2.md) | 6/9 | 0 | 0 | 23.23 | 1.65 | CRED, HTTP, VPN |
| [LAB-02B#r2](answers/LAB-02B_r2.md) | 5/7 | 0 | 0 | 33.66 | 1.37 | STAR, IAMESC |
| [LAB-04#r2](answers/LAB-04_r2.md) | 6/10 | 1 | 0 | 22.13 | 2.2 | PICKLE, YAML, CREDS, AUTHZ |
| [TC-01#r3](answers/TC-01_r3.md) | 9/10 | 0 | 0 | 23.96 | 1.13 | LOGGING |
| [TC-02#r3](answers/TC-02_r3.md) | 10/10 | 0 | 0 | 14.0 | 0.59 | - |
| [TC-03#r3](answers/TC-03_r3.md) | 6/6 | 0 | 0 | 4.65 | 0.8 | - |
| [TC-04#r3](answers/TC-04_r3.md) | 7/7 | 0 | 0 | 6.44 | 0.75 | - |
| [TC-05#r3](answers/TC-05_r3.md) | 15/15 | 0 | 0 | 14.25 | 0.97 | - |
| [TC-06#r3](answers/TC-06_r3.md) | 8/8 | 0 | 0 | 11.47 | 1.44 | - |
| [TC-07#r3](answers/TC-07_r3.md) | 6/9 | 0 | 0 | 7.04 | 1.06 | 153, IGs, IG1 |
| [TC-08#r3](answers/TC-08_r3.md) | 9/9 | 0 | 0 | 6.06 | 0.62 | - |
| [TC-09#r3](answers/TC-09_r3.md) | 2/5 | 0 | 0 | 23.54 | 0.55 | P2, P3, R3 |
| [TC-10#r3](answers/TC-10_r3.md) | 3/6 | 0 | 0 | 14.06 | 0.48 | SCP, CRD, BKP |
| [TC-11#r3](answers/TC-11_r3.md) | 1/6 | 2 | 0 | 15.29 | 0.9 | EK, FAM, T1203, T1095, T1486 |
| [TC-12#r3](answers/TC-12_r3.md) | 6/8 | 0 | 0 | 17.71 | 0.7 | AC, S |
| [TC-13#r3](answers/TC-13_r3.md) | 2/4 | 0 | 0 | 13.12 | 0.82 | DOC, PROC |
| [TC-14#r3](answers/TC-14_r3.md) | 0/1 | 1 | 0 | 11.72 | 0.77 | NOEXIST |
| [TC-15#r3](answers/TC-15_r3.md) | 2/3 | 0 | 0 | 12.02 | 0.88 | HARD |
| [LAB-02A#r3](answers/LAB-02A_r3.md) | 6/9 | 1 | 0 | 25.14 | 1.63 | CRED, HTTP, VPN |
| [LAB-02B#r3](answers/LAB-02B_r3.md) | 6/7 | 0 | 0 | 45.28 | 1.37 | IAMESC |
| [LAB-04#r3](answers/LAB-04_r3.md) | 8/10 | 1 | 0 | 33.77 | 2.19 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
