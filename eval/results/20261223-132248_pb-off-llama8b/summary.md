# Fortis evaluation - 20261223-132248_pb-off-llama8b

- Dataset: `kv_v1` | mode: **fresh** | repeat: 3
- Model: `Llama-3.1-8B-Instruct-Q3_K_M.gguf` | commit: `f982d4f`
- Started 2026-12-23T13:22:48 - finished 2026-12-23T13:25:45
- GPU: 0, Tesla P40, 18615 MiB, 24576 MiB, 0 %; 1, Tesla P40, 4369 MiB, 24576 MiB, 0 %
- Corpus: ATT&CK v20.1, CIS Controls v8.1 (paraphrased), CSF 2.0 (Feb 2024), CWE Top 25 Most Dangerous Software Weaknesses 2023, Fortis local playbook v1 - CW1 investigation (case date 2016-10-14), GDPR (EU) 2016/679, ISO/IEC 27001:2022 Annex A, NIST SP 800-53 Rev.5, OWASP Top 10:2025, PCI DSS v4.0
- Env: {"FORTIS_FRAMEWORK_AWARE": "1", "FORTIS_PLAYBOOKS": "0"}

## Headline

| Metric | Value |
|---|---|
| Cases (errors) | 9 (0) |
| Accuracy (items) | **16.7%** (9/54) |
| Hallucinations | **4** (rate 7.4% per item) |
| Outdated claims | 0 |
| Latency mean / median / p90 (s) | 17.08 / 13.18 / 14.37 |
| Time to first token mean (s) | 0.35 |
| Est. tokens/s mean | 49.3 |

## By category

| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |
|---|---|---|---|---|
| CW1 Case | 9 | 16.7% | 7.4% | 17.08 |

## Per case

| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |
|---|---|---|---|---|---|---|
| [TC-11#r1](answers/TC-11_r1.md) | 1/6 | 1 | 0 | 10.23 | 0.4 | EK, FAM, T1189, T1203, T1095 |
| [TC-16#r1](answers/TC-16_r1.md) | 2/6 | 0 | 0 | 13.29 | 0.42 | T1210, T1486, T1490, KILL |
| [TC-17#r1](answers/TC-17_r1.md) | 1/6 | 0 | 0 | 13.61 | 0.34 | FAM, EK, T1095, MSHTA, BLOCK |
| [TC-11#r2](answers/TC-11_r2.md) | 0/6 | 1 | 0 | 54.92 | 0.27 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-16#r2](answers/TC-16_r2.md) | 2/6 | 0 | 0 | 14.37 | 0.41 | T1210, T1486, T1490, KILL |
| [TC-17#r2](answers/TC-17_r2.md) | 1/6 | 0 | 0 | 10.86 | 0.3 | FAM, EK, T1095, MSHTA, BLOCK |
| [TC-11#r3](answers/TC-11_r3.md) | 0/6 | 2 | 0 | 12.25 | 0.28 | EK, FAM, T1189, T1203, T1095, T1486 |
| [TC-16#r3](answers/TC-16_r3.md) | 2/6 | 0 | 0 | 13.18 | 0.42 | T1210, T1486, T1490, KILL |
| [TC-17#r3](answers/TC-17_r3.md) | 0/6 | 0 | 0 | 10.99 | 0.31 | FAM, EK, T1095, MSHTA, ISO, BLOCK |

Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in `overrides.json` and run `harness.py rescore`.
