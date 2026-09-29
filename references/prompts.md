# Prompts that produced the live demo

These are the exact prompts behind https://atelier-veyra-runway-shop.netlify.app. Swap the nouns; keep the structure.

## 1. Product stills (GPT Image 2 / 2.5): one per piece

```
<ONE SENTENCE: the item, colour, material, cut, hardware>. Luxury fashion e-commerce product photograph, the single
item centered and floating as a clean ghost-mannequin or flat studio shot, on a seamless warm ivory-sand background
(#EDE6DA), soft large diffused key light from the upper left, gentle natural shadow beneath, true-to-life fabric
texture, crisp edges, photorealistic, square composition with generous margins. Absolutely no text, no logos, no
labels, no tags, no props, no people.
```
Examples:
- `Oversized double-breasted camel wool coat, long to below the knee, wide notched lapels, dropped shoulders, tortoiseshell buttons, soft brushed wool.`
- `Pair of black polished leather pointed-toe ankle boots with a slim 7 cm block heel, shown at a three-quarter angle.`
- `Large soft tan suede tote bag with two slim leather top handles and minimal stitching, no hardware logos.`

Set `theme.ground` in site.json to the same hex as the photo background (`#EDE6DA`), so the stills blend into the page.
For furniture, use a room-tone ground (e.g. `#E9E4DC`) and "floating studio shot, three-quarter view".

## 2. The model or set (a start frame, with the stills as references)

```
Image 1 to Image 5 are the exact garments to be worn, reproduce each one faithfully (colour, cut, fabric, buttons,
hardware): Image 1 the camel double-breasted overcoat worn open, Image 2 the ivory silk rib turtleneck under it,
Image 3 the black pleated wide-leg trousers, Image 4 the small black structured top-handle bag carried in her left
hand, Image 5 the black pointed ankle boots. Fashion-week runway photograph: a tall original female model in her
mid-twenties, short sleek dark bob, natural minimal makeup, neutral confident expression, walking straight toward
the camera down the centre of a long ivory runway, mid-stride, full body visible from head to boots with space above
and below. Warm ivory runway floor, soft spotlights from above, audience seated in shadow on both sides as soft
bokeh, a pale sand-coloured backdrop at the far end. Shot from the end of the runway at eye level, 85mm lens,
shallow depth of field, editorial fashion photography, photorealistic, 16:9. No text, no logos, no signage, no
captions anywhere.
```
Then make the actual **first frame** by editing this image: "Change only her position: she is far away at the very
back of the runway … small in the frame (her full body about one quarter of the frame height), centred." For a
second look in the same set: "Image 1 is the exact reference for the SCENE ONLY … Replace the woman with a
completely different original model …" plus the new garments as Images 2–6.

## 3. The hero film (Seedance 2.5, Mode A, one take)

### Fashion runway, 30 s (the demo)
```
SCENE CONTEXT: Fashion-week runway, one continuous 30-second take of a single model: she walks the full runway from
the back to the front, spins, then holds poses. Clean plate for shoppable graphics and a countdown added in post.
Zero dialogue.
FIRST FRAME: The attached image exactly: <the model and every garment, one sentence>, far away at the back of a
long ivory runway between two seated audiences.
FORMAT: One continuous shot, no cuts.
0.0-12.0s: She walks the whole length of the runway straight toward the camera with a confident, fluid runway
stride, coat swinging open with each step, bag swinging gently from her left hand, gaze fixed ahead. She grows
steadily larger in frame as she approaches. Camera flashes pop in the audience.
12.0-15.0s: She stops at the front of the runway, her full body from head to boots still inside the frame, and
performs one smooth full 360-degree spin on the spot; the open coat flares out wide with the turn and settles.
15.0-20.0s: She faces the camera, sets her weight on one hip, right hand on her hip, holds the pose with a subtle
breath and a slow blink, looking straight into the lens.
20.0-25.0s: She slowly turns to a three-quarter angle to her left, lifts the bag slightly to show it, then turns
back to face the camera.
25.0-30.0s: She turns to a three-quarter angle to her right, glances over her shoulder at the lens, then faces the
camera again with a calm confident expression, subtle sway, never frozen.
CAMERA: Locked-off camera at the end of the runway at chest height with an extremely slow push-in over the whole
take. Her full body, head to boots, stays inside the frame at all times. FORBIDDEN: cuts, whip-pans, zoom punches, shake.
PERFORMANCE: Poised, elegant, neutral-to-confident expression, no waving, no talking.
PHYSICS: Real fabric weight: heavy wool coat swings with inertia and flares during the spin, trouser legs flow,
leather bag swings on its handle.
LIGHTING: Soft warm overhead runway spotlights, constant; sporadic white camera flashes from the audience.
AUDIO: Heels clicking on the runway, rustle of the audience, camera shutter clicks, a soft murmur after the spin.
Absolutely no music, no voices.
POSITIVE LOCKS: Exactly one model on the runway for the whole take. Every garment stays identical to the first
frame for all 30 seconds. Exactly one full spin, only at 12-15s. No text, no logos, no signage, no UI at any time.
```
The structure maps to the page: the walk (0–12 s) carries the escort titles, the spin is the turn, and the poses
(15–30 s) are where the flash sale runs while every piece is big and still.

