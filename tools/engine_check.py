#!/usr/bin/env python3
"""Verify the installed llama-cpp-python engine in a child process.

Problems this catches (all seen while deploying Fortis on a Dell R730 with two
Tesla P40s, Dec 2026):
  * the prebuilt CUDA wheel used CPU instructions the Xeon lacks, so the first
    real call died with "Illegal instruction" (SIGILL) - yet `import llama_cpp`
    and all 239 stubbed tests passed;
  * an NVIDIA driver/library version mismatch made `nvidia-smi` fail, so setup
    silently installed the CPU wheel;
  * the .llama-cuda-ok marker was written even when the wheel had no CUDA.

Running the probe in a child process means a crash is reported instead of
killing the setup script.

Exit codes (used by setup.sh):
  0  engine OK, GPU offload supported
  10 engine OK, CPU only
  20 llama_cpp not installed / import error
  30 engine crashed (killed by a signal, e.g. SIGILL)
"""
from __future__ import annotations

import json
import signal
import subprocess
import sys

PROBE = ("import llama_cpp, json; "
         "print(json.dumps({'version': llama_cpp.__version__, "
         "'gpu_offload': bool(llama_cpp.llama_supports_gpu_offload())}))")

OK_GPU, OK_CPU, MISSING, CRASHED = 0, 10, 20, 30


def probe(python: str = sys.executable, code: str = PROBE, timeout: int = 120) -> dict:
    try:
        r = subprocess.run([python, "-c", code], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"status": CRASHED, "detail": f"probe timed out after {timeout}s"}
    if r.returncode < 0 or r.returncode >= 128:
        signum = -r.returncode if r.returncode < 0 else r.returncode - 128
        try:
            name = signal.Signals(signum).name
        except ValueError:
            name = f"signal {signum}"
        hint = (" - the wheel uses CPU instructions this processor lacks; build from source "
                "(GGML_NATIVE=on)") if name == "SIGILL" else ""
        return {"status": CRASHED, "detail": f"engine crashed with {name}{hint}"}
    if r.returncode != 0:
        last = (r.stderr.strip().splitlines() or ["import failed"])[-1]
        return {"status": MISSING, "detail": last}
    try:
        info = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"status": MISSING, "detail": "unexpected probe output"}
    info["status"] = OK_GPU if info.get("gpu_offload") else OK_CPU
    info["detail"] = f"llama-cpp-python {info.get('version')} - " + (
        "GPU offload available" if info["gpu_offload"] else "CPU only")
    return info


def main(argv=None) -> int:
    python = (argv or sys.argv[1:] or [sys.executable])[0]
    res = probe(python)
    print(res["detail"])
    return res["status"]


if __name__ == "__main__":
    sys.exit(main())
