"""Needs LOOPLING_API_KEY and Python 3.8 or later. Standard library only."""
import json
import os
import time
import urllib.error
import urllib.request
import uuid

API = "https://loopling.ai/v1/images/generations"
KEY = os.environ["LOOPLING_API_KEY"]


def call(url, body=None, headers=None):
    """GET, or POST a JSON body; the answer as a dict, or the API's own sentence when it refuses."""
    request = urllib.request.Request(
        url,
        data=None if body is None else json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as err:
        text = err.read().decode("utf-8", "replace")
        try:
            text = json.loads(text)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise SystemExit(f"HTTP {err.code}: {text}")


# 1. Submit. The same Idempotency-Key never starts a second image.
generation = call(
    API,
    {
        "model": "nano-banana-3",
        "prompt": "A paper lantern floating over a night harbour, warm light on the water, 35mm photograph",
        "size": "1K",
        "aspect_ratio": "16:9",
    },
    {"Idempotency-Key": str(uuid.uuid4())},
)

# 2. Poll every 3 seconds while it is queued or running.
while generation["status"] in ("queued", "running"):
    time.sleep(3)
    generation = call(f"{API}/{generation['id']}")
if generation["status"] != "succeeded":
    raise SystemExit((generation.get("error") or {}).get("message", generation["status"]))

# 3. Download. The link is signed for 15 minutes; the file is a JPEG or a PNG, as content_type says.
image = generation["image"]
name = "lantern.png" if image["content_type"] == "image/png" else "lantern.jpg"
with urllib.request.urlopen(image["url"], timeout=60) as file, open(name, "wb") as out:
    out.write(file.read())
print(f"{name}: {image['width']}×{image['height']}, ${generation['price_usd']}")
