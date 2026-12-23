# Fortis evaluation harness

Automated Stage 2 knowledge validation for Fortis. It replaces the manual
"type the question, start a stopwatch, screen-record, score by hand" loop with a
repeatable script, so every enhancement can be measured against the same
baseline.

* **Fresh context per question** – each test case gets its own new engagement
  with empty history, so earlier (wrong) answers cannot leak into later ones.
  `--mode shared` reproduces the web UI behaviour (one chat, last 16 messages
  sent as history) for the contamination experiment.
* **Timing** – end-to-end latency, time-to-first-token (TTFT) and an estimated
  tokens/s from the streamed `/chat/stream` response.
* **Scoring** – rule-based per-item scoring (`scoring.py`) plus counters for
  known hallucinations and outdated claims. Every answer is saved for human
  verification; `overrides.json` records manual corrections.
* **Outputs** – `results.csv` (paste into the Test Log sheet), `results.json`,
  `summary.md`, and one Markdown file per answer.
* **Stdlib only** – no new dependencies; runs with the Fortis venv.

## Dataset `datasets/kv_v1.json` (20 cases, 145 scoring items)

| IDs | Topic | Source of truth |
|---|---|---|
| TC-01, TC-02, TC-14 | OWASP Top 10 2021 / 2025, non-existent "A11" probe | owasp.org |
| TC-03, TC-04 | NIST CSF 2.0 Functions, Govern categories | NIST CSWP 29 |
| TC-05, TC-06 | ATT&CK v20.1 tactics, technique IDs used in CW1 | attack.mitre.org |
| TC-07 | CIS Controls v8.1 structure | cisecurity.org |
| TC-08 | ISO/IEC 27001:2022 Annex A | ISO/IEC 27001:2022 |
| TC-09, TC-10 | NIST SP 800-61 Rev.2/Rev.3, ransomware first response | NIST, NCSC |
| TC-11 | CW1 Cerber / RIG EK case (own investigation) | CW1 report |
| TC-12, TC-13 | CVSS v3.1 Base metrics, GDPR breach duties | FIRST, GDPR Art. 33-34 |
| TC-15 | Code review: SQL injection | OWASP cheat sheet, CWE-89 |
| TC-16 | **Negative control**: WannaCry incident - the local Cerber playbook must not be applied | ATT&CK S0366, MS17-010 |
| TC-17 | **Held-out paraphrase** of the Cerber case (new wording, other IPs in the /23) | CW1 report, `fortis_playbooks.json` |
| LAB-02A, LAB-02B, LAB-04 | Module labs: firewall config, IAM policy, vulnerable Flask app (uploads the files in `training/sample-lab-docs/`) | `training/01-lab-exercises.md` |

The readable source of all regexes is `datasets/build_kv_v1.py`; rebuild the JSON
after editing it: `python eval/datasets/build_kv_v1.py`.

## Usage

Start Fortis as usual (example for this server):

```bash
CUDA_VISIBLE_DEVICES=1 FORTIS_N_GPU_LAYERS=999 .venv/bin/python -m server.app --host 127.0.0.1 --port 8757
```

In a second terminal, from the repository root:

```bash
# check which model Fortis will use (the selection is global and persists across restarts)
curl -s http://127.0.0.1:8757/api/model/status | python3 -c "import sys,json; print(json.load(sys.stdin)['active_model'])"
# switch model without the UI (tier ids: 4b, 8b-llama, 7b-coder, ...)
curl -s -X POST http://127.0.0.1:8757/api/model/select -H 'Content-Type: application/json' -d '{"tier":"8b-llama"}'

# full baseline, fresh context per question; --expect-model aborts if the wrong model is active
.venv/bin/python eval/harness.py run --label baseline-llama8b --expect-model llama --notes "Llama 3.1 8B Q3, P40, RAG standard"

# reproduce the UI's shared-chat contamination
.venv/bin/python eval/harness.py run --label shared-llama8b --mode shared --skip-labs

# only some cases, 3 repetitions each (variance / non-determinism)
.venv/bin/python eval/harness.py run --ids TC-05,TC-06,TC-11 --repeat 3 --label attack-subset

# after checking the answer files: add manual corrections, then rescore
#   eval/results/<run>/overrides.json  ->  {"TC-10": {"correct": 3, "note": "isolation phrased as 'unplug'"}}
.venv/bin/python eval/harness.py rescore eval/results/<run>

# before / after table for the report
.venv/bin/python eval/harness.py compare eval/results/<baseline> eval/results/<enhanced> --out eval/results/compare.md
```

To hide the local playbooks (baseline for the playbook A/B), start the server with `FORTIS_PLAYBOOKS=0`.
To evaluate with retrieval disabled (RAG-off condition), restart the server with
`TOP_K_FRAMEWORK=0 TOP_K_USER_DOC=0` and give the run a matching `--label`.
The values are recorded in `results.json` (`meta.env`) only when set in the
shell that runs the harness, so export them there too.

## Tests

```bash
.venv/bin/python -m pytest eval/tests -q
```

`test_scoring.py` pins the scorer to the manual scores of real Fortis answers
from the first baseline; `test_harness_mock.py` runs the harness end-to-end
against an in-process mock of the Fortis API (fresh vs shared history window,
uploads, deletion, rescore, compare).

## Limitations

* Regex scoring checks that the right facts are present; it cannot judge
  explanation quality, and it may miss correct answers phrased unusually or
  credit a fact mentioned in the wrong context. Treat auto-scores as a first
  pass and record corrections in `overrides.json`.
* Hallucination counts only cover fabrications that are listed in the dataset
  (plus failed probes); unknown fabrications need manual review.
* Token counts are estimated (characters / 4).
* `vulnerable-app.py` contains comments naming each vulnerability, so LAB-04
  measures reading comprehension more than detection skill.
