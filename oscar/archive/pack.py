"""pack.py [list] : packs our work that lies outside the repository into this folder, one archive per kind, and writes files.txt with the size and SHA-256 of every file.
Films, frames of films and every sheet that shows them stay out, and so do downloaded programs. `list` prints the kinds and sizes and packs nothing."""
import collections,hashlib,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent; H=Path.home()
ROOTS={'caleb-work2':H/'Library/Caches/oscar-motion','shop16':H/'CalebApps/fechtonomicon-work-archive/shop16/oscar-motion','exports':H/'Desktop/Oscar motions'}
FOREIGN={'venv','node_modules','install','__pycache__','yt','bl','data-packs'}; FILM={'frames','f60','over','cap'}; PICTURE={'.jpg','.png','.webp'}
def ours(root,rel):
    p=rel.parts; top=p[0]; end=rel.suffix.lower()
    if top=='makehuman': return rel.name=='man-a.glb'
    if rel.name in('.DS_Store','dl.log','overlay.png') or FOREIGN&set(p): return False
    if root=='exports': return not rel.name.endswith('-video.mp4')
    if FILM&set(p[:-1]) or end in('.mp4','.vtt') or rel.name.endswith('.info.json'): return False
    if end in PICTURE and top=='sparring': return False
    return not(end in PICTURE and top in('work','try') and len(p)==3)
def kind(rel):
    end=rel.suffix.lower()
    return 'films' if end in('.mp4','.wav') else 'models' if end=='.blend' else ('pictures-spar' if rel.parts[0]=='spar' else 'pictures') if end in PICTURE else 'solves'
def files():
    for name,root in ROOTS.items():
        for d,ds,fs in os.walk(root):
            ds[:]=sorted(x for x in ds if x not in FOREIGN)
            for f in sorted(fs):
                rel=(Path(d)/f).relative_to(root)
                if not (Path(d)/f).is_symlink() and ours(name,rel): yield kind(rel),name,rel
if __name__=='__main__':
    kinds=collections.defaultdict(list); [kinds[k].append((n,r)) for k,n,r in files()]
    for k,v in sorted(kinds.items()): print(f'{k:14} {len(v):6} files {sum((ROOTS[n]/r).stat().st_size for n,r in v)/1e6:8.0f} MB',flush=True)
    if 'list' in sys.argv: sys.exit()
    links=HERE/'roots'; links.mkdir(exist_ok=True)
    for n,r in ROOTS.items(): (links/n).unlink(missing_ok=True); (links/n).symlink_to(r)
    def pack(item):
        k,v=item; v=sorted(v,key=lambda x:(x[1].name,x[0],str(x[1]))); t=subprocess.Popen(['tar','--no-xattrs','--no-mac-metadata','-C',str(links),'-cf','-','--null','-T','-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        z=subprocess.Popen(['nice','-n','10','zstd','-q','-f','-17' if k=='solves' else '-6','-T8','--long=31','-o',str(HERE/f'{k}.tar.zst')],stdin=t.stdout); t.stdin.write(b'\0'.join(f'{n}/{r}'.encode() for n,r in v)); t.stdin.close()
        assert z.wait()==0 and t.wait()==0,k; print(k,round((HERE/f'{k}.tar.zst').stat().st_size/1e6),'MB',flush=True)
    def line(x): k,n,r=x; b=(ROOTS[n]/r).read_bytes(); return f'{hashlib.sha256(b).hexdigest()} {len(b)} {k} {n}/{r}\n'
    with ThreadPoolExecutor(5) as ex: list(ex.map(pack,kinds.items()))
    with ThreadPoolExecutor(8) as ex: (HERE/'files.txt').write_text(''.join(sorted(ex.map(line,[(k,n,r) for k,v in kinds.items() for n,r in v]),key=lambda s:s.split(' ',3)[3])))
