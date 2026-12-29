"""Check a dialogue revision in Blender. See TRY-DUET.md for usage."""
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile

import bpy

HERE = Path(__file__).resolve().parent


def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def inspect_scene(path, edited):
    bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    scene = bpy.context.scene
    require((scene.frame_start, scene.frame_end, scene.render.fps) == (1, 180, 30),
            "Expected frames 1–180 at 30 fps")
    seq = scene.sequence_editor
    strips = seq.strips if hasattr(seq, "strips") else seq.sequences
    voice = [s for s in strips if s.type == "SOUND" and s.name == "OpenFrame voice"]
    require(len(voice) == 1 and voice[0].frame_start == 1 and
            Path(bpy.path.abspath(voice[0].sound.filepath)).is_file(), "Missing or shifted voice")
    cuts = [(1, "Portrait"), (55 if edited else 43, "Wide"), (125, "Orbit"), (155, "Two shot")]
    mouths = [scene.objects[name] for name in ("Mouth", "Pip Mouth")]
    levels = []
    for i in range(1, 181):
        scene.frame_set(i)
        expected = [name for start, name in cuts if start <= i][-1]
        require(scene.camera.name == expected, f"Expected {expected} at frame {i}")
        levels.append([m.scale.z for m in mouths])
    for start, end, speaker in [(6, 37, 0), (46, 70, 1), (78, 120, 0), (130, 155, 1)]:
        for index in (0, 1):
            peak = max(row[index] for row in levels[start-1:end])
            speaks = index == speaker and not (edited and start == 46)
            require(peak > 3 if speaks else peak < 1.01,
                    f"Unexpected mouth {index+1} activity at frames {start}–{end}")
    return levels


def main():
    require(bpy.app.background and not bpy.data.filepath,
            "Use background mode with factory startup and no blend file.")
    demo = HERE / "demo"
    source = json.loads((demo / "duet.json").read_text(encoding="utf-8"))
    for key in ("audio", "captions"):
        source[key] = str((demo / source[key]).resolve())
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "Duet revisão"
        root.mkdir()
        env = os.environ.copy()
        env["BLENDER_USER_CONFIG"] = str(root / "config")
        env["BLENDER_USER_SCRIPTS"] = str(root / "scripts")
        results = []
        for edited in (False, True):
            if edited:
                source["shots"][1]["at"] = 1.8
                source["mouths"][1]["cues"] = [4]
            path = root / ("revision.json" if edited else "original.json")
            path.write_text(json.dumps(source), encoding="utf-8")
            dest = path.with_suffix("")
            subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--disable-autoexec",
                            "--python-exit-code", "1", "-P", str(HERE / "openframe.py"),
                            "--", str(path), str(dest)], env=env, check=True)
            results.append(inspect_scene(dest / "scene.blend", edited))
        for i, (before, after) in enumerate(zip(*results), 1):
            require(before[0] == after[0], f"Speaker A changed at frame {i}")
            if not 45 <= i <= 71:
                require(before[1] == after[1], f"Speaker B changed outside cue 2 at frame {i}")
        require(results[0][50][1] > 4 and results[1][50][1] < 1.01,
                "Frame 51 should show Pip speaking only in the original")
        # Release the audio handle before Windows removes the temporary files.
        bpy.ops.wm.read_factory_settings(use_empty=True)
    print(f"OpenFrame Duet PASS | {platform.system()} | Blender {bpy.app.version_string}")
    print("180 frames checked twice | Wide 43 -> 55 | cue 2 off | other lines preserved")


if __name__ == "__main__":
    main()
