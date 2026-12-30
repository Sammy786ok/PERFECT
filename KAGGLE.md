# PERFECT — Kaggle CPU Setup

## 1. Start a Kaggle Notebook
- Create a new notebook.
- Select **CPU** in Notebook settings. GPU is not required.
- Turn **Internet** on for gTTS Urdu voice generation.

## 2. Clone and install
```python
!git clone https://github.com/Sammy786ok/PERFECT.git
%cd PERFECT
!pip install -r requirements.txt
```

## 3. Run
```python
!python main.py
```

The output is `output/perfect_character_video.mp4`. Download it from the Kaggle Files panel.

## 4. Write your own script and motions
Edit `story.json`. Put dialogue in `script`. Add motion timeline entries with `start`, `end`, and `type`.

Supported motion types: `idle`, `talk`, `nod`, `sway`, `bounce`, `wave_left`, `wave_right`, `zoom_in`, `zoom_out`.

## Important: single image vs real 2D rig
The repository currently contains one flattened JPG. With only that JPG, the program can animate the mouth overlay and move/rotate/zoom the entire picture. It cannot independently move the boy's arms, hands, head, or legs.

For independent limb animation, prepare these full-canvas transparent PNG layers in `rig_assets/`:
- `background.png`: clean room background with the boy removed.
- `legs.png`, `torso.png`, `left_arm.png`, `right_arm.png`, `left_hand.png`, `right_hand.png`, `head.png`: isolated body parts on transparent backgrounds, all exactly aligned to the same 720x1080 canvas.
- Cover the gaps left behind each removed part by painting/reconstructing the hidden body/background. A flat image does not contain hidden pixels, so this repair is necessary.

Edit pivot points in `rig.json` for shoulder and neck joints. The renderer then rotates the head and arms separately. This is a basic cutout puppet rig, not AI-generated natural motion capture.

## CPU and Internet
Rendering uses CPU. Internet is required for gTTS speech. For longer scripts, rendering may take time and consume Kaggle session storage.
