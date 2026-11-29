"""A tiny file-queue command runner for a pod that is reachable only through JupyterLab's HTTPS API.

The client (remote_gpu/jupyter_pod.py) writes a request with Jupyter's contents API and reads the answer back the
same way, so no WebSocket, SSH or open port is needed:

    <base>/in/<id>.json    {"argv": [...], "env": {...}, "cwd": "/workspace", "timeout": 20}
    <base>/out/<id>.json   {"stdout": "...", "stderr": "...", "exitCode": 0, "timedOut": false, "truncated": false,
                            "durationMs": 12}

Like Runpod's exec API, a command still running at its timeout is reported with timedOut=true and keeps running.
Started once, detached, by a one-shot IPython startup file when the client starts a kernel. Only stdlib.
Stop it by creating <base>/stop. Heartbeat: <base>/alive (unix time).
"""
import glob
import json
import os
import subprocess
import sys
import threading
import time

BASE = sys.argv[1] if len(sys.argv) > 1 else "/workspace/tse_agent"
CAP = 4 << 20                      # stdout / stderr kept per command
for d in ("in", "out", "tmp"):
    os.makedirs(os.path.join(BASE, d), exist_ok=True)


def _write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, path)


def _read_cap(path):
    try:
        with open(path, "rb") as f:
            data = f.read(CAP + 1)
    except OSError:
        return "", False
    return data[:CAP].decode("utf8", "replace"), len(data) > CAP


def handle(path):
    rid = os.path.basename(path)[:-5]
    try:
        with open(path) as f:
            req = json.load(f)
    except (OSError, ValueError):
        return
    try:
        os.remove(path)
    except OSError:
        return                                   # another thread took it
    t0 = time.time()
    env = dict(os.environ)
    env.update({str(k): str(v) for k, v in (req.get("env") or {}).items()})
    o, e = os.path.join(BASE, "tmp", rid + ".out"), os.path.join(BASE, "tmp", rid + ".err")
    res = {"exitCode": None, "timedOut": False}
    problem = ""
    try:
        with open(o, "wb") as fo, open(e, "wb") as fe:
            p = subprocess.Popen(req["argv"], cwd=req.get("cwd") or None, env=env, stdout=fo, stderr=fe,
                                 stdin=subprocess.DEVNULL, start_new_session=True)
            try:
                res["exitCode"] = p.wait(timeout=float(req.get("timeout", 20)))
            except subprocess.TimeoutExpired:
                res["timedOut"] = True            # stop waiting, leave it running
    except Exception as ex:                       # e.g. program not found
        res["exitCode"], problem = 127, "pod_agent: %s\n" % ex
    out, t1 = _read_cap(o)
    err, t2 = _read_cap(e)
    res.update(stdout=out, stderr=problem + err, truncated=t1 or t2, durationMs=int((time.time() - t0) * 1000))
    if not res["timedOut"]:
        for f in (o, e):
            try:
                os.remove(f)
            except OSError:
                pass
    _write(os.path.join(BASE, "out", rid + ".json"), res)


def main():
    pidf = os.path.join(BASE, "agent.pid")
    try:
        old = int(open(pidf).read().strip())
        if old != os.getpid() and os.path.exists("/proc/%d" % old):
            cmd = open("/proc/%d/cmdline" % old, "rb").read()
            if b"pod_agent.py" in cmd:
                return                            # already running
    except (OSError, ValueError):
        pass
    open(pidf, "w").write(str(os.getpid()))
    busy = set()
    last_beat = 0.0
    while not os.path.exists(os.path.join(BASE, "stop")):
        now = time.time()
        if now - last_beat > 2:
            with open(os.path.join(BASE, "alive"), "w") as f:
                f.write("%d" % now)
            last_beat = now
        for path in sorted(glob.glob(os.path.join(BASE, "in", "*.json"))):
            if path in busy:
                continue
            try:
                if now - os.path.getmtime(path) < 0.5:   # let Jupyter finish its save (it reads the file back)
                    continue
            except OSError:
                continue
            busy.add(path)
            threading.Thread(target=lambda p=path: (handle(p), busy.discard(p)), daemon=True).start()
        time.sleep(0.25)
    try:
        os.remove(os.path.join(BASE, "stop"))
    except OSError:
        pass


if __name__ == "__main__":
    main()
