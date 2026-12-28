# OpenFrame
**An editable Blender timeline from a shot list, speech and captions.**  
Version 0.1.0 · [Guia em português](LEIA-ME.md) · [Format and tests](FORMAT.md)

The demo builds a small floating robot with articulated arms, a turning head, blinking eyes, an audio-driven display and three camera moves. Everything is local. You can supply a trusted Blender scene instead and address its objects by name. The toolkit works without accounts, paid APIs or a network connection.

![OpenFrame robot demo with three camera angles](docs/preview.gif)

**Try a first edit.** In `demo/scene.json`, change the second shot's `at` value from `2.1` to `2.5`. Rebuild in a fresh output folder. The wide shot now starts at frame 76 instead of 64. To keep the robot silent during the first caption, set the mouth's `cues` to `[2]`.

## Try the demo

On Windows, extract the full folder and double-click **Demo-Windows.bat** to build and open an editable scene. **Render-Windows.bat** produces a small CPU preview and needs FFmpeg in PATH. You can drop one JSON plan onto the render launcher. The launchers look for Blender in PATH and Program Files. These shortcuts are provided for convenience and have not been tested on Windows.

On any platform, run these commands from the folder containing this README. Tested with Blender 4.3.2 on Linux. The first command needs only Blender. The other commands use Python 3.10+ and FFmpeg with libx264, AAC and libass. No pip packages are needed.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P openframe.py -- demo/scene.json build/edit
python run.py demo/scene.json -o build/preview --scale 30 --samples 6 --bounces 0 --render --soften-noise
python run.py demo/scene.json -o build/production --scale 100 --samples 16 --bounces 4 --optix --denoise --render
```

The last command is an optional NVIDIA example. It requires an OptiX-capable Blender installation and a working denoiser. Check a representative shot before committing to a full render. Omit both switches for CPU rendering without Blender denoising. On some systems use `python3` or `py` in place of `python`. Use `--blender "path/to/blender"` with run.py to override discovery.

The CLI creates one folder per plan under the output directory, keyed by filename stem. The direct Blender command uses the exact directory you pass. Each job contains an editable scene.blend, settings and a frames directory. With audio, keep dialogue.wav next to the scene. With rendering, you get clean.mp4 and, when an SRT is provided, captioned.mp4. The exporter replaces those filenames on each successful encode.

## Continue a job or render a batch

Repeat the **exact same render command** with `--resume` appended. Completed PNGs are skipped. A fresh job needs an empty directory. For batches, supply multiple JSON files with different basenames to run.py. Plans run sequentially, one Blender process at a time.

A saved scene can also be edited manually. Save edits as a new source .blend and specify it in a new plan, removing tracks already baked into that file. Use a different output folder. Resume validates the generated project and primary inputs, not external textures or caches. Use packed assets when possible.

## What this release does

- Binds cameras at cut markers and inserts Euler, location or scale keys on named objects.
- Reads a single voice track and drives local mouth scale from speech energy. An SRT cue list selects the speaking character. This simple effect does not recognize phonemes or classify speakers.
- Creates timeline markers and burns captions during export. Markers do not render as text inside the 3D scene.
- Uses Cycles with configurable samples, bounces, scale, denoising and optional OptiX. The optional FFmpeg smoothing pass trades detail for less grain in previews.

The demo is a short technical example. Bring your own art, rigs and acting choices. This release has no text-to-scene generation, bone retargeting, phoneme solver or graphical add-on panel.

## Contributing

See the [contributor guide](CONTRIBUTING.md) for a small test you can run, current priorities and privacy guidelines.

## License

The original code and demo geometry are distributed under [GPL-3.0-or-later](LICENSE). The demo line was synthesized locally using FFmpeg's Flite filter with the SLT voice. No engine or voice model is bundled. The included SubRip text matches the spoken sample. External tools remain separate installations.
