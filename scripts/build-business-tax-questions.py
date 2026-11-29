"""Render the authored business tax answers and their sitemap."""

import csv
from datetime import date
import html
from pathlib import Path
import re
import runpy
import sys
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from site_template import SITE, article_schema, breadcrumb_schema, build_page, page_header

DATA = ROOT / "content/business-tax-questions"
SECTION = "/business-tax-questions/"
MARKDOWN = runpy.run_path(str(ROOT / "scripts/seo-expansion-20261028.py"))["markdown"]


def write_page(output, path, markup):
    destination = output / path.strip("/") / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(markup, encoding="utf-8")


def main(output):
    with (DATA / "questions.csv").open(encoding="utf-8", newline="") as catalog:
        questions = {row["id"]: row for row in csv.DictReader(catalog)}
    if len(questions) != 1000 or len({row["slug"] for row in questions.values()}) != 1000:
        raise ValueError("Expected 1,000 question IDs and unique slugs")

    completed = []
    base_trail = [("Home", "/"), ("Business tax questions", SECTION)]
    for article in sorted(DATA.glob("*.md"), key=lambda file: int(file.stem)):
        question = questions[article.stem]
        title = question["title"]
        heading, metadata, copy = article.read_text(encoding="utf-8").strip().split("\n\n", 2)
        date_line, summary = metadata.splitlines()
        if heading != f"# {title}" or not date_line.startswith("Date: ") or not summary.startswith("Summary: "):
            raise ValueError(f"Check the exact title, date and summary in {article.name}")

        published = date.fromisoformat(date_line.removeprefix("Date: ")).isoformat()
        description = summary.removeprefix("Summary: ")
        markup = MARKDOWN(copy)
        words = len(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())
        citations = list(dict.fromkeys(re.findall(r'href="(https://[^"]+)"', markup)))
        internal = set(re.findall(r'href="(/[^"]+)"', markup))
        if words != 2500 or len(citations) < 2 or not internal:
            raise ValueError(f"{article.name}: {words} words, {len(citations)} citations, {len(internal)} related links")

        path = SECTION + question["slug"] + "/"
        trail = [*base_trail, (title, path)]
        body = page_header(h1=html.escape(title), subtitle=html.escape(description), trail=trail)
        body += f'<article class="content-section"><div class="container narrow">{markup}</div></article>'
        schema = article_schema(
            title=title, description=description, url=SITE + path, published=published,
            modified=published, section=question["topic"], citations=citations,
        )
        write_page(output, path, build_page(
            title=title, description=description, path=path, body=body,
            schemas=[schema, breadcrumb_schema(trail)], published=published, modified=published,
        ))
        completed.append((path, title, description, published))
        print(f"{path} — {words} words, {len(citations)} citations, {len(internal)} related links")

    if not completed:
        raise ValueError("No business tax answers were rendered")
    title = "Business tax questions"
    description = "Answers to U.S. business owners’ tax questions, with links to official guidance and related AE Tax Advisors resources."
    links = "".join(
        f'<li><a href="{path}">{html.escape(question)}</a><p>{html.escape(summary)}</p></li>'
        for path, question, summary, _ in completed
    )
    body = page_header(h1=title, subtitle=description, trail=base_trail)
    body += f'<section class="content-section"><div class="container narrow"><h2>Tax guides</h2><ul>{links}</ul></div></section>'
    write_page(output, SECTION, build_page(
        title=title, description=description, path=SECTION, body=body,
        schemas=[breadcrumb_schema(base_trail)],
        published=min(item[3] for item in completed), modified=max(item[3] for item in completed),
        og_type="website",
    ))
    urls = "".join(f"  <url><loc>{escape(SITE + path)}</loc></url>\n" for path in [SECTION, *(item[0] for item in completed)])
    (output / "sitemap-business-tax-questions.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + '</urlset>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
