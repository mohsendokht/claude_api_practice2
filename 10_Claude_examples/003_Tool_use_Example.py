get_order_tool = {
    "name": "get_order",
    "description": "Look up the status of a customer order by its order ID.",
    "input_schema": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "e.g. 8841"}},
        "required": ["order_id"],
    },
}

messages = [{"role": "user", "content": "Where is order 8841?"}]

while True:
    resp = client.messages.create(model="claude-sonnet-5-5", max_tokens=1024,
                                  tools=[get_order_tool], messages=messages)

    # 1) ALWAYS add Claude's turn to the history first
    messages.append({"role": "assistant", "content": resp.content})

    if resp.stop_reason == "tool_use":
        results = []
        for block in resp.content:
            if block.type == "tool_use":                    # Claude's request
                try:
                    out = str(get_order(**block.input))     # YOUR function runs here
                    is_err = False
                except Exception as e:
                    out, is_err = str(e), True
                results.append({"type": "tool_result",
                                "tool_use_id": block.id,    # must match the request
                                "content": out,
                                "is_error": is_err})
        # 2) ALL results go in ONE user message
        messages.append({"role": "user", "content": results})

    elif resp.stop_reason == "end_turn":
        print("".join(b.text for b in resp.content if b.type == "text"))
        break
    else:
        break   # max_tokens, refusal, etc.: handle separately