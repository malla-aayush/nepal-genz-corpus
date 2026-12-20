#!/usr/bin/env python3
"""Regenerate the data-driven parts of the site and check its numbers.

Run from anywhere after replacing the files in downloads/:

    python3 tools/build_site.py           # rebuild tables, then check numbers
    python3 tools/build_site.py --check   # check only, change nothing

What it does
  1. Renders the variable table in data.html from downloads/CODEBOOK.md, so
     the website cannot drift from the codebook that ships with the data.
  2. Renders the release-file table with real sizes.
  3. Renders creators, citations (APA and BibTeX) and paper status in
     about.html from assets/config.js, so they show without JavaScript.
  4. If pandas and pyarrow are installed, renders the composition tables in
     data.html and recomputes every headline number the pages quote (posts,
     accounts, phases, routes, platform split, translation counts, coverage)
     from the Parquet file, failing if a page disagrees.

Steps 1-3 need only the standard library. The site itself has no build step: the generated HTML is
committed, and GitHub Pages serves the files as they are.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
DATA_HTML = SITE / "data.html"
CODEBOOK = SITE / "downloads/CODEBOOK.md"
PARQUET = SITE / "downloads/data/nepal_genz_posts_public.parquet"
ABOUT_HTML = SITE / "about.html"
CONFIG = SITE / "assets/config.js"

# Display group for each variable. A variable missing here fails the build,
# so a new column in the codebook cannot silently land in "Other".
GROUPS = {
    "Identifiers": ["row_id", "author_pseudonym"],
    "Context": ["platform", "phase", "location_bucket"],
    "Time": ["iso_year_week", "hour_block_npt", "dow_npt"],
    "Language": ["language", "language_source", "script",
                 "translation_source_language", "translation_status"],
    "Text layers": ["caption_char_len", "ocr_char_len", "transcript_char_len",
                    "has_ocr", "has_transcript", "text_source", "text",
                    "text_english", "text_ocr", "text_transcript"],
    "Content features": ["emoji_count", "emoji_unique_count", "has_flag_np",
                         "is_emoji_only", "hashtags_common",
                         "hashtag_count_total", "hashtag_count_rare_dropped"],
    "Account": ["author_actor_role", "author_verified",
                "author_follower_bucket"],
    "Engagement": ["likes_bucket", "shares_bucket", "comments_count_bucket",
                   "views_bucket"],
    "Provenance": ["collection_route"],
    "Relevance": ["relevance_prob", "is_relevant_classifier",
                  "is_relevant_clean", "is_relevant_ontopic"],
    "Similarity": ["near_duplicate_cluster_id", "near_duplicate_cluster_size",
                   "near_duplicate_cluster_authors", "near_duplicate_position",
                   "in_near_duplicate_cluster"],
    "Mentions": ["mention_public_actor_categories",
                 "n_mentions_public_actors"],
}
GROUP_OF = {name: group for group, names in GROUPS.items() for name in names}

# Variables that link to an interpretation note (id="note-<key>" in data.html).
NOTES = {
    "author_pseudonym": "cluster", "phase": "phase", "language": "language",
    "author_actor_role": "role", "author_verified": "verified",
    "author_follower_bucket": "engagement", "likes_bucket": "engagement",
    "shares_bucket": "engagement", "comments_count_bucket": "engagement",
    "views_bucket": "engagement", "collection_route": "route",
    "location_bucket": "location",
    "near_duplicate_cluster_id": "duplicates",
    "in_near_duplicate_cluster": "duplicates",
}

FILES = [
    ("downloads/data/nepal_genz_posts_public.parquet", "Full dataset", "{rows} rows · {cols} columns"),
    ("downloads/data/nepal_genz_posts_public.csv.gz", "Compressed CSV copy", "Same rows as the Parquet file"),
    ("downloads/data/nepal_genz_posts_public_sample.csv", "Sample to look at first", "First 500 rows, uncompressed"),
    ("downloads/DATASET_README.md", "Dataset README", "How the data was collected and processed, the phases, privacy and limitations (README.md on Zenodo)"),
    ("downloads/CODEBOOK.md", "Explains every column", "What each column means, how often it is filled, and its values"),
]


def md_inline(text: str) -> str:
    """Escape, then render the three inline markdown forms the codebook uses."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", out)
    return out


def parse_codebook() -> tuple[list[dict], int]:
    text = CODEBOOK.read_text(encoding="utf-8")
    rows = []
    # Only the main table; the notes section has smaller tables of its own.
    variables = text.split("## Variables", 1)[1].split("\n## ", 1)[0]
    for line in variables.splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) != 5:
            sys.exit(f"codebook row does not have 5 cells: {line[:80]}")
        name = re.match(r"`([^`]+)`", cells[0]).group(1)
        rows.append({"name": name, "type": cells[1], "filled": cells[2],
                     "values": cells[3], "meaning": cells[4]})
    n_rows = int(re.search(r"\*\*([\d,]+) rows\*\*", text).group(1).replace(",", ""))
    return rows, n_rows


