"""Security enhancements: API token auth, CORS, signed downloads, path
restrictions, offline network policy and model SHA-256 integrity."""
import os
import stat
import time

import pytest
from fastapi.testclient import TestClient

from core import config, security
from core.config import settings


@pytest.fixture
def auth_on(monkeypatch):
    monkeypatch.setenv("FORTIS_AUTH", "1")
    monkeypatch.delenv("FORTIS_API_TOKEN", raising=False)
    monkeypatch.setattr(security, "_token_cache", None)
    return security.get_api_token()


@pytest.fixture
def client():
    from server.app import app
    with TestClient(app) as c:
        yield c


# ---- authentication ------------------------------------------------------------

def test_api_rejects_requests_without_token(auth_on, client):
    assert client.get("/engagements").status_code == 401
    assert client.get("/engagements", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert client.post("/chat/stream", json={"engagement_id": "x", "message": "hi"}).status_code == 401
    assert client.get("/api/security/status").status_code == 401


def test_non_ascii_token_is_401_not_500(auth_on, client):
    bad = "Bearer <舊 token>".encode("utf-8")                  # what curl sent when a placeholder was pasted
    assert client.get("/engagements", headers={"Authorization": bad}).status_code == 401
    assert client.get("/engagements", headers={"X-Fortis-Token": ("é" * 43).encode("utf-8")}).status_code == 401
    assert not security.is_authorised("GET", "/report/download/a.pdf", "exp=9999999999&sig=%E8%88%8A", {})


def test_api_accepts_valid_token(auth_on, client):
    assert client.get("/engagements", headers={"Authorization": f"Bearer {auth_on}"}).status_code == 200
    assert client.get("/engagements", headers={"X-Fortis-Token": auth_on}).status_code == 200


def test_ui_shell_and_health_are_public(auth_on, client):
    assert client.get("/").status_code == 200
    assert client.get("/ui/logo.png").status_code == 200
    assert client.get("/health").status_code == 200


def test_token_file_is_private_and_persistent(auth_on):
    path = security.token_path()
    assert os.path.exists(path) and len(auth_on) >= 32
    if os.name == "posix":
        assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
    security._token_cache = None
    assert security.get_api_token() == auth_on          # re-read from disk, not regenerated


def test_env_token_overrides_file(auth_on, monkeypatch, client):
    monkeypatch.setenv("FORTIS_API_TOKEN", "x" * 40)
    assert client.get("/engagements", headers={"Authorization": f"Bearer {auth_on}"}).status_code == 401
    assert client.get("/engagements", headers={"Authorization": "Bearer " + "x" * 40}).status_code == 200


# ---- CORS ------------------------------------------------------------------------

def test_cors_closed_for_foreign_origins(auth_on, client):
    r = client.options("/engagements", headers={"Origin": "https://evil.example",
                                                 "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in {k.lower() for k in r.headers}
    r = client.get("/engagements", headers={"Origin": "https://evil.example", "Authorization": f"Bearer {auth_on}"})
    assert "access-control-allow-origin" not in {k.lower() for k in r.headers}


def test_cors_origins_are_explicit(monkeypatch):
    monkeypatch.setenv("FORTIS_CORS_ORIGINS", "https://a.example, *, https://b.example")
    assert security.cors_origins() == ["https://a.example", "https://b.example"]   # "*" is never honoured
    monkeypatch.delenv("FORTIS_CORS_ORIGINS")
    assert security.cors_origins() == []


# ---- signed report downloads -------------------------------------------------------

def test_signed_download_links(auth_on, client):
    url = security.signed_url("/report/download/r.docx")
    path, query = url.split("?", 1)
    assert security.is_authorised("GET", path, query, {})
    assert not security.is_authorised("GET", "/report/download/other.docx", query, {})      # bound to the file
    assert not security.is_authorised("GET", path, query.replace("sig=", "sig=0"), {})
    assert not security.is_authorised("POST", path, query, {})
    expired = f"exp={int(time.time()) - 1}&sig={security._sign(path, int(time.time()) - 1)}"
    assert not security.is_authorised("GET", path, expired, {})
    with pytest.raises(ValueError):
        security.signed_url("/engagements")
    assert client.get(url).status_code == 404            # passes auth, file does not exist
    assert client.get(path).status_code == 401           # no signature, no token


def test_sign_download_endpoint(auth_on, client):
    h = {"Authorization": f"Bearer {auth_on}"}
    r = client.post("/api/sign-download", json={"path": "/report/download/a.pdf"}, headers=h)
    assert r.status_code == 200 and "sig=" in r.json()["url"]
    assert client.post("/api/sign-download", json={"path": "/engagements"}, headers=h).status_code == 400


# ---- dangerous endpoints restricted ---------------------------------------------------

def test_open_path_only_inside_reports(client, monkeypatch):
    import server.app as srv
    opened = []
    monkeypatch.setattr(srv.subprocess, "Popen", lambda args, **k: opened.append(args))
    monkeypatch.setattr(srv.sys, "platform", "linux")
    assert client.post("/api/open-path", json={"path": "/etc/passwd"}).status_code == 403
    sneaky = os.path.join(settings.report_dir, "..", "engagements.sqlite3")
    assert client.post("/api/open-path", json={"path": sneaky}).status_code == 403
    rep = os.path.join(settings.report_dir, "ok.docx")
    open(rep, "w").close()
    assert client.post("/api/open-path", json={"path": rep}).status_code == 200
    assert opened == [["xdg-open", rep]]


def test_model_select_rejects_files_outside_models_dir(client, tmp_path):
    outside = tmp_path / "evil.gguf"
    outside.write_bytes(b"x")
    assert client.post("/api/model/select", json={"path": str(outside)}).status_code == 403
    not_gguf = os.path.join(settings.models_dir, "notes.txt")
    open(not_gguf, "w").close()
    assert client.post("/api/model/select", json={"path": not_gguf}).status_code == 403


# ---- network policy ---------------------------------------------------------------

def _policy(monkeypatch, mode, cached):
    for k in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "EMBEDDING_BACKEND"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("FORTIS_OFFLINE", mode)
    monkeypatch.setattr(config, "embedding_model_cached", lambda name=None: cached)
    return config.apply_network_policy()


def test_offline_when_embedding_model_cached(monkeypatch):
    p = _policy(monkeypatch, "auto", cached=True)
    assert p["offline"] and os.environ["HF_HUB_OFFLINE"] == "1" and os.environ["TRANSFORMERS_OFFLINE"] == "1"
    assert os.environ["HF_HUB_DISABLE_TELEMETRY"] == "1"


def test_online_for_first_download_and_explicit_modes(monkeypatch):
    assert not _policy(monkeypatch, "auto", cached=False)["offline"]
    assert _policy(monkeypatch, "1", cached=False)["offline"]
    assert not _policy(monkeypatch, "0", cached=True)["offline"]


def test_embedding_cache_detection(tmp_path, monkeypatch):
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path))
    assert not config.embedding_model_cached("BAAI/bge-small-en-v1.5")
    snap = tmp_path / "models--BAAI--bge-small-en-v1.5" / "snapshots" / "abc"
    snap.mkdir(parents=True)
    (snap / "modules.json").write_text("{}")
    assert config.embedding_model_cached("BAAI/bge-small-en-v1.5")


def test_allow_network_is_temporary(monkeypatch):
    from huggingface_hub import constants
    from engine.model_manager import allow_network
    monkeypatch.setattr(constants, "HF_HUB_OFFLINE", True)
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    with allow_network():
        assert constants.HF_HUB_OFFLINE is False and os.environ["HF_HUB_OFFLINE"] == "0"
    assert constants.HF_HUB_OFFLINE is True and os.environ["HF_HUB_OFFLINE"] == "1"


# ---- model integrity -----------------------------------------------------------------

@pytest.fixture
def model_file(monkeypatch, tmp_path):
    from engine import model_integrity as mi
    monkeypatch.setattr(settings, "models_dir", str(tmp_path))
    monkeypatch.delenv("FORTIS_MODEL_VERIFY", raising=False)
    p = tmp_path / "m-Q4_K_M.gguf"
    p.write_bytes(b"GGUF" + b"a" * 1000)
    return mi, str(p)


def test_first_use_records_then_detects_tampering(model_file):
    mi, path = model_file
    assert mi.verify_before_load(path) == "first-use"
    assert mi.verify_before_load(path) == "first-use"            # fast path, unchanged
    st = os.stat(path)
    with open(path, "r+b") as f:                                 # same size, different bytes
        f.seek(10)
        f.write(b"EVIL")
    os.utime(path, (st.st_atime, st.st_mtime + 5))
    with pytest.raises(mi.ModelIntegrityError):
        mi.verify_before_load(path)


def test_strict_mode_refuses_unverified(model_file, monkeypatch):
    mi, path = model_file
    monkeypatch.setenv("FORTIS_MODEL_VERIFY", "strict")
    with pytest.raises(mi.ModelIntegrityError):
        mi.verify_before_load(path)


def test_download_verified_against_published_hash(model_file, monkeypatch):
    mi, path = model_file
    good = mi.sha256_file(path)
    monkeypatch.setattr(mi, "published_sha256", lambda repo, fn: good)
    entry = mi.verify_download(path, "org/repo", "m-Q4_K_M.gguf")
    assert entry["source"] == "huggingface-lfs" and entry["sha256"] == good
    monkeypatch.setattr(mi, "published_sha256", lambda repo, fn: "0" * 64)
    with pytest.raises(mi.ModelIntegrityError):
        mi.verify_download(path, "org/repo", "m-Q4_K_M.gguf")
    assert not os.path.exists(path)                               # tampered download deleted


def test_engine_refuses_to_load_tampered_model(model_file, monkeypatch):
    mi, path = model_file
    from engine import llama_engine
    mi.verify_before_load(path)
    with open(path, "ab") as f:
        f.write(b"x")
    monkeypatch.setattr(llama_engine, "current_model_path", lambda: path)
    monkeypatch.setitem(llama_engine._STATE, "model", None)
    with pytest.raises(mi.ModelIntegrityError):
        llama_engine._load_sync()
    assert "changed since it was verified" in llama_engine._STATE["error"]
