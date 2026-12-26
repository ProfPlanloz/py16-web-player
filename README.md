# PY-16 Web Player

**Load. Play. Embed.**

PY-16 Web Player is a lightweight, browser-based runtime for the PY-16 Fantasy Console. It lets you play compatible PY-16 games directly in your browser without installing Python, Pygame or the desktop console.

## Play online

[**Launch PY-16 Web Player**](https://profplanloz.github.io/py16-web-player/)

Open the player, click **Load game** and select a compatible game file, or try the included Pong demo.

## Features

- 256 × 224 pixel display, 256 colors and a target of 60 FPS
- Support for PDF cartridges (`.pdf`), P16 cartridges (`.p16`), standalone PY-16 Python games (`.py`) and multi-file games (`.zip`)
- Drag-and-drop file loading, restart and fullscreen mode
- Keyboard, touch and gamepad controls (depending on browser and device)
- Compact embed mode and direct game links
- Static web hosting with no server-side Python runtime

The player uses Pygbag and WebAssembly to run games on the user's own device. It has been successfully tested in desktop and mobile browsers.

## Supported file formats

| Format | Description |
| --- | --- |
| `.pdf` | PY-16 PDF cartridge containing an embedded P16 game, optionally with cover art and instructions. |
| `.p16` | Native PY-16 cartridge. |
| `.py` | Standalone Python game written for the PY-16 API. |
| `.zip` | Multi-file game with its own modules, images and sounds. The start file is the only `.py`/`.p16` file at the top level, or `main.py`. |

Size limits: 32 MiB for `.p16` and `.py`, 64 MiB for `.pdf` and `.zip` (256 MiB unpacked).

## Embed on your website

Use an HTML iframe to integrate the player into an existing website:

```html
<iframe
  src="https://profplanloz.github.io/py16-web-player/?embed=1"
  title="PY-16 Web Player"
  style="width:100%;max-width:800px;height:760px;border:0"
  allow="autoplay; fullscreen; gamepad"
  allowfullscreen>
</iframe>
```

To offer a specific game, use the `game` URL parameter. Here is an example using the included Pong cartridge:

```html
<iframe
  src="https://profplanloz.github.io/py16-web-player/?embed=1&amp;game=games%2Fpong.p16"
  title="Play Pong on PY-16"
  style="width:100%;max-width:800px;height:820px;border:0"
  allow="autoplay; fullscreen; gamepad"
  allowfullscreen>
</iframe>
```

[Try the embedded Pong player](https://profplanloz.github.io/py16-web-player/?embed=1&game=games%2Fpong.p16).

| URL parameter | Description |
| --- | --- |
| `embed=1` | Enable the compact layout. |
| `game=...` | Select a compatible game file via a URL. |
| `controls=0` | Hide the on-screen touch controls. |
| `start=...` | Start file inside a `.zip` game, if there are several candidates. |

Visitors confirm execution by clicking **Play linked game**. External game URLs must point directly to the game file, use HTTPS and permit cross-origin requests (CORS). URL-encode the game URL when passing it as a parameter.

## Publish one game on itch.io

```bash
python make_itch.py mygame.pdf --title "MY GAME"
python make_itch.py mygame.zip --title "MY GAME" --start "main.py"
```

This creates `mygame_itch.zip`: the player with one fixed game and a Play button. On itch.io choose *Kind of project: HTML*, upload the ZIP and tick *This file will be played in the browser*.

## Changing the Python runtime

After editing `py16/` or `main.py`, run `python refresh_engine.py`. It updates the engine archives in `docs/` without a new Pygbag build. Imports of further standard library modules can still require a real build.

## Self-hosting

The published web build is located in the `docs/` directory. Copy its complete contents, including the `engine/` directory, to a static web host. The player can be hosted on GitHub Pages, itch.io or a compatible web server.

For local testing, run the following command from the repository root:

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Then open `http://localhost:8000/` in your browser. Python is only needed for this example local HTTP server, not for playing the hosted games.

## Compatibility and limitations

The Web Player is a playback runtime, not a replacement for the complete PY-16 Fantasy Console. Some games may require the native desktop runtime, particularly desktop applications, external Python libraries, or games that rely on native file-system and network access.

Browser audio, gamepad support, fullscreen and performance may vary by device. Some runtime dependencies are loaded from external CDNs; fully offline operation is not guaranteed.

Only load games from trusted sources. Cartridges contain executable Python code, and the player is not a dedicated security sandbox. For self-hosting, use a dedicated web origin without sensitive application data. PDF cartridges are a distribution format, not a copy-protection mechanism.

## Full PY-16 Fantasy Console

For game development, editors, PDF cartridge creation, additional file formats and complete documentation, use the main PY-16 project, available through the [developer's GitHub profile](https://github.com/profplanloz).

The Web Player deliberately focuses on playing and embedding games. Development tools remain part of the desktop project.

## Credits and licensing

Based on the PY-16 Fantasy Console and powered by [Pygbag](https://github.com/pygame-web/pygbag), [Pygame](https://www.pygame.org/) and [PDF.js](https://mozilla.github.io/pdf.js/).

Third-party components and individual games remain subject to their respective licenses. See the applicable project license and distribution terms before redistributing the player or game files.

---

**PY-16 Web Player — Load. Play. Embed.**
