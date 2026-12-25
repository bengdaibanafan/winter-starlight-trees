"""
Merry Christmas · Particle Tree
A Pygame / NumPy 3D particle Christmas tree.

Based on the parameter set from the reference screenshot:
    WIDTH, HEIGHT = 1600, 900
    TREE_POINTS  = 50000
    GROUND_POINTS = 4000
    STAR_POINTS  = 1200
    HEART_POINTS = 1000
    SNOW2D_POINTS = 35
    CAM_DIST = 13
    CAM_HEIGHT = 6.0
    TREE_HEIGHT = 12.0

Requires:
    pip install pygame numpy

Run:
    python tree.py

Controls:
    drag        rotate
    wheel       zoom
    H           show/hide heart
    Space       pause / resume auto-rotation
    R           reset camera
    S           save a screenshot
    Esc         quit
"""

from __future__ import annotations

import math
import os
import random
import sys

import numpy as np

# ----------------------------------------------------------------------------
# Reference constants
# ----------------------------------------------------------------------------
WIDTH, HEIGHT = 1600, 900
TREE_POINTS = 50_000
GROUND_POINTS = 4_000
STAR_POINTS = 1_200
HEART_POINTS = 1_000
SNOW2D_POINTS = 35
SEED = 2026

CAM_DIST = 13.0
CAM_HEIGHT = 6.0
PITCH = -0.25
TREE_HEIGHT = 12.0
TREE_RADIUS = 3.2

# Internal render size: keeping 50k particles smooth, then upscaling.
RW, RH = 800, 450

# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def _norm(v: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 else v


def _mix(a, b, t: float) -> np.ndarray:
    return np.asarray(a, dtype=np.float32) * (1.0 - t) + np.asarray(b, dtype=np.float32) * t


def _star_offsets(n: int, rng: np.random.Generator, radius: float = 34.0) -> np.ndarray:
    """Points along a filled five-point star, in screen pixels."""
    outer = np.array([
        (0.0, -1.0), (0.225, -0.31), (0.95, -0.31), (0.36, 0.12),
        (0.59, 0.81), (0.0, 0.39), (-0.59, 0.81), (-0.36, 0.12),
        (-0.95, -0.31), (-0.225, -0.31),
    ], dtype=np.float32)

    # edge samples create a crisp outline
    edge_pts = []
    for i in range(10):
        a = outer[i]
        b = outer[(i + 1) % 10]
        for k in range(10):
            edge_pts.append(a + (b - a) * (k / 10.0))
    edge_pts = np.asarray(edge_pts, dtype=np.float32)
    ids = rng.integers(0, len(edge_pts), size=n)
    pts = edge_pts[ids].copy()
    pts += rng.normal(0.0, 0.015, size=pts.shape)
    return pts * radius


