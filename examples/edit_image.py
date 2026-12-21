"""Nano Banana 3: edit and combine two images. Needs LOOPLING_API_KEY and Python 3.8 or later. Standard library only.

Send the images in `reference_images` (up to 14 public https PNG, JPEG or WebP links, 24 MB in all) and say in the
prompt what to change, naming each image by its place: the first image, the second image. References cost nothing
extra: one image at 1K costs the same with or without them. Leave `aspect_ratio` out and the model picks the shape
from your images and your prompt.
The two photographs are public files on Wikimedia Commons: put your own links in their place.
"""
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


generation = call(
    API,
    {
        "model": "nano-banana-3",
        "prompt": "Put the white cat from the second image on a rock at the edge of the lake in the first image, sitting and looking at the water, in the first image's morning light. Keep the mountains and the lake as they are.",
        "reference_images": [
            "https://upload.wikimedia.org/wikipedia/commons/c/c5/Moraine_Lake_17092005.jpg",
            "https://upload.wikimedia.org/wikipedia/commons/a/a3/June_odd-eyed-cat.jpg",
        ],
        "size": "1K",
    },
    {"Idempotency-Key": str(uuid.uuid4())},
)

while generation["status"] in ("queued", "running"):
    time.sleep(3)
    generation = call(f"{API}/{generation['id']}")
if generation["status"] != "succeeded":
    raise SystemExit((generation.get("error") or {}).get("message", generation["status"]))

image = generation["image"]
name = "cat-at-the-lake.png" if image["content_type"] == "image/png" else "cat-at-the-lake.jpg"
with urllib.request.urlopen(image["url"], timeout=60) as file, open(name, "wb") as out:
    out.write(file.read())
print(f"{name}: {image['width']}×{image['height']}, ${generation['price_usd']}")
