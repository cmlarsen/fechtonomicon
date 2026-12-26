"""order.py NAME [fit] : which blade is nearer the camera while the two cross in the picture, and by how much (cm, + = A nearer); crossing place on A and B (0 cross, 1 point)"""
import os,sys,json,numpy as np
from clash import *
n=sys.argv[1]; m=json.load(open(Path(os.environ.get('OSCAR_WORK',CACHE/'work'))/n/('motion.json' if 'fit' in sys.argv else 'physics.json'))); st=int(m['fps']/30); lo=m['trim'][0]; A,B=(x[::st] for x in m['men']); o=[]
for t,(a,b) in enumerate(zip(A,B)):
    p,r=np.array(a['cross']),np.array(b['cross']); u,v=np.array(a['tip'])-p,np.array(b['tip'])-r; M=np.array([[u[0],-v[0]],[u[2],-v[2]]]); 
    if abs(np.linalg.det(M))<1e-6: continue
    x,y=np.linalg.solve(M,(r-p)[[0,2]])
    if -.35<x<1.02 and -.35<y<1.02: o.append(f"{t+lo}:{((r+v*y)[1]-(p+u*x)[1])*100:+.0f}({x:.1f},{y:.1f})")
print(n,' '.join(o))
