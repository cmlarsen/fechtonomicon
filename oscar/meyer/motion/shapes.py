"""blender -b --factory-startup -P shapes.py : the shape of every part of Oscar and the sword in the frame of its bone, for clash.py. Writes shapes.json."""
import bpy,json,os,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); MEY=os.path.dirname(HERE); sys.path.insert(0,MEY); sys.dont_write_bytecode=True
src=open(MEY+'/build.py').read(); cut=src.index("Ts={'Rest':target(REST,False)}")
sys.argv=['blender','--','set:meyer2','just:Schluessel','fast']; g={'__file__':MEY+'/build.py','__name__':'oscar'}; exec(compile(src[:cut],'build.py','exec'),g)
OUT=os.path.join(os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work')),'..','shapes.json'); out={}
D=g['D']['Schluessel']; T=g['target'](D); g['setpose'](T); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); rig=g['rig']
for o in [*g['cO'].objects,*g['cF'].objects]:
    if o.type!='MESH': continue
    bone=o.parent_bone or ('hand.'+o.name[-1] if 'hand' in o.name else ''); e=o.evaluated_get(dg); me=e.to_mesh(); V=np.array([e.matrix_world@v.co for v in me.vertices]); m=np.linalg.inv(np.array(rig.pose.bones[bone].matrix)) if bone else np.eye(4); q=V@m[:3,:3].T+m[:3,3]
    out[o.name]=dict(bone=bone,v=q.round(5).tolist()); print('SHAPE',o.name,bone,len(q),q.min(0).round(3),q.max(0).round(3)); e.to_mesh_clear()
json.dump(out,open(OUT,'w'))
