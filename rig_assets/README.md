# Rig layer preparation

The current uploaded JPG is one flattened image. Independent body-part motion requires separated transparent PNG layers; the renderer cannot infer hidden pixels behind overlapping arms or clothes.

Create a 720x1080 transparent PNG for each layer, all aligned to the same canvas:
- background.png — room/background with character removed (clean plate).
- legs.png
- torso.png
- left_arm.png
- right_arm.png
- left_hand.png
- right_hand.png
- head.png

Each body-part PNG must contain only that part, with transparent pixels everywhere else. Reconstruct hidden areas behind arms/torso so gaps do not appear during movement. Keep each part in its original position on the shared canvas.

Use an image editor such as Photopea (https://www.photopea.com/) to make selections, create transparent layers, and repair the background. Upload the resulting PNGs into this folder in GitHub.

Then edit rig.json pivot coordinates. Coordinates are normalized from 0 to 1:
- head: neck pivot
- left_arm/right_arm: shoulder pivots
- hands/torso/legs: approximate joint pivots

The Python renderer automatically switches to layered-rig mode only when every required layer exists. Otherwise it safely uses the single-image fallback.

This is a simple 2D cutout puppet. Natural walking, finger motion, accurate lip-sync phonemes, and expressive face animation require more detailed artwork/rigging and are not claimed by this starter rig.
