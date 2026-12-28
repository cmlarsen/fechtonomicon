"""blender -b --factory-startup -P anim.py -- NAME ... [look] [film] [blend] [glb] [frames:a,b,c]
Oscar's own rig (build.py up to its poses) with every frame of work/NAME/motion.json keyed on it.
look: stills of chosen frames from four sides; film: MP4; blend: Oscar_NAME.blend; glb: light model with the baked motion."""
import bmesh,bpy,json,math,os,sys,time
import numpy as np
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__)); MEY=os.path.dirname(HERE); sys.path[:0]=[MEY,HERE]; sys.dont_write_bytecode=True
from left import left
import weapon as wp
ARG=sys.argv[sys.argv.index('--')+1:]; OPT={'arms','look','close','film','blend','glb','fit'}&set(ARG); NAMES=[a for a in ARG if a not in OPT and ':' not in a]; FR=next(([int(x) for x in a[7:].split(',')] for a in ARG if a.startswith('frames:')),None)
WORKD=os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work'))
OUTD=next((a[4:] for a in ARG if a.startswith('out:')),WORKD)
src=open(MEY+'/build.py').read(); cut=src.index("Ts={'Rest':target(REST,False)}"); t0=time.time()
sys.argv=['blender','--','set:meyer2','just:Schluessel',*([] if 'blend' in OPT else ['fast'])]; ns={'__file__':MEY+'/build.py','__name__':'oscar'}; exec(compile(src[:cut],'build.py','exec'),ns)
g=ns; sc=bpy.context.scene; rig=g['rig']; ar=g['ar']; print('rig built %.0fs'%(time.time()-t0))
hands={s:bpy.data.objects['Oscar hand.'+s] for s in 'RL'}
_first_mo=json.load(open(os.path.join(WORKD,NAMES[0],'motion.json'))) if NAMES and os.path.exists(os.path.join(WORKD,NAMES[0],'motion.json')) else {}
WK=wp.get(_first_mo); JOINTS=WK['joints']; BL_LEN=WK['blade']; SPRING=['blade.%d'%(k+1) for k in range(len(JOINTS))]
def make_messer():
    """Replace the feder meshes in cF with a single-edged Langes Messer (curved clip blade, crossguard + nagel, short grip)."""
    for o in list(g['cF'].objects): bpy.data.objects.remove(o,do_unlink=True)
    obj_,lathe_,zl_,attach_=g['obj'],g['lathe'],g['zl'],g['attach']; STEEL,BLACK,LEATHER,RED=g['STEEL'],g['BLACK'],g['LEATHER'],g['RED']; cF=g['cF']
    # blade: single-edged Langes Messer, +X true edge, -X blunt spine, subtle sweep near the clip point
    # rows: (z, x_edge, x_spine, thickness_half)
    brows=[(0.00,.018,-.018,.0028),(.06,.019,-.019,.0027),(.20,.019,-.018,.0025),(.40,.019,-.017,.0022),
           (.54,.0195,-.015,.0019),(.62,.019,-.012,.0017),(.67,.016,-.006,.0014),(.70,.011,.001,.0012),(BL_LEN,.002,.000,.0009)]
    vf=[]; F=[]; k=6
    for z_,xe,xs,t in brows:
        xm=xs+(xe-xs)*.35
        vf+=[(xe,-t*.22,z_),(xe,t*.22,z_),(xm,t,z_),(xs,t*.85,z_),(xs,-t*.85,z_),(xm,-t,z_)]
    for j in range(len(brows)-1): F+=[(j*k+a,j*k+(a+1)%k,(j+1)*k+(a+1)%k,(j+1)*k+a) for a in range(k)]
    F+=[tuple(range(k))[::-1],tuple(range(len(vf)-k,len(vf)))]
    fo=[obj_('Feder blade',(np.array(vf),F),STEEL,cF)]; fo[0].data.shade_flat()
    # red strip along the true edge (+X)
    V=[(xe+dx,y_,z_) for z_,xe,xs,t in brows[1:] for dx,y_ in((-.0038,-.0028),(.0010,-.0028),(.0010,.0028),(-.0038,.0028))]; nk=len(brows)-1
    fo.append(obj_('True edge',(np.array(V),[(4*j+a,4*j+(a+1)%4,4*j+4+(a+1)%4,4*j+4+a) for j in range(nk-1) for a in range(4)]+[(3,2,1,0),(4*nk-4,4*nk-3,4*nk-2,4*nk-1)]),RED,cF)); fo[-1].data.shade_flat()
    # crossguard along X
    ch=WK['cross_half']
    xl=(lambda q:(np.c_[q[0][:,1],q[0][:,2],q[0][:,0]-.004],q[1]))(lathe_([(-ch,.003,.003),(-ch+.003,.007,.0065),(-.02,.006,.006),(0,.0095,.010),(.02,.006,.006),(ch-.003,.007,.0065),(ch,.003,.003)],k=24))
    fo.append(obj_('Feder cross',xl,BLACK,cF))
    # nagel protruding along -Y (back of the right hand)
    ng=WK['nagel']
    nl=(lambda q:(np.c_[q[0][:,0],-q[0][:,1],q[0][:,2]-.004],q[1]))(lathe_([(0,.0055,.0055),(ng*.75,.0048,.0048),(ng*.90,.011,.011),(ng,.011,.011),(ng+.003,.003,.003)],k=24))
    fo.append(obj_('Feder nagel',nl,BLACK,cF))
    # single-handed riveted messer grip with slight pommel flare
    h=g['HANDLE_R']; gl=WK['grip']; pm=WK['pommel']
    gr=zl_([(-gl,h*1.05,h*.82),(-gl*.55,h*1.02,h*.80),(-.010,h*.98,h*.82)],k=32,sub=24)
    fo.append(obj_('Feder grip',gr,LEATHER,cF))
    cap=zl_([(-pm,.005,.005),(-pm+.005,h*1.12,h*.88),(-gl,h*1.08,h*.84)],k=32)
    fo.append(obj_('Feder pommel',cap,BLACK,cF))
    for o in fo: attach_(o,'feder')
