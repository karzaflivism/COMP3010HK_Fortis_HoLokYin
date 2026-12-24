"""End-to-end test of harness.py against a tiny in-process mock of the Fortis API.

Checks: one engagement per question in fresh mode (and that it is deleted),
empty history in fresh mode, a growing 16-message window in shared mode,
multipart upload for lab cases, streamed timing, and the output files.
"""
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import harness  # noqa: E402

STATE = {"created": [], "deleted": [], "chats": [], "uploads": []}


class MockFortis(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, status=200):
        raw = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _body(self):
        return self.rfile.read(int(self.headers.get("Content-Length", 0)))

    def _auth_ok(self):
        STATE.setdefault("auth", []).append(self.headers.get("Authorization"))
        return True

    def do_GET(self):
        self._auth_ok()
        if self.path == "/api/model/status":
            return self._json({"active_model": "/models/mock-8b-Q3_K_M.gguf", "hardware": {"gpu": "mock"}})
        if self.path == "/api/frameworks/status":
            return self._json({"MITRE_ATTACK": {"entries": 721, "version": "ATT&CK v20.1", "seeded_sha256": "x"}})
        self._json({"detail": "nf"}, 404)

    def do_DELETE(self):
        self._auth_ok()
        STATE["deleted"].append(self.path.rsplit("/", 1)[-1])
        self._json({"status": "deleted"})

    def do_POST(self):
        self._auth_ok()
        body = self._body()
        if self.path == "/engagements":
            req = json.loads(body)
            eid = f"eng-{len(STATE['created']) + 1}"
            STATE["created"].append((eid, req["engagement_name"]))
            return self._json({"id": eid, "name": req["engagement_name"]})
        if self.path == "/upload":
            STATE["uploads"].append(b"firewall" in body or b"iam" in body or b"Flask" in body)
            return self._json({"chunks_indexed": 3})
        if self.path == "/chat/stream":
            req = json.loads(body)
            STATE["chats"].append({"eid": req["engagement_id"], "history_len": len(req["history"] or []),
                                   "role": req["role"]})
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            answer = "There is no A11 in the OWASP Top 10:2021, only A01 to A10." \
                if "A11" in req["message"] else "Govern (GV) Identify (ID) Protect (PR) Detect (DE) Respond (RS) Recover (RC)"
            for part in (answer[:10], answer[10:]):
                time.sleep(0.05)
                data = part.encode()
                self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
                self.wfile.flush()
            self.wfile.write(b"0\r\n\r\n")
            return
        self._json({"detail": "nf"}, 404)


def _serve():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), MockFortis)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def _reset():
    for v in STATE.values():
        v.clear()


def _latest_run(out):
    d = sorted(os.listdir(out))[-1]
    return os.path.join(out, d)


def test_fresh_mode(tmp_path):
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    harness.main(["run", "--base-url", url, "--ids", "TC-03,TC-14,LAB-02A", "--label", "t", "--out", str(tmp_path)])
    srv.shutdown()
    # eng-1 is the untimed warm-up; then one engagement per case, all deleted
    assert len(STATE["created"]) == 4 and sorted(STATE["deleted"]) == ["eng-1", "eng-2", "eng-3", "eng-4"]
    assert len(STATE["chats"]) == 4 and all(c["history_len"] == 0 for c in STATE["chats"])
    assert STATE["uploads"] == [True]
    run = _latest_run(tmp_path)
    data = json.load(open(os.path.join(run, "results.json")))
    by = {r["tc"]: r for r in data["rows"]}
    assert by["TC-03"]["correct"] == 6 and by["TC-14"]["correct"] == 1
    assert by["TC-03"]["latency_s"] >= 0.1 and by["TC-03"]["ttft_s"] < by["TC-03"]["latency_s"]
    for f in ("results.csv", "summary.md", "answers/TC-03.md"):
        assert os.path.exists(os.path.join(run, f))
    assert data["meta"]["active_model"].endswith(".gguf")


