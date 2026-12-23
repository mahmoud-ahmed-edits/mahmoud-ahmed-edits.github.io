# Notes for working on this portfolio

Static site served by GitHub Pages: `index.html`, `css/style.css`, `js/script.js`.
The owner mostly views it on an **iPhone**: Safari and in-app browsers (LinkedIn, Instagram).
Chromium tests passing is not enough: think about WebKit for every animation change.

## Rules learned the hard way (December 2026)

### 1. Never rely on `animation-fill-mode: forwards` for an element's final position
The hero name ("Mahmoud Ahmed.") sat on top of "Professional Video Editor" on iPhone.
Cause: each `.float-text .word` runs two animations, `wordIn` (transform) with `forwards`,
then `floaty` (the `translate` property). Safari drops the `forwards` fill once `floaty`
starts, so the word falls back to its base style `translateY(45%)` and ends up ~22px low.

Fix in place, keep it:
- The **base style** of `.js .float-text.in .word` is the finished state (`opacity: 1; transform: none`).
- `wordIn` has explicit `from` keyframes and uses `backwards` fill.
- Same pattern for `.hl::after` (`hlDraw`).

For any new animation: put the end state in the normal CSS and animate *from* the start state.

### 2. Don't add `will-change` / `backface-visibility: hidden` to inline text
A "smooth out animation glitches" commit added them to `.float-text .word` and `.float-soft`,
and the page glitched in iPhone browsers. It was reverted. Leave the text animations as they are.

### 3. Bump the cache version on every CSS/JS change
`index.html` loads `css/style.css?v=N` and `js/script.js?v=N`. In-app browsers cache hard,
so increase N with every change, or the owner keeps seeing the old file and thinks the fix failed.

### 4. Language switch (English/Arabic) must not replay animations
`applyLang(lang, true)` in `script.js`: headings already shown get `--d: -1.3s` so they swap text
in place; `html.lang-live` stops the highlight/mark redraws; the Cairo font is preloaded;
the scroll position is kept. In RTL, bars and highlights grow from the right.

### 5. Debug from the owner's screen recordings
Pull frames with ffmpeg (`fps=2,scale=240:-1,tile=8x3`) and measure offsets; that is how the
22px stuck offset was found. Don't revert working code on a guess: confirm the cause first.

## Working with the owner
- Talks in Egyptian Arabic; reply in Arabic, plainly, without git jargon ("Pull Request" etc.).
- Wants minimal changes: fix only the bug, don't change content, design or anything else.
- Changes go live by merging into `main`.
