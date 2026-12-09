# 1) Upload once
uploaded = client.files.upload(
    file=("contract.pdf", open("contract.pdf", "rb"), "application/pdf"),
)
file_id = uploaded.id                        # e.g. "file_011CNha8..."

# 2) Reference it in any request
resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1000,
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Summarize the termination clause."},
            {"type": "document",                     # PDFs and plain text use "document"
             "source": {"type": "file", "file_id": file_id}},
        ],
    }],
)

# 3) Clean up when you no longer need it
client.files.delete(file_id)

#################################
### container_upload and the code execution tool
from pathlib import Path

# 1) Upload with the Files API (same as Feature 11)
file_object = client.files.upload(file=Path("sales.csv"))

# 2) Enable the tool and attach the file with container_upload
response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=4096,
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Analyze this CSV and chart revenue by month."},
            {"type": "container_upload", "file_id": file_object.id},   # file goes into the container
        ],
    }],
    tools=[{"type": "code_execution_20250825", "name": "code_execution"}],  # both fields are fixed
)