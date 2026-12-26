"""Render text to a new WAV file using the local Kokoro model."""

import argparse
from datetime import datetime
from pathlib import Path
import re
import uuid

TONE_PRESETS = {
    "neutral": (1.0, 0.0),
    "bedtime": (0.85, 0.8),
    "gentle": (0.9, 0.5),
    "playful": (1.1, 0.3),
}


def add_narration_options(parser):
    parser.add_argument("--voice", default="af_heart", help="Kokoro voice (default: af_heart)")
    parser.add_argument("--tone", choices=TONE_PRESETS, default="neutral", help="Pacing preset (default: neutral)")
    parser.add_argument("--speed", type=float, default=None, help="Override preset speed, 0.5 to 2.0")
    parser.add_argument("--paragraph-pause", type=float, default=None, metavar="SECONDS", help="Override pause between paragraphs, 0 to 5 seconds")


def narrate(text, voice="af_heart", speed=None, name="story", tone="neutral", paragraph_pause=None):
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline

    if tone not in TONE_PRESETS:
        raise ValueError(f"Unknown tone: {tone}")
    preset_speed, preset_pause = TONE_PRESETS[tone]
    speed = preset_speed if speed is None else speed
    paragraph_pause = preset_pause if paragraph_pause is None else paragraph_pause
    if not text.strip():
        raise ValueError("The story is empty")
    if not 0.5 <= speed <= 2.0:
        raise ValueError("Speed must be between 0.5 and 2.0")
    if not 0 <= paragraph_pause <= 5:
        raise ValueError("Paragraph pause must be between 0 and 5 seconds")
    if not voice.startswith(("a", "b")):
        raise ValueError("Use an American (a...) or British (b...) English Kokoro voice")
    pipeline = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M", device="cpu")
    paragraphs = re.split(r"\n\s*\n", text.strip()) if paragraph_pause else [text]
    chunks = []
    for paragraph in paragraphs:
        audio_chunks = [audio.numpy() for _, _, audio in pipeline(paragraph, voice=voice, speed=speed)]
        if not audio_chunks:
            raise ValueError("Kokoro returned no audio for a paragraph")
        if chunks and paragraph_pause:
            chunks.append(np.zeros(round(24000 * paragraph_pause), dtype=np.float32))
        chunks.extend(audio_chunks)
    if not chunks:
        raise ValueError("Kokoro returned no audio")
    output = Path(__file__).resolve().parent / "recordings"
    output.mkdir(exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-_") or "story"
    filename = output / f"{safe_name}-{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:8]}.wav"
    sf.write(filename, np.concatenate(chunks), 24000)
    return filename


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Narrate a UTF-8 text file with Kokoro.")
    parser.add_argument("text_file", type=Path, nargs="?", default=Path(__file__).resolve().parent / "scripts" / "henry-the-bear.txt", help="UTF-8 script (default: Henry the Bear)")
    add_narration_options(parser)
    args = parser.parse_args()
    print(narrate(args.text_file.read_text(encoding="utf-8"), args.voice, args.speed, args.text_file.stem, args.tone, args.paragraph_pause))
