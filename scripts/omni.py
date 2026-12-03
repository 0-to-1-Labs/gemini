#!/usr/bin/env python3
"""
Gemini Omni video generator (gemini:omni)
Generates, edits, and extends short videos with native audio via the
Interactions API.

Usage:
    python omni.py "A marble rolling down a chain-reaction track, one smooth shot"
    python omni.py "A slow orbit around the bottle" --duration 15
    python omni.py "Turn this into realistic footage of the fish swimming" --image fish.jpg
    python omni.py "A smooth cinematic transition" --image start.jpg --last-frame end.jpg
    python omni.py "<IMAGE_REF_0> bats at <IMAGE_REF_1>" --reference cat.png --reference yarn.png
    python omni.py "Continue the scene" --video clip.mp4
    python omni.py "A woman plays violin outdoors" --store
    python omni.py "Make the violin invisible" --continue <interaction-id>

Requests are not stored with Google unless you pass --store. A stored run is
the only kind a later run can edit or extend with --continue.
"""

import argparse
import base64
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib import client as gc  # noqa: E402
from lib import media, output  # noqa: E402

# Gemini Omni 1.2 Flash (GA 2026-11-05). Override with --model or GEMINI_OMNI_MODEL.
DEFAULT_MODEL = os.getenv("GEMINI_OMNI_MODEL", "gemini-omni-1.2-flash")

RESOLUTIONS = ["360p", "720p", "1080p", "4k"]
# 1080p and 4k are upscales larger than the inline payload limit; they need
# service-hosted URI delivery, which only works on a stored interaction.
URI_RESOLUTIONS = ["1080p", "4k"]
ASPECT_RATIOS = ["16:9", "9:16"]
MAX_REFERENCES = 6
MIN_DURATION = 3
MAX_DURATION = 15
# First/last-frame interpolation and each extension turn stop at 10 s.
MAX_FRAMES_DURATION = 10
MAX_TOTAL_DURATION = 30
MAX_INPUT_VIDEO_SECONDS = 15
POLL_SECONDS = 5


def file_id_from_uri(uri):
    """Extract the Files API id from a download URI."""
    match = re.search(r"files/([A-Za-z0-9_-]+)", uri or "")
    if not match:
        gc.fail(f"Could not parse a file id from the video URI: {uri}")
    return match.group(1)


def wait_for_video(client, video_output):
    """Poll the Files API until a URI-delivered video is ready."""
    file_id = file_id_from_uri(video_output.uri)
    while True:
        try:
            info = client.files.get(name=f"files/{file_id}")
        except Exception as e:
            gc.fail(f"Could not check the video file status: {e}",
                    [f"Video URI: {video_output.uri}"])
        state = info.state.name if info.state else "UNKNOWN"
        if state == "ACTIVE":
            return info
        if state == "FAILED":
            gc.fail("Video generation failed on Google's side.")
        print("Rendering video...")
        time.sleep(POLL_SECONDS)