# ----------------------------------------------------------------------------
# Particle tree renderer
# ----------------------------------------------------------------------------
class ParticleTree:
    def __init__(self, seed: int = 2026) -> None:
        self.rng = np.random.default_rng(seed)
        self.time = 0.0
        self.yaw = 0.55
        self.cam_dist = CAM_DIST
        self.heart_on = True
        self.snow2d = self._make_snow2d()

        self.static_pos, self.static_col, self.static_phase = self._make_static_world()
        self.heart_pos, self.heart_col = self._make_heart()
        self.star_offsets = _star_offsets(STAR_POINTS, self.rng, radius=27.0)
        self.base = self._make_background()
        self.bg_stars = self._make_bg_stars()

    # -- generation ----------------------------------------------------------
    def _tree(self) -> tuple[np.ndarray, np.ndarray]:
        """
        Port of the reference gen_tree_points():

        - 78 % points spiral up the tree, h = u ** 1.6 (dense bottom, sparse top)
        - nine turns, branch-wave modulation
        - the remaining 22 % fill the inside so the silhouette is fluffy
        - palette is white / ice blue, not green
        """
        loops = 9
        rng = random.Random(SEED)
        spiral_n = int(TREE_POINTS * 0.70)
        fill_n = TREE_POINTS - spiral_n
        pts = []
        cols = []

        def clamp(v):
            return max(0, min(255, v))

        for _ in range(spiral_n):
            u = rng.random()
            h = u ** 1.6
            y = TREE_HEIGHT * h + 0.2
            base_r = (1 - h) ** 1.1 * TREE_RADIUS
            wave = max(0.0, math.sin(h * 5.8 + 0.15) * math.tau)
            base_r *= 1.0 + 0.65 * wave

            t = u * loops * math.tau
            angle = t + rng.uniform(-0.22, 0.22)
            r = base_r * rng.uniform(0.85, 1.08)

            x = math.cos(angle) * r
            z = math.sin(angle) * r

            mid = max(0.15, 1.0 - abs(h - 0.55) * 1.5)
            # 浅冰蓝色调
            color = (
                rng.randint(140, 200),
                rng.randint(200, 240),
                rng.randint(240, 255),
            )

            pts.append((x, y, z))
            cols.append(color)

        for _ in range(fill_n):
            h = rng.random() ** 1.9
            y = TREE_HEIGHT * h + 0.2 + rng.uniform(-0.08, 0.08)
            base_r = (1 - h) ** 1.1 * 4.3
            wave = max(0.0, math.sin(h * 5.8 + 0.15) * math.tau)
            base_r *= 1.0 + 0.65 * wave

            r = base_r * math.sqrt(rng.random())
            angle = rng.random() * math.tau
            x = math.cos(angle) * r + rng.uniform(-0.08, 0.08)
            z = math.sin(angle) * r + rng.uniform(-0.08, 0.08)
            color = (
                rng.randint(140, 200),
                rng.randint(200, 240),
                rng.randint(240, 255),
            )
            pts.append((x, y, z))
            cols.append(color)

        # The original Pygame loop draws these as single bright pixels. With
        # additive accumulation, use a lower per-point weight to avoid a
        # white blob while keeping the icy highlights.
        arr = np.asarray(pts, dtype=np.float32)
        col = np.asarray(cols, dtype=np.float32) / 255.0
        return arr, col

    def _ground(self) -> tuple[np.ndarray, np.ndarray]:
        """Port of gen_ground_points(): six icy rings."""
        rng = random.Random(SEED + 11)
        rings = (4.6, 6.0, 7.4, 8.8, 10.2, 11.4)
        pos, col = [], []
        for _ in range(GROUND_POINTS):
            ring = rng.choice(rings)
            r = rng.gauss(ring, 0.3)
            theta = rng.random() * math.tau
            x = math.cos(theta) * r
            z = math.sin(theta) * r
            if rng.random() < 0.15:
                c = (rng.randint(210, 240), rng.randint(240, 255), 255)
            else:
                c = (rng.randint(150, 190), rng.randint(210, 240), rng.randint(245, 255))
            pos.append((x, -0.25, z))
            col.append(c)
        return (
            np.asarray(pos, dtype=np.float32),
            np.asarray(col, dtype=np.float32) / 255.0,
        )

    def _make_static_world(self):
        tree_p, tree_c = self._tree()
        ground_p, ground_c = self._ground()

        # 3D sky dots (STAR_POINTS): they turn with the scene, so they are
        # not screen-space stars.
        rng = random.Random(SEED + 3)
        sky = []
        for _ in range(STAR_POINTS):
            sky.append((
                rng.uniform(-18.0, 18.0),
                rng.uniform(3.0, 18.0),
                rng.uniform(-18.0, 18.0),
            ))
        sky_p = np.asarray(sky, dtype=np.float32)
        sky_c = []
        for _ in range(STAR_POINTS):
            if rng.random() < 0.4:
                sky_c.append((rng.randint(230, 250), 245, 255))
            else:
                sky_c.append((rng.randint(180, 220), rng.randint(220, 245), 255))
        base = np.asarray(sky_c, dtype=np.float32) / 255.0

        pos = np.vstack((tree_p, ground_p, sky_p))
        col = np.vstack((tree_c, ground_c, base))
        phase = self.rng.random(len(pos)) * math.tau
        return pos, col, phase

    def _make_heart(self):
        """Port of gen_heart_points(): a small 3D heart above the tree top."""
        rng = random.Random(SEED + 5)
        scale = 0.9
        top_y = TREE_HEIGHT + 0.05
        pts, cols = [], []
        tries = 0
        while len(pts) < HEART_POINTS and tries < HEART_POINTS * 40:
            tries += 1
            x = rng.uniform(-1.3, 1.3)
            y = rng.uniform(-1.4, 1.4)
            f = (x * x + y * y - 1.0) ** 3 - x * x * (y ** 3)
            if f > 0.0:
                continue
            wx = x * scale * 0.8
            wy = top_y + (y + 1.0) * scale * 0.5
            wz = rng.uniform(-0.18, 0.18)
            dist = math.hypot(x, y)
            factor = max(0.35, 1.15 - 0.5 * dist)
            r = max(80, min(255, int(160 * factor + 70)))
            g = max(80, min(255, int(210 * factor + 40)))
            b = 255
            pts.append((wx, wy, wz))
            cols.append((r, g, b))

        arr = np.asarray(pts, dtype=np.float32)
        col = np.asarray(cols, dtype=np.float32) / 255.0
        return arr, col

    def _make_snow2d(self):
        rng = self.rng
        x = rng.uniform(0, RW, SNOW2D_POINTS).astype(np.float32)
        y = rng.uniform(0, RH, SNOW2D_POINTS).astype(np.float32)
        radius = rng.uniform(2.2, 5.5, SNOW2D_POINTS).astype(np.float32)
        speed = rng.uniform(9.0, 24.0, SNOW2D_POINTS).astype(np.float32)
        phase = rng.uniform(0, math.tau, SNOW2D_POINTS).astype(np.float32)
        return {"x": x, "y": y, "r": radius, "speed": speed, "phase": phase}

    # -- background ----------------------------------------------------------
    def _make_background(self):
        yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
        yn = yy / RH
        xn = xx / RW

        bg = np.zeros((RH, RW, 3), np.float32)
        bg[..., 0] = 0.0025 + 0.006 * (1.0 - yn)
        bg[..., 1] = 0.0060 + 0.010 * (1.0 - yn)
        bg[..., 2] = 0.0120 + 0.026 * (1.0 - yn)

        # Soft aurora ribbons.
        for phase, amp, width, col in (
            (0.8, 0.095, 0.042, (0.02, 0.22, 0.16)),
            (2.2, 0.070, 0.055, (0.10, 0.08, 0.22)),
            (4.0, 0.050, 0.070, (0.02, 0.14, 0.13)),
        ):
            wave = 0.24 + amp * np.sin(xn * math.tau * 1.25 + phase) + amp * 0.6 * np.sin(xn * math.tau * 2.8 + phase * 1.7)
            band = np.exp(-((yn - wave) / width) ** 2)
            bg += band[..., None] * np.asarray(col, np.float32) * 0.085

        # Warm ground bounce.
        glow = np.exp(-(((xn - 0.5) / 0.33) ** 2 + ((yn - 0.76) / 0.24) ** 2))
        bg += glow[..., None] * np.array([0.055, 0.040, 0.020], np.float32)

        # Very subtle film grain.
        bg += self.rng.normal(0.0, 0.0018, bg.shape).astype(np.float32)
        return np.clip(bg, 0.0, 1.0)

    def _make_bg_stars(self):
        n = 240
        rng = self.rng
        x = rng.integers(2, RW - 2, n)
        y = rng.integers(2, int(RH * 0.72), n)
        b = rng.uniform(0.015, 0.11, n)
        phase = rng.uniform(0, math.tau, n)
        return x, y, b, phase

    # -- projection ----------------------------------------------------------
    def _project(self, pts: np.ndarray, yaw: float | None = None):
        yaw = self.yaw if yaw is None else yaw
        c, s = math.cos(yaw), math.sin(yaw)
        xz = pts[:, 0] * c - pts[:, 2] * s
        zz = pts[:, 0] * s + pts[:, 2] * c
        yp = pts[:, 1] - CAM_HEIGHT

        cp, sp = math.cos(PITCH), math.sin(PITCH)
        yp2 = yp * cp - zz * sp
        zp = zz * cp + yp * sp + self.cam_dist

        ok = zp > 0.7
        f = np.zeros_like(zp)
        f[ok] = (RH * 0.63) / zp[ok]
        sx = RW * 0.5 + xz * f
        sy = RH * 0.5 - yp2 * f
        ok &= (sx > 1) & (sx < RW - 2) & (sy > 1) & (sy < RH - 2)
        return sx, sy, zp, ok

    def _accumulate(self, buf, sx, sy, cols):
        idx = sy.astype(np.int32) * RW + sx.astype(np.int32)
        for ch in range(3):
            add = np.bincount(idx, weights=cols[:, ch], minlength=RW * RH).reshape(RH, RW)
            buf[..., ch] += add

    # -- frame ---------------------------------------------------------------
    def render(self, dt: float = 1 / 60) -> np.ndarray:
        self.time += dt
        img = np.clip(self.base * 255.0, 0, 255).astype(np.uint8)

        # Everything is projected in one array, then painted far-to-near,
        # like the reference pygame.draw.circle() loop.
        if self.heart_on:
            pts = np.vstack((self.static_pos, self.heart_pos))
            col = np.vstack((self.static_col, self.heart_col))
        else:
            pts = self.static_pos
            col = self.static_col

        sx, sy, zc, ok = self._project(pts)
        sx = sx[ok]
        sy = sy[ok]
        zc = zc[ok]
        col = col[ok]

        order = np.argsort(zc)[::-1]
        sx = sx[order].astype(np.int32)
        sy = sy[order].astype(np.int32)
        zc = zc[order]
        rgb = (np.clip(col[order], 0, 1) * 255.0).astype(np.uint8)

        # Circle radius: the reference uses max(1, int(3.6 - depth * .13)).
        sizes = np.clip(np.rint((3.6 - zc * 0.13) * 0.55), 1, 3).astype(np.int32)
        for radius in (1, 2, 3):
            sel = sizes == radius
            if not np.any(sel):
                continue
            tx, ty, tc = sx[sel], sy[sel], rgb[sel]
            if radius == 1:
                offs = ((0, 0),)
            elif radius == 2:
                offs = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))
            else:
                offs = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                        (-1, -1), (1, -1), (-1, 1), (1, 1))
            for oy, ox in offs:
                yy = ty + oy
                xx = tx + ox
                good = (yy >= 0) & (yy < RH) & (xx >= 0) & (xx < RW)
                img[yy[good], xx[good]] = tc[good]

        # 35 foreground snowflakes, painted over everything (like the
        # separate snow_surface in the reference).
        self._update_snow2d(dt)
        sn = self.snow2d
        snow_rgb = np.array((224, 236, 255), np.uint8)
        for i in range(SNOW2D_POINTS):
            x0 = int(round(float(sn["x"][i])))
            y0 = int(round(float(sn["y"][i])))
            rad = int(round(float(sn["r"][i])))
            if rad < 1:
                continue
            y1, y2 = max(0, y0 - rad), min(RH, y0 + rad + 1)
            x1, x2 = max(0, x0 - rad), min(RW, x0 + rad + 1)
            if y1 >= y2 or x1 >= x2:
                continue
            yy, xx = np.ogrid[y1:y2, x1:x2]
            disk = (yy - y0) ** 2 + (xx - x0) ** 2 <= rad * rad
            region = img[y1:y2, x1:x2]
            region[disk] = snow_rgb

        return img

    def _update_snow2d(self, dt: float):
        sn = self.snow2d
        sn["y"] += sn["speed"] * dt
        sn["x"] += 0.22 * math.sin(self.time * 0.8) * dt * 60.0
        gone = sn["y"] > RH + 12
        if np.any(gone):
            n = int(gone.sum())
            sn["x"][gone] = self.rng.uniform(0, RW, n)
            sn["y"][gone] = self.rng.uniform(-30, -4, n)

    def reset_camera(self):
        self.yaw = 0.55
        self.cam_dist = CAM_DIST


