"""Builds Oscar's two new hands as Blender rigs on the feder, in every fitted grip, checks the rigs against the fit, saves and renders.
blender -b --factory-startup -P hand_build.py -- OUTDIR [save] [grip:tilt ...]      reads grip_hands.json (gripfit.py). Does not touch poses, renders or the other .blend files.
save: writes Oscar_hand.blend. Frame 1 open hand, 20 handshake, 40 hammer, 60 thumb grip; the left hand holds the pommel throughout.
Shape keys: 'ball of the thumb', 'finger roots' (flesh that bulges), 'press <grip>' (flesh flattened on the sword)."""
import sys,os,json,math
HD=os.path.dirname(os.path.abspath(__file__)); i=sys.argv.index('--'); OUTD=sys.argv[i+1]; ARGS=sys.argv[i+2:]; sys.argv=sys.argv[:i+1]+['norender','nohit','nosave']
g={'__file__':HD+'/build.py','__name__':'build'}; exec(compile(open(HD+'/build.py').read(),HD+'/build.py','exec'),g)
import bpy,numpy as np
from mathutils import Matrix
import handrig as hr
rig,pb,M,sc,cam,turn=(g[k] for k in('rig','pb','M','sc','cam','turn')); u=lambda v:np.asarray(v,float)/np.linalg.norm(v); inv=np.linalg.inv; RR=g['HR']['R']
L=json.load(open(HD+'/grip_hands.json')); H=hr.Hand(1); NOM=dict(handshake=31,hammer=10,thumb=34,pommel=28); DEV=dict(handshake=14,hammer=8,thumb=0,pommel=14)      # DEV: hand turned down at the wrist, degrees, read off the photos
BACK=dict(thumb=15)      # wrist bent back
# sword upright at the origin, true edge +X; one copy each of feder and forearms
T={'feder':np.eye(4)}
for b in pb:
    for c in b.constraints: c.mute=True
rig.animation_data.action=None; RB=g['REST_B']; WW={'root':np.eye(4)}
for b in g['ar'].bones:
    n=b.name; p=b.parent.name if b.parent else None; base=(WW[p] if p else np.eye(4))@(inv(RB[p])@RB[n] if p else RB[n]); WW[n]=T.get(n,base); m=Matrix((inv(base)@WW[n]).tolist()); pb[n].location=m.to_translation(); pb[n].rotation_quaternion=m.to_quaternion()
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); keep=[]; FO={}
for o in list(bpy.data.objects):
    if o.type=='MESH' and (o.parent_bone=='feder' or o.name in('Oscar forearm.R','Oscar forearm.L')) and not o.hide_render:
        oe=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(oe,depsgraph=dg); q=bpy.data.objects.new(o.name.replace('Oscar ','')+' copy',me); keep.append(q); W_=np.array(oe.matrix_world)
        if 'forearm' in o.name: me.transform(Matrix((inv(WW[o.name[6:]])@W_).tolist())); FO[o.name[-1]]=q
        else: q.matrix_world=Matrix(W_.tolist())
MT={s:bpy.data.objects['Oscar hand.'+s].data.materials[0] for s in'RL'}
for o in list(bpy.data.objects):
    if o.type in('MESH','ARMATURE') and o not in keep: bpy.data.objects.remove(o)
