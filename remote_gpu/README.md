# Render on a GPU server (RunPod)

Drawing the frames is the slow part of making a video. On a normal computer a 40-second Short can take hours.
On a rented GPU server it takes minutes. This folder sends the drawing to the server over SSH and brings the
pictures back. Everything else (voice, captions, sound, the final MP4) still happens on your computer.

```
your computer                                   GPU server (RunPod pod)
-------------                                   -----------------------
plan -> bake.json  ---- ssh (tar upload) ---->  Blender 5.2.5 on the NVIDIA card
captions, sound, MP4 <-- ssh (PNG frames) ----  /workspace/town-story-engine/jobs/<job>/frames
```

## One-time setup

1. **Make the key** (once per computer):
   `python make_video.py gpu keygen`
   This prints a **public** key (one line starting `ssh-ed25519`). The private key stays in `~/.ssh` on your
   computer. It is never put in this folder and never uploaded.
2. **Give RunPod the public key:** RunPod -> Settings -> SSH Public Keys -> paste -> Save. Keys are added when a
   pod starts, so restart the pod afterwards. Or paste it into the pod's web terminal:
   `echo "ssh-ed25519 AAAA... town-story-engine-runpod" >> ~/.ssh/authorized_keys`
3. **Get the address:** RunPod -> your pod -> Connect -> **SSH over exposed TCP**. It looks like
   `ssh root@213.173.110.12 -p 40123`. RunPod's other "basic SSH" address (`...@ssh.runpod.io`) only opens a
   terminal and cannot copy files, so it will not work here. If "SSH over exposed TCP" is missing, edit the pod
   and expose TCP port 22.
4. **Save it:** `python make_video.py gpu connect ssh root@213.173.110.12 -p 40123`
5. **Set up the server:** `python make_video.py gpu setup`
   This installs Blender on the pod's `/workspace` volume (which survives restarts), copies the project and tests
   the GPU.

## Making videos on the GPU

```
python make_video.py final my_video --gpu
python make_video.py preview my_video --gpu
```

To always use the server, set `"use": true` in `settings.json` -> `"remote_gpu"`. Add `--local` to draw on your
own computer for one run.

## Commands

| command | what it does |
|---|---|
| `gpu keygen` | makes the key once and prints the public key |
| `gpu connect ssh root@IP -p PORT` | saves the server and logs in to test it |
| `gpu test` | checks the login and shows the GPU, CPUs and disk |
| `gpu setup` | installs Blender and libraries, copies the project, runs `gpu check` |
| `gpu check` | checks that Blender draws on the GPU, then picks EEVEE or Cycles |
| `gpu sync` | copies only changed files (code, sets, new characters) |
| `gpu status` | shows the settings, GPU load and running jobs |
| `gpu clean` | deletes finished job folders on the server |

## EEVEE or Cycles?

The videos are tuned for **EEVEE**. EEVEE needs the NVIDIA *graphics* libraries inside the pod. Some pods start
with only the *compute* libraries. Then `gpu check` reports "EEVEE: not on the GPU" and renders switch to
**Cycles** on the GPU (OptiX). The sets, lights and glow are the same, but shadows are a little softer. To get
EEVEE back:

1. In RunPod, edit the pod.
2. Add the environment variable `NVIDIA_DRIVER_CAPABILITIES` = `all`.
3. Save. The pod restarts and `/workspace` is kept.
4. Run `python make_video.py gpu setup` again.

To force an engine, set `"engine": "eevee"` or `"cycles"` in settings.

## settings.json

```json
"remote_gpu": {
  "host": "213.173.110.12", "port": 40123, "user": "root",
  "key": "~/.ssh/runpod_ed25519",
  "dir": "/workspace/town-story-engine",
  "blender": "/workspace/blender/current/blender",
  "jobs": 3, "engine": "auto", "use": false
}
```

`jobs` is how many segments the server draws at once. 3 suits a 24 GB card. Lower it if the pod has few CPUs.

## When something goes wrong

- **"the server refused the key"**: the public key is not on the pod yet (see step 2), or the pod was not
  restarted after adding it.
- **"did not answer"**: the pod is stopped, or its IP/port changed after a restart. Run `gpu connect` again with
  the new address.
- **"the server's identity changed"**: a new pod is using an old address. Delete that line from
  `~/.ssh/tse_known_hosts`.
- **A cut connection** does not stop a render. Blender keeps going on the server and the client reconnects.
- **Cost:** a pod costs money while it runs, even when idle. Stop it in RunPod when you are done.
  `/workspace` keeps Blender and the project for next time.
