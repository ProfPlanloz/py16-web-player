"""
py-16 Fantasy Console
=====================
A 2D engine in the style of the 16-bit era.

  - 256 x 224 Pixel @ 60 FPS
  - 256-Farben-Palette (frei zuweisbar)
  - 1024 sprites (8x8) in the sheet, optionally larger cels (up to 64x64)
  - Map with 128x128 tiles, multi-layer rendering via sprite flags
  - 8 sound channels with 4 waveforms
  - Built-in sprite editor (F1) and map editor (F2)
  - Cart-Save/Load (F5/F8) im JSON-Format

Usage:

    import py16

    def init():
        py16.sset(8, 0, 8)         # ein roter Pixel
        py16.fset(1, 0, True)      # Flag 0 for sprite 1

    def update():
        if py16.btn('right'):
            ...

    def draw():
        py16.cls(0)
        py16.spr(1, 100, 50)
        py16.text("HELLO", 4, 4, 7)

    py16.run(update, draw, init)
"""

# ----------------------------------------------------------------------
# constants and main loop
# ----------------------------------------------------------------------
from .core import (
    WIDTH, HEIGHT, SCALE, FPS,
    SHEET_SIZE, SPRITES_PER_ROW, SPRITE_PIX,
    MAP_W, MAP_H,
    PALETTE,
    run,
    toggle_fullscreen,
)

# ----------------------------------------------------------------------
# Grafik
# ----------------------------------------------------------------------
from .graphics import (
    camera, clip,
    cls, pset, pget,
    rect, rectfill, line, circ, circfill,
    text,
    pal, palt,
    blend_mode,
)

# ----------------------------------------------------------------------
# sprites
# ----------------------------------------------------------------------
from .sprites import (
    sset, sget,
    spr,
    load_spritesheet,
)

# ----------------------------------------------------------------------
# Particles
# ----------------------------------------------------------------------
from .particles import (
    particle, burst,
    particles_update, particles_draw, particles_clear, particles_count,
    Emitter, MAX_PARTICLES,
    burst_explosion, burst_sparks, burst_smoke, burst_confetti,
)

# ----------------------------------------------------------------------
# Map and Flags
# ----------------------------------------------------------------------
from .maps import (
    mset, mget, mclear,
    draw_map,
    fset, fget,
    NUM_LAYERS,
)
from .mode7 import (
    mode7,
    mode7_wave, mode7_earthquake, mode7_tunnel, mode7_curve,
)
from .scanlines import (
    scanline_apply,
    scanline_wave, scanline_jitter, scanline_lens,
    scanline_interlace, scanline_pinch,
)
from .splitscreen import (
    split_layout, viewport, for_each_player,
    viewport_rect, num_viewports, viewport_local,
)

# ----------------------------------------------------------------------
# input
# ----------------------------------------------------------------------
from .input import (
    btn, btnp,
    mouse_x, mouse_y,
    mouse_btn, mouse_btnp,
)
# Multi-player support
from .controller import (
    player_connected, player_count, player_name,
    num_connected as num_controllers,
    MAX_PLAYERS,
)

# ----------------------------------------------------------------------
# Audio
# ----------------------------------------------------------------------
from .audio import (
    tone,
    WAVE_SQUARE, WAVE_TRIANGLE, WAVE_SAW, WAVE_NOISE,
)
from .tracker import sfx, music
from .samples import (
    load_sample, play_sample, clear_sample,
    set_sample_name, set_sample_base_note,
    NUM_SAMPLES,
)

# ----------------------------------------------------------------------
# Mathe and Engine-Helfer
# ----------------------------------------------------------------------
from .mathx import (
    rnd, flr, ceil, abs_, mid,
    sin, cos, atan2, sqrt,
    t, fps,
)

# ----------------------------------------------------------------------
# Cart
# ----------------------------------------------------------------------
from .cart import save_cart, load_cart
from .cart_runtime import (
    run_cart, push_cart, pop_cart,
    cart_stack_depth, current_cart_file,
)

def go_to_bios():
    """In the player, return to the idle screen instead of the BIOS."""
    from . import state
    state.player_stop_requested = True

def export_pdf(*args, **kwargs):
    raise RuntimeError("PDF export is not available in Web Player")

def get_cart_cover(*args, **kwargs):
    return None

def set_code_file(path):
    # Desktop editor metadata; the imported cartridge path stays authoritative.
    pass

def set_cart_code(code_text):
    from . import state
    state.cart_code = code_text

__version__ = "1.0.0"
__all__ = [
    # Core
    "WIDTH", "HEIGHT", "SCALE", "FPS",
    "SHEET_SIZE", "SPRITES_PER_ROW", "SPRITE_PIX",
    "MAP_W", "MAP_H", "PALETTE", "run", "toggle_fullscreen",
    # Graphics
    "camera", "clip",
    "cls", "pset", "pget",
    "rect", "rectfill", "line", "circ", "circfill",
    "text", "pal", "palt",
    # sprites
    "sset", "sget", "spr", "load_spritesheet",
    # Maps
    "mset", "mget", "draw_map", "fset", "fget",
    # Input
    "btn", "btnp",
    "mouse_x", "mouse_y", "mouse_btn", "mouse_btnp",
    # Audio
    "sfx", "music", "tone",
    "WAVE_SQUARE", "WAVE_TRIANGLE", "WAVE_SAW", "WAVE_NOISE",
    # Math
    "rnd", "flr", "ceil", "abs_", "mid",
    "sin", "cos", "atan2", "sqrt",
    "t", "fps",
    # Cart
    "save_cart", "load_cart", "export_pdf", "get_cart_cover",
    "set_code_file", "set_cart_code",
    "run_cart", "push_cart", "pop_cart",
    "cart_stack_depth", "current_cart_file", "go_to_bios",
]
