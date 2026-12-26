# Next session

Story Corner is a local prototype for the whole Emotional Toys line. It generates stories through Ollama, saves them in `stories/`, and can narrate them with Kokoro. Narration presets change speed and paragraph pauses; they do not direct the model's emotions.

## Next steps

1. Run a complete generation and narration with Ollama and the existing Kokoro environment. Review the saved story and recording together, including the pacing and character accuracy.
2. Gather the established character descriptions and stories for Letty and Pavie, then develop and review their narratives with the product team. The current seeds are exploratory, not established character canon.
3. Listen to the available voices and presets with representative stories; decide whether more expressive, scene-by-scene delivery is needed and what tools fit that goal.
4. Try the documented clean installation on a second machine and lock transitive dependencies if reproducible builds are needed. The current direct dependency pins were taken from the working local environment, but a fresh install has not been verified.
5. Decide which generated stories and recordings should be curated and shared, and check model, voice, and story rights before publication. Generated text in `stories/` is ignored by Git; recordings are currently tracked only when explicitly added.

Run `python3 -m unittest discover -s tests` for offline checks. The existing Kokoro environment is at `/home/cartheur/ame/aiventure/aiventure-github/huggingface/emotional-toys-story-corner/.venv-kokoro`; the README also describes setting up a local one.
