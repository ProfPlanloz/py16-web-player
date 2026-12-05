"""Build static PY-16 Web Player. The local server is for testing only."""
import argparse
import http.server
import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def decorate_engine(path):
    html = path.read_text(encoding='utf-8')
    # Add diagnostic listeners before the Pygbag loader script.
    html, count = re.subn(r'(<html\b[^>]*>)', r'\1<script src="engine-diagnostics.js"></script><style>body{background:#11182a!important}canvas{image-rendering:pixelated!important}</style>', html, count=1, flags=re.I)
    if not count:
        raise RuntimeError('Unbekanntes Pygbag-HTML-Format')
    path.write_text(html, encoding='utf-8')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--serve', action='store_true')
    p.add_argument('--host', default='127.0.0.1', help='Use 0.0.0.0 for trusted LAN testing')
    p.add_argument('--port', type=int, default=8000)
    p.add_argument('--serve-only', action='store_true', help='Vorhandenen dist-Ordner ohne neuen Build starten')
    args = p.parse_args()
    dist = ROOT / 'dist'
    if not args.serve_only:
        if importlib.util.find_spec('pygbag') is None:
            p.error('Pygbag fehlt. Installieren: python -m pip install -r requirements-web.txt')
        app = ROOT / '.web-build' / 'py16player'
        app.mkdir(parents=True, exist_ok=True)
        if (app / 'py16').exists():
            shutil.rmtree(app / 'py16')
        shutil.copytree(ROOT / 'py16', app / 'py16', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        shutil.copy2(ROOT / 'main.py', app / 'main.py')
        generated = app / 'build' / 'web'
        if generated.exists():
            shutil.rmtree(generated)
        subprocess.run([sys.executable, '-m', 'pygbag', '--build', '--no_opt', '--can_close', '1', '--width', '768', '--height', '672', '--title', 'PY-16 Web Player', '--app_name', 'py16player', str(app)], check=True, cwd=ROOT)
        if not (generated / 'index.html').is_file():
            raise RuntimeError('Pygbag hat keine index.html erstellt')
        if not any(generated.glob('*.apk')) and not any(generated.glob('*.tar.gz')):
            raise RuntimeError('Pygbag hat kein Spielarchiv erstellt')
        if dist.exists():
            shutil.rmtree(dist)
        shutil.copytree(ROOT / 'site', dist, ignore=shutil.ignore_patterns('engine-diagnostics.js'))
        shutil.copytree(generated, dist / 'engine')
        shutil.copy2(ROOT / 'site' / 'engine-diagnostics.js', dist / 'engine' / 'engine-diagnostics.js')
        decorate_engine(dist / 'engine' / 'index.html')
        print(f'Web Player fertig: {dist}', flush=True)
    if args.serve or args.serve_only:
        if not (dist / 'index.html').is_file():
            p.error('Kein dist-Ordner vorhanden. Erst einen Build erstellen.')
        from functools import partial
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(dist))
        with http.server.ThreadingHTTPServer((args.host, args.port), handler) as server:
            print(f'Im Browser öffnen: http://localhost:{args.port}/ (Strg+C zum Beenden)', flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
if __name__ == '__main__':
    main()
