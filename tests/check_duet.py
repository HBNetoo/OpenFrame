"""Run in Blender on the standard Duet output."""
import bpy
scene=bpy.context.scene
assert scene.frame_end==180
for frame,camera in [(1,'Portrait'),(42,'Portrait'),(43,'Wide'),(124,'Wide'),
                     (125,'Orbit'),(154,'Orbit'),(155,'Two shot')]:
    scene.frame_set(frame)
    assert scene.camera.name==camera,(frame, scene.camera.name)
a,b=scene.objects['Mouth'],scene.objects['Pip Mouth']
for start,end,speaker in [(6,37,0),(46,70,1),(78,120,0),(130,155,1)]:
    peaks=[0.,0.]
    for i in range(start,end+1):
        scene.frame_set(i)
        for idx, obj in enumerate([a,b]):
            peaks[idx]=max(peaks[idx],obj.scale.z)
    assert peaks[speaker]>3 and peaks[1-speaker]<1.01, peaks
scene.frame_set(180)
assert max(a.scale.z,b.scale.z)<1.01
print('Four cuts / alternating dialogue passed')