def test_shared_mode_history_window(tmp_path):
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    ids = "TC-01,TC-02,TC-03,TC-04,TC-05,TC-06,TC-07,TC-08,TC-09,TC-10"
    harness.main(["run", "--base-url", url, "--ids", ids, "--mode", "shared", "--out", str(tmp_path)])
    srv.shutdown()
    assert len(STATE["created"]) == 2                    # warm-up + one shared engagement
    lens = [c["history_len"] for c in STATE["chats"]][1:]
    assert lens == [0, 2, 4, 6, 8, 10, 12, 14, 16, 16]


def test_rescore_with_override(tmp_path):
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    harness.main(["run", "--base-url", url, "--ids", "TC-03", "--out", str(tmp_path)])
    srv.shutdown()
    run = _latest_run(tmp_path)
    json.dump({"TC-03": {"correct": 5, "hallucinations": 1, "note": "manual check"}},
              open(os.path.join(run, "overrides.json"), "w"))
    harness.main(["rescore", run])
    row = json.load(open(os.path.join(run, "results.json")))["rows"][0]
    assert row["correct"] == 5 and row["hallucinations"] == 1 and row["overridden"] is True
    harness.main(["compare", run, run, "--out", str(tmp_path / "cmp.md")])
    assert "TC-03" in open(tmp_path / "cmp.md").read()


def test_expect_model_guard(tmp_path):
    import pytest
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    with pytest.raises(SystemExit):
        harness.main(["run", "--base-url", url, "--ids", "TC-03", "--expect-model", "qwen", "--out", str(tmp_path)])
    harness.main(["run", "--base-url", url, "--ids", "TC-03", "--expect-model", "MOCK-8B", "--out", str(tmp_path)])
    srv.shutdown()
    assert len(STATE["chats"]) == 2                     # warm-up + one case, only for the matching run


def test_unreachable_server_message(tmp_path, capsys):
    import pytest
    with pytest.raises(SystemExit) as e:
        harness.main(["run", "--base-url", "http://127.0.0.1:9", "--ids", "TC-03", "--out", str(tmp_path)])
    assert "cannot reach Fortis" in str(e.value)


def test_no_warmup_flag(tmp_path):
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    harness.main(["run", "--base-url", url, "--ids", "TC-03", "--no-warmup", "--out", str(tmp_path)])
    srv.shutdown()
    assert len(STATE["chats"]) == 1


def test_expect_corpus_guard(tmp_path):
    import pytest
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    with pytest.raises(SystemExit) as e:
        harness.main(["run", "--base-url", url, "--ids", "TC-03", "--expect-corpus", "v21", "--out", str(tmp_path)])
    assert "Restart Fortis" in str(e.value)
    harness.main(["run", "--base-url", url, "--ids", "TC-03", "--expect-corpus", "ATT&CK v20.1", "--out", str(tmp_path)])
    srv.shutdown()
    run = _latest_run(tmp_path)
    meta = json.load(open(os.path.join(run, "results.json")))["meta"]
    assert meta["corpus"]["MITRE_ATTACK"]["version"] == "ATT&CK v20.1"
    assert "ATT&CK v20.1" in open(os.path.join(run, "summary.md")).read()


def test_token_sent_on_every_request(tmp_path):
    _reset()
    srv = _serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    harness.main(["run", "--base-url", url, "--ids", "TC-03", "--token", "T0K", "--out", str(tmp_path)])
    srv.shutdown()
    assert STATE["auth"] and all(a == "Bearer T0K" for a in STATE["auth"])


def test_default_token_read_from_data_dir(tmp_path, monkeypatch):
    monkeypatch.delenv("FORTIS_API_TOKEN", raising=False)
    monkeypatch.setenv("FORTIS_DATA_DIR", str(tmp_path))
    (tmp_path / "api_token").write_text("abc123\n")
    assert harness.default_token() == "abc123"
    monkeypatch.setenv("FORTIS_API_TOKEN", "envtok")
    assert harness.default_token() == "envtok"
