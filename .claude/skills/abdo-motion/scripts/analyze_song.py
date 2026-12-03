"""Song map: BPM, beat grid, energy per 4s, drop times.  usage: python3 analyze_song.py SONG.mp3"""
import librosa, numpy as np, sys
y, sr = librosa.load(sys.argv[1]); oe = librosa.onset.onset_strength(y=y, sr=sr)
tm, b = librosa.beat.beat_track(onset_envelope=oe, sr=sr); bt = librosa.frames_to_time(b, sr=sr)
print("tempo", np.atleast_1d(tm)[0], "beat_sec", round(float(np.median(np.diff(bt))), 3))
r = librosa.feature.rms(y=y, hop_length=256)[0]; t = librosa.times_like(r, sr=sr, hop_length=256)
for s in range(0, int(t[-1]), 4): print(f"{s:4d}s energy {r[(t>=s)&(t<s+4)].mean():.3f}")
d = np.diff(np.convolve(r, np.ones(9)/9, "same")); drops = t[np.argsort(d)[::-1][:5]]
print("biggest energy jumps (drops):", sorted(np.round(drops, 2).tolist()))
np.save(sys.argv[1] + ".beats.npy", bt)
