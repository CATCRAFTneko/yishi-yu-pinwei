import gzip
import hashlib
import json
import shutil
from pathlib import Path

manifest = json.loads(Path('chunks/manifest.json').read_text())
for item in manifest:
    target = Path('site') / item['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    if item['gzip']:
        packed = Path('site') / 'packed-file.tmp'
        with packed.open('wb') as out:
            for chunk in item['chunks']:
                with Path(chunk).open('rb') as source:
                    shutil.copyfileobj(source, out)
        with gzip.open(packed, 'rb') as source, target.open('wb') as out:
            shutil.copyfileobj(source, out)
        packed.unlink()
    else:
        with target.open('wb') as out:
            for chunk in item['chunks']:
                with Path(chunk).open('rb') as source:
                    shutil.copyfileobj(source, out)
    with target.open('rb') as source:
        if hashlib.file_digest(source, 'sha256').hexdigest() != item['sha256']:
            raise ValueError(f'Corrupt file: {target}')
