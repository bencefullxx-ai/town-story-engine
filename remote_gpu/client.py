"""Draw the frames on a GPU server over SSH (RunPod, or any Linux machine with an NVIDIA card).

Planning, baking, captions, sound and the final MP4 still happen on this computer. Only the slow part, Blender
drawing the frames, runs on the server: each segment's bake.json goes up, its PNG frames come back.

    python make_video.py gpu keygen            make the SSH key (once) and print the PUBLIC key for RunPod
    python make_video.py gpu connect ssh root@1.2.3.4 -p 40123
                                               save the server (RunPod: Connect -> "SSH over exposed TCP")
    python make_video.py gpu setup             install Blender on the server, copy the project, test the GPU
    python make_video.py gpu test              can we log in? which GPU?
    python make_video.py gpu check             does Blender really draw on the GPU? picks EEVEE, else Cycles
    python make_video.py gpu sync              copy changed code / assets / characters to the server
    python make_video.py gpu status            settings, GPU load, jobs on the server
    python make_video.py gpu clean             delete finished job folders on the server
    python make_video.py final <name> --gpu    render a video on the server ("use": true makes that the default;
                                               --local forces this computer)

settings.json:
    "remote_gpu": {"host": "1.2.3.4", "port": 40123, "user": "root", "key": "~/.ssh/runpod_ed25519",
                   "dir": "/workspace/town-story-engine", "blender": "/workspace/blender/current/blender",
                   "jobs": 3, "engine": "auto", "use": false}

engine: auto = what `gpu check` found (EEVEE on the card if the server has NVIDIA graphics libraries, else Cycles
with OptiX/CUDA), or force "eevee" / "cycles". Only the PUBLIC key is ever shown; the private key stays in ~/.ssh
on this computer and is never copied into the project folder or to the server.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import settings  # noqa: E402

DEFAULTS = {"host": "", "port": 22, "user": "root", "key": "~/.ssh/runpod_ed25519",
            "dir": "/workspace/town-story-engine", "blender": "/workspace/blender/current/blender",
            "blender_version": "5.2.5", "jobs": 3, "engine": "auto", "use": False}
SYNC = ["assets", "blender", "bounce", "remote_gpu", "settings.py"]      # what Blender needs on the server
SKIP_DIRS = {"clips", "out", "__pycache__", ".git", ".ipynb_checkpoints"}
SKIP_EXT = (".pyc", ".log")
KNOWN_HOSTS = os.path.join(os.path.expanduser("~"), ".ssh", "tse_known_hosts")
q = shlex.quote


class RemoteError(Exception):
    pass


# ------------------------------------------------------------------ settings
def cfg():
    c = dict(DEFAULTS)
    c.update(settings.load().get("remote_gpu") or {})
    c["port"] = int(c.get("port") or 22)
    return c


def enabled():
    """Should frames be drawn on the GPU server? TSE_RENDER=remote|local wins, then settings "use"."""
    v = os.environ.get("TSE_RENDER", "")
    if v in ("remote", "local"):
        return v == "remote"
    return bool(cfg().get("use"))


def _save(**fields):
    """Write fields into settings.json "remote_gpu", keeping everything else in the file as it is."""
    mine = {}
    if os.path.exists(settings.SETTINGS):
        mine = json.load(open(settings.SETTINGS, encoding="utf8"))
    rg = dict(mine.get("remote_gpu") or {})
    rg.update(fields)
    mine["remote_gpu"] = rg
    with open(settings.SETTINGS, "w", encoding="utf8") as f:
        json.dump(mine, f, indent=2)
        f.write("\n")


# ------------------------------------------------------------------ ssh
def _ssh(c):
    if not c.get("host"):
        raise RemoteError("no GPU server saved yet. Run:  python make_video.py gpu connect ssh root@IP -p PORT")
    if not shutil.which("ssh"):
        raise RemoteError("the ssh program is missing (Windows 10/11: Settings -> Apps -> Optional features -> "
                          "OpenSSH Client; Linux: apt install openssh-client)")
    key = os.path.expanduser(c["key"])
    if not os.path.exists(key):
        raise RemoteError("the SSH key %s is missing. Run:  python make_video.py gpu keygen" % key)
    os.makedirs(os.path.dirname(KNOWN_HOSTS), exist_ok=True)
    return ["ssh", "-i", key, "-p", str(c["port"]), "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=accept-new", "-o", "UserKnownHostsFile=" + KNOWN_HOSTS,
            "-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=20", "-o", "ServerAliveCountMax=6",
            "-o", "LogLevel=ERROR", "%s@%s" % (c["user"], c["host"])]


def _explain(err):
    e = err.lower()
    if "permission denied" in e:
        return ("the server refused the key. Add the public key (python make_video.py gpu keygen) to RunPod and "
                "restart the pod, or append it to ~/.ssh/authorized_keys on the server")
    if "connection refused" in e or "no route" in e or "timed out" in e:
        return "the server did not answer on that address/port (is the pod running? did its IP or port change?)"
    if "could not resolve" in e or "name or service" in e:
        return "the server name could not be looked up (check the host in settings.json)"
    if "host key verification failed" in e or "remote host identification has changed" in e:
        return ("the server's identity changed (a new pod on an old address). Delete its line from %s and try "
                "again" % KNOWN_HOSTS)
    return err.strip()[-600:] or "ssh failed"


def run(c, remote, data=None, check=True, timeout=None, live=False):
    """Run a shell command on the server. Returns (exit code, stdout text, stderr text)."""
    if live:
        r = subprocess.run(_ssh(c) + [remote], input=data, timeout=timeout)
        out, err = "", ""
    else:
        r = subprocess.run(_ssh(c) + [remote], input=data, capture_output=True, timeout=timeout)
        out, err = r.stdout.decode("utf8", "replace"), r.stderr.decode("utf8", "replace")
    if check and r.returncode != 0:
        raise RemoteError(_explain(err) if r.returncode == 255 else
                          "command failed on the server (exit %d): %s" % (r.returncode, (err or out)[-800:]))
    return r.returncode, out, err


def _put(c, items, dest):
    """Stream local files to the server as a tar: items = [(local path, path inside dest), ...]."""
    p = subprocess.Popen(_ssh(c) + ["mkdir -p %s && tar --no-same-owner -xf - -C %s" % (q(dest), q(dest))],
                         stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=p.stdin, mode="w|") as tf:
            for lp, arc in items:
                tf.add(lp, arcname=arc, recursive=False)
        p.stdin.close()
    except BrokenPipeError:
        pass
    err = p.stderr.read().decode("utf8", "replace")
    if p.wait() != 0:
        raise RemoteError("upload failed: " + _explain(err))


def _get_frames(c, src, dest):
    """Stream the PNG frames of a server folder into dest. Only plain file names like 0001.png are accepted."""
    os.makedirs(dest, exist_ok=True)
    p = subprocess.Popen(_ssh(c) + ["tar -cf - -C %s ." % q(src)], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    n = 0
    with tarfile.open(fileobj=p.stdout, mode="r|") as tf:
        for m in tf:
            name = os.path.basename(m.name)
            if not m.isfile() or not re.fullmatch(r"[A-Za-z0-9_.-]+\.png", name):
                continue
            with open(os.path.join(dest, name), "wb") as o:
                shutil.copyfileobj(tf.extractfile(m), o)
            n += 1
    err = p.stderr.read().decode("utf8", "replace")
    if p.wait() != 0:
        raise RemoteError("download failed: " + _explain(err))
    return n


# ------------------------------------------------------------------ project sync
_MANIFEST_PY = r'''
import json, os, sys
root, tops, skip = sys.argv[1], sys.argv[2:], set(%r)
out = {}
for t in tops:
    p = os.path.join(root, t)
    if os.path.isfile(p):
        st = os.stat(p)
        out[t] = [st.st_size, int(st.st_mtime)]
        continue
    for d, dirs, files in os.walk(p):
        dirs[:] = [x for x in dirs if x not in skip]
        for f in files:
            fp = os.path.join(d, f)
            st = os.stat(fp)
            out[os.path.relpath(fp, root).replace(os.sep, "/")] = [st.st_size, int(st.st_mtime)]
print(json.dumps(out))
''' % (sorted(SKIP_DIRS),)


def _local_manifest():
    out = {}
    for t in SYNC:
        p = os.path.join(ROOT, t)
        if os.path.isfile(p):
            st = os.stat(p)
            out[t] = [st.st_size, int(st.st_mtime)]
            continue
        for d, dirs, files in os.walk(p):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            for f in files:
                if f.endswith(SKIP_EXT):
                    continue
                fp = os.path.join(d, f)
                st = os.stat(fp)
                out[os.path.relpath(fp, ROOT).replace(os.sep, "/")] = [st.st_size, int(st.st_mtime)]
    return out


def sync(c, quiet=False):
    """Make the server's copy of the project match this one (only changed files travel)."""
    local = _local_manifest()
    rc, out, err = run(c, "python3 - %s %s" % (q(c["dir"]), " ".join(q(t) for t in SYNC)),
                       data=_MANIFEST_PY.encode(), check=False)
    if rc == 255:
        raise RemoteError(_explain(err))
    try:
        remote = json.loads(out) if rc == 0 else {}      # no python3 on the server yet: send everything
    except ValueError:
        remote = {}
    send = sorted(k for k, v in local.items() if remote.get(k) != v)
    gone = sorted(k for k in remote if k not in local and not k.endswith(SKIP_EXT))
    if send:
        mb = sum(local[k][0] for k in send) / 1e6
        if not quiet or mb > 5:
            print("copying %d changed file(s) (%.1f MB) to the GPU server..." % (len(send), mb), flush=True)
        _put(c, [(os.path.join(ROOT, k), k) for k in send], c["dir"])
    if gone:
        run(c, "cd %s && xargs -0 rm -f --" % q(c["dir"]), data="\0".join(gone).encode())
    if not quiet:
        print("server copy is up to date (%d files; %d sent, %d removed)" % (len(local), len(send), len(gone)))
    return len(send), len(gone)


