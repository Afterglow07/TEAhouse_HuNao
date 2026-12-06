"""Check current runtime assets and committed credential exclusions."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/'project/output/tea-card-watercolor-v25/deploy-public-v1'
config=json.loads((APP/'config.json').read_text(encoding='utf-8'))
errors=[];checked=0
for asset in config['assets'].values():
    entries=[asset.get('file')]+list(asset.get('variants',{}).values())
    for entry in entries:
        if not isinstance(entry,dict) or not entry.get('url'):continue
        url=entry['url']
        if urlsplit(url).scheme:
            errors.append('Remote runtime dependency: '+url);continue
        path=(APP/unquote(url.split('?')[0])).resolve()
        if not path.is_relative_to(APP.resolve()):errors.append('Unsafe runtime path');continue
        if not path.is_file():errors.append('Missing runtime asset: '+url);continue
        data=path.read_bytes();checked+=1
        if entry.get('size') is not None and entry['size']!=len(data):errors.append('Asset size mismatch: '+url)
        if entry.get('hash') and re.fullmatch('[0-9a-f]{32}',entry['hash']):
            if hashlib.md5(data).hexdigest()!=entry['hash']:errors.append('Asset hash mismatch: '+url)
for name in ['2677812.json','index.html','__start__.js','__settings__.js','playcanvas-stable.min.js','tea-card-watercolor.png']:
    if not (APP/name).is_file():errors.append('Missing entry file: '+name)
pattern=re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')
for path in ROOT.rglob('*'):
    if not path.is_file() or '.git' in path.parts or path==Path(__file__):continue
    if path.name.startswith('.env') and path.name!='.env.example':errors.append('Unexpected env file: '+str(path.relative_to(ROOT)))
    if path.suffix in {'.js','.py','.json','.md','.ts','.tsx','.ps1'}:
        if pattern.search(path.read_text(encoding='utf-8',errors='replace')):errors.append('Possible credential: '+str(path.relative_to(ROOT)))
print(json.dumps({'checked_assets':checked,'errors':errors},ensure_ascii=False,indent=2))
sys.exit(bool(errors))
