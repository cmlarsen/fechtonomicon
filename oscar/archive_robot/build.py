import bpy as b, math, os
from mathutils import Vector as V, Quaternion as Q
from math import sin,cos,pi,radians as rad
out=os.path.dirname(os.path.abspath(__file__))+'/'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
def collection(name):
 c=b.data.collections.new(name);s.collection.children.link(c);return c
body=collection('01   OSCAR     /     articulated shells')
prop=collection('02   FEDER     /     display model')
stage=collection('03   STUDIO')
def put(o,c):
 for a in list(o.users_collection):a.objects.unlink(o)
 c.objects.link(o);return o
def mat(name,col,m=0,r=.35):
 a=b.data.materials.new(name);a.diffuse_color=(*col,1);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=a.diffuse_color;p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;return a
iv=mat('Porcelain',(.88,.81,.66),.12);ink=mat('Carbon',(.023,.037,.054),.38);rub=mat('Slate',(.09,.12,.14));gold=mat('Saffron',(.99,.286,.034),.32);glass=mat('Obsidian',(.006,.023,.034),.55,.19);steel=mat('Satin nickel',(.49,.61,.68),.76,.27);blue=mat('Lagoon',(.012,.31,.34),.25);light=mat('Ice',(.25,.95,.93));floor=mat('Mist',(.46,.54,.56))
bones={};parts=[];C=body
def bone(n,p,a,d):
 global N,A
 N=n;A=V(a);bones[n]=(p,A,V(d))
def obj(o,m,n='Shell'):
 o.name=N+'  ·  '+n;put(o,C);o.data.materials.append(m)
 if C==body:parts.append((o,N))
 for f in o.data.polygons:f.use_smooth=True
 return o
def ball(v,r,m,n='Joint'):
 b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=A+V(v));o=obj(b.context.object,m,n);o.scale=(r,r,r) if type(r)!=tuple else r;return o
def loft(rows,m,n='Shell',k=40):
 verts=[];faces=[]
 for z,x,y,*off in rows:
  for i in range(k):
   t=i*2*pi/k;verts.append((x*cos(t),y*sin(t)+(off or [0])[0],z))
 for j in range(len(rows)-1):
  for i in range(k):
   a=j*k+i;d=j*k+(i+1)%k;faces.append((a,d,d+k,a+k))
 faces.extend([tuple(reversed(range(k))),tuple(range(len(verts)-k,len(verts)))])
 me=b.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=b.data.objects.new(n,me);o.location=A;obj(o,m,n)
 for f in me.polygons[-2:]:f.use_smooth=False
 return o
def ring(z,h,x,y,m):return loft([(z-h,x*.96,y*.96),(z-h*.7,x,y),(z+h*.7,x,y),(z+h,x*.96,y*.96)],m,'Trim')
zero=(0,0,0)
bone('Pelvis',None,(0,0,.96),(0,0,1.08))
ball(zero,(.181,.12,.129),ink);ring(.049,.024,.169,.119,gold)
bone('Spine','Pelvis',(0,0,1.02),(0,0,1.49))
ball((0,0,.109),(.132,.099,.165),rub)
for i in range(3):ring(.052+i*.044,.016,.138+i*.004,.105,ink)
loft([(.14,.14,.106),(.16,.159,.117),(.31,.205,.139),(.37,.209,.135),(.428,.17,.108),(.45,.084,.084)],iv)
ring(.157,.011,.158,.118,blue)
for y,r,m in [(-.135,.047,ink),(-.145,.036,gold),(-.151,.021,ink),(-.155,.012,light)]:ball((0,y,.323),(r,.009,r),m,'Emblem')
ring(.477,.046,.069,.067,ink)
bone('Head','Spine',(0,0,1.52),(0,0,1.78))
loft([(.003,.061,.071,-.023),(.026,.09,.1,-.019),(.103,.115,.124),(.164,.116,.125),(.205,.101,.11),(.236,.067,.079),(.249,.034,.041),(.253,.006,.01)],iv)
ball((0,-.067,.124),(.109,.083,.081),glass,'Visor')
for i in [-1,1]:
 ball((i*.038,-.145,.127),(.009,.006,.019),light,'Eye')
 ball((i*.109,0,.116),(.021,.051,.051),ink)
 ball((i*.124,0,.116),(.01,.034,.034),gold)
