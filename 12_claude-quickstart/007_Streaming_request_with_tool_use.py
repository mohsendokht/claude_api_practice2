import json

import anthropic
from anthropic.types import ToolParam
from dotenv import load_dotenv

load_dotenv()
#-- tools:
# Annotated as list[ToolParam] so Pylance accepts it for `tools=`; an
# unannotated list of dicts is inferred as list[dict[str, ...]] and rejected.
myTools: list[ToolParam] = [
    {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g. San Francisco, CA",
                }
            },
            "required": ["location"],
        },
    }
]

client = anthropic.Anthropic()

with client.messages.stream(
    model="claude-opus-5",
    max_tokens=256,
    tools=myTools,
    tool_choice={"type":"any"},
    messages=[{"role": "user", "content": "What is the weather like in San Francisco"}],
    
) as stream:
    # Iterating the stream itself yields every event (raw SSE events plus the
    # helper's own "text" events). Print each event's type as a header, then its
    # full content as indented JSON.
    for event in stream:
        print(f"--- {event.type} ---")
        print(json.dumps(event.model_dump(mode="json"), indent=2))
        print()


