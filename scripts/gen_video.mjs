#!/usr/bin/env node
// One video generator for fal, Pika and Higgsfield. Reads ../references/models.json, so model names and prices live in one place.
// Price first: without --yes it only prints what the job costs on each route you have, then stops.
//
//   node gen_video.mjs --doctor                       what is installed and connected, and the next step in plain words
//   node gen_video.mjs --prices                       the models, routes and list prices from models.json
//   node gen_video.mjs --model seedance-2.6 --image start.png --prompt "..." --duration 5 --res 720p --out clips/plate.mp4
//        --model   seedance-2.6 | seedance-2.6-flash | seedance-2.5 | happy-wan | kling-4.5   (default: models.json defaults.plate)
//        --mode    t2v | i2v | ref       (default: i2v with --image, ref with --ref-image/--audio, else t2v)
//        --image f  first frame   --last f  last frame   --ref-image f (repeat)   --audio f (repeat, voice track for lip-sync)
//        --prompt "..." or --prompt-file p.txt   --duration 5   --res 480p|720p|1080p   --ratio 16:9|9:16|...   --no-sound
//        --provider auto|fal|pika|higgsfield   (auto: the first route in provider_order you have set up)
//        --yes     really submit (costs money)   --json  print the result as JSON
// Keys: fal = the genmedia CLI (genmedia setup) or FAL_KEY · Pika = PIKA_API_KEY · Higgsfield = the higgsfield CLI after `higgsfield auth login`.
// A submitted job is saved next to --out as <name>.request.json; running the same command again resumes it and never pays twice.
import fs from "node:fs"; import path from "node:path"; import { spawnSync } from "node:child_process"; import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const M = JSON.parse(fs.readFileSync(process.env.MODELS_JSON || path.join(HERE, "..", "references", "models.json"), "utf8"));
const a = process.argv.slice(2);
const has = (k) => a.includes("--" + k);
const opt = (k, d) => { const i = a.indexOf("--" + k); return i >= 0 && a[i + 1] !== undefined ? a[i + 1] : d; };
const all = (k) => a.flatMap((x, i) => (x === "--" + k && a[i + 1] ? [a[i + 1]] : []));
const WIN = process.platform === "win32";

function sh(cmd, args, o = {}) {
  const r = spawnSync(cmd, args, { encoding: "utf8", shell: o.shell ?? WIN, maxBuffer: 1 << 26, timeout: o.timeout || 60000, env: process.env });
  return { ok: r.status === 0, out: (r.stdout || "").trim(), err: (r.stderr || "").trim() };
}
const which = (c) => sh(WIN ? "where" : "which", [c]).ok;
const q = (s) => (WIN ? `"${String(s).replace(/"/g, '\\"')}"` : String(s)); // quoting for shell:true on Windows

// ---------- setup state ----------
function state() {
  const s = {};
  s.genmedia = which("genmedia");
  s.falKey = !!process.env.FAL_KEY;
  s.genmediaReady = s.genmedia && (s.falKey || genmediaHasKey());
  s.fal = s.genmediaReady || s.falKey;
  s.pika = !!process.env.PIKA_API_KEY;
  s.higgsCli = which("higgsfield");
  s.higgs = s.higgsCli && sh("higgsfield", ["account", "--json"], { timeout: 30000 }).ok;
  s.codex = which("codex");
  const cl = s.codex ? sh("codex", ["login", "status"]) : null;
  s.codexLogin = !!cl && /logged in/i.test(cl.out + cl.err);
  s.ffmpeg = which("ffmpeg");
  return s;
}
function genmediaHasKey() {
  for (const f of [path.join(process.env.HOME || process.env.USERPROFILE || "", ".genmedia", "config.json")]) {
    try { const j = JSON.parse(fs.readFileSync(f, "utf8")); if (Object.keys(j).some((k) => /key/i.test(k) && j[k])) return true; } catch {}
  }
  return false;
}

