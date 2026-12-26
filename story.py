#!/usr/bin/env python3
"""A small local story prompt for Ollama and SmolLM2."""

import argparse
import json
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path
from narration import add_narration_options

HERE = Path(__file__).resolve().parent
MODEL = "smollm2:360m"


def save_story(story, directory=None):
    directory = HERE / "stories" if directory is None else Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"story-{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:8]}.txt"
    with path.open("x", encoding="utf-8") as output:
        output.write(story.rstrip() + "\n")
    return path


def main():
    parser = argparse.ArgumentParser(description="Make a small Emotional Toys story locally.")
    parser.add_argument("--feeling", help="A feeling or mood for the story")
    parser.add_argument("--character", default="Rhoda the Fox", help="Emotional Toys companion (default: Rhoda the Fox)")
    parser.add_argument("--place", help="A setting for the story")
    parser.add_argument("--narrate", action="store_true", help="Save a narrated WAV with Kokoro")
    add_narration_options(parser)
    args = parser.parse_args()
    feeling = args.feeling or input("A feeling or mood (e.g. curious): ").strip() or "curious"
    character = args.character or "Rhoda the Fox"
    place = args.place or input("A setting (e.g. a mossy path): ").strip() or "a mossy path"
    inspiration = (HERE / "story-seeds.txt").read_text(encoding="utf-8")
    prompt = (
        "Write one original, gentle, short children's story in simple English, "
        f"about {character[:120]} and a friend. Aim for 100 to 150 words. "
        "Give it a title and a warm ending. Do not give medical advice. "
        f"The chosen mood is {feeling[:120]}. The setting is {place[:120]}. "
        "Use these as inspiration, not text to copy:\n" + inspiration
    )
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps({"model": MODEL, "prompt": prompt, "stream": False,
                         "options": {"num_predict": 260, "temperature": 0.7}}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.load(response)
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"Could not reach Ollama or generate a story: {error}", file=sys.stderr)
        print("Check that Ollama is running and 'ollama pull smollm2:360m' has completed.", file=sys.stderr)
        return 1
    story = result.get("response", "").strip()
    if not story:
        print("The model returned an empty story.", file=sys.stderr)
        return 1
    print("\n" + story + "\n", flush=True)
    try:
        story_path = save_story(story)
    except OSError as error:
        print(f"Could not save the story: {error}", file=sys.stderr)
        return 1
    print(f"Story saved to: {story_path}", flush=True)
    if args.narrate:
        try:
            from narration import narrate
            path = narrate(story, args.voice, args.speed, tone=args.tone, paragraph_pause=args.paragraph_pause)
            print(f"Narration saved to: {path}")
        except Exception as error:
            print(f"The story was generated, but narration failed: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
