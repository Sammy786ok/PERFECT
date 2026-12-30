# PERFECT — 2D Talking Character Studio

A CPU-based first version of a 2D talking-character video generator. The uploaded character image is used as the base.

## Main workflow

1. Edit **story.json**: write the dialogue and schedule character motions.
2. Run **main.py** in a Kaggle CPU notebook.
3. The program creates an MP4 in **output/**.

## Files

- `story.json` — your editable script, language, image, and motion timeline.
- `main.py` — Python animation and video-rendering engine.
- `requirements.txt` — Python dependencies.
- `KAGGLE.md` — setup and run instructions.

## Current motion support

Talking-mouth overlay, whole-image idle, nod, sway, bounce, zoom in and zoom out. This first version does not yet provide independent arm/hand/leg animation; that requires character-layer separation and 2D rigging.

CPU rendering; no GPU required. Internet is required for gTTS voice generation.
