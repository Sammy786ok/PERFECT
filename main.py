import json
import math
import os
import glob
import numpy as np
from PIL import Image, ImageDraw
from gtts import gTTS
from moviepy.editor import ImageSequenceClip, AudioFileClip

ROOT = os.path.dirname(os.path.abspath(__file__))

def load_config():
    path = os.path.join(ROOT, "story.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def find_character_image(config):
    requested = config["project"].get("image", "")
    candidates = [
        os.path.join(ROOT, requested),
        os.path.join(ROOT, "character.png"),
        os.path.join(ROOT, "character.jpg"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    images = []
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        images.extend(glob.glob(os.path.join(ROOT, ext)))
    if images:
        return images[0]
    raise FileNotFoundError("Character image not found. Put the image in the project folder.")

def make_voice(text, language, destination):
    print("Creating speech audio...")
    lang = {"ur": "ur", "ur-PK": "ur", "en": "en", "hi": "hi"}.get(language, "ur")
    gTTS(text=text, lang=lang, slow=False).save(destination)
    return destination

def get_motion(motions, t):
    for item in motions:
        if float(item.get("start", 0)) <= t < float(item.get("end", 0)):
            return item.get("type", "idle")
    return "idle"

def animate_frame(source, t, audio_level, config, size):
    w, h = size
    motion = get_motion(config.get("motions", []), t)
    frame = source.copy()

    # Whole-image movements: CPU-only 2D motion, not true body-part rigging.
    dx = dy = angle = 0.0
    scale = 1.0
    if motion == "nod":
        angle = 1.8 * math.sin(t * 5.0)
        dy = 5 * math.sin(t * 5.0)
    elif motion == "sway":
        angle = 2.0 * math.sin(t * 2.7)
        dx = 9 * math.sin(t * 2.7)
    elif motion == "bounce":
        dy = -10 * abs(math.sin(t * 4.0))
    elif motion == "zoom_in":
        scale = 1.0 + min(0.10, (t % 4.0) * 0.025)
    elif motion == "zoom_out":
        scale = 1.10 - min(0.10, (t % 4.0) * 0.025)

    if abs(angle) > 0.01:
        frame = frame.rotate(angle, resample=Image.Resampling.BICUBIC)
    if abs(scale - 1.0) > 0.001:
        nw, nh = int(w * scale), int(h * scale)
        frame = frame.resize((nw, nh), Image.Resampling.LANCZOS)
        left = max(0, (nw - w) // 2)
        top = max(0, (nh - h) // 2)
        frame = frame.crop((left, top, left + w, top + h))
    if dx or dy:
        canvas = Image.new("RGB", (w, h), (12, 15, 30))
        canvas.paste(frame, (int(dx), int(dy)))
        frame = canvas

    # Simple mouth overlay. Position/size can be calibrated in story.json.
    character = config.get("character", {})
    cx, cy = character.get("mouth_center", [0.50, 0.428])
    mw, mh = character.get("mouth_size", [0.105, 0.052])
    threshold = float(character.get("mouth_open_threshold", 0.018))
    opening = max(0.0, min(1.0, (audio_level - threshold) * 22.0))
    mouth_h = max(2, int(h * mh * opening))

    if mouth_h >= 3:
        center_x = int(w * cx + dx)
        center_y = int(h * cy + dy)
        mouth_w = int(w * mw)
        draw = ImageDraw.Draw(frame)
        box = (
            center_x - mouth_w // 2,
            center_y - mouth_h // 2,
            center_x + mouth_w // 2,
            center_y + mouth_h // 2
        )
        draw.ellipse(box, fill=(91, 17, 30), outline=(135, 48, 55), width=2)
    return frame

def main():
    config = load_config()
    image_path = find_character_image(config)
    title = config["project"].get("title", "Talking Character")
    language = config["project"].get("language", "ur")
    fps = int(config["project"].get("fps", 24))
    script = config.get("script", "").strip()

    if not script:
        raise ValueError("Please write your dialogue in story.json under script.")

    output_path = os.path.join(ROOT, config["project"].get("output", "output/video.mp4"))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    audio_path = os.path.join(ROOT, "temp_voice.mp3")
    os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)

    print("Project:", title)
    print("Character image:", os.path.basename(image_path))
    make_voice(script, language, audio_path)

    audio = AudioFileClip(audio_path)
    duration = audio.duration
    print("Speech duration:", round(duration, 2), "seconds")

    source = Image.open(image_path).convert("RGB")
    source = source.resize((720, 1080), Image.Resampling.LANCZOS)
    frames = []
    total_frames = int(math.ceil(duration * fps))

    # Read audio loudness in small windows to animate the mouth.
    audio_array = audio.to_soundarray(fps=22050)
    if audio_array.ndim == 2:
        audio_array = audio_array.mean(axis=1)
    samples_per_frame = max(1, int(22050 / fps))

    print("Rendering frames on CPU...")
    for index in range(total_frames):
        start = index * samples_per_frame
        chunk = audio_array[start:start + samples_per_frame]
        level = float(np.sqrt(np.mean(chunk ** 2))) if len(chunk) else 0.0
        t = index / fps
        frame = animate_frame(source, t, level, config, source.size)
        frames.append(np.asarray(frame))
        if index % (fps * 3) == 0:
            print("Rendered", index, "/", total_frames, "frames")

    print("Encoding MP4...")
    video = ImageSequenceClip(frames, fps=fps).set_audio(audio)
    video.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=fps,
        preset="ultrafast",
        threads=2
    )

    video.close()
    audio.close()
    if os.path.exists(audio_path):
        os.remove(audio_path)

    print("\nDONE! Video saved to:", output_path)
    print("Note: this first version animates the whole 2D image and mouth.")
    print("Independent hands, arms, legs and realistic facial rigging are a later stage.")

if __name__ == "__main__":
    main()
