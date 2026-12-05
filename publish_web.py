"""Package an existing, tested static build for GitHub Pages and static hosting."""
import argparse
import shutil
import zipfile
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('player', nargs='?', default='.', help='Player project with a built dist folder')
    args = p.parse_args()
    root = Path(args.player).resolve()
    dist, docs = root / 'dist', root / 'docs'
    for name in ('index.html', 'url-game.js', 'engine/index.html'):
        if not (dist / name).is_file():
            p.error(f'Missing dist/{name}; build or update the player first.')
    # Avoid deleting manually maintained pages or games in docs.
    if docs.exists():
        p.error('docs already exists. Back it up and rename/remove it before regenerating.')
    shutil.copytree(dist, docs)
    (docs / '.nojekyll').touch()
    out = root / 'PY16_Web_Player_Hosting.zip'
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for file in sorted(docs.rglob('*')):
            if file.is_file():
                z.write(file, file.relative_to(docs))
    print(f'GitHub Pages folder: {docs}\nStatic hosting ZIP: {out}')

if __name__ == '__main__':
    main()