if WK['name']=='messer': make_messer()
def shift(z): m=np.eye(4); m[2,3]=z; return m
def bendy():
    """a chain of bones up the blade, so that it can bend over its flat"""
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
    for k,(n,z) in enumerate(zip(SPRING,JOINTS)): g['eb'](n,g['REST_B']['feder']@shift(z),.03,SPRING[k-1] if k else 'feder')
    ar.edit_bones['feder'].use_deform=True; bpy.ops.object.mode_set(mode='OBJECT')
    for n in SPRING: rig.pose.bones[n].rotation_mode='QUATERNION'; g['bc']['Fingers'].assign(ar.bones[n])
    edge=[0.,*JOINTS,BL_LEN]; mid=[(a+b)/2 for a,b in zip(edge,edge[1:])]; names=['feder',*SPRING]
    for o in [o for o in g['cF'].objects if 'blade' in o.name or 'edge' in o.name]:
        bm=bmesh.new(); bm.from_mesh(o.data)
        for z in np.arange(JOINTS[0]+.02,BL_LEN-.01,.02): bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],plane_co=(0,0,z),plane_no=(0,0,1),dist=1e-5)
        bm.to_mesh(o.data); bm.free(); o.data.transform(Matrix(g['REST_B']['feder'].tolist())); o.parent_type='OBJECT'; o.parent_bone=''; o.matrix_parent_inverse.identity(); G=[o.vertex_groups.new(name=n) for n in names]; inv=np.linalg.inv(g['REST_B']['feder'])
        for v in o.data.vertices:
            z=float((inv@np.array([*v.co,1]))[2]); k=int(np.clip(np.searchsorted(mid,z)-1,0,len(mid)-2)); f=min(1,max(0,(z-mid[k])/(mid[k+1]-mid[k]))) if z>JOINTS[0]-.05 else 0
            if f<1: G[k].add([v.index],1-f,'REPLACE')
            if f>0: G[k+1].add([v.index],f,'REPLACE')
        m=o.modifiers.new('Rig','ARMATURE'); m.object=rig
def springs(T,bend):
    m=T['feder']; last=0
    for n,z,a in zip(SPRING,JOINTS,bend or [0]*len(JOINTS)): c,s=math.cos(a),math.sin(a); x=np.eye(4); x[1,1]=x[2,2]=c; x[1,2]=-s; x[2,1]=s; m=m@shift(z-last)@x; last=z; T[n]=m
    return T
