"""Build an itch.io upload: web player plus one game, playable in the browser.

    python make_itch.py killerland99.pdf --title "KILLERLAND99"
    python make_itch.py lovecraft_battle.zip --title "LOVECRAFT BATTLE" --start "Lovecraft battle.py"

The game may be a .pdf, .p16, .py or .zip (multi-file game).
On itch.io: kind of project "HTML", then tick "This file will be played in the browser".
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMITS = {'.pdf': 64, '.zip': 64, '.p16': 32, '.py': 32}  # MiB, same as in the player


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('game', type=Path)
    p.add_argument('--title', help='Shown on the start screen (default: file name)')
    p.add_argument('--start', default='', help='Start file inside a .zip game')
    p.add_argument('-o', '--output', type=Path, help='Default: <game>_itch.zip')
    args = p.parse_args()
    suffix = args.game.suffix.lower()
    if suffix not in LIMITS or not args.game.is_file():
        p.error('Select an existing .pdf, .p16, .py or .zip game.')
    if args.game.stat().st_size > LIMITS[suffix] * 1024**2:
        p.error(f'{args.game.name} is larger than {LIMITS[suffix]} MiB.')
    if args.start and suffix == '.zip':
        with zipfile.ZipFile(args.game) as z:
            if not any(n == args.start or n.endswith('/' + args.start) for n in z.namelist()):
                p.error('Start file is not in the ZIP: ' + args.start)
    docs = ROOT / 'docs'
    # Simple file name, so the browser never has to escape it.
    name = re.sub(r'[^A-Za-z0-9._-]+', '_', args.game.stem) + suffix
    config = {'title': args.title or args.game.stem, 'game': 'games/' + name, 'start': args.start}
    out = args.output or args.game.with_name(args.game.stem + '_itch.zip')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(docs.rglob('*')):
            rel = path.relative_to(docs).as_posix()
            if path.is_file() and not rel.startswith('games/') and rel not in ('player-config.js', '.nojekyll'):
                z.write(path, rel)
        z.writestr('player-config.js', 'globalThis.PY16_PLAYER=' + json.dumps(config, ensure_ascii=True) + ';\n')
        z.write(args.game, config['game'])
    print(f'{out} ({out.stat().st_size / 1e6:.1f} MB) - ready for itch.io')


if __name__ == '__main__':
    main()
