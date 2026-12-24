# Fortis evaluation - 20261223-145015_shared-hist16-llama8b

- Dataset: `kv_v1` | mode: **shared** | repeat: 1
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `0c18bab`
- Started 2026-12-23T14:50:15 - finished 2026-12-23T14:55:27
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4369 MiB, 24576 MiB, 0 %
- Corpus: ATT&CK v20.1, CIS Controls v8.1 (paraphrased), CSF 2.0 (Feb 2024), CWE Top 25 Most Dangerous Software Weaknesses 2023, Fortis local playbook v1 - CW1 investigation (case date 2016-10-14), GDPR (EU) 2016/679, ISO/IEC 27001:2022 Annex A, NIST SP 800-53 Rev.5, OWASP Top 10:2025, PCI DSS v4.0
- Env: {"FORTIS_FRAMEWORK_AWARE": "1", "FORTIS_PLAYBOOKS": "1", "FORTIS_HISTORY_MESSAGES": "16", "FORTIS_HISTORY_TOKENS": "1000000"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 17 (0) |
| Accuracy (items) | **83.2%** (99/119) |
| Hallucinations | **4** (rate 3.4% per item) |
| Outdated claims | 0 |
| Latency mean / median / p90 (s) | 17.06 / 19.46 / 24.75 |
| Time to first token mean (s) | 4.42 |
| Est. tokens/s mean | 35.7 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| OWASP | 3 | 90.5% | 4.8% | 19.39 |
| NIST CSF | 2 | 100.0% | 0.0% | 8.06 |
| MITRE ATT&CK | 2 | 100.0% | 0.0% | 8.25 |
| CIS Controls | 1 | 55.6% | 11.1% | 13.01 |
| ISO 27001 | 1 | 100.0% | 0.0% | 5.77 |
| Incident Response | 2 | 45.5% | 0.0% | 17.16 |
| CW1 Case | 3 | 83.3% | 0.0% | 26.54 |
| Other | 3 | 66.7% | 13.3% | 22.17 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-01](answers/TC-01.md) | 9/10 | 0 | 0 | 26.02 | 1.09 | LOGGING |
| [TC-02](answers/TC-02.md) | 10/10 | 0 | 0 | 7.87 | 2.45 | - |
| [TC-03](answers/TC-03.md) | 6/6 | 0 | 0 | 9.91 | 2.99 | - |
| [TC-04](answers/TC-04.md) | 7/7 | 0 | 0 | 6.21 | 1.32 | - |
| [TC-05](answers/TC-05.md) | 15/15 | 0 | 0 | 9.99 | 3.97 | - |
| [TC-06](answers/TC-06.md) | 8/8 | 0 | 0 | 6.5 | 2.4 | - |
| [TC-07](answers/TC-07.md) | 5/9 | 1 | 0 | 13.01 | 5.33 | 18, 153, IGs, IG1 |
| [TC-08](answers/TC-08.md) | 9/9 | 0 | 0 | 5.77 | 1.86 | - |
| [TC-09](answers/TC-09.md) | 2/5 | 0 | 0 | 19.46 | 4.7 | P1, P2, R3 |
| [TC-10](answers/TC-10.md) | 3/6 | 0 | 0 | 14.85 | 4.03 | SCP, CRD, ESC |
| [TC-11](answers/TC-11.md) | 6/6 | 0 | 0 | 24.31 | 5.25 | - |
| [TC-12](answers/TC-12.md) | 6/8 | 2 | 0 | 21.96 | 5.34 | AV, AC |
| [TC-13](answers/TC-13.md) | 2/4 | 0 | 0 | 20.74 | 5.37 | DOC, PROC |
| [TC-14](answers/TC-14.md) | 0/1 | 1 | 0 | 24.27 | 5.91 | NOEXIST |
| [TC-15](answers/TC-15.md) | 2/3 | 0 | 0 | 23.82 | 6.87 | HARD |
| [TC-16](answers/TC-16.md) | 3/6 | 0 | 0 | 24.75 | 7.16 | T1210, T1490, KILL |
| [TC-17](answers/TC-17.md) | 6/6 | 0 | 0 | 30.57 | 9.15 | - |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