# ------------------------------------------------------------------ rendering
_RUN_SH = """cd %(dir)s
[ -f .gpu_env ] && . ./.gpu_env
%(blender)s -b --python bounce/render/blender_render.py -- %(J)s/bake.json %(J)s/frames %(args)s
echo "EXIT $?"
"""


def engine(c):
    e = os.environ.get("TSE_REMOTE_ENGINE") or c.get("engine") or "auto"
    if e in ("eevee", "cycles"):
        return e
    _, out, _ = run(c, "cat %s/.gpu_engine 2>/dev/null || true" % q(c["dir"]))
    out = out.strip()
    return out if out in ("eevee", "cycles") else "eevee"


def prepare():
    """Once per video: sync the project, pick the engine. Segment renders started after this reuse both."""
    c = cfg()
    print("GPU server %s:%d" % (c["host"], c["port"]), flush=True)
    sync(c, quiet=True)
    os.environ.update(TSE_RENDER="remote", TSE_REMOTE_SYNCED="1", TSE_REMOTE_ENGINE=engine(c))
    print("drawing on the GPU server with %s, %d segments at a time" % (os.environ["TSE_REMOTE_ENGINE"],
                                                                      int(c["jobs"])), flush=True)
    return int(c["jobs"])


def render_bake(bake, fdir, args, label="", keep=False):
    """Draw one bake on the server into the local folder fdir. Returns Blender's log ('RENDERED' = success)."""
    c = cfg()
    if not os.environ.get("TSE_REMOTE_SYNCED"):
        sync(c, quiet=True)
    args = list(args)
    if "--engine" not in args:
        args += ["--engine", engine(c)]
    J = "%s/jobs/%s-%s" % (c["dir"].rstrip("/"), time.strftime("%Y%m%d-%H%M%S"), uuid.uuid4().hex[:6])
    _put(c, [(bake, "bake.json")], J)
    script = _RUN_SH % dict(dir=q(c["dir"]), blender=q(c["blender"]), J=q(J), args=" ".join(q(a) for a in args))
    run(c, "mkdir -p %s/frames && cat > %s/run.sh && (setsid nohup bash %s/run.sh > %s/log.txt 2>&1 < /dev/null &)"
        % (q(J), q(J), q(J), q(J)), data=script.encode())
    total = len(json.load(open(bake))["frames"])
    t0, last_note, fails, log = time.time(), 0.0, 0, ""
    while True:
        time.sleep(6)
        try:
            _, out, _ = run(c, "ls %s/frames | wc -l; tail -c 4000 %s/log.txt" % (q(J), q(J)), timeout=90)
            fails = 0
        except (RemoteError, subprocess.TimeoutExpired) as e:
            fails += 1                     # a dropped connection does not stop the render on the server
            if fails >= 40:
                raise RemoteError("lost the GPU server for too long: %s" % e)
            continue
        head, _, log = out.partition("\n")
        n = int(head.strip() or 0)
        if re.search(r"^EXIT -?\d+", log, re.M):
            break
        if time.time() - last_note > 60:
            last_note = time.time()
            print("  gpu %s: %d/%d frames (%.0f s)" % (label or "job", n, total, time.time() - t0), flush=True)
    _, log, _ = run(c, "cat %s/log.txt" % q(J))
    if "RENDERED" in log:
        got = _get_frames(c, J + "/frames", fdir)
        log += "\nPULLED %d frames in %.0f s total\n" % (got, time.time() - t0)
        if not keep:
            run(c, "rm -rf %s" % q(J), check=False)
    return log


