"""Game-only runtime. No BIOS, editors, PDF, or recording imports."""
import asyncio
import base64
import json
from pathlib import Path
import time
import traceback
import pygame
from . import state, core, cart, cart_runtime, tracker, samples, controller, graphics, particles

MAX_CART = 8 * 1024 * 1024
CART_DIR = Path('/tmp/py16-player')

def compile_cart(code, path):
    import py16
    scope = {name: getattr(py16, name) for name in py16.__all__}
    scope.update(__name__='__cart__', __file__=str(path), py16=py16)
    exec(compile(code, str(path), 'exec'), scope)
    update, draw, init = (scope.get(n) for n in ('update', 'draw', 'init'))
    if not callable(update) or not callable(draw):
        raise ValueError('Cartridge benötigt update() und draw().')
    if init is not None:
        init()
    state.cart_update_fn, state.cart_draw_fn, state.cart_init_fn = update, draw, init


def validate_cart(raw):
    if len(raw) > MAX_CART:
        raise ValueError('Datei ist größer als 8 MiB.')
    obj = json.loads(raw)
    if not isinstance(obj, dict) or not isinstance(obj.get('code'), str) or not obj['code'].strip():
        raise ValueError('Kein ausführbarer PY-16 Cartridge-Code gefunden.')
    if len(base64.b64decode(obj['sheet'], validate=True)) != 65536:
        raise ValueError('Ungültiges Sprite-Sheet.')
    def valid_map(m):
        return isinstance(m, list) and len(m) == 128 and all(isinstance(r, list) and len(r) == 128 and all(type(v) is int and 0 <= v < 1024 for v in r) for r in m)
    if not valid_map(obj.get('map')):
        raise ValueError('Ungültige Map.')
    layers = obj.get('map_layers', [])
    if not isinstance(layers, list) or len(layers) > 3 or any(m is not None and not valid_map(m) for m in layers):
        raise ValueError('Ungültige Map-Layer.')
    flags = obj.get('flags')
    if not isinstance(flags, list) or len(flags) != 1024 or any(type(v) is not int for v in flags):
        raise ValueError('Ungültige Sprite-Flags.')
    compile(obj['code'], '<cartridge>', 'exec')
    return obj


def reset_game():
    if state.sound_enabled:
        pygame.mixer.stop()
        pygame.mixer.music.stop()
    for key in ('sfx_patches', 'samples'):
        if hasattr(state, key):
            delattr(state, key)
    tracker.init_tracker_state()
    samples.init_state()
    state.sfx_cache.clear()
    state.cart_update_fn = state.cart_draw_fn = state.cart_init_fn = None
    state.cart_code = ''
    state.cart_code_file = None
    state.cart_meta = {}
    state.cart_load_error = None
    state.cart_stack = []
    state.next_cart_action = None
    state.player_stop_requested = False
    state.frame_count = 0
    state.keys.clear()
    state.keys_prev.clear()
    state.web_touch = set()
    state.web_touch_prev = set()
    state.viewport_clip = None
    for key in ('viewport_layout', 'viewport_rects', 'viewport_cameras', 'active_viewport'):
        if hasattr(state, key):
            delattr(state, key)
    graphics.camera()
    graphics.clip()
    graphics.pal()
    graphics.palt()
    graphics.blend_mode()
    particles.particles_clear()
    state.screen.fill(core.PALETTE[0])
    state.sprite_sheet.fill(core.PALETTE[0])
    for layer in [state.map_data, *state.map_layers]:
        for row in layer:
            row[:] = [0] * 128
    state.sprite_flags[:] = [0] * 1024


def draw_idle():
    graphics.cls(1)
    graphics.text('PY-16 WEB PLAYER', 47, 79, 7)
    graphics.text('LOAD A GAME OR TRY PONG', 28, 106, 12)
    graphics.text('256 X 224 / 256 COLORS', 32, 132, 6)