def schema_rows(fields: list[dict]) -> str:
    unknown = [f["name"] for f in fields if f["name"] not in GROUP_OF]
    if unknown:
        sys.exit(f"add these variables to GROUPS in tools/build_site.py: {unknown}")
    out = []
    for f in fields:
        name = f["name"]
        note = NOTES.get(name)
        note_link = (f'<a class="note-link" href="#note-{note}">Note'
                     f'<span class="sr-only"> on {name}</span></a>') if note else ""
        values = (f'<span class="values">Values: {md_inline(f["values"])}</span>'
                  if f["values"] not in ("", "—") else "")
        out.append(
            f'          <tr data-group="{GROUP_OF[name]}"><td class="var-cell"><code>{name}</code>{note_link}</td>'
            f'<td data-label="Group">{GROUP_OF[name]}</td><td data-label="Type">{html.escape(f["type"])}</td>'
            f'<td data-label="Filled">{html.escape(f["filled"])}</td>'
            f'<td class="meaning-cell">{md_inline(f["meaning"])}{values}</td></tr>')
    return "\n".join(out)


def size_label(path: Path) -> str:
    size = path.stat().st_size
    if size >= 1_000_000:
        return f"{size / 1_000_000:.1f} MB"
    return f"{max(1, round(size / 1000))} KB"


def file_rows(n_rows: int, n_cols: int, cfg: dict) -> str:
    out = []
    for rel, purpose, notes in FILES:
        path = SITE / rel
        if not path.exists():
            sys.exit(f"missing release file: {rel}")
        name = Path(rel).name
        notes = notes.format(rows=f"{n_rows:,}", cols=n_cols)
        # Data files can be kept off the site (config "dataOnSite": false) and
        # downloaded from the Zenodo record instead.
        on_site = cfg.get("dataOnSite", True) or not rel.startswith("downloads/data/")
        record = cfg["doi"].rsplit("zenodo.", 1)[-1]
        if on_site:
            cell, where = f'<a href="{rel}" download><code>{name}</code></a>', ""
        elif cfg.get("linkRecord") is False:
            cell, where = f'<code>{name}</code>', " · on Zenodo"
        elif cfg.get("doiPublished"):
            cell = (f'<a href="https://zenodo.org/records/{record}/files/{name}?download=1">'
                    f'<code>{name}</code></a>')
            where = " · downloads from Zenodo"
        else:
            cell, where = f'<code>{name}</code>', " · from the Zenodo record"
        out.append(
            f'          <tr><td class="var-cell">{cell}</td>'
            f'<td data-label="Purpose">{purpose}</td><td data-label="Notes">{notes} · {size_label(path)}{where}</td></tr>')
    return "\n".join(out)


def splice(page: str, marker: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {marker}:start[^>]*-->\n).*?(<!-- {marker}:end -->)", re.S)
    if not pattern.search(page):
        sys.exit(f"marker '{marker}' not found")
    return pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(2), page)


# --- about.html: creators, citation, paper status ---------------------------

def load_config() -> dict:
    """assets/config.js is `window.SITE_CONFIG = {...JSON...};`."""
    text = CONFIG.read_text(encoding="utf-8")
    body = text.split("=", 1)[1].strip().rstrip(";")
    return json.loads(body)


def _initials(given: str) -> str:
    return " ".join(f"{part[0]}." for part in given.split())


def apa_authors(creators: list[dict]) -> str:
    names = [f"{c['family']}, {_initials(c['given'])}" for c in creators]
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + ", &amp; " + names[-1]


def creators_html(cfg: dict) -> str:
    items = []
    for i, c in enumerate(cfg["creators"], 1):
        orcid = (f'<a class="orcid" href="https://orcid.org/{html.escape(c["orcid"])}">ORCID {html.escape(c["orcid"])}</a>'
                 if c.get("orcid") else "")
        items.append(
            f'          <li class="creator reveal"><span class="creator-order">{i:02d}</span>'
            f'<div><h3>{html.escape(c["name"])}</h3><p>{html.escape(c["affiliation"])}</p>{orcid}</div></li>')
    note = ('\n        <p class="provisional-note">Provisional list: to be confirmed by the team '
            'before the Zenodo record is published, so that early citations carry the '
            'right list.</p>') if cfg.get("creatorsProvisional") else ""
    return '        <ol class="creator-list">\n' + "\n".join(items) + "\n        </ol>" + note


