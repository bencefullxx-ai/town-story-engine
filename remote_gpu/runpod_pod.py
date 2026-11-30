"""Make videos on a running Runpod Pod using only HTTPS: the Runpod REST API v2 "run a command in a pod" endpoint
(POST https://api.runpod.io/v2/pods/{id}/exec). No SSH, no open ports, no personal computer needed.

    python make_video.py pod status                    pod state (running / stopped), GPU, price per hour
    python make_video.py pod render <name> [--preview] start the pod if needed, upload, render on the GPU, download
                                                       + verify out.mp4, back up the project files, STOP the pod
    python make_video.py pod test <name> [--seg N]     one segment at 1080x1920 on the GPU + nvidia-smi (then stops)
    python make_video.py pod setup | check | sync      prepare the pod / test the GPU / send changes (then stops)
    python make_video.py pod watch <name>              follow a running render, then finish as above
    python make_video.py pod finish <name>             a render already done: download, verify, back up, stop
    python make_video.py pod post <name>               redo grade/captions/sound/MP4 from the pod's frames, then finish
    python make_video.py pod backup <name>             back up a video's project files (backups/<name>, git push)
    python make_video.py pod cancel <name>             cancel a render (and stop the pod)
    python make_video.py pod start | stop | gpu        power by hand / nvidia-smi on a running pod
    add --keep-running to leave the pod on afterwards (it still stops itself after "idle_minutes" with no work)

The GPU only runs while there is work: every command that starts the pod stops it when it is done, also after
an error. On the pod, remote_gpu/pod_agent.py is a second safety net: no render and no contact for "idle_minutes"
(default 20) -> the pod stops itself with its own Runpod key, even if this computer is gone. Runpod clears the
pod's disk on stop, so everything needed is downloaded first and set up again (about 2 minutes) on the next start.
Nothing here ever creates, moves, resizes or deletes a pod.

How it works: the pod downloads the project (code + assets) from GitHub at the commit you have pushed; `sync`
sends only files that differ. Each video's own files (plan, story, timings, voice, music) are uploaded in
compressed chunks. Renders run as background jobs on the pod (Blender on the GPU, then captions, sound mix and
MP4 encode with the normal pipeline), so a dropped connection never stops them. The finished MP4 is downloaded in
checked (sha256) chunks.

settings.json:
    "runpod": {"pod_id": "sm539bzevmxeak", "dir": "/workspace/town-story-engine", "jobs": 3, "engine": "auto",
               "idle_minutes": 20, "max_hours": 8, "backup_push": true, "backup_video": false}
API key ("Pods: Read/Write"; running commands needs pods:write) is never stored in this folder's tracked files:
in a Claude cloud session the network proxy adds it to every request to api.runpod.io; on your own computer put
RUNPOD_API_KEY=... in keys.env (git-ignored) or the environment.
"""
import base64
import gzip
import hashlib
import importlib.util
import io
import json
import os
import random
import re
import shlex
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import settings  # noqa: E402

API = "https://api.runpod.io/v2"
DEFAULTS = {"pod_id": "", "dir": "/workspace/town-story-engine", "jobs": 3, "engine": "auto", "transport": "auto",
            "blender": "/workspace/blender/current/blender"}
ENV_CHARS = 16000          # per environment variable (API limit 16384)
ENV_VARS = 40              # per call: 640 kB of base64, well under the 1 MiB request limit
GET_RAW = 700_000          # bytes per download call: base64 is 933 kB, under the 1 MiB stdout cap
PIP_PKGS = "numpy scipy pillow opencv-python-headless soundfile"
CLIP_SKIP_AUDIO = {"mix.wav", "final_audio.wav", "_tmp.wav", "_tight.wav", "_t.wav", "vo_raw.mp3",
                   "vo_unplaced.wav"}
q = shlex.quote


class PodError(Exception):
    pass


# ------------------------------------------------------------------ settings + API
def cfg():
    c = dict(DEFAULTS)
    c.update(settings.load().get("runpod") or {})
    if not c["pod_id"]:
        raise PodError('no pod saved. Add "runpod": {"pod_id": "<your pod id>"} to settings.json')
    return c


_quota = {"r": None, "t": 0}


def _pace(headers):
    m = re.search(r'"minute";r=(\d+);t=(\d+)', headers.get("RateLimit", "") or "")
    if m:
        r, t = int(m.group(1)), int(m.group(2))
        _quota.update(r=r, t=t)
        if r < 5:
            time.sleep(t + 1)


