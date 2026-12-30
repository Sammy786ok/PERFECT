import json
import math
import os
import glob
import numpy as np
from PIL import Image, ImageDraw
from gtts import gTTS
from moviepy.editor import ImageSequenceClip, AudioFileClip

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H = 720, 1080
PARTS = ["legs", "torso", "left_arm", "right_arm", "left_hand", "right_hand", "head"]

def load_json(name):
    with open(os.path.join(ROOT, name), "r", encoding="utf-8") as f:
        return json.load(f)

def find_image(config):
    requested = config["project"].get("image", "")
    candidates = [os.path.join(ROOT, requested), os.path.join(ROOT, "character.png"),
                  os.path.join(ROOT, "character.jpg")]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        found = glob.glob(os.path.join(ROOT, ext))
        if found:
            return found[0]
    raise FileNotFoundError("Character image missing from repository.")

def make_voice(text, language, destination):
    lang = {"ur": "ur", "ur-PK": "ur", "en": "en", "hi": "hi"}.get(language, "ur")
    print("Creating speech with gTTS (Internet required)...")
    gTTS(text=text, lang=lang, slow=False).save(destination)

def active_motion(motions, t):
    for item in motions:
        if float(item.get("start", 0)) <= t < float(item.get("end", 0)):
            return item
    return {"type": "idle"}

def load_rig():
    path = os.path.join(ROOT, "rig_assets")
    bg_path = os.path.join(path, "background.png")
    if not os.path.isfile(bg_path):
        return None
    layers = {}
    for part in PARTS:
        p = os.path.join(path, part + ".png")
        if not os.path.isfile(p):
            return None
        layers[part] = Image.open(p).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    background = Image.open(bg_path).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    rig = load_json("rig.json")
    return background, layers, rig

def rotate_layer(layer, pivot, angle):
    if abs(angle) < 0.01:
        return layer
    px, py = int(pivot[0] * W), int(pivot[1] * H)
    return layer.rotate(angle, resample=Image.Resampling.BICUBIC,
                        center=(px, py), expand=False)

