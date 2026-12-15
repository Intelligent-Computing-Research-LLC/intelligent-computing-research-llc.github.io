# Intelligent Computing Research LLC – website

Static site served by GitHub Pages from this repository's `main` branch.

- Page bodies live in `_src/` (`home.html`, and one file per research note in `_src/notes/`, each starting with a JSON metadata comment).
- `python build.py` wraps them in the shared header and footer and writes `index.html`, `notes/index.html` and `notes/<slug>.html`. Commit the generated files; GitHub Pages serves them as they are.
- Preview locally with `python -m http.server 8765` in this folder.
