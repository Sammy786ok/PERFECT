# Run PERFECT on Kaggle (CPU)

1. Open a new Kaggle Notebook.
2. In Notebook settings, select **CPU** (GPU is not required).
3. Turn **Internet** on because gTTS needs internet to create Urdu speech.
4. Clone this public repository:

```python
!git clone https://github.com/Sammy786ok/PERFECT.git
%cd PERFECT
```

5. Install dependencies:

```python
!pip install -r requirements.txt
```

6. Edit `story.json` in GitHub before running, or edit it in the Kaggle notebook.
7. Run the animation generator:

```python
!python main.py
```

8. The MP4 will be created at `output/perfect_character_video.mp4`. Download it from the Kaggle notebook Files panel.

## Write your own story and motions

Edit the `script` field in `story.json` to change what the character says.

Edit the `motions` list to schedule movements. Each motion has:
- `start`: start time in seconds
- `end`: end time in seconds
- `type`: idle, nod, sway, bounce, zoom_in, or zoom_out

## Important limitation of version 1

This version uses the uploaded flat image. It can animate the mouth overlay and move/tilt/zoom the complete image. It does **not** yet animate separate arms, hands, legs, eyes, or facial muscles. Those require separating the character into layers and building a 2D rig in a later version.

The renderer uses CPU. Internet is needed only for Google Text-to-Speech (gTTS).