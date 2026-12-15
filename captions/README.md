# Captions
## Native RR Word Reveal (recommended)
Install the release's `RR Word Reveal.drfx` with Resolve's template installer, or copy the contents of [resolve](resolve/) into your Fusion **Templates** folder (only its `Edit` subfolder for the preset). Install one copy, not both. The package contains the same original setting.
- macOS user Templates: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Templates`
- Windows user Templates: `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates`

In Resolve Studio **Edit → Effects → Titles → Subtitles → Animated**, drag **RR Word Reveal** onto the **subtitle track header**. It is a track style, not a video overlay. Select a line and correct it in the standard **Inspector → Caption** field. Whole words reveal in order without a highlight, box, or separately edited text layer. Position, color, font, tracking, and size can be adjusted on the track. For uppercase, type uppercase in the caption.

Requires a Studio build with Animated Subtitles, and usable per-word timing. On Resolve 21, use **Analyze Word Timing** for edited lines that need fresh sync, or **Synchronize Word Timings** on the track. On 21.2/macOS, drag-and-drop, an Inspector correction with fresh analysis, and a same-word-count replacement without reanalysis each rendered successfully. Other platforms, the standalone installer flow, and all word-count changes are not claimed verified. Native subtitle styling is not subject masking or true inversion of footage behind the letters.

## Existing Word Sync Text+ overlays
For old custom overlays only, copy [RR Caption Editor.lua](resolve/scripts/RR%20Caption%20Editor.lua) to **Fusion/Scripts/Utility** in the user Resolve support directory. On the Edit page choose **Workspace → Scripts → RR Caption Editor** and apply an edit to a compatible line. Non-matching custom graphs and subtitle tracks are left alone. Same-count edits retain manual word hits; changed word counts redistribute within the previous timing window, so review against the audio. This fallback does not run in the background. For new regular captions, use the native preset above.
