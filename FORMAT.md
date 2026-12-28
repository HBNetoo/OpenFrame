# OpenFrame 0.2 • Shot plan reference

A plan is UTF-8 JSON. Times are seconds relative to frame 1. The end is exclusive. A 2 second plan at 30 fps produces 60 frames. Cuts use nearest-frame rounding with ties forward. Tick positions are stored as frame numbers in Blender.

## Smallest working example

```json
{"fps":30,"duration":2,"size":[540,960]}
```

This uses the procedural mascot and the Portrait camera. With an external scene, an example plan for two distinct speakers is shown below. Supply your own scene, audio and SubRip file. The named cameras and simple mouth objects must exist in that scene.

```json
{
  "fps":30, "duration":6, "size":[1080,1920],
  "blend":"stage.blend", "audio":"dialogue.mp3", "captions":"en.srt",
  "shots":[
    {"at":0,"camera":"Close","name":"Question"},
    {"at":2.5,"camera":"Wide","name":"Reply"}
  ],
  "mouths":[
    {"object":"Mouth.A","axis":"Z","gain":3,"cues":[1]},
    {"object":"Mouth.B","axis":"Z","gain":4,"cues":[3]}
  ],
  "tracks":[
    {"object":"Head.B","property":"rotation_degrees","axis":"X",
     "keys":[[0,0],[2.6,0],[2.95,9],[3.2,0]]}
  ]
}
```

Cue 2 is offscreen in this example. The positions in the SRT file, starting at 1, determine cue numbers. The decoder reads UTF-8 SRT with numeric IDs, non-overlapping timestamp ranges and blank-line separators. Use a comma or dot before milliseconds. Keep all cues inside the episode and leave room for line wrapping. Timestamps can differ from a rendered onset by up to one frame.

## Fields

| Key | Meaning |
|---|---|
| fps | Integer 1–120. |
| size | Two even pixel dimensions, 16–8192 each, before scale. |
| duration | More than zero and up to 3600 seconds. Prefer short clips for memory use. |
| stage | Optional built-in scene, `solo` (default) or `duet`. Omit when using `blend`. See [duet.json](demo/duet.json). |
| blend | Optional path to a trusted base. Uses the active scene. Existing camera bindings are cleared only when the plan supplies shots. |
| audio | Optional voice track. Mono 16-bit PCM WAV is native. Other media such as MP3 needs a local FFmpeg executable. |
| captions | Optional path to SRT. Adds markers and enables the burned-in MP4. |
| shots | Ordered cuts beginning at zero. Each camera is an existing Blender object. Animate its transforms with tracks. |
| tracks | One track per object, property and local axis. Use X, Y or Z. Use location in scene units, rotation_degrees for Euler objects or scale. Supply increasing [time, absolute value] pairs before the end. Blender interpolates the keys. |
| mouths | One object and scale axis per mouth. Closed rest pose is the scale at frame 1. Active scale equals rest × (1 + gain × normalized energy). Default gain is 4. Omitting cues activates all speech. An empty list keeps the mouth closed. |

Targets should be editable objects with unused channels. Existing keys on the same channel may influence interpolation. No automatic retiming or removal of pre-existing animation, constraints, drivers or compositor effects. In the output copy, a new voice strip replaces a previous sound strip named `OpenFrame voice`. Other sound strips remain. Existing compositors may write files. Inspect sources and use only trusted local projects. The supplied voice is the only audio used by the FFmpeg export.

## Testing and isolated frame checks

```sh
python -m unittest discover -s tests -v
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P openframe.py -- demo/scene.json build/check --render --scale 10 --samples 1 --range 1 2
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P openframe.py -- demo/scene.json build/check --render --scale 10 --samples 1 --range 1 3 --resume
blender -b --disable-autoexec build/check/scene.blend --python-exit-code 1 -P tests/check_demo.py
```

The second render should produce only frame 3. The integration test checks 162 frames, three camera bindings, two caption markers, a sound strip and mouth movement. Use a new output folder when changing inputs or render settings. Resume skips nonempty completed images. Move a corrupt PNG out of the frames directory before resuming. Once all frames are present, run `python encode.py build/check --burn` to encode captions. Repeat without --burn for a clean MP4.

## Install and test the packaged sidebar

Run these commands in a temporary shell with Blender and FFmpeg in PATH. They create an isolated profile and a new test folder. The test installs and disables the add-on in that profile.

```sh
export BLENDER_USER_SCRIPTS="$(mktemp -d)"
export BLENDER_USER_CONFIG="$(mktemp -d)"
out="$(mktemp -d)"
python3 package_addon.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tests/check_addon.py -- build/OpenFrame-0.2.0-Blender.zip "$out/test"
blender -b --disable-autoexec "$out/test/new demo/output/scene.blend" --python-exit-code 1 -P tests/check_duet.py
```

The test pauses and resumes a small CPU render, checks both exports and builds a second job with assigned voices. The second script checks the camera cuts and mouth animation inside the generated scene.

## Scope of verification

The Duet release video used 40% resolution, 12 samples, direct lighting and FFmpeg smoothing. The original Solo preview used Blender 4.3.2 on Linux, CPU, 6 samples, zero indirect bounces, 30% resolution and the FFmpeg smoothing option. It is a smoke test, not a performance comparison. OptiX and native denoising are optional and hardware-dependent. Measure your own shots and watch for shimmer, mouth shape and motion blur before a long batch.
