"""blender -b -P make.py -- NAME OUT.glb : one person of people.json on Oscar's joints, with every piece of clothing. MPFB (MakeHuman) must be installed in this Blender; MH_DATA is the folder with the unpacked asset packs."""
import bpy,json,os,re,sys,importlib
import numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import sewn
HERE=os.path.dirname(os.path.abspath(__file__)); name,out=sys.argv[sys.argv.index('--')+1:]
DATA=os.environ.get('MH_DATA',os.path.expanduser('~/Library/Caches/oscar-motion/makehuman/data'))
CONF=json.load(open(HERE+'/people.json')); WHO=CONF['people'][name]; WEAR=CONF['clothes']; SEW=CONF['sewn']
J={k:np.array(v) for k,v in json.load(open(HERE+'/joints.json')).items()}
bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=False)
MP='bl_ext.blender_org.mpfb'
if MP not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module=MP)
HS=importlib.import_module(MP+'.services.humanservice').HumanService; TS=importlib.import_module(MP+'.services.targetservice').TargetService
TARGETS=os.path.dirname(importlib.import_module(MP).__file__)+'/data/targets/'

macro=TS.get_default_macro_info_dict(); macro.update(WHO['macro'])
human=HS.create_human(macro_detail_dict=macro)
for t,w in WHO['face'].items():
    path=[TARGETS+t+e for e in('.target.gz','.target') if os.path.exists(TARGETS+t+e)]
    if not path: raise SystemExit('no target '+t)
    TS.load_target(human,path[0],weight=w)
rig=HS.add_builtin_rig(human,'default')
def find(folder):
    d=DATA+'/'+folder; return d+'/'+next(f for f in sorted(os.listdir(d)) if f.endswith('.mhclo'))
things=[('eyes','Eyes',find('eyes/low-poly')),('hair','Hair',find(WHO['hair'])),('brows','Eyebrows',find(WHO['brows']))]
things+=[(re.sub('.*[_/]','',c),'Clothes',find(c)) for c in WEAR]
def free(file):
    t=open(file,errors='ignore').read()
    if 'CC0' not in t or 'AGPL' in t: raise SystemExit('NOT CC0 '+file)
for _,_,path in things: free(path)
for f in os.listdir(DATA+'/skins/'+WHO['skin']):
    if f.endswith('.mhmat'): free(DATA+'/skins/'+WHO['skin']+'/'+f)
objs={'body':human}
for tag,kind,path in things: objs[tag]=HS.add_mhclo_asset(path,human,asset_type=kind,subdiv_levels=0,material_type='NONE')

B={b.name:(np.array(rig.matrix_world@b.head_local),np.array(rig.matrix_world@b.tail_local)) for b in rig.data.bones}
def group(n):
    s=n[-2:] if n[-2:] in('.L','.R') else ''; b=n[:-2] if s else n
    if b.startswith(('spine','pelvis','breast')) or b=='root': return 'torso'
    if b.startswith('neck'): return 'neck'
    if b in('clavicle','shoulder01'): return 'clavicle'+s
    if b.startswith('upperarm'): return 'upper_arm'+s
    if b.startswith('lowerarm'): return 'forearm'+s
    if b.startswith(('wrist','finger','metacarpal')): return 'hand'+s
    if b.startswith('upperleg'): return 'thigh'+s
    if b.startswith('lowerleg'): return 'shin'+s
    if b=='foot': return 'foot'+s
    if b.startswith('toe') : return 'toes'+s
    return 'head'
GROUPS={b:group(b) for b in B}
def read(o):
    dg=bpy.context.evaluated_depsgraph_get(); hid=[(m,m.show_viewport) for m in o.modifiers]
    for m in o.modifiers: m.show_viewport=False
    dg.update(); e=o.evaluated_get(dg); me=e.to_mesh(); V=np.array([o.matrix_world@v.co for v in me.vertices]); e.to_mesh_clear()
    for m,v in hid: m.show_viewport=v
    names=[g.name for g in o.vertex_groups]; W=[{} for _ in V]; other=[set() for _ in V]
    for v in o.data.vertices:
        for g in v.groups:
            n=names[g.group]
            if g.weight<=0: continue
            if n in GROUPS: W[v.index][GROUPS[n]]=W[v.index].get(GROUPS[n],0)+g.weight
            else: other[v.index].add(n)
    return V,W,other
raw={k:read(o) for k,o in objs.items()}
skin=np.array(['body' in g for g in raw['body'][2]]); VB=raw['body'][0][skin]
top,low=VB[:,2].max(),VB[:,2].min(); S=1.792/(top-low)

