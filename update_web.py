"""Update an existing built player without replacing its WebAssembly engine."""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = ('index.html', 'app.js', 'style.css', 'url-game.js', 'player-config.js', 'pdf-cart.mjs', 'python-cart.js', 'games/pong.p16')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('player', nargs='?', default='.', help='Existing PY-16 Web Player folder')
    args = p.parse_args()
    target = Path(args.player).resolve()
    if not (target / 'dist/engine/index.html').is_file():
        p.error('No existing dist/engine/index.html found. Select the working player folder.')
    for sub in ('site', 'dist'):
        for file in FILES:
            src, dst = ROOT / 'site' / file, target / sub / file
            if src.resolve() == dst.resolve():
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    print('Updated site and dist. Existing dist/engine is unchanged.')

if __name__ == '__main__':
    main()
