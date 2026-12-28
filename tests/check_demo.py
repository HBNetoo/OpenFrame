"""Run in Blender on a freshly compiled bundled demo."""
import bpy

s=bpy.context.scene
assert (s.frame_start,s.frame_end,s.render.fps)==(1,162,30)
assert len(s.timeline_markers)==5
assert s.sequence_editor is not None
for i,name in [(1,'Portrait'),(63,'Portrait'),(64,'Wide'),(123,'Wide'),(124,'Orbit')]:
    s.frame_set(i)
    assert s.camera.name==name, (i,s.camera.name)
scales=[]
for i in range(1,163):
    s.frame_set(i)
    scales.append(s.objects['Mouth'].scale.z)
assert max(scales)>4
assert max(scales[:10]+scales[61:77]+scales[125:])<1.01
print('OpenFrame camera and mouth checks passed')
