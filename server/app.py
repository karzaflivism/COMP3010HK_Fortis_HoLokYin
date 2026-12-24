"""
Fortis Desktop server: the core FastAPI app (engagements, upload, chat,
report) plus a small /api layer for the UI (slash commands, model
management, report saving), and the static chat UI itself.

Run headless with:  python -m server.app --port 8757
(the desktop launcher in desktop/app.py imports create_server instead).
"""
import argparse
import os
import urllib.parse
import subprocess
import sys
import threading
import webbrowser

from fastapi import APIRouter, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from core.config import settings
from core.security import auth_enabled, cors_origins, get_api_token, signed_url, within
from core.main import app as core_app  # FastAPI app with all core routers
import engine
import engine.llama_engine
import engine.model_manager as model_manager
from engine.hardware import detect, suggest_tier, can_use_cuda, suggest_tiers
from server.orchestration import Orchestrator

PORT = int(os.getenv("FORTIS_PORT", "8757"))

orch = Orchestrator()

api = APIRouter(prefix="/api")


# ---- UI helpers --------------------------------------------------------------

class CommandRequest(BaseModel):
    text: str


@api.post("/command")
async def command(req: CommandRequest):
    """Slash-command passthrough from the UI (also usable headless)."""
    reply = orch.handle_command(req.text)
    if reply is None:
        raise HTTPException(400, "Not a recognized command. Try /engagements, /new-engagement, /use, /whoami, /close-engagement.")
    return {"text": reply}


# ---- security ---------------------------------------------------------------------

class SignRequest(BaseModel):
    path: str


@api.post("/sign-download")
async def sign_download(req: SignRequest):
    """Short-lived signed link for a report download that leaves the app (system
    browser cannot send the API token header)."""
    try:
        return {"url": signed_url(req.path)}
    except ValueError as e:
        raise HTTPException(400, str(e))


@api.get("/security/status")
async def security_status():
    from core.config import NETWORK_POLICY
    from engine.model_integrity import load_manifest

    return {
        "auth": auth_enabled(),
        "cors_origins": cors_origins(),
        "network": dict(NETWORK_POLICY),
        "hf_hub_offline": os.environ.get("HF_HUB_OFFLINE") == "1",
        "model_verify_mode": os.getenv("FORTIS_MODEL_VERIFY", "tofu"),
        "models": {k: {"source": v.get("source"), "sha256": v.get("sha256")} for k, v in load_manifest().items()},
    }


# ---- model management ---------------------------------------------------------

@api.get("/frameworks/status")
async def frameworks_status():
    """What reference data the RUNNING process uses: entries and version per
    framework as loaded by framework_lookup, plus the corpus fingerprint that
    was last seeded into the vector store. Lets the eval harness verify that a
    corpus update is actually live before measuring it."""
    from core import framework_lookup
    from core.frameworks import _load_state

    seeded = _load_state()
    return {
        fw: {"entries": len(entries), "version": framework_lookup._version(fw), "seeded_sha256": seeded.get(fw)}
        for fw, entries in framework_lookup.corpus().items()
    }


@api.get("/model/status")
async def model_status():
    hw = detect()
    warning = await engine.check_model_available()
    hardware_info = engine.llama_engine.hardware_status(hw)
    hardware_info["can_cuda"] = can_use_cuda()
    return {
        "hardware": hardware_info,
        "suggested_tier": suggest_tier(hw),
        "suggested_tiers": suggest_tiers(hw),
        "tiers": model_manager.tier_status(),
        "active_model": model_manager.current_selection(),
        "loaded": engine.llama_engine._STATE["model"] is not None,
        "load_error": engine.llama_engine._STATE["error"],
        "warning": warning,
    }


class TierRequest(BaseModel):
    tier: str


@api.post("/model/download/{tier}")
async def model_download(tier: str):
    if tier not in model_manager.TIERS:
        raise HTTPException(400, f"Unknown tier '{tier}'")
    # already downloaded? just select it
    for m in model_manager.list_local_models():
        if f"-{tier}-" in m["name"] or f"-{tier}." in m["name"]:
            model_manager.set_selection(m["path"])
            return {"status": "already_downloaded", "path": m["path"]}
    prog = model_manager.download_progress()
    if not prog["done"] and prog["tier"] == tier:
        return {"status": "in_progress"}
    threading.Thread(target=_download_worker, args=(tier,), daemon=True).start()
    return {"status": "started"}


def _download_worker(tier: str):
    try:
        model_manager.download_tier(tier)
    except Exception as e:
        print(f"[model download] failed: {e}", file=sys.stderr)


@api.get("/model/download/progress")
async def model_download_progress():
    return model_manager.download_progress()


@api.get("/report/progress")
async def report_progress():
    from core import progress
    return progress.snapshot()


class SelectRequest(BaseModel):
    tier: str = ""
    path: str = ""


