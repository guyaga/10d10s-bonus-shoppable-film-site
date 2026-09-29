"""One screenshot pass over a built site (STEP 5). Serve dist with range requests first:
    npx -y http-server dist -c-1 -p 8766
    python qa_shots.py http://127.0.0.1:8766 out_dir
Writes hero_0 / hero_mid / settled / story / lookbook / complete (1440x900) and phone_top / phone_story (400x860),
and prints page errors and whether the page scrolls sideways on the phone."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

url, out = sys.argv[1], Path(sys.argv[2] if len(sys.argv) > 2 else "qa")
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")   # real Chrome plays H.264; bundled Chromium may not
    except Exception:
        b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2500)
    pg.screenshot(path=out / "hero_0.png")
    pg.evaluate("scrollTo(0, 300)"); pg.wait_for_timeout(400); pg.screenshot(path=out / "hero_mid.png")
    pg.evaluate("scrollTo(0, 800); document.querySelector('#vid').currentTime = SITE.scenes[0].items[1].reveal + .8")
    pg.wait_for_timeout(1400); pg.screenshot(path=out / "settled.png")
    pg.evaluate("document.querySelector('.step[data-i=\"1\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(2500)
    pg.screenshot(path=out / "story.png")
    for sel, name in (("#lookbook", "lookbook"), ("#complete", "complete")):
        pg.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block:'center'}})"); pg.wait_for_timeout(1200)
        pg.screenshot(path=out / f"{name}.png")
    pg.set_viewport_size({"width": 400, "height": 860}); pg.evaluate("scrollTo(0,0)"); pg.wait_for_timeout(800)
    pg.screenshot(path=out / "phone_top.png")
    pg.evaluate("document.querySelector('.step[data-i=\"0\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(2500)
    pg.screenshot(path=out / "phone_story.png")
    sw = pg.evaluate("document.documentElement.scrollWidth")
    b.close()
print("screenshots in", out.resolve())
print("page errors:", errs or "none")
print("phone sideways scroll:", "YES, fix it" if sw > 400 else "no")
