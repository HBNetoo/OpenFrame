"""Run inside Blender. Owns only the output folder and the in-memory scene."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
import wave
import bpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from timeline import load, energy, frame


def audio(source, folder):
    target = folder/'dialogue.wav'
    if source.lower().endswith('.wav'):
        with wave.open(source,'rb') as w:
            if w.getsampwidth() == 2 and w.getnchannels() == 1:
                shutil.copyfile(source, target)
                return target
    subprocess.run(['ffmpeg','-v','error','-y','-i',source,'-vn','-ac','1',
                    '-ar','24000','-c:a','pcm_s16le',str(target)], check=True)
    return target


def animate(s, plan, wav):
    fps, n = plan['fps'], plan['count']
    s.frame_start, s.frame_end = 1,n
    s.render.fps, s.render.fps_base = fps,1
    s.render.resolution_x, s.render.resolution_y = plan['size']
    s.frame_set(1)
    if plan.get('shots'):
        for marker in list(s.timeline_markers):
            if marker.camera:
                s.timeline_markers.remove(marker)
        for i, shot in enumerate(plan['shots']):
            camera = s.objects[shot['camera']]
            if camera.type != 'CAMERA':
                raise ValueError(f'{camera.name} must be a camera')
            marker = s.timeline_markers.new(shot.get('name', camera.name),frame=shot['frame'])
            marker.camera = camera
            if not i:
                s.camera = camera
    if not s.camera and not plan.get('blend'):
        s.camera = s.objects['Portrait']
    if not s.camera:
        raise ValueError('Provide a scene camera or shots')
    for t in plan.get('tracks',[]):
        obj = s.objects[t['object']]
        axis = 'XYZ'.index(t['axis'])
        degrees = t['property']=='rotation_degrees'
        if degrees and obj.rotation_mode in ('QUATERNION','AXIS_ANGLE'):
            raise ValueError(f'Use an Euler rotation mode on {obj.name}')
        prop = 'rotation_euler' if degrees else t['property']
        for sec, value in t['keys']:
            getattr(obj,prop)[axis] = math.radians(value) if degrees else value
            obj.keyframe_insert(data_path=prop,index=axis,frame=frame(sec,fps))
    if wav:
        levels = energy(wav,fps,n)
        editor = s.sequence_editor_create()
        strips = editor.strips if hasattr(editor,'strips') else editor.sequences
        for strip in list(strips):
            if strip.type == 'SOUND' and strip.name == 'OpenFrame voice':
                strips.remove(strip)
        ch = 1 + max([item.channel for item in strips] or [0])
        strips.new_sound('OpenFrame voice',str(wav),ch,1)
        for t in plan.get('mouths',[]):
            o = s.objects[t['object']]
            idx = 'XYZ'.index(t['axis'])
            base = o.scale[idx]
            gate = bytearray([int('cues' not in t)]) * n
            for cue in t.get('cues',[]):
                start,end,_ = plan['lines'][cue-1]
                for i in range(round(start*fps), min(n,round(end*fps))):
                    gate[i]=1
            for i,level in enumerate(levels):
                o.scale[idx] = base * (1 + gate[i]*level*t.get('gain',4))
                o.keyframe_insert(data_path='scale', index=idx, frame=i+1)
    for i, (a,b,words) in enumerate(plan['lines'],1):
        s.timeline_markers.new(f'{i:03d} '+words.replace('\n',' '),frame=frame(a,fps))
    s.frame_set(1)


def setup(s, args):
    r=s.render
    r.engine='CYCLES'
    r.use_sequencer=False
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.resolution_percentage=args.scale
    r.use_border=False
    r.use_multiview=False
    r.use_persistent_data=True
    r.use_file_extension=True
    r.filepath='//frames/'
    c=s.cycles
    c.samples=args.samples
    c.max_bounces=args.bounces
    c.use_denoising=args.denoise
    c.use_adaptive_sampling=False
    c.device='CPU'
    if args.optix:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == 'OPTIX'
        if not any(d.use for d in prefs.devices):
            raise RuntimeError('No OptiX device available. Try CPU.')
        c.device='GPU'


def build(args, folder, plan):
    if plan.get('blend'):
        bpy.ops.wm.open_mainfile(filepath=plan['blend'], use_scripts=False)
    else:
        import mascot
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mascot.build(bpy.context.scene,plan['fps'],plan['count'])
        if plan.get('stage') == 'duet':
            mascot.duet(bpy.context.scene,plan['fps'])
    s=bpy.context.scene
    wav=audio(plan['audio'],folder) if plan.get('audio') else None
    animate(s,plan,wav)
    setup(s,args)
    if not plan.get('blend'):
        bpy.ops.object.select_all(action='DESELECT')
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    view = area.spaces.active
                    view.region_3d.view_perspective = 'CAMERA'
                    view.region_3d.view_camera_zoom = 7
                    view.overlay.show_overlays = False
                    view.shading.color_type = 'MATERIAL'
    if plan.get('captions'):
        shutil.copyfile(plan['captions'],folder/'captions.srt')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'scene.blend'),relative_remap=True)
    return s


def checksum(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('plan',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--scale',type=int,default=50)
    p.add_argument('--samples',type=int,default=8)
    p.add_argument('--bounces',type=int,default=4)
    p.add_argument('--optix',action='store_true')
    p.add_argument('--denoise',action='store_true')
    p.add_argument('--render',action='store_true')
    p.add_argument('--export',action='store_true',help='Export MP4 after a complete render')
    p.add_argument('--allow-pause',action='store_true',help='Check parent directory for .pause between frames')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--range',nargs=2,type=int,metavar=('FIRST','LAST'))
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    plan=load(args.plan)
    first,last=args.range or [1,plan['count']]
    if not 1<=first<=last<=plan['count'] or not 1<=args.scale<=100 or args.samples<1 or args.bounces<0:
        p.error('Check frame range, resolution scale, samples and bounces')
    folder=args.output.resolve()
    meta=folder/'openframe.json'
    fingerprint=hashlib.sha256()
    for src in [args.plan,Path(__file__), ROOT/'mascot.py',ROOT/'timeline.py'] + [
            Path(plan[x]) for x in ['audio','captions','blend'] if plan.get(x)]:
        fingerprint.update(checksum(src).encode('ascii'))
    signature=dict(fps=plan['fps'],count=plan['count'],sha256=fingerprint.hexdigest(),
                   samples=args.samples,scale=args.scale,bounces=args.bounces,
                   optix=args.optix,denoise=args.denoise,version=bpy.app.version_string,
                   audio=bool(plan.get('audio')), captions=bool(plan.get('captions')))
    if args.resume:
        if not meta.exists() or json.loads(meta.read_text())!=signature:
            p.error('Cannot resume different inputs or settings. Choose a new output folder.')
        for name, digest in json.loads((folder/'built.json').read_text()).items():
            if checksum(folder/name) != digest:
                p.error(f'{name} changed after build. Start a fresh render to avoid mixed frames.')
        bpy.ops.wm.open_mainfile(filepath=str(folder/'scene.blend'),use_scripts=False)
        s=bpy.context.scene
        setup(s,args)
    else:
        folder.mkdir(parents=True,exist_ok=True)
        if any(folder.iterdir()):
            p.error('Output must be empty. Use --resume for an unchanged job.')
        (folder/'frames').mkdir()
        s=build(args,folder,plan)
        built = {item.name:checksum(item) for item in folder.iterdir() if item.is_file()}
        (folder/'built.json').write_text(json.dumps(built,indent=2))
        meta.write_text(json.dumps(signature,indent=2))
    if args.render:
        for i in range(first,last+1):
            target=folder/'frames'/f'{i:06d}.png'
            if args.resume and target.is_file() and target.stat().st_size:
                continue
            if args.allow_pause and (folder.parent/'.pause').exists():
                print('OpenFrame paused',flush=True)
                return
            tmp=target.with_suffix('.partial.png')
            s.frame_set(i)
            s.render.filepath=str(tmp)
            before=time.monotonic()
            result=bpy.ops.render.render(write_still=True)
            if 'FINISHED' not in result:
                raise RuntimeError(f'Render stopped at frame {i}')
            os.replace(tmp,target)
            print(f'OpenFrame {i}/{last}  {time.monotonic()-before:.2f}s',flush=True)
    if args.export:
        from encode import encode
        encode(folder)
        if plan.get('captions'):
            encode(folder, burn=True)
    print('OpenFrame OK:',folder,flush=True)


if __name__=='__main__':
    main()