for i,side in [(-1,'.R'),(1,'.L')]:
 for n,p,x,z,L,r,m in [('Thigh','Pelvis',.112,.96,.444,.098,iv),('Shin','Thigh'+side,.112,.516,.436,.08,iv),('Arm','Spine',.231,1.393,.307,.071,gold),('Forearm','Arm'+side,.231,1.086,.267,.064,iv)]:
  bone(n+side,p,(i*x,0,z),(i*x,0,z-L))
  ball(zero,r*.91,ink)
  for h,sz,co in [(.8,.52,rub),(.93,.33,steel),(.985,.16,ink)]:ball((i*r*h,0,0),(.009,r*sz,r*sz),co,'Pivot')
  loft([(-L*t,r*w,r*w*1.06) for t,w in [(.91,.51),(.88,.64),(.76,.66),(.39,.94),(.26,1),(.18,.94),(.12,.67)]],m)
  ring(-L*.8,.009,r*.67,r*.71,blue if n!='Arm' else ink)
  ring(-L*.918,.014,r*.52,r*.55,ink)
 bone('Foot'+side,'Shin'+side,(i*.112,0,.08),(i*.112,-.18,.08))
 ball(zero,.054,ink)
 for low,high,m in [(-.079,-.049,ink),(-.049,.045,iv)]:
  loft([(low,.071,.14,-.07),(low+.009,.077,.147,-.07),(high-.009,.075,.14 if m==ink else .097,-.07 if m==ink else -.032),(high,.066,.13 if m==ink else .076,-.07 if m==ink else -.023)],m)
 ball((0,-.043,.042),(.055,.056,.013),gold)
 bone('Hand'+side,'Forearm'+side,(i*.231,0,.819),(i*.231,0,.647))
 ball(zero,.038,ink);ball((0,0,-.05),(.035,.05,.062),rub);ball((i*.02,0,-.05),(.021,.048,.048),iv)
 for j in range(4):ball((-.009*i,(j-1.5)*.021,-.115),(.015,.011,.048-.005*abs(j-1)),ink,'Finger')
 ball((-.027*i,-.042,-.068),(.018,.018,.043),ink,'Thumb')
arm=b.data.armatures.new('Oscar');rig=b.data.objects.new('OSCAR   |   Pose rig',arm);s.collection.objects.link(rig);b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(p,a,d) in bones.items():
 e=arm.edit_bones.new(n);e.head=a;e.tail=d
 if p:e.parent=arm.edit_bones[p]
b.ops.object.mode_set(mode='OBJECT');arm.display_type='OCTAHEDRAL';b.context.view_layer.update()
for o,n in parts:
 w=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=n;o.matrix_world=w