def citation_html(cfg: dict) -> str:
    doi_url = f"https://doi.org/{cfg['doi']}"
    apa = (f"{apa_authors(cfg['creators'])} ({cfg['year']}). <em>{html.escape(cfg['datasetTitle'])}</em> "
           f"(Version {cfg['version']}) [Data set]. {cfg['publisher']}. {doi_url}")
    first = cfg["creators"][0]["family"].lower()
    key = f"{first}{cfg['year']}nepalgenz"
    bib_authors = " and ".join(f"{c['family']}, {c['given']}" for c in cfg["creators"])
    bibtex = (f"@dataset{{{key},\n"
              f"  author    = {{{bib_authors}}},\n"
              f"  title     = {{{cfg['datasetTitle']}}},\n"
              f"  year      = {{{cfg['year']}}},\n"
              f"  version   = {{{cfg['version']}}},\n"
              f"  publisher = {{{cfg['publisher']}}},\n"
              f"  doi       = {{{cfg['doi']}}},\n"
              f"  url       = {{{doi_url}}}\n}}")
    status = "" if cfg.get("doiPublished") else (
        '<p class="cite-status">The DOI is reserved but the Zenodo record is not yet public, '
        "so the link will not resolve until release.</p>")
    paper = (f'        <article class="cite-card reveal"><h3>Dataset paper</h3><p>{html.escape(cfg["paperTitle"])}. '
             f'<a href="{html.escape(cfg["paper"])}">Read the paper</a>.</p></article>\n'
             if cfg.get("paper") else "")
    return f"""      <div class="cite-grid">
        <article class="cite-card reveal"><h3>Dataset</h3><p id="cite-apa" class="citation">{apa}</p>{status}<button class="text-link button-link" type="button" data-copy-target="cite-apa">Copy citation</button></article>
        <article class="cite-card reveal"><h3>BibTeX</h3><pre id="cite-bibtex" class="bibtex">{html.escape(bibtex)}</pre><button class="text-link button-link" type="button" data-copy-target="cite-bibtex">Copy BibTeX</button></article>
{paper}      </div>"""


def paper_meta_html(cfg: dict) -> str:
    paper = (f'<dt>Paper</dt><dd><a href="{html.escape(cfg["paper"])}">Read the paper</a></dd>'
             if cfg.get("paper") else "")
    return (f'      <dl class="page-meta">{paper}'
            f'<dt>Dataset</dt><dd>v{cfg["version"]}</dd>'
            f'<dt>DOI</dt><dd>{cfg["doi"]}{"" if cfg.get("doiPublished") else " (reserved)"}</dd></dl>')


# --- data.html: composition -----------------------------------

def _table(caption: str, head: list[str], body: list[list[str]], note: str = "",
           total_last: bool = False) -> str:
    th = "".join(f'<th scope="col">{h}</th>' for h in head)
    trs = []
    for row in body:
        cells = [f'<th scope="row">{row[0]}</th>'] + [
            f'<td data-label="{head[i + 1]}">{v}</td>' for i, v in enumerate(row[1:])]
        trs.append("<tr>" + "".join(cells) + "</tr>")
    if total_last:
        trs[-1] = trs[-1].replace("<tr>", '<tr class="total">', 1)
    foot = f'<p class="table-note">{note}</p>' if note else ""
    return (f'        <figure class="comp-table reveal"><figcaption>{caption}</figcaption>'
            f'<div class="file-table-wrap" role="region" aria-label="{caption}" tabindex="0">'
            f'<table class="file-table compact"><thead><tr>{th}</tr></thead><tbody>'
            + "".join(trs) + f"</tbody></table></div>{foot}</figure>")


