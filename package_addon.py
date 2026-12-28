"""Package a clean Blender add-on from the public release tree."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
FILES = ('__init__.py', 'panel.py', 'jobs.py', 'openframe.py', 'timeline.py',
         'encode.py', 'mascot.py', 'run.py', 'LICENSE','README.md','LEIA-ME.md',
         'FORMAT.md','demo/voice.wav','demo/voice.srt','demo/scene.json',
         'demo/duet.wav','demo/duet.srt','demo/duet.json','CONTRIBUTING.md',
         'docs/preview.gif','Demo-Windows.bat','Render-Windows.bat',
         'tests/check_demo.py','tests/test_timeline.py','tests/check_addon.py',
         'tests/check_duet.py','package_addon.py')


def build():
    out = ROOT/'build'/'OpenFrame-0.2.0-Blender.zip'
    out.parent.mkdir(exist_ok=True)
    with ZipFile(out, 'w', ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT/name, 'openframe_studio/'+name)
    return out


if __name__ == '__main__':
    print(build())
