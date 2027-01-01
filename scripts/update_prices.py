#!/usr/bin/env python3
"""Rewrite the price tables in Markdown files from loopling's public model catalog.

    python3 scripts/update_prices.py README.md [more.md ...]

Reads https://loopling.ai/v1/models (no key needed) and rewrites every block between
`<!-- prices:start KIND key=value ... -->` and `<!-- prices:end -->`. Text outside the
markers is never touched. A file is written only when a figure changed or a new month
began; the date in a block moves only then, so a second run that day changes nothing.

An image model (`type: "image"`) is priced per image, by size: `pricing.usd_payg_per_image`. Its kinds:
  official  model=id                 A row a size: Google's standard price, ours, and how far below it ours is.
  line      model=id                 One sentence: the price per image, by size.
  rate      model=id size=S          The price of one image of a size.
  below     model=id                 How far below Google's standard price ours is: `23%`.
  cost      model=id size=S images=N What N images cost: their exact sum, rounded up to the cent once.
  per       model=id size=S usd=D    How many images D dollars buy.
  sizes     model=id                 The sizes on sale, in words: `1K and 2K`.
  ratios    model=id                 The fixed aspect ratios, as code: `1:1`, `16:9`, ...
  refs      model=id                 The most reference images one request takes.
  refbytes  model=id                 What all of one request's references may weigh, in MB.
  chars     model=id                 The longest prompt, in characters.
  days      model=id                 How many days an image is kept.

Video models (`type: "video"`, priced per second) are read for one kind:
  siblings  self=none [omit=node,film]
                                     Every video model on the same key, its price per second at its
                                     first resolution and where its code lives.

A model of any other type is left out. Standard library only. Exits non-zero, writing nothing,
when the catalog cannot be read or lacks a model a block names: before launch, that is
`nano-banana-3` itself, and every table stays as it was.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import math
import re
import sys
import urllib.request

CATALOG_URL = "https://loopling.ai/v1/models"
USER_AGENT = "loopling-price-tables/1.0 (GitHub Actions; +https://github.com/loopling-ai)"
RES_ORDER = ["480p", "720p", "1080p", "4k"]
SIZE_ORDER = ["1K", "2K", "4K", "8K"]
# Google's own standard price per image, read again on its page on January 1, 2027. The catalog holds ours alone.
OFFICIAL = {"nano-banana-3": {"1K": 0.0336, "2K": 0.0504, "4K": 0.113}}
BLOCK = re.compile(r"<!-- prices:start ([^>]*?) -->(.*?)<!-- prices:end -->", re.S)
DATE_IN_BLOCK = re.compile(r"read on ([A-Z][a-z]+ \d{1,2}, \d{4})")


class CatalogError(RuntimeError):
    pass


def fetch_catalog(url: str = CATALOG_URL) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def positive_prices(prices: object) -> bool:
    return isinstance(prices, dict) and bool(prices) and all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 for v in prices.values())


def models_by_id(catalog: dict) -> dict:
    """Video models with a usable price per second and image models with a usable price per image, by id.

    An image model priced another way (by its tokens) and a model of another type are left out; a video model
    without a usable price per second stops the run, as it does in every sibling repository."""
    data = catalog.get("data") if isinstance(catalog, dict) else None
    if not isinstance(data, list) or not data:
        raise CatalogError("the catalog has no models")
    out = {}
    for m in data:
        kind = m.get("type", "video")
        pricing = m.get("pricing") or {}
        if kind == "video":
            if not positive_prices(pricing.get("usd_payg_per_second")):
                raise CatalogError(f"{m.get('id')}: no usable price per second")
        elif kind == "image":
            if "usd_payg_per_image" not in pricing:
                continue
            if not positive_prices(pricing["usd_payg_per_image"]):
                raise CatalogError(f"{m.get('id')}: no usable price per image")
        else:
            continue
        out[m["id"]] = m
    return out


def usd(value: float, places: int = 4) -> str:
    return f"${value:,.{places}f}"


def res_label(res: str) -> str:
    return "4K" if res == "4k" else res


def human_date(day: dt.date) -> str:
    return f"{day.strftime('%B')} {day.day}, {day.year}"


def joined(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def source_line(day: str) -> str:
    return f"From [`/v1/models`]({CATALOG_URL}), read on {day}."


# ─── Image models: one price an image, by size ─────────────────────


def sizes_of(model: dict) -> list[str]:
    prices = model["pricing"]["usd_payg_per_image"]
    return [s for s in SIZE_ORDER if s in prices]


def image_model(model: dict) -> dict:
    if model.get("type") != "image":
        raise CatalogError(f"{model['id']}: not an image model")
    return model


def constraint(model: dict, key: str) -> int:
    value = (model.get("constraints") or {}).get(key)
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise CatalogError(f"{model['id']}: no {key}")
    return value


def percent_below(ours: float, theirs: float) -> int:
    """Whole percent, rounded down. (A tenth of a point of room: both prices are rounded to four places.)"""
    return math.floor((1 - ours / theirs) * 100 + 0.1)


def official_of(model: dict) -> dict:
    theirs = OFFICIAL.get(model["id"], {})
    missing = [s for s in sizes_of(model) if s not in theirs]
    if missing:
        raise CatalogError(f"{model['id']}: no official price at {', '.join(missing)}")
    return theirs


def render_official(model: dict, day: str) -> str:
    theirs, prices, rows = official_of(model), model["pricing"]["usd_payg_per_image"], []
    for s in sizes_of(model):
        gap = percent_below(prices[s], theirs[s])
        rows.append(f"| {model.get('label', model['id'])} | {s} | {usd(theirs[s])} | {usd(prices[s])} | " + (f"{gap}%" if gap > 0 else "–") + " |")
    return "\n".join([
        "| Model | Size | Google’s standard price | loopling | Below it |",
        "| --- | --- | ---: | ---: | ---: |",
        *rows, "",
        f"US dollars per image; ours includes the prompt, the reference images and the thinking. Ours from [`/v1/models`]({CATALOG_URL}), read on {day}; Google’s from its own page.",
    ])


def render_image_line(model: dict) -> str:
    prices = model["pricing"]["usd_payg_per_image"]
    return joined([f"{usd(prices[s])} an image at {s}" if i == 0 else f"{usd(prices[s])} at {s}" for i, s in enumerate(sizes_of(model))])


def render_image_rate(model: dict, size: str) -> str:
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    return usd(prices[size])


def render_below(model: dict) -> str:
    """How far below Google's standard price ours is: `23%`."""
    theirs = official_of(model)
    gaps = {percent_below(p, theirs[s]) for s, p in model["pricing"]["usd_payg_per_image"].items()}
    if min(gaps) <= 0:
        raise CatalogError(f"{model['id']}: not below the official price at every size")
    return f"{min(gaps)}%" if len(gaps) == 1 else f"{min(gaps)}% to {max(gaps)}%"


