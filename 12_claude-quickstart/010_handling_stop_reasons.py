import anthropic
from anthropic.types import ToolParam
from dotenv import load_dotenv

LINE = "-" * 60 
messages = []            # conversation history, sent in full every turn
myModel = "claude-haiku-5-5"
MAX_RESUMES = 5          # cap on automatic follow-up requests (pause_turn / tool_use)
container_id = None
myTools = [{"type": "code_execution_20250825", "name": "code_execution"}]

# -- main script starts here --         
load_dotenv()
client = anthropic.Anthropic()
def execute_tools(tool_name, content):
    """This script defines no tools, so every tool call is an error."""
    return f"[tool '{tool_name}' not implemented in this script]"

def get_text(response):
    """Join all text blocks of a response (there can be more than one)."""
    return "".join(block.text for block in response.content if block.type == "text")

def send_followup(response):
    """Re-send the whole conversation and keep the new assistant reply in history."""

    # If the tools ran in a container, send its ID back so its files are kept
    if response.container:
        container_id = response.container.id

    response = client.messages.create(
        model=myModel,
        max_tokens=1000,
        messages=messages,
        tools=myTools,  # type: ignore
        container=container_id
    )
    messages.append({"role": "assistant", "content": response.content})
    return response


def handle_tool_use(response, depth=0):
    """Claude asked to call a tool. This script defines no tools, so every call
    gets an error tool_result; Claude then answers without the tool.
    All tool_result blocks go back in ONE user message."""
    if depth >= MAX_RESUMES:
        return get_text(response) + "\n[stopped: too many tool calls in a row]"

    tool_results = [
        {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": execute_tools(block.name, response.content),
            "is_error": True,
        }
        for block in response.content
        if block.type == "tool_use"
    ]
    messages.append({"role": "user", "content": tool_results})
    return handle_response(send_followup(response), depth + 1)


def handle_truncation(response, depth=0):
    """The reply hit max_tokens and was cut off mid-way. Return what arrived,
    marked as incomplete (raise max_tokens, or ask Claude to continue)."""
    if depth >= MAX_RESUMES:
        return get_text(response) + f"\n[truncated: max_tokens reached - after {depth} tries]"

    full_response = ""
    full_response += next(
            (block.text for block in response.content if block.type == "text"), ""
        )    
    # Continue from where it left off
    messages.append({"role": "assistant", "content": full_response})
    messages.append({"role": "user", "content": "Please continue from where you left off."})
    return handle_response(send_followup(response), depth + 1)
    

def handle_context_limit(response):
    """The conversation filled the model's context window, so the reply stopped
    early. Return what arrived and say the history is too long."""
    return (
        get_text(response)
        + "\n[stopped: context window full - start a new conversation"
        " or remove older messages]"
        # Got the maximum possible tokens given input size
        + f"\n - Generated {response.usage.output_tokens} tokens (context limit reached)"
    )


def handle_pause(response, depth=0):
    """Long server-side work (e.g. server tools) paused the turn. The paused reply
    is already in history, so sending the conversation again lets Claude resume."""
    if depth >= MAX_RESUMES:
        return get_text(response) + "\n[stopped: turn still paused after several resumes]"
    return handle_response(send_followup(response), depth + 1)


def handle_refusal(response):
    """Claude declined for safety reasons. stop_details (when present) says why."""
    details = response.stop_details
    reason = ""
    if details is not None:
        reason = f" (category: {details.category}; {details.explanation})"
    return get_text(response) + f"\n[refused{reason}]"


def handle_response(response, depth=0):
    # depth counts automatic follow-up requests, so tool_use / pause_turn
    # chains cannot loop forever.
    match response.stop_reason:
        case "tool_use":
            return handle_tool_use(response, depth)
        case "max_tokens":
            return handle_truncation(response, depth)
        case "model_context_window_exceeded":
            return handle_context_limit(response)
        case "pause_turn":
            return handle_pause(response, depth)
        case "refusal":
            return handle_refusal(response)
        case _:
            # Handle end_turn and other cases
            return next(
                (block.text for block in response.content if block.type == "text"),
                "",
            )
        

def main():
    try:
        while True:
            user_query = input("\nYou (blank or 'exit' to quit): ").strip()
            if user_query.lower() in ("", "exit", "quit"):
                break
            
            messages.append({"role": "user", "content": user_query})

            print(f"\n{LINE}\n------- QUERY: {user_query}\n{LINE}")

            response = client.messages.create(
                model=myModel,
                max_tokens=1000,
                messages=messages,
                tools=myTools, # type: ignore
                container=container_id
            )

            # keep the assistant reply so the next turn carries the whole conversation
            messages.append({"role": "assistant", "content": response.content})

            response_text = handle_response(response)
            print(f"------- RESPONSE:\n{response_text}\n{LINE}")

        print("Bye!")
    except anthropic.APIStatusError  as e:
        # Handle actual errors
        match e.status_code:
            case 429:
                print("Rate limit exceeded")
            case 500:
                print("Server error")

if __name__ == "__main__":
    main()

# Sample runs:    
# 1-  what date is today?
# 2- write a python function to compute the fibonacci sequence
# 3- Use the code execution tool to find the 1,000th prime number.