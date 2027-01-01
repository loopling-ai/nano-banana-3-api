#!/bin/bash
# Needs LOOPLING_API_KEY, curl and jq.
R=$(curl -sS https://loopling.ai/v1/images/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: lantern-$(date +%s)" \
  -d '{
    "model": "nano-banana-3",
    "prompt": "A paper lantern floating over a night harbour, warm light on the water, 35mm photograph",
    "size": "1K",
    "aspect_ratio": "16:9"
  }')
ID=$(printf '%s' "$R" | jq -r '.id // empty')
echo "${ID:-$R}"

s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 3
  R=$(curl -sS -w '%{http_code}' https://loopling.ai/v1/images/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY")
  case "$R" in *429|*5??) continue ;; esac
  s=$(printf '%s' "${R%???}" | jq -r '.error.message // .status')
  s=${s:-running}
done

OUT=lantern.$(printf '%s' "${R%???}" | jq -r 'if .image.content_type == "image/png" then "png" else "jpg" end')
[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/images/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o "$OUT"
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