col=bpy.data.collections.new('Hands'); sc.collection.children.link(col); [col.objects.link(o) for o in keep]
def forearm(dv,bk=0): return np.array([-math.sin(dv)*math.cos(bk),-math.cos(dv)*math.cos(bk),math.sin(bk)])      # from the wrist to the elbow, in (left) hand space
class HandRig:
    def __init__(s,side):
        s.side=side; s.S=np.diag([-1. if side=='R' else 1,1,1]); S=s.S; mir=lambda p,R:M(S@R@S,S@p); s.mir=mir
        ar=bpy.data.armatures.new('Oscar hand rig.'+side); s.ro=ro=bpy.data.objects.new('Oscar hand rig.'+side,ar); col.objects.link(ro); bpy.context.view_layer.objects.active=ro; bpy.ops.object.mode_set(mode='EDIT')
        s.REST={n:mir(*H.rest[n]) for n in['hand']+H.order}; s.REST['arm']=mir(np.zeros(3),np.diag([-1.,-1,1])); s.PAR=dict(H.par,arm='hand')
        for n in['hand','arm']+H.order:
            b=ar.edit_bones.new(n); b.head=(0,0,0); b.tail=(0,.03,0); b.matrix=Matrix(s.REST[n].tolist()); b.length=.05 if n in('hand','arm') else H.len.get(n) or np.linalg.norm(H.J[n][1]-H.J[n][0])
            if n!='hand': b.parent=ar.edit_bones[s.PAR[n]]
        bpy.ops.object.mode_set(mode='OBJECT'); ro.show_in_front=True; ro.rotation_mode='QUATERNION'
        me=bpy.data.meshes.new('Oscar new hand.'+side); me.from_pydata((H.V@S).tolist(),[],[list(map(int,q))[::-1 if side=='R' else 1] for q in H.F]); me.shade_smooth(); s.ho=ho=bpy.data.objects.new('Oscar new hand.'+side,me); col.objects.link(ho); me.materials.append(MT[side]); ho.parent=ro
        for k,n in enumerate(H.names):
            vg=ho.vertex_groups.new(name=n)
            for j in np.nonzero(H.W[:,k]>1e-4)[0]: vg.add([int(j)],float(H.W[j,k]),'REPLACE')
        ho.shape_key_add(name='rest'); s.key('ball of the thumb',H.NV*H.SW[:,:1]*.005); s.key('finger roots',H.NV*H.SW[:,1:]*.003)
        a=ho.modifiers.new('rig','ARMATURE'); a.object=ro; a.use_deform_preserve_volume=True; s.sb=ho.modifiers.new('smooth','SUBSURF'); s.sb.levels=s.sb.render_levels=1
        FO[side].parent=ro; FO[side].parent_type='BONE'; FO[side].parent_bone='arm'; FO[side].rotation_mode='QUATERNION'
    def key(s,n,d): k=s.ho.shape_key_add(name=n); k.data.foreach_set('co',((H.V+d)@s.S).ravel()); k.slider_max=1.5; k.value=0; return k
    def keys(s): return s.ho.data.shape_keys.key_blocks
    def grip(s,gr,deg,fr=None,open_=False,M_=None):
        """Close the hand in a fitted grip and put it on the sword."""
        r=L[gr][str(deg)]; w=hr.REST if open_ else r['pose']; dv=math.radians(DEV[gr]); C,ax,E=(np.array(r[k]) for k in('C','ax','edge')); sf=hr.surface(gr,r['v'],C,ax,E,r['cross'],RR); nm=f'press {gr} {deg}'
        if not open_ and nm not in s.keys(): P=H.skin(w); s.key(nm,np.einsum('nji,nj->ni',H.blend(H.mats(w)),H.press(P,sf)-P))
        for k in s.keys():
            if k.name!='rest':
                k.value=0 if open_ else w['swell'][0]/.005 if k.name=='ball of the thumb' else w['swell'][1]/.003 if k.name=='finger roots' else float(k.name==nm)
                if fr: k.keyframe_insert('value',frame=fr)
        o={n:s.mir(*m) for n,m in H.fk(w).items()}; f_=s.S@forearm(dv,math.radians(BACK.get(gr,0))); z=u(np.array([0,0,1.])-f_*f_[2]); o['arm']=M(np.c_[np.cross(f_,z),f_,z],np.zeros(3))
        for n in['hand','arm']+H.order:
            p=s.PAR.get(n); base=o[p]@inv(s.REST[p])@s.REST[n] if p else s.REST[n]; m=Matrix((inv(base)@o[n]).tolist()); b=s.ro.pose.bones[n]; b.rotation_mode='QUATERNION'; b.location=m.to_translation(); b.rotation_quaternion=m.to_quaternion()
            if fr: b.keyframe_insert('location',frame=fr); b.keyframe_insert('rotation_quaternion',frame=fr)
        # hand space -> sword space
        A=s.S@ax; E_=s.S@E; B=np.c_[E_,np.cross(A,E_),A]; z0=r['cross'] if gr=='pommel' else -r['cross']; R=B.T; HM=M(R,np.array([0,0,z0])-R@s.S@C)
        if M_ is not None: HM=M_(HM,f_)
        s.HM=HM; m=Matrix(HM.tolist()); s.ro.location=m.to_translation(); s.ro.rotation_quaternion=m.to_quaternion()
        if fr: s.ro.keyframe_insert('location',frame=fr); s.ro.keyframe_insert('rotation_quaternion',frame=fr)
        s.f=HM[:3,:3]@f_; fo=FO[s.side]      # forearm: fixed to the arm bone
        bpy.context.view_layer.update(); pbn=s.ro.pose.bones['arm']; TB=np.array(pbn.matrix)@M(np.eye(3),np.array([0,pbn.length,0])); fo.matrix_parent_inverse=Matrix.Identity(4); m=Matrix((inv(TB)@M(g['limb'](-f_,z,'arm'),f_*g['FARM'])).tolist()); fo.location=m.to_translation(); fo.rotation_quaternion=m.to_quaternion(); fo.scale=(1,1,1)
        if not open_:
            s.sb.show_viewport=False; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); P=np.array([p.co for p in s.ho.evaluated_get(dg).data.vertices])@s.S; s.sb.show_viewport=True; X=H.press(H.skin(w),sf); k=H.V[:,1]>.012; d=np.linalg.norm(P-X,axis=1)[k]*1000; di=sf(P)*1000
            full=di if gr=='pommel' else hr.sword(P,C,ax,E,r['cross'],RR)*1000; print(f'RIG {gr} {deg}: against the fit mean {d.mean():.3f} mm, worst {d.max():.2f}; deepest skin in the handle {-min(0,di.min()):.2f}, in the sword with cross and blade {-min(0,full.min()):.2f} mm')
        return s