def composition_html(df) -> str:
    fmt = lambda n: f"{int(n):,}"
    pct = lambda x: f"{x * 100:.1f}%" if 0 < x < 0.01 else f"{x * 100:.0f}%"
    platforms = [("instagram", "Instagram"), ("tiktok", "TikTok")]
    on = df.is_relevant_ontopic.astype(bool)

    route_rows = []
    for route, label in [("account", "Account"), ("hashtag", "Hashtag"),
                         ("sound", "Sound"), ("search", "Search")]:
        cells = [label]
        for p, _ in platforms:
            n = int(((df.collection_route == route) & (df.platform == p)).sum())
            cells.append(fmt(n) if n else "—")
        n_all = int((df.collection_route == route).sum())
        cells += [fmt(n_all), pct(on[df.collection_route == route].mean())]
        route_rows.append(cells)
    route_rows.append(["All routes"] + [fmt((df.platform == p).sum()) for p, _ in platforms]
                      + [fmt(len(df)), pct(on.mean())])

    phases = ["before_ban", "before_protest", "active_protest", "political_transition",
              "post_transition", "aftermath"]
    phase_rows = []
    for ph in phases:
        sub = df.phase == ph
        phase_rows.append([ph.replace("_", " ").capitalize().replace("Post transition", "Post-transition")]
                          + [fmt((sub & (df.platform == p)).sum()) for p, _ in platforms]
                          + [fmt(sub.sum()), fmt((sub & on).sum())])

    def layer(mask_fn):
        return [pct(mask_fn(df[df.platform == p]).mean()) for p, _ in platforms] + [pct(mask_fn(df).mean())]
    present = lambda s: s.notna() & s.astype(str).str.strip().ne("")
    layer_rows = [
        ["Caption text"] + layer(lambda d: d.caption_char_len.fillna(0) > 0),
        ["Image text (OCR)"] + layer(lambda d: d.has_ocr.astype(bool)),
        ["Speech transcript"] + layer(lambda d: d.has_transcript.astype(bool)),
        ["Machine translation"] + layer(lambda d: d.translation_status.eq("translated")),
        ["Any text at all"] + layer(lambda d: present(d.text)),
    ]
    script_rows = []
    for sc, label in [("devanagari", "Devanagari"), ("latin", "Latin"), ("mixed", "Mixed")]:
        script_rows.append([label] + layer(lambda d, sc=sc: d.script.eq(sc)))

    return "\n".join([
        '        <div class="comp-grid">',
        _table("Posts by collection route and platform", ["Route", "Instagram", "TikTok", "All", "Movement-related (%)"],
               route_rows, "Movement-related: share with <code>is_relevant_ontopic = 1</code>.", total_last=True),
        _table("Posts by phase and platform", ["Phase", "Instagram", "TikTok", "All", "Movement-related (n)"], phase_rows),
        _table("Text layers available", ["Layer", "Instagram", "TikTok", "All"], layer_rows,
               "Share of posts on which each layer is present."),
        _table("Caption script", ["Script", "Instagram", "TikTok", "All"], script_rows),
        "        </div>",
    ])


def check_numbers(df) -> list[str]:
    fmt = lambda n: f"{int(n):,}"
    expected = {
        "index.html": [f"{fmt(df[df.platform == 'instagram'].has_transcript.sum())} Instagram posts",
                       fmt(len(df)), fmt(df.author_pseudonym.nunique()),
                       fmt(df.is_relevant_ontopic.sum()), str(len(df.columns)),
                       str(df.iso_year_week.nunique())]
                      + [fmt(n) for n in df.platform.value_counts()]
                      + [f"{fmt(n)} posts" for n in df.phase.value_counts()]
                      + [f"{fmt(n)} posts" for n in df.collection_route.value_counts()],
        "data.html": [f"{df.iso_year_week.min()} → {df.iso_year_week.max()}"],
        "methods.html": [f"{fmt(n)} posts" for n in df.collection_route.value_counts()]
                        + [f"{fmt(df[df.platform == 'instagram'].has_transcript.sum())} Instagram posts"]
                        + [fmt(n) for n in df.translation_status.value_counts()],
    }
    tiktok_only = set(df.collection_route.unique()) - set(
        df.loc[df.platform == "instagram", "collection_route"].unique())
    problems = []
    if tiktok_only != {"search", "sound"}:
        problems.append(f"pages say search and sound are TikTok-only; data says {sorted(tiktok_only)}")
    for page, numbers in expected.items():
        text = (SITE / page).read_text(encoding="utf-8")
        problems += [f"{page}: expected '{n}' from the data" for n in numbers if n not in text]
    return problems


def main() -> None:
    check_only = "--check" in sys.argv
    fields, n_rows = parse_codebook()
    cfg = load_config()
    try:
        import pandas as pd
        frame = pd.read_parquet(PARQUET)
    except ImportError:
        frame = None
        print("[build] pandas not installed: composition tables and number check skipped")

    pages = {DATA_HTML: [("schema", schema_rows(fields)),
                         ("files", file_rows(n_rows, len(fields), cfg))],
             ABOUT_HTML: [("paper-meta", paper_meta_html(cfg)),
                          ("creators", creators_html(cfg)),
                          ("citation", citation_html(cfg))]}
    if frame is not None:
        pages[DATA_HTML].append(("composition", composition_html(frame)))

    stale = []
    for path, parts in pages.items():
        page = path.read_text(encoding="utf-8")
        built = page
        for marker, body in parts:
            built = splice(built, marker, body)
        if built == page:
            continue
        if check_only:
            stale.append(path.name)
        else:
            path.write_text(built, encoding="utf-8")
            print(f"[build] {path.name}: {', '.join(m for m, _ in parts)}")
    if stale:
        sys.exit(f"out of date: {', '.join(stale)}; run python3 tools/build_site.py")

    problems = check_numbers(frame) if frame is not None else []
    for p in problems:
        print(f"[check] MISMATCH {p}")
    if problems:
        sys.exit(1)
    print("[check] pages are up to date" + (" and numbers match the data" if frame is not None else ""))


if __name__ == "__main__":
    main()
