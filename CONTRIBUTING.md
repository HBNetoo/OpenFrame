# Contributing to OpenFrame

## A five-minute check

Build the bundled example using the first command in the [README](README.md). Open the saved scene in Blender. With the camera view active, compare frames 63 and 64, then 123 and 124. The camera should change twice. Play the sound strip and look for two distinct bursts of mouth motion. Please report any mismatch with the exact frame and your Blender version.

## Current priorities

- Reproduce the launchers on Windows with spaces and non-ASCII characters in the path.
- Check camera cuts and sound-strip timing on a second Blender version.
- Test the sidebar at different UI scales and verify the A/B/Off assignments with your own SRT.

Please discuss changes to the JSON format in an issue before writing a large patch. For a bug fix, include a small failing case and the command that now works. Keep independent fixes in separate pull requests. Document changes to controls in English and Portuguese where possible.

## Checks before submitting

Run `python -m unittest discover -s tests -v` from the repository root. For Blender changes, follow the [integration check](FORMAT.md#testing-and-isolated-frame-checks) in a fresh output directory. Report which checks actually ran, the Blender version, OS and device. For speed comparisons, keep the same frame range, resolution and hardware and report both settings.

Use the bundled sample or original media you can redistribute. Remove personal file paths, keys and private dialogue from logs. Keep production renders and private Blender projects out of issues and commits. Submit only work you can distribute under the project license.
