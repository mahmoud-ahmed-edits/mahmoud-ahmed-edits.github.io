---
name: abdo-motion
description: >-
  "عبدو موشن" (Abdo Motion) — Mahmoud's gym/fitness video-editing workflow and the house style "سبيد رامب" (Speed Ramp). Use whenever the user says عبدو موشن, سبيد رامب, speed ramp, hook / هوك, wants a reference edit analysed (cuts, speed curve, graphs, beats), wants a gym reel edited on a song, or continues the 40-second client gym video project.
---

# عبدو موشن — ستايل "سبيد رامب"

Everything learned in the first chat with the user (Mahmoud, video editor). **Talk to him in Egyptian Arabic**, short and practical, tables for timings. He calls the person "يا باشا"-style casual; keep it friendly.

## 0. Quick status (where we stopped)
Project: client gym video → final **40 s vertical reel**.
- Footage: **1080×1920, 50 fps, 48:32 long**, lives in his After Effects on his Mac (external drive). I cannot reach his Mac (no Remote Control folder attached; WeTransfer / Google Drive / Dropbox / Instagram are **blocked by the network** of the cloud env). Chat upload limit is **30 MB**.
- Told him to export from AE → Media Encoder: **two parts** (0–24 s and 24 s–end, Work Area via B/N), H.264, **keep 50 fps**, 1080×1920, VBR 1-pass **6 Mbps** (~18 MB each). Or one file at 4 Mbps (~24 MB). **Raw footage, no music, no effects.**
- Song chosen: **DVRST – Close Eyes** (he uploaded an mp3, 132 s). Song map in §4.
- **Still waiting for:** (1) the footage upload, (2) the exact second the song should start (I proposed 13.47 or 12.97 — see §4).
- Final structure he approved (§3).

## 1. Reference #1 — speed-ramp gym edit (the "سبيد رامب" body style)
15 s, 576×1024 (9:16), 29.97 fps, wide-angle gym footage, one guy changing outfits (black hoodie / white tee / tank).
Song ≈ **120 BPM** → beat 0.5 s, bar 2 s (autocorr lags 0.488 / 0.998 / 1.997). **Every transition sits exactly on a beat**; peak of the speed curve = the cut.

19 shots (on-timeline durations, after speed changes):
| # | from→to (s) | dur | shot |
|---|---|---|---|
| 1 | 0.00→0.47 | 0.5 | wide, hoodie far |
| 2 | 0.47→1.03 | 0.5 | hoodie close from above |
| 3 | 1.03→2.04 | 1 | white tee on box, flag behind |
| 4 | 2.04→4.00 | 2 | rack — long near-frozen slow-mo |
| 5 | 4.00→5.51 | 1.5 | tank top close |
| 6 | 5.51→6.04 | 0.5 | machines (ergometer) |
| 7 | 6.04→8.04 | 2 | white tee, camera orbits |
| 8 | 8.04→9.14 | 1 | hoodie angle 1 |
| 9 | 9.14→10.01 | 1 | hoodie angle 2 |
| 10–18 | 10.01→14.55 | 0.5 each | wide tee, rack, hoodie low, rack back, wide flex, machines, plate, rack, box/flag |
| 19 | 14.55→15.00 | 0.5 | wide hoodie (end) |

Sections: intro 0–1 s (two whips ~0.5 s) · build 1–8 s (**one cut per bar = 2 s**) · pre-drop 8–11.5 s (1 s then 0.5 s) · drop 11.5–15 s (**cut every beat 0.5 s**).

**Curve shape (most important):** asymmetric "saw-tooth", not a symmetric hill:
1. sharp short ramp-up ≈0.25 s before the cut,
2. peak exactly on the cut + heavy **motion blur** (camera **whip pan** hides the cut),
3. longer smooth ease-out ≈0.4 s,
4. slow hold. Numbers: **slow 20–35 %**, **peak 400–800 %**, bezier: hard ease-in before cut, long ease-out after.
- Mid-shot ramp without a cut is allowed on a strong accent (ref had one at 5.5 s).
- Graph: `references/ref1_speed_curve.png`; numbers: `templates/speed_ramp_ref1.json`.
- Shooting advice given: 60 fps+ for smooth slow-mo, whip at start/end of each clip, leave 2–4 s raw per clip (longer for 2 s shots), send raw (no speed/filters), numbered.

