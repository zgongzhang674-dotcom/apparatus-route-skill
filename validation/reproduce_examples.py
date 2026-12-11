"""Reproduce authored development examples with original, hash-checked public inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--sources-dir',type=Path)
    args=ap.parse_args()
    here=Path(__file__).resolve().parent
    scripts=here.parent/'skill/scripts'
    out=args.out.resolve()
    if out==here or here in out.parents:
        raise SystemExit('Choose an output outside the validation source directory.')
    work=out/'inputs';sources=work/'sources';sources.mkdir(parents=True,exist_ok=True)
    for row in json.loads((here/'source-manifest.json').read_text(encoding='utf-8')):
        p=sources/row['file']
        if args.sources_dir:shutil.copyfile(args.sources_dir/row['file'],p)
        elif not p.exists():
            request=urllib.request.Request(row['url'],headers={'User-Agent':'ApparatusRoute-source-reproduction/1.2'})
            with urllib.request.urlopen(request,timeout=60) as r:p.write_bytes(r.read())
        if hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:
            raise SystemExit('Source version differs: '+row['file']+'; review it before changing the specification.')
    for p in (here/'local-sources').iterdir():shutil.copyfile(p,sources/p.name)
    for p in (here/'specs').iterdir():shutil.copyfile(p,work/p.name)
    shutil.copyfile(here/'original-apparatus.svg',work/'original.svg')
    def run(script,*argv):
        subprocess.run([sys.executable,'-B',str(scripts/script),*map(str,argv)],check=True)
    run('network.py','--spec',work/'nfkb.json','--out',out/'mechanism')
    for letter in 'ABCD':
        run('extract_table.py','--spec',work/f'extract-{letter}.json','--out',work/'data'/letter)
        run('plot_csv.py','--spec',work/f'plot-{letter}.json','--out',out/f'chart-{letter}')
    run('edit_svg.py','--source',work/'original.svg','--patch',work/'edit-patch.json','--out',out/'edited')
    print(json.dumps({'status':'completed','examples':6,'scope':'Authored local examples, not official cases or an independent Agent benchmark.'}))

if __name__=='__main__':main()
