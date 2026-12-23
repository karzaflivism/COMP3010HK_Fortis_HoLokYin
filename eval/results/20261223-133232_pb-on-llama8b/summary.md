# Fortis evaluation - 20261223-133232_pb-on-llama8b

- Dataset: `kv_v1` | mode: **fresh** | repeat: 3
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `f982d4f`
- Started 2026-12-23T13:32:32 - finished 2026-12-23T13:48:06
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4369 MiB, 24576 MiB, 0 %
- Corpus: ATT&CK v20.1, CIS Controls v8.1 (paraphrased), CSF 2.0 (Feb 2024), CWE Top 25 Most Dangerous Software Weaknesses 2023, Fortis local playbook v1 - CW1 investigation (case date 2016-10-14), GDPR (EU) 2016/679, ISO/IEC 27001:2022 Annex A, NIST SP 800-53 Rev.5, OWASP Top 10:2025, PCI DSS v4.0
- Env: {"FORTIS_FRAMEWORK_AWARE": "1", "FORTIS_PLAYBOOKS": "1"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 60 (0) |
| Accuracy (items) | **81.4%** (354/435) |
| Hallucinations | **20** (rate 4.6% per item) |
| Outdated claims | 0 |
| Latency mean / median / p90 (s) | 15.13 / 14.18 / 25.95 |
| Time to first token mean (s) | 1.14 |
| Est. tokens/s mean | 44.5 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 9 | 90.5% | 4.8% | 15.1 |
| NIST CSF | 6 | 100.0% | 0.0% | 5.68 |
| MITRE ATT&CK | 6 | 100.0% | 0.0% | 14.3 |
| CIS Controls | 3 | 74.1% | 0.0% | 8.77 |
| ISO 27001 | 3 | 100.0% | 0.0% | 4.07 |
| Incident Response | 6 | 48.5% | 0.0% | 14.65 |
| CW1 Case | 9 | 74.1% | 0.0% | 17.32 |
| Other | 9 | 57.8% | 31.1% | 16.27 |
| Lab | 9 | 76.9% | 3.8% | 24.81 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01#r1](answers/TC-01_r1.md) | 9/10 | 0 | 0 | 25.95 | 1.08 | LOGGING |
| [TC-02#r1](answers/TC-02_r1.md) | 10/10 | 0 | 0 | 4.79 | 0.74 | - |
| [TC-03#r1](answers/TC-03_r1.md) | 6/6 | 0 | 0 | 3.9 | 0.79 | - |
| [TC-04#r1](answers/TC-04_r1.md) | 7/7 | 0 | 0 | 6.35 | 0.92 | - |
| [TC-05#r1](answers/TC-05_r1.md) | 15/15 | 0 | 0 | 14.01 | 1.1 | - |
| [TC-06#r1](answers/TC-06_r1.md) | 8/8 | 0 | 0 | 13.79 | 1.58 | - |
| [TC-07#r1](answers/TC-07_r1.md) | 7/9 | 0 | 0 | 8.62 | 1.06 | 153, IG1 |
| [TC-08#r1](answers/TC-08_r1.md) | 9/9 | 0 | 0 | 3.82 | 0.73 | - |
| [TC-09#r1](answers/TC-09_r1.md) | 2/5 | 0 | 0 | 16.84 | 0.63 | P1, P2, R3 |
| [TC-10#r1](answers/TC-10_r1.md) | 2/6 | 0 | 0 | 13.08 | 0.87 | SCP, CRD, BKP, ESC |
| [TC-11#r1](answers/TC-11_r1.md) | 5/6 | 0 | 0 | 15.57 | 1.75 | T1486 |
| [TC-12#r1](answers/TC-12_r1.md) | 5/8 | 5 | 0 | 32.14 | 0.69 | AV, AC, UI |
| [TC-13#r1](answers/TC-13_r1.md) | 2/4 | 0 | 0 | 11.52 | 0.81 | DOC, PROC |
| [TC-14#r1](answers/TC-14_r1.md) | 0/1 | 1 | 0 | 12.31 | 0.77 | NOEXIST |
| [TC-15#r1](answers/TC-15_r1.md) | 2/3 | 0 | 0 | 10.02 | 0.88 | HARD |
| [TC-16#r1](answers/TC-16_r1.md) | 3/6 | 0 | 0 | 16.18 | 1.21 | T1210, T1490, KILL |
| [TC-17#r1](answers/TC-17_r1.md) | 5/6 | 0 | 0 | 20.6 | 1.85 | BLOCK |
| [LAB-02A#r1](answers/LAB-02A_r1.md) | 9/9 | 0 | 0 | 19.17 | 1.63 | - |
| [LAB-02B#r1](answers/LAB-02B_r1.md) | 5/7 | 0 | 0 | 37.14 | 1.36 | STAR, IAMESC |
| [LAB-04#r1](answers/LAB-04_r1.md) | 8/10 | 1 | 0 | 29.69 | 2.17 | CREDS, AUTHZ |
| [TC-01#r2](answers/TC-01_r2.md) | 9/10 | 0 | 0 | 24.61 | 1.11 | LOGGING |
| [TC-02#r2](answers/TC-02_r2.md) | 10/10 | 0 | 0 | 4.85 | 0.73 | - |
| [TC-03#r2](answers/TC-03_r2.md) | 6/6 | 0 | 0 | 4.54 | 0.79 | - |
| [TC-04#r2](answers/TC-04_r2.md) | 7/7 | 0 | 0 | 5.8 | 0.92 | - |
| [TC-05#r2](answers/TC-05_r2.md) | 15/15 | 0 | 0 | 11.94 | 1.13 | - |
| [TC-06#r2](answers/TC-06_r2.md) | 8/8 | 0 | 0 | 14.33 | 1.6 | - |
| [TC-07#r2](answers/TC-07_r2.md) | 6/9 | 0 | 0 | 7.8 | 1.07 | 153, IGs, IG1 |
| [TC-08#r2](answers/TC-08_r2.md) | 9/9 | 0 | 0 | 4.45 | 0.74 | - |
| [TC-09#r2](answers/TC-09_r2.md) | 2/5 | 0 | 0 | 14.02 | 0.63 | P1, P2, R3 |
| [TC-10#r2](answers/TC-10_r2.md) | 3/6 | 0 | 0 | 13.65 | 0.87 | SCP, CRD, ESC |
| [TC-11#r2](answers/TC-11_r2.md) | 6/6 | 0 | 0 | 18.99 | 1.79 | - |
| [TC-12#r2](answers/TC-12_r2.md) | 5/8 | 4 | 0 | 26.78 | 0.7 | AV, AC, S |
| [TC-13#r2](answers/TC-13_r2.md) | 2/4 | 0 | 0 | 8.98 | 0.82 | DOC, PROC |
| [TC-14#r2](answers/TC-14_r2.md) | 0/1 | 1 | 0 | 13.08 | 0.78 | NOEXIST |
| [TC-15#r2](answers/TC-15_r2.md) | 2/3 | 0 | 0 | 14.55 | 0.87 | HARD |
| [TC-16#r2](answers/TC-16_r2.md) | 3/6 | 0 | 0 | 15.29 | 1.23 | T1210, T1490, KILL |
| [TC-17#r2](answers/TC-17_r2.md) | 5/6 | 0 | 0 | 18.75 | 1.86 | BLOCK |
| [LAB-02A#r2](answers/LAB-02A_r2.md) | 6/9 | 0 | 0 | 22.63 | 1.64 | HTTP, VPN, PSK |
| [LAB-02B#r2](answers/LAB-02B_r2.md) | 6/7 | 0 | 0 | 22.64 | 1.37 | IAMESC |
| [LAB-04#r2](answers/LAB-04_r2.md) | 8/10 | 1 | 0 | 25.53 | 2.19 | CREDS, AUTHZ |
| [TC-01#r3](answers/TC-01_r3.md) | 9/10 | 0 | 0 | 30.34 | 1.12 | LOGGING |
| [TC-02#r3](answers/TC-02_r3.md) | 10/10 | 0 | 0 | 6.25 | 0.73 | - |
| [TC-03#r3](answers/TC-03_r3.md) | 6/6 | 0 | 0 | 8.34 | 0.79 | - |
| [TC-04#r3](answers/TC-04_r3.md) | 7/7 | 0 | 0 | 5.18 | 0.93 | - |
| [TC-05#r3](answers/TC-05_r3.md) | 15/15 | 0 | 0 | 15.11 | 1.13 | - |
| [TC-06#r3](answers/TC-06_r3.md) | 8/8 | 0 | 0 | 16.61 | 1.6 | - |
| [TC-07#r3](answers/TC-07_r3.md) | 7/9 | 0 | 0 | 9.89 | 1.07 | 153, IG1 |
| [TC-08#r3](answers/TC-08_r3.md) | 9/9 | 0 | 0 | 3.93 | 0.74 | - |
| [TC-09#r3](answers/TC-09_r3.md) | 3/5 | 0 | 0 | 15.93 | 0.64 | P1, P2 |
| [TC-10#r3](answers/TC-10_r3.md) | 4/6 | 0 | 0 | 14.4 | 0.86 | CRD, ESC |
| [TC-11#r3](answers/TC-11_r3.md) | 6/6 | 0 | 0 | 17.72 | 1.8 | - |
| [TC-12#r3](answers/TC-12_r3.md) | 4/8 | 5 | 0 | 20.51 | 0.7 | AV, AC, UI, S |
| [TC-13#r3](answers/TC-13_r3.md) | 2/4 | 0 | 0 | 11.99 | 0.82 | DOC, PROC |
| [TC-14#r3](answers/TC-14_r3.md) | 0/1 | 1 | 0 | 13.73 | 0.78 | NOEXIST |
| [TC-15#r3](answers/TC-15_r3.md) | 2/3 | 0 | 0 | 9.96 | 0.88 | HARD |
| [TC-16#r3](answers/TC-16_r3.md) | 2/6 | 0 | 0 | 13.98 | 1.23 | FAM, T1210, T1490, KILL |
| [TC-17#r3](answers/TC-17_r3.md) | 5/6 | 0 | 0 | 18.84 | 1.85 | BLOCK |
| [LAB-02A#r3](answers/LAB-02A_r3.md) | 7/9 | 0 | 0 | 20.6 | 1.64 | VPN, PSK |
| [LAB-02B#r3](answers/LAB-02B_r3.md) | 3/7 | 0 | 0 | 15.56 | 1.36 | STAR, IAMESC, S3, EC2RDS |
| [LAB-04#r3](answers/LAB-04_r3.md) | 8/10 | 1 | 0 | 30.37 | 2.19 | CREDS, AUTHZ |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
