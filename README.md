# 👁️ ASCII Eyes by Hassan

A pair of eyes, redrawn one character at a time.

This is a small Python project that takes an ordinary video and replays it as living text art. Warm skin tones paint the face, about 70 different characters handle the shading, and the picture slowly gathers itself on screen before it starts to move.

## 🎬 See it in action

Watch the demo: the animation plays on top while the code is typed in VS Code below.

## ✨ What you get
Scattered reveal: characters pop in at random until the face appears.
Five-shade skin palette: a smooth blend from deep brown to soft cream.
Sharper details: eyes and lashes stay crisp.
No black flashes: the last good frame is held during blackouts.
## 🚀 Quick start
```bash
pip install -r requirements.txt
python ascii_eyes.py
```
Keep her_eyes.mp4 in the same folder as the script. Press Esc to exit.

## 🎛️ Make it yours

All the controls sit at the top of ascii_eyes.py.

Want to change...	Edit
The input video	VIDEO
Level of detail	COLS, FONT_SIZE
Colours	SKIN, BG
Characters used	RAMP
Brightness and crispness	GAMMA, SHARPNESS
Length of the opening reveal	INTRO
Black flash handling	HIDE_BLACKOUTS
## 🧠 Under the hood
OpenCV reads the video and trims the black borders.
Each frame is sharpened and shrunk to a grid of cells.
A cell's brightness decides both its character and its colour.
pygame draws the grid at the video's frame rate.
## 📁 Files
```ascii-eyes/
├── ascii_eyes.py          # the animation
├── 1000105898.mp4         # source video
├── ascii_eyes_vscode.mp4  # demo
├── requirements.txt       # dependencies
└── README.md
```
# Made with Python and curiosity by Hassan (@hassan704x)