bendy()
def light():
    want=lambda n:3600 if 'hand' in n else 1300 if 'foot' in n or 'head' in n else 1000 if any(k in n for k in('chest','pelvis')) else 80 if 'pin' in n else 220 if 'core' in n or 'ankle' in n else 380 if 'Feder' in n else 560
    for o in [o for o in list(g['cO'].objects)+list(g['cF'].objects) if o.type=='MESH']:
        for m in list(o.modifiers):
            if m.type=='SUBSURF': o.modifiers.remove(m)
        if o.data.shape_keys:
            o.data.shape_keys.key_blocks['ball of the thumb'].value=.5; o.data.shape_keys.key_blocks['finger roots'].value=.5; o.shape_key_add(name='mix',from_mix=True); q=o.data.shape_keys.key_blocks['mix']; co=np.empty(len(q.data)*3); q.data.foreach_get('co',co); o.shape_key_clear(); o.data.vertices.foreach_set('co',co); continue
        o.data.calc_loop_triangles(); n=len(o.data.loop_triangles)
        if n>want(o.name)*1.2 and 'blade' not in o.name and 'edge' not in o.name:
            d=o.modifiers.new('d','DECIMATE'); d.ratio=want(o.name)/n
            arm=[m for m in o.modifiers if m.type=='ARMATURE']; [setattr(m,'show_viewport',False) for m in arm]
            me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(d); [setattr(m,'show_viewport',True) for m in arm]; o.data=me
def plain(m,col,metal=0):
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k in('Base Color','Normal'): [m.node_tree.links.remove(l) for l in list(b.inputs[k].links)]
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal
if 'glb' in OPT:
    light(); plain(g['TAN'],(.47,.325,.195)); FACE=g['mat']('Oscar face',(.045,.028,.018),.5); hd=next(o for o in g['cO'].objects if o.name.startswith('Oscar head')).data; hd.materials.append(FACE); fa=hd.attributes['face']; val=np.array([d.value for d in fa.data])
    for f in hd.polygons: f.material_index=int(np.mean([val[v] for v in f.vertices])>.5)
    for m,c in(('Feder steel',(.55,.56,.58)),('Feder furniture',(.16,.16,.17))): plain(bpy.data.materials[m],c,.25)
MB=g['mat']('Oscar B',(.15,.225,.32),.42); g['facemix'](MB) if 'glb' not in OPT else plain(MB,(.15,.225,.32)); cB=g['coll']('Oscar B'); mp={}
for o in list(g['cO'].objects)+list(g['cF'].objects): o2=o.copy(); o2.name=o.name+' B'; cB.objects.link(o2); mp[o]=o2
rig2=mp[rig]; rig2.data=ar.copy()
for o,o2 in mp.items():
    if 'Oscar hand' in o.name: o2.data=o.data.copy()
    if o.parent==rig: o2.parent=rig2; o2.parent_type=o.parent_type; o2.parent_bone=o.parent_bone; o2.matrix_parent_inverse=o.matrix_parent_inverse.copy()
    for m in o2.modifiers:
        if m.type=='ARMATURE': m.object=rig2
    if o.type=='MESH' and o.data.materials and o.data.materials[0]==g['TAN']: o2.material_slots[0].link='OBJECT'; o2.material_slots[0].material=MB
for b in rig2.pose.bones:
    for c in b.constraints:
        c.target=rig2
        if c.type=='IK': c.pole_target=rig2
RIGS=[rig,rig2]; CTRL=g['CTRL']; REST_B=g['REST_B']; BN=[b.name for b in ar.bones]; PAR={b.name:b.parent.name if b.parent else None for b in ar.bones}; Bi={n:np.linalg.inv(REST_B[n]) for n in BN}
REL={n:(Bi[PAR[n]]@REST_B[n] if PAR[n] else REST_B[n]) for n in BN}
def channels(T):
    world={'root':np.eye(4)}; out={}
    for n in BN:
        base=(world[PAR[n]] if PAR[n] else np.eye(4))@REL[n]; m=T.get(n,base); world[n]=m; q=Matrix((np.linalg.inv(base)@m).tolist()); out[n]=(tuple(q.to_translation()) if n in CTRL or n=='hips' else (0,0,0),tuple(q.to_quaternion()))
    return out
