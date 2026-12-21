import json
import time

import anthropic
from anthropic.types import ToolParam
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

# Start the clock before sending the request, so the first time shown also
# includes the wait for the server to start replying.
t0 = time.perf_counter()

# Output goes to this file (relative to the folder the script is run from)
# instead of the terminal. Mode "w" overwrites it if it already exists; utf-8
# avoids UnicodeEncodeError on Windows for characters outside cp1252.
OUTPUT_FILE = "008_2_StreamOutput.txt"

with open(OUTPUT_FILE, "w", encoding="utf-8") as out, client.messages.stream(
    model="claude-opus-5-5",
    max_tokens=20000,
    thinking={"type": "adaptive", "display": "summarized"},
    messages=[
        {
            "role": "user",
            "content": "Plan a no-downtime move of a 2 TB orders table.",
        }
    ],
) as stream:
    for event in stream:
        elapsed = time.perf_counter() - t0
        print(f"\n------- {elapsed:7.2f}s  event.type: {event.type} -------", file=out)
        if event.type == "content_block_delta":
            delta = event.delta
            #print(f"------- delta.type: {delta.type} -------", file=out)
            match delta.type:
                case "thinking_delta":
                    print(delta.thinking, end="", flush=True, file=out)
                case "text_delta":
                    print(delta.text, end="", flush=True, file=out)

print(f"Saved stream output to {OUTPUT_FILE}")


# -----------------------------------------------------------------------------
# How and when stream events reach this code
# -----------------------------------------------------------------------------
# Events do NOT arrive in one go. They arrive one at a time while Claude is
# still generating, and the loop gets each one as soon as it reaches this
# machine.
#
# 1. `with client.messages.stream(...)` sends ONE HTTP request and waits for
#    the server to start replying. The connection then stays open; no content
#    has arrived yet.
# 2. As Claude generates, the server writes a server-sent event (SSE) onto that
#    same open connection every few tokens, as plain text, e.g.:
#        event: content_block_delta
#        data: {"type":"content_block_delta","index":0,
#               "delta":{"type":"text_delta","text":"Hello"}}
# 3. Each pass of `for event in stream:` asks the SDK for the next event. The
#    SDK reads from the connection until it has a whole event, turns it into a
#    Python object and hands it over. If the next event has not arrived yet,
#    the loop simply waits. When `message_stop` arrives the connection closes
#    and the loop ends.
#
# What arrives when:
#   message_start              almost at once: message id, model, input tokens
#   content_block_start        Claude starts a new block (thinking/text/tool use)
#   content_block_delta (many) while Claude generates: a small piece of
#                              thinking, text or tool-input JSON
#   ping                       now and then, keeps the connection alive
#   content_block_stop         that block is finished
#   message_delta              near the end: stop_reason, output tokens
#   message_stop               last
#
# The helper's extra events (`text`, `thinking`, `input_json`) do not come from
# the server: the SDK builds each one from the raw content_block_delta it just
# received and yields it straight after.
#
# Notes:
# - The network may deliver several events in one chunk, so a few can print at
#   almost the same moment. The loop still gets them one at a time, in order.
# - No events are lost: if the loop is slow, waiting events are held in a
#   buffer until they are read.
# - With thinking (this file) all the thinking_delta events come first, then a
#   signature_delta, and only then the text_delta events for the answer,
#   because Claude finishes thinking before it starts answering.
# - The loop prints the seconds since the request was sent with each event
#   type (`t0` is set just before `client.messages.stream`): the times keep
#   increasing rather than all being the same.