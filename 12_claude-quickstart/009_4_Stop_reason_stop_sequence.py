import anthropic
from anthropic.types import ToolParam
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()
#stop_sequence:
client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    stop_sequences=["END", "STOP"],
    messages=[{"role": "user", "content": "Generate text until you say END"}],
)

if response.stop_reason == "max_tokens":
    # Response was truncated
    print("Response was cut off at token limit")
    
if response.stop_reason == "stop_sequence":
    print(f"Stopped at sequence: {response.stop_sequence}") 

