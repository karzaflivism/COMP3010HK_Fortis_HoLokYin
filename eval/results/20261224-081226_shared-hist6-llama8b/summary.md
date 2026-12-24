# Fortis evaluation - 20261224-081226_shared-hist6-llama8b

- Dataset: `kv_v1` | mode: **shared** | repeat: 1
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `0c18bab`
- Started 2026-12-24T08:12:26 - finished 2026-12-24T08:17:55
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4369 MiB, 24576 MiB, 0 %
- Corpus: ATT&CK v20.1, CIS Controls v8.1 (paraphrased), CSF 2.0 (Feb 2024), CWE Top 25 Most Dangerous Software Weaknesses 2023, Fortis local playbook v1 - CW1 investigation (case date 2016-10-14), GDPR (EU) 2016/679, ISO/IEC 27001:2022 Annex A, NIST SP 800-53 Rev.5, OWASP Top 10:2025, PCI DSS v4.0
- Env: {"FORTIS_FRAMEWORK_AWARE": "1", "FORTIS_PLAYBOOKS": "1"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 17 (0) |
| Accuracy (items) | **79.0%** (94/119) |
| Hallucinations | **8** (rate 6.7% per item) |
| Outdated claims | 0 |
| Latency mean / median / p90 (s) | 18.16 / 15.9 / 21.9 |
| Time to first token mean (s) | 2.53 |
| Est. tokens/s mean | 40.8 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 3 | 90.5% | 4.8% | 17.35 |
| NIST CSF | 2 | 100.0% | 0.0% | 8.46 |
| MITRE ATT&CK | 2 | 91.3% | 0.0% | 10.12 |
| CIS Controls | 1 | 55.6% | 11.1% | 19.66 |
| ISO 27001 | 1 | 100.0% | 0.0% | 8.69 |
| Incident Response | 2 | 45.5% | 18.2% | 41.37 |
| CW1 Case | 3 | 72.2% | 0.0% | 19.67 |
| Other | 3 | 60.0% | 26.7% | 16.46 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01](answers/TC-01.md) | 9/10 | 0 | 0 | 26.21 | 1.07 | LOGGING |
| [TC-02](answers/TC-02.md) | 10/10 | 0 | 0 | 7.27 | 1.86 | - |
| [TC-03](answers/TC-03.md) | 6/6 | 0 | 0 | 11.16 | 2.47 | - |
| [TC-04](answers/TC-04.md) | 7/7 | 0 | 0 | 5.76 | 1.37 | - |
| [TC-05](answers/TC-05.md) | 15/15 | 0 | 0 | 12.84 | 2.5 | - |
| [TC-06](answers/TC-06.md) | 6/8 | 0 | 0 | 7.39 | 3.08 | T1189-tactic, T1095-tactic |
| [TC-07](answers/TC-07.md) | 5/9 | 1 | 0 | 19.66 | 3.2 | 18, 153, IGs, IG1 |
| [TC-08](answers/TC-08.md) | 9/9 | 0 | 0 | 8.69 | 2.8 | - |
| [TC-09](answers/TC-09.md) | 2/5 | 1 | 0 | 66.84 | 2.35 | P1, P2, R3 |
| [TC-10](answers/TC-10.md) | 3/6 | 1 | 0 | 15.9 | 2.27 | CRD, BKP, ESC |
| [TC-11](answers/TC-11.md) | 6/6 | 0 | 0 | 20.56 | 3.6 | - |
| [TC-12](answers/TC-12.md) | 5/8 | 4 | 0 | 19.34 | 3.02 | AV, AC, UI |
| [TC-13](answers/TC-13.md) | 2/4 | 0 | 0 | 14.93 | 2.6 | DOC, PROC |
| [TC-14](answers/TC-14.md) | 0/1 | 1 | 0 | 18.56 | 2.36 | NOEXIST |
| [TC-15](answers/TC-15.md) | 2/3 | 0 | 0 | 15.12 | 2.55 | HARD |
| [TC-16](answers/TC-16.md) | 2/6 | 0 | 0 | 16.56 | 2.5 | T1210, T1486, T1490, KILL |
| [TC-17](answers/TC-17.md) | 5/6 | 0 | 0 | 21.9 | 3.36 | BLOCK |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
