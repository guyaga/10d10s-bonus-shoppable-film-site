"""Build a shoppable film site from a site.json config.

    python build_site.py path/to/site.json [--out dist] [--encode]

What it does
  * copies (or, with --encode / scene.encode, re-encodes to web H.264 + optional music bed) each scene's film
  * extracts the poster and the lookbook stills from the film with ffmpeg
  * converts product stills to 560px WebP
  * turns each tracked box path (vtrack.py output) into a per-frame hotspot point using the item's anchor
  * finds each piece's "best" moment (biggest on screen) for the story zoom and the product-card seek
  * fills templates/site.html and writes <out>/index.html (+ media/, items/, stills/, _headers)

Paths inside site.json are relative to the site.json file.
"""
import argparse
import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "templates" / "site.html"

DEFAULT_COPY = {
    "live": "Shop the show",
    "bag": "Bag", "bagTitle": "Your bag",
    "headline": "{scene}, <em>shoppable</em> as it plays",
    "stageLabel": "Film. Tap the dots to shop each piece.",
    "hint": "Tap a dot to shop what you see",
    "endsIn": "Offer<br>ends in", "shopNow": "Shop now",
    "endTitle": "The flash sale has closed.",
    "endText": "Replay the film to catch the window again, or see the next one.",
    "replay": "Replay", "seeNext": "See {scene}",
    "heroKicker": "Live · shoppable film", "heroTitle": "Shop the show.",
    "heroSub": "Every piece on screen is live. Tap it, pick a size, keep watching.",
    "scrollCue": "Scroll",
    "storyTitle": "Piece <em>by piece</em>",
    "addToBag": "Add to bag", "addToBagSale": "Add at the flash price",
    "chooseSize": "Choose a size first",
    "flashLocks": "Flash price locks when you add · {s}s left",
    "playFrom": "Play from", "pieces": "pieces",
    "completeTitle": "Complete<em>the look</em>",
    "total": "Total", "addLook": "Add the full look to bag", "addLookSale": "Add the look · {price}",
    "added": "{name} added to bag", "addedSale": "{name} added at the flash price", "addedLook": "{scene} added to bag",
    "emptyBag": "Your bag is empty.<br>Tap a dot in the film to shop a piece.",
    "priceLocked": "Flash price locked", "remove": "Remove",
    "subtotal": "Subtotal", "savings": "Flash sale savings", "shipping": "Shipping", "shippingValue": "Complimentary",
    "checkout": "Checkout", "doneTitle": "Order placed, in theory.",
    "doneText": "This is a concept store, so nothing was charged and nothing will ship.",
    "backToShow": "Back to the show",
    "soundOn": "Sound on", "soundOff": "Sound off",
}
DEFAULT_THEME = {
    "ground": "#EDE6DA", "paper": "#F6F1E8", "ink": "#16130F", "ink2": "#5E554A", "line": "#D3C8B6",
    "accent": "#D8321F", "accentInk": "#FFF4EE", "stage": "#0E0C0A",
    "fonts": {
        "display": ["Bodoni Moda", "Didot, 'Bodoni 72', Georgia, serif"],
        "body": ["Archivo", "'Helvetica Neue', Arial, sans-serif"],
        "stomp": ["Anton", "Impact, 'Arial Narrow', sans-serif"],
    },
    "fontsUrl": "https://fonts.googleapis.com/css2?family=Anton&family=Archivo:wdth,wght@62..125,300..800"
                "&family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400..900&display=swap",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr[-800:]}")
    return r.stdout