## 2. Reference #2 — glitch-flash HOOK (5 s) — user LOVED the demo
Instagram reel (@BGXFILMS, horizontal 720×406, **24 fps**, ≈105 BPM song, hits ~every 2 beats ≈1.1 s, big hit at 4.2 s). Not a classic ramp: **single-frame effect flashes between shots**. Effect vocabulary (all in `scripts/hook_engine.py`):
- `sketch` – inverted hard-threshold B/W "xerox" frame
- `duo_yellow` – inverted yellow/blue duotone · `duo_blue` – bright icy-blue wash · `pink` – colour negative, lavender/pink
- `black` – black frame · `streak` / `streak_gray` – horizontal light-smear whip frame (1–2 f)
- `hud` – tracking-data overlay: thin arcs/lines + tiny "x: 2391 y: 537" labels
- `split` – top half clean / bottom half washed 2nd layer · `strobe` – alternate frames with another clip
- `flicker` – light flicker · `bloom` – exposure glow flash · `zoom` punch-in
- Grade: very dark, crushed blacks, teal shadows, slight desat, vignette.

Frame map (24 fps, 120 frames = 5 s) — implemented in `templates/hook_timeline.json`:
| frames | time | what |
|---|---|---|
| 0–20 | 0–0.87 | flash intro: 5 shots × 1–3 f, separated by duo/sketch/streak/pink/black frames |
| 21–48 | 0.87–2.04 | **hero low-angle slow-mo**, first 7 f strobe with a dark/lights clip |
| 49–74 | 2.04–3.12 | **wide shot + HUD**, sketch/split/duo flashes, then punch-in |
| 75–99 | 3.12–4.17 | bloom flash → clean **exercise** shot |
| 100–104 | 4.17–4.37 | sketch → shot → pink → black → streak (biggest audio hit) |
| 105–119 | 4.37–5.0 | **hero #2** with flicker, bloom on last 2 f |
Clips needed: A dark/ceiling/lights · B,C,D,E four varied (close, back, side, wide) · F hero low-angle · G wide · H exercise · I hero #2.
Do NOT copy the creator's watermark/Instagram logo.

## 3. The client project (approved plan, total 40 s, 9:16 1080×1920)
| part | time | style |
|---|---|---|
| **Hook** | 0 → 5 s | 5 **different** shots from his footage, exact glitch-hook style of §2 |
| **Black screen** | 1.5–2 s | breath before the drop |
| **Body** | → 37 s | rest of the footage piece by piece in the speed-ramp style of §1 (ramps on beats, whips, slow holds, cuts every beat near the end) |
| **Outro** | last 3 s | ask him for name/handle/logo PNG |
Output 9:16 (his footage is vertical; ref #2 was 16:9 — I offered 16:9 if he wants).

## 4. Song: DVRST – Close Eyes
≈**128 BPM**, beat **0.47 s**. 0–20 s quiet build; **drop at 19.97 s** (energy ×5), high energy 20→60 s, quiet 60–80, second build ~80–88, **second drop 89.26 s**, high until ~120.
Proposal sent: hook on end of build, black screen = breath, body's first shot lands on the drop:
- black 1.5 s → song starts at **13.47 s**; black 2 s → starts at **12.97 s**. Body then sits inside 20→51 s of the song. **Waiting for his choice.**
Other picks I suggested: Kordhell – Murder In My Mind (my #1 for glitch), INTERWORLD – METAMORPHOSIS, Hensonn – Sahara.
Spotify: I can't give download links (DRM / ToS). His mp3 came from a ripper site; I work with it for timing, but tell him to **add the song from the Instagram/TikTok music library when posting** (mute original) to avoid muting, or buy the track. Never commit the song or other people's videos to this (public) repo.

## 5. Workflow / tools (cloud container)
```bash
pip install opencv-python-headless librosa matplotlib scipy   # once per container
python3 .claude/skills/abdo-motion/scripts/analyze_reference.py REF.mp4 OUTDIR   # cuts, curve.png, beats, contact sheets
python3 .claude/skills/abdo-motion/scripts/analyze_song.py SONG.mp3              # BPM, energy, drops
python3 -I .claude/skills/abdo-motion/scripts/hook_engine.py TIMELINE.json OUT.mp4  # render the 5 s hook (~40 s render)
```
- Work in the scratchpad; uploads arrive under `/root/.claude/uploads/...`. Send results with SendUserFile (render).
- Hook engine: copy `templates/hook_timeline.json`, fill `clips` with `[path, start, end]` of raw footage, set `audio` + `audio_start`, `size` [1080,1920]. Pick the 5+ best different shots from the first part of his footage (hero low-angle, wide, exercise…).
- Verify every render with a frame-numbered contact sheet (`drawtext %{n}` + `tile`) before sending.
- cv2 reports wrong fps on VFR files → use ffprobe `frame=pts_time`.
- **TODO next:** build the body speed-ramp renderer (time-remap with eased curves + sub-frame blend motion blur — same `sample()` approach as hook_engine, 50 fps source → 30/25 fps out), black-screen gap, outro, then mux song from chosen start, 40 s total.

## المعايير الثابتة
طبّق [EDITOR-STANDARDS.md](../_shared/EDITOR-STANDARDS.md) في كل شغل، من غير ما تغيّر قواعد الستايل نفسه.
