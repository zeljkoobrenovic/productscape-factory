#!/usr/bin/env python3
"""Every Gemini script uses the same default model and never saves an interim thought image."""
import base64
import importlib
import inspect
import io
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
MODEL = 'gemini-nano-banana-3'
MODULES = sorted(path.stem for path in HERE.glob('generate_*_gemini_nanobanana_api.py'))


def part(data, **extra):
    return {'inlineData': {'mimeType': 'image/png', 'data': base64.b64encode(data).decode()}, **extra}


PAYLOAD = {'candidates': [{'content': {'parts': [part(b'draft', thought=True), part(b'final')]}}]}


class GeminiDefaultsTest(unittest.TestCase):
    def test_default_model(self):
        for name in MODULES:
            with self.subTest(name):
                self.assertEqual(importlib.import_module(name).DEFAULT_MODEL, MODEL)

    def test_thought_images_are_skipped(self):
        for name in MODULES:
            extract = getattr(importlib.import_module(name), 'extract_generated_image', None)
            if extract:
                with self.subTest(name):
                    extra = ['png'] * (len(inspect.signature(extract).parameters) - 1)
                    self.assertEqual(extract(PAYLOAD, *extra).image_bytes, b'final')

    def test_domain_icons_skip_thought_images(self):
        # This script reads the image inside its API call, so fake the response.
        icons = importlib.import_module('generate_missing_domain_icons_gemini_nanobanana_api')
        response = io.BytesIO(json.dumps(PAYLOAD).encode())
        with mock.patch.object(icons.urllib.request, 'urlopen', return_value=response):
            self.assertEqual(icons.call_gemini_nanobanana_api('key', 'prompt', MODEL), b'final')


if __name__ == '__main__':
    unittest.main()
