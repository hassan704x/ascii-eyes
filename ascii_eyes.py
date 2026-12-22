import os
import sys

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"   # pygame ka message band

import pygame
import cv2
import numpy as np

print("ascii-eyes by Hassan | Esc to close")

# ---------- SETTINGS ----------
VIDEO = "her_eyes.mp4"     # keep the video next to this file
COLS = 180                   # ascii characters per row (more = more detail)
FONT_SIZE = 10
BG = (12, 7, 10)             # warm near-black background
INTRO = 5.0                  # seconds for the "draw-in" effect
RAMP = " .'`,:;-~+=<>i!lI?][}{1tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"  # dark -> bright
# skin colours, from shadow to highlight
SKIN = [(70, 35, 30), (130, 70, 52), (188, 116, 84), (226, 160, 122), (255, 214, 184)]
GAMMA = 1.0                  # below 1 = brighter, above 1 = deeper shadows
SHARPNESS = 0.8              # 0 = off, higher = crisper eyes and lashes
HIDE_BLACKOUTS = True        # hold last frame during black flashes
# ------------------------------


def find_box(path):
    cap = cv2.VideoCapture(path)
    y0 = x0 = 10 ** 9
    y1 = x1 = 0
    n = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if n % 20 == 0:
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            ys, xs = np.where(g > 12)
            if len(ys):
                y0, y1 = min(y0, ys.min()), max(y1, ys.max())
                x0, x1 = min(x0, xs.min()), max(x1, xs.max())
        n += 1
    cap.release()
    if y1 == 0:
        sys.exit(f"Video didn't open or its complete black!: {path}")
    return y0, y1 + 1, x0, x1 + 1


def load_frames(path, cell_ratio):
    y0, y1, x0, x1 = find_box(path)
    rows = max(1, int(COLS * (y1 - y0) / (x1 - x0) * cell_ratio))
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    raw, bright = [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        bright.append(g.mean())
        small = cv2.resize(g, (COLS, rows), interpolation=cv2.INTER_AREA)
        raw.append(small.astype(np.float32))
    cap.release()

    # one fixed contrast range for the whole video (no per-frame boost)
    dark = np.array(bright) < np.median(bright) * 0.4
    good = np.stack([r for r, d in zip(raw, dark) if not d])
    lo, hi = np.percentile(good, 1), np.percentile(good, 99)

    frames, last = [], None
    for g, is_dark in zip(raw, dark):
        if HIDE_BLACKOUTS and is_dark and last is not None:
            frames.append(last)
            continue
        g = g + SHARPNESS * (g - cv2.GaussianBlur(g, (0, 0), 1.2))
        g = np.clip((g - lo) / max(hi - lo, 1), 0, 1) ** GAMMA
        last = np.rint(g * (len(RAMP) - 1)).astype(np.uint8)
        frames.append(last)
    return frames, fps, rows


def skin_color(v):
    """v = 0..1, smooth blend between the SKIN colours."""
    pos = v * (len(SKIN) - 1)
    i = min(int(pos), len(SKIN) - 2)
    a, b, f = SKIN[i], SKIN[i + 1], pos - i
    return tuple(int(a[n] + (b[n] - a[n]) * f) for n in range(3))


def main():
    # sharp text on Windows with display scaling (125%, 150%)
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()

    pygame.init()
    font = pygame.font.SysFont("consolas,menlo,dejavusansmono", FONT_SIZE, bold=True)
    cw, ch = font.size("M")[0], font.get_linesize()

    frames, fps, rows = load_frames(VIDEO, cw / ch)
    screen = pygame.display.set_mode((COLS * cw, rows * ch))
    pygame.display.set_caption("ASCII Eyes")

    top = len(RAMP) - 1
    glyphs = [font.render(c, True, skin_color(i / top), BG).convert()
              for i, c in enumerate(RAMP)]

    # every cell gets a random moment when it "appears"
    appear = np.random.default_rng(7).random((rows, COLS))
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    running = True

    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                running = False

        t = (pygame.time.get_ticks() - start) / 1000
        reveal = min(1.0, t / INTRO)
        grid = frames[int(t * fps) % len(frames)]

        rs, cs = np.nonzero((grid > 0) & (appear <= reveal))
        screen.fill(BG)
        screen.blits([(glyphs[k], (c * cw, r * ch)) for r, c, k in
                      zip(rs.tolist(), cs.tolist(), grid[rs, cs].tolist())], False)
        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()


if __name__ == "__main__":
    main()
