"""Analyse a reference edit: cuts, per-frame camera motion (= speed-ramp curve), beats, graph.
usage: python3 analyze_reference.py VIDEO.mp4 OUTDIR
needs: pip install opencv-python-headless librosa matplotlib scipy
"""
import cv2, numpy as np, librosa, sys, os, json, subprocess
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.signal import find_peaks
V, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
wav = os.path.join(OUT, "audio.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-vn", "-ac", "1", "-ar", "22050", wav])
# true timestamps (cv2 fps is wrong on VFR files)
pts = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "frame=pts_time",
                      "-of", "csv=p=0", V], capture_output=True, text=True).stdout.split()
pts = np.array([float(p.strip(",")) for p in pts if p.strip(",")])
cap = cv2.VideoCapture(V); prev = ph = None; mot, hd = [], []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (144, 256)), cv2.COLOR_BGR2GRAY)
    h = cv2.normalize(cv2.calcHist([g], [0], None, [32], [0, 256]), None).flatten()
    if prev is not None:
        fl = cv2.calcOpticalFlowFarneback(prev, g, None, .5, 3, 15, 3, 5, 1.2, 0)
        mot.append(float(np.median(np.linalg.norm(fl, axis=2))))
        hd.append(float(cv2.compareHist(ph, h, cv2.HISTCMP_BHATTACHARYYA)))
    else: mot.append(0); hd.append(0)
    prev, ph = g, h
mot, hd = np.array(mot), np.array(hd); t = pts[:len(mot)]
cuts = [i for i in range(1, len(hd)) if hd[i] > .25 and hd[i] > 2.5 * np.median(hd[max(0, i-5):i+5])]
sm = np.convolve(mot, np.ones(3) / 3, "same"); pk, _ = find_peaks(sm, height=3.5, distance=8)
y, sr = librosa.load(wav); oe = librosa.onset.onset_strength(y=y, sr=sr)
tempo, b = librosa.beat.beat_track(onset_envelope=oe, sr=sr); bt = librosa.frames_to_time(b, sr=sr)
ac = librosa.autocorrelate(oe, max_size=200); lag = np.arange(len(ac)) * 512 / sr
res = {"frames": len(mot), "tempo": float(np.atleast_1d(tempo)[0]), "beats": bt.round(2).tolist(),
       "autocorr_lags": lag[np.argsort(ac[10:])[::-1][:6] + 10].round(3).tolist(),
       "cuts_sec": t[cuts].round(2).tolist(), "motion_peaks_sec": t[pk].round(2).tolist()}
print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(OUT, "analysis.json"), "w"))
fig, ax = plt.subplots(2, 1, figsize=(14, 7), sharex=True)
ax[0].plot(t, sm, c="#e33"); ax[0].plot(t[pk], sm[pk], "o", c="k"); ax[0].set_title("camera motion = speed-ramp curve")
ax[1].plot(librosa.times_like(oe, sr=sr), oe, c="#36c"); ax[1].set_title("audio onsets")
for c in t[cuts]: [a.axvline(c, c="k", ls="--", lw=.8) for a in ax]
plt.tight_layout(); plt.savefig(os.path.join(OUT, "curve.png"), dpi=90)
# contact sheets: 4fps overview + frame-numbered sheet of first 2.5s
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-vf", "fps=4,scale=144:-1,tile=10x6", os.path.join(OUT, "sheet_%d.png")])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-t", "2.5", "-vf",
                "scale=240:-1,drawtext=text='%{n}':x=2:y=2:fontsize=16:fontcolor=yellow:box=1,tile=6x10", os.path.join(OUT, "frames_0-2.5s.png")])