def api(method, path, body=None, timeout=60, retry_post=False):
    headers = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "town-story-engine"}
    key = settings.key("RUNPOD_API_KEY")
    if key and key != "proxy-injected":
        headers["Authorization"] = "Bearer " + key
    data = json.dumps(body).encode() if body is not None else None
    last = ""
    for attempt in range(8):
        req = urllib.request.Request(API + path, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                _pace(r.headers)
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf8", "replace")
            try:
                detail = json.loads(txt).get("detail") or txt
            except ValueError:
                detail = txt
            ra = e.headers.get("Retry-After")
            last = "HTTP %d: %s" % (e.code, detail[:300])
            if e.code == 429 or e.code == 503 or (e.code == 409 and ra):
                time.sleep(float(ra or 5 * (attempt + 1)) + random.random())
                continue
            if e.code in (502, 504) and (method == "GET" or retry_post):
                time.sleep(3 * (attempt + 1) + random.random())
                continue
            if e.code == 401:
                raise PodError("Runpod refused the API key (401). Check the key saved for api.runpod.io.")
            if e.code == 403 and "command" in detail.lower():
                raise PodError("this API key cannot run commands on pods. In Runpod -> Credentials -> API Keys, "
                               "edit the key and give Pods Read/Write (team accounts: your role needs Terminal).")
            raise PodError(last)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            last = str(e)
            if method != "GET" and not retry_post:
                raise PodError("network problem talking to Runpod: %s" % e)
            time.sleep(3 * (attempt + 1))
    raise PodError("Runpod API kept failing: " + last)


_mode = {"t": None}


def transport(c):
    """api = Runpod's exec endpoint; jupyter = the pod's JupyterLab HTTPS API (used when the API key may not run
    commands). settings "runpod": {"transport": "auto" | "api" | "jupyter"}."""
    if _mode["t"]:
        return _mode["t"]
    want = c.get("transport", "auto")
    if want in ("api", "jupyter"):
        _mode["t"] = want
        return want
    try:
        _api_exec(c, ["true"], timeout=5)
        _mode["t"] = "api"
    except PodError as e:
        if "cannot run commands" not in str(e):
            raise
        print("(the Runpod API may not run commands with this key: using the pod's JupyterLab instead)",
              flush=True)
        _mode["t"] = "jupyter"
    return _mode["t"]


def exec_(c, argv, timeout=20, env=None, cwd=None, retry=True):
    if transport(c) == "jupyter":
        from remote_gpu import jupyter_pod
        try:
            return jupyter_pod.exec_(c, argv, timeout=timeout, env=env, cwd=cwd)
        except jupyter_pod.JupyterError as e:
            raise PodError(str(e))
    return _api_exec(c, argv, timeout=timeout, env=env, cwd=cwd, retry=retry)


def _api_exec(c, argv, timeout=20, env=None, cwd=None, retry=True):
    body = {"command": argv, "timeoutSeconds": max(1, min(25, int(timeout)))}
    if env:
        body["env"] = env
    if cwd:
        body["cwd"] = cwd
    return api("POST", "/pods/%s/exec" % c["pod_id"], body, timeout=timeout + 40, retry_post=retry)


def sh(c, script, timeout=20, env=None, check=True, retry=True):
    """Run a bash script in the pod and return stdout (raises on a non-zero exit when check)."""
    r = exec_(c, ["bash", "-c", script], timeout=timeout, env=env, retry=retry)
    if r.get("timedOut"):
        raise PodError("command still running after %d s (it keeps going in the pod): %s" % (timeout, script[:120]))
    if check and r.get("exitCode") != 0:
        raise PodError("pod command failed (exit %s): %s" % (r.get("exitCode"),
                                                             (r.get("stderr") or r.get("stdout") or "")[-1200:]))
    return r.get("stdout") or ""


# ------------------------------------------------------------------ files
def put_bytes(c, raw, remote):
    """Upload bytes to a pod path: gzip, base64, sent in environment-variable chunks, checked with sha256.
    Every chunk goes to its own numbered file, so a retried call can never duplicate data."""
    if transport(c) == "jupyter":
        from remote_gpu import jupyter_pod
        try:
            return jupyter_pod.put_bytes(c, raw, remote)
        except jupyter_pod.JupyterError as e:
            raise PodError(str(e))
    b64 = base64.b64encode(gzip.compress(raw, 6)).decode()
    sha = hashlib.sha256(raw).hexdigest()
    tmp = remote + ".upload"
    sh(c, "rm -rf %s && mkdir -p %s %s" % (q(tmp), q(tmp), q(os.path.dirname(remote) or "/")))
    per = ENV_CHARS * ENV_VARS
    parts = [b64[i:i + per] for i in range(0, len(b64), per)] or [""]
    for k, part in enumerate(parts):
        env = {"P%02d" % j: part[j * ENV_CHARS:(j + 1) * ENV_CHARS] for j in range((len(part) + ENV_CHARS - 1)
                                                                               // ENV_CHARS or 1)}
        code = ("import os,sys\nks=sorted(k for k in os.environ if len(k)==3 and k[0]=='P' and k[1:].isdigit())\n"
                "open(sys.argv[1],'w').write(''.join(os.environ[k] for k in ks))")
        r = exec_(c, ["python3", "-c", code, "%s/%05d" % (tmp, k)], env=env, timeout=20)
        if r.get("exitCode") != 0:
            raise PodError("upload chunk failed: " + (r.get("stderr") or "")[-500:])
        if len(parts) > 3:
            print("\r  uploading %s: %d/%d" % (os.path.basename(remote), k + 1, len(parts)), end="", flush=True)
    if len(parts) > 3:
        print()
    got = sh(c, "cat %s/* | base64 -d | gunzip > %s.part && sha256sum %s.part | cut -c1-64"
             % (q(tmp), q(remote), q(remote)), timeout=25).strip()
    if got != sha:
        raise PodError("upload of %s was damaged on the way (checksum differs); try again" % remote)
    sh(c, "mv -f %s.part %s && rm -rf %s" % (q(remote), q(remote), q(tmp)))


def get_bytes(c, remote, label=None):
    """Download a pod file in base64 chunks and check its sha256."""
    if transport(c) == "jupyter":
        from remote_gpu import jupyter_pod
        try:
            return jupyter_pod.get_bytes(c, remote, label=label)
        except jupyter_pod.JupyterError as e:
            raise PodError(str(e))
    info = sh(c, "stat -c %%s %s && sha256sum %s | cut -c1-64" % (q(remote), q(remote))).split()
    size, sha = int(info[0]), info[1]
    code = ("import sys,base64\nf=open(sys.argv[1],'rb');f.seek(int(sys.argv[2]))\n"
            "sys.stdout.write(base64.b64encode(f.read(int(sys.argv[3]))).decode())")
    buf = io.BytesIO()
    n = (size + GET_RAW - 1) // GET_RAW
    for k, off in enumerate(range(0, size, GET_RAW)):
        r = exec_(c, ["python3", "-c", code, remote, str(off), str(GET_RAW)], timeout=25)
        if r.get("exitCode") != 0 or r.get("truncated"):
            raise PodError("download chunk failed: " + (r.get("stderr") or "truncated")[-300:])
        buf.write(base64.b64decode(r["stdout"]))
        if n > 3:
            print("\r  downloading %s: %d/%d" % (label or os.path.basename(remote), k + 1, n), end="", flush=True)
    if n > 3:
        print()
    data = buf.getvalue()
    if hashlib.sha256(data).hexdigest() != sha:
        raise PodError("download of %s was damaged on the way (checksum differs); try again" % remote)
    return data


def _tar_gz(items):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz", compresslevel=6) as tf:
        for local, arc in items:
            tf.add(local, arcname=arc, recursive=False)
    return b.getvalue()


# ------------------------------------------------------------------ background jobs on the pod
def job_dir(c, name):
    return "%s/.jobs/%s" % (c["dir"].rstrip("/"), name)


def start_job(c, name, script):
    """Run a bash script in the pod as a detached background job: <dir>/.jobs/<name>/{job.sh,log.txt,exit}."""
    J = job_dir(c, name)
    running = sh(c, "[ -f %(J)s/pid ] && [ ! -f %(J)s/exit ] && kill -0 $(cat %(J)s/pid) 2>/dev/null && echo RUNNING "
                    "|| true" % {"J": q(J)}).strip()
    if running == "RUNNING":                     # never two copies of the same job (duplicate renders cost money)
        raise PodError("the job %r is already running on the pod: follow it with  pod watch" % name)
    launcher = ("mkdir -p %(J)s && rm -f %(J)s/exit %(J)s/pid && printf '%%s\\n' \"$JOB\" > %(J)s/job.sh && "
                "cd %(J)s && setsid nohup bash -c 'echo $$ > pid; bash job.sh; echo $? > exit' > log.txt 2>&1 "
                "< /dev/null & echo started" % {"J": q(J)})
    sh(c, launcher, env={"JOB": script}, timeout=15, retry=False)     # never risk starting a job twice


def job_state(c, name, tail=3000):
    J = job_dir(c, name)
    out = sh(c, "cat %s/exit 2>/dev/null || echo RUNNING; echo ---; tail -c %d %s/log.txt 2>/dev/null"
             % (q(J), tail, q(J)))
    head, _, log = out.partition("\n---\n")
    head = head.strip()
    return (None if head == "RUNNING" else int(head or 1)), log


def wait_job(c, name, every=20, progress=None, limit=6 * 3600):
    t0, fails = time.time(), 0
    while True:
        try:
            code, log = job_state(c, name)
            fails = 0
        except PodError as e:                    # a short connection drop does not stop the job on the pod
            fails += 1
            if fails >= 30:
                raise PodError("lost contact with the pod for about 10 minutes: %s" % e)
            time.sleep(every)
            continue
        if code is not None:
            return code, log
        if progress:
            try:
                progress(time.time() - t0, log)
            except PodError:
                pass
        if time.time() - t0 > limit:
            raise PodError("job %s still running after %d s" % (name, limit))
        time.sleep(every)


# ------------------------------------------------------------------ project on the pod
def _git(*a):
    return subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True).stdout.strip()


def _repo_and_sha():
    url = _git("remote", "get-url", "origin")
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+)", url)
    if not m:
        raise PodError("this folder is not a GitHub clone, so the pod cannot download it")
    head = _git("rev-parse", "HEAD")
    pushed = _git("branch", "-r", "--contains", head)
    if not pushed:
        up = _git("rev-parse", "@{u}") or _git("merge-base", "HEAD", "origin/HEAD")
        if not up:
            raise PodError("push your branch to GitHub first (the pod downloads the project from there)")
        head = up
    return "%s/%s" % (m.group(1), m.group(2)), head


def _setup_script(c, repo, sha):
    return """set -e
DIR=%(dir)s
mkdir -p "$DIR"
if [ "$(cat "$DIR/.git_sha" 2>/dev/null)" != "%(sha)s" ]; then
  echo "== project %(repo)s @ %(short)s from GitHub"
  curl -fsSL --retry 3 https://codeload.github.com/%(repo)s/tar.gz/%(sha)s -o /tmp/tse.tgz
  tar -xzf /tmp/tse.tgz -C "$DIR" --strip-components=1 && rm -f /tmp/tse.tgz
  echo %(sha)s > "$DIR/.git_sha"
fi
cd "$DIR"
TSE_DIR="$DIR" TSE_POST=1 BLENDER_ROOT=%(broot)s bash remote_gpu/pod_setup.sh
echo "== python packages"
python3 -m pip install -q %(pip)s 2>/dev/null || python3 -m pip install -q --break-system-packages %(pip)s
python3 -c "import numpy, scipy, PIL, cv2, soundfile; print('python packages ok')"
printf '{"blender": "%(blender)s", "render_jobs": %(jobs)d}\\n' > settings.json
echo POD_READY
""" % dict(dir=q(c["dir"]), sha=sha, short=sha[:8], repo=repo, pip=PIP_PKGS, jobs=int(c["jobs"]),
           blender=c["blender"], broot=q(os.path.dirname(os.path.dirname(c["blender"]))))


def _tracked():
    files = [f for f in _git("ls-files").splitlines() if f and not f.startswith("bounce/clips/")]
    return [f for f in files if os.path.isfile(os.path.join(ROOT, f))]


_HASH_PY = r"""
import hashlib, json, os, sys
root = sys.argv[1]; out = {}
for rel in sys.stdin.read().split("\n"):
    p = os.path.join(root, rel)
    if rel and os.path.isfile(p):
        out[rel] = hashlib.sha1(open(p, "rb").read()).hexdigest()
print(json.dumps(out))
"""


def sync(c, quiet=False):
    """Send files whose content differs from the pod's copy (uncommitted or unpushed changes)."""
    files = _tracked()
    local = {f: hashlib.sha1(open(os.path.join(ROOT, f), "rb").read()).hexdigest() for f in files}
    listing = "\n".join(files)
    r = exec_(c, ["bash", "-c", 'printf "%s" "$LIST" | python3 -c "$HASHPY" ' + q(c["dir"])],
              env={"LIST": listing[:16000], "HASHPY": _HASH_PY}, timeout=25) if len(listing) <= 16000 else None
    if r is None:                       # too many files for one variable: hash in slices
        remote = {}
        for i in range(0, len(files), 300):
            part = "\n".join(files[i:i + 300])
            rr = exec_(c, ["bash", "-c", 'printf "%s" "$LIST" | python3 -c "$HASHPY" ' + q(c["dir"])],
                       env={"LIST": part, "HASHPY": _HASH_PY}, timeout=25)
            remote.update(json.loads(rr.get("stdout") or "{}"))
    else:
        remote = json.loads(r.get("stdout") or "{}")
    send = [f for f in files if remote.get(f) != local[f]]
    if send:
        blob = _tar_gz([(os.path.join(ROOT, f), f) for f in send])
        print("sending %d changed file(s) (%.1f MB compressed) to the pod..." % (len(send), len(blob) / 1e6),
              flush=True)
        put_bytes(c, blob, c["dir"] + "/.sync.tgz")
        sh(c, "cd %s && tar -xzf .sync.tgz && rm -f .sync.tgz" % q(c["dir"]), timeout=25)
    if not quiet:
        print("pod copy is up to date (%d files checked, %d sent)" % (len(files), len(send)))
    return len(send)


def _clip_files(clip):
    items = []
    for f in sorted(os.listdir(clip)):
        p = os.path.join(clip, f)
        if os.path.isfile(p) and f.endswith((".json", ".txt", ".py")) and f not in ("sfx.json", "amb.json"):
            items.append((p, f))
    ad = os.path.join(clip, "audio")
    for f in sorted(os.listdir(ad)) if os.path.isdir(ad) else []:
        if f in CLIP_SKIP_AUDIO or not os.path.isfile(os.path.join(ad, f)):
            continue
        if f == "vo.wav" or f.startswith("music."):
            items.append((os.path.join(ad, f), "audio/" + f))
    return items


def upload_clip(c, name):
    clip = os.path.join(ROOT, "bounce", "clips", name)
    if not os.path.exists(os.path.join(clip, "story.py")):
        raise PodError("no video called %s in bounce/clips" % name)
    items = _clip_files(clip)
    if not any(a == "audio/vo.wav" for _, a in items):
        raise PodError("%s has no audio/vo.wav yet: make the voice first" % name)
    blob = _tar_gz(items)
    print("uploading the video's files (%d files, %.1f MB compressed)..." % (len(items), len(blob) / 1e6), flush=True)
    rdir = "%s/bounce/clips/%s" % (c["dir"], name)
    put_bytes(c, blob, rdir + "/.clip.tgz")
    sh(c, "cd %s && tar -xzf .clip.tgz && rm -f .clip.tgz" % q(rdir), timeout=25)


def _engine(c):
    if c.get("engine") in ("eevee", "cycles"):
        return c["engine"]
    out = sh(c, "cat %s/.gpu_engine 2>/dev/null || true" % q(c["dir"])).strip()
    return out if out in ("eevee", "cycles") else "eevee"


def _total_frames(name):
    clip = os.path.join(ROOT, "bounce", "clips", name)
    spec = importlib.util.spec_from_file_location("story_" + name, os.path.join(clip, "story.py"))
    st = importlib.util.module_from_spec(spec)
    cwd = os.getcwd()
    try:
        spec.loader.exec_module(st)
        return sum(b - a for a, b in (st.frames_of(s[1], s[2]) for s in st.SEGMENTS))
    except Exception:
        return 0
    finally:
        os.chdir(cwd)


_GPU_Q = "nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader 2>/dev/null"


# ------------------------------------------------------------------ commands
def cmd_status(c, _):
    p = api("GET", "/pods/%s" % c["pod_id"])
    rt = p.get("runtime") or {}
    g = (rt.get("gpus") or [{}])[0]
    print("pod %s (%s): %s" % (p.get("id"), p.get("name"), p.get("status")))
    print("GPU: %s x%s, %s GB VRAM, %s vCPU, CUDA %s" % ((p.get("gpu") or {}).get("id"), (p.get("gpu") or {}).get("count"),
                                                    (p.get("gpu") or {}).get("memory"),
                                                    (p.get("gpu") or {}).get("vcpuCount"), p.get("cudaVersion")))
    print("price: $%s per hour while running (stop it in Runpod when you are done)" % p.get("cost"))
    print("now: GPU %s%%, VRAM %s%%, uptime %s min" % (g.get("util"), g.get("memoryUtil"),
                                                       int((rt.get("uptime") or 0) / 60)))
    if _quota["r"] is not None:
        print("API quota left this minute: %d" % _quota["r"])


def cmd_gpu(c, _):
    print(sh(c, "nvidia-smi", timeout=15).rstrip())


def cmd_setup(c, _):
    repo, sha = _repo_and_sha()
    print("setting up the pod in the background (GitHub download, Blender, libraries: a few minutes)...", flush=True)
    start_job(c, "setup", _setup_script(c, repo, sha))
    last = [""]

    def prog(t, log):
        line = [l for l in log.strip().splitlines() if l.startswith("==")]
        if line and line[-1] != last[0]:
            last[0] = line[-1]
            print("  %3.0f s %s" % (t, line[-1]), flush=True)
    code, log = wait_job(c, "setup", every=10, progress=prog)
    print(log.strip()[-1500:])
    if code != 0 or "POD_READY" not in log:
        raise PodError("setup failed (exit %s); see the log above" % code)
    sync(c)
    cmd_check(c, [])


def cmd_sync(c, _):
    sync(c)


def cmd_check(c, _):
    """Blender test frames on the pod's GPU: EEVEE (needs NVIDIA graphics libraries), then Cycles (OptiX/CUDA)."""
    res = {}
    for mode in ("eevee", "cycles"):
        start_job(c, "check_" + mode, "cd %s && { [ -f .gpu_env ] && . ./.gpu_env; true; } && timeout 600 %s -b "
                  "--factory-startup --python remote_gpu/gpu_check.py -- %s" % (q(c["dir"]), q(c["blender"]), mode))
    for mode in ("eevee", "cycles"):
        code, log = wait_job(c, "check_" + mode, every=5, limit=900)
        m = re.search(r"^RESULT (\{.*\})$", sh(c, "cat %s/log.txt" % q(job_dir(c, "check_" + mode))), re.M)
        res[mode] = json.loads(m.group(1)) if m else {"ok": False, "error": log[-400:]}
    ee, cy = res["eevee"], res["cycles"]
    rend = (ee.get("renderer") or "").lower()
    ee_gpu = bool(ee.get("ok") and rend and not any(s in rend for s in ("llvmpipe", "softpipe", "software", "swrast")))
    cy_gpu = bool(cy.get("ok") and cy.get("backend") in ("OPTIX", "CUDA", "HIP", "ONEAPI"))
    print("EEVEE : %s" % ("on the GPU: %s (%.1f s for a 1080x1920 test frame)" % (ee.get("renderer"), ee["seconds"])
                          if ee_gpu else "NOT on the GPU (%s)" % (ee.get("renderer") or ee.get("error", "?"))[:300]))
    print("Cycles: %s" % ("on the GPU: %s %s (%.1f s)" % (cy["backend"], ", ".join(cy.get("devices", [])), cy["seconds"])
                          if cy_gpu else "no GPU (%s)" % (cy.get("error") or "CPU only")[:300]))
    pick = "eevee" if ee_gpu else "cycles" if cy_gpu else "eevee"
    sh(c, "echo %s > %s/.gpu_engine" % (pick, q(c["dir"])))
    print("-> videos will be drawn with %s%s" % (pick, "" if (ee_gpu or cy_gpu) else " ON THE CPU (no GPU found!)"))
    if not ee_gpu and cy_gpu:
        print("   (EEVEE needs the NVIDIA graphics libraries in the pod: set the pod environment variable\n"
              "    NVIDIA_DRIVER_CAPABILITIES=all in Runpod -> Edit Pod; that restarts the pod.)")
    return pick


def _render_script(c, name, res, samples, quality, jobs, engine, extra=""):
    return """cd %(dir)s
[ -f .gpu_env ] && . ./.gpu_env
export TSE_RENDER=local TSE_ENGINE=%(engine)s
python3 bounce/tools/story_render.py bounce/clips/%(name)s --res %(res)s --samples %(samples)d --quality %(quality)s --jobs %(jobs)d %(extra)s
""" % dict(dir=q(c["dir"]), engine=engine, name=q(name), res=res, samples=samples, quality=quality, jobs=jobs,
           extra=extra)


def _progress_fn(c, name, total):
    state = {"last": 0.0}

    def prog(t, log):
        if time.time() - state["last"] < 55:
            return
        state["last"] = time.time()
        out = sh(c, "ls %s/bounce/clips/%s/segs/*/frames 2>/dev/null | grep -c png; %s"
                 % (q(c["dir"]), q(name), _GPU_Q), timeout=20, check=False).split("\n")
        n = int(out[0] or 0) if out and out[0].strip().isdigit() else 0
        gpu = out[1].strip() if len(out) > 1 else "?"
        if total and n >= total and "frames_done" not in _TIMES and "t0" in _TIMES:
            _TIMES["frames_done"] = round(time.time() - _TIMES["t0"])     # all frames drawn on the GPU
        eta = ""
        if n and total and n < total:
            eta = ", about %d min left" % max(1, (t / n) * (total - n) / 60)
        print("  %5.0f s  frames %d/%s  GPU (util, VRAM used, VRAM total): %s%s"
              % (t, n, total or "?", gpu, eta), flush=True)
    return prog


def cmd_test(c, argv):
    """Short real test: one segment of a video at 1080x1920 on the GPU, nvidia-smi sampled while it draws."""
    if not argv:
        raise PodError("which video?  pod test <name> [--seg N]")
    name = argv[0]
    seg = argv[argv.index("--seg") + 1] if "--seg" in argv else "0"
    upload_clip(c, name)
    sync(c, quiet=True)
    eng = _engine(c)
    script = """cd %(dir)s
[ -f .gpu_env ] && . ./.gpu_env
export TSE_RENDER=local TSE_ENGINE=%(eng)s SEG=%(seg)s
rm -rf .jobs/test_out
start=$(date +%%s.%%N)
python3 bounce/run.py bounce/clips/%(name)s/story.py --fps 24 --res 1080x1920 --samples 24 --quality final --sheet-only --out .jobs/test_out
end=$(date +%%s.%%N)
n=$(ls .jobs/test_out/frames/*.png | wc -l)
python3 -c "import sys; n=int(sys.argv[1]); s=float(sys.argv[3])-float(sys.argv[2]); print('TEST_DONE %%d frames in %%.1f s = %%.2f s/frame (scene build included)' %% (n, s, s/max(1,n)))" $n $start $end
""" % dict(dir=q(c["dir"]), eng=eng, seg=int(seg), name=q(name))
    print("test render: %s segment %s, 1080x1920, final quality, %s..." % (name, seg, eng), flush=True)
    start_job(c, "test", script)
    samples = []
    t0 = time.time()
    while True:
        code, log = job_state(c, "test", tail=1500)
        g = sh(c, _GPU_Q + "; pgrep -fc blender_render.py || true", check=False).strip().split("\n")
        if g and g[0]:
            samples.append(g[0])
            print("  %4.0f s  nvidia-smi: %s   blender processes: %s" % (time.time() - t0, g[0],
                                                                        g[1] if len(g) > 1 else "?"), flush=True)
        if code is not None:
            break
        time.sleep(4)
    print(log.strip()[-800:])
    if code != 0:
        raise PodError("test render failed (exit %s)" % code)
    busy = [s for s in samples if s.split(",")[0].strip().rstrip("%").strip().isdigit()
            and int(s.split(",")[0].strip().rstrip("%").strip()) > 0]
    print("GPU busy in %d of %d nvidia-smi samples taken during the render" % (len(busy), len(samples)))
    frame = sh(c, "ls %s/.jobs/test_out/frames/*.png | sed -n '12p;$p' | head -1" % q(c["dir"])).strip()
    if frame:
        local = os.path.join(ROOT, "bounce", "clips", name, "pod_test_frame.png")
        open(local, "wb").write(get_bytes(c, frame))
        print("one test frame saved to " + local)


# ------------------------------------------------------------------ pod power: on only while rendering
def pod_info(c):
    return api("GET", "/pods/%s" % c["pod_id"])


def _reset_connection():
    _mode["t"] = None
    try:
        from remote_gpu import jupyter_pod
        jupyter_pod._state["ready"] = False
    except Exception:
        pass


def start_pod(c):
    """Start the pod if it is stopped (never creates, moves or resizes anything). True = this call started it."""
    p = pod_info(c)
    if p.get("status") == "RUNNING":
        return False
    if "start" not in (p.get("actions") or []):
        raise PodError("the pod is %s and cannot be started now (Runpod allows: %s)"
                       % (p.get("status"), ", ".join(p.get("actions") or []) or "nothing"))
    print("starting your Runpod pod (GPU billing runs from now until it is stopped)...", flush=True)
    try:
        api("POST", "/pods/%s/action" % c["pod_id"], {"action": "start"})
    except PodError as e:
        raise PodError("Runpod could not start the pod (%s). Usually the GPU on its machine is rented by someone "
                       "else right now ('zero GPU'). Nothing was created, moved or charged. Try again later; moving "
                       "to another machine or a new pod is your decision in the Runpod console." % e)
    t0 = time.time()
    while True:
        time.sleep(10)
        p = pod_info(c)
        if p.get("status") == "RUNNING" and (p.get("runtime") or {}).get("uptime") is not None:
            break
        if time.time() - t0 > 900:
            stop_pod(c, "it did not come up within 15 minutes")
            raise PodError("the pod did not come up within 15 minutes, so it was stopped again")
    if not (p.get("gpu") or {}).get("count"):
        stop_pod(c, "it came up without a GPU")
        raise PodError("the pod started without a GPU (its GPU is rented by someone else), so it was stopped again")
    _reset_connection()
    for _ in range(60):                           # the pod's JupyterLab / exec needs a moment after boot
        try:
            sh(c, "true", timeout=10)
            break
        except PodError:
            time.sleep(5)
    else:
        stop_pod(c, "it could not be reached after starting")
        raise PodError("the pod started but could not be reached, so it was stopped again")
    print("pod is running (%s) after %.0f s" % ((p.get("gpu") or {}).get("id"), time.time() - t0), flush=True)
    return True


def stop_pod(c, why=""):
    p = pod_info(c)
    if p.get("status") != "RUNNING":
        print("pod is already stopped (%s)" % p.get("status"))
        return
    api("POST", "/pods/%s/action" % c["pod_id"], {"action": "stop"}, retry_post=True)
    for _ in range(36):
        time.sleep(5)
        if pod_info(c).get("status") != "RUNNING":
            break
    print("pod stopped%s: GPU billing has ended." % (" (" + why + ")" if why else ""), flush=True)


def ensure_ready(c):
    """After a start the pod's disk is empty (Runpod clears it on stop): set it up again when needed."""
    ok = sh(c, "test -x %s && test -f %s/.git_sha && test -f %s/.gpu_engine && python3 -c 'import numpy, scipy, PIL, "
               "cv2, soundfile' 2>/dev/null && echo READY || echo SETUP" % (q(c["blender"]), q(c["dir"]), q(c["dir"])),
            timeout=25).strip()
    if ok != "READY":
        cmd_setup(c, [])
    arm_autostop(c)


def arm_autostop(c):
    """Pod-side safety net (remote_gpu/pod_agent.py): stops the pod when idle, even if this computer is gone."""
    conf = {"enabled": True, "idle_minutes": float(c.get("idle_minutes", 20)), "max_hours": float(c.get("max_hours", 8))}
    put_bytes(c, json.dumps(conf).encode(), "/workspace/tse_agent/autostop.json")
    code = sh(c, 'curl -s -o /dev/null -w "%{http_code}" -X POST "https://api.runpod.io/v2/pods/$RUNPOD_POD_ID/action" '
                 '-H "Authorization: Bearer $RUNPOD_API_KEY" -H "Content-Type: application/json" '
                 '-d \'{"action": "probe_invalid_action"}\' || echo 000', timeout=25, check=False).strip()
    if code != "422":                            # 422 = the key may stop the pod (the probe itself changes nothing)
        print("!" * 70 + "\nWARNING: the pod CANNOT stop itself (Runpod answered %s to its own key). If this computer "
              "disconnects, stop the pod by hand in the Runpod console.\n" % code + "!" * 70, flush=True)
    else:
        print("pod safety net armed: it stops itself after %d idle minutes (never during a render)"
              % conf["idle_minutes"], flush=True)
    if transport(c) == "api":                   # with the Runpod exec API no helper runs yet: start one for the guard
        here = os.path.dirname(os.path.abspath(__file__))
        put_bytes(c, open(os.path.join(here, "pod_agent.py"), "rb").read(), "/workspace/tse_agent/pod_agent.py")
        sh(c, "pgrep -f pod_agent.py >/dev/null || (cd /workspace/tse_agent && setsid nohup python3 pod_agent.py "
              "/workspace/tse_agent >> agent.log 2>&1 < /dev/null &)", retry=False)


class power:
    """with power(c, keep): start the pod if needed, always stop it afterwards (unless keep).
    If the work fails in a way that may still need the pod (a finished video not yet downloaded), set
    .hold = True: the pod is then left to its own idle safety net instead of being stopped."""

    def __init__(self, c, keep=False, clip=None):
        self.c, self.keep, self.hold, self.clip = c, keep, False, clip

    def __enter__(self):
        self.t_enter = time.time()
        self.started = start_pod(self.c)
        return self

    def __exit__(self, et, ev, tb):
        try:
            p = pod_info(self.c)
            self.hourly = float(p.get("cost") or 0.0)
            self.uptime = float((p.get("runtime") or {}).get("uptime") or 0.0)
        except PodError:
            self.hourly, self.uptime = 0.0, 0.0
        if self.keep:
            print("--keep-running: the pod stays on (it stops itself after %s idle minutes)"
                  % self.c.get("idle_minutes", 20))
        elif self.hold:
            print("the pod stays on so the finished video is not lost; it stops itself after %s idle minutes. "
                  "Run:  python make_video.py pod finish <name>" % self.c.get("idle_minutes", 20))
        else:
            try:
                stop_pod(self.c, "work finished" if et is None else "stopping after an error")
            except PodError as e:
                print("WARNING: could not stop the pod (%s). Its safety net stops it after %s idle minutes; "
                      "or stop it in the Runpod console." % (e, self.c.get("idle_minutes", 20)))
        secs = self.uptime if self.started else (time.time() - self.t_enter)
        cost = secs / 3600.0 * self.hourly
        print("GPU time this session: %.1f min, about $%.2f (at $%.2f/h)" % (secs / 60, cost, self.hourly))
        if self.clip:
            log_production(self.c, self.clip, gpu_session=dict(
                start=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.t_enter)),
                stop=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=round(secs), usd=round(cost, 3),
                hourly=self.hourly, started_by_us=bool(self.started), stopped=not (self.keep or self.hold),
                pod_uptime_seconds=round(self.uptime), pod_uptime_usd=round(self.uptime / 3600.0 * self.hourly, 3),
                pod_status_after=_status_or(self.c)))
        return False


