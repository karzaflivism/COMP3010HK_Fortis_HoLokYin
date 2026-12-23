# A/B: framework-aware lookup (Llama 3.1 8B Q3, fresh context, 3 repeats, 18 cases)

Baseline `20261222-094302_fresh-llama8b` (FORTIS_FRAMEWORK_AWARE off / pre-patch) vs
`20261222-164850_fa-on-llama8b` (on). The second FA run `20261223-101844_fa-on-llama8b`
reproduced the first: 51/54 answers byte-identical, TC-04 reworded with the same scores.

| Subset | Accuracy before -> after | Hallucination rate before -> after | Outdated claims | Mean latency (s) |
|---|---|---|---|---|
| Lookup triggered (TC-01..08, TC-14; 225 items) | 26.2% -> **81.8%** | 20.9% -> **3.6%** | 14 -> 3 | 12.41 -> 10.58 |
| Lookup not triggered (TC-09..13, TC-15, labs; 174 items) | 57.5% -> 57.5% | 16.1% -> 16.1% | 0 -> 0 | 18.77 -> 18.72 |
| All 18 cases (399 items) | 39.8% -> **71.2%** | 18.8% -> **9.0%** | 14 -> 3 | 15.65 -> 14.73 |

Latency excludes TC-01 repeat 1, which in the FA run included the lazy model load
(TTFT 12.2 s). The harness now sends an untimed warm-up request first.

## Observations
- Untouched questions produced byte-identical answers (27/54) - the change has no side effects
  outside the questions it targets, and generation is reproducible across server restarts.
- TC-02, TC-04, TC-08 went from 1.7/10, 0/7, 0.3/9 to full marks; TC-03 6/6.
- TC-06: hallucinations 4 -> 1.3 per answer; T1189/T1095 are now reported as NOT FOUND in the
  local ATT&CK v15.1 data instead of being given invented names. Accuracy is capped at 4/8 until
  the ATT&CK corpus is updated.
- TC-05: 3.3 -> 10/15; the remaining misses are tactics absent from the v15.1 subset
  (Resource Development, Privilege Escalation, Exfiltration) and the v20 Stealth/Defense Impairment split.
- TC-14 (non-existent A11:2021): the model now says it "couldn't verify" the ID but still describes it,
  so the probe still fails.
- Side effect: normal top-k retrieval still adds unrelated controls (e.g. T1087, GDPR Art.30 in TC-02).

## Limitations
- Generation is effectively deterministic, so the 3 repeats are not independent samples.
- Scores are rule-based; the key FA answers (TC-02, TC-05, TC-06, TC-14) were checked by hand.
