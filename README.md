<p align="center">
  <img src="banner.png" alt="Gemini plugin" width="600">
</p>

# Gemini

A Claude Code plugin for Google's Gemini media services. One API key, one
skill per service:

| Skill | What it does | Model |
|---|---|---|
| `gemini:nanobanana` | Generate and edit images with perfect text rendering | `gemini-3-pro-image`, `gemini-nano-banana-2.1`, `gemini-3.1-flash-lite-image` |
| `gemini:omni` | Generate, edit, and extend 3 to 15 second videos with sound | `gemini-omni-1.2-flash` |
| `gemini:lyria` | Compose full songs with lyrics, or instrumentals | `lyria-3.5` |
| `gemini:tts` | Text to speech, 30 studio voices plus a library, remixing, dialogue | `gemini-3.8-flash-tts` |
| `gemini:understand` | Summarize, transcribe, or question video, audio, PDFs, YouTube | `gemini-4-hydrogen`, `gemini-4-carbon`, `gemini-3.5-transcribe` |

Each skill teaches Claude how to prompt that model well, then runs a small
Python script that calls the Gemini API and saves the result next to your work.

## Install

```
/plugin marketplace add 0-to-1-Labs/claude-marketplace
/plugin install gemini@0-to-1-labs
```

Then set your API key:

