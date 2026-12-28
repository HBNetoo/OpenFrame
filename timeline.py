"""File formats and timebase shared by the CLI and Blender. No external packages."""
import json
import math
import re
import wave
import sys
from array import array
from pathlib import Path


def frame(seconds, fps):
    """One-based, nearest frame, ties forward."""
    return 1 + math.floor(seconds * fps + .5)


def captions(path):
    if not path:
        return []
    items = []
    clock = r'(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})'

    def seconds(fields):
        h, m, s, ms = map(int, fields)
        return h * 3600 + m * 60 + s + ms / 1000

    for block in re.split(r'\n[ \t]*\n+', path.read_text(encoding='utf-8-sig').strip()):
        lines = block.splitlines()
        match = len(lines) >= 3 and re.fullmatch(
            clock + r'\s+-->\s+' + clock, lines[1].strip())
        if not match or not lines[0].strip().isdigit():
            raise ValueError(f'Bad SRT block {len(items)+1}')
        a, b = seconds(match.groups()[:4]), seconds(match.groups()[4:])
        if not a < b or (items and a < items[-1][1]):
            raise ValueError(f'Overlapping or empty SRT cue {lines[0]}')
        items.append((a, b, '\n'.join(lines[2:])))
    return items


def energy(path, fps, count):
    """Mono PCM16 RMS per frame with a robust reference level and brief smoothing."""
    with wave.open(str(path), 'rb') as w:
        if (w.getnchannels(), w.getsampwidth()) != (1, 2):
            raise ValueError('Expected mono 16-bit PCM WAV')
        rate = w.getframerate()
        samples = array('h', w.readframes(w.getnframes()))
    if sys.byteorder == 'big':
        samples.byteswap()
    if abs(len(samples) / rate - count / fps) > 1.1 / fps:
        raise ValueError('Audio duration differs by over one frame. Check duration.')
    rms = []
    for i in range(count):
        part = samples[i*rate//fps:(i+1)*rate//fps]
        rms.append(math.sqrt(sum(x*x for x in part) / max(1, len(part))))
    active = sorted(x for x in rms if x > 50)
    ref = active[int(.95 * len(active))] if active else 1
    values = [0] + [min(1, (max(0, x-50)/ref)**.62) for x in rms] + [0]
    return [.14*a + .72*b + .14*c for a, b, c in zip(values, values[1:], values[2:])]


def load(filename):
    path = Path(filename).resolve()
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if data.get('stage','solo') not in ('solo','duet') or ('stage' in data and data.get('blend')):
        raise ValueError('Choose a built-in stage or an external blend, never both')
    allowed = {'stage','fps','duration','size','audio','captions','blend','shots','tracks','mouths'}
    if set(data) - allowed:
        raise ValueError(f'Unknown fields: {set(data)-allowed}')
    fps, duration = data['fps'], data['duration']
    if type(fps) is not int or not 1 <= fps <= 120 or not 0 < duration <= 3600:
        raise ValueError('Use integer fps 1–120, duration 0–3600 seconds')
    n = math.ceil(fps * duration - 1e-8)
    data['count'] = n
    width, height = data['size']
    if not all(type(v) is int and 16 <= v <= 8192 and not v % 2 for v in (width,height)):
        raise ValueError('Size must be two even dimensions from 16 to 8192')
    for name in ['audio','captions','blend']:
        if data.get(name):
            file = (path.parent / data[name]).resolve()
            if not file.is_file():
                raise FileNotFoundError(file)
            data[name] = str(file)
    data['lines'] = captions(Path(data['captions']) if data.get('captions') else None)
    if data['lines'] and data['lines'][-1][1] > n/fps + .001:
        raise ValueError('SRT exceeds the timeline')
    shots = data.get('shots', [])
    prev = 0
    for shot in shots:
        at = frame(shot['at'],fps)
        if not prev < at <= n or (not prev and shot['at'] != 0) or not shot['camera']:
            raise ValueError('Shots must start at zero and advance by at least one frame')
        shot['frame'] = at
        prev = at
    taken = set()
    for kind in ('tracks','mouths'):
        for t in data.get(kind,[]):
            key = (t['object'], t.get('property','scale'), t['axis'])
            if key in taken or key[2] not in ('X','Y','Z'):
                raise ValueError(f'Duplicate or invalid track {key}')
            taken.add(key)
            if kind == 'mouths':
                if not data.get('audio') or not 0 < t.get('gain',4) <= 100 or 'property' in t:
                    raise ValueError('Mouths need audio and positive gain. They control scale.')
                for cue in t.get('cues',[]):
                    if type(cue) is not int or not 1 <= cue <= len(data['lines']):
                        raise ValueError(f'Invalid cue number {cue}')
            else:
                if t['property'] not in ('location','rotation_degrees','scale') or not t['keys']:
                    raise ValueError('Unsupported track or empty keys')
                prev = 0
                for sec, val in t['keys']:
                    at = frame(sec,fps)
                    if not (0 <= sec < duration and prev < at <= n and math.isfinite(val)):
                        raise ValueError(f'Check key times and values for {key}')
                    prev = at
    return data
