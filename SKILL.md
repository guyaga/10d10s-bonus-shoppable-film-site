---
name: shoppable-film-site
description: Build a SHOPPABLE FILM website — an e-commerce page whose hero is an AI-generated product film (runway walk, product turntable, room walkthrough) with a live HTML layer tracked to it frame by frame. Tap any piece while it plays to see a product card and add it to the bag. It also has After-Effects-style stomp titles that ride along with the subject, a flash-sale countdown that runs on the film's own clock, and scroll effects: a full-bleed hero that settles into the player, a "piece by piece" story where the camera zooms onto each product, a parallax lookbook and a scroll ticker. Pipeline: GPT Image 2/2.5 product stills → Seedance 2.5 hero film → Gemini + optical-flow tracking → one site.json → static site → Netlify. Use when the user wants a shoppable video, interactive product film, video commerce or "shop the look" page, a hotspot video, a fashion/furniture/sneaker e-commerce hero, or says "make the video shoppable", "items with tooltips on the video", or "live shop button on the video".
allowed-tools: Read, Write, Edit, Bash, Glob, AskUserQuestion
---

# Shoppable Film Site

A product film you can shop while it plays. The film is the hero. On top of it runs real HTML, synced to
`video.currentTime` and tracked to each product frame by frame:

- **Tracked hotspots:** a dot rides on every piece. Tap it: the film pauses and a product card opens (photo,
  material, details, sizes, Add to bag).
- **Escort titles:** on the beat, each piece gets a stomp word (Anton, ink outline, hard shadow), a red
  `01 / 05` tag and a mini product card that travel beside it, then blur out.
- **Flash sale on the film's clock:** during a set window a countdown runs, prices across the page drop and
  anything added keeps the flash price. Pause the film and the sale pauses too.
- **Scroll layer:**
  - the hero starts full-bleed with a giant title and settles into a framed player as you scroll
  - "Piece by piece": a sticky frame zooms the film onto each product as its step scrolls by
  - a parallax lookbook of film stills (click to jump the film to that moment)
  - a scroll-driven ticker
  - "Complete the look" with the total and one-tap "add everything"
- **Working bag:** lines, flash savings, total, and checkout (a demo confirmation, or `checkoutUrl` for a real store).

Live example: https://atelier-veyra-runway-shop.netlify.app · Example project: `examples/atelier-veyra/`
(builds with no API keys: `python scripts/build_site.py examples/atelier-veyra/site.json`).

> **The golden rule: the film and the product stills are designed together, for the page.** Product stills
> are shot on the page's exact ground colour, so they sit on the page with no box. The film is a clean plate
> with no text, one continuous take and the subject centred, because the page draws every title. Decide
> this before you generate anything.

---

## STEP 0: Refine with the user (always first)

Use **AskUserQuestion** to lock these four. Give opinionated options and mark one as recommended.

1. **The film.** What moves? Match it to the vertical:

   | Vertical | Film that works | Tracked objects |
   |---|---|---|
   | Fashion | runway walk toward camera, turn, pose (recommended) | coat, top, bottoms, bag, shoes |
   | Sneakers / gear | slow turntable orbit, or a runner in slow motion | shoe, sole, laces |
   | Furniture / interior | gimbal walk through one room, one take | sofa, lamp, rug, table, art |
   | Jewellery / beauty | close portrait with a slow head turn | earrings, necklace, lips |
   | Food / chef | overhead pass with plates landing | each dish |

2. **The pieces.** 3–6 products, each with name, material, 2–3 details, price, sizes. Five is the sweet spot.
3. **The brand.** Name, tag (season or collection), accent colour, font trio (display, body, stomp).
   Default trio: Bodoni Moda + Archivo + Anton. For Hebrew stores, use Rubik/Assistant for body and
   Karantina or Rubik 900 for stomp, and set `"dir": "rtl"`.
4. **The mechanic.** A flash sale on the film's clock (default: 20% for the last 15 s), or none (`"sale": {"pct": 0}`).
   Scenes: one, or several films as tabs (Look 07 / Look 08).

What gets great results:
- one subject, centred, in one continuous take (cuts break tracking)
- a slow camera
- products that stay visible for most of the take
- a neutral set, so the HTML layer reads

Avoid crowds, fast pans, props that cover the product, and anything with text in frame.

---

## STEP 1: Product stills (GPT Image 2 / 2.5)

Use the `gpt2-image` skill (2.5 `sunburst` for identity/edits, `flare` for speed). One square image per piece,
**on the page's ground colour**. The exact template is in `references/prompts.md`. It is the e-commerce
ghost-mannequin shot on `#EDE6DA`, with no text, no logo and no props. If you then set `theme.ground` to
that same hex, the stills blend into the page.

Generate the stills **before** the film and pass them as references to the film, so the product in the film
is the product in the card.

## STEP 2: The hero film (Seedance 2.5 recommended)

Use `seedance-2-prompt-engineer` (Mode A director schema) and `seedance-make-video` (`--v 2.5`, kie).
Templates per vertical are in `references/prompts.md`. Non-negotiables:
- **ONE continuous take** for the tracked part, with the subject centred and a slow camera.
- **Clean plate:** "no text, no logos, no UI at any time". The page draws all titles.
- Keep the products visible; write their positions into the beats (the sacred-object ledger).
- 720p is enough; the page encodes to 24 fps H.264 anyway. 15–30 s. A 30 s 720p take is ≈ $9.50 on kie.
- kie 2.5 contract: a first-frame image needs `aspect_ratio: "adaptive"`, and first/last frames cannot be
  combined with reference images. To use both, put the opening still first in `image_refs`
  ("plate-as-lead-reference").
- A start frame made with GPT Image (model wearing the pieces on the set) gives the most control.

