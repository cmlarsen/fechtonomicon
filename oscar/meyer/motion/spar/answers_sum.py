from clash import *
import pickle,collections
def outcome(r):
    a,b=r[0]<T,r[1]<T
    if a and b: return 'double' if abs(r[0]-r[1])<=.3*FPS else ('A' if r[0]<r[1] else 'B')
    return 'A' if a else 'B' if b else 'none'
for l in ['0.15','0.25','0.35','0.5']:
    jobs,res=pickle.load(open(D+f'duel-{l}-2.4.pkl','rb')); by=collections.defaultdict(list)
    for j,r in zip(jobs,res):
        by[j[:2]+(j[3],)].append((j[4],outcome(r),r[5],r[4]<T))
    n=len(by); ok=lambda x:x[2]>=350; hit=[k for k in by if dict((x[0],x[1]) for x in by[k]).get(('stand',))=='A']
    f=lambda c:sum(any(c(x) for x in by[k]) for k in hit)/len(hit)
    kinds=collections.Counter(x[0][0] for k in hit for x in by[k] if x[1]=='B' and ok(x)); tot=collections.Counter(x[1] for k in hit for x in by[k])
    print(l,'attacks',n,'that hit a man who stands',len(hit),'| B can win %.2f'%f(lambda x:x[1]=='B' and ok(x)),'can win with a bind %.2f'%f(lambda x:x[1]=='B' and ok(x) and x[3]),'can get away or parry %.2f'%f(lambda x:x[1]=='none' and ok(x)),'| all answers',{k:round(v/sum(tot.values()),2) for k,v in tot.items()},kinds.most_common(5))
