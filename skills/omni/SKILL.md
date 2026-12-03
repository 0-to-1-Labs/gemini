---
name: omni
description: Generate, edit, or extend short videos (3 to 15 seconds, with sound) using Gemini Omni 1.2 Flash. Supports text-to-video, image-to-video, first-and-last-frame animation, up to 6 subject reference images, conversational edits, and extending a clip to 30 seconds. Use when users ask for a video, animation, clip, motion, b-roll, or to animate an image. For still images use gemini:nanobanana.
license: MIT
metadata:
  author: sasser
  version: 3.0.0
allowed-tools: Bash
argument-hint: [video description] [--duration 8] [--image start.jpg] [--resolution 720p] [--aspect-ratio 9:16]
---

# Gemini Omni Video Generation

Omni 1.2 Flash (`gemini-omni-1.2-flash`) turns a prompt into a 3 to 15 second
MP4 with native audio. It is Google's only video generation model in the Gemini
API; Veo 3.1 was shut down on 2026-10-22.

## Workflow

### Step 1: Pick the task from the request

| User has | Task | Flags |
|---|---|---|
| A description only | text-to-video | none |
| One image to animate | image-to-video | `--image start.jpg` |
| A start and an end image | frame interpolation | `--image start.jpg --last-frame end.jpg` (3 to 10 s) |
| Subjects that must stay consistent | reference-to-video | `--reference cat.png --reference yarn.png` (max 6; up to 3 per character, 2 characters) |
| A clip to make longer | extend | `--video clip.mp4` (input 15 s or less, adds 3 to 10 s, 30 s total) |
| A video from an earlier `--store` run to change | edit | `--continue <interaction-id>` |

Use one task per run. Reference images are named in the prompt as
`<IMAGE_REF_0>`, `<IMAGE_REF_1>`, in the order given. Extension uses the last
10 seconds of the input as context; name anything that appeared earlier.

### Step 2: Write the prompt

Write one continuous shot in plain sentences. Cover:

- **Subject and action**: who or what moves, and how.
- **Camera**: "slow dolly in", "static wide shot", "handheld follow".
- **Setting and light**: place, time of day, weather, light source.
- **Sound**: ambient noise, dialogue in quotes, music mood. Omni renders audio.
- **Length**: pass `--duration 5`. The default is 10 seconds.

Do not use negative prompts, system instructions, or keyword lists. The model
ignores them. Put a negative in plain words instead: "Do not show the sky."

### Step 3: Run the script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "PROMPT" [flags]
```

Flags:

- `--duration 3..15` — clip length in whole seconds. Default 10. Frame
  interpolation and extension stop at 10.
- `--resolution 360p|720p|1080p|4k` — default 720p. 1080p and 4k are upscales
  of 720p and need `--store`; use them only when asked. Use 360p for drafts.
- `--aspect-ratio 16:9|9:16` — 9:16 for phones, stories, reels.
- `--store` — keep the interaction with Google (55 days on the paid tier) so
  the user can edit or extend it later with `--continue`. Off by default: the
  plugin does not store requests unless asked. Ask before you add it.
- `--output-dir <dir>` — default is the current directory.
- `--model <id>` — another Omni model when the user names one. The
  `GEMINI_OMNI_MODEL` environment variable changes the default.

The script uploads inputs, waits for rendering (usually under two minutes),
saves `omni_<timestamp>.mp4`, and prints the interaction id. After a `--store`
run, keep that id in the conversation so the user can ask for edits with
`--continue`. `--continue` implies `--store` so the chain stays editable.

### Step 4: Report

Tell the user the file path. After a `--store` run, give the interaction id
and offer one edit or extension if the result is close. Otherwise say the run
was not stored and a new prompt is the way to change it.

## Cost

Video output is $12 per 1M tokens. At 720p that is about $0.07 per second:
$0.70 for a 10 second clip, $1.04 for 15 seconds. 360p is about $0.023 per
second, 1080p $0.104, 4k $0.209. There is no free tier. Say the estimate before
a run longer than 10 seconds, at 1080p or 4k, or when the user asks for several
variants.

## Examples

```bash
# Text to video, vertical, 5 seconds
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "A barista pours latte art in a sunlit cafe, slow overhead shot, soft jazz" --aspect-ratio 9:16 --duration 5

# Animate a product photo
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "The camera orbits the bottle slowly, condensation glistens" --image bottle.jpg --duration 4

# Keep two subjects consistent
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "<IMAGE_REF_0> chases <IMAGE_REF_1> across a lawn" --reference dog.png --reference ball.png --duration 6

# A 15 second clip the user wants to edit later
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "A woman plays violin in a park at dusk, one slow push-in" --duration 15 --store

# Edit that result
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "Make it night with warm street lights" --continue v1_abc123

# Extend an uploaded clip by 8 seconds
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/omni.py" "Continue the scene: the camera pans to the mountains" --video clip.mp4 --duration 8
```

## Setup

`GEMINI_API_KEY` must be set (get one at https://aistudio.google.com/apikey).
Python 3.10+. The script auto-installs `google-genai` on first run.