def key(rg,rows,name):
    rg.animation_data_clear(); rg.animation_data_create(); a=bpy.data.actions.new(name); a.use_fake_user=True; rg.animation_data.action=a; T=len(rows); fr=np.arange(1,T+1,dtype=float)
    if hasattr(a,'layers'): sl=a.slots.new('OBJECT',rg.name); rg.animation_data.action_slot=sl; cb=a.layers.new('L').strips.new(type='KEYFRAME').channelbag(sl,ensure=True); new=lambda p,i,gr:cb.fcurves.new(p,index=i)
    else: new=lambda p,i,gr:a.fcurves.new(p,index=i)
    for n in BN:
        L=np.array([r[n][0] for r in rows]); Q=np.array([r[n][1] for r in rows])
        for t in range(1,T):
            if Q[t]@Q[t-1]<0: Q[t]*=-1
        for path,M,on in(('location',L,n in CTRL or n=='hips'),('rotation_quaternion',Q,True)):
            if not on: continue
            for i in range(M.shape[1]):
                f=new(f'pose.bones["{n}"].{path}',i,n); f.keyframe_points.add(T); co=np.empty(2*T); co[::2]=fr; co[1::2]=M[:,i]; f.keyframe_points.foreach_set('co',co); f.keyframe_points.foreach_set('interpolation',np.ones(T,int)); f.update()
turn=cam=None
def studio():
    global turn,cam
    i=src.index("# ---------------------------------------------------------------- studio"); j=src.index("sc.render.engine='CYCLES'"); exec(compile(src[i:j],'build.py studio','exec'),ns); turn,cam=ns['turn'],ns['cam']
    for e in('BLENDER_EEVEE','BLENDER_EEVEE_NEXT'):
        try: sc.render.engine=e; break
        except TypeError: pass
    sc.eevee.taa_render_samples=16; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45
    for o in g['cS'].objects:
        if o.name=='Backdrop': o.scale=(2,2,2)
        if o.type=='LIGHT': o.location*=1.35; o.data.energy*=2.2; o.data.size*=1.6
