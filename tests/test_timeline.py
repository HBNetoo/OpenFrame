import json
from pathlib import Path
import tempfile
import unittest
from timeline import frame, load, captions, energy

DEMO=Path(__file__).resolve().parents[1]/'demo'/'scene.json'


class TimelineTests(unittest.TestCase):
    def test_demo(self):
        plan=load(DEMO)
        self.assertEqual(plan['count'],162)
        self.assertEqual([s['frame'] for s in plan['shots']],[1,64,124])
        self.assertEqual(len(plan['lines']),2)

    def test_frame(self):
        self.assertEqual(frame(0,24),1)
        self.assertEqual(frame(.5/24,24),2)

    def test_wave(self):
        levels=energy(str(DEMO.with_name('voice.wav')),30,162)
        self.assertEqual(len(levels),162)
        self.assertGreater(max(levels),.8)
        self.assertEqual(sum(levels[-12:]),0)

    def test_srt(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'in.srt'
            f.write_bytes('\ufeff1\r\n00:00:00,100 --> 00:00:01,010\r\na\r\nb\r\n'.encode())
            self.assertEqual(captions(f),[(.1,1.01,'a\nb')])
            f.write_text('1\n00:00:01,000 --> 00:00:00,100\nbad')
            with self.assertRaises(ValueError):
                captions(f)

    def test_invalid_edits(self):
        for change in [
            {'shots':[{'at':.8,'camera':'Wide'}]},
            {'size':[321,640]},
            {'mouths':[{'object':'A','axis':'Z','cues':[3]}]},
            {'tracks':[{'object':'A','axis':'X','property':'location','keys':[[0,1],[.001,0]]}]},
            {'fps':0}
        ]:
            data=json.loads(DEMO.read_text())
            for item in ('audio','captions'):
                data[item]=str(DEMO.parent/data[item])
            with tempfile.TemporaryDirectory() as d:
                path=Path(d)/'scene.json'
                path.write_text(json.dumps({**data,**change}))
                with self.assertRaises(ValueError):
                    load(path)

    def test_incomplete_sequence(self):
        from encode import encode
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'openframe.json').write_text('{"fps":24,"count":5}')
            with self.assertRaisesRegex(ValueError,'Missing frame 1'):
                encode(d)

    def test_audio_length_mismatch(self):
        with self.assertRaisesRegex(ValueError, 'Audio duration'):
            energy(DEMO.with_name('voice.wav'), 30, 120)

    def test_overlapping_captions(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'bad.srt'
            path.write_text('1\n00:00:00,000 --> 00:00:01,500\nFirst\n\n'
                            '2\n00:00:01,400 --> 00:00:02,000\nSecond\n')
            with self.assertRaisesRegex(ValueError, 'Overlapping'):
                captions(path)

    def test_readme_edit(self):
        plan = json.loads(DEMO.read_text())
        plan['shots'][1]['at'] = 2.5
        plan['mouths'][0]['cues'] = [2]
        for key in ('audio', 'captions'):
            plan[key] = str(DEMO.parent / plan[key])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'edited.json'
            path.write_text(json.dumps(plan))
            edited = load(path)
            self.assertEqual(edited['shots'][1]['frame'], 76)
            self.assertEqual(edited['mouths'][0]['cues'], [2])

    def test_duet(self):
        plan=load(DEMO.with_name('duet.json'))
        self.assertEqual(plan['count'],180)
        self.assertEqual([s['frame'] for s in plan['shots']],[1,43,125,155])
        self.assertEqual([m['cues'] for m in plan['mouths']],[[1,3],[2,4]])
        self.assertEqual(len(energy(plan['audio'],30,180)),180)

    def test_invalid_stages(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'bad.json'
            for data in [{'stage':'unknown'},{'stage':'duet','blend':'other.blend'}]:
                path.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError,'stage'):
                    load(path)
