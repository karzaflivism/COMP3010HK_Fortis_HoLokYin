#!/usr/bin/env bash
# Fortis Desktop setup (macOS / Linux)
# Usage:  bash setup.sh
set -euo pipefail

echo ""
echo "  Fortis - Cybersecurity Advisor : setup"
echo "  ----------------------------------------"

# 1. Python check
PY=""
for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1; then
        v="$("$c" --version 2>&1 | grep -oE 'Python 3\.[0-9]+' || true)"
        if [ -n "$v" ]; then PY="$c"; break; fi
    fi
done
if [ -z "$PY" ]; then
    echo "  [X] Python 3 not found. Install python3 (https://www.python.org/downloads/)"
    echo "      or via brew: brew install python"
    exit 1
fi
echo "  [ok] $("$PY" --version)"

# 2. venv
cd "$(dirname "$0")"
if [ ! -x ".venv/bin/python" ]; then
    echo "  [..] Creating virtual environment (one-time)..."
    "$PY" -m venv .venv
fi
echo "  [ok] Virtual environment ready"
VPY=".venv/bin/python"

# 3. dependencies
if ! "$VPY" -c "import fastapi, chromadb, fitz, docx, pptx, openpyxl, reportlab, huggingface_hub, uvicorn, multipart, rank_bm25, matplotlib, webview, pytest" >/dev/null 2>&1; then
    echo "  [..] Installing dependencies (first run only, ~5 min)..."
    "$VPY" -m pip install --disable-pip-version-check -r requirements-dev.txt || {
        echo "  [X] Dependency install failed - check internet connection"
        exit 1
    }
    echo "  [ok] Dependencies installed"
else
    echo "  [ok] Dependencies present"
fi

# 4. llama-cpp-python
#    Prebuilt wheels first (llama.cpp wheel indexes; PyPI only has the sdist).
#    Every install is verified by tools/engine_check.py in a CHILD process, so a
#    wheel that crashes (e.g. "Illegal instruction" on CPUs without the expected
#    instruction set) is detected here instead of on the first chat message.
#    The CUDA marker is written only when GPU offload is actually available.
MARKER="$(pwd)/.llama-cuda-ok"
CHECK=(env PYTHONPATH="$(pwd)" "$VPY" tools/engine_check.py "$VPY")

GPU_OK=0
if command -v nvidia-smi >/dev/null 2>&1; then
    if SMI_ERR="$(nvidia-smi -L 2>&1)"; then
        GPU_OK=1
    else
        echo "  [!] nvidia-smi is installed but failed: $(echo "$SMI_ERR" | head -n 1)"
        echo "      The GPU cannot be used right now (a driver/library version mismatch after a"
        echo "      driver update needs a reboot or module reload). Continuing without CUDA."
    fi
fi

engine_status() { "${CHECK[@]}" >/tmp/fortis_engine_check.$$ 2>&1; local rc=$?; ENGINE_MSG="$(tail -n 1 /tmp/fortis_engine_check.$$)"; rm -f /tmp/fortis_engine_check.$$; return $rc; }

build_from_source() {
    if ! command -v cmake >/dev/null 2>&1 || ! command -v c++ >/dev/null 2>&1; then
        echo "  [X] Cannot build llama.cpp from source: install cmake and a C++ compiler (build-essential)."
        return 1
    fi
    local args="-DGGML_NATIVE=on"
    if [ "$GPU_OK" = "1" ]; then
        command -v nvcc >/dev/null 2>&1 || { [ -x /usr/local/cuda/bin/nvcc ] && export PATH="/usr/local/cuda/bin:$PATH"; }
        if command -v nvcc >/dev/null 2>&1; then
            args="-DGGML_CUDA=on -DGGML_NATIVE=on -DCMAKE_CUDA_ARCHITECTURES=native"
        else
            echo "       (no nvcc found - building a CPU-only engine)"
        fi
    fi
    echo "  [..] Building llama-cpp-python from source for this machine ($args) - this can take 10-15 min..."
    "$VPY" -m pip uninstall --disable-pip-version-check --yes llama_cpp_python >/dev/null 2>&1 || true
    CMAKE_ARGS="$args" FORCE_CMAKE=1 "$VPY" -m pip install --disable-pip-version-check --no-cache-dir \
        --no-binary llama-cpp-python llama-cpp-python
}

