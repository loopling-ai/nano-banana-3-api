// Needs LOOPLING_API_KEY and Node 18 or later. Run: node examples/quickstart.mjs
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
console.log('Submitted', gen.id)

// 2. Poll every 3 seconds while it is queued or running.
while (gen.status === 'queued' || gen.status === 'running') {
  await new Promise((r) => setTimeout(r, 3000))
  const poll = await fetch(`${API}/${gen.id}`, { headers })
  if (poll.status >= 429) { // on a 429 or a 5xx, read again
    await new Promise((r) => setTimeout(r, 5000))
    continue
  }
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
}
if (gen.status !== 'succeeded') throw new Error(gen.error?.message ?? gen.status)

// 3. Download. The link is valid for 7 days; the file is a JPEG or a PNG, as content_type says.
const name = gen.image.content_type === 'image/png' ? 'lantern.png' : 'lantern.jpg'
const file = await fetch(gen.image.url)
await fs.promises.writeFile(name, Buffer.from(await file.arrayBuffer()))
console.log(`${name}: ${gen.image.width}×${gen.image.height}, $${gen.price_usd}`)