mid=lambda a:np.array([0,a[1],a[2]])
hip=mid(B['upperleg01.L'][0]); neck=mid(B['neck01'][0]); head=mid(B['head'][0]); print('MARKS',(np.array([hip,neck,head])*S).round(3).tolist())
marks=[(hip,mid(J['thigh.L'])),(neck,np.array([0,0,1.54])),(head,np.array([0,-.004,1.79-(top-head[2])*S]))]
def torso(P):
    P=np.atleast_2d(P); z=np.array([m[0][2] for m in marks]); y=np.array([m[0][1] for m in marks]); Z=np.array([m[1][2] for m in marks]); Y=np.array([m[1][1] for m in marks])
    o=np.empty_like(P); o[:,0]=P[:,0]*S; h=np.interp(P[:,2],z,Z); h=np.where(P[:,2]<z[0],Z[0]+(P[:,2]-z[0])*S,h); h=np.where(P[:,2]>z[-1],Z[-1]+(P[:,2]-z[-1])*S,h); o[:,2]=h
    o[:,1]=(P[:,1]-np.interp(P[:,2],z,y))*S+np.interp(P[:,2],z,Y); return o
def frame(a,b,side):
    y=b-a; L=np.linalg.norm(y); y=y/L; x=side-y*(side@y); x/=np.linalg.norm(x); return np.c_[x,y,np.cross(x,y)],L
def limb(a,b,side,A,B_,Side,wide=1.0):
    F,l=frame(a,b,side); G,L=frame(A,B_,Side); D=G@np.diag([S*wide,L/l,S*wide])@F.T; return lambda P:(np.atleast_2d(P)-a)@D.T+A
MOVE={'torso':torso,'neck':torso,'head':torso}
FRONT=np.array([0,-1.,0]); FOOT={}
for s in('.L','.R'):
    sh,el,wr=B['upperarm01'+s][0],B['lowerarm01'+s][0],B['wrist'+s][0]; SH,EL,WR=J['upper_arm'+s],J['forearm'+s],J['hand'+s]
    n=np.cross(el-sh,wr-el); N=np.cross(EL-SH,WR-EL); print('ELBOW',s,'bend %.1f'%np.degrees(np.arcsin(np.linalg.norm(n)/np.linalg.norm(el-sh)/np.linalg.norm(wr-el))),'length',(np.linalg.norm(EL-SH)/np.linalg.norm(el-sh)/S).round(3),(np.linalg.norm(WR-EL)/np.linalg.norm(wr-el)/S).round(3))
    MOVE['upper_arm'+s]=limb(sh,el,n,SH,EL,N); MOVE['forearm'+s]=limb(el,wr,n,EL,WR,N); MOVE['hand'+s]=MOVE['forearm'+s]
    c=B['clavicle'+s][0]; c0=torso(c)[0]; s0=torso(sh)[0]; F,l=frame(c0,s0,FRONT); G,L=frame(c0,SH,FRONT); D=G@np.diag([1,L/l,1])@F.T
    print('SHOULDER',s,'moved mm',(1000*(SH-s0)).round())
    MOVE['clavicle'+s]=(lambda c0,D:lambda P:(torso(P)-c0)@D.T+c0)(c0,D)
    hp,kn,an=B['upperleg01'+s][0],B['lowerleg01'+s][0],B['foot'+s][0]; HP,KN,AN=J['thigh'+s],J['shin'+s],J['foot'+s]
    print('LEG',s,'length',(np.linalg.norm(KN-HP)/np.linalg.norm(kn-hp)/S).round(3),(np.linalg.norm(AN-KN)/np.linalg.norm(an-kn)/S).round(3),'hip moved %.0f mm'%(1000*np.linalg.norm(HP-torso(hp)[0])))
    MOVE['thigh'+s]=limb(hp,kn,FRONT,HP,KN,FRONT); MOVE['shin'+s]=limb(kn,an,FRONT,KN,AN,FRONT)
    toe=B['toe2-1'+s][0]; flat=lambda v:np.array([v[0],v[1],0.]); up=np.array([0,0,1.]); TOE=J['toes'+s]
    f,F_=flat(toe-an),flat(TOE-AN); f/=np.linalg.norm(f); F_/=np.linalg.norm(F_); A=np.c_[np.cross(f,up),f,up]; G=np.c_[np.cross(F_,up),F_,up]; l=(toe-an)@f; L=(TOE-AN)@F_
    def foot(tag,s=s,an=an,AN=AN,G=G,A=A,ratio=(S+L/l)/2):
        V,W,_=raw[tag]; on=[i for i,w in enumerate(W) if w.get('foot'+s,0)+w.get('toes'+s,0)>.5 and (tag!='body' or skin[i])]
        D=G@np.diag([S,ratio,(AN[2]-.001)/(an[2]-V[on,2].min())])@A.T if on else np.eye(3)*S; return lambda P:(np.atleast_2d(P)-an)@D.T+AN
    FOOT[s]=foot
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fit(V,W,only=None,skirt=False,tag='body'):
    for s in FOOT: MOVE['foot'+s]=MOVE['toes'+s]=FOOT[s](tag)
    keys=sorted(MOVE); w=np.array([[d.get(k,0) for k in keys] for d in W])
    if only: w[:]=0; w[:,keys.index(only)]=1
    w[w.sum(1)<1e-6,keys.index('torso')]=1; w/=w.sum(1)[:,None]; P=np.zeros_like(V)
    for i,k in enumerate(keys):
        on=w[:,i]>0
        if on.any(): P[on]+=w[on,i:i+1]*MOVE[k](V[on])
    H={k:w[:,i].copy() for i,k in enumerate(keys)}; t=H.pop('torso'); z=P[:,2]; a,b,c=sm(.975,1.045,z),sm(1.06,1.14,z),sm(1.15,1.23,z)
    H['hips']=t*(1-a); H['waist']=t*a*(1-b); H['ribs']=t*a*b*(1-c); H['chest']=t*a*b*c
    if skirt:
        k=sm(.99,.93,z)*(1-sum(H[q] for q in H if q.startswith(('hand','forearm','upper_arm','clavicle')))); q=sm(.95,.76,z)*.85; l=sm(-.12,.12,P[:,0])
        for n in H: H[n]=H[n]*(1-k)
        H['hips']+=k*(1-q); H['thigh.L']+=k*q*l; H['thigh.R']+=k*q*(1-l)
    for s in('.L','.R'):
        A,C=J['forearm'+s],J['hand'+s]; d=C-A; u=(P-A)@d/(d@d); arm=H['forearm'+s]+H.pop('hand'+s); k=sm(.35,1.,u)*.92; H['forearm'+s]=arm*(1-k); H['wrist'+s]=arm*k
    n=list(H); M=np.array([H[k] for k in n]).T; order=np.argsort(-M,1)[:,:4]; keep=np.zeros_like(M); np.put_along_axis(keep,order,np.take_along_axis(M,order,1),1); return P,n,keep/keep.sum(1)[:,None]

