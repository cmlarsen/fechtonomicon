"""restamp.py REV [FOLDER] [write] : after a change of flow.py that cannot touch a move (a help text, where a guard is read from), gives the solved moves the stamp of the present solver.
REV = the commit whose flow.py solved them, FOLDER = where they are (work/flow). A move is taken only if its stamp fits the solver of REV and the present stations, and if it has no fault. Prints the changed lines first: read them. Without `write` nothing is written.
Before you use it solve three moves again in another OSCAR_WORK and find them equal number for number. If the change can touch a move, solve again instead."""
import subprocess
from flow import *
def solver(t): x=t.split(MARK)[0].split('# ---- a guard'); return hashlib.md5((x[0]+x[1].split('# ---- the moves')[1]).encode()).hexdigest()
if __name__=='__main__':
    av=[x for x in sys.argv[1:] if x!='write']; src=Path(av[1]).expanduser() if len(av)>1 else FLOW; t=subprocess.run(['git','show',f'{av[0]}:./flow.py'],capture_output=True,text=True,check=True).stdout; new=(HERE/'flow.py').read_text(); assert solver(new)==SOLVER
    import difflib; [print(x[:200]) for x in difflib.unified_diff(t.split(MARK)[0].splitlines(),new.split(MARK)[0].splitlines(),lineterm='',n=0) if x[:2] not in('--','++','@@')]
    old=solver(t); S=stations(); n=0; miss=[]
    for i in ids():
        a,b=i.split('-')[:2]; f=src/f'{i}.json'; y=json.load(open(f)) if f.exists() else {}
        if y.get('key')!=hashlib.md5((json.dumps([S[a],S[b]])+old).encode()).hexdigest() or y['faults_text'] or not y.get('judged'): miss.append(i); continue
        n+=1; y['key']=stamp(S[a],S[b])
        if 'write' in sys.argv: json.dump(y,open(FLOW/f'{i}.json','w'))
    print(n,'moves can keep their numbers'+(', written' if 'write' in sys.argv else ', nothing written')+(f'; to solve: '+' '.join(miss) if miss else ''))