### Furniture / interior, 18–30 s
```
SCENE CONTEXT: Interior-design brand film, one continuous FPV drone glide through a luxury living room. Clean plate
for shoppable graphics added in post. No people.
FIRST FRAME: The attached image exactly: <the room and every product>.
FORMAT: ONE SINGLE UNBROKEN CONTINUOUS TAKE. Absolutely no cuts, no dissolves, no fades, no transitions, no jump in
time or position.
0.0-3.0s: the drone glides forward from the hallway into the room at about one metre height.
3.0-9.0s: it arcs smoothly past the sofa and low over the coffee table and the rug, revealing each piece in turn.
9.0-14.0s: it curves right past the lounge chair, under the arc lamp and beside the olive tree.
14.0-18.0s: it slows and settles on a wide view of the whole room.
CAMERA: smooth stabilised gimbal, constant graceful speed, gentle turns. FORBIDDEN: cuts, shake, fast whips.
LIGHTING: soft morning sun through sheer curtains, consistent.
AUDIO: faint room tone, curtains moving. Absolutely no music, no voices, no speech.
POSITIVE LOCKS: one continuous camera path, the same room from start to end; no people; every furniture piece stays
identical to the first frame. No text, no logos, no brand marks, no UI at any time.
```
End on a **settled wide view**; that's where the sale and "shop the room" run. Seedance sometimes cuts in
interiors, so repeat the one-take clause (as above) and regenerate if it cuts. Tracking needs continuity.

### Sneaker / product turntable, 15 s
```
SCENE CONTEXT: Sneaker product film, 15 seconds. Clean plate for shoppable graphics added in post. No people.
FIRST FRAME: The attached image exactly: <the product in the set>.
FORMAT: One continuous shot, no cuts.
0.0-6.0s: the sneaker rotates slowly on a turntable, rim light gliding over the knit, sole and heel.
6.0-10.0s: the camera eases in toward the midsole and the laces while the rotation continues.
10.0-15.0s: it settles in a hero three-quarter view, perfectly still.
CAMERA: slow smooth orbit and push-in. FORBIDDEN: cuts, shake.
LIGHTING: dramatic rim light and soft top light, consistent.
AUDIO: soft studio room tone. Absolutely no music, no voices.
POSITIVE LOCKS: exactly one sneaker, always the same design. No text, no logos, no brand marks, no UI at any time.
```
For a single product, the "pieces" are its features (upper, midsole, plate, outsole), each with a price-free
card, plus variants (colourways) as sizes.

## 4. Tracking objects (vtrack.py)

```json
{"context": "A fashion model walks from the far end of a runway toward the camera, spins once, then poses; she wears a camel open coat, ivory turtleneck, black wide trousers, black ankle boots and carries a small black top-handle bag.",
 "objects": [
  {"name": "coat", "desc": "the camel wool overcoat (body of the coat)"},
  {"name": "knit", "desc": "the ivory turtleneck visible at her neck and chest"},
  {"name": "trousers", "desc": "the black wide-leg trousers"},
  {"name": "bag", "desc": "the small black leather top-handle bag"},
  {"name": "boots", "desc": "her black pointed ankle boots (both feet as one box)"}]}
```
Rules: one line of context, one object per product, and the visible part only ("visible at her neck"). Pairs
count as one box.

## 5. The dot check (always run it before building)

```python
import json, cv2, numpy as np
tr = json.load(open("track.json")); cap = cv2.VideoCapture("film.mp4")
anchors = {"coat": (0.30, 0.30), "knit": (0.5, 0.5), "trousers": (0.5, 0.4), "bag": (0.5, 0.6), "boots": (0.28, 0.55)}
tiles = []
for t in [6, 9, 12, 16, 20, 26]:
    f = int(t * tr["fps"]); cap.set(cv2.CAP_PROP_POS_FRAMES, f); ok, fr = cap.read()
    for k, (ax, ay) in anchors.items():
        b = tr["objects"][k][f]
        if b:
            x, y = int(b[0] + (b[2] - b[0]) * ax), int(b[1] + (b[3] - b[1]) * ay)
            cv2.circle(fr, (x, y), 9, (40, 50, 230), -1); cv2.putText(fr, k, (x + 12, y + 5), 0, .7, (255, 255, 255), 2)
    tiles.append(cv2.resize(fr, (640, 360)))
cv2.imwrite("dots.jpg", np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:])]))
```
Look at `dots.jpg`. If a dot sits on the floor between two feet or on the background, move its anchor.
