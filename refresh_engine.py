"""Put the current py16/ sources into the existing engine archives (no Pygbag needed)."""
import io
import tarfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sources():
    yield 'assets/main.py', (ROOT / 'main.py').read_bytes()
    for path in sorted((ROOT / 'py16').glob('*.py')):
        yield 'assets/py16/' + path.name, path.read_bytes()


def main():
    done = 0
    for base in ('docs', 'dist'):
        engine = ROOT / base / 'engine'
        if not (engine / 'py16player.apk').is_file():
            continue
        files = list(sources())
        with zipfile.ZipFile(engine / 'py16player.apk', 'w', zipfile.ZIP_DEFLATED) as z:
            for name, data in files:
                z.writestr(name, data)
        with tarfile.open(engine / 'py16player.tar.gz', 'w:gz') as t:
            for name, data in files:
                info = tarfile.TarInfo(name)
                info.size, info.mtime = len(data), int(time.time())
                t.addfile(info, io.BytesIO(data))
        print(f'Engine updated: {engine}')
        done += 1
    if not done:
        raise SystemExit('No built engine found in docs/ or dist/.')


if __name__ == '__main__':
    main()