def present():
    surface = pygame.display.get_surface()
    surface.blit(pygame.transform.scale(state.screen, surface.get_size()), (0, 0))
    pygame.display.flip()


async def run_player(bridge):
    core._init_engine()
    CART_DIR.mkdir(parents=True, exist_ok=True)
    reset_game()
    draw_idle()
    present()
    bridge.ready()
    current = None
    playing = False
    last = time.monotonic()
    while True:
        # Yield every browser frame; target 60 game updates/s, no catch-up burst.
        await asyncio.sleep(0)
        now = time.monotonic()
        if now - last < 1 / 60 - .001:
            continue
        last = now if now - last > .1 else max(last + 1 / 60, now - 1 / 60)
        state.keys_prev = state.keys.copy()
        state.web_touch_prev = state.web_touch.copy()
        state.mouse_btn_prev = list(state.mouse_btn)
        try:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    state.keys[event.key] = True
                elif event.type == pygame.KEYUP:
                    state.keys[event.key] = False
                elif event.type in (getattr(pygame, 'WINDOWFOCUSLOST', -1), pygame.QUIT):
                    state.keys.clear()
                try:
                    controller.handle_event(event)
                except Exception:
                    pass
            try:
                controller.update()
            except Exception:
                pass
            mx, my = pygame.mouse.get_pos()
            w, h = pygame.display.get_surface().get_size()
            state.mouse_x = max(0, min(core.WIDTH-1, mx*core.WIDTH//max(w,1)))
            state.mouse_y = max(0, min(core.HEIGHT-1, my*core.HEIGHT//max(h,1)))
            state.mouse_btn = list(pygame.mouse.get_pressed(3))
            data = json.loads(str(bridge.poll()))
            state.web_touch = set(data.get('held', []))
            for cmd in data.get('commands', []):
                action = cmd['action']
                if action == 'stop':
                    reset_game()
                    playing = False
                    bridge.game(False, 'Spiel beendet.')
                    continue
                if action not in ('import', 'demo', 'restart'):
                    continue
                try:
                    if action == 'import':
                        name = str(cmd['name']).replace('\\', '/').rsplit('/', 1)[-1]
                        if not name.lower().endswith('.p16') or len(name) > 160 or '\x00' in name:
                            raise ValueError('Ungültiger .p16-Dateiname.')
                        raw = base64.b64decode(cmd['data'], validate=True)
                        validate_cart(raw)
                        candidate = (name, raw)
                    elif action == 'demo':
                        candidate = ('Pong', None)
                    else:
                        if current is None:
                            raise ValueError('Noch kein Spiel geladen.')
                        candidate = current
                    reset_game()
                    playing = False
                    name, raw = candidate
                    if raw is None:
                        path = Path(__file__).with_name('pong.py')
                        compile_cart(path.read_text(encoding='utf-8'), path)
                    else:
                        path = CART_DIR / name
                        path.write_bytes(raw)
                        cart_runtime.run_cart(str(path))
                        cart_runtime.process_pending_actions()
                        if state.cart_load_error:
                            raise RuntimeError(state.cart_load_error['msg'])
                    current = candidate
                    playing = True
                    bridge.game(True, name)
                except Exception:
                    reset_game()
                    playing = False
                    bridge.game(False, 'Spiel konnte nicht gestartet werden.')
                    bridge.error(traceback.format_exc())
            if state.player_stop_requested:
                reset_game()
                playing = False
                bridge.game(False, 'Spiel beendet.')
            if playing:
                state.cart_update_fn()
                state.cart_draw_fn()
                tracker.tick()
                cart_runtime.process_pending_actions()
                if state.cart_load_error:
                    raise RuntimeError(state.cart_load_error['msg'])
                state.frame_count += 1
            else:
                draw_idle()
            present()
            state.clock.tick(0)
        except Exception:
            message = traceback.format_exc()
            print(message)
            reset_game()
            playing = False
            bridge.game(False, 'Spiel abgebrochen.')
            bridge.error(message)