def generate_video(client, prompt, model, task, parts, resolution=None,
                   aspect_ratio=None, duration=None, previous_id=None, store=False):
    """Run one Omni interaction. Returns the interaction, or None on failure."""
    print(f"Generating video with Gemini Omni ({model}), task={task}...")
    print(f"Prompt: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")
    if resolution or aspect_ratio or duration:
        print(f"Output: resolution={resolution or 'default'}, "
              f"aspect_ratio={aspect_ratio or 'default'}, "
              f"duration={f'{duration}s' if duration else 'default'}")
    if previous_id:
        print(f"Editing interaction: {previous_id}")
    if store:
        print("This run is stored with Google (--store) so --continue can edit it later.")
    print()

    # Inline delivery keeps the request unstored. URI delivery needs store=true.
    response_format = {"type": "video", "delivery": "uri" if store else "inline"}
    if resolution:
        response_format["resolution"] = resolution
    if aspect_ratio:
        response_format["aspect_ratio"] = aspect_ratio
    if duration:
        response_format["duration"] = f"{duration}s"

    contents = [*parts, {"type": "text", "text": prompt}]
    kwargs = {
        "model": model,
        "input": contents,
        "response_format": response_format,
        "generation_config": {"video_config": {"task": task}},
        "store": store,
    }
    if previous_id:
        kwargs["previous_interaction_id"] = previous_id

    try:
        return gc.create(client, **kwargs)
    except Exception as e:
        return gc.explain_error(
            e, model,
            fallback_hint="Check the models page for the current Omni model IDs",
        )


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate, edit, or extend short videos with Gemini Omni.",
    )
    parser.add_argument("prompt", nargs="+", help="What the video should show.")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help=f"Model ID. Default: {DEFAULT_MODEL}.")
    parser.add_argument("--image", metavar="PATH",
                        help="Start frame for image-to-video.")
    parser.add_argument("--last-frame", metavar="PATH",
                        help=f"End frame. Needs --image. The model animates between them "
                             f"({MIN_DURATION} to {MAX_FRAMES_DURATION} s).")
    parser.add_argument("--reference", action="append", metavar="PATH",
                        help=f"Subject reference image, up to {MAX_REFERENCES}. "
                             "Refer to them in the prompt as <IMAGE_REF_0>, <IMAGE_REF_1>...")
    parser.add_argument("--video", metavar="PATH",
                        help=f"Existing clip ({MAX_INPUT_VIDEO_SECONDS} s or less) to extend by "
                             f"{MIN_DURATION} to {MAX_FRAMES_DURATION} s, "
                             f"up to {MAX_TOTAL_DURATION} s total.")
    parser.add_argument("--continue", dest="previous_id", metavar="INTERACTION_ID",
                        help="Edit or extend the video from an earlier --store run "
                             "(id printed by that run). Implies --store.")
    parser.add_argument("--duration", type=int, metavar="SECONDS",
                        help=f"Clip length, {MIN_DURATION} to {MAX_DURATION} (default 10). "
                             f"With --last-frame or --video: {MIN_DURATION} to "
                             f"{MAX_FRAMES_DURATION}.")
    parser.add_argument("--resolution", choices=RESOLUTIONS,
                        help="Output resolution. Default 720p. 1080p and 4k are upscaled "
                             "and need --store.")
    parser.add_argument("--aspect-ratio", choices=ASPECT_RATIOS,
                        help="16:9 (default) or 9:16.")
    parser.add_argument("--store", action="store_true",
                        help="Keep this interaction with Google (55 days on the paid tier) "
                             "so a later run can --continue it. Off by default.")
    parser.add_argument("--output-dir", default=".",
                        help="Directory to save the video (default: current directory).")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    prompt = " ".join(args.prompt).strip()
    if not prompt:
        gc.fail("Prompt cannot be empty.")
    if args.last_frame and not args.image:
        gc.fail("--last-frame needs --image for the start frame.")
    modes = [bool(args.image), bool(args.reference), bool(args.video), bool(args.previous_id)]
    if sum(modes) > 1:
        gc.fail("Choose one of --image, --reference, --video, or --continue per run.")
    if args.duration is not None:
        limit = MAX_FRAMES_DURATION if (args.last_frame or args.video) else MAX_DURATION
        if not MIN_DURATION <= args.duration <= limit:
            why = ("first/last-frame interpolation" if args.last_frame
                   else "video extension" if args.video else "a clip")
            gc.fail(f"--duration for {why} must be {MIN_DURATION} to {limit} seconds.")

    store = args.store or bool(args.previous_id)
    if args.resolution in URI_RESOLUTIONS and not store:
        gc.fail(f"{args.resolution} output needs URI delivery, which Google only offers "
                f"on a stored interaction. Add --store, or use 720p.",
                ["See https://aistudio.google.com/docs/omni#best-practices"])

    client = gc.get_client()

    parts = []
    if args.video:
        task = "extend"
        uploaded = media.upload(client, args.video)
        parts.append({"type": "video", "uri": uploaded.uri})
    elif args.previous_id:
        task = "edit"
    elif args.reference:
        task = "reference_to_video"
        parts.extend(media.image_parts(client, args.reference, MAX_REFERENCES, "Reference image"))
    elif args.image:
        task = "image_to_video"
        frames = [args.image] + ([args.last_frame] if args.last_frame else [])
        parts.extend(media.image_parts(client, frames, 2, "Frame image"))
    else:
        task = "text_to_video"

    interaction = generate_video(
        client, prompt, args.model, task, parts,
        resolution=args.resolution, aspect_ratio=args.aspect_ratio,
        duration=args.duration, previous_id=args.previous_id, store=store,
    )
    if interaction is None:
        sys.exit(1)

    text = gc.output_text(interaction)
    if text:
        print(f"Model response: {text}")

    print(f"Interaction id: {interaction.id}")
    video = getattr(interaction, "output_video", None)
    if video is None:
        gc.fail("No video in API response.",
                ["The model may have refused the request or returned text only."])

    path = output.output_path("omni", "mp4", args.output_dir)
    if getattr(video, "uri", None):
        print(f"Video URI: {video.uri}")
        wait_for_video(client, video)
        client.files.download(file=video.uri, destination=str(path))
        print(f"\nSaved to: {path.absolute()}")
    elif getattr(video, "data", None):
        path = output.save_bytes(base64.b64decode(video.data), "omni", "mp4", args.output_dir)
    else:
        gc.fail("Video response had neither a URI nor inline data.")

    print("\n✓ Video generation complete!")
    print(f"✓ Saved as: {path.name}")
    if store:
        print(f"✓ Interaction id (for --continue edits): {interaction.id}")
    else:
        print("✓ Not stored with Google. Re-run with --store if you want to edit it later.")


if __name__ == "__main__":
    main()
