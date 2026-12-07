## code with defect
messages = [{"role": "user", "content": "Where is order 8841?"}]

while True:
    resp = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1024,
        tools=[get_order_tool],
        messages=messages,
    )

    if resp.stop_reason == "end_turn":
        print(resp.content[0].text)
        break

    for block in resp.content:
        if block.type == "tool_use":
            result = get_order(**block.input)
            messages.append({"role": "user", "content": f"Result: {result}"})

##########
# BUGS missed
# 
# The assistant turn is never appended. Before sending results, you must add {"role": "assistant", "content": resp.content} so the tool_use blocks are in the history. Otherwise the tool_result refers to ids Claude never sees, and the API returns a 400.
# One message per tool call. With parallel tool use, all results go in one user message, as separate tool_result blocks.
# Wrong loop condition. It only handles end_turn. A tool_use stop continues by luck, and max_tokens or refusal just loops again with no new input, which is an infinite loop. It should branch on stop_reason.
# Unsafe output read. resp.content[0].text assumes the first block is text. It can be a tool_use or thinking block.
###########

## corected code
while True:
    resp = client.messages.create(model=..., max_tokens=1024,
                                  tools=[get_order_tool], messages=messages)
    messages.append({"role": "assistant", "content": resp.content})

    if resp.stop_reason == "tool_use":
        results = []
        for b in resp.content:
            if b.type == "tool_use":
                try:
                    out, err = str(get_order(**b.input)), False
                except Exception as e:
                    out, err = str(e), True
                results.append({"type": "tool_result", "tool_use_id": b.id,
                                "content": out, "is_error": err})
        messages.append({"role": "user", "content": results})
    elif resp.stop_reason == "end_turn":
        print("".join(b.text for b in resp.content if b.type == "text"))
        break
    else:  # max_tokens, refusal, pause_turn, ...
        handle_other(resp)
        break