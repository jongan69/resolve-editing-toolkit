# Resolve Editing Toolkit
A portable set of RoadRunners editing tools for DaVinci Resolve. Start with the native presets; use the scripts only for workflows that need them.

| If you want to… | Start here |
|---|---|
| Drag on whole-word captions, then edit words directly in the Inspector | [RR Word Reveal](captions/README.md) |
| Add editable camera moves, utility titles and effects | [Fusion templates](templates/README.md) or the five motion scripts below |
| Build a local Fairlight library | [63 original WAVs](audio/README.md) |
| See what works, or what we intentionally do not ship | [Asset boundaries](docs/ASSET-BOUNDARIES.md) · [Roadmap](ROADMAP.md) |

## Scriptable clean and inverse captions
For a hand-timed featured line, choose a look in JSON and apply it to one clip on a duplicate timeline. No third-party packages, fonts, footage, or network access required.

**Requirements:** DaVinci Resolve Studio with Python scripting enabled locally and a compatible Python 3 installation. The original graph was tested in Studio 21.2 on macOS. Windows/Linux SDK discovery is included; in-app behavior on those systems hasn't been verified.

1. Download the source as a ZIP, unzip it, and open a timeline in Resolve. If needed, set **External scripting using** to **Local** in Resolve Preferences > System > General. Don't enable network scripting.
2. From the downloaded folder, run `python3 rr_caption_style.py --inspect` (Windows: `py -3` instead of `python3`). It lists the timeline ID and available video clip starts. It doesn't edit anything.
3. Copy `examples/featured-line.json`. Fill in the displayed timeline ID, track, clip start and a unique copy name. Enter one ascending frame number per word, **relative to the selected clip**, leaving room at the end for the full line to hold. For example, frame 15 on a 30 fps timeline means half a second after the start of the clip.
4. Validate with `python3 rr_caption_style.py your-plan.json`. Apply with `python3 rr_caption_style.py your-plan.json --apply-to-duplicate`. Review the new timeline in Resolve's Edit and Fusion pages.

**Looks:** `clean` adds cream Text+, and `inverse` inverts the underlying picture only inside the words. Both let you set font family, font weight, size, and position. Use an installed font and test the position on your actual aspect ratio. Position values are normalized Fusion coordinates, measured from the lower-left.

**Scope:** This is a pre-release for hand-timed featured lines, not a transcription tool, whole-timeline auto-captioner, CapCut import, or a subject-cutout effect. Test on plain clips. Avoid speed ramps, retimes, multicam, or nested clips until independently checked. Existing Fusion graphs are not overwritten. If Resolve fails while building the graph, the original is still intact and a partial working copy may remain.

**Tests:** `python3 -m unittest discover -s tests -v`. These test plan validation and timing math without contacting Resolve.

See [the roadmap](ROADMAP.md) for planned tools and current status.

### Motion on a fresh clip

`python3 rr_motion_style.py shake-slide --track 1 --start 0 --duration 0.23 --strength 0.65 --copy-name "Motion review"`

Use the caption tool's `--inspect` to get the relative start. Options: `shake-slide`, `push-in` (angled entrance), `glare-out`, `laser-out`, and `alpha-fade`. Duration is in seconds and strength is 0–1 (exclusive of 0). The alpha and laser exits reveal a lower layer if you have one. Adjust the generated nodes in Fusion. Each application leaves your original timeline intact, and won’t overwrite a Fusion comp.

The core motion graphs were used in a 30 fps rebuild. All five portable styles generated and rendered start/end frames on new 24 fps synthetic clips in Resolve Studio 21.2 for macOS. This is a command-line preview, not an Edit-page preset installer. No Windows/Linux app test, retime test, or CapCut timing-parity claim yet.
