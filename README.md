# Emotional Toys: Story Corner

A local, early experiment in making gentle, short stories for the full Emotional Toys line with SmolLM2. Forest Creature adventures with Rhoda the Fox are one story world; Henry, Letty, Pavie, and future companions belong here too. The story seeds are original starter material and can be edited in `story-seeds.txt`. Generated stories are experiments and should be reviewed before sharing.

## Stories

| Story | Read | Listen | Narration |
| --- | --- | --- | --- |
| Henry the Bear | [Story text](scripts/henry-the-bear.txt) | [Local Kokoro recording](recordings/henry-the-bear-20261226-124809-2a26eff6.wav) · [Website version](https://emotional.toys/stories/henry/henry-the-bear.wav) | [Henry workflow](#henry-the-bear-reusable-workflow) |
| The Star Mouse, by Fredric Brown | [Prepared story text](scripts/star-mouse.txt) | [Website Kokoro version](https://emotional.toys/stories/star-mouse/star-mouse-kokoro.mp3) · [Website AeonVoice version](https://emotional.toys/stories/star-mouse/star-mouse-aeonvoice.mp3) | [AeonVoice](#the-star-mouse-aeonvoice-character-voices) · [Kokoro](#the-star-mouse-kokoro-character-voices) |

The Star Mouse Kokoro recording needs review and correction for possible omitted words; see its workflow below. Generated recordings are ignored by Git and may not be present in a fresh checkout.

## Run it

Requires Python 3 and [Ollama](https://ollama.com/). Start Ollama if it is not already running:

```bash
ollama serve
```

In another terminal, download the model once and start the story generator:

```bash
ollama pull smollm2:360m
cd path/to/story-corner
python3 story.py
```

Enter a mood and setting when prompted; select a companion with `--character`. Alternatively:

```bash
python3 story.py --feeling curious --character "Henry the Bear" --place "a cosy bedroom"
```

Omit `--character` to create a Forest Creature story with Rhoda the Fox; choose any Emotional Toys companion to explore another world.

## Narrate with Kokoro

On Linux with Python 3.12, install `espeak-ng` using your system package manager, then create an environment from this folder:

```bash
python3.12 -m venv .venv-kokoro
.venv-kokoro/bin/python -m pip install 'torch==2.6.0' --index-url https://download.pytorch.org/whl/cpu
.venv-kokoro/bin/python -m pip install -r requirements-narration.txt
KOKORO_PYTHON=.venv-kokoro/bin/python
```

The requirements pin the direct dependencies used by the existing environment; transitive dependencies are not locked. Other platforms may need different PyTorch installation instructions. Alternatively, on the original development machine, reuse the existing environment:

```bash
KOKORO_PYTHON=/home/cartheur/ame/aiventure/aiventure-github/huggingface/emotional-toys-story-corner/.venv-kokoro/bin/python
```

### Henry the Bear: reusable workflow

1. Review or edit `scripts/henry-the-bear.txt`. It is a working copy of the Henry story from `toys/website/docs/myth-henry-the-supertoy`; editing it does not change the website source.
2. From this folder, run `"$KOKORO_PYTHON" narration.py`. The finished voice-only WAV appears under `recordings/`, with a new filename on each run.
3. Listen to the recording and revise the script, voice, or speed as needed. Publish or replace website audio only after reviewing the result.

For example, to try a British English voice at a slightly slower pace:

```bash
"$KOKORO_PYTHON" narration.py --voice bf_emma --speed 0.9
```

To narrate another story, provide its UTF-8 text file: `"$KOKORO_PYTHON" narration.py scripts/another-story.txt`. Voice names beginning with `a` use American English and names beginning with `b` use British English; see the [Kokoro voice list](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md). Use `--speed` from 0.5 to 2.0. The output is 24 kHz mono WAV, suitable for review or further production. This workflow creates speech only and does not change the existing AeonVoice recording or website.

Choose a pacing preset with `--tone`: `neutral` (speed 1.0, no added pause), `bedtime` (0.85, 0.8 seconds), `gentle` (0.9, 0.5 seconds), or `playful` (1.1, 0.3 seconds). Pauses are added between paragraphs separated by blank lines. For example:

```bash
"$KOKORO_PYTHON" narration.py scripts/henry-the-bear.txt --tone bedtime --voice bf_emma
"$KOKORO_PYTHON" story.py --narrate --tone gentle --speed 0.95 --paragraph-pause 0.7
```

`--speed` and `--paragraph-pause` (0 to 5 seconds) override their preset values; `--voice` selects the voice independently. These presets adjust pacing, not the model's emotional expression. Listen to the result and adjust the voice, wording, punctuation, and paragraph breaks to suit the story.

### The Star Mouse: AeonVoice character voices

`scripts/star-mouse.txt` is a working copy of the prepared Fredric Brown text from `dublications/the-last-cyberneticist/readings`. The accompanying `scripts/render-star-mouse-aeonvoice.py` preserves that project's character voice assignments: Bdl (narrator), Toptygin (Mitkey), Evgeniy-Eng (Professor), Ksp (Klarloth), and Helen (Bemj). This is a separate AeonVoice workflow from Henry's Kokoro narration above.

With the local AeonVoice Linux build and its voice data available, plus `ffmpeg`, run:

```bash
python3 scripts/render-star-mouse-aeonvoice.py
```

The default checkout is `../../voice/aeon-voice` relative to this folder; pass `--voice-root /path/to/aeon-voice` if needed. Output is a new MP3 under `recordings/`. Use `--source path/to/prepared.txt` to try an edited script or `--output path/to/new.mp3` to choose a new output file. Existing output files are not overwritten. The script assigns dialogue using nearby names and fallback rules, so listen for incorrect speakers and review the prepared text before sharing. Check rights before distributing the story or recording.

### The Star Mouse: Kokoro character voices

After setting up Kokoro above, run `OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 "$KOKORO_PYTHON" scripts/render-star-mouse-kokoro.py`. It writes a new WAV in `recordings/`. The female narrator uses `af_heart`; the four male characters use `am_puck` (Mitkey), `am_michael` (Professor and Bemj), and `am_fenrir` (Klarloth). The shared voice reflects the three male voices rated C+, the highest male tier in the Kokoro voice list. Edit the `VOICES` mapping to audition alternatives. The renderer reuses the AeonVoice script's automatic speaker assignment, which needs listening review, and takes `--source`, `--output`, `--speed`, and `--workers` options (four workers by default). A phoneme audit found that Kokoro may omit the negation in the opening sentence and “couldn’t” later in the story; correct and re-render before treating this as a faithful recording.

### Generate a new story and narration

To generate a story and save a narration as a WAV file in `recordings/`, run:

```bash
"$KOKORO_PYTHON" story.py --narrate
```

You can also narrate an existing UTF-8 text file with `"$KOKORO_PYTHON" narration.py path/to/story.txt`. The default English voice is `af_heart`; specify another compatible American English voice with `--voice`. The model and voice are downloaded from Hugging Face on first use and cached by Hugging Face outside this folder. Audio synthesis then runs locally. Each recording gets a new filename.

See the [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M) for setup details and license information.

The prompt is sent to Ollama on this computer; the model must first be downloaded. Each generated story is saved as a new UTF-8 file in `stories/`, even if narration subsequently fails. Generated stories are ignored by Git; add selected stories explicitly if they should be shared. Conversations are not saved. Ollama stores downloaded models in its own model directory, outside this folder.

SmolLM2 is a small model and may repeat itself or produce inconsistent stories. Review the [model card](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct) and its license before reuse.

Generated WAV and MP3 files in `recordings/` are ignored by Git to prevent accidental commits of large files. Existing tracked recordings remain tracked; use `git add -f` only when intentionally sharing a reviewed recording.

## Checks

Run `python3 -m unittest discover -s tests` for offline checks of saving, narration failure handling, and pacing controls. These checks simulate the model; they do not replace listening to a real recording or testing a running Ollama service. See [NEXT-SESSION.md](NEXT-SESSION.md) for remaining work.