try_wheel() {  # $1 = index suffix (cu124 / cpu)
    "$VPY" -m pip uninstall --disable-pip-version-check --yes llama_cpp_python >/dev/null 2>&1 || true
    "$VPY" -m pip install --disable-pip-version-check --quiet --only-binary :all: \
        llama-cpp-python --extra-index-url "https://abetlen.github.io/llama-cpp-python/whl/$1" || return 1
    engine_status; local rc=$?
    echo "       $ENGINE_MSG"
    [ "$rc" = "0" ] || [ "$rc" = "10" ]
}

if engine_status; then RC=0; else RC=$?; fi
if [ "$RC" = "20" ]; then
    echo "  [..] Installing the local AI engine (llama.cpp)..."
    OK=0
    if [ "$GPU_OK" = "1" ]; then
        echo "       NVIDIA GPU detected - trying the CUDA wheel first..."
        try_wheel cu124 && OK=1
    fi
    if [ "$OK" = "0" ]; then
        echo "       Trying the prebuilt CPU wheel..."
        try_wheel cpu && OK=1
    fi
    if [ "$OK" = "0" ]; then
        build_from_source || { echo "  [X] No working llama-cpp-python engine for this system."; exit 1; }
    fi
elif [ "$RC" = "30" ]; then
    echo "  [!] Installed AI engine is broken: $ENGINE_MSG"
    build_from_source || exit 1
fi

if engine_status; then RC=0; else RC=$?; fi
case "$RC" in
    0)  echo "  [ok] AI engine: $ENGINE_MSG"; touch "$MARKER" ;;
    10) echo "  [ok] AI engine: $ENGINE_MSG"; rm -f "$MARKER"
        if [ "$GPU_OK" = "1" ]; then
            echo "  [!] An NVIDIA GPU is available but this engine is CPU-only. For GPU speed, rebuild:"
            echo "      FORTIS_REBUILD_ENGINE=1 bash setup.sh"
        fi ;;
    *)  echo "  [X] AI engine check failed: $ENGINE_MSG"; rm -f "$MARKER"; exit 1 ;;
esac
if [ "${FORTIS_REBUILD_ENGINE:-0}" = "1" ] && [ "$RC" = "10" ]; then
    build_from_source && { engine_status && touch "$MARKER"; echo "  [ok] AI engine: $ENGINE_MSG"; }
fi

# 5. offline self-test
echo "  [..] Running offline sanity tests..."
EMBEDDING_BACKEND=hash-stub "$VPY" -m pytest desktop/tests/ -q --no-header | tail -n 15 || {
    echo "  [X] Self-test failed - see output above"
    exit 1
}
echo "  [ok] Self-tests passed"

echo ""
echo "  Setup complete. Starting Fortis..."
echo "  (First chat message downloads the AI model - about 3.4 GB, one time.)"
echo ""
# Headless Linux (SSH session, server without a desktop): the pywebview window
# cannot open and the browser fallback fails as root, so start the web server
# directly. Bound to localhost - reach it through an SSH tunnel:
#   ssh -L 8757:127.0.0.1:8757 <user>@<server>   then open http://127.0.0.1:8757
if [ "$(uname -s)" = "Linux" ] && { [ "${FORTIS_HEADLESS:-0}" = "1" ] || { [ -z "${DISPLAY:-}" ] && [ -z "${WAYLAND_DISPLAY:-}" ]; }; }; then
    echo "  No graphical display detected - starting the headless web server on http://127.0.0.1:8757"
    echo "  From another machine: ssh -L 8757:127.0.0.1:8757 $(whoami)@$(hostname)  then open http://127.0.0.1:8757"
    exec "$VPY" -m server.app --host 127.0.0.1 --port 8757
fi
exec "$VPY" desktop/app.py