for o in list(bpy.context.scene.collection.all_objects):
    if o not in objs.values() and o is not rig: bpy.data.objects.remove(o)
arm=bpy.data.armatures.new('Oscar'); ao=bpy.data.objects.new('Rig',arm); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
for k,p in J.items(): b=arm.edit_bones.new(k); b.head=p; b.tail=p+[0,0,.05]
bpy.ops.object.mode_set(mode='OBJECT')
def picture(folder,kind='diffuseTexture',mat=None):
    d=DATA+'/'+folder; mats=[mat] if mat else sorted(f for f in os.listdir(d) if f.endswith('.mhmat'))
    m=re.search(r'^'+kind+r'\s+(.+)$',open(d+'/'+mats[0]).read(),re.M); return d+'/'+m[1].strip() if m else None
def paint(tag,file,normal,size):
    m=bpy.data.materials.new(tag); m.use_nodes=True; t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value=.5 if tag=='body' else .15 if tag=='eyes' else .8; p.inputs['Metallic'].default_value=0
    def load(f,plain):
        im=bpy.data.images.load(f); 
        if plain: im.colorspace_settings.name='Non-Color'
        if max(im.size)>size: im.scale(int(im.size[0]*size/max(im.size)),int(im.size[1]*size/max(im.size)))
        n=t.nodes.new('ShaderNodeTexImage'); n.image=im; return n
    n=load(file,False); t.links.new(n.outputs['Color'],p.inputs['Base Color'])
    if tag in('hair','brows'): t.links.new(n.outputs['Alpha'],p.inputs['Alpha'])
    if normal and os.path.exists(normal): q=load(normal,True); b=t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs['Color'],b.inputs['Color']); t.links.new(b.outputs['Normal'],p.inputs['Normal'])
    return m