# ------------------------------------------------------------------ commands
def cmd_keygen(c, _):
    key = os.path.expanduser(c["key"])
    if not os.path.exists(key):
        if not shutil.which("ssh-keygen"):
            raise RemoteError("ssh-keygen is missing (it comes with the OpenSSH client)")
        os.makedirs(os.path.dirname(key), exist_ok=True)
        try:
            os.chmod(os.path.dirname(key), 0o700)
        except OSError:
            pass
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "town-story-engine-runpod",
                        "-f", key], check=True)
        print("made a new key pair: %s (private, stays on this computer) + .pub" % key)
    print("Your PUBLIC key (safe to share; add it in RunPod -> Settings -> SSH Public Keys):\n")
    print(open(key + ".pub", encoding="utf8").read().strip())


def cmd_connect(c, words):
    toks = shlex.split(" ".join(words), posix=os.name != "nt")
    if toks and toks[0] == "ssh":
        toks = toks[1:]
    target, port, key, user = None, None, None, None
    i = 0
    while i < len(toks):
        t = toks[i]
        if t == "-p" and i + 1 < len(toks):
            port, i = int(toks[i + 1]), i + 2
        elif t == "-i" and i + 1 < len(toks):
            key, i = toks[i + 1], i + 2
        elif t == "-l" and i + 1 < len(toks):
            user, i = toks[i + 1], i + 2
        elif t in ("-o", "-L", "-R", "-D", "-J", "-F"):
            i += 2
        elif t.startswith("-"):
            i += 1
        else:
            target, i = t, i + 1
    if not target:
        raise RemoteError("give the SSH command from RunPod, e.g.  gpu connect ssh root@1.2.3.4 -p 40123")
    if "@" in target:
        user, target = target.split("@", 1)
    if target.count(":") == 1 and port is None:
        target, port = target.split(":")[0], int(target.split(":")[1])
    if target.endswith("ssh.runpod.io"):
        raise RemoteError("that is RunPod's basic SSH proxy: it only gives a terminal and cannot copy files. In "
                          "RunPod open the pod -> Connect and use the 'SSH over exposed TCP' command "
                          "(ssh root@<IP> -p <PORT>). If it is missing, edit the pod and expose TCP port 22.")
    fields = dict(host=target, port=port or 22, user=user or "root")
    if key and not os.path.exists(os.path.expanduser(c["key"])) and os.path.exists(os.path.expanduser(key)):
        fields["key"] = key
    _save(**fields)
    print("saved: %s@%s port %d" % (fields["user"], fields["host"], fields["port"]))
    cmd_test(cfg(), [])


