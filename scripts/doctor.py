"""What this machine has for the shoppable film site, and the next step in plain words.  python scripts/doctor.py
No paid calls."""
import importlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def line(ok, name, nxt=""):
    print(f"  [{'OK  ' if ok else '----'}] {name}" + ("" if ok else f"  ->  {nxt}"))


print("Shoppable Film Site: setup check\n\nTools")
line(sys.version_info >= (3, 10), "python 3.10+", "install Python 3.10 or newer")
line(bool(shutil.which("ffmpeg")), "ffmpeg", "install ffmpeg (https://ffmpeg.org/download.html) and reopen the terminal")
line(bool(shutil.which("node")), "node (npx http-server, gen_video.mjs)", "install Node.js 18+ from https://nodejs.org")
for mod, pip in (("cv2", "opencv-python"), ("numpy", "numpy"), ("scipy", "scipy"), ("google.genai", "google-genai"), ("playwright", "playwright")):
    try:
        importlib.import_module(mod)
        line(True, mod)
    except ImportError:
        line(False, mod, "pip install -r requirements.txt  (then: playwright install chromium)")

print("\nKeys and accounts")
line(bool(os.environ.get("GEMINI_API_KEY")), "GEMINI_API_KEY: tracking (Gemini Helium), Nano Banana 3 stills", "free key at https://aistudio.google.com/apikey")
line(bool(os.environ.get("OPENAI_API_KEY")), "OPENAI_API_KEY: GPT Image 2.5 stills (optional, with the gpt2-image skill)", "optional: Nano Banana 3 works with the Gemini key")
nl = bool(os.environ.get("NETLIFY_AUTH_TOKEN")) or any((Path.home() / p).exists() for p in (
    "AppData/Roaming/netlify/Config/config.json", ".config/netlify/config.json", "Library/Preferences/netlify/config.json"))
line(nl, "Netlify: netlify login or NETLIFY_AUTH_TOKEN", "npm i -g netlify-cli, then netlify login (opens the browser); or set NETLIFY_AUTH_TOKEN")
skills = HERE.parent.parent
for s, why in (("brand-kit", "step 1: pick a saved brand"), ("storyboard-studio", "step 3: the storyboard")):
    line((skills / s / "SKILL.md").exists(), f"{s} skill ({why})", "optional: without it Claude does this step by hand")
print()
sys.stdout.flush()
if shutil.which("node"):
    subprocess.run(["node", str(HERE / "gen_video.mjs"), "--doctor"])
print("\nNext: try the demo with no keys:  python scripts/build_site.py examples/atelier-veyra/site.json --out demo")