def whole(value: str, what: str) -> int:
    if not value.isdigit() or int(value) < 1:
        raise CatalogError(f"{what} must be a whole number from 1, got {value!r}")
    return int(value)


def render_image_cost(model: dict, size: str, images: str) -> str:
    """What N images cost: the balance counts whole cents and carries what each image's rounding up
    overpaid to the next, so N images cost their exact sum, rounded up to the cent once."""
    count = whole(images, "images")
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    cents = math.ceil(round(prices[size] * count * 100, 6))
    return usd(cents / 100, 2)


def render_per(model: dict, size: str, dollars: str) -> str:
    """How many images a sum buys: the most whose exact sum, rounded up to the cent, fits in it."""
    budget = whole(dollars, "usd")
    prices = model["pricing"]["usd_payg_per_image"]
    if size not in prices:
        raise CatalogError(f"{model['id']}: no price per image at {size}")
    micro = round(prices[size] * 1_000_000)
    count = (budget * 1_000_000) // micro
    while count and math.ceil(count * micro / 10_000) > budget * 100:
        count -= 1
    return f"{count:,}"


def render_ratios(model: dict) -> str:
    ratios = (model.get("constraints") or {}).get("aspect_ratios") or []
    if not ratios:
        raise CatalogError(f"{model['id']}: no aspect ratios")
    return ", ".join(f"`{r}`" for r in ratios)


