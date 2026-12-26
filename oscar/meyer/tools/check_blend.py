import bpy
r=bpy.data.objects['Oscar rig']; print('FILE', r.animation_data.action.name, [(m.name,m.frame) for m in bpy.context.scene.timeline_markers], len(r.data.bones), [a.name for a in bpy.data.actions], sum(b.name.split('.')[0] in('thumb','index','middle','ring','little') for b in r.data.bones))
# moving the sword must carry both hands
bpy.context.scene.frame_set(2); pb=r.pose.bones; a=[pb['hand.'+s].matrix.translation.copy() for s in'RL']; pb['feder'].location.z+=.03; bpy.context.view_layer.update(); print('FOLLOW',[round((pb['hand.'+s].matrix.translation-x).length*1000,1) for s,x in zip('RL',a)])
