import anthropic

#myModel = "claude-opus-5-5"
myModel = "claude-haiku-5-5"
client = anthropic.Anthropic()
query = "Hello Claude?"
#query = "What should I search for to find the latest developments in renewable energy?"
print(f"------- QUERY: {query}\n --------------------------------------")
message = client.messages.create(
     model=myModel,
     max_tokens=1000,
     messages=[
         {
             "role": "user",
             "content": query,
         }
     ],
 )

for block in message.content:
    if block.type == "text":
        #print(f"Response Content (text block): {block.text}")
        print(f"------- RESPONSE: {block.text}\n --------------------------------------")

print(f"------- FULL MESSAGE:\n {message.model_dump_json(indent=2)}")