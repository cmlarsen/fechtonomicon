"""Turns the parts of sewn.py into Blender meshes bound to the rig."""
import bpy,math
import numpy as np
import sewn
MATS={}
def cloth(name):      # only a name: the app has the cloth and the colours (stage/outfit/person.gd)
    if name not in MATS: MATS[name]=bpy.data.materials.new('sewn '+name)
    return MATS[name]
def sew(names,P,F,U,W,J,rig,mask=None):
    parts=[]; z=P[:,2]; leg=np.array([sum(v for k,v in w.items() if k[:4] in('thig','shin','foot')) for w in W]); arm=np.array([sum(v for k,v in w.items() if k[:4] in('uppe','fore','wris','hand')) for w in W]); head=np.array([w.get('head',0) for w in W]); shirt=sewn.second_skin('shirt',P,F,W,U,(z>1.02)&(z<np.where(np.hypot(P[:,0],P[:,1])<.085,1.535,1.60))&(head<.5)|(np.abs(P[:,0])>.2)&(z>.9)&(leg<.01),.006,14,'shirt')
    if 'shirt' in names: parts+=shirt+sewn.collar(P[(z>1.47)&(z<1.58)&(np.hypot(P[:,0],P[:,1])<.085)])
    if 'stockings' in names: parts+=sewn.second_skin('stockings',P,F,W,U,(z<.56)&(z>.095)&(leg>.5),.0035,3,'stockings')
    if 'plunder' in names: parts+=sewn.plunder(P[arm<.02],J)
    if 'braces' in names: s=shirt[0]; parts+=sewn.braces(s['V'],s['F'],s['W'])
    if 'jacket' in names: parts+=sewn.jacket(P[(arm<.5)&(head<.9)],{s:P[np.array([sum(v for k,v in w.items() if k in('upper_arm'+s,'forearm'+s,'wrist'+s)) for w in W])>.6] for s in('.L','.R')},J)
    if 'mask' in names: parts+=mask[0]
    out=[]
    for p in parts:
        me=bpy.data.meshes.new(p['name']); me.from_pydata([tuple(map(float,v)) for v in p['V']],[],p['F']); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array([c for l in p['loops'] for c in l] if p['UV'] is None else [p['UV'][i] for f in p['F'] for i in f],float).ravel()); me.polygons.foreach_set('use_smooth',[p['name']!='x']*len(p['F']))
        for n in p['mats']: me.materials.append(cloth(n))
        me.polygons.foreach_set('material_index',p['M']); me.update(); o=bpy.data.objects.new(p['name'],me); bpy.context.scene.collection.objects.link(o); G={}
        for i,w in enumerate(p['W']):
            big=sorted(w.items(),key=lambda k:-k[1])[:4]; t=sum(v for _,v in big)
            for b,v in big:
                if v>.001: (G.get(b) or G.setdefault(b,o.vertex_groups.new(name=b))).add([i],v/t,'REPLACE')
        if p.get('weld') or p['name'] in('plunder','band'):
            bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.00005); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
            out_=sum(f.normal.x*(f.center.x-math.copysign(.1,f.center.x))+f.normal.y*f.center.y for f in me.polygons)      # Blender's guess at the outside of an open tube is a coin toss
            if out_<0: me.flip_normals()
        o.modifiers.new('rig','ARMATURE').object=rig; o.parent=rig; out.append(o); print('SEWN',p['name'],'tris',sum(len(f)-2 for f in p['F']))
    return out
