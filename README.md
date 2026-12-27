# Nano Banana 3 API

Nano Banana 3 costs <!-- prices:start line model=nano-banana-3 -->$0.0258 an image at 1K and $0.0388 at 2K<!-- prices:end -->, pay as you go. <!-- prices:start below model=nano-banana-3 -->23%<!-- prices:end --> below official pay as you go, <!-- prices:start below model=nano-banana-3 tier=volume_20k -->29%<!-- prices:end --> from $5,000 of top-ups in 30 days. Google's list price: $0.0336 and $0.0504 (read December 20, 2026). The prompt, the reference images and the model's thinking are included, so you know the cost before you call.

**Same model. Less per image.**
Google's Nano Banana 3 by REST API: a prompt, and up to 14 images to edit or combine, in; one 1K or 2K image out. One key, three calls.

[In Claude Code, Codex and Cursor](#nano-banana-3-mcp-server-for-claude-code-codex-and-cursor) · [Get a key](https://loopling.ai/developers/keys) · [Model page](https://loopling.ai/developers/models/nano-banana-3) · [Every price](https://loopling.ai/developers/pricing) · [API docs](https://loopling.ai/developers/docs/images)

## Price per image

<!-- prices:start table models=nano-banana-3 -->
| Model | `model` | 1K | 2K | Reference images | Aspect ratios |
| --- | --- | ---: | ---: | --- | --- |
| Nano Banana 3 | `nano-banana-3` | $0.0258 | $0.0388 | up to 14 | 14, or `auto` |

US dollars per image, pay as you go; the prompt, the reference images and the thinking are included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 27, 2026.
<!-- prices:end -->

1,000 images cost <!-- prices:start cost model=nano-banana-3 size=1K images=1000 -->$25.80<!-- prices:end --> at 1K and <!-- prices:start cost model=nano-banana-3 size=2K images=1000 -->$38.80<!-- prices:end --> at 2K. $10 makes <!-- prices:start per model=nano-banana-3 size=1K usd=10 -->387<!-- prices:end --> images at 1K or <!-- prices:start per model=nano-banana-3 size=2K usd=10 -->257<!-- prices:end --> at 2K.
Your balance counts whole cents, so each image charges a whole number of them, and what rounding up leaves over comes off your next image: together, your images cost their exact sum, rounded up to the cent once.

<!-- prices:start volume model=nano-banana-3 -->
| Paid top-ups in the last 30 days | Below list | 1K | 2K |
| --- | ---: | ---: | ---: |
| Pay as you go | 23% | $0.0258 | $0.0388 |
| From $1,000 | 26% | $0.0248 | $0.0372 |
| From $5,000 | 29% | $0.0238 | $0.0357 |

Nano Banana 3, US dollars per image. Rates by what the account paid in top-ups in the 30 days before each request, applied from the next request and stepping back when the sum falls under a line. From $20,000 a month: custom pricing, quoted in writing by email. From [`/v1/models`](https://loopling.ai/v1/models), read on December 27, 2026.
<!-- prices:end -->

What the price includes, and what Google bills on top of its price: [Nano Banana 3 API pricing](https://loopling.ai/developers/guides/nano-banana-3-api-pricing).

The live list, no key needed:

```bash
curl https://loopling.ai/v1/models
```

## At a glance

| | Nano Banana 3 |
| --- | --- |
| `model` | `nano-banana-3` |
| Endpoint | `POST /v1/images/generations`, answered `202` at once with an `img_…` id |
| Size | <!-- prices:start sizes model=nano-banana-3 -->`1K` and `2K`<!-- prices:end --> (`1K` when you leave it out) |
| Aspect ratio | `auto` when you leave it out: the model chooses, from your images and your prompt. Or one of <!-- prices:start ratios model=nano-banana-3 -->`1:1`, `1:4`, `1:8`, `2:3`, `3:2`, `3:4`, `4:1`, `4:3`, `4:5`, `5:4`, `8:1`, `9:16`, `16:9`, `21:9`<!-- prices:end --> |
| Starts from | A prompt, or a prompt and images to edit or combine |
| Reference images | Up to <!-- prices:start refs model=nano-banana-3 -->14<!-- prices:end --> public `https` links, PNG, JPEG or WebP, <!-- prices:start refbytes model=nano-banana-3 -->24 MB<!-- prices:end --> in all |
| Prompt | Up to <!-- prices:start chars model=nano-banana-3 -->16,000<!-- prices:end --> characters |
| Out | One image a request, a JPEG or a PNG as the model made it: `content_type` says which |
| Ready | Usually 15 to 35 seconds after you submit |
| Kept | Until you delete it. `image.url` is valid for 7 days; read the generation again for a fresh one |
| Webhooks | `image.generation.succeeded` and `image.generation.failed` |
| At once | Up to 50 generations an account, images and videos together |

## What it does not take

Each of these answers `400` before anything is charged, with a sentence that says what to send instead.

- No 4K and no 8K: `1K` or `2K` (`invalid_size`).
- One image a request: there is no `n`. A field that isn't listed answers `unknown_parameter`.
- No more than 14 reference images (`invalid_references`), and each one a public `https` link (`invalid_reference_url`).
- No prompt longer than 16,000 characters (`invalid_prompt`).

References over 24 MB together, or one that can't be downloaded or read, end the image as `failed` with `invalid_reference`, at no charge.

Every model's limits: [Models & pricing](https://loopling.ai/developers/docs/models).

## Quickstart

### Nano Banana 3 MCP server for Claude Code, Codex and Cursor

Add our MCP server, sign in with your browser, and ask for an image in the chat, from words or from your own pictures. You need no API key, only one top-up, from $10.

```bash
claude mcp add --transport http --scope user loopling https://loopling.ai/mcp  # Claude Code
codex mcp add loopling --url https://loopling.ai/mcp  # Codex
```

Cursor, Gemini CLI, Claude's chat, and how to set what each may spend: [video and image generation MCP server](https://github.com/loopling-ai/video-generation-mcp).

### Nano Banana 3 from your own code

You need a loopling account with one completed top-up, then a key from [API keys](https://loopling.ai/developers/keys). Set it as `LOOPLING_API_KEY`.

As pasted, each quickstart makes one 1K image: <!-- prices:start rate model=nano-banana-3 size=1K -->$0.0258<!-- prices:end -->. Send `"size": "2K"` and it costs <!-- prices:start rate model=nano-banana-3 size=2K -->$0.0388<!-- prices:end -->.

### curl

```bash
# 1. Submit and keep the id (jq reads the JSON). The same Idempotency-Key never starts a second image.
R=$(curl -s https://loopling.ai/v1/images/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: lantern-$(date +%s)" \
  -d '{
    "model": "nano-banana-3",
    "prompt": "A paper lantern floating over a night harbour, warm light on the water, 35mm photograph",
    "size": "1K",
    "aspect_ratio": "16:9"
  }')
ID=$(echo "$R" | jq -r '.id // empty')
[ -n "$ID" ] || echo "$R"

# 2. Poll every 3 seconds while it is queued or running.
s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 3
  G=$(curl -s https://loopling.ai/v1/images/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY")
  s=$(echo "$G" | jq -r '.status // .error.message')
done

# 3. Download the image (a JPEG or a PNG, as content_type says), or say how it ended.
if [ "$s" = succeeded ]; then
  [ "$(echo "$G" | jq -r '.image.content_type')" = image/png ] && OUT=lantern.png || OUT=lantern.jpg
  curl -fL https://loopling.ai/v1/images/generations/$ID/content \
    -H "Authorization: Bearer $LOOPLING_API_KEY" \
    -o "$OUT"
fi
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
```

`GET /v1/images/generations/{id}/content` answers `302` to the file, `409` before it is ready and `410` once it is closed or deleted.

### Python

Python 3.8 or later. Standard library only: no package to install.

```python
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

# 3. Download. The link is valid for 7 days; the file is a JPEG or a PNG, as content_type says.
image = generation["image"]
name = "lantern.png" if image["content_type"] == "image/png" else "lantern.jpg"
with urllib.request.urlopen(image["url"], timeout=60) as file, open(name, "wb") as out:
    out.write(file.read())
print(f"{name}: {image['width']}×{image['height']}, ${generation['price_usd']}")
```

### Node

Node 18 or later. No package to install.

```javascript
import crypto from 'node:crypto'
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/images/generations'
const key = process.env.LOOPLING_API_KEY
if (!key) throw new Error('Set LOOPLING_API_KEY first.')
const headers = { Authorization: `Bearer ${key}` }

// 1. Submit. The same Idempotency-Key never starts a second image.
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json', 'Idempotency-Key': crypto.randomUUID() },
  body: JSON.stringify({
    model: 'nano-banana-3',
    prompt: 'A paper lantern floating over a night harbour, warm light on the water, 35mm photograph',
    size: '1K',
    aspect_ratio: '16:9',
  }),
})
let gen = await res.json()
if (!res.ok) throw new Error(gen.error?.message ?? `HTTP ${res.status}`)

// 2. Poll every 3 seconds while it is queued or running.
while (gen.status === 'queued' || gen.status === 'running') {
  await new Promise((r) => setTimeout(r, 3000))
  const poll = await fetch(`${API}/${gen.id}`, { headers })
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
}
if (gen.status !== 'succeeded') throw new Error(gen.error?.message ?? gen.status)

// 3. Download. The link is valid for 7 days; the file is a JPEG or a PNG, as content_type says.
const name = gen.image.content_type === 'image/png' ? 'lantern.png' : 'lantern.jpg'
const file = await fetch(gen.image.url)
await fs.promises.writeFile(name, Buffer.from(await file.arrayBuffer()))
console.log(`${name}: ${gen.image.width}×${gen.image.height}, $${gen.price_usd}`)
```

### What a finished image reads

```json
{
  "id": "img_0b9f6c1e-5d3a-4c1b-9d57-2f1f4f0f7a10",
  "object": "image.generation",
  "status": "succeeded",
  "model": "nano-banana-3",
  "price_usd": 0.0258,
  "usd_payg_charged": 0.03,
  "usd_payg_credit": 0.0042,
  "image": {
    "url": "https://…",
    "expires_at": "2026-12-20T08:28:10.000Z",
    "content_type": "image/jpeg",
    "size_bytes": 1210344,
    "width": 1376,
    "height": 768
  }
}
```

`price_usd` is the image's exact price; `usd_payg_charged` is the whole cents it took from your balance, and what rounding up leaves over comes off your next image. `usd_payg_credit` is what your account has left over after this image, a running balance: read the latest one, don't add them up.

### Edit and combine images, in Python

Send the images in `reference_images` and say in the prompt what to change, naming each one by its place: the first image, the second image. References cost nothing extra. Leave `aspect_ratio` out and the model takes the shape from your images and your prompt. This is the request in [`edit_image.py`](examples/edit_image.py), which polls and downloads as the quickstart does:

```python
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
```

As pasted, one 1K image from two references: <!-- prices:start rate model=nano-banana-3 size=1K -->$0.0258<!-- prices:end -->. The two photographs are public files on Wikimedia Commons; put your own links in their place.

### Webhooks

Add `"webhook_url": "https://…"` to the request and loopling posts the generation to your server the moment it ends: `image.generation.succeeded` with `data.image` and its link, or `image.generation.failed` with `data.error`. Each delivery is signed the Standard Webhooks way: [Webhooks](https://loopling.ai/developers/docs/webhooks).

## Failed images

A failed image reads `status: "failed"` with the reason in `error`, and costs nothing.

| `error.code` | What happened | Send it again? |
| --- | --- | --- |
| `invalid_reference` | A reference image couldn't be downloaded or read; `message` says which and why. | After you fix that image. |
| `provider_failed` | The model made no image: its content check refused the prompt or a reference, or it was busy. | If it was busy, in a minute. If it was refused, change the prompt or the image first. |
| `delivery_failed` | The image couldn't be delivered. | Yes. |
| `generation_interrupted` | The generation was cut off. | Yes. |

After a failed image, send it again under a new `Idempotency-Key`. The same request under the same key returns the image it started, never a second one: [Idempotency](https://loopling.ai/developers/docs/idempotency).

## Examples

The same code as files: [`quickstart.sh`](examples/quickstart.sh), [`quickstart.py`](examples/quickstart.py), [`quickstart.mjs`](examples/quickstart.mjs) and [`edit_image.py`](examples/edit_image.py).

## Questions

### What does the Nano Banana 3 API cost per image?

Pay as you go, <!-- prices:start line model=nano-banana-3 -->$0.0258 an image at 1K and $0.0388 at 2K<!-- prices:end -->. One price an image, by size: the prompt, the reference images and the thinking are included, and a failed image costs nothing.

### How much below Google's price is it?

<!-- prices:start below model=nano-banana-3 -->23%<!-- prices:end --> pay as you go, against Google's list price of $0.0336 an image at 1K and $0.0504 at 2K (read December 20, 2026). From $1,000 of top-ups in 30 days, <!-- prices:start below model=nano-banana-3 tier=volume_5k -->26%<!-- prices:end -->; from $5,000, <!-- prices:start below model=nano-banana-3 tier=volume_20k -->29%<!-- prices:end -->.

### What do 1,000 Nano Banana 3 images cost?

<!-- prices:start cost model=nano-banana-3 size=1K images=1000 -->$25.80<!-- prices:end --> at 1K and <!-- prices:start cost model=nano-banana-3 size=2K images=1000 -->$38.80<!-- prices:end --> at 2K, pay as you go. From $1,000 of top-ups in 30 days, an image costs <!-- prices:start rate model=nano-banana-3 size=1K tier=volume_5k -->$0.0248<!-- prices:end --> at 1K.

### How do I get a Nano Banana 3 API key?

Sign in at [loopling.ai](https://loopling.ai/developers/keys) with Google or an emailed link, make one top-up, and create a key. No waitlist and no contract. Then send `"model": "nano-banana-3"` to `POST /v1/images/generations`.

### Can Nano Banana 3 edit an image or combine several?

Yes. Send up to 14 images in `reference_images` and say in the prompt what to change, naming each by its place. The price is the same as an image from a prompt alone: [Edit and combine images, in Python](#edit-and-combine-images-in-python).

### Which sizes and aspect ratios does it take?

`1K` or `2K`, in 14 aspect ratios from `1:8` to `8:1`, or `auto`, where the model chooses the shape from your images and your prompt.

### How do I call Nano Banana 3 from Python?

POST the request to `/v1/images/generations` and poll the `img_…` id it returns until `status` reads `succeeded`, then download `image.url`. The [Python quickstart](#python) is the whole script, on the standard library alone; the [Python guide](https://loopling.ai/developers/docs/python) has more.

### Can I use the OpenAI SDK with Nano Banana 3?

Yes. Change the address, the key and the model. The finished image comes back in the answer:

```python
import base64
import os

from openai import OpenAI

client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
result = client.images.generate(
    model="nano-banana-3",
    prompt="A quiet greenhouse at dawn, transparent watercolor",
    size="1536x1024",
)
with open(f"greenhouse.{result.output_format}", "wb") as file:
    file.write(base64.b64decode(result.data[0].b64_json))
```

As pasted: one image at 1K, <!-- prices:start rate model=nano-banana-3 size=1K -->$0.0258<!-- prices:end -->. `client.images.edit` works from your own images. What it reads and what it refuses: [In apps made for OpenAI's images](https://loopling.ai/developers/docs/images#sec-openai).

### How long are images kept?

Until you delete them. `image.url` is valid for 7 days: read the generation again for a fresh link, or call `GET /v1/images/generations/{id}/content`.

## What you don't pay for

- A failed image. It reads `failed`, and the price held when you submitted comes back in full.
- The prompt, the reference images or the model's thinking: one price an image.
- A deposit or a processing fee.
- Credit that expires. Yours doesn't.

Images carry no loopling watermark and are kept until you delete them.

## Same key, Seedream

ByteDance's Seedream makes and edits images on the same endpoint, at sizes of its own: Seedream 5.5 costs <!-- prices:start line model=seedream-5.5 -->$0.0269 an image at 2K<!-- prices:end -->, and Seedream 5.0 Flash <!-- prices:start rate model=seedream-5.0-flash size=2K -->$0.0138<!-- prices:end --> at 1.5K or 2K. All five, with code: [seedream-api](https://github.com/loopling-ai/seedream-api).

## Same key, video models

<!-- prices:start siblings self=none -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| PixVerse V7 | `pixverse-v7` | $0.0270 at 480p | 4–60 s | [pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api) |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1690 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Muse Video 2 | `muse-video-2` | $0.0616 at 720p | 4–30 s | [muse-video-2-api](https://github.com/loopling-ai/muse-video-2-api) |
| Kling 4.5 | `kling-4.5` | $0.0295 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.0905 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| HappyWan | `happywan` | $0.0385 at 480p | 2–45 s | [happywan-api](https://github.com/loopling-ai/happywan-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0775 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). The finished film from your script or a brief, on the same key: [loopling 1.1](https://github.com/loopling-ai/ai-film-generator-api). From [`/v1/models`](https://loopling.ai/v1/models), read on December 27, 2026.
<!-- prices:end -->

---

loopling is an independent API provider, not affiliated with the models' makers.
