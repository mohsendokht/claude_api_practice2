import json

import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

# Basic streaming request example. The `stream=True` parameter returns an iterator of server-sent events (SSEs) instead of the final response.
client = anthropic.Anthropic()

with client.messages.stream(
    model="claude-opus-5-5",
    messages=[{"role": "user", "content": "Hello"}],
    max_tokens=256,
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)

print(f"\n stream events: \n")
# stream=True returns the raw server-sent events instead of the helper's text_stream,
# so each event can be printed in its SSE "event: ... / data: ..." form.
stream_message = client.messages.create(
    model="claude-opus-5-5",
    messages=[{"role": "user", "content": "Hello"}],
    max_tokens=256,
    stream=True,
)

for event in stream_message:
    print(f"event: {event.type}")
    print(f"data: {json.dumps(event.model_dump(mode='json'))}")
    print()