# ----------------------------------------------------------------------------
# Pygame front-end
# ----------------------------------------------------------------------------
def run_pygame(save_screenshot: str | None = None) -> None:
    import pygame

    pygame.init()
    pygame.display.set_caption("Merry Christmas · Particle Tree")
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("Monotype Corsiva,georgia", 45, bold=False)
    hint_font = pygame.font.SysFont("microsoftyahei,segoeui", 14)
    small_font = pygame.font.SysFont("microsoftyahei,segoeui", 12)

    tree = ParticleTree()
    auto_rotate = True
    drag = False
    last_mouse = (0, 0)
    fps_smooth = 60.0
    running = True

    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_h:
                    tree.heart_on = not tree.heart_on
                elif event.key == pygame.K_SPACE:
                    auto_rotate = not auto_rotate
                elif event.key == pygame.K_r:
                    tree.reset_camera()
                    auto_rotate = True
                elif event.key == pygame.K_s:
                    pygame.image.save(screen, "particle-tree.png")
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    drag = True
                    last_mouse = event.pos
                elif event.button == 4:
                    tree.cam_dist = max(8.0, tree.cam_dist - 0.7)
                elif event.button == 5:
                    tree.cam_dist = min(20.0, tree.cam_dist + 0.7)
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    drag = False
            elif event.type == pygame.MOUSEMOTION and drag:
                dx = event.pos[0] - last_mouse[0]
                dy = event.pos[1] - last_mouse[1]
                tree.yaw += dx * 0.006
                last_mouse = event.pos
                if abs(dy) > 0:
                    target_dist = min(20.0, max(8.0, tree.cam_dist + dy * 0.01))
                    tree.cam_dist = target_dist
            elif event.type == pygame.MOUSEWHEEL:
                tree.cam_dist = min(20.0, max(8.0, tree.cam_dist - event.y * 0.7))

        if auto_rotate and not drag:
            tree.yaw += dt * 0.22

        frame = tree.render(dt)
        surf = pygame.image.frombuffer(frame.tobytes(), (RW, RH), "RGB")
        surf = pygame.transform.smoothscale(surf, (WIDTH, HEIGHT))
        screen.blit(surf, (0, 0))

        # vignette
        vign = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i in range(14):
            alpha = int(3 + i * 1.1)
            pygame.draw.rect(vign, (0, 0, 0, alpha), (i * 8, i * 5, WIDTH - i * 16, HEIGHT - i * 10), border_radius=28)
        screen.blit(vign, (0, 0))

        # title, like the reference: left side, Monotype Corsiva
        text1 = title_font.render("Merry Christmas", True, (255, 255, 255))
        screen.blit(text1, (40, HEIGHT // 3))
        text2 = title_font.render("TO: YOU", True, (255, 255, 255))
        screen.blit(text2, (40, HEIGHT // 3 + text1.get_height() + 6))

        # hints
        hint = hint_font.render("拖动旋转  ·  滚轮缩放  ·  H 爱心  ·  空格暂停  ·  R 重置  ·  S 截图  ·  Esc 退出", True, (219, 231, 246))
        hs = pygame.Surface(hint.get_size(), pygame.SRCALPHA)
        hs.blit(hint, (0, 0))
        hs.set_alpha(95)
        screen.blit(hs, (WIDTH // 2 - hs.get_width() // 2, HEIGHT - 32))

        fps = small_font.render(f"{fps_smooth:4.0f} FPS   ·   {len(tree.static_pos) + HEART_POINTS:,} particles", True, (143, 171, 203))
        fs = pygame.Surface(fps.get_size(), pygame.SRCALPHA)
        fs.blit(fps, (0, 0))
        fs.set_alpha(80)
        screen.blit(fs, (22, 18))

        pygame.display.flip()
        fps_smooth = fps_smooth * 0.92 + (1.0 / max(dt, 1e-4)) * 0.08

    pygame.quit()


def save_preview(path: str = "preview.png", frame: int = 80) -> None:
    """Render one frame without pygame (useful for the README thumbnail)."""
    from PIL import Image, ImageDraw, ImageFont

    tree = ParticleTree()
    for _ in range(max(1, frame)):
        rgb = tree.render(1 / 60)
    img = Image.fromarray(rgb, "RGB").resize((1440, 810), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(img)
    font = None
    for fp in (
        r"C:\Windows\Fonts\Monotype Corsiva.ttf",
        r"C:\Windows\Fonts\georgiai.ttf",
        r"C:\Windows\Fonts\georgia.ttf",
    ):
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, 54)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()
    draw.text((40, 810 // 3), "Merry Christmas", fill=(255, 255, 255), font=font)
    draw.text((40, 810 // 3 + 62), "TO: YOU", fill=(255, 255, 255), font=font)
    img.save(path)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        save_preview("preview.png", 80)
    else:
        try:
            run_pygame()
        except ModuleNotFoundError as exc:
            if getattr(exc, "name", "") != "pygame":
                raise
            print("缺少 pygame。请先安装依赖：")
            print("  py -3 -m pip install -r requirements.txt")
            print("如果 pygame 安装失败，可换 pygame-ce：")
            print("  py -3 -m pip install pygame-ce numpy")
            sys.exit(1)
