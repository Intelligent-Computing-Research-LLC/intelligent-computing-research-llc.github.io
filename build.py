"""Build the static site: wraps page bodies in _src/ with the shared header and footer.

Usage: python build.py   (writes index.html, notes/index.html, notes/<slug>.html)

Each note in _src/notes/ starts with one JSON line in an HTML comment:
<!-- {"title": "...", "date": "2026-12-10", "summary": "...", "tag": "Simulation"} -->
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "_src"
SITE = "Intelligent Computing Research LLC"
BASE_URL = "https://intelligent-computing-research-llc.github.io/"


def shell(title: str, description: str, body: str, prefix: str, path: str) -> str:
    home = prefix or "./"
    nav = [
        (f"{home}#research", "Research"),
        (f"{prefix}notes/", "Notes"),
        (f"{home}#progress", "Progress"),
        (f"{home}#faq", "FAQ"),
        (f"{home}#company", "Company"),
    ]
    nav_html = "\n".join(f'          <li><a href="{href}">{label}</a></li>' for href, label in nav)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <link rel="canonical" href="{BASE_URL}{path}">
  <link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}styles.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>

  <header class="site">
    <div class="wrap">
      <a class="brand" href="{home}"><img src="{prefix}favicon.svg" alt="" width="28" height="28">Intelligent Computing Research</a>
      <nav aria-label="Main">
        <ul>
{nav_html}
        </ul>
      </nav>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer>
    <div class="wrap">
      <span>© 2026 {SITE}</span>
      <span><a href="https://github.com/Intelligent-Computing-Research-LLC">GitHub</a> · San Francisco, California</span>
    </div>
  </footer>
</body>
</html>
"""


def load_notes() -> list[dict]:
    notes = []
    for path in sorted((SRC / "notes").glob("*.html")):
        text = path.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--\s*(\{.*?\})\s*-->\s*", text, re.S)
        if not m:
            raise SystemExit(f"{path}: missing metadata comment")
        meta = json.loads(m.group(1))
        meta["slug"] = path.stem
        meta["body"] = text[m.end():]
        notes.append(meta)
    return sorted(notes, key=lambda n: (n["date"], n.get("order", 0)), reverse=True)


def card(note: dict, prefix: str) -> str:
    tag = f'<span class="tag">{html.escape(note["tag"])}</span>' if note.get("tag") else ""
    return (
        f'<a class="card" href="{prefix}notes/{note["slug"]}.html">\n'
        f'  <p class="meta"><time datetime="{note["date"]}">{pretty(note["date"])}</time>{tag}</p>\n'
        f'  <h3>{html.escape(note["title"])}</h3>\n'
        f'  <p>{html.escape(note["summary"])}</p>\n'
        f'  <span class="more">Read the note →</span>\n'
        f"</a>"
    )


def pretty(date: str) -> str:
    y, m, d = date.split("-")
    months = "January February March April May June July August September October November December".split()
    return f"{months[int(m) - 1]} {int(d)}, {y}"


def main() -> None:
    notes = load_notes()
    (ROOT / "notes").mkdir(exist_ok=True)

    home = (SRC / "home.html").read_text(encoding="utf-8")
    latest = "\n".join(card(n, "") for n in notes[:4])
    home = home.replace("<!-- LATEST_NOTES -->", latest)
    (ROOT / "index.html").write_text(
        shell(
            f"{SITE} – AI research for wireless sensing",
            "Intelligent Computing Research LLC is an early-stage AI research and software company in San Francisco, "
            "working on machine learning for Wi-Fi sensing and simulation.",
            home,
            "",
            "",
        ),
        encoding="utf-8",
    )

    listing = "\n".join(card(n, "../") for n in notes)
    index_body = f"""    <div class="article">
      <p class="eyebrow">Research notes</p>
      <h1>Notes from our research</h1>
      <p class="summary">Short write-ups of what we tried, what worked, what did not, and why. Results marked <em>Simulation</em> come from our channel simulator, not from real measurements.</p>
      <div class="notes-list">
{listing}
      </div>
    </div>"""
    (ROOT / "notes" / "index.html").write_text(
        shell(f"Research notes – {SITE}", "Research notes on Wi-Fi sensing and machine learning.", index_body, "../", "notes/"),
        encoding="utf-8",
    )

    for n in notes:
        tag = f'<span class="tag">{html.escape(n["tag"])}</span>' if n.get("tag") else ""
        body = f"""    <article class="article">
      <a class="back" href="./">← All notes</a>
      <p class="article-meta"><time datetime="{n["date"]}">{pretty(n["date"])}</time>{tag}</p>
      <h1>{html.escape(n["title"])}</h1>
      <p class="summary">{html.escape(n["summary"])}</p>
{n["body"]}
    </article>"""
        (ROOT / "notes" / f"{n['slug']}.html").write_text(
            shell(f"{n['title']} – {SITE}", n["summary"], body, "../", f"notes/{n['slug']}.html"),
            encoding="utf-8",
        )
    print(f"built index.html, notes/index.html and {len(notes)} notes")


if __name__ == "__main__":
    main()