def probe_duration(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--out", default=None)
    ap.add_argument("--encode", action="store_true", help="re-encode every film to web H.264 (CRF 21, 24 fps, faststart)")
    a = ap.parse_args()

    cfg_path = Path(a.config).resolve()
    base = cfg_path.parent
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    out = Path(a.out).resolve() if a.out else base / "dist"
    if out.exists():
        shutil.rmtree(out)
    for d in ("media", "items", "stills"):
        (out / d).mkdir(parents=True, exist_ok=True)

    theme = {**DEFAULT_THEME, **cfg.get("theme", {})}
    theme["fonts"] = {**DEFAULT_THEME["fonts"], **cfg.get("theme", {}).get("fonts", {})}
    copy_ = {**DEFAULT_COPY, **cfg.get("copy", {})}
    sale = {"pct": 0.2, "window": [14.5, 29.5], "label": "Flash sale · 20% off", "sub": "the complete look", **cfg.get("sale", {})}
    titles = {"in": 1.75, "out": 0.32, "duringHero": False, **cfg.get("titles", {})}

    scenes = []
    for sc in cfg["scenes"]:
        sid = sc["id"]
        src = (base / sc["video"]).resolve()
        vid_out = out / "media" / f"{sid}.mp4"
        music = sc.get("music")
        if a.encode or sc.get("encode") or music:
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src)]
            if music:
                cmd += ["-i", str((base / music).resolve()), "-map", "0:v", "-map", "1:a", "-shortest"]
            dur = probe_duration(src)
            cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(sc.get("crf", 21)), "-r", "24", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", "-af", f"afade=t=out:st={max(0, dur - 1.5):.2f}:d=1.5",
                    str(vid_out)]
            run(cmd)
        else:
            shutil.copy(src, vid_out)
        duration = round(probe_duration(vid_out), 2)

        poster = out / "media" / f"{sid}.jpg"
        if sc.get("poster"):
            shutil.copy(base / sc["poster"], poster)
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(vid_out), "-frames:v", "1", "-q:v", "4", str(poster)])

        stills = []
        for n, st in enumerate(sc.get("stills", [])):
            st = st if isinstance(st, dict) else {"t": st}
            p = out / "stills" / f"{sid}_{n}.jpg"
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st["t"]), "-i", str(vid_out), "-frames:v", "1",
                 "-vf", "crop=ih*3/4:ih,scale=720:-1", "-q:v", "4", str(p)])
            stills.append({"t": st["t"], "caption": st.get("caption", ""), "img": f"stills/{p.name}"})

        tr = json.loads((base / sc["track"]).read_text())
        fps, (W, H) = tr["fps"], tr["canvas"]
        items, n_items = [], len(sc["items"])
        reveal_start, reveal_step = sc.get("revealStart", 4.5), sc.get("revealStep", 2.0)
        sale_win = sc.get("sale", sale["window"])
        for n, it in enumerate(sc["items"]):
            it = copy.deepcopy(it)
            key = it["key"]
            boxes = tr["objects"][it.get("track", key)]
            ax, ay = it.get("anchor", [0.5, 0.5])
            reveal = it.get("reveal", reveal_start + n * reveal_step)
            lo, hi = it.get("bestWindow", sc.get("bestWindow", [reveal + 1, duration - 1.5]))
            pts, best, best_a = [], reveal + 3, 0
            for f, b in enumerate(boxes):
                if not b or (b[3] - b[1]) < it.get("minHeight", 14):
                    pts += [-1, -1]
                    continue
                pts += [round(b[0] + (b[2] - b[0]) * ax), round(b[1] + (b[3] - b[1]) * ay)]
                t = f / fps
                area = (b[2] - b[0]) * (b[3] - b[1])
                if lo <= t <= hi and area > best_a:
                    best_a, best = area, t
            img_src = (base / it["img"]).resolve()
            img_out = out / "items" / f"{sid}_{key}.webp"
            if img_src.suffix.lower() == ".webp":
                shutil.copy(img_src, img_out)
            else:
                run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(img_src), "-vf", "scale=560:-1", "-q:v", "82", str(img_out)])
            sizes = it.get("sizes", ["One size"])
            items.append({
                "key": key, "word": it.get("word", key.upper()), "name": it["name"], "material": it.get("material", ""),
                "details": it.get("details", []), "price": it["price"], "side": it.get("side", "L" if n % 2 == 0 else "R"),
                "sizes": sizes, "defaultSize": it.get("defaultSize", sizes[len(sizes) // 2]), "img": f"items/{img_out.name}",
                "reveal": reveal, "best": round(best, 2), "zoom": it.get("zoom", 2.3), "pts": pts,
            })
        scenes.append({"id": sid, "label": sc.get("label", sid), "palette": sc.get("palette", ""), "blurb": sc.get("blurb", ""),
                       "video": f"media/{vid_out.name}", "poster": f"media/{poster.name}", "fps": fps, "W": W, "H": H,
                       "duration": duration, "sale": sale_win, "stills": stills, "items": items})

    brand = cfg["brand"]
    site = {"brand": brand, "currency": cfg.get("currency", {"code": "USD", "locale": "en-US"}), "copy": copy_,
            "sale": sale, "titles": titles, "scenes": scenes, "checkoutUrl": cfg.get("checkoutUrl")}
    fam = lambda k: f"\"{theme['fonts'][k][0]}\", {theme['fonts'][k][1]}"  # noqa: E731
    letter = brand["name"][:1].upper()
    fav = ("data:image/svg+xml," + quote(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" '
                                         f'fill="{theme["accent"]}"/><text x="16" y="23" font-size="20" text-anchor="middle" '
                                         f'fill="white" font-family="Georgia">{letter}</text></svg>'))
    html = TEMPLATE.read_text(encoding="utf-8")
    rep = {
        "__LANG__": cfg.get("lang", "en"), "__DIR__": cfg.get("dir", "ltr"),
        "__TITLE__": cfg.get("title", brand["name"]), "__DESCRIPTION__": cfg.get("description", copy_["heroSub"]),
        "__OG_IMAGE__": scenes[0]["poster"], "__FAVICON__": fav, "__FONTS_URL__": theme["fontsUrl"],
        "__GROUND__": theme["ground"], "__PAPER__": theme["paper"], "__INK__": theme["ink"], "__INK2__": theme["ink2"],
        "__LINE__": theme["line"], "__ACCENT__": theme["accent"], "__ACCENT_INK__": theme["accentInk"], "__STAGE__": theme["stage"],
        "__FONT_DISPLAY__": fam("display"), "__FONT_BODY__": fam("body"), "__FONT_STOMP__": fam("stomp"),
    }
    for k, v in rep.items():
        html = html.replace(k, v)
    html = html.replace("/*__DATA__*/", json.dumps(site, ensure_ascii=False, separators=(",", ":")))
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / "_headers").write_text("/media/*\n  Cache-Control: public, max-age=604800\n/items/*\n  Cache-Control: public, max-age=604800\n")
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"built {out}  ({len(scenes)} scene(s), {sum(len(s['items']) for s in scenes)} pieces, {size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