if (has("doctor")) {
  const s = state(), P = M.providers;
  if (has("json")) { console.log(JSON.stringify({ fal: s.fal, genmedia: s.genmedia, pika: s.pika, higgs: s.higgs, ffmpeg: s.ffmpeg, codex: s.codex, codex_login: s.codexLogin })); process.exit(0); }
  const line = (ok, name, next) => console.log(`  [${ok ? "OK  " : "----"}] ${name}${ok ? "" : "  ->  " + next}`);
  console.log(`Video routes (models.json checked ${M.checked})\n`);
  line(s.genmedia, "fal: genmedia CLI installed", `install it: ${WIN ? P.fal.install_windows : P.fal.install_mac_linux}`);
  line(s.fal, "fal: connected (genmedia setup or FAL_KEY)", s.genmedia ? "run: genmedia setup  and paste your key from https://fal.ai/dashboard/keys" : "or set FAL_KEY in your environment (key from https://fal.ai/dashboard/keys)");
  line(s.pika, "Pika API: PIKA_API_KEY set", `optional, often the cheapest Seedance route. ${P.pika.signup}`);
  line(s.higgsCli, "Higgsfield CLI installed", `optional, pays with Higgsfield credits: ${P.higgsfield.install}`);
  if (s.higgsCli) line(s.higgs, "Higgsfield: logged in", P.higgsfield.login);
  line(s.ffmpeg, "ffmpeg on PATH", "install ffmpeg (https://ffmpeg.org/download.html) and reopen the terminal");
  console.log("\nCodex route (optional second coder for HTML and motion code)");
  line(s.codex, "codex CLI installed", M.codex.install);
  if (s.codex) line(s.codexLogin, "codex logged in", "run: codex login");
  const any = s.fal || s.pika || s.higgs;
  console.log(`\n${any ? "Ready to generate video." : "No video route yet. The quickest start: install genmedia and run genmedia setup (fal)."} Order used for --provider auto: ${M.provider_order.join(" > ")}`);
  process.exit(0);
}

if (has("prices")) {
  console.log(`List prices, US$ per second of video (checked ${M.checked}; your account may be discounted)\n`);
  for (const [id, m] of Object.entries(M.video)) {
    console.log(`${id.padEnd(20)} ${m.label}, ${m.seconds[0]}-${m.seconds[1]} s. ${m.best_for}`);
    for (const [p, r] of Object.entries(m.routes)) {
      const price = r.usd_per_s ? Object.entries(r.usd_per_s).map(([k, v]) => `${k} $${v}`).join(", ") : "credits (higgsfield generate cost)";
      console.log(`   ${p.padEnd(11)} ${price}`);
    }
  }
  process.exit(0);
}

// ---------- the job ----------
const modelId = opt("model", M.defaults.plate), MD = M.video[modelId];
if (!MD) { console.error(`--model must be one of: ${Object.keys(M.video).join(", ")}`); process.exit(1); }
const images = all("ref-image"), audios = all("audio");
const mode = opt("mode", opt("image") || opt("last") ? "i2v" : images.length || audios.length ? "ref" : "t2v");
const prompt = opt("prompt-file") ? fs.readFileSync(opt("prompt-file"), "utf8").trim() : opt("prompt");
const dur = opt("duration", "5") === "auto" ? "auto" : Math.round(+opt("duration", 5));
const out = opt("out");
if (!prompt || !out) { console.error("needs --prompt (or --prompt-file) and --out. See the top of this file."); process.exit(1); }
if (dur !== "auto" && !(dur >= MD.seconds[0] && dur <= MD.seconds[1])) { console.error(`${MD.label} takes ${MD.seconds[0]}-${MD.seconds[1]} seconds`); process.exit(1); }
for (const f of [opt("image"), opt("last"), ...images, ...audios].filter(Boolean)) if (!/^https?:/.test(f) && !fs.existsSync(f)) { console.error("missing file " + f); process.exit(1); }
if (mode === "i2v" && (images.length || audios.length)) { console.error("a first/last frame cannot be mixed with reference images or audio: use --ref-image for the face and say in the prompt that Image 1 is the first frame"); process.exit(1); }

const S = state();
const ready = { fal: S.fal, pika: S.pika, higgsfield: S.higgs };
const routes = M.provider_order.filter((p) => MD.routes[p] && (mode !== "ref" || MD.routes[p].ref || p === "higgsfield"));
const want = opt("provider", "auto");
const usable = routes.filter((p) => ready[p]);
const provider = want === "auto" ? usable[0] : want;
const pickRes = (r) => opt("res", r.res?.[0] || "720p");

