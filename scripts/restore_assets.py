"""Restore content-addressed Release assets without unsafe archive extraction."""
from pathlib import Path
import argparse, hashlib, json, shutil, zipfile

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--packs',type=Path,required=True)
parser.add_argument('--only',default='',help='Restore only paths with this repository-relative prefix')
args=parser.parse_args()
manifest=json.loads((ROOT/'release/manifest.json').read_text(encoding='utf-8'))
archives={}
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def destination(name):
    p=(ROOT/name).resolve()
    if not p.is_relative_to(ROOT.resolve()):raise ValueError('Unsafe path in manifest')
    return p
count=0
try:
    for row in manifest['files']:
        if row['storage']=='git' or not row['path'].startswith(args.only):continue
        target=destination(row['path'])
        if target.exists():
            if digest(target)==row['sha256']:continue
            raise RuntimeError('Refusing to overwrite changed file: '+row['path'])
        target.parent.mkdir(parents=True,exist_ok=True)
        temp=target.with_name(target.name+'.restoring')
        try:
            if row['storage']=='copy':
                source=destination(row['source'])
                if digest(source)!=row['sha256']:raise ValueError('Source checksum mismatch: '+row['source'])
                shutil.copyfile(source,temp)
            else:
                name=row['pack']
                if name not in archives:
                    pack=next(p for p in manifest['packs'] if p['name']==name)
                    path=args.packs/name
                    if digest(path)!=pack['sha256']:raise ValueError('Pack checksum mismatch: '+name)
                    archives[name]=zipfile.ZipFile(path)
                with archives[name].open('objects/'+row['sha256']) as src,temp.open('wb') as dst:
                    shutil.copyfileobj(src,dst)
            if temp.stat().st_size!=row['size'] or digest(temp)!=row['sha256']:
                raise ValueError('Asset checksum mismatch: '+row['path'])
            temp.replace(target);count+=1
        finally:
            if temp.exists():temp.unlink()
finally:
    for archive in archives.values():archive.close()
print('Restored',count,'assets')
