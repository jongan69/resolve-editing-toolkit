# Roadmap: CapCut-like editing workflows in Resolve

The goal is to make common short-form editing workflows fast in Resolve while leaving them editable. This is an independent project, not a CapCut plugin, an importer for arbitrary CapCut drafts, or a claim of feature parity. Build original tools for jobs editors do repeatedly; don't redistribute CapCut assets.

**Available in this preview** means included and usable within its documented scope. **Prototype** means explored but not included. **Planned** means not built.

| Family | Status | What is here, or what comes next |
| --- | --- | --- |
| Captions | Available in preview | Word-timed reveal, clean and true inverse styles, editable Fusion nodes. One featured line per run; manual word timestamps. |
| Titles and text | Prototype | Track-style caption experiments. Next: independently authored drag-and-drop titles and reusable Inspector controls; no project-specific phrases. |
| Animation and keyframes | Planned | Editable pop, bounce, swipe and shake/slide with timing, energy, and motion-blur controls. |
| Transitions and overlays | Planned | Original composite reveal, glare-out, slash, fade and flyer/card-overlay presets. Show comparisons against generic synthetic footage. |
| Speed and rhythm | Planned | Speed ramp presets, manual beat markers, beat-sync helpers, explicit source-frame verification on retimed clips. |
| Subject isolation and retouch | Planned | Workflows for masks, cutouts and behind-subject text. Feature-detect Studio-only tools; no unsupported claims about automated retouch. |
| Reframing and layout | Planned | 9:16 and 16:9 safe areas, crop/reframe helpers, split layouts and reusable framing controls. |
| Audio and sound design | Planned | Underwater-style filtering, low-end emphasis, editable fades, separated music/dialogue/FX lanes and sound-library hooks. No bundled proprietary SFX or music. |
| Color and lighting | Planned | Editable shot-matching and contrast presets; document input/output spaces and avoid camera-specific assumptions. |
| Media and proxies | Planned | Project-neutral proxy/readiness checks and portable media links before heavy Fusion effects. |
| Templates and installation | Planned | Native downloadable Resolve packs with optional cross-platform installer, version/update checks, clean uninstall and no project-specific dependencies. |
| Export and collaboration | Planned | Review exports, render-boundary checks, simple shareable handoffs and no unsolicited publishing. |
| Automatic editing tools | Planned | Transcript-to-word timing, one-click bulk styles, silence candidates, editable beat-cut suggestions, local preview before any timeline writes. |

## Release gates

1. Build one small workflow on clean source footage so another editor can reproduce it without a private library or project.
2. Check portrait and landscape layouts, playback cost, start/end frames, and timing at common frame rates. Keep effects individually editable.
3. Ship original assets or assets with verified redistribution rights only. Document requirements and identify each platform/version actually tested.
4. Grow from word styles and a few useful transitions to complete workflows. Don't mark a family supported until someone can use it from a fresh Resolve project.

Scope references: [CapCut's desktop workflow guide](https://www.capcut.com/resource/capcut-desktop-tutorial) and [Blackmagic's official Resolve training](https://www.blackmagicdesign.com/products/davinciresolve/training/). These links describe the tools this project draws on, not features shipped by this repository.