folder={'body':'skins/'+WHO['skin'],'hair':WHO['hair'],'brows':WHO['brows']}; folder.update({re.sub('.*[_/]','',c):c for c in WEAR})
done=[]; PAINT={}
V,W,_=raw['body']; P,names,w=fit(V,W); MASK=sewn.mask(P[skin&(w[:,names.index('head')]>.95)])
for part,tag,o in [(t,t,o) for t,o in objs.items()]+[('body cut','body',human),('hair tucked','hair',objs['hair'])]:
    V,W,other=raw[tag]; P,names,w=fit(V,W,'head' if tag in('hair','brows','eyes') else None,tag=='tunic',tag)
    if part=='hair tucked': P=MASK[1](P)
    gone=np.zeros(len(V),bool)
    if tag=='body': gone=~skin|np.array([any(g.startswith('Delete.') for g in s) for s in other])|np.array([d.get('hand.L',0)+d.get('hand.R',0)>.5*max(sum(d.values()),1e-9) for d in W])
    if tag=='body':      # only what the clothes leave bare: a wide neckline and the wrists, or for a collar less
        share=lambda *k:sum(w[:,names.index(n)] for n in k if n in names); wrist=np.zeros(len(V),bool)
        for q in('.L','.R'): a,b=J['forearm'+q],J['hand'+q]; wrist|=(share('forearm'+q,'wrist'+q)>.6)&((P-a)@(b-a)/((b-a)@(b-a))>.80)
        gone|=~(P[:,2]>1.30)&~wrist if part=='body' else ~((share('head','neck')>.15)&(P[:,2]>1.495)&((np.hypot(P[:,0],P[:,1])<.076)|(P[:,2]>1.53)&(abs(P[:,0])<.074)|(P[:,2]>1.575))|wrist)
    if tag=='tunic':      # hemmed at the belt, for its skirt would cut through bent thighs
        low=P[:,2]<.945; over=np.zeros(len(V),bool); [over.__setitem__(list(p.vertices),True) for p in o.data.polygons if not all(low[i] for i in p.vertices)]; gone|=~over; P[low&over,2]=.945
    src=o.data; ids=np.full(len(V),-1); faces=[p for p in src.polygons if not any(gone[i] for i in p.vertices)] if tag!='body' else [p for p in src.polygons if not (any if part=='body cut' else all)(gone[i] for i in p.vertices) and all(skin[i] for i in p.vertices)]
    used=sorted({i for p in faces for i in p.vertices}); ids[used]=np.arange(len(used))
    me=bpy.data.meshes.new(part); me.from_pydata(P[used].tolist(),[],[[int(ids[i]) for i in p.vertices] for p in faces]); uv=me.uv_layers.new(name='UVMap'); su=src.uv_layers.active or src.uv_layers[0]
    uv.data.foreach_set('uv',np.array([su.data[l].uv[:] for p in faces for l in p.loop_indices],float).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(faces)); me.update()
    n=bpy.data.objects.new(part,me); bpy.context.scene.collection.objects.link(n)
    for i,k in enumerate(names):
        idx=[int(ids[j]) for j in used if w[j,i]>.001]
        if idx:
            g=n.vertex_groups.new(name=k)
            for j in used:
                if w[j,i]>.001: g.add([int(ids[j])],float(w[j,i]),'REPLACE')
    mod=n.modifiers.new('rig','ARMATURE'); mod.object=ao; n.parent=ao
    f=DATA+'/eyes/materials/%s_eye.png'%WHO['eyes'] if tag=='eyes' else picture(folder[tag]); nm=None if tag=='eyes' else picture(folder[tag],'normalmapTexture')
    me.materials.append(PAINT[tag] if tag in PAINT else PAINT.setdefault(tag,paint(tag,f,nm,256 if tag in('eyes','brows') else 1024))); done.append(n)
    print('PART',part,'tris',sum(len(p.vertices)-2 for p in faces),'low %.3f high %.3f'%(P[used][:,2].min(),P[used][:,2].max()),os.path.basename(f))
if SEW:
    V,W,other=raw['body']; P,names,w=fit(V,W); arms=np.array([d.get('hand.L',0)+d.get('hand.R',0)>.5*max(sum(d.values()),1e-9) for d in W]); ids=np.flatnonzero(skin&~arms); m=np.full(len(V),-1); m[ids]=np.arange(len(ids))
    Q=P[ids]; QW=[{names[k]:float(w[i,k]) for k in np.flatnonzero(w[i]>.001)} for i in ids]; su=human.data.uv_layers.active or human.data.uv_layers[0]; poly=[p for p in human.data.polygons if all(m[i]>=0 for i in p.vertices)]; QF=[[int(m[i]) for i in p.vertices] for p in poly]; QU=[[tuple(su.data[l].uv) for l in p.loop_indices] for p in poly]
    import dress; done+=dress.sew(SEW,Q,QF,QU,QW,J,ao,MASK)
for o in done:      # how much each point belongs to an arm: the app presses cloth in with the arms, but not their own sleeves
    own={g.index for g in o.vertex_groups if g.name.startswith(('upper_arm','forearm','wrist','hand','clavicle'))}; arm=np.array([min(1,2*sum(g.weight for g in v.groups if g.group in own)) for v in o.data.vertices]); uv=o.data.uv_layers.new(name='arm',do_init=False); uv.data.foreach_set('uv',np.array([(arm[l.vertex_index],1.) for l in o.data.loops],float).ravel())
for o in bpy.context.scene.objects: o.select_set(o in done or o is ao)
bpy.ops.export_scene.gltf(filepath=out,use_selection=True,export_animations=False,export_image_format='WEBP',export_image_quality=85,export_yup=True,export_all_influences=False)
print('MADE',name,os.path.getsize(out)//1024,'KB scale',round(S,3))