@api.post("/model/select")
async def model_select(req: SelectRequest):
    if req.tier:
        for m in model_manager.list_local_models():
            name_lower = m["name"].lower()
            if req.tier in model_manager.TIERS:
                match_patterns = model_manager.TIERS[req.tier].get("match", [f"-{req.tier}-", f"-{req.tier}."])
                if any(p in name_lower for p in match_patterns):
                    req.path = m["path"]
                    break
            elif f"-{req.tier}-" in name_lower or f"-{req.tier}." in name_lower:
                req.path = m["path"]
                break
        else:
            raise HTTPException(404, f"Tier '{req.tier}' is not downloaded yet.")
    if not req.path or not os.path.isfile(req.path):
        raise HTTPException(404, "Model file not found.")
    if not req.path.lower().endswith(".gguf") or not within(req.path, settings.models_dir):
        raise HTTPException(403, "Only .gguf files inside the Fortis models folder can be selected.")
    basename = os.path.basename(req.path).lower()
    for tier_id, info in model_manager.TIERS.items():
        if "match" in info and any(m in basename for m in info["match"]):
            if "n_ctx" in info:
                settings.n_ctx = info["n_ctx"]
            break
    model_manager.set_selection(req.path)
    engine.llama_engine.unload()
    return {"status": "selected", "path": req.path, "n_ctx": settings.n_ctx}


# ---- reports -------------------------------------------------------------------

@api.post("/report/save")
async def report_save(req: dict):
    engagement_id = req.get("engagement_id", "")
    fmt = req.get("format", "docx")
    focus = req.get("focus_instructions", "")
    allow_stub = bool(req.get("allow_stub", False))
    result = orch.generate_report_download(
        engagement_id, fmt, focus, allow_stub=allow_stub, enforce_stub_gate=True
    )
    if "error" in result:
        raise HTTPException(result.get("status", 400), result["error"])
    return result


class OpenExternalRequest(BaseModel):
    url: str


@api.post("/open-external")
async def open_external(req: OpenExternalRequest):
    url = req.url.strip()
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        raise HTTPException(400, "URL must be a valid http:// or https:// URL")
    threading.Thread(target=lambda: webbrowser.open(url), daemon=True).start()
    return {"status": "opened", "url": url}


@api.post("/open-path")
async def open_path(req: dict):
    path = req.get("path", "")
    # Only generated reports may be opened. Before, ANY existing path was handed to
    # the OS (os.startfile / xdg-open) - with no auth and CORS "*", a web page could
    # make the user's machine open an arbitrary local file or program.
    if not path or not within(path, settings.report_dir):
        raise HTTPException(403, "Only files in the Fortis reports folder can be opened.")
    if not os.path.exists(path):
        raise HTTPException(404, "Path not found")
    try:
        if sys.platform == "win32":
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
        return {"status": "opened"}
    except Exception as e:
        raise HTTPException(500, str(e))


@api.post("/reports/open-folder")
async def open_reports_folder():
    try:
        if sys.platform == "win32":
            os.startfile(os.path.normpath(settings.report_dir))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", settings.report_dir])
        else:
            subprocess.Popen(["xdg-open", settings.report_dir])
    except Exception as e:
        raise HTTPException(500, str(e))
    return {"path": settings.report_dir}


# ---- wiring ---------------------------------------------------------------------

app = core_app
app.include_router(api)

_STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(_STATIC_DIR):
    app.mount("/ui", StaticFiles(directory=_STATIC_DIR, html=True), name="ui")


@app.get("/")
async def index():
    return FileResponse(os.path.join(_STATIC_DIR, "index.html"))


def create_server(host: str = "127.0.0.1", port: int = PORT):
    import uvicorn
    config = uvicorn.Config(app, host=host, port=port, log_level="warning")
    return uvicorn.Server(config)


def lan_address() -> str:
    """Primary LAN IP (UDP connect sends no packets; it only picks a route)."""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def access_url(host: str, port: int) -> str:
    shown = lan_address() if host in ("0.0.0.0", "::", "") else host
    url = f"http://{shown}:{port}/"
    return url + f"#token={get_api_token()}" if auth_enabled() else url


def main():
    parser = argparse.ArgumentParser(description="Fortis desktop server (headless)")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()

    from core.config import NETWORK_POLICY

    print(f"Fortis: open {access_url(args.host, args.port)}", flush=True)
    if auth_enabled():
        print(f"        (API token stored in {__import__('core.security', fromlist=['x']).token_path()};"
              " scripts send it as 'Authorization: Bearer <token>')", flush=True)
    else:
        print("        WARNING: FORTIS_AUTH=0 - the API is unauthenticated.", flush=True)
    print(f"        Hugging Face network access: {'OFF' if NETWORK_POLICY['offline'] else 'ON'} "
          f"({NETWORK_POLICY['reason']})", flush=True)
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print(f"        Listening on {args.host}: reachable from the network - keep the token secret "
              "or use an SSH tunnel instead.", flush=True)

    import uvicorn
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