def _status_or(c):
    try:
        return pod_info(c).get("status")
    except PodError:
        return "unknown"


def log_production(c, name, **entry):
    """Append to bounce/clips/<name>/production.json (and its backup copy, committed + pushed): GPU sessions with
    time and cost, render times, QC results. Kept outside the pod, so nothing is lost when the pod stops."""
    clip = os.path.join(ROOT, "bounce", "clips", name)
    path = os.path.join(clip, "production.json")
    log = json.load(open(path)) if os.path.exists(path) else {"video": name, "events": []}
    for k, v in entry.items():
        log["events"].append(dict(kind=k, at=time.strftime("%Y-%m-%d %H:%M:%S"), **(v if isinstance(v, dict) else
                                                                                       {"value": v})))
    gs = [e for e in log["events"] if e["kind"] == "gpu_session"]
    log["gpu_total"] = dict(seconds=sum(e["seconds"] for e in gs), usd=round(sum(e["usd"] for e in gs), 3))
    json.dump(log, open(path, "w"), indent=1)
    bdir = os.path.join(ROOT, "backups", name)
    if os.path.isdir(bdir):
        json.dump(log, open(os.path.join(bdir, "production.json"), "w"), indent=1)
        if c.get("backup_push", True) and os.path.isdir(os.path.join(ROOT, ".git")):
            env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
            run = lambda *a: subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True, env=env)
            run("add", "backups/%s/production.json" % name)
            if run("diff", "--cached", "--quiet").returncode != 0:
                run("commit", "-m", "Production log %s: GPU time and cost" % name)
                run("push")