console.log(`${MD.label} ${mode}, ${dur} s${audios.length ? `, ${audios.length} audio track(s)` : ""}`);
for (const p of routes) {
  const r = MD.routes[p], res = pickRes(r), rate = r.usd_per_s?.[res];
  const price = p === "higgsfield" ? (ready.higgsfield ? higgsCost(r, res) : "credits") : rate != null && dur !== "auto" ? `$${(rate * dur).toFixed(2)}` : "price on request";
  console.log(`  ${p === provider ? ">" : " "} ${p.padEnd(11)} ${res.padEnd(6)} ${String(price).padEnd(14)} ${ready[p] ? "ready" : "not set up (node gen_video.mjs --doctor)"}`);
}
if (!provider || !ready[provider]) { console.error(`\nNo ready route${want !== "auto" ? ` for ${want}` : ""}. Run: node ${path.relative(process.cwd(), fileURLToPath(import.meta.url))} --doctor`); process.exit(2); }
if (!has("yes")) { console.log(`\nPrice check only. Add --yes to submit on ${provider}.`); process.exit(0); }

fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
const reqFile = out.replace(/\.[^.\\/]+$/, "") + ".request.json";
const saved = fs.existsSync(reqFile) ? JSON.parse(fs.readFileSync(reqFile, "utf8")) : null;
const t0 = Date.now();
const R = MD.routes[provider], res = pickRes(R);
let result;
if (provider === "fal") result = await runFal(R, res);
else if (provider === "pika") result = await runPika(R, res);
else result = await runHiggs(R, res);
const cost = R.usd_per_s?.[res] && dur !== "auto" ? R.usd_per_s[res] * dur : null;
fs.appendFileSync(path.join(path.dirname(path.resolve(out)), "cost.log"), `${new Date().toISOString()} ${path.basename(out)} ${modelId} ${provider} ${res} ${dur}s ${cost != null ? "≈ $" + cost.toFixed(2) : "(credits)"}\n`);
const info = { out: path.resolve(out), model: modelId, provider, res, seconds: dur, list_usd: cost, took_s: Math.round((Date.now() - t0) / 1000), ...result };
console.log(has("json") ? JSON.stringify(info, null, 1) : `saved ${info.out} in ${info.took_s} s${cost != null ? `, about $${cost.toFixed(2)} at list price` : ""}`);

// ---------- providers ----------
function bodyFor(R, res, urls) {
  const b = { prompt, resolution: res };
  if (dur !== "auto") b.duration = R.duration === "string" ? String(dur) : dur; else b.duration = "auto";
  if (opt("ratio")) b[R.ratio || "aspect_ratio"] = opt("ratio");
  if (urls.first) b[R.first] = urls.first;
  if (urls.last) b[R.last] = urls.last;
  if (urls.images.length) b[R.ref_images || "reference_image_urls"] = urls.images;
  if (urls.audios.length) b[R.ref_audio || "reference_audio_urls"] = urls.audios;
  if (has("no-sound")) b[R.sound || "generate_audio"] = false;
  return b;
}
function endpoint(R) { return R[mode]; }