R_,L_=HandRig('R'),HandRig('L')
def beside(HM,f_):      # the left hand turns round the handle until its forearm runs beside the right one
    a=HM[:3,:3]@f_; b=R_.f; t=math.atan2(b[1],b[0])-math.atan2(a[1],a[0])-.0; c,s_=math.cos(t),math.sin(t); Z=np.eye(4); Z[:2,:2]=[[c,-s_],[s_,c]]; return Z@HM
sc.render.resolution_x=sc.render.resolution_y=800; sc.cycles.samples=64; cam.data.type='PERSP'; cam.data.lens=85; turn.rotation_euler[2]=0; lights=[o for o in bpy.data.objects if o.type=='LIGHT']
root=bpy.data.objects.new('set-up',None); col.objects.link(root)
for o in keep+[R_.ro,L_.ro]:
    if not o.parent: o.parent=root
def shots(gr,deg,views):
    h=L_ if gr=='pommel' else R_; HM=h.HM; pal=-HM[:3,2]; rd=HM[:3,0]*(-1 if h.side=='R' else 1); y=HM[:3,1]; f=h.f; r=L[gr][str(deg)]; z=np.array([0,0,1.]); c=np.array([0,0,(r['cross'] if gr=='pommel' else -r['cross'])+.015])
    near=np.array([0,1.,0])*np.sign((rd-y+pal)[1]) if gr=='thumb' else -pal if gr=='pommel' else pal
    # turn everything so that the forearm is level and the camera's side faces -Y (where the lights are)
    X=u(f-near*(f@near)); X=X; B=np.c_[X,-near,np.cross(X,-near)]; Q=B.T; root.matrix_world=Matrix(M(Q,np.array([0,0,1.2])-Q@c).tolist()); bpy.context.view_layer.update(); tr=lambda v:Q@v; pw=np.array([0,0,1.2])
    V=dict(photo=(near,np.cross(X,-near)),wide=(near,np.cross(X,-near)),back=(-near,np.cross(X,-near)),thumb=(u(rd*.95+pal*.3),-pal),under=(u(-rd*.9+pal*.35),pal),front=(u(y*.8+pal*.45+rd*.25),rd))
    for k in views:
        vw,up=map(tr,V[k]); vw=u(vw); k_=1.9 if k=='wide' else .95; c_=pw+tr(z)*(-.09 if k=='wide' else 0); p=c_+vw*k_; xc=u(np.cross(up,vw)); cam.matrix_world=Matrix(M(np.c_[xc,np.cross(vw,xc),vw],p).tolist()); sc.render.filepath=f"{OUTD}/{gr}{deg}_{k}.png"; bpy.ops.render.render(write_still=True)
for a in[a for a in ARGS if ':' in a]:
    gr,deg=a.split(':'); deg=NOM[gr] if deg=='' else int(deg); R_.grip('handshake' if gr=='pommel' else gr,31 if gr=='pommel' else deg); L_.grip('pommel',deg if gr=='pommel' else 28,M_=beside)
    R_.ho.hide_render=FO['R'].hide_render=gr=='pommel'; R_.ro.hide_render=L_.ro.hide_render=True; shots(gr,deg,['photo','back','thumb','under','front'] if deg==NOM[gr] else['photo','thumb'])
    if deg==NOM[gr]: R_.ho.hide_render=FO['R'].hide_render=False; shots(gr,deg,['wide'])
if 'save' in ARGS:
    root.matrix_world=Matrix.Translation((0,0,1.2)); R_.grip('handshake',31,1,open_=True); L_.grip('pommel',28,1,M_=beside); pos=R_.ro.location.copy()
    for fr,gr in((20,'handshake'),(40,'hammer'),(60,'thumb')): R_.grip(gr,NOM[gr],fr); sc.timeline_markers.new(gr,frame=fr)
    for k in R_.keys():      # keys made late: zero at the earlier frames
        if k.name.startswith('press'):
            for fr,gr in((1,''),(20,'handshake'),(40,'hammer'),(60,'thumb')): k.value=float(gr!='' and k.name==f'press {gr} {NOM[gr]}'); k.keyframe_insert('value',frame=fr)
    sc.timeline_markers.new('open',frame=1); sc.frame_start,sc.frame_end=1,60; R_.ho.hide_render=FO['R'].hide_render=False; sc.frame_set(20); bpy.ops.wm.save_as_mainfile(filepath=HD+'/Oscar_hand.blend',compress=True)
