"""Render the dated AE YouTube series on its canonical blog pages during release."""
import json
import re
import sys
from datetime import date
from html import escape
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PUBLIC = REPO / sys.argv[1]
entries = json.loads((REPO / "content/youtube-articles.json").read_text())

def page_for(route):
    page = PUBLIC / route.strip("/") / "index.html"
    if page.exists():
        return page
    return page.parent.with_suffix(".html")

def video_article(entry):
    video = entry["video"]
    title = escape(entry["title"])
    released = date.fromisoformat(entry["released"])
    if released > date.today() or not re.fullmatch(r"[\w-]{11}", video):
        raise ValueError(video)
    headings = "".join(
        f'<h3>{escape(heading)}</h3><p>{escape(body)}</p>'
        for heading, body in entry["sections"]
    )
    sources = " · ".join(
        f'<a href="{escape(url)}">{escape(name)}</a>'
        for name, url in entry["sources"].items()
    )
    return f"""
<section id="video-{video}" class="content-section ae-film" style="scroll-margin-top:110px;background:#f5f7fa;padding:36px 0;text-align:left">
  <div class="container narrow" style="max-width:800px;margin:auto;box-sizing:border-box;padding:0 5%">
    <p style="font-size:15px;color:#46596a"><a href="/blog/#video-library">AE Tax Advisors videos</a> · Released <time datetime="{released}">{released.strftime('%B %d, %Y').replace(' 0',' ')}</time></p>
    <h2 style="font-size:clamp(25px,3.2vw,36px);line-height:1.2">{title}</h2>
    <p>{escape(entry['intro'])}</p>
    <figure style="margin:24px 0">
      <iframe width="640" height="360" style="display:block;width:100%;height:auto;aspect-ratio:16/9;border:0;border-radius:10px" loading="lazy" src="https://www.youtube.com/embed/{video}" title="{title}" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
      <figcaption style="margin-top:10px"><a href="https://www.youtube.com/watch?v={video}">Watch on YouTube</a></figcaption>
    </figure>
    {headings}
    <p style="font-size:15px"><strong>Federal tax sources</strong> · {sources}</p>
  </div>
</section>
"""

def add_article(entry):
    page = page_for(entry["path"])
    source = page.read_text()
    video = entry["video"]
    if f'id="video-{video}"' in source:
        return
    if f'/embed/{video}' in source:
        # Move the original S corporation player into the article and keep its supporting notes.
        start = source.index('<div class="video-embed">')
        end = source.index('</p>', start) + len('</p>')
        assert f'/embed/{video}' in source[start:end]
        source = source[:start] + source[end:]
    heading = source.index('</h1>') + len('</h1>')
    end = source.index('</section>', heading) + len('</section>')
    # Some legacy templates put all of the text inside one section.
    if end - heading > 1000:
        if 'class="post-header"' in source[:heading]:
            end = source.index('</div>', heading) + len('</div>')
        else:
            end = source.index('</p>', heading) + len('</p>')
    article = video_article(entry)
    updated = source[:end] + article + source[end:]
    assert updated.count('/embed/' + video) >= 1
    assert f'https://www.aetaxadvisors.com{entry["path"]}"' in updated
    page.write_text(updated)

def add_directory():
    page = page_for("/blog/")
    source = page.read_text()
    if 'id="video-library"' in source:
        return
    links = []
    for entry in sorted(entries, key=lambda row: row['released'], reverse=True):
        released = date.fromisoformat(entry['released'])
        href = entry["path"] + "#video-" + entry["video"]
        links.append(f'<li style="margin:12px 0"><time datetime="{released}">{released:%b %d, %Y}</time> · <a href="{href}">{escape(entry["title"])}</a></li>')
    block = f"""
<section class="content-section" style="padding:22px 0;background:#f5f7fa">
  <div class="container">
    <details id="video-library" style="scroll-margin-top:110px">
      <summary style="cursor:pointer;color:#12375a;font-size:20px;font-weight:700">Watch AE Tax Advisors videos and read the articles ({len(links)})</summary>
      <ul style="list-style:none;padding:0">{"".join(links)}</ul>
    </details>
  </div>
</section>
"""
    end = source.index('</section>', source.index('<h1>')) + len('</section>')
    page.write_text(source[:end] + block + source[end:])

assert len({e["video"] for e in entries}) == len({e["path"] for e in entries}) == len(entries)
for entry in entries:
    add_article(entry)
add_directory()
print(f"Added {len(entries)} video articles to the blog")
