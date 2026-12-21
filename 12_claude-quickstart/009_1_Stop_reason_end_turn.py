import anthropic
from anthropic.types import ToolParam
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()
# end_turn
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello!"}],
)
if response.stop_reason == "end_turn":
    # Process the complete response
    for block in response.content:
        if block.type == "text":
            print(block.text)