def draw_rig_frame(t, motion, config, rig_data, audio_level):
    background, layers, rig = rig_data
    canvas = background.copy()
    kind = motion.get("type", "idle")
    strength = float(motion.get("strength", 1.0))
    phase = t * 2.0 * math.pi

    # Small body bob and torso/head movements.
    bob = 0
    head_angle = 0
    left_angle = 0
    right_angle = 0
    if kind in ("talk", "wave_left", "wave_right", "nod", "sway", "bounce"):
        bob = 3.0 * math.sin(phase * 1.3) * strength
    if kind == "nod":
        head_angle = 5.0 * math.sin(phase * 1.8) * strength
    elif kind == "sway":
        head_angle = 3.5 * math.sin(phase) * strength
    elif kind == "wave_left":
        left_angle = -28 + 18 * math.sin(phase * 2.4)
    elif kind == "wave_right":
        right_angle = 28 + 18 * math.sin(phase * 2.4)
    elif kind == "bounce":
        bob = -12 * abs(math.sin(phase * 1.5)) * strength

    angles = {"head": head_angle, "left_arm": left_angle, "right_arm": right_angle, "left_hand": left_angle, "right_hand": right_angle}
    order = ["legs", "torso", "left_arm", "right_arm", "left_hand", "right_hand", "head"]
    for part in order:
        pivot = rig.get("pivots", {}).get(part, [0.5, 0.5])
        layer = rotate_layer(layers[part], pivot, angles.get(part, 0))
        dy = int(bob) if part in ("torso", "left_arm", "right_arm", "left_hand", "right_hand", "head") else 0
        canvas.alpha_composite(layer, (0, dy))

    # Audio-energy mouth overlay. Tune normalized coordinates in story.json.
    char = config.get("character", {})
    cx, cy = char.get("mouth_center", [0.50, 0.428])
    mw, mh = char.get("mouth_size", [0.105, 0.052])
    threshold = float(char.get("mouth_open_threshold", 0.018))
    opening = max(0.0, min(1.0, (audio_level - threshold) * 22.0))
    mouth_h = max(0, int(H * mh * opening))
    if mouth_h >= 3:
        draw = ImageDraw.Draw(canvas)
        x, y = int(W * cx), int(H * cy + bob)
        mouth_w = int(W * mw)
        draw.ellipse((x-mouth_w//2, y-mouth_h//2, x+mouth_w//2, y+mouth_h//2),
                     fill=(91, 17, 30, 255), outline=(135, 48, 55, 255), width=2)
    return canvas.convert("RGB")

def draw_fallback_frame(source, t, motion, config, audio_level):
    # Fallback for the original single image: whole-image effects only.
    kind = motion.get("type", "idle")
    frame = source.copy()
    dx = dy = angle = 0.0
    scale = 1.0
    if kind == "nod":
        angle, dy = 1.8 * math.sin(t * 5), 5 * math.sin(t * 5)
    elif kind == "sway":
        angle, dx = 2 * math.sin(t * 2.7), 9 * math.sin(t * 2.7)
    elif kind == "bounce":
        dy = -10 * abs(math.sin(t * 4))
    elif kind == "zoom_in":
        scale = 1 + min(.10, (t % 4) * .025)
    elif kind == "zoom_out":
        scale = 1.10 - min(.10, (t % 4) * .025)
    if angle:
        frame = frame.rotate(angle, resample=Image.Resampling.BICUBIC)
    if scale != 1:
        nw, nh = int(W * scale), int(H * scale)
        frame = frame.resize((nw, nh), Image.Resampling.LANCZOS)
        left, top = max(0, (nw-W)//2), max(0, (nh-H)//2)
        frame = frame.crop((left, top, left+W, top+H))
    if dx or dy:
        canvas = Image.new("RGB", (W, H), (12, 15, 30))
        canvas.paste(frame, (int(dx), int(dy)))
        frame = canvas
    char = config.get("character", {})
    cx, cy = char.get("mouth_center", [.50, .428])
    mw, mh = char.get("mouth_size", [.105, .052])
    threshold = float(char.get("mouth_open_threshold", .018))
    opening = max(0, min(1, (audio_level-threshold)*22))
    mouth_h = int(H*mh*opening)
    if mouth_h >= 3:
        draw = ImageDraw.Draw(frame)
        x, y = int(W*cx+dx), int(H*cy+dy)
        mouth_w = int(W*mw)
        draw.ellipse((x-mouth_w//2,y-mouth_h//2,x+mouth_w//2,y+mouth_h//2),
                     fill=(91,17,30), outline=(135,48,55), width=2)
    return frame

def main():
    config = load_json("story.json")
    image_path = find_image(config)
    script = config.get("script", "").strip()
    if not script:
        raise ValueError("Write your dialogue in story.json -> script.")
    fps = int(config["project"].get("fps", 24))
    output_path = os.path.join(ROOT, config["project"].get("output", "output/perfect_character_video.mp4"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    audio_path = os.path.join(ROOT, "temp_voice.mp3")
    make_voice(script, config["project"].get("language", "ur"), audio_path)

    audio = AudioFileClip(audio_path)
    duration = audio.duration
    samples = audio.to_soundarray(fps=22050)
    if samples.ndim == 2:
        samples = samples.mean(axis=1)
    per_frame = max(1, int(22050 / fps))

    rig_data = load_rig()
    source = Image.open(image_path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    if rig_data:
        print("MODE: layered 2D rig (independent head and arm rotation)")
    else:
        print("MODE: single-image fallback")
        print("For independent limbs, prepare the transparent layers listed in rig_assets/README.md")

    frames = []
    total = int(math.ceil(duration * fps))
    print("Rendering on CPU:", total, "frames")
    for i in range(total):
        t = i / fps
        chunk = samples[i*per_frame:(i+1)*per_frame]
        level = float(np.sqrt(np.mean(chunk**2))) if len(chunk) else 0.0
        motion = active_motion(config.get("motions", []), t)
        if rig_data:
            frame = draw_rig_frame(t, motion, config, rig_data, level)
        else:
            frame = draw_fallback_frame(source, t, motion, config, level)
        frames.append(np.asarray(frame))
        if i % (fps*3) == 0:
            print("Rendered", i, "/", total)

    clip = ImageSequenceClip(frames, fps=fps).set_audio(audio)
    clip.write_videofile(output_path, codec="libx264", audio_codec="aac",
                         fps=fps, preset="ultrafast", threads=2)
    clip.close()
    audio.close()
    if os.path.exists(audio_path):
        os.remove(audio_path)
    print("SUCCESS:", output_path)

if __name__ == "__main__":
    main()
