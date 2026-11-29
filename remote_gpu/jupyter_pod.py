"""Reach a Runpod pod through its JupyterLab HTTPS API only (no WebSocket, SSH or extra port).

Used by runpod_pod.py when the Runpod API refuses to run commands. Over plain HTTPS it uses three Jupyter REST
calls: the contents API (read/write files), POST /api/kernels (start a kernel) and DELETE /api/kernels/<id>.

  1. upload remote_gpu/pod_agent.py to /workspace/tse_agent/
  2. add a temporary kernel definition ("tse-agent-launcher") whose launcher starts the agent (detached) and then
     becomes a normal Python kernel; start it once, shut it down and delete the definition again, so the user's
     own Jupyter is left as it was (Jupyter refuses hidden paths, so ~/.ipython startup files are not an option)
  3. commands: write tse_agent/in/<id>.json, read tse_agent/out/<id>.json (same answer shape as Runpod's exec)
  4. files: staged through tse_agent/xfer (contents API upload in chunks / base64 download), checked with sha256

Address: https://<pod_id>-8888.proxy.runpod.net. Token (the pod's JUPYTER_PASSWORD): in a Claude cloud session
the network proxy adds it; on your own computer put RUNPOD_JUPYTER_TOKEN=... in keys.env (git-ignored).
"""
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

import settings

BASE = "/workspace/tse_agent"
KSPEC = "/usr/local/share/jupyter/kernels/tse-agent-launcher"
CHUNK = 8 << 20                     # upload chunk (bytes before base64)
_state = {"ready": False}


class JupyterError(Exception):
    pass


def _url(c, path):
    return "https://%s-8888.proxy.runpod.net%s" % (c["pod_id"], path)


