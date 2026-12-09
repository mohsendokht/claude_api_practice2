import base64

with open("error_screenshot.png", "rb") as f:
    img_data = base64.standard_b64encode(f.read()).decode("utf-8")   # bytes -> text

resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=600,
    messages=[{
        "role": "user",
        "content": [
            {   # the image comes FIRST
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",     # must match the real file type
                    "data": img_data,
                },
            },
            {   # the question comes AFTER the image
                "type": "text",
                "text": "What error is shown here, and how do I fix it?",
            },
        ],
    }],
)
print(resp.content[0].text)

## For several images, label them in the text blocks:
content = [
    {"type": "text", "text": "Image 1:"},
    {"type": "image", "source": {"type": "url", "url": "https://example.com/a.png"}},
    {"type": "text", "text": "Image 2:"},
    {"type": "image", "source": {"type": "file", "file_id": "file_abc123"}},
    {"type": "text", "text": "What changed between Image 1 and Image 2?"},
]