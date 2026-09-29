# Shoppable Film Site: a Claude Code skill

**Turn an AI product film into a store you can shop while it plays.** Tracked hotspots ride on every piece in the
film. Stomp titles travel beside each piece on the beat. A flash sale counts down on the film's own clock. The
scroll layer adds a full-bleed hero that settles into the player, a "piece by piece" story where the camera zooms
onto each product, a parallax lookbook and a working bag.

Live example: **https://atelier-veyra-runway-shop.netlify.app**

![cover](cover.png)

> סקיל ל-Claude Code שהופך סרטון מוצר שנוצר ב-AI לחנות חיה: נקודות שעוקבות אחרי כל פריט בסרטון פריים-אחר-פריים,
> כרטיס מוצר בלחיצה, כותרות סטומפ בסגנון After Effects, מבצע בזק עם ספירה לאחור שרץ על השעון של הסרטון,
> ואפקטי גלילה: הירו במסך מלא שמתכווץ לנגן, זום על כל פריט בגלילה, לוקבוק פרלקסה וסל קניות עובד.
> GPT Image 2.5 לתמונות המוצר → Seedance 2.5 לסרטון → Gemini + optical flow למעקב → site.json אחד → Netlify.

## Install

```
Install the shoppable-film-site skill from https://github.com/guyaga/10d10s-bonus-shoppable-film-site by cloning it
to ~/.claude/skills/shoppable-film-site, running pip install -r requirements.txt and playwright install chromium in
that folder, then check which of these keys I have set (GEMINI_API_KEY, OPENAI_API_KEY, KIE_API_KEY,
NETLIFY_AUTH_TOKEN) and tell me which pipeline steps are available to me.
```
It also needs ffmpeg on PATH and Node (for `npx http-server`).

## Try it in one minute (no API keys)

```bash
cd ~/.claude/skills/shoppable-film-site
python scripts/build_site.py examples/atelier-veyra/site.json --out demo
npx -y http-server demo -c-1 -p 8766      # open http://127.0.0.1:8766
```

## The pipeline

| Step | Tool | Key |
|---|---|---|
| Product stills on the page colour | GPT Image 2 / 2.5 (`gpt2-image` skill) | `OPENAI_API_KEY` |
| The hero film: one take, clean plate | Seedance 2.5 on kie.ai (`seedance-make-video --v 2.5`) | `KIE_API_KEY` |
| Frame-by-frame tracking | `scripts/vtrack.py` (Gemini 3.7 Flash + optical flow) | `GEMINI_API_KEY` |
| Build the site | `scripts/build_site.py site.json` | none |
| Check it | `scripts/qa_shots.py` | none |
| Ship it | `scripts/deploy_netlify.py dist --site name` | `NETLIFY_AUTH_TOKEN` or `netlify login` |

Then tell Claude: *"Make a shoppable film site for my sneaker drop"*. The skill asks four questions (film,
pieces, brand, mechanic) and runs the pipeline. The exact prompts that produced the demo are in
`references/prompts.md`.

Rough cost for one 30 s scene: film ≈ $9.50 (kie 720p), stills ≈ $1, tracking < $0.20.
