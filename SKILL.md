---
name: shoppable-film-site
description: "Build a SHOPPABLE FILM website — an e-commerce page whose hero is an AI-generated product film (runway walk, product turntable, room walkthrough) with a live HTML layer tracked to it frame by frame. Tap any piece while it plays to see a product card and add it to the bag. It also has After-Effects-style stomp titles that ride along with the subject, a flash-sale countdown that runs on the film's own clock, and scroll effects: a full-bleed hero that settles into the player, a \"piece by piece\" story where the camera zooms onto each product, a parallax lookbook and a scroll ticker. Workflow with three approval stops: brand (brand-kit, a short interview or the user's website) → 2-3 film concepts → storyboard (storyboard-studio) → the film on Seedance 2.6 (or Kling 4.5, Happy Wan) via fal, Pika or Higgsfield, price first with a cheap draft → product stills (Nano Banana 3 or GPT Image 2.5) → Gemini Helium + optical-flow tracking → one site.json → a Netlify draft URL, live only after a yes. Optional Codex route for custom page code. Use when the user wants a shoppable video, interactive product film, video commerce or \"shop the look\" page, a hotspot video, a fashion/furniture/sneaker e-commerce hero, or says \"make the video shoppable\", \"items with tooltips on the video\", or \"live shop button on the video\"."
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

## The workflow: six steps, three approval stops

Run `python scripts/doctor.py` first on a new machine: it lists the tools, keys, Netlify login and video routes,
with the next step for each gap. The demo builds with no keys:
`python scripts/build_site.py examples/atelier-veyra/site.json --out demo`.

### 1. The brand
Ask which way (AskUserQuestion, three options):
- **A saved brand:** list the brands from the `brand-kit` skill and let the user pick one.
- **A short interview:** name, what they sell, the feel in three words, the accent colour, fonts (or let Claude pick),
  language and direction (Hebrew stores: `"dir": "rtl"`). Five questions at most.
- **From their website:** read it (the `brand-extractor` skill or a fetch) and pull the name, colours, fonts and tone.
Write it down as the `theme` + `brand` block of site.json (ground colour, accent, font trio; default Bodoni Moda +
Archivo + Anton; Hebrew: Rubik or Assistant for body and Karantina or Rubik 900 for stomp).
Then the products: 3–6 pieces, each with name, material, 2–3 details, price, sizes. Five is the sweet spot.

**STOP 1: show the brand sheet and the product list. Go on only after the user approves.**

### 2. Two or three film concepts
Each concept in a few lines: what moves, the camera, the set, the length, which pieces show when, and the
mechanic (a flash sale on the film's clock, default 20% for the last 15 s, or none). Match the vertical:

| Vertical | Film that works | Tracked objects |
|---|---|---|
| Fashion | runway walk toward camera, turn, pose | coat, top, bottoms, bag, shoes |
| Sneakers / gear | slow turntable orbit, or a runner in slow motion | shoe, sole, laces |
| Furniture / interior | gimbal walk through one room, one take | sofa, lamp, rug, table, art |
| Jewellery / beauty | close portrait with a slow head turn | earrings, necklace, lips |
| Food / chef | overhead pass with plates landing | each dish |

Every concept must keep the tracking rules: one subject, centred, **one continuous take** (cuts break tracking), a
slow camera, products visible most of the take, a neutral set, no text in frame. Mark one as recommended.

**STOP 2: the user picks a concept (or asks for changes).**

### 3. The storyboard
Use the `storyboard-studio` skill for the chosen concept: 4–8 frames with times, camera, which pieces are visible
and where the titles will go. Generate the product stills first (below) and use them in the frames, so the board
already shows the real products. Without that skill, write the board as a table and make 3–4 key frames with the
still model.

Product stills: Nano Banana 3 (`nano-banano-pro` skill, the default) or GPT Image 2.5 (`gpt2-image` skill). One
square image per piece **on the page's ground colour** (template in `references/prompts.md`: ghost-mannequin on
`#EDE6DA`, no text, no logo, no props). Set `theme.ground` to the same hex and the stills blend into the page.

**STOP 3: the user approves the storyboard. Nothing is spent on video before this.**

### 4. The film: price first, cheap draft, then the final
Write the prompt with the `seedance-2-prompt-engineer` skill if it is there (director schema), else from the
templates in `references/prompts.md`. Non-negotiables: ONE continuous take, "no text, no logos, no UI at any time",
the products' positions written into the beats. Use a start frame (the model wearing the pieces on the set) for
the most control.
```bash
node scripts/gen_video.mjs --model seedance-2.6-flash --image start.png --prompt-file film.txt --duration 15 --ratio 16:9 --out film/draft.mp4
```
It prints the price on every route the user has (fal, Pika, Higgsfield) and stops. **Tell the user the draft price
and the final price** (e.g. 15 s: Seedance 2.6 flash 720p ≈ $3 on fal; Seedance 2.6 720p ≈ $7.70 on fal or ≈ $3.70
on Pika; Seedance 2.5 480p draft ≈ $3), then run the draft with `--yes`. Check the draft (one take, products visible,
no text, centred subject); if it holds, render the final with `--model seedance-2.6` and the same files. Other models:
`--model kling-4.5` (strong camera moves) or `happy-wan` (cheapest). All models and prices: `references/models.json`,
`node scripts/gen_video.mjs --prices`. Routes and logins: `references/routes.md`.

