import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE=Path(__file__).parent
def sec(t):
    m,s=t.split(':');return int(m)*60+float(s)
def clips():
    out=[]
    for l in (HERE/'clips.txt').read_text().splitlines():
        if not l.strip(): continue
        if l[0]=='@': _,n,tech,name=l.split(' ',3);k=0
        else:
            k+=1;c,a,b,title=l.split(' ',3)
            out.append(dict(folder=f'{n}-{tech}',tech=tech,name=name,clip=c,file=f'{n}-{tech}/{k:02d}-{c}.mp4',start=sec(a),end=sec(b),title=title))
    return out
def cut(src,dst,c):
    p=dst/c['file'];p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists() and p.stat().st_size>10000: return
    q=p.with_suffix('.part.mp4')
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',f"{c['start']:.3f}",'-i',str(src),'-t',f"{c['end']-c['start']:.3f}",
        '-an','-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2','-c:v','hevc_videotoolbox','-tag:v','hvc1','-q:v','62','-movflags','+faststart',str(q)],capture_output=True,text=True)
    if r.returncode: raise RuntimeError(c['file']+r.stderr)
    q.rename(p)
if __name__=='__main__':
    src,dst=Path(sys.argv[1]),Path(sys.argv[2])
    C=clips();assert all(c['end']>c['start'] for c in C);assert len({c['file'] for c in C})==len(C)
    with ThreadPoolExecutor(4) as e: list(e.map(lambda c:cut(src,dst,c),C))
    (dst/'index.json').write_text(json.dumps(C,indent=1,ensure_ascii=False))
    print(len(C),'clips',sum(c['end']-c['start'] for c in C)/60,'min')