def _req(c, method, path, body=None, timeout=120, ok404=False):
    headers = {"Content-Type": "application/json", "User-Agent": "town-story-engine"}
    tok = settings.key("RUNPOD_JUPYTER_TOKEN")
    if tok and tok != "proxy-injected":
        headers["Authorization"] = "token " + tok
    data = json.dumps(body).encode() if body is not None else None
    last = ""
    for attempt in range(6):
        r = urllib.request.Request(_url(c, path), data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(r, timeout=timeout) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            if e.code == 404 and ok404:
                return None
            txt = e.read().decode("utf8", "replace")[:300]
            last = "HTTP %d %s" % (e.code, txt)
            if e.code in (403, 401):
                raise JupyterError("JupyterLab refused the token (%d). Check the token saved for %s"
                                   % (e.code, _url(c, "")))
            if e.code in (502, 503, 504, 429):
                time.sleep(3 * (attempt + 1))
                continue
            raise JupyterError(last)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            last = str(e)
            time.sleep(3 * (attempt + 1))
    raise JupyterError("JupyterLab kept failing: " + last)


def _cpath(remote):
    return "/api/contents/" + urllib.parse.quote(remote.lstrip("/"))


def _mkdirs(c, remote_dir):
    parts = remote_dir.strip("/").split("/")
    for i in range(1, len(parts) + 1):
        p = "/" + "/".join(parts[:i])
        if _req(c, "GET", _cpath(p) + "?content=0", ok404=True) is None:
            _req(c, "PUT", _cpath(p), {"type": "directory"})


def put_text(c, remote, text, ok404=False):
    _req(c, "PUT", _cpath(remote), {"type": "file", "format": "text", "content": text}, ok404=ok404)


def get_text(c, remote):
    m = _req(c, "GET", _cpath(remote) + "?content=1&format=text&type=file", ok404=True)
    return None if m is None else m.get("content")


def delete(c, remote):
    try:
        _req(c, "DELETE", _cpath(remote), ok404=True)
    except JupyterError:
        pass


# ------------------------------------------------------------------ agent
def _raw_exec(c, argv, timeout=20, env=None, cwd=None, wait_extra=30):
    rid = "%d-%s" % (time.time() * 1000, uuid.uuid4().hex[:8])
    put_text(c, "%s/in/%s.json" % (BASE, rid), json.dumps({"argv": argv, "env": env or {}, "cwd": cwd,
                                                          "timeout": timeout}), ok404=True)   # 404 = already taken
    deadline = time.time() + timeout + wait_extra
    delay = 0.3
    while time.time() < deadline:
        txt = get_text(c, "%s/out/%s.json" % (BASE, rid))
        if txt is not None:
            delete(c, "%s/out/%s.json" % (BASE, rid))
            return json.loads(txt)
        time.sleep(delay)
        delay = min(2.0, delay * 1.5)
    delete(c, "%s/in/%s.json" % (BASE, rid))
    return None


def ensure_agent(c):
    if _state["ready"]:
        return
    _mkdirs(c, BASE + "/in")
    _mkdirs(c, BASE + "/out")
    here = os.path.dirname(os.path.abspath(__file__))
    mine = open(os.path.join(here, "pod_agent.py"), encoding="utf8").read()
    theirs = get_text(c, BASE + "/pod_agent.py")
    if theirs == mine and get_text(c, BASE + "/alive") is not None:
        r = _raw_exec(c, ["true"], timeout=5, wait_extra=8)
        if r is not None:
            _state["ready"] = True
            return
    if theirs is not None and theirs != mine:          # newer helper: ask the running one to stop first
        put_text(c, BASE + "/stop", "1")
        for _ in range(20):
            if get_text(c, BASE + "/stop") is None:
                break
            time.sleep(0.5)
        delete(c, BASE + "/stop")
    # (re)start: upload the agent and a launcher, add a temporary kernel definition, start it once
    put_text(c, BASE + "/pod_agent.py", mine)
    put_text(c, BASE + "/launch.py", """# temporary kernel launcher written by town-story-engine (remote_gpu/jupyter_pod.py)
import os, subprocess, sys
b = %r
subprocess.Popen([sys.executable, b + "/pod_agent.py", b], stdin=subprocess.DEVNULL,
                 stdout=open(b + "/agent.log", "ab"), stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
os.execv(sys.executable, [sys.executable, "-m", "ipykernel_launcher", "-f", sys.argv[1]])
""" % BASE)
    specs = _req(c, "GET", "/api/kernelspecs") or {}
    py = ((specs.get("kernelspecs") or {}).get("python3") or {}).get("spec", {}).get("argv", ["python3"])[0]
    _mkdirs(c, KSPEC)
    put_text(c, KSPEC + "/kernel.json", json.dumps({"argv": [py, BASE + "/launch.py", "{connection_file}"],
                                                    "display_name": "town-story-engine helper (temporary)",
                                                    "language": "python"}))
    k = None
    try:
        k = _req(c, "POST", "/api/kernels", {"name": "tse-agent-launcher"})
        r = None
        for _ in range(8):
            r = _raw_exec(c, ["true"], timeout=5, wait_extra=5)
            if r is not None:
                break
    finally:
        if k and k.get("id"):
            try:
                _req(c, "DELETE", "/api/kernels/" + k["id"], ok404=True)
            except JupyterError:
                pass
        delete(c, KSPEC + "/kernel.json")
        delete(c, KSPEC)
    if r is None:
        log = get_text(c, BASE + "/agent.log") or "(no agent log)"
        raise JupyterError("the helper did not start on the pod: " + log[-600:])
    _state["ready"] = True


def exec_(c, argv, timeout=20, env=None, cwd=None):
    ensure_agent(c)
    r = _raw_exec(c, argv, timeout=timeout, env=env, cwd=cwd)
    if r is None:
        _state["ready"] = False
        raise JupyterError("no answer from the helper on the pod (is the pod running?)")
    return r


# ------------------------------------------------------------------ files
def put_bytes(c, raw, remote):
    ensure_agent(c)
    _mkdirs(c, BASE + "/xfer")
    tmp = "%s/xfer/%s.up" % (BASE, uuid.uuid4().hex)
    path = _cpath(tmp)
    n = max(1, (len(raw) + CHUNK - 1) // CHUNK)
    for k in range(n):
        piece = base64.b64encode(raw[k * CHUNK:(k + 1) * CHUNK]).decode()
        body = {"type": "file", "format": "base64", "content": piece}
        if n > 1:
            body["chunk"] = -1 if k == n - 1 else k + 1
        _req(c, "PUT", path, body, timeout=300)
        if n > 2:
            print("\r  uploading %s: %d/%d" % (os.path.basename(remote), k + 1, n), end="", flush=True)
    if n > 2:
        print()
    r = exec_(c, ["bash", "-c", 'sha256sum "$1" | cut -c1-64', "x", tmp])
    if (r.get("stdout") or "").strip() != hashlib.sha256(raw).hexdigest():
        raise JupyterError("upload of %s was damaged on the way (checksum differs)" % remote)
    r = exec_(c, ["bash", "-c", 'mkdir -p "$(dirname "$2")" && mv -f "$1" "$2"', "x", tmp, remote])
    if r.get("exitCode") != 0:
        raise JupyterError("could not place %s on the pod: %s" % (remote, r.get("stderr", "")[-300:]))


def get_bytes(c, remote, label=None):
    ensure_agent(c)
    r = exec_(c, ["bash", "-c", 'stat -c %s "$1" && sha256sum "$1" | cut -c1-64', "x", remote])
    if r.get("exitCode") != 0:
        raise JupyterError("cannot read %s on the pod: %s" % (remote, r.get("stderr", "")[-300:]))
    size, sha = r["stdout"].split()[:2]
    size = int(size)
    d = "%s/xfer/%s.down" % (BASE, uuid.uuid4().hex)
    exec_(c, ["bash", "-c", 'mkdir -p "$2" && split -b 32M -d -a 3 "$1" "$2/p"', "x", remote, d], timeout=60)
    ls = exec_(c, ["bash", "-c", 'ls "$1"', "x", d])["stdout"].split()
    parts = ["%s/%s" % (d, p) for p in sorted(ls)]
    data = b""
    for i, p in enumerate(parts):
        m = _req(c, "GET", _cpath(p) + "?content=1&format=base64&type=file", timeout=300)
        data += base64.b64decode(m["content"])
        if len(parts) > 1:
            print("\r  downloading %s: %d/%d" % (label or os.path.basename(remote), i + 1, len(parts)), end="",
                  flush=True)
    if len(parts) > 1:
        print()
    exec_(c, ["rm", "-rf", d])
    if hashlib.sha256(data).hexdigest() != sha:
        raise JupyterError("download of %s was damaged on the way (checksum differs)" % remote)
    return data