def render_refbytes(model: dict) -> str:
    c = model.get("constraints") or {}
    total = c.get("max_total_reference_bytes") or c.get("max_reference_bytes")
    if not isinstance(total, int) or isinstance(total, bool) or total <= 0:
        raise CatalogError(f"{model['id']}: no reference byte limit")
    mb = total / (1024 * 1024)
    return f"{mb:g} MB"


# ─── Video models: the siblings on the same key ────────────────────

ORG = "https://github.com/loopling-ai"
MODEL_PAGE = "https://loopling.ai/developers/models"
# Where a model's examples live. The catalog does not say, so it is kept here; the first pattern that matches wins.
# A model with no entry links its model page, so a new one is listed the day the catalog lists it.
REPO_OF = (
    ("seedance-2.6*", "seedance-2.6-api"),
    ("seedance-2.0*", "seedance-2.0-api"),
    ("seedance-*", "seedance-2.5-api"),
    ("kling-4.5", "kling-4.5-api"),
    ("kling-4.0", "kling-4.0-api"),
    ("pixverse-v7", "pixverse-v7-api"),
    ("wan-3.0", "wan-3.0-api"),
    ("muse-video-2", "muse-video-2-api"),
    ("happywan", "happywan-api"),
    ("magi-2", "magi-2-api"),
)
NODE_REPO = "comfyui-loopling-video"
FILM_REPO = "ai-film-generator-api"


def code_link(model_id: str) -> str:
    for pattern, repo in REPO_OF:
        if fnmatch.fnmatchcase(model_id, pattern):
            return f"[{repo}]({ORG}/{repo})"
    return f"[Model page]({MODEL_PAGE}/{model_id})"


def length_of(model: dict) -> str:
    d = (model.get("constraints") or {}).get("duration_seconds") or {}
    return f"{d['min']}–{d['max']} s" if "min" in d and "max" in d else "–"


def render_siblings(models: list[dict], own: str, day: str, omit: str = "") -> str:
    """Every video model the key also reaches (`own`: an id or `prefix-*` to leave out, or `none`)."""
    left_out = set(filter(None, omit.split(",")))
    if left_out - {"node", "film"}:
        raise CatalogError(f"unknown omit {omit!r}")
    others = [m for m in models if m.get("type", "video") == "video" and (own == "none" or not fnmatch.fnmatchcase(m["id"], own))]
    if not others:
        raise CatalogError("the catalog lists no video model")
    rows = []
    for m in others:
        prices = m["pricing"]["usd_payg_per_second"]
        first = [r for r in RES_ORDER if r in prices][0]
        rows.append(f"| {m.get('label', m['id'])} | `{m['id']}` | {usd(prices[first])} at {res_label(first)} | {length_of(m)} | {code_link(m['id'])} |")
    tail = []
    if "node" not in left_out:
        tail.append(f"All of them as ComfyUI nodes: [{NODE_REPO}]({ORG}/{NODE_REPO}).")
    if "film" not in left_out:
        tail.append(f"The finished film from your script or a brief, on the same key: [loopling 1.1]({ORG}/{FILM_REPO}).")
    tail.append(source_line(day))
    return "\n".join([
        "| Model | `model` | From, per second | Length | Code |",
        "| --- | --- | ---: | --- | --- |",
        *rows,
        "",
        " ".join(tail),
    ])


# ─── Blocks ────────────────────────────────────────────────────────


