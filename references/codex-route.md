# The Codex route (optional)

Members who have ChatGPT and the Codex CLI can give the HTML and motion code of a scene to **GPT-6.3 Astra** as a second
coder. Claude stays the director: it writes the task, reads the result, renders frames, runs the QA and decides.
Without Codex everything works with Claude alone.

## Is it available?
```
codex --version          # installed?   (install: npm i -g @openai/codex)
codex login status       # "Logged in ..."?   (if not: codex login)
```
Offer the route only when both pass. Ask once: "Codex is set up on this machine. Want GPT-6.3 Astra to write this
scene's code while I direct and check it?"

## Running it
Write the whole task into a file (what to build, the file name, the page contract, the exact timings, fonts and colours,
what not to touch), then one call, with the model always named:
```
codex exec -m gpt-6.3-astra --skip-git-repo-check -s workspace-write -C <project folder> -o codex_last.txt - < task.txt
```
- `-s workspace-write` lets it write only inside the project folder.
- If the login refuses the model ("not supported when using Codex with a ChatGPT account"), use `-m gpt-6-astra`.
- One scene per call. A small title scene took about 60 s and ~15,000 tokens (tested December 2026).

## Claude checks before accepting
1. Read the file it wrote: the contract is kept (time-driven, no clocks or CSS animations, fonts loaded before READY).
2. Render key frames (the skill's own still/sheet command) and look at them full size.
3. Run the skill's QA step on the render.
4. Fix or send back with exact notes; never ship Codex output unseen.
