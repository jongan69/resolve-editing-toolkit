# Roadmap: CapCut-like editing workflows in Resolve

Current release: native whole-word subtitle preset, original Fairlight pack and optional native template preview now ship. See [README](README.md) for current verification and [asset boundaries](docs/ASSET-BOUNDARIES.md) for parity limits.


The goal is to make common short-form editing workflows fast in Resolve while leaving them editable. This is an independent project, not a CapCut plugin, an importer for arbitrary CapCut drafts, or a claim of feature parity. Build original tools for jobs editors do repeatedly; don't redistribute CapCut assets.

**Available in this preview** means included and usable within its documented scope. **Prototype** means explored but not included. **Planned** means not built.

| Family | Status | What is here, or what comes next |
| --- | --- | --- |
| Captions | Available in preview | Word-timed reveal, clean and true inverse styles, editable Fusion nodes. One featured line per run; manual word timestamps. |
| Titles and text | Prototype | Track-style caption experiments. Next: independently authored drag-and-drop titles and reusable Inspector controls; no project-specific phrases. |
| Animation and keyframes | Available in preview | Editable shake-slide and angled push entrance, with duration and strength. Pop, bounce, and motion blur remain planned. |
| Transitions and overlays | Partial | Original glare-out, laser-swipe exit and alpha fade work on fresh clips. Flyer/card presets and a drag-on installer are planned. |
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

## Build order

| Milestone | Initial jobs | Proof to ship |
| --- | --- | --- |
| 0.1 Caption foundation | A single transcript line in clean or true inverse style. | Editable Text+ timing passes; no installed pack or project media required. |
| 0.2 Selectable motion | Shake-slide, entrance push, slash/glare exits, alpha fade. | Different clip lengths, clean first/last frames, no frozen/black source, short render in a fresh project. |
| 0.3 Fast captions | Drag-on styles; word pop, color highlight, inverse, text behind a subject. | An editor can apply a preset without a CLI; text still editable; portrait/landscape safe areas; mixed FPS checked. |
| 0.4 Short-form starter | Reframe/layout presets, adjustable speed accents, music/voice/FX track template, clean audio fades. | A 30-second edit from first import to export; dialogue, music, and FX independently editable. |
| 0.5 High-volume workflow | Transcript import, batch styling with preview, shot/beat suggestions, proxy and render checks. | A second unrelated editor can complete an end-to-end session without touch-ups to scripting or file paths. |
| Later | Retouch/tracking, bulk templates, transcript editing, review/collaboration, broader delivery presets. | Verify feature-specific quality and document where built-in Resolve tools are a better choice. |

Prefer the native Edit, Fusion, Color or Fairlight feature when it already solves the job. The useful contribution is a faster, reusable workflow, not a duplicate button.
