resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=8000,                       # room for thinking AND the answer
    thinking={"type": "adaptive"},         # turn thinking on (adaptive mode)
    output_config={"effort": "medium"},    # effort goes HERE, not inside "thinking"
    messages=[{"role": "user", "content": "Find the bug in this function: ..."}],
)

for block in resp.content:
    if block.type == "thinking":
        print("Reasoning:", block.thinking)     # Claude's reasoning
    elif block.type == "text":
        print("Answer:", block.text)            # the final answer

print(resp.usage.output_tokens)                              # total output tokens
print(resp.usage.output_tokens_details.thinking_tokens)      # how many were thinking