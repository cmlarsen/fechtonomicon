"""Turns the parts of sewn.py into Blender meshes bound to the rig."""
import bpy,os
import numpy as np
import sewn
CLOTH=os.path.dirname(os.path.abspath(__file__))+'/../../stage/outfit/cloth/'; MATS={}
lin=lambda h:[(lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)]+[1]
def cloth(name,colours):
    if name in MATS: return MATS[name]
    col,tex,rough=colours[name]; m=bpy.data.materials.new('sewn '+name); m.use_nodes=True; t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=lin(col); p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=.7 if name=='stud' else 0
    if name=='wire':
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.dirname(os.path.abspath(__file__))+'/wire.png',check_existing=True); g=t.nodes.new('ShaderNodeMapping'); g.inputs['Scale'].default_value=(30,30,30); u=t.nodes.new('ShaderNodeUVMap'); t.links.new(u.outputs[0],g.inputs[0]); t.links.new(g.outputs[0],i.inputs[0]); t.links.new(i.outputs[0],p.inputs['Base Color']); t.links.new(i.outputs[1],p.inputs['Alpha']); MATS[name]=m; return m
    if not tex: MATS[name]=m; return m
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(CLOTH+tex+'_n.jpg',check_existing=True); i.image.colorspace_settings.name='Non-Color'; g=t.nodes.new('ShaderNodeMapping'); g.inputs['Scale'].default_value=(5,5,5); u=t.nodes.new('ShaderNodeUVMap'); t.links.new(u.outputs[0],g.inputs[0]); t.links.new(g.outputs[0],i.inputs[0]); b=t.nodes.new('ShaderNodeNormalMap'); t.links.new(i.outputs[0],b.inputs['Color']); t.links.new(b.outputs[0],p.inputs['Normal']); MATS[name]=m; return m
def sew(names,P,F,U,W,J,rig,colours,mask=None):
    parts=[]; z=P[:,2]; leg=np.array([sum(v for k,v in w.items() if k[:4] in('thig','shin','foot')) for w in W]); arm=np.array([sum(v for k,v in w.items() if k[:4] in('uppe','fore','wris','hand')) for w in W]); head=np.array([w.get('head',0) for w in W]); shirt=sewn.second_skin('shirt',P,F,W,U,(z>.98)&(z<1.525)&(head<.5)|(np.abs(P[:,0])>.2)&(z>.9)&(leg<.01),.006,14,'shirt')
    if 'shirt' in names: parts+=shirt+sewn.collar(P[(head<.9)&(arm<.02)])
    if 'stockings' in names: parts+=sewn.second_skin('stockings',P,F,W,U,(z<.56)&(z>.095)&(leg>.5),.0035,3,'stockings')
    if 'plunder' in names: parts+=sewn.plunder(P[arm<.02],J)
    if 'braces' in names: s=shirt[0]; parts+=sewn.braces(s['V'],s['F'],s['W'])
    if 'jacket' in names: parts+=sewn.jacket(P[(arm<.5)&(head<.9)],{s:P[np.array([sum(v for k,v in w.items() if k in('upper_arm'+s,'forearm'+s,'wrist'+s)) for w in W])>.6] for s in('.L','.R')},J)
    if 'mask' in names: parts+=mask[0]
    out=[]
    for p in parts:
        me=bpy.data.meshes.new(p['name']); me.from_pydata([tuple(map(float,v)) for v in p['V']],[],p['F']); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array([c for l in p['loops'] for c in l] if p['UV'] is None else [p['UV'][i] for f in p['F'] for i in f],float).ravel()); me.polygons.foreach_set('use_smooth',[p['name']!='x']*len(p['F']))
        for n in p['mats']: me.materials.append(cloth(n,colours))
        me.polygons.foreach_set('material_index',p['M']); me.update(); o=bpy.data.objects.new(p['name'],me); bpy.context.scene.collection.objects.link(o); G={}
        for i,w in enumerate(p['W']):
            big=sorted(w.items(),key=lambda k:-k[1])[:4]; t=sum(v for _,v in big)
            for b,v in big:
                if v>.001: (G.get(b) or G.setdefault(b,o.vertex_groups.new(name=b))).add([i],v/t,'REPLACE')
        if p.get('weld') or p['name'] in('plunder','band'):
            bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.00005); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
        o.modifiers.new('rig','ARMATURE').object=rig; o.parent=rig; out.append(o); print('SEWN',p['name'],'tris',sum(len(f)-2 for f in p['F']))
    return out
