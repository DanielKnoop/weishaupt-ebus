#!/usr/bin/env python3
"""Renders the release notice (docs/release-readme.md) for one archive. Sends nothing.

  scripts/render-notice.py <template> KEY=VALUE ... > README.md
  scripts/render-notice.py --provisional <terms.md> [<lang> ...]

Each @KEY@ of the template is replaced by its value. PROVISIONAL is special: a comma-separated
list of the terms still provisional (from evidence/terms.md); the token @PROVISIONAL_SENTENCE@
becomes " Still provisional: <list>." when the list is not empty, and nothing when it is, so the
notice never says "still provisional: none". The block between the lines <!-- RC-BEGIN --> and
<!-- RC-END --> is kept, without those lines, for a release candidate (VERSION <x.y.z>-rc.<n>) and
dropped for any other version. A token left unreplaced is an error.
"""
import re
import sys


RC_BLOCK = re.compile(r"<!-- RC-BEGIN -->\n(.*?)<!-- RC-END -->\n", re.S)


def render(template, values):
    candidate = re.fullmatch(r"\d+\.\d+\.\d+-rc\.\d+", values.get("VERSION", "")) is not None
    template = RC_BLOCK.sub(lambda m: m.group(1) if candidate else "", template)
    provisional = values.pop("PROVISIONAL", "").strip()
    out = template.replace("@PROVISIONAL_SENTENCE@",
                           f" Still provisional: {provisional}." if provisional else "")
    for key, value in values.items():
        out = out.replace(f"@{key}@", value)
    left = sorted(set(re.findall(r"@[A-Z_]+@", out)))
    if left:
        raise ValueError(f"tokens left unreplaced: {', '.join(left)}")
    return out


def _parse_tables(text):
    """Yield (section_heading, headers, row_dict) for each Markdown table row."""
    section = ""
    headers = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            section = line[3:].strip()
            headers = None
        elif line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line[1:-1].split("|")]
            if all(set(c) <= {"-", ":"} and c for c in cells):
                continue
            if headers is None:
                headers = cells
            elif len(cells) == len(headers):
                yield section, dict(zip(headers, cells, strict=True))
        elif line:
            headers = None


def provisional_summary(terms_path, langs):
    """Summarize provisional/proposed terms per language from evidence/terms.md."""
    with open(terms_path, encoding="utf-8") as f:
        rows = list(_parse_tables(f.read()))
    parts = []
    for lang in langs:
        if lang == "fr":
            terms = [r["English"] for sec, r in rows
                     if sec == "Glossary" and r.get("Status") == "provisional" and "English" in r]
            if terms:
                parts.append(f"French: {', '.join(terms)}")
        elif lang == "de":
            n = sum(1 for sec, r in rows
                    if (sec == "Glossary" and r.get("German status") == "provisional")
                    or (sec == "German terms without a row above" and r.get("German status") == "provisional"))
            if n:
                parts.append(f"German: {n} terms that no German vendor manual prints, "
                             "listed in evidence/terms.md of the workbench")
        elif lang == "nl":
            n = sum(1 for sec, r in rows
                    if sec == "Dutch terms" and r.get("Dutch status") == "provisional")
            if n:
                parts.append(f"Dutch: {n} terms that no Dutch vendor manual prints, "
                             "listed in evidence/terms.md of the workbench")
        elif lang in ("pl", "it"):
            name = "Polish" if lang == "pl" else "Italian"
            n = sum(1 for sec, r in rows
                    if sec == f"{name} terms" and r.get("Status") == "proposed")
            if n:
                parts.append(f"{name}: all terms proposed ({n} listed in evidence/terms.md of the "
                             f"workbench), no {name} vendor manual read")
    return "; ".join(parts)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--provisional":
        if len(sys.argv) < 3:
            sys.exit(__doc__)
        sys.stdout.write(provisional_summary(sys.argv[2], sys.argv[3:]))
        return
    values = dict(arg.split("=", 1) for arg in sys.argv[2:])
    with open(sys.argv[1], encoding="utf-8") as f:
        sys.stdout.write(render(f.read(), values))


if __name__ == "__main__":
    main()
