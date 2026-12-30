# Shoppable Film Site: a Claude Code skill

**Turn an AI product film into a store you can shop while it plays.**

![cover](cover.png)

## At a glance

- **What it makes:** a one-page store (deployed as a Netlify draft) whose hero is an AI product film with tracked, tappable product dots, product cards, titles, a sale countdown and a working bag.
- **Good for:** a product drop or collection launch; a shoppable fashion runway film; turning a brand's products into an interactive film page.
- **Models and tools:** Seedance 2.6 for the film (Kling 4.5 or Happy Wan optional) through fal, Pika or Higgsfield; Gemini Helium for product tracking; Nano Banana 3 for product stills; Netlify for hosting. Optional: GPT Image 2.5 stills (gpt2-image), brand-kit, storyboard-studio, Codex CLI as a second coder.
- **What you need:** Claude Code, Python 3.10+, ffmpeg, Node 18+; `GEMINI_API_KEY` (free tier is enough); a video route: genmedia CLI (`irm https://genmedia.sh/install.ps1 | iex` on Windows, `curl https://genmedia.sh/install -fsS | bash` on macOS/Linux) or `FAL_KEY`, `PIKA_API_KEY`, or the Higgsfield CLI (`npm i -g @higgsfield/cli`, then `higgsfield auth login`); Netlify CLI (`npm i -g netlify-cli`, then `netlify login`) or `NETLIFY_AUTH_TOKEN`. The demo site builds with no key.
- **Cost:** the demo is free. For one 15 s film: a Seedance 2.6 flash draft about $3, the 720p final about $7.70 on fal or $3.70 on Pika; stills about $0.50-1; tracking under $0.20. Every paid step shows the price first.
- **Time:** the demo site builds in a few minutes; a full film site takes longer because of the video generation and your approvals (estimate).
- **Works with:** brand-kit, storyboard-studio, seedance, kling, happy-wan, gpt2-image, nano-banano-pro, ai-video-titles.
- **Install:** Members: copy the install prompt from the skill's page at guyaga.club. Or by hand: `git clone https://github.com/guyaga/10d10s-bonus-shoppable-film-site ~/.claude/skills/shoppable-film-site`

## What it makes
A one-page store whose hero is a product film. Dots follow every product in the film frame by frame; tap one and a
product card opens with Add to bag. Stomp titles travel beside each piece on the beat, a flash sale counts down on the
film's own clock, and the scroll layer adds a hero that settles into the player, a "piece by piece" zoom story, a
parallax lookbook and a working bag (demo checkout, or your real checkout or buy links).
Live example: **https://atelier-veyra-runway-shop.netlify.app**

## What you need
- Claude Code, Python 3.10+, ffmpeg, Node 18+.
- `GEMINI_API_KEY` (free tier is enough): product tracking with Gemini Helium and Nano Banana 3 product stills.
- A video route for the film: fal is the default (genmedia CLI or `FAL_KEY`), or `PIKA_API_KEY`, or the Higgsfield CLI.
- A Netlify account: `netlify login` or `NETLIFY_AUTH_TOKEN`. Every site goes to a draft URL first.
- Optional: `OPENAI_API_KEY` with the gpt2-image skill (GPT Image 2.5 stills), the brand-kit and storyboard-studio
  skills, the Codex CLI (GPT-6.3 Astra as a second coder, Claude checks).
- Rough cost for one 15 s film: a Seedance 2.6 flash draft ≈ $3, the Seedance 2.6 720p final ≈ $7.70 on fal or
  ≈ $3.70 on Pika; stills ≈ $0.50–1; tracking under $0.20. Every paid step shows the price first.

## Install: paste this into Claude Code
```
Install the shoppable-film-site skill from https://github.com/guyaga/10d10s-bonus-shoppable-film-site by cloning it
to ~/.claude/skills/shoppable-film-site (or git pull there if it exists), running pip install -r requirements.txt and
playwright install chromium in that folder, then run python scripts/doctor.py and tell me in plain words what is
ready and what I still need.
```

## First requests to try
- "Build the demo shoppable site and show me screenshots" (no keys needed)
- "Make a shoppable film site for my sneaker drop"
- "Use my brand from mybrand.com and make a shoppable runway film for these five pieces"

## How it works
1. **Brand**: pick one from brand-kit, a five-question interview, or read it from your website. *You approve.*
2. **Concepts**: two or three film ideas that keep the tracking rules. *You pick one.*
3. **Storyboard** with storyboard-studio, with the real product stills in the frames. *You approve.*
4. **The film**: price first, a cheap draft, then the final on Seedance 2.6 (or Kling 4.5, Happy Wan).
5. **The site**: tracking, product cards, titles, sale and bag, built from one `site.json`, checked in screenshots.
6. **A Netlify draft URL**; it goes live only after you say yes.

Try the demo by hand:
```bash
cd ~/.claude/skills/shoppable-film-site
python scripts/build_site.py examples/atelier-veyra/site.json --out demo
npx -y http-server demo -c-1 -p 8766      # open http://127.0.0.1:8766
```
Models and prices live in `references/models.json`; video routes in `references/routes.md`; the prompts that made
the demo in `references/prompts.md`. Atelier Veyra is a fictional demo brand.

---

Made by Guy Aga for **Sparta by Guyaga**, the Hebrew-first AI club at https://guyaga.club. Members get the step-by-step video for this skill, the courses, hourly AI news and the community.
