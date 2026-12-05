"""
py16.core
=========
Constants, palette, initialization and the main loop `run()`.
"""

import os
import sys
import pygame

from . import state

# ======================================================================
# KONSTANTEN
# ======================================================================

WIDTH  = 256
HEIGHT = 224
SCALE  = 3
FPS    = 60

SHEET_SIZE      = 256
SPRITES_PER_ROW = 32
SPRITE_PIX      = 8

MAP_W = 128
MAP_H = 128

# ======================================================================
# PALETTE
# ======================================================================

_PICO_PALETTE = [
    (0, 0, 0),       (29, 43, 83),    (126, 37, 83),   (0, 135, 81),
    (171, 82, 54),   (95, 87, 79),    (194, 195, 199), (255, 241, 232),
    (255, 0, 77),    (255, 163, 0),   (255, 236, 39),  (0, 228, 54),
    (41, 173, 255),  (131, 118, 156), (255, 119, 168), (255, 204, 170),
]

def _make_default_palette():
    p = list(_PICO_PALETTE)
    for i in range(16):
        v = i * 17
        p.append((v, v, v))
    seen = set(p)
    levels = [0, 51, 102, 153, 204, 255]
    for r in levels:
        for g in levels:
            for b in levels:
                c = (r, g, b)
                if c not in seen and len(p) < 256:
                    p.append(c)
                    seen.add(c)
    while len(p) < 256:
        p.append((128, 128, 128))
    return p[:256]

PALETTE = _make_default_palette()

def color_rgb(idx):
    """Returns RGB ueber den current Remap."""
    return PALETTE[state.pal_remap[idx & 0xFF]]

# ======================================================================
# INIT
# ======================================================================

def _init_engine():
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=1, buffer=512)
    pygame.init()
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
        pygame.mixer.set_num_channels(8)
        state.sound_enabled = True
    except Exception as e:
        print(f"WARNING: audio could not be initialized: {e}")

    state.screen = pygame.Surface((WIDTH, HEIGHT))
    state.sprite_sheet = pygame.Surface((SHEET_SIZE, SHEET_SIZE))
    state.sprite_sheet.fill(PALETTE[0])
    state.sprite_sheet.set_colorkey(PALETTE[0])

    state.map_data     = [[0] * MAP_W for _ in range(MAP_H)]
    # Layers 1..3 (layer 0 = state.map_data, kept separately for back-compat)
    state.map_layers   = [
        [[0] * MAP_W for _ in range(MAP_H)] for _ in range(3)
    ]
    state.sprite_flags = [0] * 1024

    # Initialize tracker data
    from . import tracker
    tracker.init_tracker_state()

    # Initialize sample slots
    from . import samples
    samples.init_state()

    # Initialize gamepad / joystick subsystem
    from . import controller as _controller
    try:
        _controller.init()
    except Exception as exc:
        print("Controller initialization:", exc)

    # Set display mode from config
    _apply_display_mode()
    pygame.display.set_caption("py-16 Fantasy Console")
    state.clock = pygame.time.Clock()

def _compute_display_size():
    """Returns (display_w, display_h, scale_factor) based on config.
    Fullscreen: largest integer scale factor that fits.
    Windowed: fixed scale from config or default."""
    from . import config as _cfg
    cfg = _cfg.get_config()
    fullscreen = cfg.get("fullscreen", False)
    requested = cfg.get("display_scale", "auto")

    if fullscreen:
        # Determine screen size
        info = pygame.display.Info()
        screen_w, screen_h = info.current_w, info.current_h
        if requested == "auto":
            # Largest integer factor that fits
            scale = min(screen_w // WIDTH, screen_h // HEIGHT)
            scale = max(1, scale)
        else:
            try:
                scale = max(1, int(requested))
            except (ValueError, TypeError):
                scale = 1
        return screen_w, screen_h, scale
    else:
        # Windowed: requested factor or SCALE default
        if requested == "auto":
            scale = SCALE
        else:
            try:
                scale = max(1, int(requested))
            except (ValueError, TypeError):
                scale = SCALE
        return WIDTH * scale, HEIGHT * scale, scale

def _apply_display_mode():
    """Resets SDL window mode. Called at startup and on F11."""
    from . import config as _cfg
    cfg = _cfg.get_config()
    fullscreen = cfg.get("fullscreen", False)

    disp_w, disp_h, scale = _compute_display_size()
    state.display_scale = scale
    state.display_w = disp_w
    state.display_h = disp_h
    state.fullscreen = fullscreen

    flags = pygame.FULLSCREEN if fullscreen else 0
    pygame.display.set_mode((disp_w, disp_h), flags)

    # Hide mouse cursor (usually annoying in fullscreen)
    hide = cfg.get("hide_cursor", "auto")
    if hide == "auto":
        hide = fullscreen
    pygame.mouse.set_visible(not hide)

def toggle_fullscreen():
    # Fullscreen is handled by the browser shell.
    return None

def run(*args, **kwargs):
    raise RuntimeError("The Web Player calls init/update/draw itself; guard py16.run with if __name__ == '__main__'.")
