"""Deploy a built site folder to Netlify through the REST API (no CLI needed; the CLI can hang on Windows).

    python deploy_netlify.py dist --site my-shop            # draft: a unique preview URL, production untouched (default)
    python deploy_netlify.py dist --site my-shop --prod     # publish to <name>.netlify.app: only after the user says yes

Token: NETLIFY_AUTH_TOKEN, else the token saved by `netlify login` (netlify CLI config.json).
"""
import argparse
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

API = "https://api.netlify.com/api/v1"


def token():
    if os.environ.get("NETLIFY_AUTH_TOKEN"):
        return os.environ["NETLIFY_AUTH_TOKEN"]
    for p in [Path(os.environ.get("APPDATA", "")) / "netlify/Config/config.json",
              Path.home() / "Library/Preferences/netlify/config.json",
              Path.home() / ".config/netlify/config.json", Path.home() / ".netlify/config.json"]:
        if p.is_file():
            d = json.loads(p.read_text())
            u = d.get("users", {}).get(d.get("userId", ""), {})
            if u.get("auth", {}).get("token"):
                return u["auth"]["token"]
    sys.exit("No Netlify token. Set NETLIFY_AUTH_TOKEN (User settings → Applications → Personal access tokens) or run `netlify login`.")


def call(method, path, tok, body=None, ctype="application/json", tries=6):
    for n in range(tries):
        r = _call(method, path, tok, body, ctype)
        if r.get("_status") != 429:
            return r
        wait = 10 * (n + 1)
        print(f"Netlify rate limit, retrying in {wait}s")
        time.sleep(wait)
    return r


def _call(method, path, tok, body=None, ctype="application/json"):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"_status": e.code, "_error": e.read().decode(errors="replace")[:500]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--site", required=True, help="Netlify site name (becomes <name>.netlify.app)")
    ap.add_argument("--draft", action="store_true", help="(default) a preview URL; production is untouched")
    ap.add_argument("--prod", action="store_true", help="publish to the live site: only after the user says yes")
    a = ap.parse_args()
    a.draft = not a.prod
    tok, folder = token(), Path(a.folder).resolve()
    if not (folder / "index.html").is_file():
        sys.exit(f"{folder} has no index.html; build first")

    site = call("GET", f"/sites/{a.site}.netlify.app", tok)
    if site.get("_status") == 404:
        site = call("POST", "/sites", tok, {"name": a.site})
        if "_status" in site:
            sys.exit(f"could not create site {a.site}: {site['_error']}")
        print("created site", site["ssl_url"])
    elif "_status" in site:
        sys.exit(f"could not look up site {a.site}: {site['_status']} {site['_error']}")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in folder.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(folder).as_posix())
    dep = call("POST", f"/sites/{site['id']}/deploys" + ("?draft=true" if a.draft else ""), tok, buf.getvalue(), "application/zip")
    if "_status" in dep:
        sys.exit(f"deploy failed: {dep['_error']}")
    for _ in range(60):
        d = call("GET", f"/deploys/{dep['id']}", tok)
        if d.get("state") in ("ready", "error"):
            break
        time.sleep(3)
    if d.get("state") != "ready":
        sys.exit(f"deploy state: {d.get('state')} {d.get('error_message') or ''}")
    url = d.get("deploy_ssl_url") if a.draft else site["ssl_url"]
    print(("draft: " if a.draft else "live: ") + url)


if __name__ == "__main__":
    main()
