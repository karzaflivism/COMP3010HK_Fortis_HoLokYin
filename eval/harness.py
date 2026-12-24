#!/usr/bin/env python3
"""Fortis evaluation harness (stdlib only - runs with the Fortis venv or any Python 3.9+).

Sends every test case of a dataset to a running Fortis server through its HTTP
API, times the streamed answer, scores it with eval/scoring.py and writes
CSV / JSON / Markdown results.

  run      ask the questions (each in a NEW engagement by default) and score
  rescore  re-score a saved run (after editing the dataset or adding overrides)
  compare  side-by-side summary of two or more runs (baseline vs enhanced)

Examples
  python eval/harness.py run --label baseline-llama8b --expect-model llama
  python eval/harness.py run --label shared-chat --mode shared
  python eval/harness.py run --ids TC-05,TC-06 --repeat 3
  python eval/harness.py rescore eval/results/20261220-1730_baseline-llama8b
  python eval/harness.py compare eval/results/<runA> eval/results/<runB>

Modes
  fresh   (default) one new engagement per question, empty history -> no
          context contamination. Engagements are deleted afterwards unless --keep.
  shared  one engagement for the whole run; the last 16 messages are sent as
          history, exactly like the web UI does -> reproduces contamination.
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import http.client
import json
import os
import statistics
import subprocess
import sys
import time
import urllib.parse
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from scoring import score_answer  # noqa: E402

UI_HISTORY_WINDOW = 16  # server/static/index.html keeps the last 16 messages


# ----------------------------------------------------------------------------- HTTP
def default_token() -> str:
    """FORTIS_API_TOKEN, else the token file Fortis writes on first start."""
    if os.environ.get("FORTIS_API_TOKEN"):
        return os.environ["FORTIS_API_TOKEN"].strip()
    data = os.environ.get("FORTIS_DATA_DIR") or (
        os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "Fortis") if sys.platform == "win32"
        else os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "Fortis"))
    try:
        with open(os.path.join(data, "api_token"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


class Fortis:
    def __init__(self, base_url: str, timeout: float, token: str = ""):
        self.auth = {"Authorization": f"Bearer {token}"} if token else {}
        u = urllib.parse.urlparse(base_url)
        self.host = u.hostname or "127.0.0.1"
        self.port = u.port or (443 if u.scheme == "https" else 80)
        self.https = u.scheme == "https"
        self.timeout = timeout

    def _conn(self):
        cls = http.client.HTTPSConnection if self.https else http.client.HTTPConnection
        return cls(self.host, self.port, timeout=self.timeout)

    def request(self, method: str, path: str, body=None, headers=None):
        c = self._conn()
        data = None
        hdrs = {**self.auth, **(headers or {})}
        if body is not None and not isinstance(body, (bytes, bytearray)):
            data = json.dumps(body).encode()
            hdrs.setdefault("Content-Type", "application/json")
        elif body is not None:
            data = body
        c.request(method, path, body=data, headers=hdrs)
        r = c.getresponse()
        raw = r.read()
        c.close()
        if r.status == 401:
            raise RuntimeError(f"{method} {path} -> HTTP 401: Fortis rejected the API token. Pass --token, set "
                               "FORTIS_API_TOKEN, or run the harness as the user that owns the Fortis data folder.")
        if r.status >= 400:
            raise RuntimeError(f"{method} {path} -> HTTP {r.status}: {raw[:300]!r}")
        try:
            return json.loads(raw or b"null")
        except json.JSONDecodeError:
            return raw.decode("utf-8", "replace")

    def model_status(self):
        try:
            return self.request("GET", "/api/model/status")
        except Exception as e:  # older builds / no model API
            return {"error": str(e)}

    def frameworks_status(self):
        try:
            return self.request("GET", "/api/frameworks/status")
        except Exception as e:  # builds without the endpoint
            return {"error": str(e)}

    def create_engagement(self, client: str, name: str, notes: str = ""):
        return self.request("POST", "/engagements", {"client_name": client, "engagement_name": name, "notes": notes})

    def delete_engagement(self, eid: str):
        return self.request("DELETE", f"/engagements/{urllib.parse.quote(eid)}")

    def upload(self, eid: str, path: str):
        boundary = uuid.uuid4().hex
        with open(path, "rb") as f:
            content = f.read()
        fname = os.path.basename(path)
        parts = [
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"engagement_id\"\r\n\r\n{eid}\r\n".encode(),
            (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{fname}\"\r\n"
             f"Content-Type: application/octet-stream\r\n\r\n").encode() + content + b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ]
        return self.request("POST", "/upload", b"".join(parts),
                            {"Content-Type": f"multipart/form-data; boundary={boundary}"})

    def chat_stream(self, eid: str, message: str, history, role):
        """Returns (answer, ttft_s, total_s). Timing starts just before the request is sent."""
        c = self._conn()
        body = json.dumps({"engagement_id": eid, "message": message, "history": history, "role": role}).encode()
        t0 = time.perf_counter()
        c.request("POST", "/chat/stream", body=body, headers={**self.auth, "Content-Type": "application/json"})
        r = c.getresponse()
        if r.status >= 400:
            raw = r.read()
            c.close()
            raise RuntimeError(f"POST /chat/stream -> HTTP {r.status}: {raw[:300]!r}")
        chunks, ttft = [], None
        while True:
            chunk = r.read1(4096) if hasattr(r, "read1") else r.read(4096)
            if not chunk:
                break
            if ttft is None and chunk.strip():
                ttft = time.perf_counter() - t0
            chunks.append(chunk)
        total = time.perf_counter() - t0
        c.close()
        return b"".join(chunks).decode("utf-8", "replace"), ttft, total


# ----------------------------------------------------------------------------- helpers
def gpu_snapshot():
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,name,memory.used,memory.total,utilization.gpu",
             "--format=csv,noheader"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip().splitlines() if out.returncode == 0 else []
    except Exception:
        return []


def git_commit():
    try:
        return subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def load_dataset(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def est_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))  # rough: ~4 characters per token (English)


def pct(x):
    return "" if x is None else f"{x * 100:.1f}%"


# ----------------------------------------------------------------------------- run
def cmd_run(a):
    ds = load_dataset(a.dataset)
    cases = ds["cases"]
    if a.ids:
        wanted = {x.strip() for x in a.ids.split(",")}
        cases = [c for c in cases if c["id"] in wanted]
    if a.skip_labs:
        cases = [c for c in cases if not c.get("upload")]
    if not cases:
        sys.exit("No test cases selected.")

    api = Fortis(a.base_url, a.timeout, a.token or default_token())
    status = api.model_status()
    if status.get("error"):
        sys.exit(f"ABORT: cannot reach Fortis at {a.base_url} ({status['error']}). "
                 f"Is the server running? Check with: ss -ltnp | grep {api.port}")
    active = os.path.basename(status.get("active_model") or "")
    if not status.get("error") and not active:
        print("WARNING: no model selected - Fortis is in stub mode; answers will be placeholders.", file=sys.stderr)
    print(f"Active model: {active or '(none / stub)'}")
    corpus = api.frameworks_status()
    versions = sorted({v.get("version", "") for v in corpus.values() if isinstance(v, dict)} - {""})
    if versions:
        print(f"Live corpus: {', '.join(versions)}")
    if a.expect_corpus and not any(a.expect_corpus.lower() in v.lower() for v in versions):
        sys.exit(f"ABORT: the running server's corpus does not include '{a.expect_corpus}' "
                 f"(live: {', '.join(versions) or 'unknown'}). Restart Fortis after updating core/frameworks/.")
    if a.expect_model and a.expect_model.lower() not in active.lower():
        sys.exit(f"ABORT: active model '{active or 'none'}' does not contain '{a.expect_model}'. "
                 f"Select the right model first (UI: Model dialog, or POST /api/model/select).")

    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    run_id = f"{stamp}_{a.label}" if a.label else stamp
    out_dir = os.path.join(a.out, run_id)
    os.makedirs(os.path.join(out_dir, "answers"), exist_ok=True)

    meta = {
        "run_id": run_id, "label": a.label, "mode": a.mode, "repeat": a.repeat,
        "dataset": ds.get("name"), "dataset_path": os.path.relpath(a.dataset, REPO),
        "base_url": a.base_url, "started": _dt.datetime.now().isoformat(timespec="seconds"),
        "git_commit": git_commit(), "gpu_before": gpu_snapshot(),
        "active_model": status.get("active_model"), "hardware": status.get("hardware"),
        "corpus": corpus,
        "env": {k: os.environ.get(k) for k in ("RAG_LEVEL", "TOP_K_FRAMEWORK", "TOP_K_USER_DOC",
                                               "CUDA_VISIBLE_DEVICES", "FORTIS_N_GPU_LAYERS", "HF_HUB_OFFLINE",
                                               "FORTIS_FRAMEWORK_AWARE", "FORTIS_PLAYBOOKS",
                                               "FORTIS_HISTORY_MESSAGES", "FORTIS_HISTORY_TOKENS",
                                               "FORTIS_AUTH", "FORTIS_OFFLINE", "FORTIS_MODEL_VERIFY")},
        "notes": a.notes,
    }

    client = "EVAL-HARNESS"
    if a.warmup:
        # Fortis loads the model lazily on the first chat request; without a
        # warm-up that load time (~10 s) would be added to the first case's latency.
        print("Warm-up request (model load, not timed) ... ", end="", flush=True)
        weid = api.create_engagement(client, f"{run_id} warmup")["id"]
        try:
            _, _, t = api.chat_stream(weid, "Reply with OK.", [], None)
            print(f"{t:.1f}s")
            meta["warmup_s"] = round(t, 2)
        finally:
            try:
                api.delete_engagement(weid)
            except Exception:
                pass
    shared_eid, history = None, []
    if a.mode == "shared":
        shared_eid = api.create_engagement(client, f"{run_id} shared", a.notes)["id"]

    rows = []
    try:
        for rep in range(1, a.repeat + 1):
            for tc in cases:
                tag = tc["id"] if a.repeat == 1 else f"{tc['id']}#r{rep}"
                eid = shared_eid
                if a.mode == "fresh":
                    eid = api.create_engagement(client, f"{run_id} {tag}", a.notes)["id"]
                    history = []
                for rel in tc.get("upload", []):
                    api.upload(eid, rel if os.path.isabs(rel) else os.path.join(REPO, rel))
                role = a.role or tc.get("role")
                print(f"[{tag}] {tc['category']:<18} role={role:<8} ... ", end="", flush=True)
                err = ""
                try:
                    answer, ttft, total = api.chat_stream(eid, tc["question"], history, role)
                except Exception as e:  # keep going; record the failure
                    answer, ttft, total, err = "", None, None, str(e)
                sc = score_answer(tc, answer)
                tokens = est_tokens(answer) if answer else 0
                gen_time = (total - ttft) if (total and ttft) else None
                row = {
                    "run_id": run_id, "tc": tc["id"], "repeat": rep, "category": tc["category"], "role": role,
                    "mode": a.mode, "question": tc["question"],
                    "latency_s": round(total, 2) if total else None,
                    "ttft_s": round(ttft, 2) if ttft else None,
                    "chars": len(answer), "est_tokens": tokens,
                    "est_tok_per_s": round(tokens / gen_time, 1) if gen_time and gen_time > 0 else None,
                    **sc, "error": err,
                    "answer_file": f"answers/{tag.replace('#', '_')}.md",
                }
                rows.append(row)
                with open(os.path.join(out_dir, row["answer_file"]), "w", encoding="utf-8") as f:
                    f.write(answer_markdown(tc, row, answer))
                print(f"{sc['correct']}/{sc['total']}  halluc={sc['hallucinations']}  "
                      f"{row['latency_s']}s" + (f"  ERROR {err}" if err else ""))
                if a.mode == "shared":
                    history = (history + [{"role": "user", "content": tc["question"]},
                                          {"role": "assistant", "content": answer}])[-UI_HISTORY_WINDOW:]
                elif not a.keep:
                    try:
                        api.delete_engagement(eid)
                    except Exception as e:
                        print(f"  (could not delete engagement {eid}: {e})", file=sys.stderr)
    finally:
        if shared_eid and not a.keep:
            try:
                api.delete_engagement(shared_eid)
            except Exception:
                pass
        meta["finished"] = _dt.datetime.now().isoformat(timespec="seconds")
        meta["gpu_after"] = gpu_snapshot()
        write_outputs(out_dir, meta, rows)
    print(f"\nResults: {out_dir}")


def answer_markdown(tc, row, answer):
    lines = [f"# {row['tc']} ({tc['category']}, role={row['role']}, mode={row['mode']})", "",
             "## Question", "", "```", tc["question"], "```", "",
             f"Latency {row['latency_s']} s | TTFT {row['ttft_s']} s | ~{row['est_tokens']} tokens", "",
             "## Auto-score", "",
             f"- Correct: **{row['correct']}/{row['total']}**  (matched: {', '.join(row['matched']) or '-'};"
             f" missed: {', '.join(row['missed']) or '-'})",
             f"- Hallucinations: **{row['hallucinations']}** {row['hallucination_hits'] or ''}",
             f"- Outdated: {row['outdated']} {row['outdated_hits'] or ''}", "",
             "Expected items:", ""]
    lines += [f"- [{'x' if it['id'] in row['matched'] else ' '}] {it['id']}: {it['label']}" for it in tc["items"]]
    lines += ["", "## Answer", "", answer or f"(no answer - {row.get('error')})", ""]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- outputs
CSV_FIELDS = ["run_id", "tc", "repeat", "category", "role", "mode", "latency_s", "ttft_s", "chars", "est_tokens",
              "est_tok_per_s", "correct", "total", "accuracy", "hallucinations", "outdated", "matched", "missed",
              "hallucination_hits", "outdated_hits", "overridden", "error", "answer_file", "question"]


def summarise(rows):
    ok = [r for r in rows if not r.get("error")]
    tot_items = sum(r["total"] for r in ok)
    lat = [r["latency_s"] for r in ok if r.get("latency_s")]
    ttft = [r["ttft_s"] for r in ok if r.get("ttft_s")]
    tps = [r["est_tok_per_s"] for r in ok if r.get("est_tok_per_s")]
    s = {
        "cases": len(ok), "errors": len(rows) - len(ok), "items": tot_items,
        "correct": sum(r["correct"] for r in ok),
        "accuracy": (sum(r["correct"] for r in ok) / tot_items) if tot_items else None,
        "hallucinations": sum(r["hallucinations"] for r in ok),
        "hallucination_rate": (sum(r["hallucinations"] for r in ok) / tot_items) if tot_items else None,
        "outdated": sum(r["outdated"] for r in ok),
        "latency_mean": round(statistics.mean(lat), 2) if lat else None,
        "latency_median": round(statistics.median(lat), 2) if lat else None,
        "latency_p90": round(sorted(lat)[max(0, int(round(0.9 * len(lat))) - 1)], 2) if lat else None,
        "ttft_mean": round(statistics.mean(ttft), 2) if ttft else None,
        "tok_per_s_mean": round(statistics.mean(tps), 1) if tps else None,
    }
    by_cat = {}
    for r in ok:
        c = by_cat.setdefault(r["category"], {"cases": 0, "items": 0, "correct": 0, "hallucinations": 0, "lat": []})
        c["cases"] += 1
        c["items"] += r["total"]
        c["correct"] += r["correct"]
        c["hallucinations"] += r["hallucinations"]
        if r.get("latency_s"):
            c["lat"].append(r["latency_s"])
    s["by_category"] = {k: {"cases": v["cases"], "accuracy": v["correct"] / v["items"] if v["items"] else None,
                            "hallucination_rate": v["hallucinations"] / v["items"] if v["items"] else None,
                            "latency_mean": round(statistics.mean(v["lat"]), 2) if v["lat"] else None}
                        for k, v in by_cat.items()}
    return s


def write_outputs(out_dir, meta, rows):
    summary = summarise(rows)
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "summary": summary, "rows": rows}, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, "results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            r2 = dict(r)
            for k in ("matched", "missed", "hallucination_hits", "outdated_hits"):
                r2[k] = "; ".join(r2.get(k) or [])
            w.writerow(r2)
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write(summary_markdown(meta, summary, rows))


def summary_markdown(meta, s, rows):
    model = os.path.basename(meta.get("active_model") or "") or "(unknown / stub)"
    L = [f"# Fortis evaluation - {meta['run_id']}", "",
         f"- Dataset: `{meta.get('dataset')}` | mode: **{meta['mode']}** | repeat: {meta['repeat']}",
         f"- Model: `{model}` | commit: `{meta.get('git_commit') or '-'}`",
         f"- Started {meta.get('started')} - finished {meta.get('finished')}",
         f"- GPU: {'; '.join(meta.get('gpu_before') or []) or '-'}",
         f"- Corpus: {', '.join(sorted({v.get('version', '') for v in (meta.get('corpus') or {}).values() if isinstance(v, dict)} - {''})) or '-'}",
         f"- Env: {json.dumps({k: v for k, v in (meta.get('env') or {}).items() if v})}",
         "", "## Headline", "",
         "| Metric | Value |", "|---|---|",
         f"| Cases (errors) | {s['cases']} ({s['errors']}) |",
         f"| Accuracy (items) | **{pct(s['accuracy'])}** ({s['correct']}/{s['items']}) |",
         f"| Hallucinations | **{s['hallucinations']}** (rate {pct(s['hallucination_rate'])} per item) |",
         f"| Outdated claims | {s['outdated']} |",
         f"| Latency mean / median / p90 (s) | {s['latency_mean']} / {s['latency_median']} / {s['latency_p90']} |",
         f"| Time to first token mean (s) | {s['ttft_mean']} |",
         f"| Est. tokens/s mean | {s['tok_per_s_mean']} |",
         "", "## By category", "", "| Category | Cases | Accuracy | Halluc. rate | Mean latency (s) |", "|---|---|---|---|---|"]
    for k, v in s["by_category"].items():
        L.append(f"| {k} | {v['cases']} | {pct(v['accuracy'])} | {pct(v['hallucination_rate'])} | {v['latency_mean']} |")
    L += ["", "## Per case", "", "| TC | Score | Halluc. | Outdated | Latency (s) | TTFT (s) | Missed items |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        tag = r["tc"] + (f"#r{r['repeat']}" if meta["repeat"] > 1 else "")
        flag = " (override)" if r.get("overridden") else ""
        L.append(f"| [{tag}]({r['answer_file']}) | {r['correct']}/{r['total']}{flag} | {r['hallucinations']} | "
                 f"{r['outdated']} | {r['latency_s']} | {r['ttft_s']} | {', '.join(r['missed']) or '-'} |")
    L += ["", "Auto-scores are rule-based (eval/scoring.py). Verify each answer file; put corrections in "
          "`overrides.json` and run `harness.py rescore`.", ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------- rescore / compare
def cmd_rescore(a):
    path = os.path.join(a.run_dir, "results.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    ds = load_dataset(a.dataset)
    cases = {c["id"]: c for c in ds["cases"]}
    ov_path = os.path.join(a.run_dir, "overrides.json")
    overrides = json.load(open(ov_path, encoding="utf-8")) if os.path.exists(ov_path) else {}
    for r in data["rows"]:
        tc = cases.get(r["tc"])
        if not tc:
            continue
        with open(os.path.join(a.run_dir, r["answer_file"]), encoding="utf-8") as f:
            md = f.read()
        answer = md.split("\n## Answer\n\n", 1)[-1].rstrip("\n")
        r.update(score_answer(tc, answer))
        r["overridden"] = False
        key = r["tc"] if r.get("repeat", 1) == 1 else f"{r['tc']}#r{r['repeat']}"
        if key in overrides:
            o = overrides[key]
            for k in ("correct", "hallucinations", "outdated"):
                if k in o:
                    r[k] = o[k]
            r["accuracy"] = round(r["correct"] / r["total"], 4) if r["total"] else None
            r["override_note"] = o.get("note", "")
            r["overridden"] = True
    data["meta"]["rescored"] = _dt.datetime.now().isoformat(timespec="seconds")
    write_outputs(a.run_dir, data["meta"], data["rows"])
    print(f"Rescored {len(data['rows'])} rows -> {a.run_dir}/summary.md")


def cmd_compare(a):
    runs = []
    for d in a.run_dirs:
        with open(os.path.join(d, "results.json"), encoding="utf-8") as f:
            runs.append(json.load(f))
    hdr = "| Metric | " + " | ".join(r["meta"]["run_id"] for r in runs) + " |"
    L = ["# Run comparison", "", hdr, "|---|" + "---|" * len(runs)]
    def row(name, fn):
        L.append(f"| {name} | " + " | ".join(fn(r["summary"]) for r in runs) + " |")
    L.append("| Mode | " + " | ".join(r["meta"]["mode"] for r in runs) + " |")
    L.append("| Model | " + " | ".join(os.path.basename(r["meta"].get("active_model") or "") or "-" for r in runs) + " |")
    row("Cases", lambda s: str(s["cases"]))
    row("Accuracy", lambda s: pct(s["accuracy"]))
    row("Hallucinations (rate)", lambda s: f"{s['hallucinations']} ({pct(s['hallucination_rate'])})")
    row("Outdated claims", lambda s: str(s["outdated"]))
    row("Latency mean (s)", lambda s: str(s["latency_mean"]))
    row("Latency median (s)", lambda s: str(s["latency_median"]))
    row("TTFT mean (s)", lambda s: str(s["ttft_mean"]))
    tcs = sorted({x["tc"] for r in runs for x in r["rows"]})
    L += ["", "| TC | " + " | ".join(r["meta"]["run_id"] for r in runs) + " |", "|---|" + "---|" * len(runs)]
    for t in tcs:
        cells = []
        for r in runs:
            xs = [x for x in r["rows"] if x["tc"] == t]
            if not xs:
                cells.append("-")
                continue
            c = sum(x["correct"] for x in xs) / len(xs)
            hh = sum(x["hallucinations"] for x in xs) / len(xs)
            lt = [x["latency_s"] for x in xs if x.get("latency_s")]
            cells.append(f"{c:g}/{xs[0]['total']}, h{hh:g}, {statistics.mean(lt):.1f}s" if lt else f"{c:g}/{xs[0]['total']}")
        L.append(f"| {t} | " + " | ".join(cells) + " |")
    text = "\n".join(L) + "\n"
    print(text)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)


# ----------------------------------------------------------------------------- main
def main(argv=None):
    p = argparse.ArgumentParser(description="Fortis evaluation harness")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="ask the dataset questions and score the answers")
    r.add_argument("--base-url", default=os.environ.get("FORTIS_URL", "http://127.0.0.1:8757"))
    r.add_argument("--dataset", default=os.path.join(HERE, "datasets", "kv_v1.json"))
    r.add_argument("--label", default="", help="short name for this run, e.g. baseline-llama8b")
    r.add_argument("--mode", choices=["fresh", "shared"], default="fresh")
    r.add_argument("--ids", default="", help="comma-separated TC ids to run (default: all)")
    r.add_argument("--skip-labs", action="store_true", help="skip test cases that upload files")
    r.add_argument("--role", default=None, help="force one analyst role for every question")
    r.add_argument("--repeat", type=int, default=1, help="ask each question N times (variance)")
    r.add_argument("--timeout", type=float, default=600, help="per-request timeout in seconds")
    r.add_argument("--keep", action="store_true", help="keep the evaluation engagements in Fortis")
    r.add_argument("--notes", default="", help="free text stored with the run (e.g. what changed)")
    r.add_argument("--token", default="", help="Fortis API token (default: FORTIS_API_TOKEN or <data dir>/api_token)")
    r.add_argument("--expect-corpus", default="",
                   help="abort unless the running server's corpus versions include this text, e.g. 'ATT&CK v20.1'")
    r.add_argument("--no-warmup", dest="warmup", action="store_false",
                   help="skip the untimed warm-up request that loads the model before the first case")
    r.add_argument("--expect-model", default="", help="abort unless the active model file name contains this text, e.g. llama")
    r.add_argument("--out", default=os.path.join(HERE, "results"))
    r.set_defaults(fn=cmd_run)

    rs = sub.add_parser("rescore", help="re-score a saved run with the current dataset + overrides.json")
    rs.add_argument("run_dir")
    rs.add_argument("--dataset", default=os.path.join(HERE, "datasets", "kv_v1.json"))
    rs.set_defaults(fn=cmd_rescore)

    c = sub.add_parser("compare", help="compare saved runs")
    c.add_argument("run_dirs", nargs="+")
    c.add_argument("--out", default="")
    c.set_defaults(fn=cmd_compare)

    a = p.parse_args(argv)
    if getattr(a, "repeat", 1) < 1:
        p.error("--repeat must be >= 1")
    a.fn(a)


if __name__ == "__main__":
    main()
