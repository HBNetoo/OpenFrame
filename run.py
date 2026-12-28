"""Batch front end. Each plan gets an independent Blender process and directory."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

from timeline import load
from encode import encode


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plans', nargs='+', type=Path)
    p.add_argument('-o','--output', type=Path, default=Path('build'))
    p.add_argument('--blender',default='blender')
    p.add_argument('--render',action='store_true',help='Render all PNGs and export MP4')
    p.add_argument('--resume',action='store_true',help='Reuse existing jobs, start missing ones')
    p.add_argument('--optix',action='store_true')
    p.add_argument('--denoise',action='store_true')
    p.add_argument('--soften-noise',action='store_true')
    p.add_argument('--samples',type=int,default=8)
    p.add_argument('--bounces',type=int,default=4)
    p.add_argument('--scale',type=int,default=50)
    a=p.parse_args()
    if not shutil.which(a.blender):
        p.error('Blender not found. Set --blender to the executable path.')
    if len({x.stem.casefold() for x in a.plans})!=len(a.plans):
        p.error('Each JSON needs a distinct filename')
    jobs=[]
    for path in a.plans:
        plan=load(path)
        if (a.render or (plan.get('audio') and not plan['audio'].lower().endswith('.wav'))) and not shutil.which('ffmpeg'):
            p.error('Add ffmpeg to PATH first')
        dest=a.output.resolve()/path.stem
        if dest.exists() and any(dest.iterdir()) and not (a.resume and (dest/'openframe.json').is_file()):
            p.error(f'Existing output {dest}. Use --resume or another -o folder.')
        jobs.append((path.resolve(),dest,plan))
    for path,dest,plan in jobs:
        cmd=[a.blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code',
             '1','-P',str(Path(__file__).resolve().with_name('openframe.py')),
             '--',str(path),str(dest),'--samples',str(a.samples),'--scale',str(a.scale),
             '--bounces',str(a.bounces)]
        if a.resume and (dest/'openframe.json').is_file():
            cmd.append('--resume')
        for flag in ['optix','denoise','render']:
            if getattr(a,flag):
                cmd.append('--'+flag)
        print('Building',path.name,flush=True)
        subprocess.run(cmd,check=True)
        if a.render:
            encode(dest,False,a.soften_noise)
            if plan.get('captions'):
                encode(dest,True,a.soften_noise)


if __name__=='__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        sys.exit(f'OpenFrame stopped: {exc}')