def parse_params(spec: str) -> tuple[str, dict]:
    kind, *rest = spec.split()
    return kind, dict(p.split("=", 1) for p in rest)


def render_block(spec: str, catalog: dict, day: str) -> str:
    kind, params = parse_params(spec)

    def one(model_id: str) -> dict:
        if model_id not in catalog:
            raise CatalogError(f"{CATALOG_URL} does not list {model_id!r} (yet)")
        return image_model(catalog[model_id])

    if kind == "official":
        return render_official(one(params["model"]), day)
    if kind == "line":
        return render_image_line(one(params["model"]))
    if kind == "rate":
        return render_image_rate(one(params["model"]), params["size"])
    if kind == "below":
        return render_below(one(params["model"]))
    if kind == "cost":
        return render_image_cost(one(params["model"]), params["size"], params["images"])
    if kind == "per":
        return render_per(one(params["model"]), params["size"], params["usd"])
    if kind == "sizes":
        return joined([f"`{s}`" for s in sizes_of(one(params["model"]))])
    if kind == "ratios":
        return render_ratios(one(params["model"]))
    if kind == "refs":
        return str(constraint(one(params["model"]), "max_reference_images"))
    if kind == "refbytes":
        return render_refbytes(one(params["model"]))
    if kind == "chars":
        return f"{constraint(one(params['model']), 'max_prompt_chars'):,}"
    if kind == "days":
        return str(constraint(one(params["model"]), "retention_days"))
    if kind == "siblings":
        return render_siblings(list(catalog.values()), params["self"], day, params.get("omit", ""))
    raise CatalogError(f"unknown block kind {kind!r}")


def rewrite(text: str, catalog: dict, day: str, keep_dates: bool) -> str:
    def sub(match: re.Match) -> str:
        spec, inner = match.group(1), match.group(2)
        when = day
        if keep_dates:
            found = DATE_IN_BLOCK.search(inner)
            when = found.group(1) if found else day
        body = render_block(spec, catalog, when)
        if inner.startswith("\n"):  # a block on its own lines
            body = f"\n{body}\n"
        return f"<!-- prices:start {spec} -->{body}<!-- prices:end -->"

    return BLOCK.sub(sub, text)


def month_turned(text: str, today: str) -> bool:
    """Whether a block still shows a day of an earlier month than `today` ("January 1, 2027")."""
    shown = [DATE_IN_BLOCK.search(block.group(2)) for block in BLOCK.finditer(text)]
    return any(day.group(1).split()[::2] != today.split()[::2] for day in shown if day)


def update_file(path: str, catalog: dict, today: str) -> bool:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not BLOCK.search(text):
        print(f"{path}: no price blocks")
        return False
    # Same figures, and dates of this month: nothing to write.
    if rewrite(text, catalog, today, keep_dates=True) == text and not month_turned(text, today):
        print(f"{path}: no figure changed")
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(rewrite(text, catalog, today, keep_dates=False))
    print(f"{path}: prices rewritten, dated {today}")
    return True


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--catalog", help="read the catalog from this JSON file instead of the live URL")
    ap.add_argument("--date", help="the date to stamp, YYYY-MM-DD (default: today, UTC)")
    args = ap.parse_args(argv)
    try:
        if args.catalog:
            with open(args.catalog, encoding="utf-8") as f:
                raw = json.load(f)
        else:
            raw = fetch_catalog()
        catalog = models_by_id(raw)
        day = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(dt.timezone.utc).date()
        today = human_date(day)
        # Render every file before writing any, so a bad catalog leaves all of them as they were.
        for path in args.files:
            with open(path, encoding="utf-8") as f:
                rewrite(f.read(), catalog, today, keep_dates=False)
    except (OSError, ValueError, KeyError, CatalogError) as err:
        print(f"Price tables left as they were: {err}", file=sys.stderr)
        return 1
    for path in args.files:
        update_file(path, catalog, today)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
