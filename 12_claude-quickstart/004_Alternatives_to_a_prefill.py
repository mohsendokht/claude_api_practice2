import anthropic
from dotenv import load_dotenv

load_dotenv()
LINE = "-" * 60
# ---------------------------
# The following example asks the prefill example’s multiple-choice question with no assistant message. 
# To keep any explanation out of the reply, the system prompt tells Claude to work out the answer in its thinking and give only the letter. 
# Thinking tokens count toward max_tokens, so the example sets that limit to 1024, not 1.
message = anthropic.Anthropic().messages.create(
    model="claude-opus-5-5",
    max_tokens=1024,
    system="Answer with only the letter of the correct option. Work it out in your thinking first. The reply is plain text with no Markdown and holds nothing but the answer.",
    messages=[
        {
            "role": "user",
            "content": "What is Latin for ant? (A) Apoidea, (B) Rhopalocera, (C) Formicidae",
        }
    ],
)
answer = next(
    (block.text.strip() for block in message.content if block.type == "text"), None
)
if answer not in ("A", "B", "C"):
    raise ValueError(f"Unexpected answer: {answer}")
print(answer)
print(f"------- FULL MESSAGE:\n{message.model_dump_json(indent=2)}\n{LINE}")