import json

tool_buf = {}      # collects partial JSON for each tool call, keyed by block index
stop_reason = None
finished = False

with client.messages.stream(model="claude-sonnet-5-5", max_tokens=1024,
                            tools=[get_order_tool], messages=messages) as stream:
    pass  # (the SDK helper handles the connection; the raw event loop below shows what happens)

## -------------------------------
## The simplest form, for plain text, uses the SDK helper:
with client.messages.stream(model="claude-sonnet-5-5", max_tokens=500,
                            messages=messages) as stream:
    for text in stream.text_stream:
        print(text, end="")          # show each piece as it arrives
    final = stream.get_final_message()   # the full Message when the stream ends
    print(final.stop_reason)
## -------------------------------

## When you handle raw events (this is what the exam tests), the logic is:
for ev in raw_events:
    if ev.type == "content_block_delta":
        if ev.delta.type == "text_delta":
            print(ev.delta.text, end="")                     # show text now
        elif ev.delta.type == "input_json_delta":
            tool_buf[ev.index] = tool_buf.get(ev.index, "") + ev.delta.partial_json
            # do NOT parse yet: this is only a fragment like '{"order_'

    elif ev.type == "content_block_stop" and ev.index in tool_buf:
        tool_input = json.loads(tool_buf[ev.index])          # parse once, now complete

    elif ev.type == "message_delta":
        stop_reason = ev.delta.stop_reason                   # the real stop_reason is here

    elif ev.type == "message_stop":
        finished = True                                      # only now is the stream complete