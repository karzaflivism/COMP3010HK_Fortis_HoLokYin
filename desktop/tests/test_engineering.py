"""Tests for the engineering enhancements: bounded chat history, engine
self-check, setup.sh engine/headless logic, multi-GPU VRAM query, UI fixes."""
import os
import shutil
import stat
import subprocess
import sys

import pytest

from core import config, rag

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "tools"))
import engine_check  # noqa: E402


# ---- bounded history ------------------------------------------------------------

def _hist(n, size=40):
    out = []
    for i in range(n):
        out.append({"role": "user" if i % 2 == 0 else "assistant", "content": f"m{i} " + "x" * size})
    return out


def test_history_keeps_recent_messages_only(monkeypatch):
    monkeypatch.setattr(config.settings, "history_messages", 6)
    monkeypatch.setattr(config.settings, "history_tokens", 10_000)
    kept = rag.trim_history(_hist(20))
    assert [m["content"].split()[0] for m in kept] == ["m14", "m15", "m16", "m17", "m18", "m19"]


def test_history_never_starts_with_assistant(monkeypatch):
    monkeypatch.setattr(config.settings, "history_messages", 5)
    monkeypatch.setattr(config.settings, "history_tokens", 10_000)
    kept = rag.trim_history(_hist(20))
    assert kept[0]["role"] == "user" and len(kept) == 4


def test_history_token_budget_truncates_and_drops(monkeypatch):
    monkeypatch.setattr(config.settings, "history_messages", 6)
    monkeypatch.setattr(config.settings, "history_tokens", 600)
    kept = rag.trim_history(_hist(6, size=5000))          # each message ~1250 tokens
    assert all(m["content"].endswith("[...truncated]") for m in kept)
    assert sum(len(m["content"]) for m in kept) // 4 <= 600
    assert kept[0]["role"] == "user"


def test_history_zero_means_stateless(monkeypatch):
    monkeypatch.setattr(config.settings, "history_messages", 0)
    assert rag.trim_history(_hist(4)) == []


def test_history_does_not_mutate_input(monkeypatch):
    monkeypatch.setattr(config.settings, "history_messages", 2)
    monkeypatch.setattr(config.settings, "history_tokens", 10)
    h = _hist(2, size=500)
    rag.trim_history(h)
    assert not h[0]["content"].endswith("[...truncated]")


# ---- engine self-check ------------------------------------------------------------

def test_engine_check_classifies_outcomes():
    py = sys.executable
    gpu = engine_check.probe(py, "import json; print(json.dumps({'version':'x','gpu_offload':True}))")
    cpu = engine_check.probe(py, "import json; print(json.dumps({'version':'x','gpu_offload':False}))")
    missing = engine_check.probe(py, "import llama_cpp_definitely_missing")
    assert gpu["status"] == engine_check.OK_GPU and cpu["status"] == engine_check.OK_CPU
    assert missing["status"] == engine_check.MISSING and "No module named" in missing["detail"]


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX signals")
def test_engine_check_reports_sigill_crash():
    res = engine_check.probe(sys.executable, "import os, signal; os.kill(os.getpid(), signal.SIGILL)")
    assert res["status"] == engine_check.CRASHED
    assert "SIGILL" in res["detail"] and "build from source" in res["detail"]


# ---- setup.sh (simulated with a fake venv interpreter) ------------------------------

FAKE_PY = r'''#!/usr/bin/env bash
STATE="$FAKE_DIR/engine_state"
case "$*" in
  *engine_check.py*) exec "$REAL_PY" "$@" ;;
  *llama_supports_gpu_offload*)
      st=$(cat "$STATE" 2>/dev/null || echo none)
      case $st in
        none) echo "ModuleNotFoundError: No module named 'llama_cpp'" >&2; exit 1 ;;
        sigill) kill -ILL $$ ;;
        cpu) echo '{"version": "0.3.38", "gpu_offload": false}' ;;
        gpu) echo '{"version": "0.3.38", "gpu_offload": true}' ;;
      esac ;;
  *"--version"*) echo "Python 3.12.3" ;;
  *"-c import fastapi"*) exit 0 ;;
  *"pip uninstall"*) echo none > "$STATE" ;;
  *"--no-binary"*) echo "${FAKE_BUILD:-gpu}" > "$STATE" ;;
  *"whl/cu124"*) echo "${FAKE_CUDA_WHEEL:-sigill}" > "$STATE" ;;
  *"whl/cpu"*) echo "${FAKE_CPU_WHEEL:-sigill}" > "$STATE" ;;
  *"-m pytest"*) echo "ok" ;;
  *) echo "EXEC: $*" ;;
esac
'''