def rot(axis,d):return Q({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[axis],rad(d))
def aim(v):return V((0,0,-1)).rotation_difference(V(v).normalized())
def pair(a,d,l,h,pole):
 v=d-a;t=v.normalized();u=V(pole);u=(u-u.dot(t)*t).normalized();x=(v.length**2+l*l-h*h)/(2*v.length);mid=a+t*x+u*max(0,l*l-x*x)**.5
 return aim(mid-a),aim(d-mid)
poses=[
('Neutral',0,.955,.14,0,0,0,0,(-.24,0,-1),(-.15,-.15,-1),(.24,0,-1),(.15,-.15,-1)),
('Lower',-.19,.74,.54,-13,13,-29,62,(-.35,-.2,-1),(-.52,-.7,-.65),(-.42,-.8,-1),(-1,-.5,-.48)),
('Gather',-.18,.725,.54,-18,14,-13,-39,(-.2,-.3,-1),(.88,-.73,-.33),(.65,-.4,-.62),(-1,-.7,-.12)),
('Reach',-.23,.735,.55,-6,14,-54,-16,(-.75,-.5,-.29),(-1,-.33,.35),(-.6,-1,-.12),(-1,-.23,.3)),
('Rise',.16,.695,.57,-8,-4,27,43,(-.36,-.94,.6),(.51,-.21,1),(.55,-.6,.84),(-.38,-.4,1)),
('Sweep',-.27,.72,.55,-9,38,-57,-7,(-.36,-.25,-1),(-.9,-.2,-.76),(-.38,-.86,-1),(-1,-.18,.04)),
('Float',.19,.715,.56,-12,-9,37,29,(-.6,-.9,.7),(.45,-.4,1),(.51,-.84,.15),(-.5,-.53,1)),
('Sink',-.21,.64,.56,-9,23,-24,-22,(-.44,-.23,-1),(-.23,-.83,-.72),(.1,-.8,-1),(-.68,-.75,-.62)),
('Return',-.19,.725,.53,-17,4,-21,82,(-.82,-.35,-.25),(.21,-.62,1),(-.61,-1,.06),(-1,-.1,.46))]
for f,(name,x,z,w,lean,tilt,tw,look,*arms) in enumerate(poses,1):
 s.timeline_markers.new(name,frame=f);root=V((x,0,z));R={'Pelvis':Q(),'Spine':rot('Z',tw)@rot('Y',lean)@rot('X',tilt),'Head':rot('Z',tw+look)@rot('X',tilt*.5)}
 for j,(i,side) in enumerate([(-1,'.R'),(1,'.L')]):
  a=root+V((i*.112,0,0));d=V((i*w,0,.08))
  if (d-a).length>.879:d.x=a.x+i*max(0,.879**2-(d.z-a.z)**2)**.5
  R['Thigh'+side],R['Shin'+side]=pair(a,d,.444,.436,(i*.82,-1,0))
  R['Foot'+side]=rot('Z',i*(12 if f==1 else 40))
  R['Arm'+side]=aim(arms[j*2]);R['Hand'+side]=R['Forearm'+side]=aim(arms[j*2+1])
 for n,(p,a,d) in bones.items():
  pb=rig.pose.bones[n];q=arm.bones[n].matrix_local.to_quaternion()
  pb.rotation_quaternion=q.inverted()@(R[p].inverted() if p else Q())@R[n]@q
  if not p:pb.location=q.inverted()@(root-a);pb.keyframe_insert('location',frame=f)
  pb.keyframe_insert('rotation_quaternion',frame=f)
rig.animation_data.action.name='Oscar   /   Nine stills'
s.frame_start=1;s.frame_end=9;s.render.fps=1
C=prop;N='Feder';A=V((1.65,0,.008))
stand=b.data.objects.new('Feder   |   Move display',None);prop.objects.link(stand);stand.location=A;stand.empty_display_size=.09
ball((0,0,.047),(.044,.044,.046),steel)
ring(.187,.114,.024,.024,blue)
for j in range(16):ring(.086+.013*j,.0025,.025,.025,ink)
for z in [.077,.297]:ring(z,.009,.029,.029,gold)
ball((0,0,.322),(.181,.018,.017),steel)
for i in [-1,1]:ball((i*.179,0,.322),.019,gold)
loft([(.33,.052,.012),(.365,.058,.012),(.422,.027,.009),(1.317,.013,.006),(1.33,.009,.005)],steel,'Blade',4)
ball((0,0,1.33),(.015,.009,.019),gold)
for o in prop.objects:
 if o!=stand:o.parent=stand;o.location-=A
C=stage;N='Studio';A=V((0,0,0))
b.ops.mesh.primitive_plane_add(size=200);obj(b.context.object,floor,'Backdrop')
def point(o,at):o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,pow,size,col in [((-3,-4,5),540,4,(1,.87,.72)),((3,-2,3),270,3,(.7,.86,1)),((1,3,4),650,3,(1,1,.95))]:
 b.ops.object.light_add(type='AREA',location=pos);o=put(b.context.object,C);o.data.energy=pow;o.data.shape='DISK';o.data.size=size;o.data.color=col;point(o,(0,0,1))
s.world=b.data.worlds.new('Softbox');s.world.color=(.32,.34,.39)
b.ops.object.camera_add(location=(2.25,-7,2.65));cam=put(b.context.object,C);cam.data.type='ORTHO';s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.render.resolution_percentage=100;s.render.resolution_x=720;s.render.resolution_y=800
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def frame(x,z,h):
 cam.location=(x+.72,-7,z+1.65);point(cam,(x,0,z));cam.data.ortho_scale=h
frame(0,1.04,3.27);s.frame_set(4)
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=12
s.render.filepath='//Oscar.png';s.render.resolution_x=1440;s.render.resolution_y=1120;cam.data.ortho_scale=3.12;prop.hide_render=True;prop.hide_viewport=True
b.context.preferences.filepaths.save_version=0
prop.hide_viewport=False;prop.hide_render=False
s.collection.children.unlink(prop)
b.ops.wm.save_as_mainfile(filepath=out+'Oscar.blend')
s.collection.children.link(prop)
def render(n):
 s.render.filepath=out+n+'.png';b.ops.render.render(write_still=True)
prop.hide_render=True;s.render.resolution_x=640;s.render.resolution_y=700
for f in range(1,10):
 s.frame_set(f);frame([0,0,-.15,-.14,-.25,.02,-.31,0,-.12,-.08][f],.93,2.2);render(str(f))
prop.hide_viewport=False;prop.hide_render=False;body.hide_render=True;frame(1.65,.68,1.62);render('prop')
s.collection.children.unlink(body)
b.data.objects.remove(rig,do_unlink=True)
s.timeline_markers.clear()
s.frame_set(1);s.frame_end=1;s.render.filepath='//Feder.png'
b.ops.wm.save_as_mainfile(filepath=out+'Feder.blend')
