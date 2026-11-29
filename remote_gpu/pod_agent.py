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
import urllib.request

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


_activity = {"last": time.time(), "job_end": 0.0, "had_job": False}


def _jobs_running():
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            cmd = open("/proc/%s/cmdline" % d, "rb").read()
        except OSError:
            continue
        if b"job.sh" in cmd or b"blender_render.py" in cmd:
            return True
    return False


def _log(msg):
    with open(os.path.join(BASE, "agent.log"), "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def _self_stop(why):
    pod, key = os.environ.get("RUNPOD_POD_ID"), os.environ.get("RUNPOD_API_KEY")
    _log("auto-stop: " + why)
    if not (pod and key):
        _log("auto-stop impossible: RUNPOD_POD_ID / RUNPOD_API_KEY missing")
        return
    req = urllib.request.Request("https://api.runpod.io/v2/pods/%s/action" % pod, data=b'{"action": "stop"}',
                                 method="POST", headers={"Authorization": "Bearer " + key,
                                                         "Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:                        # noqa: BLE001 - log and try again next round
        _log("auto-stop request failed: %s" % e)


def _guard():
    while True:
        time.sleep(30)
        try:
            conf = json.load(open(os.path.join(BASE, "autostop.json")))
        except (OSError, ValueError):
            continue                               # not armed
        if not conf.get("enabled", True):
            continue
        now = time.time()
        running = _jobs_running()
        if running:
            _activity["had_job"] = True
            if now - _activity["last"] > float(conf.get("max_hours", 8)) * 3600:
                _self_stop("a job ran %.1f h with no contact" % ((now - _activity["last"]) / 3600))
            continue
        if _activity["had_job"]:
            _activity["had_job"], _activity["job_end"] = False, now
        idle_from = max(_activity["last"], _activity["job_end"])
        if now - idle_from > float(conf.get("idle_minutes", 20)) * 60:
            _self_stop("idle for %.0f min with no render running" % ((now - idle_from) / 60))
            _activity["last"] = now                 # retry in idle_minutes if the stop did not happen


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
    threading.Thread(target=_guard, daemon=True).start()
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
            _activity["last"] = time.time()
            threading.Thread(target=lambda p=path: (handle(p), busy.discard(p)), daemon=True).start()
        time.sleep(0.25)
    try:
        os.remove(os.path.join(BASE, "stop"))
    except OSError:
        pass


if __name__ == "__main__":
    main()