Music: a calm instrumental (ElevenLabs music, `force_instrumental`) mixed in with `"music"` per scene.
Check it with a spectrum or loudness pass. Harsh or noisy beds ruin the premium feel.

## STEP 3: Track every piece, frame by frame

```bash
python scripts/vtrack.py film.mp4 objects.json track.json --canvas 1280x720 [--kfps 8] [--preview check.mp4]
```
`objects.json` = `{"context": "one line describing the shot and the outfit", "objects": [{"name": "coat", "desc": "the camel wool overcoat (body of the coat)"}, …]}`.
Gemini 3.7 Flash boxes every object on keyframes (8/s), Lucas-Kanade optical flow carries the boxes between
keyframes, drift correction lands each path on the next Gemini box, and Savitzky-Golay smoothing removes
jitter. A 30 s clip takes about 5 min and costs cents. Needs `GEMINI_API_KEY`.

Be specific in `desc`: colour, material, and which part ("the ivory turtleneck visible at her neck"). For pairs
(boots), box both as one object, then use `anchor` to put the dot on one of them.

**Always verify** before building. Draw the anchored points on 6 frames (see `references/prompts.md` → "dot
check") and look at them. Fix anchors, not tracks: `anchor: [x, y]` is the fraction of the box where the dot
sits (coat lapel ≈ `[0.3, 0.3]`, bag `[0.5, 0.6]`, one boot of a pair `[0.28, 0.55]`).

## STEP 4: site.json → site

Copy `templates/site.example.json` (or `examples/atelier-veyra/site.json`) next to your assets and fill it in.
Every string on the page is in `copy` (all keys are in `scripts/build_site.py → DEFAULT_COPY`), so the page
can be in any language.
```bash
python scripts/build_site.py site.json --out dist [--encode]
```
Per scene: `video`, `track`, `items[]`, optional `music` (mixes and encodes), `poster`, `stills` (times in
seconds; each becomes a 3:4 lookbook still), `revealStart`/`revealStep` (escort-title beats; put them on the
music's beat grid), `bestWindow` (where to look for each piece's biggest moment), and `sale` (the window).
Per item: `key`, `word`, `name`, `material`, `details`, `price`, `sizes`, `defaultSize`, `img`, `anchor`,
`side` (`L`/`R` = which side its escort title prefers), optional `track` (object name if it differs from
`key`) and `zoom` (story zoom level, default 2.3).

Timing that works for a 30 s film: titles at 4.5, 6.5, 8.5, 10.5 and 12.5 s (each holds 1.75 s), then the sale at
14.5–29.5 s. The last title clears exactly as the sale opens.

## STEP 5: Check it once, then ship

Serve with range requests. Python's `http.server` cannot seek video, so use `npx -y http-server dist -c-1 -p 8766`.
Then take one pass of screenshots (Playwright):
- hero at scroll 0, mid-settle, and settled with a title in view (t ≈ 8.5 s)
- a story step (wait 2 s for the camera glide)
- the lookbook and "complete the look"
- 400 px wide: no horizontal scroll, the product card becomes a bottom sheet, the story frame is sticky

Check that the dots sit on the products, the titles do not clip, prices switch at the sale window, and the bag totals add up.

Deploy:
```bash
python scripts/deploy_netlify.py dist --site my-shop-name            # production (creates the site if needed)
python scripts/deploy_netlify.py dist --site my-shop-name --draft    # preview URL only
```
This uses the Netlify API with `NETLIFY_AUTH_TOKEN`, or the token from `netlify login`. The CLI can hang
silently on Windows; the API path avoids that. Deploying publishes the site, so confirm with the user first.

---

## Gotchas (learned the hard way)

- **Video seeking needs HTTP range requests.** `python -m http.server` breaks the scrubber and the story zoom. Netlify is fine.
- **Autoplay is muted.** Keep the "Sound on" button; never autoplay with sound.
- **Cover mapping:** the stage uses `object-fit: cover`, so hotspot coordinates go through `mapPt()`, which
  handles the full-bleed hero, the 16:9 player and the 4:5 phone crop from one track.
- **Titles use container-query units (`cqw`),** so they scale with the stage as the hero settles. `.stage` has
  `container-type: size` and must always have an explicit height.
- **Jitter:** positions are interpolated between frames and smoothed each frame (factor 0.45). Seeks and
  pauses snap straight to the new position.
- **Animations with `fill: both` own `transform`.** For hover nudges on animated elements, use the separate
  `translate` or `scale` properties.
- **`[hidden]` needs `display: none !important`** when a class sets `display: grid` or `flex`.
- **Don't let the hero title fight the escort titles:** escort titles only run once the hero has settled.
  Set `"titles": {"duringHero": true}` to allow them earlier.
- **Keep text out of the film.** Burned-in AI text is unreadable and cannot be translated. The page draws it.
- **The file budget:** two 30 s films at CRF 21 ≈ 9–10 MB. Keep product WebP at 560 px.

## Files
- `scripts/vtrack.py`: frame-by-frame object tracker (Gemini keyframes + optical flow)
- `scripts/build_site.py`: site.json → dist/ (encodes, extracts stills, anchors tracks, fills the template)
- `scripts/deploy_netlify.py`: zip deploy through the Netlify API (production or draft)
- `scripts/qa_shots.py`: the screenshot pass from STEP 5 (Playwright for Python)
- `templates/site.html`: the page (vanilla HTML/CSS/JS, no build step, no framework)
- `templates/site.example.json`: a minimal config to copy
- `references/prompts.md`: product-still, film (per vertical) and tracking prompts, plus the dot check
- `examples/atelier-veyra/`: the full demo (2 films, 10 products, tracks)
