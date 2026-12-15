"""Build Oscar (featureless lay figure) + feder + rig, apply the solved guards, save and render.
blender -b --factory-startup -P build.py -- [fast] [guard names...]"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
from body import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# set:NAME builds only that set (into sets/NAME); without it all sets go into one file
import importlib,glob
SET=next((a[4:] for a in args if a.startswith('set:')),None); SETS=[SET] if SET else [None]+sorted(os.path.basename(f)[4:-3] for f in glob.glob(H+'/set_*.py'))
G={}; POSES={}
for s_ in SETS:
    G.update(importlib.import_module('set_'+s_ if s_ else 'guards').G); POSES.update(json.load(open(H+(f'/sets/{s_}' if s_ else '')+'/poses.json')))
OUT=H+(f'/sets/{SET}' if SET else '')
FAST='fast' in args; ONLY=[a for a in args if a in G or a=='Rest'] ; NORENDER='norender' in args
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
def coll(n): c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
cO,cF,cS=coll('Oscar'),coll('Feder'),coll('Studio')
# ---------------------------------------------------------------- materials
def mat(name,col,rough,metal=0,bump=0,scale=60):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=(*col,1); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if bump:
        tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.002
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
TAN=mat('Oscar clay',(.47,.325,.195),.56,0,.18,9); DARK=mat('Oscar joint',(.085,.05,.028),.6)
STEEL=mat('Feder steel',(.40,.41,.43),.50,1); BLACK=mat('Feder furniture',(.16,.16,.17),.35,1); LEATHER=mat('Grip leather',(.10,.028,.014),.55,0,.5,220)
# grime in the seams: ambient occlusion darkens the clay
nt=TAN.node_tree; ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.016; ao.samples=8; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.25; cr.color_ramp.elements[0].color=(.07,.04,.022,1); cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[1].color=(.47,.325,.195,1)
nt.links.new(ao.outputs['AO'],cr.inputs['Fac']); nt.links.new(cr.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
# ---------------------------------------------------------------- mesh helpers
def mesh(name,v,f):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.update(); return me
def lathe(rows,k=96,n=2.0,sub=10,axis='y'):
    """rows: (t along the bone, rx, rz, off_x, off_z) smoothed with a monotone spline; ends close with round caps."""
    R=np.array([list(r)+[0]*(5-len(r)) for r in rows],float); t=R[:,0]; T=[]
    for i in range(len(R)-1):
        for u in np.linspace(0,1,sub,endpoint=False): T.append(t[i]+(t[i+1]-t[i])*u)
    T.append(t[-1]); T=np.array(T); cols=[]
    for c in range(1,5):
        y=R[:,c]; h=np.diff(t); d=np.diff(y)/h; m=np.zeros(len(t)); m[0],m[-1]=d[0],d[-1]
        for i in range(1,len(t)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
        i=np.clip(np.searchsorted(t,T,'right')-1,0,len(t)-2); s=(T-t[i])/h[i]
        cols.append((2*s**3-3*s**2+1)*y[i]+(s**3-2*s**2+s)*h[i]*m[i]+(-2*s**3+3*s**2)*y[i+1]+(s**3-s**2)*h[i]*m[i+1])
    V=[];F=[]
    for j,tt in enumerate(T):
        for a in range(k):
            c,s=math.cos(2*math.pi*a/k),math.sin(2*math.pi*a/k); p=2/n
            V.append((cols[2][j]+max(cols[0][j],1e-4)*abs(c)**p*np.sign(c),tt,cols[3][j]+max(cols[1][j],1e-4)*abs(s)**p*np.sign(s)))
    for j in range(len(T)-1):
        for a in range(k): F.append((j*k+a,j*k+(a+1)%k,(j+1)*k+(a+1)%k,(j+1)*k+a))
    F.append(tuple(range(k))[::-1]); F.append(tuple(range(len(V)-k,len(V))))
    V=np.array(V)
    if axis=='z': V=np.c_[V[:,0],-V[:,2],V[:,1]]      # rows run upward; rz>0 side faces -Y (front)
    return V,F
def ball(c,r,seg=80):
    r=np.broadcast_to(r,3); me=bpy.data.meshes.new('b'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1); bm.to_mesh(me); bm.free()
    V=np.array([v.co for v in me.vertices])*r+np.asarray(c); F=[tuple(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); return V,F
def cyl(a,b,r,k=24):
    a,b=np.asarray(a,float),np.asarray(b,float); d=unit(b-a); u=unit(np.cross(d,[.3,.5,.81])); w=np.cross(d,u)
    V=[p+r*(math.cos(t)*u+math.sin(t)*w) for p in(a,b) for t in np.arange(k)*2*math.pi/k]
    return np.array(V),[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
def obj(name,VF,m,c):
    o=bpy.data.objects.new(name,mesh(name,*VF)); c.objects.link(o); o.data.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); return o
def applymods(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old=o.data; o.modifiers.clear(); o.data=me; bpy.data.meshes.remove(old); me.shade_smooth()
def sculpt(name,adds,cuts,vox=.003,smooth=8,m=TAN,c=None,raw=False):
    """Union of closed solids, minus cutters, voxel-remeshed and softened like a cast part."""
    o=obj(name,adds[0],m,c or cO); tmp=[]
    for op,L in(('UNION',adds[1:]),('DIFFERENCE',cuts)):
        for a in L:
            t=obj('t',a,m,cO); tmp.append(t); d=o.modifiers.new('b','BOOLEAN'); d.operation=op; d.object=t; d.solver='EXACT'
    if raw:                                   # exact cut: clean socket rims, smooth shading with crisp edges
        applymods(o); o.data.materials.clear(); o.data.materials.append(m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(38))
        for t in tmp: bpy.data.objects.remove(t)
        return o
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox*(1.5 if FAST else 1); s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth
    applymods(o); o.data.materials.clear(); o.data.materials.append(m)
    for t in tmp: bpy.data.objects.remove(t)
    return o
# ---------------------------------------------------------------- rest skeleton (arms lowered, palms in)
def ik(S,W,a,b,n):
    v=W-S; d=np.linalg.norm(v); u=v/d; ca=(a*a+d*d-b*b)/(2*a*d); n=unit(n-u*(u@n)); return S+a*(ca*u+math.sqrt(max(0,1-ca*ca))*n)
def limb(d,n,kind):     # frame: y along the bone, x the hinge axis, z towards the back of the limb
    y=unit(d); f=np.asarray(n)*(1 if kind=='leg' else -1); x=unit(np.cross(f,y)); return np.c_[x,y,np.cross(x,y)]
def M(R,p): m=np.eye(4); m[:3,:3]=R; m[:3,3]=p; return m
X,Y,Z=np.eye(3); UP=np.c_[X,Z,-Y]        # upright bone: y up, z to the front
def frames(r):
    """World matrix of every bone from solver output r (also used for the rest pose)."""
    a=lambda k:np.array(r[k],float); B={}
    B['hips']=M(a('Rpel')@UP,a('pel'))
    for i,n in enumerate(('waist','ribs','chest')): B[n]=M(np.array(r['Rsp'][i])@UP,np.array(r['Jsp'][i]))
    nd=unit(a('headj')-a('neck')); Rn=a('Rch'); hx=unit(a('Rhead')[:,0]*.5+Rn[:,0]*.5); hx=unit(hx-nd*(hx@nd)); B['neck']=M(np.c_[hx,nd,np.cross(hx,nd)],a('neck')); B['head']=M(a('Rhead')@UP,a('headj'))
    for s,sg in(('R',-1),('L',1)):
        Rc=a('Rcl'+s); d=unit(a('sh'+s)-a('cl'+s)); x=unit(np.cross(d,Rc[:,2])); B['clavicle.'+s]=M(np.c_[x,d,np.cross(x,d)],a('cl'+s))
        S,E,W=a('sh'+s),a('el'+s),a('wr'+s); n=a('en'+s); B['upper_arm.'+s]=M(limb(E-S,n,'arm'),S); B['forearm.'+s]=M(limb(W-E,n,'arm'),E); B['hand.'+s]=M(a('Rh'+s),W)
        P,K,A=a('hi'+s),a('kn'+s),a('an'+s); n=a('kp'+s); B['thigh.'+s]=M(limb(K-P,n,'leg'),P); B['shin.'+s]=M(limb(A-K,n,'leg'),K)
        f=a('ft'+s); B['foot.'+s]=M(np.c_[np.cross(f,Z),f,Z],A)
    B['feder']=M(a('Rs'),a('cross')); return B
def restsolve():
    r={'Rpel':np.eye(3),'pel':Z*HIP_Z,'Rsp':[np.eye(3)]*3,'Jsp':[Z*(HIP_Z+j) for j in J],'Rch':np.eye(3),'neck':Z*(HIP_Z+NECK),'headj':Z*(HIP_Z+HEADJ),'Rhead':np.eye(3)}
    for s,sg in(('R',-1),('L',1)):
        m=np.array([sg,1,1]); r['cl'+s]=CLAV*m+Z*HIP_Z; r['sh'+s]=SHO*m+Z*HIP_Z; r['Rcl'+s]=np.eye(3)
        d=unit([sg*.42,0,-1]); S=r['sh'+s]; W=S+d*(UARM+FARM)*.994; r['en'+s]=Y; r['el'+s]=ik(S,W,UARM,FARM,Y); r['wr'+s]=W; n=unit(np.cross(d,Y)*-sg); n=unit([sg,0,.42]); y=d; x=np.cross(y,n); r['Rh'+s]=np.c_[x,y,n]
        hp=np.array([sg*HIP_X,0,HIP_Z]); A=np.array([sg*(HIP_X+.02),0,ANKLE_Z]); A[2]=hp[2]-(THIGH+SHIN)*.9965; A[2]=max(A[2],ANKLE_Z); r['hi'+s]=hp; r['an'+s]=A; r['kp'+s]=-Y; r['kn'+s]=ik(hp,A,THIGH,SHIN,-Y); f=unit([sg*.2,-1,0]); r['ft'+s]=f
    r['Rs']=np.c_[-Y,X,Z]; r['Rs']=np.c_[X,np.cross(Z,X),Z]; r['cross']=np.array([-.75,0,POMMEL+.03]); return r
REST=restsolve(); B0=frames(REST)
# ---------------------------------------------------------------- hands: (u radial, y distal, z dorsal)
FING={'index':((.0285,.090,.000),(.044,.027,.021),.0096,9),'middle':((.0085,.0955,.0025),(.048,.031,.022),.0099,2),'ring':((-.0115,.091,.001),(.044,.029,.022),.0094,-6),'little':((-.030,.082,-.003),(.034,.021,.019),.0083,-15)}
THB=np.array([.021,.024,-.010]); THL=(.044,.034,.027); THR=.0112
def rot(ax,a): a=np.asarray(a,float); ax=unit(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
U_,D_,N_=np.eye(3)                        # radial, distal, dorsal.  flexion turns D towards -N
_d=unit([.024,.038,-.018]); _e=np.array([-.10,.66,-.74]); _n=-unit(_e-_d*(_d@_e)); TH0=np.c_[np.cross(_d,_n),_d,_n]   # thumb already opposes the fingers
def chain(base,R,L,fl):
    out=[]; p=np.array(base,float)
    for l,a in zip(L,fl): R=R@rot(U_,-a); out.append((p.copy(),R.copy(),l)); p=p+R@D_*l
    return out,p
def finger(name,fl,spread=0.): b,L,r,fan=FING[name]; return chain(b,rot(N_,-math.radians(fan*(1-spread)+{'index':-2.2,'middle':-.6,'ring':.6,'little':2.6}[name]*spread)),L,fl)
def thumb(v): return chain(THB,TH0@rot(D_,v[2])@rot(N_,v[0]),THL,(v[1],v[3],v[4]))
def nm(f,x0,step,it=700):                 # small Nelder-Mead
    n=len(x0); S=[np.array(x0,float)]+[np.array(x0,float)+np.eye(n)[i]*step for i in range(n)]; V=[f(s) for s in S]
    for _ in range(it):
        o=np.argsort(V); S=[S[i] for i in o]; V=[V[i] for i in o]; c=np.mean(S[:-1],0); xr=c+(c-S[-1]); fr=f(xr)
        if fr<V[0]: xe=c+2*(c-S[-1]); fe=f(xe); S[-1],V[-1]=(xe,fe) if fe<fr else (xr,fr)
        elif fr<V[-2]: S[-1],V[-1]=xr,fr
        else:
            xc=c+.5*(S[-1]-c); fc=f(xc)
            if fc<V[-1]: S[-1],V[-1]=xc,fc
            else: S=[S[0]]+[S[0]+.5*(s-S[0]) for s in S[1:]]; V=[V[0]]+[f(s) for s in S[1:]]
    return S[int(np.argmin(V))]
HR={'R':HANDLE_R*.985,'L':HANDLE_R*.895}   # handle radius under each hand
GC=H+'/grips.json'; GCD=json.load(open(GC)) if os.path.exists(GC) else {}
def wrap(tau,hr):
    k=f'{round(math.degrees(tau))}_{hr*1e4:.0f}'
    if k not in GCD: GCD[k]={a:np.asarray(v).tolist() for a,v in wrap_(math.radians(float(k.split('_')[0])),hr).items()}; json.dump(GCD,open(GC,'w'))
    return GCD[k]
def wrap_(tau,HANDLE_R):
    """Close the hand on the handle (axis tilted by tau in the palm plane)."""
    GRIP_C=grip_c(tau,BLADE_DZ if HANDLE_R==BLADE_R else 0); ax=math.cos(tau)*U_+math.sin(tau)*D_; dist=lambda p:np.linalg.norm(np.cross(p-GRIP_C,ax)); out={}; segs=[]
    for n,(b,L,r,_) in FING.items():
        def cost(a):
            c,tip=finger(n,a,1); e=0
            for i,(p,R,l) in enumerate(c):
                for t in(.3,.6,.95): d=dist(p+R@D_*l*t)-(HANDLE_R+r*(1-.06*i)); e+=d*d*(8 if d<0 else 1)
            lim=((.35,1.65),(.5,1.85),(.2,1.3)); return e*1e4+sum(max(0,lo-x)**2+max(0,x-hi)**2 for x,(lo,hi) in zip(a,lim))*20
        a=nm(cost,[1.1,1.4,.8],.2); out[n]=a; c,_t=finger(n,a,1); segs+=[(p+R@D_*l*t,r) for p,R,l in c for t in(0,.33,.66,1)]
    SP=np.array([x[0] for x in segs]); SR=np.array([x[1] for x in segs])
    idx=[(p+R@D_*l*t) for p,R,l in finger('index',out['index'],1)[0][1:] for t in(0,.5,1)]
    s0=min(max(ax@(q-GRIP_C) for q in idx)+FING['index'][2]*.95+THR*.9,.0475)
    tgt=GRIP_C+ax*s0+unit([0,.35-1.1*math.sin(tau),-.9])*(HANDLE_R+THR*.86)
    def cost(v):
        c,tip=thumb(v); e=np.sum((tip-tgt)**2)*1.0
        for i,(p,R,l) in enumerate(c):
            for t in(.35,.7,1):
                q=p+R@D_*l*t; d=dist(q)-(HANDLE_R+THR)
                over=ax@(q-GRIP_C)+THR-.0600; e+=12*max(0,over)**2
                if i: e+=d*d*(8 if d<0 else 2.5 if i==2 else .8)
                elif d<0: e+=d*d*6
                g=np.minimum(0,np.linalg.norm(q-SP,axis=1)-(THR+SR)*.95); e+=5*(g@g)
        return e*1e4+sum(max(0,abs(x)-m)**2 for x,m in zip(v,(.6,.6,.5,1.1,1.2)))*20+sum(max(0,.12-x)**2 for x in v[3:])*20
    best=min((nm(cost,s,.25,900) for s in([0,0,0,.4,.5],[.2,.2,.2,.3,.3],[-.2,.2,-.2,.5,.5],[0,-.2,0,.7,.7])),key=cost); out['thumb']=best; out['err']=cost(best); return out
def hand_bones(sg):      # rest matrices in hand space
    m=np.diag([sg,1,1]); o={}
    for n in FING:
        c,_=finger(n,(.12,.12,.08))
        for i,(p,R,l) in enumerate(c): o[f'{n}.{i+1}']=(m@p,m@R@np.diag([sg,1,1]),l)
    c,_=thumb((0,0,0,.1,.1))
    for i,(p,R,l) in enumerate(c): o[f'thumb.{i+1}']=(m@p,m@R@np.diag([sg,1,1]),l)
    return o
def hand_pose(sg,w):
    m=np.diag([sg,1,1]); o={}
    for n in FING:
        for i,(p,R,l) in enumerate(finger(n,w[n],1)[0]): o[f'{n}.{i+1}']=(m@p,m@R@m)
    for i,(p,R,l) in enumerate(thumb(w['thumb'])[0]): o[f'thumb.{i+1}']=(m@p,m@R@m)
    return o
HB={'R':hand_bones(-1),'L':hand_bones(1)}
# ---------------------------------------------------------------- armature
ar=bpy.data.armatures.new('Oscar rig'); rig=bpy.data.objects.new('Oscar rig',ar); cO.objects.link(rig); bpy.context.view_layer.objects.active=rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
LEN={'hips':.09,'waist':.085,'ribs':.085,'chest':.25,'neck':.085,'head':.20,'clavicle':.15,'upper_arm':UARM,'forearm':FARM,'hand':.085,'thigh':THIGH,'shin':SHIN,'foot':.15,'feder':.25}
PAR={'waist':'hips','ribs':'waist','chest':'ribs','neck':'chest','head':'neck'}
for s in'RL': PAR.update({'clavicle.'+s:'chest','upper_arm.'+s:'clavicle.'+s,'forearm.'+s:'upper_arm.'+s,'hand.'+s:'forearm.'+s,'thigh.'+s:'hips','shin.'+s:'thigh.'+s,'foot.'+s:'shin.'+s})
REST_B={}
def eb(n,m,l,par=None,deform=True):
    e=ar.edit_bones.new(n); e.head=(0,0,0); e.tail=(0,l,0); e.matrix=Matrix(m.tolist()); e.length=l; e.use_deform=deform
    if par: e.parent=ar.edit_bones[par]
    REST_B[n]=np.array(m)
eb('root',M(np.eye(3),np.zeros(3)),.3,None,False)
for n,m in B0.items(): eb(n,m,LEN[n.split('.')[0]],PAR.get(n,'root'),n!='feder')
for s in'RL':
    for n,(p,R,l) in HB[s].items():
        k,i=n.split('.'); eb(f'{n}.{s}',B0['hand.'+s]@M(R,p),l,f'{k}.{int(i)-1}.{s}' if i!='1' else 'hand.'+s)
    eb('ctrl_hand.'+s,B0['hand.'+s],.12,'feder',False); eb('ctrl_foot.'+s,B0['foot.'+s],.2,'root',False)
    POLE=.35
    eb('pole_elbow.'+s,M(np.eye(3),REST['el'+s]+REST['en'+s]*POLE),.06,'root',False); eb('pole_knee.'+s,M(np.eye(3),REST['kn'+s]+REST['kp'+s]*POLE),.06,'root',False)
bpy.ops.object.mode_set(mode='OBJECT')
pb=rig.pose.bones
for b in pb: b.rotation_mode='QUATERNION'
for s in'RL':
    for low,ct,pole,end,ang in(('forearm','ctrl_hand','pole_elbow','hand',None),('shin','ctrl_foot','pole_knee','foot',None)):
        c=pb[f'{low}.{s}'].constraints.new('IK'); c.name='IK'; c.target=rig; c.subtarget=f'{ct}.{s}'; c.pole_target=rig; c.pole_subtarget=f'{pole}.{s}'; c.chain_count=2; c.iterations=200
        c.pole_angle=math.radians(-90 if low=='shin' else 90)
        r=pb[f'{end}.{s}'].constraints.new('COPY_ROTATION'); r.name='follow control'; r.target=rig; r.subtarget=f'{ct}.{s}'
# bone collections + widgets
bc={n:ar.collections.new(n) for n in('Controls','Body (FK)','Fingers','Deform')}
CTRL={'root','feder'}|{f'{a}.{s}' for s in'RL' for a in('ctrl_hand','ctrl_foot','pole_elbow','pole_knee')}
for b in ar.bones:
    k=b.name.split('.')[0]
    bc['Controls' if b.name in CTRL else 'Fingers' if k in(*FING,'thumb') else 'Body (FK)' if k in('hips','waist','ribs','chest','neck','head','clavicle') else 'Deform'].assign(b)
bc['Deform'].is_visible=False; bc['Fingers'].is_visible=False; ar.display_type='WIRE'; rig.show_in_front=True
cW=coll('Widgets'); cW.hide_render=True; cW.hide_viewport=True
def wid(name,v,e): me=bpy.data.meshes.new(name); me.from_pydata(v,e,[]); o=bpy.data.objects.new(name,me); cW.objects.link(o); return o
circ=lambda r,ax=1,y=0,k=32:([tuple(np.insert([r*math.cos(t),r*math.sin(t)],ax,y)) for t in np.arange(k)*2*math.pi/k],[(i,(i+1)%k) for i in range(k)])
WR=wid('W_ring',*circ(1)); WB=wid('W_box',[(x,y,z) for x in(-.5,.5) for y in(-.4,1.1) for z in(-.5,.3)],[(0,1),(0,2),(0,4),(3,1),(3,2),(3,7),(5,1),(5,4),(5,7),(6,2),(6,4),(6,7)]); WS=wid('W_ball',circ(.5,0)[0]+circ(.5,1)[0]+circ(.5,2)[0],[(i+o,(i+1)%32+o) for o in(0,32,64) for i in range(32)])
for n,w,k in[('root',WR,1.6),('hips',WR,2.4),('waist',WR,2.0),('ribs',WR,2.2),('chest',WR,.85),('neck',WR,1.0),('head',WR,.75),('feder',WR,.5)]: pb[n].custom_shape=w; pb[n].custom_shape_scale_xyz=(k,)*3
pb['root'].custom_shape_rotation_euler=(math.pi/2,0,0); pb['feder'].custom_shape_rotation_euler=(math.pi/2,0,0); pb['chest'].custom_shape_translation=(0,.12,0); pb['head'].custom_shape_translation=(0,.11,0)
for s in'RL':
    for n,w in(('ctrl_hand',WB),('ctrl_foot',WB),('pole_elbow',WS),('pole_knee',WS)): pb[f'{n}.{s}'].custom_shape=w
for b,p in[(b.name,b.name) for b in ar.bones]: ar.bones[p].color.palette='THEME01' if p.endswith('.R') else 'THEME04' if p.endswith('.L') else 'THEME09'
# ---------------------------------------------------------------- Oscar's parts, modelled in bone space
def attach(o,bone):
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone; L=ar.bones[bone].length; o.matrix_parent_inverse=Matrix.Translation((0,-L,0))
P=HIP_Z
def wz(name,bone,adds,cuts,**k):          # part given in world rest coordinates -> bone space
    I=np.linalg.inv(REST_B[bone]); f=lambda vf:(np.c_[vf[0],np.ones(len(vf[0]))]@I.T[:,:3],vf[1]); o=sculpt(name,[f(a) for a in adds],[f(a) for a in cuts],**k); attach(o,bone); return o
z=lambda rows,n=2.2:lathe([(P+r[0],*r[1:]) for r in rows],k=128,n=n,axis='z')
SH=[REST['sh'+s] for s in'RL']; HP=[REST['hi'+s] for s in'RL']
# pelvis, waist, ribs, chest: stacked shells that slide over each other like the reference
hipcut=[ball(h+np.array([sg*.026,0,-.028]),.0895) for h,sg in zip(HP,(-1,1))]
wz('Oscar pelvis','hips',[z([(-.115,.018,.030),(-.108,.045,.052),(-.07,.095,.082),(-.02,.148,.101),(.03,.158,.103),(.07,.142,.095),(.10,.122,.085),(.112,.105,.074),(.117,.05,.04)],2.15)],hipcut,raw=True)
wz('Oscar waist','waist',[z([(.086,.04,.03),(.089,.085,.065),(.097,.108,.078),(.125,.118,.085),(.160,.120,.086),(.178,.117,.084),(.188,.107,.076),(.192,.05,.04)],2.3)],[])
wz('Oscar ribs','ribs',[z([(.150,.04,.03),(.160,.09,.066),(.182,.117,.083),(.225,.127,.088),(.275,.130,.089),(.33,.122,.084),(.35,.06,.05)],2.3)],[])
ch=z([(.262,.06,.05),(.268,.112,.082),(.280,.139,.101),(.33,.149,.108),(.38,.159,.110),(.43,.165,.105),(.475,.163,.093),(.515,.142,.077),(.545,.092,.062),(.562,.066,.055),(.570,.05,.045)],2.6)
V=ch[0]; fr=np.clip(-V[:,1]/.11,0,1)*np.exp(-((V[:,2]-P-.30)/.05)**2); side=np.clip(np.abs(V[:,0])/.14,0,1); V[:,2]+=(.045*side**2*np.clip(-V[:,1]/.05+.3,0,1)-.012*(1-side))*np.clip((P+.40-V[:,2])/.10,0,1)   # shield-shaped lower edge
pec=np.exp(-((np.abs(V[:,0])-.062)/.05)**2-((V[:,2]-P-.385)/.055)**2)*np.clip(-V[:,1]/.08,0,1); V[:,1]-=.010*pec
wz('Oscar chest','chest',[ch],[(lambda a:a)(ball((0,0,P+.600),(.062,.058,.040)))],raw=True)
wz('Oscar neck','neck',[z([(.545,.03,.03),(.553,.052,.050),(.575,.054,.052),(.60,.049,.049),(.645,.050,.052),(.68,.045,.048),(.695,.02,.02)],2)],[])
# egg head: broad cranium, narrow chin, no face
Vh,Fh=ball((0,0,0),1,72); t=Vh[:,2]; w=1+.17*t-.07*t*t-.05*np.clip(-t,0,1)**2; Vh=np.c_[Vh[:,0]*.082*w,Vh[:,1]*.100*(1+.13*t-.04*t*t)+.004-.022*np.clip(-t,0,1)**1.5,t*.130+P+HEADC+.008]
wz('Oscar head','head',[(Vh,Fh)],[ball((0,.030,P+HEADC-.150),(.066,.076,.052))],smooth=5)
PIN=lambda c,ax,r,d:cyl(np.asarray(c)-np.asarray(ax)*d,np.asarray(c)+np.asarray(ax)*d,r)
def part(name,bone,adds,cuts,**k): o=sculpt(name,adds,cuts,**k); attach(o,bone); return o
def core(name,bone,c,r): o=obj(name,ball(c,r),DARK,cO); attach(o,bone)
for s,sg in(('R',-1),('L',1)):
    S='.'+s; n=lambda t:f'Oscar {t}{S}'; E=np.array
    # upper arm: shoulder ball, seam, tapered cylinder that cups the elbow
    part(n('shoulder'),'upper_arm'+S,[ball((0,0,0),(.0575,.060,.0575))],[ball((0,.118,0),(.085,.074,.085)),ball((0,-.010,-.0585),.0078,16)])
    L_=LEN['clavicle']   # yoke that keeps the ball seated when the shoulder moves
    part(n('yoke'),'clavicle'+S,[lathe([(.040,.02,.02),(.044,.040,.036),(.08,.052,.049),(.118,.0535,.0525),(.138,.052,.052),(.142,.03,.03)],n=2)],[ball((0,float(np.linalg.norm(SHO-CLAV)),0),.0600)],raw=True)
    for tag,bn,c_ in(('shoulder','upper_arm',(0,-.010,-.0530)),('elbow','forearm',(.0362,0,0)),('elbow in','forearm',(-.0362,0,0)),('knee','shin',(.0476,0,0)),('knee in','shin',(-.0476,0,0))): core(n(tag+' core pin'),bn+S,c_,.0058)
    core(n('shoulder core'),'upper_arm'+S,(0,.02,0),.044)
    part(n('upper arm'),'upper_arm'+S,[lathe([(.047,.030,.030),(.050,.044,.044),(.058,.0505,.0515),(.10,.0515,.053),(.16,.0485,.0495),(.22,.0445,.0455),(.262,.0425,.044),(.272,.039,.040),(.276,.028,.028)],n=2.1)],[ball((0,UARM,0),.0435),lathe([(UARM-.030,.02,.03),(UARM-.028,.08,.06),(UARM+.05,.08,.06)],k=4)] if 0 else [ball((0,UARM,0),.0450)],raw=True)
    part(n('elbow'),'forearm'+S,[ball((0,0,0),.0415)],[PIN((0,0,0),(1,0,0),.0050,.2) if 0 else ball((.043,0,0),.0075,16),ball((-.043,0,0),.0075,16)],vox=.0022,smooth=4)
    part(n('forearm'),'forearm'+S,[lathe([(.024,.028,.028),(.028,.038,.039),(.040,.0435,.0455),(.075,.0460,.0475),(.12,.0430,.0435),(.17,.0365,.0355),(.215,.0315,.0290),(.236,.0300,.0275),(.243,.0265,.024),(.245,.018,.016)],n=2.1)],[])
    core(n('wrist'),'hand'+S,(0,-.001,0),(.0235,.018,.0205))
    # thigh and shin
    part(n('thigh'),'thigh'+S,[lathe([(-.052,.03,.03),(-.046,.054,.054),(-.028,.073,.074),(.01,.0825,.085),(.08,.0840,.087),(.17,.0775,.080),(.27,.0665,.068),(.35,.0580,.060),(.392,.0555,.058),(.404,.051,.053),(.409,.036,.038)],n=2.1),ball((0,0,0),.0845)],[ball((0,THIGH,0),.0595)],raw=True)
    part(n('knee'),'shin'+S,[ball((0,0,0),(.0535,.0555,.0560))],[ball((.0555,0,0),.0085,16),ball((-.0555,0,0),.0085,16)],vox=.0026,smooth=4)
    part(n('shin'),'shin'+S,[lathe([(.034,.035,.035),(.038,.048,.049),(.052,.0545,.0560),(.10,.0555,.0600,0,.006),(.16,.0530,.0580,0,.009),(.23,.0455,.0475,0,.005),(.31,.0365,.0370),(.365,.0345,.0345),(.378,.032,.032),(.382,.022,.022)],n=2.1)],[])
    core(n('ankle'),'foot'+S,(0,-.004,.012),(.028,.030,.030))
    # foot: y forward, z up, sole at -ANKLE_Z
    f=lathe([(-.068,.012,.012,0,-.052),(-.063,.026,.024,0,-.050),(-.045,.035,.033,0,-.045),(-.015,.038,.045,0,-.034),(.02,.039,.046,0,-.034),(.06,.042,.036,0,-.044),(.10,.047,.029,0,-.051),(.14,.047,.024,0,-.056),(.17,.040,.020,0,-.060),(.188,.026,.015,0,-.063),(.194,.010,.007,0,-.064)],n=2.35,k=56)
    V=f[0]; V[:,0]+=-sg*.012*np.clip((V[:,1]-.02)/.15,0,1)**1.5*1; V[:,2]=np.maximum(V[:,2],-ANKLE_Z)
    part(n('foot'),'foot'+S,[f,lathe([(0,.02,.02),(.004,.032,.033),(.05,.031,.032),(.056,.026,.027),(.058,.015,.015)],n=2)[0:2] and (lambda q:(np.c_[q[0][:,0],-q[0][:,2]-.004,q[0][:,1]-.040],q[1]))(lathe([(0,.030,.030),(.02,.034,.036),(.045,.032,.034),(.053,.027,.029),(.055,.015,.015)]))],[])
    # hand: one soft casting, skinned to the finger bones
    adds=[]; m=np.diag([sg,1,1]); mv=lambda vf:(vf[0]@m,vf[1])
    adds.append(mv(lathe([(.004,.014,.012),(.006,.022,.0175),(.014,.0255,.0195,0,-.001),(.035,.033,.0195,.000,-.002),(.060,.0385,.0165,0,-.002),(.078,.0395,.0135,0,-.001),(.090,.035,.011,0,0),(.097,.022,.007,0,.001)],n=2.5,k=48)))
    adds.append(mv(ball((.020,.040,-.010),(.0165,.030,.0145)))); adds.append(mv(ball((-.022,.040,-.009),(.013,.030,.012))))
    def caps(p,q,r0,r1):
        p,q=E(p),E(q); d=unit(q-p); L=np.linalg.norm(q-p); a=unit(np.cross(d,[.2,.3,.9])); R=np.c_[a,d,np.cross(a,d)]
        rows=[(-r0*.98,r0*.2,r0*.2),(-r0*.7,r0*.71,r0*.71),(0,r0,r0),(L,r1,r1),(L+r1*.7,r1*.71,r1*.71),(L+r1*.98,r1*.2,r1*.2)]; vf=lathe(rows,k=20,sub=4); return vf[0]@R.T+p,vf[1]
    for nme,(b,L,r,fan) in FING.items():
        c,tip=finger(nme,(.12,.12,.08)); pts=[x[0] for x in c]+[tip-c[2][1]@D_*r*.8]; pts[0]=pts[0]-c[0][1]@D_*.016
        for i in range(3): adds.append(mv(caps(pts[i],pts[i+1],r*(1.02-.05*i),r*(.99-.07*i))))
    c,tip=thumb((0,0,0,.1,.1)); pts=[x[0] for x in c]+[tip-c[2][1]@D_*.009]
    for i in range(3): adds.append(mv(caps(pts[i],pts[i+1],(.0140,.0115,.0110)[i],(.0118,.0110,.0092)[i])))
    o=sculpt(n('hand'),adds,[],vox=.0013/(1.5 if FAST else 1),smooth=7)
    V=np.array([v.co for v in o.data.vertices]); segs=[]
    names=list(HB[s]); D=[]
    for k in names: p,R,l=HB[s][k]; t=np.clip((V-p)@(R@D_),0,l); D.append(np.linalg.norm(V-p-np.outer(t,R@D_),axis=1))
    D=np.array(D); rr=np.array([THR if k[0]=='t' else FING[k.split('.')[0]][2] for k in names]); rr[names.index('thumb.1')]=.012
    fam=[k.split('.')[0] for k in names]; best=np.argmin(D/rr[:,None],0); W=np.zeros((len(names)+1,len(V)))
    sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    for j,nme in enumerate(dict.fromkeys(fam)):
        ids=[i for i,x in enumerate(fam) if x==nme]; mk=np.isin(best,ids); rem=np.ones(len(V))
        for i in ids:
            p,R,l=HB[s][names[i]]; bw=.023 if names[i]=='thumb.1' else .011 if names[i].endswith('.1') else .007; g=sm(((V-p)@(R@D_)+bw)/(2*bw)); 
            if names[i].endswith('.1') and nme!='thumb': g*=sm((.030-np.abs((V-p)@(R@N_)))/.012)
            if i!=ids[0]: W[i-1]+=np.where(mk,rem*(1-g),0); rem=rem*g
            else: W[-1]+=np.where(mk,1-g,0); rem=g
            if i==ids[-1]: W[i]+=np.where(mk,rem,0)
    o.data.transform(Matrix(B0['hand'+S].tolist())); 
    for i,k in enumerate(names+['hand']):
        vg=o.vertex_groups.new(name=f'{k}{S}'); 
        for v in np.nonzero(W[i]>1e-3)[0]: vg.add([int(v)],float(W[i][v]),'REPLACE')
    o.parent=rig; a=o.modifiers.new('rig','ARMATURE'); a.object=rig; a.use_deform_preserve_volume=True
    c=o.modifiers.new('soften','CORRECTIVE_SMOOTH'); c.iterations=20; c.factor=.5; c.use_only_smooth=True
# ---------------------------------------------------------------- feder (bone space: +Z to the point, X edges, Y flat)
def blade():
    rows=[(-.0,.0115,.0030),(.010,.0125,.0030),(.015,.0255,.0030),(.021,.0285,.0030),(.055,.0270,.0029),(.085,.0215,.0028),(.112,.0150,.0027),(.14,.0135,.0027),(.50,.0122,.0021),(.86,.0110,.0014),(.925,.0125,.0013),(.945,.0130,.0012),(.955,.0105,.0011),(.9585,.0065,.0010),(BLADE,.0015,.0008)]
    vf=[];F=[];k=8
    for z_,w,t in rows: vf+=[(w,-t*.35,z_),(w,t*.35,z_),(w*.72,t,z_),(-w*.72,t,z_),(-w,t*.35,z_),(-w,-t*.35,z_),(-w*.72,-t,z_),(w*.72,-t,z_)]
    for j in range(len(rows)-1): F+=[(j*k+a,j*k+(a+1)%k,(j+1)*k+(a+1)%k,(j+1)*k+a) for a in range(k)]
    F+=[tuple(range(k))[::-1],tuple(range(len(vf)-k,len(vf)))]; return np.array(vf),F
zl=lambda rows,**k:(lambda q:(np.c_[q[0][:,0],q[0][:,2],q[0][:,1]],q[1]))(lathe(rows,**k))
fo=[obj('Feder blade',blade(),STEEL,cF)]; fo[0].data.shade_flat()
xl=(lambda q:(np.c_[q[0][:,1],q[0][:,2],q[0][:,0]-.004],q[1]))(lathe([(-.122,.003,.003),(-.120,.0075,.0072),(-.112,.0088,.0082),(-.100,.0066,.0062),(-.03,.0062,.0062),(0,.0095,.0105),(.03,.0062,.0062),(.100,.0066,.0062),(.112,.0088,.0082),(.120,.0075,.0072),(.122,.003,.003)],k=24)); fo.append(obj('Feder cross',xl,BLACK,cF))
h=HANDLE_R; g=zl([(-GRIP_L,h*.88,h*.84),(-.215,h*.93,h*.89),(-.135,h*1.05,h*1.0),(-.07,h*1.0,h*.97),(-.010,h*.98,h*.96)],k=36,sub=40); V=g[0]; ph=np.arctan2(V[:,1],V[:,0]); V[:,:2]*=(1+.022*np.abs(np.sin((V[:,2]/.0055*math.pi)+ph/2)))[:,None]; fo.append(obj('Feder grip',g,LEATHER,cF))
for zz in(-.137,-.014): fo.append(obj('Feder grip ring',zl([(zz-.003,h*1.0,h*.95),(zz-.0015,h*1.15,h*1.10),(zz+.0015,h*1.15,h*1.10),(zz+.003,h*1.0,h*.95)],k=36),LEATHER,cF))
fo.append(obj('Feder pommel',zl([(-POMMEL,.004,.004),(-POMMEL+.002,.010,.010),(-POMMEL+.008,.0185,.0185),(-POMMEL+.020,.0225,.0225),(-POMMEL+.036,.0185,.0185),(-POMMEL+.050,.0130,.0125),(-POMMEL+.060,.0140,.0130),(-POMMEL+.063,.0120,.0110)],k=40),BLACK,cF))
for o in fo: attach(o,'feder'); o.modifiers.new('e','EDGE_SPLIT') if 0 else None
# ---------------------------------------------------------------- poses
D=POSES; TL={}
def setpose(target):
    """target: bone -> 4x4 armature-space matrix, ordered parents first. Converted to local channels."""
    world={'root':np.eye(4)}
    for b in ar.bones:                    # parents always precede children
        n=b.name; p=b.parent.name if b.parent else None; rel=np.linalg.inv(REST_B[p])@REST_B[n] if p else REST_B[n]; base=(world[p] if p else np.eye(4))@rel
        m=target.get(n,base); world[n]=m; loc=np.linalg.inv(base)@m; q=Matrix(loc.tolist())
        pb[n].location=q.to_translation() if n in CTRL or n=='hips' else (0,0,0); pb[n].rotation_quaternion=q.to_quaternion(); pb[n].scale=(1,1,1)
    return world
def target(r,hands=True):
    B=frames(r); T=dict(B)
    for s,sg,i in(('R',-1,0),('L',1,1)):
        T['ctrl_hand.'+s]=B['hand.'+s]; T['ctrl_foot.'+s]=B['foot.'+s]
        T['pole_elbow.'+s]=M(np.eye(3),np.array(r['el'+s])+np.array(r['en'+s])*POLE); T['pole_knee.'+s]=M(np.eye(3),np.array(r['kn'+s])+np.array(r['kp'+s])*POLE)
        if hands:
            w=wrap(r['tau'][i],BLADE_R if s=='L' and r.get('Lz') else HR[s]); print('   grip',s,'thumb err %.3f'%w['err'])
            for n,(p,R) in hand_pose(sg,w).items(): T[f'{n}.{s}']=B['hand.'+s]@M(R,p)
    return T
def keyall(f):
    for b in pb:
        for c in('location','rotation_quaternion'): b.keyframe_insert(c,frame=f)
def action(name): rig.animation_data_create(); a=bpy.data.actions.new(name); a.use_fake_user=True; rig.animation_data.action=a; return a
Ts={'Rest':target(REST,False)}
for n in G: print(n); Ts[n]=target(D[n])
for n,T in Ts.items():
    a=action(n); setpose(T); keyall(1)
    try: a.asset_mark()
    except Exception as e: print(e)
master=action('Meyer guards')
for i,(n,T) in enumerate(Ts.items()):
    setpose(T); keyall(i+1); sc.timeline_markers.new(n,frame=i+1); TL[n]=i+1
def fcurves(a):
    try: return list(a.fcurves)
    except AttributeError: return [f for l in a.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]
for f in fcurves(master):
    for k in f.keyframe_points: k.interpolation='CONSTANT'
sc.frame_start=1; sc.frame_end=len(Ts); sc.render.fps=1
# verify the IK rig reproduces the solver
for n,T in Ts.items():
    sc.frame_set(TL[n]); bpy.context.view_layer.update(); e={}
    for b,m in T.items():
        p=np.array(pb[b].matrix); e[b]=(np.linalg.norm(p[:3,3]-m[:3,3])*1000, math.degrees(math.acos(np.clip((np.trace(p[:3,:3].T@m[:3,:3])-1)/2,-1,1))))
    w=max(e,key=lambda k:e[k][0]); a=max(e,key=lambda k:e[k][1]); print(f'CHECK {n:9s} worst position {e[w][0]:.2f} mm ({w}), worst angle {e[a][1]:.2f} deg ({a})')
# mesh intersections in every guard: feder against the body, and body parts that are not neighbours
from mathutils.bvhtree import BVHTree
from itertools import combinations
def hit(n):
    sc.frame_set(TL[n]); dg=bpy.context.evaluated_depsgraph_get(); T={}
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('Oscar','Feder')) and 'core' not in o.name]:
        e=o.evaluated_get(dg); me=e.to_mesh(); mw=o.matrix_world; T[o.name]=(BVHTree.FromPolygons([mw@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]),[mw@v.co for v in me.vertices]); e.to_mesh_clear()
    bo=lambda x:bpy.data.objects[x].parent_bone or 'hand.'+x[-1]; out=[]
    def near(a,b):
        a,b=bo(a),bo(b); chain=lambda x:[x]+[p.name for p in ar.bones[x].parent_recursive]; return a in chain(b)[:3] or b in chain(a)[:3] or {a[:5],b[:5]}=={'thigh'} or {'ribs','chest','clavi'}&{a[:5],b[:5]} and 'upper' in (a+b) and 'ribs' not in (a,b)
    for a,b in combinations(T,2):
        fa,fb=a.startswith('Feder'),b.startswith('Feder')
        if fa and fb or not(fa or fb) and near(a,b): continue
        if a=='Feder grip' and 'hand' in b or b=='Feder grip' and 'hand' in a: continue   # measured exactly by GRIP below
        if len(T[a][0].overlap(T[b][0]))==0: continue
        def depth(p,q):   # deepest vertex of p inside q
            d=0
            for v in T[p][1]:
                c,nn,_,dist=T[q][0].find_nearest(v)
                if (v-c).dot(nn)<0: d=max(d,dist)
            return d
        d=max(depth(a,b),depth(b,a))*1000
        if d>1: out.append(f'{a} x {b} {d:.0f}mm')
    h=[]
    for s in'RL':            # which part of the hand is inside the handle, and by how much
        o=bpy.data.objects['Oscar hand.'+s]; me=o.evaluated_get(dg).to_mesh(); V=np.array([o.matrix_world@v.co for v in me.vertices]); F_=np.linalg.inv(Ts[n]['feder']); q=V@F_[:3,:3].T+F_[:3,3]
        rr_=np.hypot(q[:,0],q[:,1]); ins=(rr_<HANDLE_R-.0015)&(q[:,2]<-.01)&(q[:,2]>-GRIP_L); cr=(np.abs(q[:,2]+.004)<.006)&(np.abs(q[:,0])<.12)&(np.abs(q[:,1])<.006)
        gn=[max(v.groups,key=lambda g:g.weight).group if v.groups else -1 for v in o.data.vertices]; from_=lambda m:{o.vertex_groups[g].name:round(1000*float((HANDLE_R-rr_[(np.array(gn)==g)&m]).max())) for g in set(np.array(gn)[m])}
        if n in D:
            rep=[]; lz=D[n].get('Lz') if s=='L' else None
            for fn in('thumb','index','middle','ring','little'):
                gi=[o.vertex_groups[f'{fn}.{j}.{s}'].index for j in(2,3)]; res=[]
                for g in gi:
                    if lz:   # half-sword: signed distance to the blade itself (about 25 x 5 mm here)
                        k_=(np.array(gn)==g)&(np.abs(q[:,2]-lz)<.09); u_=np.abs(q[k_,0])-.0125; v_=np.abs(q[k_,1])-.0022
                        res.append(round(1000*float((np.hypot(np.maximum(u_,0),np.maximum(v_,0))+np.minimum(np.maximum(u_,v_),0)).min()),1) if k_.any() else None); continue
                    k_=(np.array(gn)==g)&(q[:,2]<-.008)&(q[:,2]>-GRIP_L); res.append(round(1000*float((np.hypot(q[k_,0],q[k_,1])-HR[s]).min()),1) if k_.any() else None)
                rep.append(f'{fn} {res[0]}/{res[1]}')
            print('CONTACT',n,s,'gap mm mid/tip:',', '.join(rep))
        h.append((s,'tau',round(math.degrees(D[n]['tau'][0 if s=='R' else 1])) if n in D else 0,'handle',from_(ins),'cross',sorted({o.vertex_groups[g].name for g in set(np.array(gn)[cr])}) ))
    print('GRIP',n,h); return out
if not 'nohit' in args:
    for n in Ts: print('HITS',n,hit(n) or 'none')
# ---------------------------------------------------------------- second Oscar for the two-figure plays
PAIRS=[n[:-2] for n in G if n.endswith('_A') and n[:-2]+'_B' in G and (not ONLY or n in ONLY)] if 'pairs' in args else []
PJ={}
for s_ in SETS:
    f_=H+f'/sets/{s_}/pairs.json'
    if s_ and os.path.exists(f_): PJ.update(json.load(open(f_)))
if PAIRS:
    MB=mat('Oscar B',(.30,.17,.085),.42); cB=coll('Oscar B'); mp={}
    for o in list(cO.objects)+list(cF.objects): o2=o.copy(); o2.name=o.name+' B'; cB.objects.link(o2); mp[o]=o2
    rig2=mp[rig]; rig2.data=ar.copy(); rig2.animation_data_clear()
    for o,o2 in mp.items():
        if o.parent==rig: o2.parent=rig2; o2.parent_type=o.parent_type; o2.parent_bone=o.parent_bone; o2.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        for mod in o2.modifiers:
            if mod.type=='ARMATURE': mod.object=rig2
        if o.type=='MESH' and o.name.startswith('Oscar') and 'core' not in o.name and 'wrist' not in o.name and 'ankle' not in o.name: o2.material_slots[0].link='OBJECT'; o2.material_slots[0].material=MB
    for b_ in rig2.pose.bones:
        for c in b_.constraints:
            c.target=rig2
            if c.type=='IK': c.pole_target=rig2
    rig.animation_data.action=bpy.data.actions.new('Plays, first man'); PL={p:PJ[p] for p in PAIRS}; pb1=pb
    for m_ in list(sc.timeline_markers): sc.timeline_markers.remove(m_)
    for i,p in enumerate(PAIRS): pb=pb1; setpose(Ts[p+'_A']); keyall(i+1); sc.timeline_markers.new(p,frame=i+1)
    rig2.animation_data_create(); rig2.animation_data.action=bpy.data.actions.new('Plays, second man'); pb=rig2.pose.bones; rig2.rotation_mode='XYZ'
    for i,p in enumerate(PAIRS):
        setpose(Ts[p+'_B']); keyall(i+1); v=PL[p]; rig2.location=(v[0],v[1],0); rig2.rotation_euler=(0,0,v[2]); rig2.keyframe_insert('location',frame=i+1); rig2.keyframe_insert('rotation_euler',frame=i+1)
    pb=pb1; sc.frame_end=len(PAIRS)
    for r_ in(rig,rig2):
        for f in fcurves(r_.animation_data.action):
            for k in f.keyframe_points: k.interpolation='CONSTANT'
    for i,p in enumerate(PAIRS):      # overlaps between the two men
        sc.frame_set(i+1); dg=bpy.context.evaluated_depsgraph_get(); tr={}
        for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('Oscar','Feder')) and 'core' not in o.name]:
            e=o.evaluated_get(dg); me=e.to_mesh(); mw=o.matrix_world; V_=[mw@v.co for v in me.vertices]; tr[o]=(BVHTree.FromPolygons(V_,[tuple(q.vertices) for q in me.polygons]),V_); e.to_mesh_clear()
        out=[]
        for o in mp:
            if o not in tr: continue
            for o2 in mp.values():
                if o2 not in tr or not tr[o][0].overlap(tr[o2][0]): continue
                dep=0
                for x_,y_ in((o,o2),(o2,o)):
                    for v in tr[x_][1]:
                        c,nn,_,dd=tr[y_][0].find_nearest(v)
                        if (v-c).dot(nn)<0: dep=max(dep,dd)
                out.append(f'{o.name} x {o2.name} {dep*1000:.0f}mm')
        print('PAIRHITS',p,out or 'none')
# ---------------------------------------------------------------- studio
def mk(name,loc,power,size,col,at=(0,0,.9)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.size=size; l.color=col; o=bpy.data.objects.new(name,l); cS.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
mk('Key',(-3.2,-3.6,4.2),330,1.8,(1,.93,.82)); mk('Fill',(4,-3,2.2),85,3,(.9,.95,1)); mk('Rim',(1.8,3.2,3.6),190,1.5,(1,.95,.88))
turn=bpy.data.objects.new('Studio turntable',None); cS.objects.link(turn)
sc.world=bpy.data.worlds.new('World'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.48,.38,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.32
prof=[(-9,0),(3.0,0)]+[(3.0+1.5*math.sin(t),1.5-1.5*math.cos(t)) for t in np.linspace(0,math.pi/2,14)[1:]]+[(4.5,9)]
V=[(x,y,z_) for y,z_ in prof for x in(-14,14)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
obj('Backdrop',(np.array(V),F),mat('Backdrop',(.36,.30,.215),.85),cS)
for o in list(cS.objects):
    if o is not turn: o.parent=turn
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); cS.objects.link(cam); sc.camera=cam
def look(loc,at): cam.location=loc; cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=24 if FAST else 64; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; sc.cycles.device='GPU'
except Exception as e: print('cpu',e)
os.makedirs(OUT+'/renders',exist_ok=True)
def shot(name,w,h): sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.filepath=f'{OUT}/renders/{name}.png'; bpy.ops.render.render(write_still=True)
def bounds(n):
    T=Ts[n]; P_=np.array([T[b][:3,3] for b in T]+[(T['feder']@np.array([0,0,z_,1]))[:3] for z_ in(BLADE,-POMMEL)]+[(T['head']@np.array([0,.24,0,1]))[:3]]+[(T['foot.'+s]@np.array([0,.19,-.08,1]))[:3] for s in'RL']); return P_.min(0),P_.max(0)
if PAIRS and not NORENDER:
    for i,p in enumerate(PAIRS):
        sc.frame_set(i+1); turn.rotation_euler[2]=0; lo,hi=bounds(p+'_A'); l2,h2=bounds(p+'_B'); v=PL[p]; R2=rot(Z,v[2]); cs=np.array([R2@np.array([x_,y_,z_])+[v[0],v[1],0] for x_ in(l2[0],h2[0]) for y_ in(l2[1],h2[1]) for z_ in(l2[2],h2[2])]); lo=np.minimum(lo,cs.min(0)); hi=np.maximum(hi,cs.max(0)); c=(lo+hi)/2
        e=math.radians(10); cam.data.type='ORTHO'; w,h=(hi[0]-lo[0]),(hi[2]-lo[2])*math.cos(e)+(hi[1]-lo[1])*math.sin(e); asp=1.5; cam.data.ortho_scale=max(w+.16,(h+.16)*asp)
        look(tuple(c+np.array([0,-8*math.cos(e),8*math.sin(e)])),tuple(c)); shot(p,900 if FAST else 1650,600 if FAST else 1100)
        cam.data.type='PERSP'; cam.data.lens=62
        for k,az in(('a',38),('b',-38),('back',165)):
            a=math.radians(az); turn.rotation_euler[2]=a; d=5.6; look(tuple(c+d*np.array([math.sin(a),-math.cos(a),.22])),tuple(c)); shot(f'{p}_{k}',600 if FAST else 1200,480 if FAST else 960)
    turn.rotation_euler[2]=0; sc.frame_set(1); NORENDER=True; args=[a for a in args if a!='hands']
if not NORENDER:
    for n in(ONLY or list(Ts)):
        turn.rotation_euler[2]=0; sc.frame_set(TL[n]); lo,hi=bounds(n); c=(lo+hi)/2
        # same direction as the plates: square on, 10 degrees down
        e=math.radians(10); cam.data.type='ORTHO'; w,h=(hi[0]-lo[0]),(hi[2]-lo[2])*math.cos(e)+(hi[1]-lo[1])*math.sin(e); cam.data.ortho_scale=max(w+.22,(h+.22)*1.25)
        look(tuple(c+np.array([0,-8*math.cos(e),8*math.sin(e)])),tuple(c)); shot(n,750 if FAST else 1500,600 if FAST else 1200)
        if not 'front' in args:
            cam.data.type='PERSP'; cam.data.lens=70
            for k,az in(('a',38),('b',-38),('back',165)):
                a=math.radians(az); turn.rotation_euler[2]=a; d=4.9; look(tuple(c+d*np.array([math.sin(a),-math.cos(a),.22])),tuple(c)); shot(f'{n}_{k}',600 if FAST else 1200,600 if FAST else 1200)
turn.rotation_euler[2]=0
if 'hands' in args:
    cam.data.type='PERSP'; cam.data.lens=85
    for n in(ONLY or list(G)):
        sc.frame_set(TL[n])
        c=(Ts[n]['feder']@np.array([0,0,-.13,1]))[:3]; e=math.radians(10); cam.data.type='ORTHO'; cam.data.ortho_scale=.62; turn.rotation_euler[2]=0   # plate direction
        look(tuple(c+np.array([0,-5*math.cos(e),5*math.sin(e)])),tuple(c)); [setattr(o,'hide_render',False) for o in cO.objects]; shot(f'{n}_hands',700,700); cam.data.type='PERSP'; [setattr(o,'hide_render',o.parent==rig and not any(k in o.name for k in('hand','forearm','wrist','Feder')) and o.name.startswith('Oscar')) for o in cO.objects]
        for s,sg in(('R',-1),('L',1)) if 'grips' in args else ():
            T=Ts[n]['hand.'+s]; c=(T@np.array([*grip_c(0),1]))[:3]; x,y,z_=T[:3,0]*sg,T[:3,1],T[:3,2]
            for k,d in(('f',-z_*.9+y*.55+x*.35),('t',-y*.75+x*.75-z_*.45)): look(tuple(c+.62*unit(d)),tuple(c)); turn.rotation_euler[2]=math.atan2(d[0],-d[1]); shot(f'{n}_{s}{k}',500,500)
turn.rotation_euler[2]=0; [setattr(o,'hide_render',False) for o in cO.objects]
sc.frame_set(2); cam.data.type='PERSP'; cam.data.lens=60; look((1.3,-5.6,1.5),(0,0,.85)); sc.render.resolution_x,sc.render.resolution_y=1500,1200; sc.render.filepath='//renders/render.png'
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT+'/'+(f'Oscar_{SET}{"_pairs" if PAIRS else ""}.blend' if SET else 'Oscar_all.blend'))
print('faces',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
