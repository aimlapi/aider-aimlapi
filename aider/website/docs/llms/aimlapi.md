---
parent: Connecting to LLMs
nav_order: 510
---

# AI/ML API

Aider can connect to [models provided by AI/ML API](https://aimlapi.com/models),
an OpenAI-compatible gateway to models from Anthropic, OpenAI, Google, DeepSeek and others.
You'll need an [AI/ML API key](https://aimlapi.com/app/keys).

First, install aider:

{% include install.md %}

Then configure your API keys:

```
export AIML_API_KEY=<key> # Mac/Linux
setx   AIML_API_KEY <key> # Windows, restart shell after setx
```

Start working with aider and AI/ML API on your codebase:

```bash
# Change directory into your codebase
cd /to/your/project

# Claude Sonnet 4.6 via AI/ML API
aider --model aiml/anthropic/claude-sonnet-4.6

# Or any other chat model from the AI/ML API catalog
aider --model aiml/<provider>/<model>
```

If `AIML_API_KEY` is the only LLM API key aider finds, it will use
`aiml/anthropic/claude-sonnet-4.6` by default.

The full list of model ids is available from
`https://api.aimlapi.com/v1/models`. Use the models with type
`openai/chat-completions` and prefix their id with `aiml/`.

Requests go to `https://api.aimlapi.com/v1` by default.
You can point aider at a different endpoint with `AIML_API_BASE`.

See [Advanced model settings](https://aider.chat/docs/config/adv-model-settings.html#model-settings)
for details on configuring models that aider doesn't know about yet.
