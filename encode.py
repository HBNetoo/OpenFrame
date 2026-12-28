"""Mux an existing OpenFrame PNG sequence with the optional WAV and SRT."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def encode(folder, burn=False, soften_noise=False):
    folder = Path(folder).resolve()
    spec = json.loads((folder/'openframe.json').read_text())
    fps,n = spec['fps'],spec['count']
    for i in range(1,n+1):
        path = folder/'frames'/f'{i:06d}.png'
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f'Missing frame {i}. Resume render before encoding.')
    out = 'captioned.mp4' if burn else 'clean.mp4'
    temp = 'export.partial.mp4'
    cmd = ['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-xerror',
           '-framerate',str(fps),'-start_number','1','-i','frames/%06d.png']
    if spec['audio']:
        cmd += ['-i','dialogue.wav','-c:a','aac','-b:a','160k','-af','apad']
    filters = ['pad=ceil(iw/2)*2:ceil(ih/2)*2']
    if soften_noise:
        filters.append('format=yuv444p,median=radius=1,hqdn3d=7:5:7:5')
    if burn:
        if not spec['captions']:
            raise ValueError('No SRT file configured')
        style = 'Fontname=DejaVu Sans,Fontsize=10,Bold=1,Outline=0.85,Shadow=0,MarginV=32,Alignment=2'
        filters.append(f"subtitles=captions.srt:force_style='{style}'")
    cmd += ['-vf',','.join(filters),'-t',f'{n/fps:.9f}','-c:v','libx264',
            '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',temp]
    subprocess.run(cmd,cwd=folder,check=True)
    (folder/temp).replace(folder/out)
    print('OpenFrame export:',folder/out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder')
    p.add_argument('--burn',action='store_true')
    p.add_argument('--soften-noise',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    encode(a.folder,a.burn,a.soften_noise)