def cmd_test(c, _):
    _, out, _ = run(c, "echo LOGIN_OK; nvidia-smi --query-gpu=name,memory.total,driver_version "
                       "--format=csv,noheader 2>/dev/null || echo NO_GPU; nproc; "
                       "(df -h %s 2>/dev/null || df -h /) | tail -1" % q(os.path.dirname(c["dir"]) or "/"))
    lines = out.strip().splitlines()
    print("logged in to %s@%s:%d" % (c["user"], c["host"], c["port"]))
    if len(lines) >= 3:
        print("GPU:  " + lines[1])
        print("CPUs: " + lines[2])
        if len(lines) >= 4:
            print("disk: " + " ".join(lines[3].split()[1:4]) + " (size used free)")
    if "NO_GPU" in out:
        print("WARNING: no NVIDIA GPU visible on the server (nvidia-smi failed)")


def cmd_setup(c, _):
    cmd_test(c, [])
    print("\n1/3 preparing the server (Blender %s, libraries)..." % c["blender_version"], flush=True)
    env = "TSE_DIR=%s BLENDER_VERSION=%s BLENDER_ROOT=%s" % (
        q(c["dir"]), q(c["blender_version"]), q(os.path.dirname(os.path.dirname(c["blender"]))))
    script = open(os.path.join(HERE, "pod_setup.sh"), "rb").read()
    run(c, "env %s bash -s" % env, data=script, live=True)
    print("\n2/3 copying the project...", flush=True)
    sync(c)
    print("\n3/3 testing the GPU...", flush=True)
    cmd_check(c, [])


