"""Prepare independent Blender jobs. Never write into an input scene."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import wave

from .timeline import load, captions

ROOT = Path(__file__).resolve().parent


def dialogue(path):
    return captions(Path(path)) if path else []


def wav_length(path):
    with wave.open(str(path), 'rb') as w:
        return w.getnframes() / w.getframerate()


def plan_for(cfg, resolve):
    if cfg.source != 'CUSTOM':
        return ROOT / 'demo' / ('duet.json' if cfg.source == 'DUET' else 'scene.json')
    return Path(resolve(cfg.plan)) if cfg.plan else None


def custom_plan(cfg, resolve):
    if not cfg.blend or not cfg.voice:
        raise ValueError('Choose a saved Blender scene and WAV file.')
    wav = Path(resolve(cfg.voice))
    if wav.suffix.lower() != '.wav':
        raise ValueError('Use a PCM WAV for automatic duration. MP3 is supported in JSON mode.')
    try:
        length = wav_length(wav)
    except (wave.Error, EOFError) as exc:
        raise ValueError('Use an uncompressed 16-bit PCM WAV file.') from exc
    plan = dict(blend=resolve(cfg.blend), audio=str(wav), duration=length,
                fps=cfg.fps, size=[cfg.width, cfg.height], mouths=[])
    if cfg.srt:
        plan['captions'] = resolve(cfg.srt)
        cues = dialogue(plan['captions'])
        if [(a,b,w) for a,b,w in cues] != [tuple(json.loads(row.cue)) for row in cfg.lines]:
            raise ValueError('Click Read cues to refresh the SRT, then assign speakers.')
    elif cfg.second:
        raise ValueError('Two speakers need an SRT file.')
    for who, name, axis, gain in [('A', cfg.mouth_a, cfg.axis_a, cfg.gain_a),
                                  ('B', cfg.mouth_b, cfg.axis_b, cfg.gain_b)]:
        if who == 'B' and not cfg.second:
            continue
        if not name.strip():
            raise ValueError('Choose a mouth object for speaker ' + who)
        if who == 'B' and name == cfg.mouth_a:
            raise ValueError('Use a different mouth for each speaker.')
        mouth = dict(object=name, axis=axis, gain=gain)
        if cfg.srt:
            mouth['cues'] = [i for i,row in enumerate(cfg.lines,1) if row.speaker == who]
            if who == 'A' and not cfg.second and any(row.speaker=='B' for row in cfg.lines):
                raise ValueError('Enable B or reassign the lines marked B.')
        plan['mouths'].append(mouth)
    return plan


def prepare(cfg, resolve, binary, mode):
    if not cfg.output:
        raise ValueError('Choose a new job folder.')
    job = Path(resolve(cfg.output))
    if job.exists() and not job.is_dir():
        raise ValueError('Output must be a directory.')
    out = job / 'output'
    resume = mode == 'RESUME'
    if resume and not (out/'openframe.json').is_file():
        raise ValueError('Select the job folder containing output/openframe.json.')
    if not resume and job.exists() and any(job.iterdir()):
        raise ValueError('Choose an empty folder or use Resume for the same job.')
    if mode != 'BUILD' and not shutil.which('ffmpeg'):
        raise ValueError('Install FFmpeg in PATH and restart Blender to export MP4.')
    if cfg.source == 'SCENE':
        raw = custom_plan(cfg, resolve)
        plan = job/'dialogue.json'
        content = json.dumps(raw, ensure_ascii=False, indent=2)
        if resume:
            if plan.read_text(encoding='utf-8') != content:
                raise ValueError('Dialogue settings changed. Use the original settings or a new job.')
        else:
            # Validate before reserving a directory.
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                test = Path(tmp)/'plan.json'
                test.write_text(content, encoding='utf-8')
                load(test)
            job.mkdir(parents=True, exist_ok=True)
            with plan.open('x', encoding='utf-8') as f:
                f.write(content)
    else:
        plan = plan_for(cfg, resolve)
        if not plan or not plan.is_file():
            raise ValueError('Choose a JSON shot plan.')
    parsed = load(plan)
    job.mkdir(parents=True,exist_ok=True)
    cmd = [binary, '-b', '--factory-startup', '--disable-autoexec', '--python-exit-code',
           '1', '-P', str(ROOT/'openframe.py'), '--', str(plan), str(out),
           '--scale', str(cfg.scale), '--samples', str(cfg.samples), '--bounces', str(cfg.bounces)]
    if cfg.gpu:
        cmd.append('--optix')
    if cfg.denoise:
        cmd.append('--denoise')
    if mode != 'BUILD':
        cmd.extend(['--render','--export','--allow-pause'])
    if resume:
        cmd.append('--resume')
    return job, cmd, parsed['count']


def launch(job, cmd):
    # Refuse simultaneous writers, including a second Blender window.
    lock = job/'.openframe-lock'
    with lock.open('x') as f:
        f.write(str(os.getpid()))
    try:
        (job/'.pause').unlink(missing_ok=True)
        with (job/'render.log').open('wb') as log:
            return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, cwd=str(job),
                                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except Exception:
        lock.unlink(missing_ok=True)
        raise