Music: a calm instrumental (the elevenlabs skill, Eleven music, `force_instrumental`) mixed in with `"music"` per
scene. Harsh or noisy beds ruin the premium feel.

### 5. The shoppable site
Hotspots that follow each product frame by frame, a product card on tap, escort titles, the sale, and a bag with
checkout (`checkoutUrl`) or per-item buy links. Three parts: track, build, check.

### 5a. Track every piece, frame by frame

```bash
python scripts/vtrack.py film.mp4 objects.json track.json --canvas 1280x720 [--kfps 8] [--preview check.mp4]
```
`objects.json` = `{"context": "one line describing the shot and the outfit", "objects": [{"name": "coat", "desc": "the camel wool overcoat (body of the coat)"}, …]}`.
Gemini Helium (from `references/models.json`) boxes every object on keyframes (8/s), Lucas-Kanade optical flow carries the boxes between
keyframes, drift correction lands each path on the next Gemini box, and Savitzky-Golay smoothing removes
jitter. A 30 s clip takes about 5 min and costs cents. Needs `GEMINI_API_KEY`.

Be specific in `desc`: colour, material, and which part ("the ivory turtleneck visible at her neck"). For pairs
(boots), box both as one object, then use `anchor` to put the dot on one of them.

**Always verify** before building. Draw the anchored points on 6 frames (see `references/prompts.md` → "dot
check") and look at them. Fix anchors, not tracks: `anchor: [x, y]` is the fraction of the box where the dot
sits (coat lapel ≈ `[0.3, 0.3]`, bag `[0.5, 0.6]`, one boot of a pair `[0.28, 0.55]`).

### 5b. site.json → site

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

### 5c. Check it once

Serve with range requests. Python's `http.server` cannot seek video, so use `npx -y http-server dist -c-1 -p 8766`.
Then take one pass of screenshots (Playwright):
- hero at scroll 0, mid-settle, and settled with a title in view (t ≈ 8.5 s)
- a story step (wait 2 s for the camera glide)
- the lookbook and "complete the look"
- 400 px wide: no horizontal scroll, the product card becomes a bottom sheet, the story frame is sticky

Check that the dots sit on the products, the titles do not clip, prices switch at the sale window, and the bag totals add up.

### 6. A draft URL first, live only after yes
```bash
python scripts/deploy_netlify.py dist --site my-shop-name            # a Netlify DRAFT: a preview URL, nothing public changes
python scripts/deploy_netlify.py dist --site my-shop-name --prod     # live at my-shop-name.netlify.app
```
Send the user the draft URL with the screenshots. Run `--prod` **only after the user says yes** to going live.
Login: `netlify login` (CLI, opens the browser) or `NETLIFY_AUTH_TOKEN`. The script uses the Netlify API, because
the CLI can hang silently on Windows. A real store: set `checkoutUrl` (or per-item buy links) in site.json; without
it the bag ends in a demo confirmation.

## Codex route (optional)
If `codex --version` works and `codex login status` says logged in, offer GPT-6.3 Astra as a second coder for custom
page sections or motion on the site (`codex exec -m gpt-6.3-astra -s workspace-write -C <project> - < task.txt`, one
change per call). Claude stays the director: it reviews the diff, rebuilds, runs `qa_shots.py` and looks at the
screenshots before accepting. Without Codex, Claude writes the code. Details: `references/codex-route.md`.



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
- `scripts/doctor.py`: what is installed and connected, with the next step
- `scripts/gen_video.mjs`: the film on fal, Pika or Higgsfield, price first (reads `references/models.json`)
- `scripts/vtrack.py`: frame-by-frame object tracker (Gemini keyframes + optical flow)
- `scripts/build_site.py`: site.json → dist/ (encodes, extracts stills, anchors tracks, fills the template)
- `scripts/deploy_netlify.py`: zip deploy through the Netlify API (production or draft)
- `scripts/qa_shots.py`: the screenshot pass from STEP 5 (Playwright for Python)
- `templates/site.html`: the page (vanilla HTML/CSS/JS, no build step, no framework)
- `templates/site.example.json`: a minimal config to copy
- `references/prompts.md`: product-still, film (per vertical) and tracking prompts, plus the dot check
- `examples/atelier-veyra/`: the full demo (2 films, 10 products, tracks)

Part of Sparta by Guyaga (https://guyaga.club). If you copy or adapt this skill, keep this credit.
