"""End-to-end test. Run only with an isolated Blender profile as described in FORMAT.md."""
from pathlib import Path
import json
import os
import sys
import time
import bpy

package, root = [Path(a).resolve() for a in sys.argv[sys.argv.index('--')+1:]]
assert os.environ.get('BLENDER_USER_SCRIPTS'), 'Use an isolated test profile'
assert 'openframe_studio' not in bpy.context.preferences.addons
root.mkdir(exist_ok=False,parents=True)
assert bpy.ops.preferences.addon_install(filepath=str(package),enable_on_install=True)=={'FINISHED'}
import openframe_studio as addon
from openframe_studio import panel, jobs

cfg=bpy.context.scene.openframe
assert cfg.source=='DUET' and cfg.scale==30 and 'progress' in bpy.types.UILayout.bl_rna.functions
assert bpy.types.OF_PT_sidebar.bl_category=='OpenFrame'
cfg.quality='FINAL'
assert cfg.scale==100 and cfg.samples==16 and cfg.denoise
cfg.quality='CUSTOM'
cfg.scale=10
cfg.samples=1
cfg.bounces=0
cfg.denoise=False
cfg.output=str(root/'new demo')

def run(mode, pause=False):
    assert bpy.ops.openframe.start(mode=mode)=={'FINISHED'}
    proc,folder,*_=panel.TASK
    if pause:
        end=time.monotonic()+90
        while not (folder/'output/frames/000003.png').exists() and proc.poll() is None:
            assert time.monotonic()<end
            time.sleep(.03)
        assert bpy.ops.openframe.pause()=={'FINISHED'}
    code=proc.wait(timeout=180)
    panel.tick()
    assert code==0, (folder/'render.log').read_text()[-1600:]
    assert not (folder/'.openframe-lock').exists()
    print('Test job:', panel.STATUS)
    return folder/'output'

output=run('RENDER',True)
frames=list((output/'frames').glob('*.png'))
assert 3<=len(frames)<180
stamp=frames[0].stat().st_mtime_ns
run('RESUME')
assert len(list((output/'frames').glob('*.png')))==180
assert frames[0].stat().st_mtime_ns==stamp
for name in ('clean.mp4','captioned.mp4','scene.blend'):
    assert (output/name).stat().st_size>0
assert bpy.context.scene.objects.get('Cube'), 'Current scene replaced'
cfg.source='SCENE'
cfg.blend=str(output/'scene.blend')
cfg.voice=str(jobs.ROOT/'demo/duet.wav')
cfg.srt=str(jobs.ROOT/'demo/duet.srt')
cfg.second=True
assert bpy.ops.openframe.read()=={'FINISHED'}
for i,who in enumerate(['A','B','OFF','B']):
    cfg.lines[i].speaker=who
assert bpy.ops.openframe.read()=={'FINISHED'}
assert [x.speaker for x in cfg.lines]==['A','B','OFF','B']
cfg.output=str(root/'dialogue')
result=run('BUILD')
assert result.joinpath('scene.blend').is_file()
plan=json.loads((result.parent/'dialogue.json').read_text())
assert [m['cues'] for m in plan['mouths']]==[[1],[2,4]]
cfg.gain_a=9
try:
    jobs.prepare(cfg,panel.resolve,bpy.app.binary_path,'RESUME')
except ValueError as exc:
    assert 'changed' in str(exc)
else:
    raise AssertionError('Changed job should not resume')
assert bpy.ops.preferences.addon_disable(module='openframe_studio')=={'FINISHED'}
assert not hasattr(bpy.types.Scene,'openframe')
print('OpenFrame addon test passed')
