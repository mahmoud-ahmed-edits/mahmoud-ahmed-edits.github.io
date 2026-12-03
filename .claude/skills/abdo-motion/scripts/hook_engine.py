"""Glitch-flash gym hook engine (24fps, frame-accurate).
usage: python3 hook_engine.py timeline.json out.mp4
timeline keys: size [W,H], seconds, audio, audio_start (sec in song), clips {name:[path,start,end]}, timeline [segments]
segment keys: frames, clip, src [a,b], ease lin|out|in|inout, fx sketch|duo_yellow|duo_blue|pink|streak|streak_gray|bloom|black,
  hud 1, hud_tint [B,G,R], strobe [clip, n_frames], split clip, zoom [z0,z1], flicker amt, bloom_end n
"""
import cv2, numpy as np, json, sys, subprocess, random

cfg = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
W, H = cfg["size"]
FPS = 24
rng = random.Random(7)

# ---------- source access ----------
caps, cache = {}, {}
def src_frame(path, t):
    key = (path, round(t, 3))
    if key in cache: return cache[key]
    cap = caps.setdefault(path, cv2.VideoCapture(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
    ok, f = cap.read()
    if not ok: f = np.zeros((H, W, 3), np.uint8)
    f = cover(f)
    if len(cache) > 400: cache.clear()
    cache[key] = f
    return f

def cover(f, zoom=1.0):
    h, w = f.shape[:2]
    s = max(W / w, H / h) * zoom
    f = cv2.resize(f, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y, x = (f.shape[0] - H) // 2, (f.shape[1] - W) // 2
    return f[y:y + H, x:x + W]

def ease(u, kind):
    if kind == "out":   return 1 - (1 - u) ** 3      # fast start -> slow end (ramp out of a cut)
    if kind == "in":    return u ** 3
    if kind == "inout": return 3 * u * u - 2 * u ** 3
    return u

def sample(clip, i, n, seg):
    """frame i of n in segment -> source frame with speed curve + motion blur"""
    path, s0, s1 = clip
    a, b = seg.get("src", [0, 1])           # portion of the clip used (0..1)
    S0, S1 = s0 + (s1 - s0) * a, s0 + (s1 - s0) * b
    u0, u1 = i / n, (i + 1) / n
    k = seg.get("ease", "lin")
    t0 = S0 + (S1 - S0) * ease(u0, k)
    t1 = S0 + (S1 - S0) * ease(u1, k)
    span = abs(t1 - t0)
    if span > 1.5 / 30:                    # fast part: blend sub-frames = motion blur
        m = min(8, int(span * 30) + 1)
        acc = sum(src_frame(path, t0 + (t1 - t0) * j / m).astype(np.float32) for j in range(m))
        f = acc / m
    else:
        f = src_frame(path, t0).astype(np.float32)
    z = seg.get("zoom")
    if z: f = cover(f.astype(np.uint8), z[0] + (z[1] - z[0]) * u0).astype(np.float32)
    return f

# ---------- look ----------
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.55 * (((xx - W/2)/(W/2))**2 + ((yy - H/2)/(H/2))**2) / 2)[..., None]
def grade(f):
    """dark teal cinematic: crushed blacks, cool shadows, slightly desaturated"""
    f = f / 255.0
    g = f.mean(2, keepdims=True)
    f = g + (f - g) * 0.8
    f = np.clip((f - 0.05) * 1.2, 0, 1) ** 1.4
    f = f * VIG
    shadow = (1 - f) ** 3
    f = f + shadow * np.array([0.05, 0.035, -0.01])   # BGR: teal in shadows
    return np.clip(f * 255, 0, 255)

def gray(f): return cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)

def fx_sketch(f):                       # inverted hard-threshold "xerox" frame
    v = np.clip((255 - gray(f) - 110) * 2.6, 0, 255)
    v = cv2.GaussianBlur(v, (0, 0), 0.6)
    return np.dstack([v] * 3)

def fx_duo_yellow(f):                   # inverted yellow/blue duotone
    v = (255 - gray(f)) / 255.0
    v = np.clip((v - .3) * 1.6, 0, 1)
    blue, yel = np.array([150, 50, 30]), np.array([30, 150, 190])   # BGR
    out = blue + (yel - blue) * v[..., None]
    return out + np.random.default_rng(rng.randint(0, 999)).normal(0, 10, out.shape)

def fx_duo_blue(f):                     # bright cool blue wash
    v = np.clip(gray(f) / 255.0 * 1.8 + 0.12, 0, 1) ** 0.8
    navy, ice = np.array([60, 25, 10]), np.array([255, 200, 120])
    return navy + (ice - navy) * v[..., None]

def fx_pink(f):                         # colour negative, lavender/pink
    n = 255 - f
    return np.clip(n * np.array([1.0, 0.82, 0.97]) + 10, 0, 255)

def fx_streak(f, color=True):           # light-smear whip frame
    b = cv2.blur(np.clip(f * 2.2, 0, 255), (181, 3))
    b = cv2.blur(b, (121, 1))
    if not color:
        b = np.dstack([255 - gray(b)] * 3); b = np.clip((b - 60) * 1.6, 0, 255)
    else:
        b = np.clip(b * np.array([1.2, 0.55, 0.85]) * 0.8, 0, 255)
        line = cv2.blur(np.clip(f - 170, 0, 255) * 4, (301, 1))
        b = np.clip(b + line, 0, 255)
    return b

def fx_bloom(f, k=1.0):
    hi = np.clip(f - 150, 0, 255)
    glow = cv2.GaussianBlur(hi, (0, 0), 25)
    return np.clip(f * (1 + 0.6 * k) + glow * 2.5 * k, 0, 255)

def fx_black(f): return np.zeros_like(f)

def fx_split(top, bot):                 # top clean / bottom washed second layer
    out = top.copy(); h = H // 2
    b = bot[h:] * 0.55 + 110
    out[h:] = b
    return out

# HUD: tracking-data overlay (arcs, lines, tiny coord labels)
def make_hud(seed=3):
    r = np.random.default_rng(seed)
    hud = np.zeros((H, W), np.uint8)
    S = max(W, H) / 720
    for _ in range(6):
        c = (int(r.uniform(-.2, 1.2) * W), int(r.uniform(-.2, 1.2) * H))
        rad = int(r.uniform(.3, .9) * max(W, H))
        cv2.ellipse(hud, c, (rad, int(rad * r.uniform(.4, 1))), r.uniform(0, 180), 0, r.uniform(90, 300), 255, 1, cv2.LINE_AA)
    pts = [(int(r.uniform(0, W)), int(r.uniform(0, H))) for _ in range(14)]
    for i in range(len(pts) - 1):
        if r.random() < .6: cv2.line(hud, pts[i], pts[i + 1], 200, 1, cv2.LINE_AA)
    for p in pts + [(int(r.uniform(0, W)), int(r.uniform(0, H))) for _ in range(18)]:
        cv2.putText(hud, f"x: {r.integers(100,3000)} y: {r.integers(100,2000)}", p,
                    cv2.FONT_HERSHEY_PLAIN, 0.55 * S, 230, 1, cv2.LINE_AA)
        cv2.circle(hud, p, 2, 255, -1)
    return hud.astype(np.float32)[..., None] / 255.0
HUDS = [make_hud(s) for s in (3, 4, 5)]
def fx_hud(f, i, tint=None):
    h = HUDS[i % 3]
    col = np.array(tint or [255, 255, 255], np.float32)
    return f * (1 - h * .8) + col * h * .8

def flicker(f, i, amt):
    return f * (1 + amt * (rng.random() - .5) * 2)

FX = dict(sketch=fx_sketch, duo_yellow=fx_duo_yellow, duo_blue=fx_duo_blue, pink=fx_pink,
          streak=lambda f: fx_streak(f, True), streak_gray=lambda f: fx_streak(f, False),
          bloom=fx_bloom, black=fx_black)

# ---------- render ----------
clips = {k: (v[0], v[1], v[2]) for k, v in cfg["clips"].items()}
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-"] + (["-ss", str(cfg.get("audio_start", 0)), "-i", cfg["audio"]] if cfg.get("audio") else []) +
                      ["-map", "0:v"] + (["-map", "1:a", "-af", f"afade=out:st={cfg['seconds']-0.25}:d=0.25"] if cfg.get("audio") else []) +
                      ["-t", str(cfg["seconds"]), "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", OUT], stdin=subprocess.PIPE)
gi = 0
for seg in cfg["timeline"]:
    n = seg["frames"]
    for i in range(n):
        f = sample(clips[seg["clip"]], i, n, seg)
        f = grade(f)
        if seg.get("strobe") and i < seg["strobe"][1] and i % 2 == 1:      # alternate with another clip
            f = grade(sample(clips[seg["strobe"][0]], i, n, seg))
        if seg.get("split"):
            f = fx_split(f, grade(sample(clips[seg["split"]], i, n, seg)))
        if seg.get("fx"): f = FX[seg["fx"]](f)
        if seg.get("hud"): f = fx_hud(f, gi, seg.get("hud_tint"))
        if seg.get("flicker"): f = flicker(f, i, seg["flicker"])
        if seg.get("bloom_end") and i >= n - seg["bloom_end"]: f = fx_bloom(f, 1.2)
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        gi += 1
ff.stdin.close(); ff.wait()
print("frames", gi, "=", round(gi / FPS, 3), "s ->", OUT)
