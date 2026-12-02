# Tutorial builder

Renders narrated Thonny-style walkthrough videos for any course's lessons from a JSON spec.

- `render_tutorial.py` — the renderer (Python 3, Pillow, pygments, numpy, kokoro-onnx, soundfile, ffmpeg).
- Specs live with the course: `courses/<code>/tutorial-specs/`, one JSON file per video
  (ICS3U's include `make_specs.py`, the generator used for 5.6).
- Output: `.mp4` (1080p, burned-in captions), `.srt`, `_transcript.txt`. Published videos go in
  `courses/<code>/docs/unit-N/videos/<lesson>/`, with the `.srt` converted to `.vtt`.

## Setup (cloud container)

```bash
pip install -q kokoro-onnx soundfile pygments pillow numpy
mkdir -p /tmp/claude-0/models && cd /tmp/claude-0/models
curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
curl -sSLO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
export KOKORO_MODEL=/tmp/claude-0/models/kokoro-v1.0.int8.onnx KOKORO_VOICES=/tmp/claude-0/models/voices-v1.0.bin
cd <repo>
python3 toolkit/tutorial-builder/render_tutorial.py courses/ics3u/tutorial-specs/5.6_part1.json out/ --preview   # fast, silent check
python3 toolkit/tutorial-builder/render_tutorial.py courses/ics3u/tutorial-specs/5.6_part1.json out/               # full render (~2 min)
```

Options: `--voice am_michael` (default; also af_heart, af_bella, am_adam, bf_emma, bm_george), `--speed 1.0`.

## Spec reference

Top level: `course` (label on the title card, e.g. "ICS4U  ·  Computer Science"), `title`, `subtitle` (backticks render as code chips), `file` (name shown in the Thonny tab),
`output_name`, `code_size` (editor font px: 32 for short programs, 25 for 60+ line files).

Scenes (`type`):
- `title` — `part` (small footer text) + beats with `say`.
- `slide` — `heading`; beats add `bullet` (backticks = code) while saying `say`.
- `code` — optional `code` (starting editor contents; omit to keep the previous scene's code),
  `clear_shell` (default true).

Beat keys (any combination; a beat lasts as long as its narration or typing):
- `say` — spoken narration. `caption` — on-screen text if it should differ (say "len", caption "len()").
- `type_code` — typed at the end of the file. `insert_after: {anchor, text}` — typed after first match.
- `replace: {old, new}` — removes `old`, types `new` in its place. `set_code` — instant replace. `delete`.
- `highlight: [first, last]` — 1-based line range, editor auto-scrolls to it. `[]` clears.
- `run: true` — actually runs the editor code with Python (`stdin` optional); output and tracebacks are real.
- `shell_highlight: ["substr", ...]` — highlight Shell lines containing these, scroll to them.
- `pause`, `hold` — extra seconds.

Speech tips: write `say` for the ear ("len", "reverse equals True", "Value Error"), put symbols in `caption`.
