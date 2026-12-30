# PERFECT — 2D Talking Character Studio

CPU-based 2D character video generator for Kaggle.

## How to use
1. Edit `story.json`: write the Urdu dialogue and set a timeline of motions.
2. Run the project on a Kaggle CPU notebook using the instructions in `KAGGLE.md`.
3. Download `output/perfect_character_video.mp4`.

## Main files
- `story.json`: dialogue, voice language, image, timing, and motion instructions.
- `main.py`: CPU animation and MP4 renderer.
- `rig.json`: joint pivot coordinates for the layered puppet.
- `rig_assets/README.md`: instructions for preparing character layers.
- `requirements.txt`: Python dependencies.
- `KAGGLE.md`: Kaggle setup.

## Motion commands
`idle`, `talk`, `nod`, `sway`, `bounce`, `wave_left`, `wave_right`, `zoom_in`, `zoom_out`.

## Important limitation
The repository initially contains one flattened JPG. With only that image, the program can animate a mouth overlay and move/rotate/zoom the complete picture. It cannot independently move limbs.

For independent head and arm animation, add the transparent aligned PNG layers described in `rig_assets/README.md`, plus a clean background plate. The renderer automatically uses layered-rig mode when all required files are present; otherwise it uses the single-image fallback.

This is a CPU-based cutout puppet renderer, not AI motion capture. Natural walking, finger movement, and precise phoneme-level lip sync are not included yet. gTTS requires Kaggle Internet access.
