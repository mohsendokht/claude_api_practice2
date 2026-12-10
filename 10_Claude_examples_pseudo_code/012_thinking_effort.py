response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    thinking={"type": "adaptive", "display": "summarized"},
    output_config={"effort": "low"},
    messages=[{"role": "user", "content": "Classify this ticket: ..."}],
)

if response.stop_reason == "max_tokens":
    ...  # raise max_tokens or lower effort
    
for block in response.content:
    if block.type == "text":
        print(block.text)