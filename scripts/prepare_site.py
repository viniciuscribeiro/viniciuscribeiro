"""Assemble Pages with versioned static resources and addressable walkthroughs."""
from pathlib import Path
from hashlib import sha256
from shutil import copytree
import json
out=Path('public')
out.mkdir(exist_ok=True)
copytree('assets',out/'assets',dirs_exist_ok=True)
page=Path('index.html').read_text()
for name in ('site.css','site.js'):
    asset=Path(name)
    data=asset.read_bytes()
    version=sha256(data).hexdigest()[:12]
    target=f'{asset.stem}.{version}{asset.suffix}'
    (out/target).write_bytes(data)
    # Retain stable URLs for people who opened the previous version.
    (out/name).write_bytes(data)
    page=page.replace('"'+name+'"','"'+target+'"')
(out/'index.html').write_text(page)
(out/'en.html').write_text(page.replace('data-language="pt"','data-language="en" data-start-language="en"',1).replace('<html lang="pt-BR"','<html lang="en"',1))
for project in json.loads(Path('assets/projects.json').read_text()):
    key=project['id']
    if not key.isascii() or not key.isalnum():raise ValueError('Invalid project route')
    (out/(key+'.html')).write_text(page.replace('data-language="pt"','data-language="pt" data-start-project="'+key+'"',1))
