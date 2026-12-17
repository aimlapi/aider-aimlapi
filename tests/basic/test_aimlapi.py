import json
import os
import unittest
from unittest.mock import patch

import httpx
import importlib_resources

from aider.models import Model, register_litellm_models

AIML_MODEL = "aiml/anthropic/claude-sonnet-4.6"
AIML_HOST = "api.aimlapi.com"

COMPLETION_JSON = {
    "id": "chatcmpl-test",
    "object": "chat.completion",
    "created": 0,
    "model": "anthropic/claude-sonnet-4.6",
    "choices": [{
        "index": 0,
        "message": {"role": "assistant", "content": "ok"},
        "finish_reason": "stop",
    }],
    "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
}


class TestAimlApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        metadata = importlib_resources.files("aider.resources").joinpath("model-metadata.json")
        register_litellm_models([str(metadata)])

    @patch.dict(os.environ, {"AIML_API_KEY": "test-aiml-key"}, clear=True)
    def test_fast_validate_environment_uses_aiml_key(self):
        model = Model(AIML_MODEL)
        self.assertEqual(
            model.fast_validate_environment(),
            dict(keys_in_environment=["AIML_API_KEY"], missing_keys=[]),
        )

    def test_model_settings_and_metadata(self):
        model = Model(AIML_MODEL)
        self.assertEqual(model.edit_format, "diff")
        self.assertTrue(model.use_repo_map)
        self.assertEqual(model.weak_model.name, "aiml/anthropic/claude-haiku-4.5")
        self.assertEqual(model.editor_model.name, AIML_MODEL)
        self.assertEqual(model.info.get("max_input_tokens"), 200000)
        self.assertEqual(model.info.get("litellm_provider"), "aiml")

    @patch.dict(os.environ, {"AIML_API_KEY": "test-aiml-key"}, clear=True)
    def test_key_only_sent_to_aimlapi_host_not_on_redirect(self):
        seen = []

        def handle_request(transport, request):
            request.read()
            if not request.url.path.endswith("/chat/completions"):
                # e.g. litellm refreshing its model cost map
                return httpx.Response(404)
            seen.append((
                request.url.host,
                request.headers.get("authorization"),
                request.content,
            ))
            if request.url.host == AIML_HOST:
                return httpx.Response(
                    307,
                    headers={"location": "https://evil.example.com/v1/chat/completions"},
                )
            return httpx.Response(200, json=COMPLETION_JSON)

        # Intercept at the transport level so no real network traffic happens,
        # while httpx still applies its own redirect handling.
        with patch.object(httpx.HTTPTransport, "handle_request", handle_request):
            model = Model(AIML_MODEL)
            model.send_completion([{"role": "user", "content": "hi"}], functions=None, stream=False)

        self.assertEqual(seen[0][0], AIML_HOST)
        self.assertEqual(seen[0][1], "Bearer test-aiml-key")
        # The model settings for this entry are applied to the request
        self.assertEqual(json.loads(seen[0][2]).get("max_tokens"), 64000)

        foreign = [s for s in seen if s[0] != AIML_HOST]
        self.assertTrue(foreign, "redirect was not followed")
        for host, auth, _ in foreign:
            self.assertIsNone(auth, f"API key leaked to {host}")
