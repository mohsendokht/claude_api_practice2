import anthropic
from dotenv import load_dotenv

load_dotenv()
#---------------------------
# The following example runs on Claude Opus 4.5 and sets the format of a multiple-choice answer. 
# The prefill, The answer is (, ends right before the answer’s letter so that Claude writes the letter first. 
# Because the answer is one letter, the example also sets max_tokens to 1.

# NOTE: This example is for demonstration purposes only. It is not a recommended way to use the API in production.
# You will encounter a anthropic.BadRequestError: 400 This model does not support assistant message prefill. The conversation must end with a user message.
message = anthropic.Anthropic().messages.create(
    model="claude-haiku-5-5",
    max_tokens=1,
    messages=[
        {
            "role": "user",
            "content": "What is Latin for ant? (A) Apoidea, (B) Rhopalocera, (C) Formicidae",
        },
        {"role": "assistant", "content": "The answer is ("},
    ],
)
print(message)