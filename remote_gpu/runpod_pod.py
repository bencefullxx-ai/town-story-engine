"""Make videos on a running Runpod Pod using only HTTPS: the Runpod REST API v2 "run a command in a pod" endpoint
(POST https://api.runpod.io/v2/pods/{id}/exec). No SSH, no open ports, no personal computer needed.

    python make_video.py pod status                    pod state, GPU, price per hour, rate-limit quota
    python make_video.py pod gpu                       nvidia-smi inside the pod
    python make_video.py pod setup                     project from GitHub + Blender + libraries on the pod
    python make_video.py pod check                     Blender test frames on the GPU (EEVEE, else Cycles)
    python make_video.py pod sync                      send local changes the GitHub copy does not have yet
    python make_video.py pod test <name> [--seg N]     one segment at 1080x1920 on the GPU, nvidia-smi while it draws
    python make_video.py pod render <name> [--preview] upload the clip, render the whole video, watch, download out.mp4
    python make_video.py pod watch <name>              follow a render that is already running
    python make_video.py pod fetch <name>              download out.mp4 + a contact sheet of a finished render
    python make_video.py pod stop <name>               stop a render on the pod (the pod itself keeps running)

How it works: the pod downloads the project (code + assets) from GitHub at the commit you have pushed; `sync`
sends only files that differ. Each video's own files (plan, story, timings, voice, music) are uploaded in
compressed chunks. Renders run as background jobs on the pod (Blender on the GPU, then captions, sound mix and
MP4 encode with the normal pipeline), so a dropped connection never stops them. The finished MP4 is downloaded in
checked (sha256) chunks.

settings.json:
    "runpod": {"pod_id": "sm539bzevmxeak", "dir": "/workspace/town-story-engine", "jobs": 3, "engine": "auto"}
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
    launcher = ("mkdir -p %(J)s && rm -f %(J)s/exit && printf '%%s\\n' \"$JOB\" > %(J)s/job.sh && "
                "cd %(J)s && setsid nohup bash -c 'bash job.sh; echo $? > exit' > log.txt 2>&1 < /dev/null & "
                "echo started" % {"J": q(J)})
    sh(c, launcher, env={"JOB": script}, timeout=15, retry=False)     # never risk starting a job twice


def job_state(c, name, tail=3000):
    J = job_dir(c, name)
    out = sh(c, "cat %s/exit 2>/dev/null || echo RUNNING; echo ---; tail -c %d %s/log.txt 2>/dev/null"
             % (q(J), tail, q(J)))
    head, _, log = out.partition("\n---\n")
    head = head.strip()
    return (None if head == "RUNNING" else int(head or 1)), log


def wait_job(c, name, every=20, progress=None, limit=6 * 3600):
    t0 = time.time()
    while True:
        code, log = job_state(c, name)
        if code is not None:
            return code, log
        if progress:
            progress(time.time() - t0, log)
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


def cmd_render(c, argv):
    if not argv:
        raise PodError("which video?  pod render <name> [--preview]")
    name = argv[0]
    preview = "--preview" in argv
    upload_clip(c, name)
    sync(c, quiet=True)
    eng = _engine(c)
    jobs = int(c["jobs"])
    script = (_render_script(c, name, "540x960", 8, "preview", jobs + 1, eng) if preview else
              _render_script(c, name, "1080x1920", 24, "final", jobs, eng))
    print("rendering %s on the pod with %s (%s)..." % (name, eng, "preview 540x960" if preview else
                                                      "final 1080x1920"), flush=True)
    start_job(c, "render_" + name, script)
    cmd_watch(c, [name])


def cmd_watch(c, argv):
    name = argv[0]
    total = _total_frames(name)
    code, log = wait_job(c, "render_" + name, every=20, progress=_progress_fn(c, name, total))
    tail = "\n".join(log.strip().splitlines()[-12:])
    print(tail)
    if code != 0 or "done ->" not in log:
        raise PodError("render failed on the pod (exit %s); see the log above" % code)
    cmd_fetch(c, [name])


def cmd_fetch(c, argv):
    name = argv[0]
    clip = os.path.join(ROOT, "bounce", "clips", name)
    rclip = "%s/bounce/clips/%s" % (c["dir"], name)
    sh(c, "cd %s && ffmpeg -v error -y -i out.mp4 -vf \"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,1.45)',"
          "scale=216:384,tile=7x4\" -frames:v 1 pod_sheet.jpg" % q(rclip), timeout=25, check=False)
    out = os.path.join(clip, "out.mp4")
    if os.path.exists(out):
        os.replace(out, os.path.join(clip, "out_previous.mp4"))
    open(out, "wb").write(get_bytes(c, rclip + "/out.mp4", label="out.mp4"))
    try:
        open(os.path.join(clip, "pod_sheet.jpg"), "wb").write(get_bytes(c, rclip + "/pod_sheet.jpg"))
    except PodError:
        pass
    print("done -> " + out)


def cmd_stop(c, argv):
    name = argv[0]
    sh(c, "pkill -f 'story_render.py bounce/clips/%s' ; pkill -f blender_render.py ; echo 130 > %s/exit; true"
       % (name, q(job_dir(c, "render_" + name))), check=False)
    print("stopped the render of %s (the pod keeps running and costs money until you stop it in Runpod)" % name)


COMMANDS = {"status": cmd_status, "gpu": cmd_gpu, "setup": cmd_setup, "sync": cmd_sync, "check": cmd_check,
            "test": cmd_test, "render": cmd_render, "watch": cmd_watch, "fetch": cmd_fetch, "stop": cmd_stop}


def main(argv):
    if not argv or argv[0] not in COMMANDS:
        print(__doc__.split("How it works")[0].strip())
        return 2
    try:
        COMMANDS[argv[0]](cfg(), argv[1:])
    except PodError as e:
        print("Runpod: " + str(e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