1. Get one at [Google AI Studio](https://aistudio.google.com/apikey)
2. Add to your shell config:
   ```bash
   export GEMINI_API_KEY="your-key-here"
   ```
3. Restart Claude Code

Python 3.10 or later is required. On first run the scripts create a private
virtual environment at `~/.cache/claude-gemini-plugin/venv` (or under
`$CLAUDE_PLUGIN_DATA` when set) and install `google-genai` into it. They never
change your system or Homebrew Python.

## Keep the plugin updated

Claude Code can update this plugin automatically. Auto-update is off by default for third-party marketplaces, so turn it on once:

1. Run `/plugin`.
2. Open the **Marketplaces** tab and select `0-to-1-labs`.
3. Choose **Enable auto-update**.

Claude Code then checks for new versions after each session start and installs them. Restart Claude Code to load an update.

To update by hand:

```
claude plugin marketplace update 0-to-1-labs
claude plugin update gemini@0-to-1-labs
```

## Usage

Ask Claude Code in plain words. The right skill activates on its own, or name
it with a slash command.

**Images**
```
Generate a poster for a jazz night called "Blue Moon" on Friday
Take portrait.png and replace the background with a snowy mountain at golden hour
/gemini:nanobanana a 9:16 phone wallpaper of a rainy Tokyo street at night
```

**Video**
```
Make a 5 second clip of a barista pouring latte art, vertical
Animate bottle.jpg so the camera slowly orbits it
Extend clip.mp4 by 8 seconds, the camera pans to the mountains
```

**Music and speech**
```
Write a 30 second ukulele jingle about our coffee shop
Read intro.txt aloud in a warm voice
Make dialogue.txt into a two-voice conversation
Remix the Puck voice into an older narrator with a British accent
```

**Understanding**
```
Summarize meeting.mp4 in five bullets with action items
Transcribe interview.m4a to transcript.md
What does this YouTube video say about caching? https://www.youtube.com/watch?v=...
```

## Output files

Files save to the current directory (or `--output-dir`) as
`<skill>_YYYYMMDD_HHMMSS.<ext>`:

- `nanobanana_*.jpg` (add `--png` for PNG)
- `omni_*.mp4`
- `lyria_*.mp3` (add `--wav` for WAV)
- `tts_*.wav`, and `tts_voice_*.wav` previews from `--remix`

All generated media carries an invisible
[SynthID](https://deepmind.google/technologies/synthid/) watermark.

## Privacy

The Gemini Interactions API stores every request by default (55 days on the
paid tier). This plugin sends `store=false` on every request, so Google does
not keep your prompts, files, or results. Two features need stored data by
design, and both are opt-in:

- `gemini:omni --store` keeps a video interaction so a later run can edit or
  extend it with `--continue`. 1080p and 4k output also need it, because
  Google serves those files from a stored interaction.
- `gemini:tts --remix` creates a custom voice. Google stores the voice in your
  project (one year from last use, 200 per project). The speech requests that
  use it are not stored.

Files larger than 20 MB still pass through the Files API, which Google keeps
for 48 hours.

## Cost

Image, video, and music models have no free tier. TTS, Gemini 4 Hydrogen, and
transcription do. Typical prices (check
[Gemini API pricing](https://aistudio.google.com/docs/pricing)):

| Skill | Price |
|---|---|
| Image | $0.034 (2.1 or Lite, 1K) to $0.24 (Pro 4K) per image |
| Omni video | about $0.07 per second at 720p ($0.70 for 10 s) |
| Music | $0.08 per song, $0.04 per 30 s clip |
| Speech | about $0.014 per minute (Flash); doubles on 2027-01-01 |
| Understanding | Hydrogen $1.50/$7.50 per 1M tokens; a 10 minute video is about $0.09 |
| `--deep` understanding | Carbon $4/$20 per 1M tokens |

Each skill tells Claude to state the cost before an expensive run.

## Model overrides

Every script takes `--model <id>`. Environment variables change the defaults
without an edit: `GEMINI_OMNI_MODEL`, `GEMINI_LYRIA_MODEL`,
`GEMINI_TTS_MODEL`, `GEMINI_UNDERSTAND_MODEL`.

## Veo

Google shut down Veo 3.1 in the Gemini API on 2026-10-22. Version 3.0.0
removes `gemini:veo`. Use `gemini:omni` for video.

## Changes in 3.0.0

Google's current lineup as of 2026-12-02. Verified against
[aistudio.google.com/docs](https://aistudio.google.com/docs/models), where the
Gemini API docs now live.

- **Removed `gemini:veo`.** Veo 3.1 shut down on 2026-10-22.
- **`gemini:omni` runs `gemini-omni-1.2-flash`.** The 1.1 model routes there
  from 2026-12-03. Clips are 3 to 15 seconds (`--duration`), first-and-last
  frame animation and each extension turn are 3 to 10 seconds, extended videos
  reach 30 seconds, and up to 6 reference images keep subjects consistent.
  Video output costs 30% less. New `--store` flag; see Privacy.
- **`gemini:nanobanana --fast` runs Nano Banana 2.1** (`gemini-nano-banana-2.1`).
  `gemini-3.1-flash-image` is deprecated and reachable only with `--model`.
  Panoramic ratios `1:4 4:1 1:8 8:1` work on 2.1; `512` works only on the old
  model; up to 14 reference images on every model; `--thinking medium` on 2.1.
  The default stays Nano Banana Pro.
- **`gemini:understand` runs Gemini 4.** Default `gemini-4-hydrogen`; new
  `--deep` flag for `gemini-4-carbon`. `gemini-3.8-flash` (price doubles on
  2027-01-01) and `gemini-3.1-pro-preview` are gone from the skill.
- **`gemini:tts`**: `--list-voices` now queries Google's Voices endpoint and
  takes `--search`; new `--remix BASE "instructions"` creates a custom voice.
  Models are unchanged. Prices double on 2027-01-01.
- **`gemini:lyria`**: unchanged.
- **Privacy**: `store=false` on every request. See Privacy above.
- Doc links point at `aistudio.google.com/docs`.

## Migrating from nanobanana

Version 2.0.0 renames the plugin from `nanobanana` to `gemini`.

- The skill `nanobanana:nanobanana` is now `gemini:nanobanana`. Its prompts,
  flags, and behavior are the same. New flags: `--lite`, `--thinking high`,
  `--png`.
- Images save as JPEG, the model's native format. The 1.x plugin re-encoded the
  same JPEG as PNG. Pass `--png` for that behavior.
- The marketplace maps the old name to the new one, and `/plugin` marks the
  old install as renamed. Finish the move by hand:
  ```
  /plugin marketplace update 0-to-1-labs
  /plugin install gemini@0-to-1-labs
  ```
  If `nanobanana@0-to-1-labs` still shows in `/plugin` afterwards, uninstall it.
- The standalone `install.sh` is gone. Use the marketplace.

## Troubleshooting

**"GEMINI_API_KEY not set"** — export it in your shell and restart Claude Code.
`GOOGLE_API_KEY` also works.

**"google-genai not installed" or too old** — the scripts need
`google-genai>=2.3.0`. Delete `~/.cache/claude-gemini-plugin/venv` and re-run;
the script rebuilds it.

**"incompatible architecture" on import** — a package was built for another
CPU. Delete `~/.cache/claude-gemini-plugin/venv` and re-run.

**API errors** — check the key at [Google AI Studio](https://aistudio.google.com/apikey).
Image, video, and music calls fail on a key without billing.

**"needs URI delivery" from omni** — 1080p and 4k need `--store`. See Privacy.

## Links

- [Gemini API docs](https://aistudio.google.com/docs)
- [Models](https://aistudio.google.com/docs/models)
- [Image generation](https://aistudio.google.com/docs/image-generation)
- [Omni video](https://aistudio.google.com/docs/omni)
- [Lyria](https://aistudio.google.com/docs/music-generation)
- [Speech](https://aistudio.google.com/docs/speech-generation)
- [Voice remixing](https://aistudio.google.com/docs/voice-remixing)
- [Video understanding](https://aistudio.google.com/docs/video-understanding)
- [Interactions API data retention](https://aistudio.google.com/docs/interactions-overview#data-storage-retention)
- [Deprecations](https://aistudio.google.com/docs/deprecations)
- [Pricing](https://aistudio.google.com/docs/pricing)

## License

MIT. Do whatever you want with it.