def shoot(path,az,c,span,w,h,el=9):
    a,e=math.radians(az),math.radians(el); cam.data.type='PERSP'; cam.data.lens=60; d=span/(2*18/60)*1.06; turn.rotation_euler[2]=a; turn.location=(c[0],c[1],0); u=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); loc=np.array(c)+u*d
    cam.parent=None; cam.location=loc; cam.rotation_euler=(Vector(c)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.filepath=path
def glow(name,col,power):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs['Color'].default_value=(*col,1); e.inputs['Strength'].default_value=power; nt.links.new(e.outputs[0],o.inputs[0]); m.diffuse_color=(*col,1); return m
def spindle(name,mat,n=4):
    """a thin double cone along z, one metre long"""
    me=bpy.data.meshes.new(name); v=[(0,0,-.5),(0,0,.5)]+[(.03*math.cos(2*math.pi*k/n),.03*math.sin(2*math.pi*k/n),0) for k in range(n)]; me.from_pydata(v,[],[f for k in range(n) for f in((0,2+(k+1)%n,2+k),(1,2+k,2+(k+1)%n))]); me.materials.append(mat); return me
FX=[]
def sparks(mo):
    """a flash and flying sparks where steel meets steel, a short red glow where a blade meets a body; markers on the timeline"""
    global FX
    [bpy.data.objects.remove(o) for o in FX]; FX=[]; [sc.timeline_markers.remove(m) for m in list(sc.timeline_markers)]
    if 'Impacts' not in bpy.data.collections: g['coll']('Impacts')
    C=bpy.data.collections['Impacts']; f=mo['fps']; mats=[bpy.data.materials.get(n) or glow(n,c,p) for n,c,p in(('Impact flash',(1,.86,.55),30),('Impact spark',(1,.55,.16),18),('Impact body',(1,.12,.05),4))]; star,streak,ray=(bpy.data.meshes.get(n) or spindle(n,m) for n,m in(('Impact ray',mats[0]),('Impact streak',mats[1]),('Impact body ray',mats[2])))
    def put(me,keys,rot):
        o=bpy.data.objects.new(me.name,me); C.objects.link(o); o.rotation_mode='QUATERNION'; o.rotation_quaternion=rot; o.visible_shadow=False; FX.append(o)
        for t,p,z in keys: o.location=p; o.scale=(z[0],z[0],z[1]); o.keyframe_insert('location',frame=t); o.keyframe_insert('scale',frame=t)
    rng=np.random.default_rng(3)
    for e in mo.get('impacts',[]):
        t0=e['t']*f+1; p=np.array(e['at']); steel=e['kind']=='steel'; size=min(1,.45+.45*e['impulse']); sc.timeline_markers.new(('blade: ' if steel else 'body: ')+f"{e['impulse']:.1f} N s",frame=round(t0))
        for k in range(7 if steel else 5):
            d=rng.normal(size=3); d/=np.linalg.norm(d); L=size*(.20 if steel else .11)*rng.uniform(.6,1.2); w=L*(.9 if steel else 1.6); put(star if steel else ray,[(t0-1,p,(0,0)),(t0,p,(w,L)),(t0+.03*f,p,(w*.6,L*.8)),(t0+.09*f,p,(0,0))],Vector(d).to_track_quat('Z','Y'))
        for k in range(round(18*size) if steel else 0):
            d=rng.normal(size=3); d[2]=abs(d[2])*.8; d/=np.linalg.norm(d); v=d*rng.uniform(1.2,3.2)*size; life=rng.uniform(.12,.26); put(streak,[(t0-1,p,(0,0)),*((t0+x*life*f,p+v*x*life+np.array([0,0,-4.9])*(x*life)**2,(.10*(1-x),.055*(1-x*.8))) for x in(0,.33,.66)),(t0+life*f,p+v*life,(0,0))],Vector(v).to_track_quat('Z','Y'))
for name in NAMES:
    t0=time.time(); W=os.path.join(WORKD,name); O=os.path.join(OUTD,name); os.makedirs(O,exist_ok=True); src_=W+('/physics.json' if 'fit' not in OPT and os.path.exists(W+'/physics.json') else '/motion.json'); mo=json.load(open(src_)); mo=left(mo) if OPT&{'film','blend','glb'} else mo; STEP=mo['fps']/30; men=mo['men']; T=len(men[0])
    for i,rg in enumerate(RIGS):
        on=i<len(men); [setattr(o,'hide_render',not on) or setattr(o,'hide_viewport',not on) for o in(cB.objects if i else [])]
        if on:
            rows=[]; Ts=[]
            for r in men[i]: q=springs(g['target'](r),r.get('bend')); Ts.append(q); rows.append(channels(q))
            key(rg,rows,f"{name} {'AB'[i]}"); men[i]=(men[i],Ts)
    for s in 'RL':
        for o in(hands[s],mp[hands[s]]):
            if o.data.shape_keys: o.data.shape_keys.key_blocks['ball of the thumb'].value=.5; o.data.shape_keys.key_blocks['finger roots'].value=.5
    at=lambda t:min(T-1,round(t*STEP)); sc.frame_start=1; sc.frame_end=T; sc.render.fps=mo['fps']; worst=(0,'')
    for t in range(0,T,max(1,T//12)):
        sc.frame_set(t+1); bpy.context.view_layer.update()
        for i in range(len(men)):
            for b,m in men[i][1][t].items():
                e=np.linalg.norm(np.array(RIGS[i].pose.bones[b].matrix)[:3,3]-m[:3,3])*1000
                if e>worst[0]: worst=(e,f"{'AB'[i]} {b} frame {t}")
    print('KEYED',name,T,'frames %.0fs'%(time.time()-t0),'| rig against solver, worst %.1f mm'%worst[0],worst[1])
    if OPT&{'film','blend','look','close'}: sparks(mo)
    P=np.array([[r[k] for k in('head','tip','pommel','anR','anL','elR','elL','pel')] for m,_ in men for r in m]).reshape(-1,3); lo,hi=np.percentile(P,1,0),np.percentile(P,99,0); c=(lo+hi)/2; c[2]=max(.95,(hi[2]+.0)/2); wide=max(hi[0]-lo[0]+.7,1.5*(hi[2]+.45)); deep=max(hi[1]-lo[1]+.9,2.3)
    if OPT&{'arms','look','close','film'} and not turn: studio()
    if 'look' in OPT:
        sc.render.image_settings.file_format='JPEG'
        for t in(FR or [round(x) for x in np.linspace(0,(T-1)/STEP,8)]):
            sc.frame_set(at(t)+1)
            for k,az,sp in(('front',0,wide),('left',-50,wide),('back',180,wide),('end',90,max(deep*1.1,2.6*1.2))): shoot(f'{O}/look/{t:04d}_{k}.jpg',az,c,sp,600,400); bpy.ops.render.render(write_still=True)
    if 'arms' in OPT:
        sc.render.image_settings.file_format='JPEG'; sc.eevee.taa_render_samples=6; os.makedirs(f'{O}/arms',exist_ok=True); [os.remove(os.path.join(O,'arms',f)) for f in os.listdir(f'{O}/arms')]
        for t in FR:
            sc.frame_set(at(t)+1)
            for i in range(len(men)):
                if i: [setattr(o,'hide_render',True) for o in g['cO'].objects]; [setattr(o,'hide_render',True) for o in g['cF'].objects]
                for o in(cB.objects if not i else []): o.hide_render=True
                q=men[i][0][at(t)]; c2=(np.array(q['neck'])*.6+np.array(q['wrR'])*.2+np.array(q['wrL'])*.2)+np.array([0,0,-.05])
                for k,az,e in(('0',0,3),('1',-55,8),('2',55,8),('3',180,8),('4',0,80)): shoot(f'{O}/arms/{t:04d}_{i}_{k}.jpg',az,c2,1.45,360,360,e); bpy.ops.render.render(write_still=True)
                for o in(*g['cO'].objects,*g['cF'].objects,*(cB.objects if len(men)==2 else [])): o.hide_render=False
        sc.eevee.taa_render_samples=16
    if 'close' in OPT:
        sc.render.image_settings.file_format='JPEG'; sc.eevee.taa_render_samples=8; os.makedirs(f'{O}/close',exist_ok=True); [os.remove(os.path.join(O,'close',f)) for f in os.listdir(f'{O}/close')]; cam.data.clip_start=.02
        for t in FR:
            sc.frame_set(at(t)+1); p=[men[i][0][at(t)] for i in(0,1)]; a,b=(np.array([np.array(q['cross'])*(1-x)+np.array(q['tip'])*x for x in np.linspace(0,1,60)]) for q in p); d=np.linalg.norm(a[:,None]-b[None],axis=-1); j,k=np.unravel_index(d.argmin(),d.shape); c2=(a[j]+b[k])/2
            for k,az,e in(('0',-1,3),('1',-60,10),('2',60,10),('3',180,10),('4',0,80)): shoot(f'{O}/close/{t:04d}_{k}.jpg',az,c2,.85,400,400,e); bpy.ops.render.render(write_still=True)
        sc.eevee.taa_render_samples=16
    if 'film' in OPT:
        d=f'{O}/film'; os.makedirs(d,exist_ok=True); [os.remove(os.path.join(d,f)) for f in os.listdir(d)]; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93
        for j,t in enumerate(range(0,T,max(1,mo['fps']//60))): sc.frame_set(t+1); shoot(f'{d}/{j:04d}.jpg',float(json.load(open(f'{HERE}/specs/{name}.json')).get('azimuth',-18)),c,wide*1.02,1080,720); bpy.ops.render.render(write_still=True)
    if 'blend' in OPT:
        bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f'{O}/Oscar_{name}.blend',copy=True)
    if 'glb' in OPT:
        bpy.ops.object.select_all(action='DESELECT')
        for o in [*g['cO'].objects,*g['cF'].objects,*(cB.objects if len(men)==2 else [])]: o.hide_set(False); o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{O}/{name}.glb',use_selection=True,export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=True,export_frame_range=True,export_optimize_animation_size=True,export_def_bones=False,export_yup=True,export_apply=False,export_morph=False,export_skins=True)
    print('DONE',name,'%.0fs'%(time.time()-t0))
