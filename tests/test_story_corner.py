import io
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import narration
import story


class StoryTests(unittest.TestCase):
    def test_saves_distinct_utf8_stories(self):
        with tempfile.TemporaryDirectory() as directory:
            first = story.save_story("A cosy day.", directory)
            second = story.save_story("Another day.\n", directory)
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_text(encoding="utf-8"), "A cosy day.\n")
            self.assertEqual(second.read_text(encoding="utf-8"), "Another day.\n")

    def test_generated_story_is_saved_before_narration_failure(self):
        response = io.BytesIO(json.dumps({"response": "A small adventure."}).encode())
        with patch.object(sys, "argv", ["story.py", "--feeling", "curious", "--place", "home", "--narrate"]), \
             patch("story.urllib.request.urlopen", return_value=response), \
             patch("story.save_story", return_value=Path("saved.txt")) as save, \
             patch("narration.narrate", side_effect=RuntimeError("failure")), \
             patch("sys.stdout", new_callable=io.StringIO), patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(story.main(), 1)
            save.assert_called_once_with("A small adventure.")


class NarrationTests(unittest.TestCase):
    def test_preset_pauses_and_overrides(self):
        calls = []

        class Pipeline:
            def __init__(self, **kwargs):
                pass

            def __call__(self, text, **kwargs):
                calls.append((text, kwargs))
                return [(None, None, types.SimpleNamespace(numpy=lambda: "speech"))]

        numpy = types.SimpleNamespace(float32="float32", zeros=lambda n, dtype: ("silence", n), concatenate=lambda chunks: chunks)
        soundfile = types.SimpleNamespace(write=Mock())
        with patch.dict(sys.modules, {"numpy": numpy, "soundfile": soundfile, "kokoro": types.SimpleNamespace(KPipeline=Pipeline)}), \
             patch("pathlib.Path.mkdir"):
            narration.narrate("First.\n\nSecond.", tone="bedtime")
            self.assertEqual([call[1]["speed"] for call in calls], [0.85, 0.85])
            self.assertEqual(soundfile.write.call_args.args[1], ["speech", ("silence", 19200), "speech"])
            calls.clear()
            narration.narrate("First.\n\nSecond.", tone="bedtime", speed=1.2, paragraph_pause=0)
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0][1]["speed"], 1.2)
            for options in ({"speed": 3}, {"paragraph_pause": 6}, {"tone": "unknown"}):
                with self.subTest(options=options), self.assertRaises(ValueError):
                    narration.narrate("Text", **options)


if __name__ == "__main__":
    unittest.main()
