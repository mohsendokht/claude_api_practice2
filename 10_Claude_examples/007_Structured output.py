import json

resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1000,
    output_config={
        "format": {
            "type": "json_schema",
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "demo_requested": {"type": "boolean"},
                },
                "required": ["name", "email", "demo_requested"],
                "additionalProperties": False,      # no extra fields allowed
            },
        }
    },
    messages=[{"role": "user",
               "content": "Extract the contact details: Hi, I'm Dana (dana@acme.com). Please book a demo."}],
)

# Still check stop_reason before you trust the output
if resp.stop_reason == "end_turn":
    data = json.loads(resp.content[0].text)    # valid JSON that matches the schema
    print(data["name"], data["demo_requested"])
else:
    ...   # max_tokens or refusal: output may be incomplete or not match