import anthropic
from dotenv import load_dotenv

load_dotenv()

#myModel = "claude-opus-5-5"
myModel = "claude-haiku-5-5"
client = anthropic.Anthropic()

LINE = "-" * 60
BAR_WIDTH = 40

# Ask the Models API how big this model's context window is
try:
    context_window = client.models.retrieve(myModel).max_input_tokens
except anthropic.APIError:
    context_window = None
print(f"Model: {myModel} | context window: {context_window or 'unknown'} tokens")

messages = []            # conversation history, sent in full every turn
turn = 0
prev_input_tokens = 0
cumulative_input = 0
cumulative_output = 0
history = []             # (turn, input_tokens, output_tokens, context_after) per turn


def bar(tokens, scale):
    """Text bar showing tokens as a fraction of scale."""
    filled = max(1, round(BAR_WIDTH * tokens / scale)) if tokens else 0
    return "#" * filled + "." * (BAR_WIDTH - filled)


def print_growth():
    """Table of how the context size grew across all turns so far."""
    # Bars use the largest turn as full width, so growth is visible even when
    # it is a tiny share of a very large context window
    biggest = max(h[3] for h in history)
    print("------- CONTEXT WINDOW GROWTH")
    print(f"  {'Turn':>4} {'Input':>8} {'Output':>7} {'Context':>8} {'% window':>9}  Size")
    for t, inp, out, ctx in history:
        pct = f"{100 * ctx / context_window:.3f}%" if context_window else "n/a"
        print(f"  {t:>4} {inp:>8} {out:>7} {ctx:>8} {pct:>9}  {bar(ctx, biggest)}")
    print(LINE)

while True:
    user_query = input("\nYou (blank or 'exit' to quit): ").strip()
    if user_query.lower() in ("", "exit", "quit"):
        break

    turn += 1
    messages.append({"role": "user", "content": user_query})

    print(f"\n{LINE}\n------- QUERY (turn {turn}): {user_query}\n{LINE}")

    message = client.messages.create(
        model=myModel,
        max_tokens=1000,
        messages=messages,
    )

    # keep the assistant reply so the next turn carries the whole conversation
    messages.append({"role": "assistant", "content": message.content})

    for block in message.content:
        if block.type == "text":
            print(f"------- RESPONSE:\n{block.text}\n{LINE}")

    print(f"------- FULL MESSAGE:\n{message.model_dump_json(indent=2)}\n{LINE}")

    usage = message.usage
    cumulative_input += usage.input_tokens
    cumulative_output += usage.output_tokens
    delta = usage.input_tokens - prev_input_tokens
    prev_input_tokens = usage.input_tokens

    print("------- CONTEXT / USAGE")
    print(f"  {'Turn':<32}{turn}")
    print(f"  {'Messages in history':<32}{len(messages)}")
    print(f"  {'Input tokens (context sent)':<32}{usage.input_tokens}")
    print(f"  {'Change vs previous turn':<32}{delta:+}")
    print(f"  {'Output tokens':<32}{usage.output_tokens}")
    print(f"  {'Total this turn':<32}{usage.input_tokens + usage.output_tokens}")
    print(f"  {'Cumulative input tokens':<32}{cumulative_input}")
    print(f"  {'Cumulative output tokens':<32}{cumulative_output}")
    print(f"  {'Stop reason':<32}{message.stop_reason}")

    # The context next turn = everything sent now + Claude's reply
    context_after = usage.input_tokens + usage.output_tokens
    history.append((turn, usage.input_tokens, usage.output_tokens, context_after))
    if context_window:
        print(f"  {'Context window used':<32}{context_after} / {context_window} "
              f"({100 * context_after / context_window:.3f}%)")
        print(f"  {'Remaining':<32}{context_window - context_after}")
    print(LINE)
    print_growth()

if history:
    print("\nFinal summary:")
    print_growth()
print("Bye!")