async function runFal(R, res) {
  const ep = endpoint(R);
  const useCli = S.genmediaReady; // CLI first: upload, submit, poll and download through genmedia
  const up = async (f) => {
    if (!f || /^https?:/.test(f)) return f;
    if (useCli) { const r = sh("genmedia", ["upload", f], { timeout: 300000, shell: false }); const u = (r.out.match(/"cdn_url"\s*:\s*"([^"]+)"/) || [])[1]; if (!u) throw new Error("genmedia upload failed: " + (r.err || r.out).slice(0, 300)); return u; }
    return falRestUpload(f);
  };
  let id = saved?.provider === "fal" ? saved.request_id : null;
  if (!id) {
    const urls = { first: await up(opt("image")), last: await up(opt("last")), images: [], audios: [] };
    for (const f of images) urls.images.push(await up(f));
    for (const f of audios) urls.audios.push(await up(f));
    const body = bodyFor(R, res, urls);
    if (useCli) {
      const flags = Object.entries(body).flatMap(([k, v]) => ["--" + k, Array.isArray(v) ? JSON.stringify(v) : String(v)]);
      const r = sh("genmedia", ["run", ep, ...flags, "--async"], { timeout: 300000, shell: false });
      id = (r.out.match(/"request_id"\s*:\s*"([^"]+)"/) || [])[1];
      if (!id) throw new Error("genmedia run failed: " + (r.err || r.out).slice(0, 500));
    } else {
      const sub = await falFetch(`https://queue.fal.run/${ep}`, body);
      if (!sub.request_id) throw new Error("fal submit failed: " + JSON.stringify(sub).slice(0, 400));
      id = sub.request_id;
    }
    fs.writeFileSync(reqFile, JSON.stringify({ provider: "fal", endpoint: ep, request_id: id, body }, null, 1));
    console.log(`queued on fal ${ep} (${id})`);
  } else console.log(`resuming fal request ${id}`);
  const base = `https://queue.fal.run/${ep.split("/").slice(0, 2).join("/")}/requests/${id}`;
  for (let i = 0; ; i++) {
    const st = useCli ? { status: (sh("genmedia", ["status", ep, id], { timeout: 60000, shell: false }).out.match(/"status"\s*:\s*"([A-Z_]+)"/) || [])[1] } : await falFetch(base + "/status");
    if (st.status === "COMPLETED") break;
    if (st.status && !["IN_QUEUE", "IN_PROGRESS"].includes(st.status)) throw new Error("fal job failed: " + JSON.stringify(st).slice(0, 400));
    if (i % 6 === 0) console.log("  " + (st.status || "waiting"));
    await new Promise((s) => setTimeout(s, 10000));
  }
  const r = useCli ? JSON.parse(sh("genmedia", ["status", ep, id, "--result"], { timeout: 120000, shell: false }).out.replace(/^[^{]*/, "")) : await falFetch(base);
  const video = r.video || r.result?.video || r.data?.video;
  if (!video?.url) throw new Error("fal result has no video: " + JSON.stringify(r).slice(0, 400));
  fs.writeFileSync(out, Buffer.from(await (await fetch(video.url)).arrayBuffer()));
  return { request_id: id, url: video.url, via: useCli ? "genmedia CLI" : "fal REST (FAL_KEY)" };
}
// fal's queue answers the same with a genmedia login or FAL_KEY; genmedia keeps the key in its own config, so ask it for the key only through env.
async function falFetch(u, body) {
  const key = process.env.FAL_KEY;
  if (!key) throw new Error("fal: set FAL_KEY (genmedia setup stores the key for the CLI; also export it as FAL_KEY for this script)");
  const r = await fetch(u, { method: body ? "POST" : "GET", headers: { Authorization: `Key ${key}`, "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  const t = await r.text(); try { return JSON.parse(t); } catch { throw new Error(`fal ${r.status}: ${t.slice(0, 300)}`); }
}
async function falRestUpload(f) {
  const ct = mime(f);
  const j = await falFetch("https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3", { content_type: ct, file_name: path.basename(f) });
  const r = await fetch(j.upload_url, { method: "PUT", headers: { "Content-Type": ct }, body: fs.readFileSync(f) });
  if (!r.ok) throw new Error("fal upload failed " + r.status);
  return j.file_url;
}

async function runPika(R, res) {
  const B = M.providers.pika.rest, H = { "X-API-Key": process.env.PIKA_API_KEY, "Content-Type": "application/json" };
  const ep = endpoint(R);
  const up = async (f) => {
    if (!f || /^https?:/.test(f)) return f;
    const data = fs.readFileSync(f);
    const j = await (await fetch(`${B}/v1/media/uploads`, { method: "POST", headers: H, body: JSON.stringify({ content_type: mime(f), size_bytes: data.length }) })).json();
    if (!j.upload_url) throw new Error("Pika upload refused: " + JSON.stringify(j).slice(0, 300));
    const p = await fetch(j.upload_url, { method: j.method || "PUT", headers: j.headers, body: data });
    if (!p.ok) throw new Error("Pika upload PUT " + p.status);
    return j.url;
  };
  let id = saved?.provider === "pika" ? saved.request_id : null;
  if (!id) {
    const urls = { first: await up(opt("image")), last: await up(opt("last")), images: [], audios: [] };
    for (const f of images) urls.images.push(await up(f));
    for (const f of audios) urls.audios.push(await up(f));
    const body = bodyFor(R, res, urls);
    const quote = await (await fetch(`${B}/catalog/apis/${ep}/quote`, { method: "POST", headers: H, body: JSON.stringify(body) })).json();
    if (quote.message) throw new Error("Pika quote: " + quote.message);
    const sub = await (await fetch(`${B}/v1/media/${ep}`, { method: "POST", headers: { ...H, "Idempotency-Key": path.basename(out) + "-" + Date.now() }, body: JSON.stringify(body) })).json();
    if (!sub.id) throw new Error("Pika submit failed: " + JSON.stringify(sub).slice(0, 400));
    id = sub.id;
    fs.writeFileSync(reqFile, JSON.stringify({ provider: "pika", endpoint: ep, request_id: id, quote, body }, null, 1));
    console.log(`queued on Pika ${ep} (${id})`);
  } else console.log(`resuming Pika job ${id}`);
  for (let i = 0; ; i++) {
    const j = await (await fetch(`${B}/v1/media/jobs/${id}`, { headers: H })).json();
    if (j.status === "completed") {
      const url = typeof j.output === "string" ? j.output : j.output?.url || j.output?.video?.url || (await (await fetch(`${B}/v1/media/jobs/${id}/content`, { headers: H })).json()).url;
      fs.writeFileSync(out, Buffer.from(await (await fetch(url)).arrayBuffer()));
      return { request_id: id, url, charged_usd: j.billing?.state === "settled" ? j.billing.charge_micro_usd / 1e6 : undefined, via: "Pika REST" };
    }
    if (["failed", "cancelled"].includes(j.status)) throw new Error("Pika job " + j.status + ": " + JSON.stringify(j.error || j).slice(0, 400));
    if (i % 6 === 0) console.log("  " + j.status);
    await new Promise((s) => setTimeout(s, 10000));
  }
}

function higgsArgs(R, res) {
  const args = [R.model, "--prompt", q(prompt), "--resolution", res];
  if (dur !== "auto") args.push("--duration", String(dur));
  if (opt("ratio")) args.push("--aspect_ratio", opt("ratio"));
  if (opt("image")) args.push("--start-image", q(opt("image")));
  if (opt("last")) args.push("--end-image", q(opt("last")));
  for (const f of images) args.push("--image-references", q(f));
  for (const f of audios) args.push("--audio-references", q(f));
  if (has("no-sound")) args.push("--generate_audio", "false");
  return args;
}
function higgsCost(R, res) {
  const r = sh("higgsfield", ["generate", "cost", ...higgsArgs(R, res), "--json"], { timeout: 60000 });
  const m = (r.out.match(/"(?:credits|cost)"\s*:\s*([\d.]+)/) || [])[1];
  return m ? `${m} credits` : "credits";
}
function runHiggs(R, res) {
  const r = sh("higgsfield", ["generate", "create", ...higgsArgs(R, res), "--wait", "--wait-timeout", "30m", "--json"], { timeout: 35 * 60000 });
  if (!r.ok) throw new Error("higgsfield: " + (r.err || r.out).slice(0, 400));
  const url = (r.out.match(/https?:\/\/[^"\s]+\.(?:mp4|mov)[^"\s]*/) || [])[0];
  if (!url) throw new Error("higgsfield finished but no video URL in: " + r.out.slice(0, 400));
  return fetch(url).then((x) => x.arrayBuffer()).then((b) => { fs.writeFileSync(out, Buffer.from(b)); return { url, via: "higgsfield CLI" }; });
}

function mime(f) {
  const e = path.extname(f).slice(1).toLowerCase();
  return { png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", wav: "audio/wav", mp3: "audio/mpeg", m4a: "audio/mp4", mp4: "video/mp4", mov: "video/quicktime" }[e] || "application/octet-stream";
}
