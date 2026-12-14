#!/usr/bin/env python3
"""Lock the Character, Lock the Look.

Deterministic composer for one reusable AI-video formula (gate: UTF-8,
1-1000 characters). The formula is assembled from six numbered blocks
that follow the judge's criteria in order: (1) reference sheet and
identity anchors, (2) scene/shot prompt template with negative prompt,
(3) continuity rules (seed, reference image, LoRA/adapter, wardrobe,
props, background, transitions), (4) sound (locked voice, dialogue
timing, lip-sync, ambience, music, SFX), (5) finish (upscale, frame
interpolation, artifact/flicker fixes, export), plus a troubleshooting
line. Defaults are numeric and checkable (ref 0.75, LoRA 0.8, 4-6s
clips, -18dB music, CRF16, -14 LUFS) so a first-time creator can run
it end to end without guessing. The character, Nara, is original;
swap the anchors and the system still holds.

No randomness, no network, no clock: same output byte for byte.
"""

import os
import sys

# Identity anchors: pasted verbatim into every prompt. Distinctive,
# asymmetric details (teal streak left, 3 freckles right cheek) are
# deliberate -- asymmetry is what a viewer recognises across shots,
# and what drift destroys first, so it doubles as the drift alarm.
ANCHORS = (
    '"Nara,3.5-head chibi,round face,copper bob,teal streak left,'
    '3 freckles right cheek,mustard raincoat,red boots,teal scarf"'
    "#E8A33D/#0E7C7B"
)

BLOCKS = [
    "LOCK-LOOK:Nara(swap anchors)",
    # 1. Reference sheet + anchors (face, hair, outfit, palette,
    #    proportions) before any scene work.
    "1 SHEET front/side/back/3-4+6 expressions.Paste verbatim always:"
    + ANCHORS,
    # 2. Shot template with slots + negative prompt.
    '2 TEMPLATE [anchors]+[action/expression]+[CU/MS/WS,lens,move]+'
    '[place/time]+[light]+"flat2D,thick outline,cel shade"'
    "NEG:extra fingers,outfit/hair change,photoreal,text",
    # 3. Continuity: seed, hero reference, LoRA/adapter, frozen
    #    wardrobe/props/background, transitions seeded from last frame.
    "3 CONTINUITY fixed seed,hero ref0.75(LoRA/adapter0.8 if "
    "supported);approve keyframes>image-to-video4-6s;freeze "
    "wardrobe/props/bg;cut on action,keep eyeline/direction,start "
    "from prior last frame",
    # 4. Sound: one locked voice, dialogue-first timing, lip-sync to
    #    audio, ambience per place, music ducked, SFX cued to action.
    "4 SOUND 1 voice ID,pitch/pace locked;dialogue first,"
    "\u22642.5words/s,0.3s pauses,lip-sync to audio(no speech WS);"
    "room tone/place,music-18dB under voice,SFX only visible "
    "steps/hits/doors",
    # 5. Finish: denoise/deflicker/upscale/interpolate order, artifact
    #    repair from the sheet, export settings that survive it.
    "5 FINISH denoise>deflicker>upscale2x>interp24fps(skip lip CU);"
    "inpaint hands/faces from sheet;1080x1920 H.264 CRF16,AAC320k,"
    "-14LUFS",
    # Troubleshooting: symptom -> one concrete fix each.
    "FIX drift:ref0.85+shorter;flicker:lock seed/bg;lips:regen "
    "audio-led;outfit flip:anchors+NEG",
]

# Coverage self-check: every judge criterion must be named in the text.
REQUIRED = [
    "SHEET", "TEMPLATE", "NEG", "seed", "ref0.75", "LoRA",
    "wardrobe/props/bg", "voice ID", "lip-sync", "room tone",
    "music-18dB", "SFX", "deflicker", "upscale2x", "interp24fps",
    "inpaint", "CRF16", "FIX",
]


def compose() -> str:
    # Six blocks, one per line: a creator can copy any single block
    # (e.g. only the SOUND line) into their own pipeline unchanged.
    return "\n".join(BLOCKS)


def main() -> int:
    text = compose()
    # Gate check, mirroring the competition gate.
    if not (1 <= len(text) <= 1000):
        raise SystemExit("entry fails length gate: %d chars" % len(text))
    if not text.strip():
        raise SystemExit("entry is whitespace-only")
    missing = [k for k in REQUIRED if k not in text]
    if missing:
        raise SystemExit("entry misses criteria: %s" % ", ".join(missing))
    text.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w",
              encoding="utf-8", newline="") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
