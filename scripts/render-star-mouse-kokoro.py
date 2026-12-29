#!/usr/bin/env python3
"""Render the prepared Star Mouse text with Kokoro character voices."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from datetime import datetime
import importlib.util
from pathlib import Path
import uuid

import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT = Path(__file__).resolve().parents[1]
# Male character voices: the original text uses he/him for each character.
# Kokoro's voice list grades these American male voices C+, its highest male grade.
VOICES = {
    "narrator": "af_heart",  # A
    "mitkey": "am_puck",  # C+
    "professor": "am_michael",  # C+
    "klarloth": "am_fenrir",  # C+
    "bemj": "am_michael",  # C+; shared because there are only three C+ male voices
}


_pipeline = None

def init_worker():
    global _pipeline
    _pipeline = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M', device='cpu')


def synthesize(task):
    index, role, words, speed = task
    chunks = [audio.numpy() for _, _, audio in _pipeline(words, voice=VOICES[role], speed=speed)]
    if not chunks:
        raise RuntimeError(f'Kokoro returned no audio for segment {index}')
    return index, role, np.concatenate(chunks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'scripts/star-mouse.txt')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--speed', type=float, default=0.95)
    parser.add_argument('--workers', type=int, default=4, help='Parallel synthesis workers (default: 4)')
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('workers must be at least 1')
    if not 0.5 <= args.speed <= 2.0:
        parser.error('speed must be between 0.5 and 2.0')
    output = args.output or ROOT / 'recordings' / f'star-mouse-kokoro-{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:8]}.wav'
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation avoids replacing an existing recording.
    output_fd = output.open('xb')
    try:
        spec = importlib.util.spec_from_file_location('star_mouse_segments', ROOT / 'scripts/render-star-mouse-aeonvoice.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        segments = module.make_segments(args.source.read_text(encoding='utf-8'))
        if not segments:
            raise ValueError('No narratable text found')
        tasks = ((index, role, words, args.speed) for index, (role, words) in enumerate(segments, 1))
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context('spawn'), initializer=init_worker) as pool:
            with sf.SoundFile(output_fd, mode='w', samplerate=24000, channels=1, format='WAV', subtype='PCM_16') as audio_file:
                for index, role, samples in pool.map(synthesize, tasks):
                    print(f'[{index}/{len(segments)}] {role} ({VOICES[role]})', flush=True)
                    audio_file.write(samples)
                    audio_file.write(np.zeros(3600, dtype=np.float32))
    except BaseException:
        output_fd.close()
        output.unlink(missing_ok=True)
        raise
    print(f'Wrote {output}', flush=True)


if __name__ == '__main__':
    main()
