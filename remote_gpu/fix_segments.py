"""Re-render only some segments of a video on the Runpod pod (final quality) and download them as near-lossless clips
<outdir>/s<i>.mp4 for bounce/tools/splice_segments.py. The pod is started and always stopped again.

    python remote_gpu/fix_segments.py <clip name> <pod id> <outdir> seg [seg ...]
"""
import json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from remote_gpu import runpod_pod as R  # noqa: E402
NAME, POD, HERE, SEGS = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]), [int(x) for x in sys.argv[4:]]
os.makedirs(HERE, exist_ok=True)
GUARD = float(os.environ.get("FIX_GUARD", "0.78"))   # stop at this episode total (SPENT + this job); CLAUDE.md:
#                                    <= $0.80 without asking; FIX_GUARD only when the user approved more
st = json.load(open(os.path.join(ROOT, "settings.json")))
st.setdefault("runpod", {})["pod_id"] = POD
json.dump(st, open(os.path.join(ROOT, "settings.json"), "w"), indent=2)
before = float(os.environ.get("SPENT", "0"))   # what the episode already spent: the guard is on the episode total
c = R.cfg()
t_start = time.time()
last = 0.0
try:
    with R.power(c, keep=False):
        R.ensure_ready(c)
        R.upload_clip(c, NAME)
        R.sync(c, quiet=True)
        eng = R._engine(c)
        script = """cd %(dir)s
[ -f .gpu_env ] && . ./.gpu_env
export TSE_RENDER=local TSE_ENGINE=%(eng)s
rm -rf .jobs/fixout && mkdir -p .jobs/fixout
for i in %(segs)s; do
  SEG=$i python3 bounce/run.py bounce/clips/%(name)s/story.py --fps 30 --res 1080x1920 --samples 24 --quality final --sheet-only --out .jobs/fixout/s$i > .jobs/fixout/s$i.log 2>&1 || echo "FAIL segment $i"
  n=$(ls .jobs/fixout/s$i/frames/*.png 2>/dev/null | wc -l)
  ffmpeg -v error -y -framerate 30 -i .jobs/fixout/s$i/frames/%%04d.png -c:v libx264 -crf 4 -preset fast -pix_fmt yuv444p .jobs/fixout/s$i.mp4
  echo "segment $i: $n frames"
done
echo FIXJOB_DONE
""" % dict(dir=R.q(c["dir"]), name=NAME, eng=eng, segs=" ".join(map(str, SEGS)))
        R.start_job(c, "fix", script)
        while True:
            time.sleep(20)
            code, log = R.job_state(c, "fix", tail=600)
            p = R.pod_info(c)
            up = (p.get("runtime") or {}).get("uptime") or 0
            cost = up / 3600.0 * 0.57
            print(time.strftime("%H:%M:%S"), "uptime %.1f min, this run $%.3f, episode $%.3f | %s"
                  % (up / 60, cost, before + cost, log.strip().splitlines()[-1] if log.strip() else ""), flush=True)
            if before + cost >= GUARD:
                print("BUDGET GUARD: stopping", flush=True)
                break
            if code is not None:
                print(log[-600:], flush=True)
                break
        for i in SEGS:
            data = R.get_bytes(c, "%s/.jobs/fixout/s%d.mp4" % (c["dir"], i))
            open(os.path.join(HERE, "s%d.mp4" % i), "wb").write(data)
            print("downloaded segment %d: %.1f MB" % (i, len(data) / 1e6), flush=True)
        p = R.pod_info(c)
        last = ((p.get("runtime") or {}).get("uptime") or 0) / 3600.0 * 0.57
finally:
    st = json.load(open(os.path.join(ROOT, "settings.json")))
    st["runpod"]["pod_id"] = "ukdjbax8mkfe71"
    json.dump(st, open(os.path.join(ROOT, "settings.json"), "w"), indent=2)
print("FIX DONE: this run ~$%.3f (pod uptime x $0.57/h)" % last, flush=True)