# ------------------------------------------------------------------ video check + backup
def _expected_seconds(name):
    clip = os.path.join(ROOT, "bounce", "clips", name)
    frames = _total_frames(name)
    if not frames:
        return None
    try:
        plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    except (OSError, ValueError):
        plan = {}
    card = (plan.get("end_card") or {}).get("dur", 0)
    return frames / float(plan.get("fps", 24)) + float(card or 0)        # the plan's own frame rate (30 since Ep 001)


def verify_video(path, expect=None, res=None):
    """ffprobe + a full decode: h264 video of the right size, an audio track, the expected length, no errors."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height:"
                        "format=duration", "-of", "json", path], capture_output=True, text=True)
    if r.returncode != 0:
        return False, "ffprobe failed: " + r.stderr[-300:]
    info = json.loads(r.stdout)
    v = [x for x in info.get("streams", []) if x.get("codec_type") == "video"]
    a = [x for x in info.get("streams", []) if x.get("codec_type") == "audio"]
    dur = float(info.get("format", {}).get("duration", 0))
    sizes = [tuple(int(x) for x in r_.split("x")) for r_ in (res or "1080x1920,540x960").split(",")]
    w, h = (v[0].get("width"), v[0].get("height")) if v else (0, 0)
    if not v or (w, h) not in sizes:                                      # final 1080x1920 or preview 540x960
        return False, "video stream missing or not %s" % (res or "1080x1920 / 540x960")
    if not a:
        return False, "no audio track"
    if expect and abs(dur - expect) > 1.5:
        return False, "length %.1f s, expected about %.1f s" % (dur, expect)
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "null", "-"], capture_output=True, text=True)
    if d.returncode != 0 or d.stderr.strip():
        return False, "decode errors: " + d.stderr.strip()[-300:]
    return True, "%s %dx%d + %s audio, %.1f s, decodes cleanly" % (v[0].get("codec_name"), w, h,
                                                                   a[0].get("codec_name"), dur)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def backup(c, name, video_note=""):
    """Copy what is needed to make the video again (script, plan, story, timings, voice, music, contact sheet)
    to backups/<name>/ with a MANIFEST (sha256 of every file, incl. the finished video), commit and push it.
    The MP4 itself is added only with "backup_video": true (the repository may be public)."""
    import shutil
    clip = os.path.join(ROOT, "bounce", "clips", name)
    dest = os.path.join(ROOT, "backups", name)
    items = _clip_files(clip)
    for extra in ("pod_sheet.jpg",):
        if os.path.exists(os.path.join(clip, extra)):
            items.append((os.path.join(clip, extra), extra))
    if c.get("backup_video") and os.path.exists(os.path.join(clip, "out.mp4")):
        items.append((os.path.join(clip, "out.mp4"), "out.mp4"))
    man = {"video": name, "made": time.strftime("%Y-%m-%d %H:%M:%S"), "pod": c["pod_id"], "files": {}}
    for src, arc in items:
        dst = os.path.join(dest, arc)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        man["files"][arc] = {"bytes": os.path.getsize(src), "sha256": _sha(src)}
    out = os.path.join(clip, "out.mp4")
    if os.path.exists(out):
        man["finished_video"] = {"file": "bounce/clips/%s/out.mp4" % name, "bytes": os.path.getsize(out),
                                 "sha256": _sha(out), "check": video_note}
    with open(os.path.join(dest, "MANIFEST.json"), "w", encoding="utf8") as f:
        json.dump(man, f, indent=2)
    with open(os.path.join(dest, "RESTORE.md"), "w", encoding="utf8") as f:
        f.write("# Restore %s\n\nCopy this folder's files back into `bounce/clips/%s/` (the `audio/` folder too), "
                "then:\n\n    python make_video.py pod render %s\n\nMANIFEST.json lists every file with its sha256, "
                "and the sha256 of the finished video.\n" % (name, name, name))
    print("backed up %d files to backups/%s" % (len(items), name), flush=True)
    if c.get("backup_push", True) and os.path.isdir(os.path.join(ROOT, ".git")):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
        run = lambda *a: subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True, env=env)
        run("add", "backups/" + name)
        if run("diff", "--cached", "--quiet").returncode != 0:
            msg = "Backup %s: source files + manifest after GPU render" % name
            if run("commit", "-m", msg).returncode == 0:
                pr = run("push")
                print("backup committed and %s" % ("pushed to GitHub" if pr.returncode == 0 else
                                                   "NOT pushed (%s)" % pr.stderr.strip()[-200:]), flush=True)
        else:
            print("backup unchanged since the last commit", flush=True)


# ------------------------------------------------------------------ render, download, verify, stop
def _download(c, name, attempts=3):
    """Download out.mp4 (skipped when the local copy already matches) + a contact sheet, then verify."""
    clip = os.path.join(ROOT, "bounce", "clips", name)
    rclip = "%s/bounce/clips/%s" % (c["dir"], name)
    out = os.path.join(clip, "out.mp4")
    remote_sha = sh(c, "sha256sum %s/out.mp4 | cut -c1-64" % q(rclip)).strip()
    expect = _expected_seconds(name)
    for k in range(attempts):
        if not (os.path.exists(out) and _sha(out) == remote_sha):
            data = get_bytes(c, rclip + "/out.mp4", label="out.mp4")
            if os.path.exists(out):
                os.replace(out, os.path.join(clip, "out_previous.mp4"))
            with open(out, "wb") as f:
                f.write(data)
        ok, note = verify_video(out, expect)
        if ok and _sha(out) == remote_sha:
            break
        print("check failed (%s), downloading again..." % note, flush=True)
        os.remove(out)
    else:
        raise PodError("the downloaded video failed its checks %d times" % attempts)
    try:
        sh(c, "cd %s && ffmpeg -v error -y -i out.mp4 -vf \"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,"
              "1.45)',scale=216:384,tile=7x4\" -frames:v 1 pod_sheet.jpg" % q(rclip), timeout=25, check=False)
        open(os.path.join(clip, "pod_sheet.jpg"), "wb").write(get_bytes(c, rclip + "/pod_sheet.jpg"))
    except PodError:
        pass
    print("video downloaded and verified: %s\n  -> %s" % (note, out), flush=True)
    return note


def _finish(c, name, pw):
    """Download + verify + QC + back up. If the download keeps failing, hold the pod (its safety net stops it
    later). A QC failure is reported (and logged) - the video is NOT called finished."""
    try:
        note = _download(c, name)
    except PodError:
        pw.hold = True
        raise
    clip = os.path.join(ROOT, "bounce", "clips", name)
    qc_ok = None
    if os.path.exists(os.path.join(clip, "timings.json")):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "bounce", "tools", "qc.py"), clip],
                           capture_output=True, text=True)
        print(r.stdout.rstrip())
        qc_ok = r.returncode == 0
        log_production(c, name, qc=dict(passed=qc_ok))
    backup(c, name, note)
    if qc_ok is False:
        raise PodError("the video downloaded fine but FAILED quality control (see above): fix the plan and render "
                       "again (unchanged scenes are reused on the pod while it is on)")


def cmd_render(c, argv):
    if not argv:
        raise PodError("which video?  pod render <name> [--preview] [--keep-running]")
    name = argv[0]
    preview = "--preview" in argv
    with power(c, keep="--keep-running" in argv, clip=name) as pw:
        ensure_ready(c)
        upload_clip(c, name)
        sync(c, quiet=True)
        eng = _engine(c)
        jobs = int(c["jobs"])
        script = (_render_script(c, name, "540x960", 8, "preview", jobs + 1, eng) if preview else
                  _render_script(c, name, "1080x1920", 24, "final", jobs, eng))
        print("rendering %s on the pod with %s (%s)..." % (name, eng, "preview 540x960" if preview else
                                                          "final 1080x1920"), flush=True)
        start_job(c, "render_" + name, script)
        t_job = time.time()
        _watch(c, name)
        log_production(c, name, render=dict(job_seconds=round(time.time() - t_job), engine=eng,
                                            quality="preview" if preview else "final",
                                            frames_seconds=_TIMES.get("frames_done")))
        _finish(c, name, pw)


_TIMES = {}


def _watch(c, name):
    total = _total_frames(name)
    _TIMES.clear()
    _TIMES["t0"] = time.time()
    code, log = wait_job(c, "render_" + name, every=20, progress=_progress_fn(c, name, total))
    print("\n".join(log.strip().splitlines()[-12:]))
    if code != 0 or "done ->" not in log:
        raise PodError("render failed on the pod (exit %s); see the log above" % code)


def cmd_watch(c, argv):
    """Follow a render that is already running, then download, verify, back up and stop."""
    name = argv[0]
    with power(c, keep="--keep-running" in argv) as pw:
        _watch(c, name)
        _finish(c, name, pw)


def cmd_finish(c, argv):
    """For a render that already finished: download (if needed), verify, back up, stop the pod."""
    name = argv[0]
    if pod_info(c).get("status") != "RUNNING":
        raise PodError("the pod is stopped, and Runpod cleared its disk when it stopped: render again with "
                       " pod render %s" % name)
    with power(c, keep="--keep-running" in argv) as pw:
        code, log = job_state(c, "render_" + name)
        if code is None:
            raise PodError("the render of %s is still running: use  pod watch %s" % (name, name))
        if code != 0 or "done ->" not in log:
            raise PodError("the render of %s failed on the pod (exit %s)" % (name, code))
        _finish(c, name, pw)


def cmd_post(c, argv):
    """Redo only the finishing steps (grade, captions, sound mix, MP4) on the RUNNING pod, reusing its rendered
    frames; then download, verify, QC, back up and stop the pod. (A stopped pod has lost its frames: render.)"""
    name = argv[0]
    if pod_info(c).get("status") != "RUNNING":
        raise PodError("the pod is stopped, so its frames are gone: use  pod render %s" % name)
    with power(c, keep="--keep-running" in argv, clip=name) as pw:
        upload_clip(c, name)
        sync(c, quiet=True)
        script = ("cd %s\nexport TSE_RENDER=local\npython3 bounce/tools/story_render.py bounce/clips/%s --only-post\n"
                  % (q(c["dir"]), q(name)))
        print("finishing %s on the pod again (grade, captions, sound, MP4) from its rendered frames..." % name,
              flush=True)
        start_job(c, "render_" + name, script)
        t_job = time.time()
        _watch(c, name)
        log_production(c, name, post=dict(job_seconds=round(time.time() - t_job)))
        _finish(c, name, pw)


def cmd_backup(c, argv):
    backup(c, argv[0])


def cmd_cancel(c, argv):
    name = argv[0]
    sh(c, "pkill -f 'story_render.py bounce/clips/%s' ; pkill -f blender_render.py ; echo 130 > %s/exit; true"
       % (name, q(job_dir(c, "render_" + name))), check=False)
    print("cancelled the render of %s" % name)
    if "--keep-running" not in argv:
        stop_pod(c, "render cancelled")


def cmd_start(c, argv):
    if start_pod(c):
        ensure_ready(c)
        print("the pod stops itself after %s idle minutes; or run:  python make_video.py pod stop"
              % c.get("idle_minutes", 20))


def cmd_stop(c, argv):
    stop_pod(c, "asked")


COMMANDS = {"status": cmd_status, "gpu": cmd_gpu, "setup": cmd_setup, "sync": cmd_sync, "check": cmd_check,
            "test": cmd_test, "render": cmd_render, "watch": cmd_watch, "finish": cmd_finish, "backup": cmd_backup,
            "post": cmd_post,
            "cancel": cmd_cancel, "start": cmd_start, "stop": cmd_stop}
POWERED = {"setup", "check", "test", "sync"}     # these start the pod when needed and stop it afterwards
NEEDS_RUNNING = {"gpu"}                          # these never start it


def main(argv):
    if not argv or argv[0] not in COMMANDS:
        print(__doc__.split("How it works")[0].strip())
        return 2
    try:
        c = cfg()
        cmd, rest = argv[0], argv[1:]
        if cmd in NEEDS_RUNNING and pod_info(c).get("status") != "RUNNING":
            raise PodError("the pod is stopped (it only runs while rendering). Start it with:  pod start")
        if cmd in POWERED:
            with power(c, keep="--keep-running" in rest):
                if cmd != "setup":
                    ensure_ready(c)
                COMMANDS[cmd](c, [a for a in rest if a != "--keep-running"])
        else:
            COMMANDS[cmd](c, rest)
    except PodError as e:
        print("Runpod: " + str(e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
