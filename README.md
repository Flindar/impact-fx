# impact-fx

Hit effects for Blender: ice crystals, shockwave, sparks, lightning and a flash of light. Every frame is calculated from its number. No simulation and no cache, so frames can be rendered in any order.

![Lightning, hit, ice](example.jpg)

## Try it

```
blender -b -P example.py -- 13,18,28,48
```

Without the numbers it renders all 80 frames into `frames/`. Tested with Blender 5.3.1.

## Use it in your scene

```python
from fx import *
setup(color=(.10, .42, 1.0))                       # blue ice; (1.0, .30, .05) looks like fire
effects = [Crystals((0, 0, 0), hit=16), Ring((0, 0, 0), hit=16), Sparks((0, 0, .05), hit=16), Flash((0, 0, 0), hit=16)]
for e in effects: e.update(f)                      # before every frame f
```

`Bolt(top, bottom, start, end)` is the lightning. `hit` is the frame of the impact. Use the same number for the sound and the camera shake, then everything lands together.

## The set

Start here: [character-starter](https://github.com/Flindar/character-starter), a simple viking and a plague doctor, one command to a finished video

1. [blender-shapes](https://github.com/Flindar/blender-shapes): build a detailed object from Python
2. [blender-hand](https://github.com/Flindar/blender-hand): a realistic hand that holds something
3. [impact-fx](https://github.com/Flindar/impact-fx): ice, shockwave, sparks and lightning
4. [mouse-orbit](https://github.com/Flindar/mouse-orbit): turn any model like a person with a mouse
5. [parallel-render](https://github.com/Flindar/parallel-render): render with several Blender processes, stop and resume
6. [studio-hud](https://github.com/Flindar/studio-hud): put it inside a 3D editor panel
7. [hit-sounds](https://github.com/Flindar/hit-sounds): make the sound
8. [html-to-mp4](https://github.com/Flindar/html-to-mp4): turn the page into a video

This is a cleaned up, simplified version of the code behind the character videos on [@8Flindar8](https://x.com/8Flindar8). It was written with Claude. The full characters from the videos are not included.

MIT license.