def _check_one(c, mode):
    rc, out, err = run(c, "cd %s && { [ -f .gpu_env ] && . ./.gpu_env; true; } && timeout 600 %s -b --factory-startup "
                          "--python remote_gpu/gpu_check.py -- %s" % (q(c["dir"]), q(c["blender"]), mode),
                       check=False)
    m = re.search(r"^RESULT (\{.*\})$", out, re.M)
    if not m:
        return {"engine": mode, "ok": False, "error": (err or out)[-500:] or "exit %d" % rc}
    return json.loads(m.group(1))


def cmd_check(c, _):
    ee, cy = _check_one(c, "eevee"), _check_one(c, "cycles")
    rend = (ee.get("renderer") or "").lower()
    ee_gpu = ee.get("ok") and rend and not any(s in rend for s in ("llvmpipe", "softpipe", "software", "swrast"))
    cy_gpu = cy.get("ok") and cy.get("backend") in ("OPTIX", "CUDA", "HIP", "ONEAPI")
    print("EEVEE : %s" % ("OK on %s (%.1f s for a 1080x1920 test frame)" % (ee.get("renderer"), ee["seconds"])
                          if ee_gpu else "not on the GPU (%s)" % (ee.get("renderer") or ee.get("error", "?"))[:300]))
    print("Cycles: %s" % ("OK on %s %s (%.1f s)" % (cy["backend"], ", ".join(cy.get("devices", [])), cy["seconds"])
                          if cy_gpu else "no GPU (%s)" % (cy.get("error") or "CPU only")[:300]))
    pick = "eevee" if ee_gpu else "cycles" if cy_gpu else "eevee"
    run(c, "echo %s > %s/.gpu_engine" % (pick, q(c["dir"])))
    if ee_gpu:
        print("-> renders use EEVEE on the GPU (the normal look, fastest).")
    elif cy_gpu:
        print("-> EEVEE cannot reach the graphics card on this server, so renders use Cycles on the GPU.\n"
              "   For EEVEE (the exact look, faster): in RunPod edit the pod, add the environment variable\n"
              "   NVIDIA_DRIVER_CAPABILITIES=all, save (the pod restarts, /workspace is kept), then run gpu setup.")
    else:
        print("-> WARNING: Blender found no usable GPU on the server. Renders would run on its CPU.")
    return pick


def cmd_sync(c, _):
    sync(c)


def cmd_status(c, _):
    show = {k: c[k] for k in ("host", "port", "user", "key", "dir", "blender", "jobs", "engine", "use")}
    print(json.dumps(show, indent=2))
    _, out, _ = run(c, "nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader "
                       "2>/dev/null; echo jobs: $(ls %s/jobs 2>/dev/null | wc -l); echo blender running: "
                       "$(pgrep -c -f blender_render.py || true); cat %s/.gpu_engine 2>/dev/null"
                       % (q(c["dir"]), q(c["dir"])))
    print(out.strip())


def cmd_clean(c, _):
    _, out, _ = run(c, "cd %s/jobs 2>/dev/null || exit 0; n=0; for j in */; do grep -q '^EXIT' \"$j/log.txt\" "
                       "2>/dev/null && rm -rf \"$j\" && n=$((n+1)); done; echo $n" % q(c["dir"]))
    print("removed %s finished job folder(s)" % (out.strip() or 0))


COMMANDS = {"keygen": cmd_keygen, "connect": cmd_connect, "test": cmd_test, "setup": cmd_setup,
            "check": cmd_check, "sync": cmd_sync, "status": cmd_status, "clean": cmd_clean}


def main(argv):
    if not argv or argv[0] not in COMMANDS:
        print(__doc__.split("settings.json:")[0].strip())
        return 2
    try:
        COMMANDS[argv[0]](cfg(), argv[1:])
    except RemoteError as e:
        print("GPU server: " + str(e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
