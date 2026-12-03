---
name: tts
description: Convert text to natural speech audio (WAV) with Gemini TTS, using one of 30 studio voices, the extended voice library, a remixed custom voice, or a two-speaker dialogue, with style directions like "calm" or "excited". Use when users ask to read text aloud, make a voiceover, narration, audiobook clip, podcast intro, or spoken dialogue. Free tier available.
license: MIT
metadata:
  author: sasser
  version: 3.0.0
allowed-tools: Bash
argument-hint: [text or --file script.txt] [--voice Kore] [--style "warm"] [--speaker Joe=Puck] [--list-voices] [--remix Puck]
---

# Gemini Text-to-Speech

`gemini-3.8-flash-tts` speaks text in 130+ languages with 30 studio voices, an
extended library of 150+ prebuilt voices, and custom voices you remix from
them. Output is a 24 kHz mono WAV. Speech requests are not stored with Google.

## Workflow

### Step 1: Pick the mode

- **One voice**: pass the text (or `--file`) and `--voice`.
- **Dialogue** (2 speakers max): write a file with one turn per line as
  `Name: text`, then map each name with `--speaker Name=Voice`.

### Step 2: Pick voices

`--list-voices` queries Google's Voices endpoint (`GET /v1beta/voices`) and
prints every prebuilt voice with its language, gender, pitch, and description.
Add `--search "warm british"` to filter. Pass a voice by name or id with
`--voice`. Common studio picks:

| Voice | Character |
|---|---|
| Kore | firm, clear (default) |
| Puck | upbeat, youthful |
| Charon | deep, informative |
| Zephyr | bright |
| Aoede | breezy |
| Fenrir | excitable |
| Leda | youthful |
| Orus | firm, corporate |

**Remix a voice** when the user wants a variation of one: 

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tts.py" --remix Puck "Older and more grounded, with a warm British accent and audiobook pacing"
```

The script prints a `voice_...` id, saves a WAV preview, and the id works with
`--voice` on both models. Say first that Google stores the remixed voice in the
user's project (kept one year from last use, 200 per project). The remix itself
is the only stored request this skill makes.

### Step 3: Direct the delivery

- `--style "warm and slow"` sets the whole turn's delivery.
- Inline tags such as `<sigh>`, `<laugh>`, or `<pause>` mark moments in the text.
- Write numbers and abbreviations as the words the user wants spoken.

### Step 4: Run the script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tts.py" "TEXT" --voice Kore --style "STYLE"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tts.py" --file dialogue.txt --speaker Joe=Puck --speaker Jane=Kore
```

Flags:

- `--lite` — `gemini-3.8-flash-lite-tts`, cheaper, 100+ languages.
- `--output-dir <dir>`
- `--model <id>` — the `GEMINI_TTS_MODEL` environment variable changes the default.

Output is `tts_<timestamp>.wav`. Long scripts: split at natural breaks into
several runs, then tell the user how to join them (for example with `ffmpeg`).

## Cost

$9 per 1M audio output tokens for Flash (about $0.0135 per minute of speech),
$6 for Lite (about $0.009 per minute). Both have a free tier. Both prices
double on 2027-01-01 ($18 and $12 per 1M).

## Setup

`GEMINI_API_KEY` must be set (get one at https://aistudio.google.com/apikey).
Python 3.10+. The script auto-installs `google-genai` on first run.
