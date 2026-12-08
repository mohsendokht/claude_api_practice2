# Example of avoiding output cut short. 
# For example if Some answers stop in the middle. Late in long chats, some replies are cut off or the app breaks.
# 
# Checks the size of history before sending.
# Uses a more suitable max_tokens.
# Handles the two stop reasons that mean the output was cut short.
MODEL = "claude-opus-5-5"
OUTPUT_BUDGET = 16000
WINDOW = 1_000_000

count = client.messages.count_tokens(model=MODEL, messages=history)

if count.input_tokens + OUTPUT_BUDGET > WINDOW:
    history = compact(history)

response = client.messages.create(
    model=MODEL,
    max_tokens=OUTPUT_BUDGET,
    thinking={"type": "adaptive"},
    messages=history,
)

if response.stop_reason == "model_context_window_exceeded":
    history = compact(history)
elif response.stop_reason == "max_tokens":
    ...  # raise OUTPUT_BUDGET, or ask for a shorter answer
else:
    history.append({"role": "assistant", "content": response.content})