def _exe(path, text):
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


@pytest.fixture
def fake_repo(tmp_path):
    if shutil.which("bash") is None or sys.platform == "win32":
        pytest.skip("needs bash")
    (tmp_path / "tools").mkdir()
    (tmp_path / ".venv" / "bin").mkdir(parents=True)
    (tmp_path / "bin").mkdir()
    shutil.copy(os.path.join(REPO, "setup.sh"), tmp_path / "setup.sh")
    shutil.copy(os.path.join(REPO, "tools", "engine_check.py"), tmp_path / "tools" / "engine_check.py")
    _exe(tmp_path / ".venv" / "bin" / "python", FAKE_PY)
    _exe(tmp_path / "bin" / "cmake", "#!/bin/sh\nexit 0\n")
    return tmp_path


def _run(repo, smi_ok=True, display=None, **env):
    _exe(repo / "bin" / "nvidia-smi",
         "#!/bin/sh\necho 'GPU 0: Tesla P40'\n" if smi_ok else
         "#!/bin/sh\necho 'Failed to initialize NVML: Driver/library version mismatch'\nexit 9\n")
    e = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
    e.update(PATH=f"{repo / 'bin'}:{e['PATH']}", FAKE_DIR=str(repo), REAL_PY=sys.executable, **env)
    if display:
        e["DISPLAY"] = display
    r = subprocess.run(["bash", str(repo / "setup.sh")], capture_output=True, text=True, env=e, timeout=120)
    return r.returncode, r.stdout + r.stderr


def test_setup_rebuilds_when_wheels_crash_and_starts_headless(fake_repo):
    rc, out = _run(fake_repo)
    assert rc == 0, out
    assert out.count("SIGILL") == 2 and "Building llama-cpp-python from source" in out
    assert "GPU offload available" in out and (fake_repo / ".llama-cuda-ok").exists()
    assert "EXEC: -m server.app --host 127.0.0.1 --port 8757" in out     # no display -> headless server


def test_setup_cpu_engine_on_gpu_box_warns_and_no_marker(fake_repo):
    (fake_repo / "engine_state").write_text("cpu")
    (fake_repo / ".llama-cuda-ok").write_text("")                    # stale marker from an old run
    rc, out = _run(fake_repo, display=":0")
    assert rc == 0, out
    assert "CPU-only" in out and not (fake_repo / ".llama-cuda-ok").exists()
    assert "EXEC: desktop/app.py" in out


def test_setup_reports_broken_nvidia_driver(fake_repo):
    rc, out = _run(fake_repo, smi_ok=False, display=":0", FAKE_CPU_WHEEL="cpu")
    assert rc == 0, out
    assert "Driver/library version mismatch" in out and "trying the CUDA wheel" not in out
    assert "CPU only" in out


# ---- multi-GPU VRAM query -------------------------------------------------------

def test_free_vram_reads_the_visible_gpu(monkeypatch):
    from engine import hardware
    monkeypatch.setitem(sys.modules, "pynvml", None)               # force the nvidia-smi path
    monkeypatch.setattr(hardware.shutil, "which", lambda name: "/usr/bin/nvidia-smi")
    seen = []

    def fake_run(cmd, **kw):
        seen.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="20000\n", stderr="")
    monkeypatch.setattr(hardware.subprocess, "run", fake_run)
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "1")
    assert hardware.free_vram_gb() == pytest.approx(20000 / 1024)
    assert seen[-1][1:3] == ["-i", "1"]
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "GPU-abc")
    assert hardware.primary_gpu_index() == 0


# ---- UI fixes ---------------------------------------------------------------------

def test_ui_fixes_present():
    html = open(os.path.join(REPO, "server", "static", "index.html"), encoding="utf-8").read()
    assert "label: 'Chat & analysis', roles: ['chat']" in html
    assert '<option value="cti">' in html
    assert "status('');" in html
