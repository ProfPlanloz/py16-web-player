# Test status – 0.1.0

Verified in the preparation environment:
- Python and JavaScript syntax.
- `node tests/test-url.cjs`: relative URL handling under GitHub project paths, HTTP LAN URL handling, rejected unsafe URLs, bounded fetch, failed HTTP requests, Python wrapping, PDF attachment selection.
- `node tests/test-bridge.cjs`: simulated DOM and runtime bridge, embed/controls options, user-confirmed linked Python file, invalid URL diagnostics. This is not a real browser test.
- Update and publish scripts tested on temporary fixture directories. Update preserved existing engine files byte-for-byte; hosting ZIP had root `index.html`, `engine/`, `games/` and `.nojekyll`; existing docs directory was protected from overwrite.

Not verified here:
- Chromium navigation blocked by environment policy (`ERR_BLOCKED_BY_ADMINISTRATOR`), including the simulated-engine test.
- Pygbag and Pygame not installed: no new WASM build or actual browser gameplay test. The Python engine is unchanged from the previously user-tested player.
- Real PDF extraction with PDF.js, cross-origin network fetch, iframe embedding on another website, GitHub Pages deployment, itch.io, mobile fullscreen and gamepad behavior still require practical testing.
- Some engine startup/errors remain German because the existing engine is preserved.
- No license or main repository URL provided; confirm and insert these before public release.
