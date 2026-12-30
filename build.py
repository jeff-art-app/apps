#!/usr/bin/env python3
"""Builds index.html from apps.json.

  python3 build.py           build the page
  python3 build.py --check   build it, then check that every store link opens
"""
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UPCOMING = {"soon": "Soon", "tba": "TBA"}
STORES = (
    ("ios", "App Store", "https://apps.apple.com/"),
    ("android", "Google Play", "https://play.google.com/store/apps/details?id="),
)


def live_stores(app):
    return [(label, app[key]) for key, label, _ in STORES if app.get(key) and app[key] not in UPCOMING]


def store_html(app, key, label):
    name, value = escape(app["name"]), app.get(key)
    if not value:
        return ""
    if value in UPCOMING:
        return f'<span class="soon">{label} <b>{UPCOMING[value]}</b></span>'
    return f'<a href="{escape(value)}" aria-label="{name} on {label}">{label}</a>'


def validate(app):
    name = app["name"]
    if not any(app.get(key) for key, _, _ in STORES):
        sys.exit(f"{name}: needs an ios or android value")
    for key, label, prefix in STORES:
        if app.get(key) and app[key] not in UPCOMING and not app[key].startswith(prefix):
            sys.exit(f'{name}: the {label} value must be "soon", "tba" or a link starting with {prefix}')
    if live_stores(app) and not app.get("released"):
        sys.exit(f"{name}: is live, so it needs a released date")
    if not (ROOT / "icons" / f'{app["slug"]}.png').is_file():
        sys.exit(f'{name}: icons/{app["slug"]}.png is missing')


def app_html(app):
    name, stores = escape(app["name"]), live_stores(app)
    links = "".join(store_html(app, key, label) for key, label, _ in STORES)
    icon = f'<img src="icons/{app["slug"]}.png" width="320" height="320" alt="">'
    if stores:
        icon = f'<a class="icon" href="{escape(stores[0][1])}" tabindex="-1" aria-hidden="true">{icon}</a>'
    else:
        icon = f'<div class="icon">{icon}</div>'
    return f'''<li>
  {icon}
  <h2>{name}</h2>
  <p class="stores">{links}</p>
</li>'''


def build():
    data = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    site = data["site"]
    # Live apps first, newest at the front, then upcoming ones in the order they are listed.
    apps = sorted(data["apps"], key=lambda a: a.get("released") or "", reverse=True)
    for app in apps:
        validate(app)
    values = {
        "TITLE": escape(site["title"]),
        "INTRO": escape(site["intro"]),
        "URL": escape(site["url"]),
        "EMAIL": escape(site["email"]),
        "IMAGE": f'{escape(site["url"])}icons/{apps[0]["slug"]}.png',
        "APPS": "\n".join(app_html(app) for app in apps),
    }
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], page)
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"Built index.html with {len(apps)} app(s): {', '.join(a['name'] for a in apps)}")
    return apps


def status(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except OSError as error:
        return str(error)


def check(apps):
    urls = [url for app in apps for _, url in live_stores(app)]
    with ThreadPoolExecutor(6) as pool:
        results = list(zip(urls, pool.map(status, urls)))
    for url, code in results:
        print(f"{'ok  ' if code == 200 else 'FAIL'} {code} {url}")
    if any(code != 200 for _, code in results):
        sys.exit(1)


if __name__ == "__main__":
    built = build()
    if "--check" in sys.argv[1:]:
        check(built)
