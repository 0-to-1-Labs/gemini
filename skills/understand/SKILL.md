---
name: understand
description: Analyze, summarize, transcribe, or answer questions about video, audio, images, PDFs, and public YouTube links using Gemini. Use when a user points at a media file or YouTube URL that Claude cannot read directly, asks for a transcript, meeting notes, a video summary, or what a recording or document says.
license: MIT
metadata:
  author: sasser
  version: 3.0.0
allowed-tools: Bash
argument-hint: [question] --file recording.mp4 | --url https://youtube.com/watch?v=...
---

# Gemini Media Understanding

Gemini reads media that Claude Code cannot open on its own: video, audio, PDFs,
and YouTube videos. Ask it a question and get text back. The default model is
Gemini 4 Hydrogen (`gemini-4-hydrogen`); `--deep` switches to Gemini 4 Carbon
(`gemini-4-carbon`) and `--transcribe` to `gemini-3.5-transcribe`.

## Workflow

### Step 1: Match the input

| Input | Flag | Notes |
|---|---|---|
| Local video (mp4, mov, webm, mkv) | `--file` | Up to 1 hour at high detail, 3 hours at low. Sampled at 1 fps. |
| Local audio (mp3, wav, m4a, flac, ogg) | `--file` | Up to 9.5 hours. |
| PDF | `--file` | Up to 1,000 pages or 50 MB. |
| Image | `--file` | Any common format. |
| YouTube | `--url` | Public videos only. Up to 10 per run. |

Files over 20 MB upload through the Files API automatically. Google keeps
uploads for 48 hours.

### Step 2: Write the prompt

Ask for the output shape you want: "five bullets", "a table of action items
with owners and timestamps", "quote the exact clause". For long videos, name
the section: `--start 1200 --end 1500` (seconds) and `--fps 0.5` cut tokens.

### Step 3: Run the script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/understand.py" "QUESTION" --file recording.mp4
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/understand.py" "Summarize in five bullets" --url "https://www.youtube.com/watch?v=..."
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/understand.py" --transcribe --file interview.m4a --out transcript.md
```

Flags:

- `--transcribe` — switches to `gemini-3.5-transcribe` with a verbatim
  transcription prompt. Add your own prompt to change the format.
- `--deep` — switches to `gemini-4-carbon`, Google's strongest reasoning
  model, for hard questions over long or dense media. About 2.7 times the
  price of the default and not on the free tier. Say so before you use it.
- `--out <path>` — also write the answer to a file. Use it for transcripts.
- `--fps`, `--start`, `--end` — video sampling and clipping.
- `--model <id>` — default `gemini-4-hydrogen`. `gemini-4-neon` ($3/$15 per
  1M tokens) sits between the default and `--deep`. The
  `GEMINI_UNDERSTAND_MODEL` environment variable changes the default.

### Step 4: Use the answer

The script prints the answer to stdout. Read it and continue the user's task.
Quote Gemini's answer as Gemini's, not as something you verified yourself.

## Cost

Token rates per 1M tokens (input/output): Hydrogen $1.50/$7.50, Carbon
(`--deep`) $4/$20. Video costs about 100 tokens per second at low resolution,
audio 32 tokens per second, PDF 258 tokens per page. A 10 minute video is
about 60K tokens, about $0.09 on Hydrogen and $0.24 on Carbon. Transcription
is about $0.005 per minute ($0.003 audio in, $0.002 text out). Hydrogen has a
free tier (8 hours of YouTube per day); Carbon does not.

## Setup

`GEMINI_API_KEY` must be set (get one at https://aistudio.google.com/apikey).
Python 3.10+. The script auto-installs `google-genai` on first run.
