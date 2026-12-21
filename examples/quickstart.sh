#!/bin/bash
# Needs LOOPLING_API_KEY, curl and jq.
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
