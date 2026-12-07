import time

# 1) Build the requests. Each has a custom_id and normal Messages API params.
requests = [
    {
        "custom_id": f"ticket-{i}",
        "params": {
            "model": "claude-sonnet-5-5",
            "max_tokens": 200,
            "messages": [{"role": "user", "content": f"Classify this ticket: {text}"}],
        },
    }
    for i, text in enumerate(tickets)
]

# 2) Submit the batch
batch = client.messages.batches.create(requests=requests)

# 3) Poll until it ends (it runs in the background)
while True:
    batch = client.messages.batches.retrieve(batch.id)
    if batch.processing_status == "ended":
        break
    time.sleep(60)

# 4) Read the results. They can come back in ANY order, so use custom_id.
for item in client.messages.batches.results(batch.id):
    if item.result.type == "succeeded":
        print(item.custom_id, item.result.message.content[0].text)
    else:
        print(item.custom_id, "failed:", item.result.type)   # errored, canceled, or expired