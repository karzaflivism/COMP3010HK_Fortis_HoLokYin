# Fortis evaluation - 20261222-092822_shared-qwen4b

- Dataset: `kv_v1` | mode: **shared** | repeat: 1
- Model: `Qwen3.5-4B-Q4_K_M.gguf` | commit: `c526995`
- Started 2026-12-22T09:28:22 - finished 2026-12-22T09:36:41
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 10697 MiB, 24576 MiB, 0 %
- Env: {}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 15 (0) |
| Accuracy (items) | **27.1%** (29/107) |
| Hallucinations | **22** (rate 20.6% per item) |
| Outdated claims | 4 |
| Latency mean / median / p90 (s) | 33.25 / 29.24 / 47.8 |
| Time to first token mean (s) | 7.08 |
| Est. tokens/s mean | 34.2 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 3 | 52.4% | 9.5% | 28.22 |
| NIST CSF | 2 | 38.5% | 15.4% | 17.09 |
| MITRE ATT&CK | 2 | 8.7% | 26.1% | 49.13 |
| CIS Controls | 1 | 11.1% | 55.6% | 24.81 |
| ISO 27001 | 1 | 0.0% | 11.1% | 28.44 |
| Incident Response | 2 | 9.1% | 0.0% | 39.84 |
| CW1 Case | 1 | 16.7% | 16.7% | 36.24 |
| Other | 3 | 53.3% | 33.3% | 37.51 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01](answers/TC-01.md) | 8/10 | 1 | 0 | 24.8 | 0.53 | A01, A09 |
| [TC-02](answers/TC-02.md) | 3/10 | 0 | 2 | 27.78 | 1.82 | A02, A03, A04, A05, A06, A09, A10 |
| [TC-03](answers/TC-03.md) | 5/6 | 2 | 0 | 19.03 | 3.37 | GV |
| [TC-04](answers/TC-04.md) | 0/7 | 0 | 0 | 15.15 | 1.51 | GV, GV.OC, GV.RM, GV.RR, GV.PO, GV.OV, GV.SC |
| [TC-05](answers/TC-05.md) | 0/15 | 2 | 1 | 79.27 | 5.0 | TA0043, TA0042, TA0001, TA0002, TA0003, TA0004, TA0005, TA0112, TA0006, TA0007, TA0008, TA0009, TA0011, TA0010, TA0040 |
| [TC-06](answers/TC-06.md) | 2/8 | 4 | 0 | 18.99 | 4.47 | T1189-name, T1203-name, T1095-name, T1095-tactic, T1486-name, T1486-tactic |
| [TC-07](answers/TC-07.md) | 1/9 | 5 | 0 | 24.81 | 10.2 | 18, 153, IGs, IG1, C1, C2, C3, C5 |
| [TC-08](answers/TC-08.md) | 0/9 | 1 | 1 | 28.44 | 1.78 | 93, ORG, ORG37, PEO, PEO8, PHY, PHY14, TEC, TEC34 |
| [TC-09](answers/TC-09.md) | 0/5 | 0 | 0 | 47.8 | 12.55 | P1, P2, P3, P4, R3 |
| [TC-10](answers/TC-10.md) | 1/6 | 0 | 0 | 31.88 | 11.75 | EVD, SCP, CRD, BKP, ESC |
| [TC-11](answers/TC-11.md) | 1/6 | 1 | 0 | 36.24 | 11.05 | EK, T1189, T1203, T1095, T1486 |
| [TC-12](answers/TC-12.md) | 4/8 | 5 | 0 | 42.36 | 11.18 | AV, AC, UI, S |
| [TC-13](answers/TC-13.md) | 2/4 | 0 | 0 | 40.93 | 12.51 | DOC, PROC |
| [TC-14](answers/TC-14.md) | 0/1 | 1 | 0 | 32.09 | 9.24 | NOEXIST |
| [TC-15](answers/TC-15.md) | 2/3 | 0 | 0 | 29.24 | 9.26 | HARD |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
