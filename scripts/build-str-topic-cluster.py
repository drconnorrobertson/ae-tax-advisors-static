"""Refresh the STR service and playbook and render new articles from reviewed source copy."""
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://www.aetaxadvisors.com'
HUB = '/short-term-rentals/'
ADVISOR = '/short-term-rental-tax-strategy/'
COMPARE = '/compare/best-tax-advisors-short-term-rental-owners/'


def page(route):
    return ROOT / route.strip('/') / 'index.html'


def link(label, route):
    return f'<a href="{escape(route)}">{escape(label)}</a>'


def list_links(items):
    return '<ul>\n' + '\n'.join(f'<li>{link(label, route)}</li>' for label, route in items) + '\n</ul>'


def read_groups():
    groups = []
    for line in (ROOT / 'scripts/str-topic-index.txt').read_text().splitlines():
        if line.startswith('# '):
            groups.append((line[2:], []))
        else:
            groups[-1][1].append(tuple(line.split('|')))
    items = [item for _, group in groups for item in group]
    assert len(items) == 100 and len({route for _, route in items}) == 100
    return groups


def set_meta(html, title, description, headline):
    def update_tag(match):
        tag = match[0]
        key = re.search(r'\b(?:property|name)="([^"]+)"', tag)
        value = {
            'description': description, 'og:description': description,
            'twitter:description': description, 'og:title': title, 'twitter:title': title,
        }.get(key[1] if key else '')
        return tag if value is None else re.sub(r'\bcontent="[^"]*"', f'content="{escape(value)}"', tag, count=1)

    html = re.sub(r'<meta\b[^>]*>', update_tag, html)
    html = re.sub(r'<title>.*?</title>', f'<title>{escape(title)}</title>', html, count=1)
    html = re.sub(r'<h1\b([^>]*)>.*?</h1>', lambda m: f'<h1{m[1]}>{escape(headline)}</h1>', html, count=1)

    def update_schema(match):
        data = json.loads(match[2])
        def visit(node):
            if isinstance(node, dict):
                kind = node.get('@type', [])
                if isinstance(kind, str):
                    kind = [kind]
                if set(kind) & {'WebPage', 'Service', 'Article', 'BlogPosting'} and node.get('url') == DOMAIN + route_for_schema:
                    for field, value in [('name', headline), ('headline', headline), ('description', description)]:
                        if field in node:
                            node[field] = value
                for value in node.values():
                    visit(value)
            elif isinstance(node, list):
                for child in node:
                    visit(child)
        visit(data)
        return match[1] + json.dumps(data, ensure_ascii=False, indent=2).replace('<', r'\u003c') + '</script>'

    route_for_schema = re.search(r'<link\s+rel="canonical"\s+href="https://www\.aetaxadvisors\.com([^"]+)"', html)
    if route_for_schema:
        route_for_schema = route_for_schema[1]
        html = re.sub(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)(.*?)</script>', update_schema, html, flags=re.S)
    return html


def add_block(html, key, body):
    start = f'<!-- str-cluster:{key}:start -->'
    end = f'<!-- str-cluster:{key}:end -->'
    html = re.sub(re.escape(start) + r'.*?' + re.escape(end) + r'\n?', '', html, flags=re.S)
    block = f'{start}\n<section class="content-section"><div class="container narrow">\n{body}\n</div></section>\n{end}\n'
    if '</main>' not in html:
        raise ValueError(f'Missing main for {key}')
    return html.replace('</main>', block + '</main>', 1)


def render_articles(groups, template):
    header = re.search(r'<header>.*?</header>', template, re.S)[0]
    footer = re.search(r'<footer\b.*?</footer>', template, re.S)[0]
    metadata = {route: (label, group) for _, group in groups for label, route in group}
    routes = []
    copy = (ROOT / 'scripts/str-topic-articles.txt').read_text()
    for source in re.split(r'^# ', copy, flags=re.M)[1:]:
        source_line, *lines = source.strip().splitlines()
        slug, citation, citation_label = source_line.split('|')
        route = HUB + slug + '/'
        title, group = metadata[route]
        intro = lines.pop(0)
        body = '\n'.join(f'<h2>{escape(line[3:])}</h2>' if line.startswith('## ') else f'<p>{escape(line)}</p>' for line in lines)
        related = [(label, path) for label, path in group if path != route][:3]
        description = intro.split('. ')[0].rstrip('.') + '.'
        article = json.dumps({
            '@context': 'https://schema.org', '@type': 'Article',
            'headline': title, 'description': description, 'url': DOMAIN + route,
            'mainEntityOfPage': DOMAIN + route,
            'author': {'@type': 'Organization', 'name': 'AE Tax Advisors', 'url': DOMAIN},
        }, ensure_ascii=False).replace('<', r'\u003c')
        html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | AE Tax Advisors</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{DOMAIN + route}">
<meta property="og:type" content="article">
<meta property="og:url" content="{DOMAIN + route}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{article}</script>
</head>
<body>
{header}
<main>
<section class="page-header"><div class="container narrow">
<nav aria-label="Breadcrumb">{link('Short-Term Rental Tax Playbook', HUB + '#str-topic-library')}</nav>
<h1>{escape(title)}</h1>
<p>{escape(intro)}</p>
</div></section>
<section class="content-section"><div class="container narrow">
{body}
<p>{link(citation_label, citation)}</p>
<h2>Related short-term rental tax resources</h2>
{list_links(related)}
<p>{link('Talk with a short-term rental tax advisor', ADVISOR)} about how these questions apply to your property.</p>
</div></section>
</main>
{footer}
</body>
</html>
'''
        destination = page(route)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(html)
        routes.append(route)
    return routes


def main():
    groups = read_groups()
    new_routes = render_articles(groups, page(ADVISOR).read_text())
    for _, group in groups:
        for _, route in group:
            if not page(route).exists():
                raise ValueError(f'Missing article: {route}')

    directory = [
        '<h2 id="str-topic-library">Short-term rental tax topics</h2>',
        '<p>Find a guide, worksheet or case study for the decision in front of you.</p>',
        '<nav aria-label="Short-term rental tax topics">' + list_links(
            [(group_name, f'#str-topics-{i}') for i, (group_name, _) in enumerate(groups, 1)]
        ) + '</nav>',
    ]
    for i, (group_name, group) in enumerate(groups, 1):
        results = [(label, route) for label, route in group if route != HUB]
        directory.append(f'<h3 id="str-topics-{i}">{escape(group_name)}</h3>\n{list_links(results)}')
    hub = page(HUB)
    hub_html = add_block(hub.read_text(), 'directory', '\n'.join(directory))
    jump = '<p data-str-library-jump><a href="#str-topic-library">Browse short-term rental tax questions by topic</a></p>'
    if 'data-str-library-jump' not in hub_html:
        hub_html = hub_html.replace('<main>', '<main>\n<div class="container narrow">' + jump + '</div>', 1)
    hub.write_text(hub_html)

    worksheets = [
        ('/guides/str-tax-cost-segregation/average-stay-tests/', 'average',
         '''<h2>Estimate average customer use</h2>
<p>For a single class of use, enter totals from your eligible guest stays. Where the rules require separate classes of use, use the weighted calculation described above.</p>
<form id="str-average-stay-form">
<p><label>Customer-use periods <input type="number" min="1" step="1" name="customer-uses" required></label></p>
<p><label>Total days in those periods <input type="number" min="1" step="1" name="occupied-days" required></label></p>
<p><button type="submit" class="btn btn-primary">Calculate average</button></p>
<output id="str-average-stay-result" aria-live="polite"></output>
</form>
<script src="/assets/str-average-stay.js" defer></script>'''),
        ('/blog/material-participation-hours-tracking-template/', 'download-log',
         '<h2>Download the participation log</h2><p>Copy the sample format and record the task, duration, person and evidence for each entry. Keep vendor time separate for comparison.</p><p><a href="/assets/str-participation-log-template.csv" download>Download participation log CSV</a></p>'),
        (HUB + 'pre-closing-tax-review/', 'download-checklist',
         '<h2>Download the buyer checklist</h2><p>Use the worksheet to record the source, owner and status of each item before the tax review.</p><p><a href="/assets/str-pre-closing-checklist.csv" download>Download pre-closing checklist CSV</a></p>'),
    ]
    for route, key, block in worksheets:
        destination = page(route)
        destination.write_text(add_block(destination.read_text(), key, block))

    updates = [
        (ADVISOR, 'Short-Term Rental Tax Advisor for Airbnb & Vrbo Owners',
         'Short-Term Rental Tax Advisor for Airbnb & Vrbo Owners',
         'Work with an STR tax advisor on Airbnb and Vrbo tax planning, material participation, depreciation, and federal and state filing coordination.',
         'Get help with your next STR tax decision',
         'Select the stage that fits your property. Bring your booking and operating records so the advisor can work from the facts of your rental.',
         [('Buying a rental', HUB + 'pre-closing-tax-review/'), ('Preparing an STR return', '/services/short-term-rental-tax-preparation/'), ('Comparing short-term rental tax advisors', COMPARE)]),
        (COMPARE, 'Best STR Tax Advisors for Airbnb & Vrbo Owners',
         'Best STR Tax Advisors for Airbnb and Vrbo Owners',
         'Compare short-term rental tax professionals by planning scope, filing support, participation review, cost segregation coordination and published fees.',
         'Interview an STR tax professional',
         'AE Tax Advisors publishes this comparison and is one of the firms included. Use the same facts and questions with each firm, and confirm the quoted scope before signing.',
         [('Questions to ask an Airbnb tax accountant', HUB + 'advisor-interview/'), ('Compare STR advisory costs', HUB + 'advisor-cost/'), ('AE short-term rental tax advisory services', ADVISOR)]),
        ('/rental-property-tax-planning/', 'Rental Property Tax Advisor for Landlords & STR Owners',
         'Rental Property Tax Planning for Landlords and STR Owners',
         'Get rental property tax advice for long-term rentals, vacation rentals and mixed portfolios. Explore planning for deductions, depreciation and sales.',
         'Find the right rental tax advisor for your portfolio',
         'Start with your property mix, ownership and next decision. An operating vacation rental, a long-term rental and a property you plan to sell may each need a different review.',
         [('Short-term rental tax advisor', ADVISOR), ('Compare tax advisors for long-term rental owners', '/compare/best-tax-advisors-long-term-rental-owners/'), ('Short-Term Rental Tax Playbook', HUB + '#str-topic-library')]),
        ('/compare/best-tax-advisors-real-estate/', 'Best Real Estate Tax Advisors for Rental Investors',
         'Best Real Estate Tax Advisors for Rental Investors',
         'Compare real estate tax advisors for rental and mixed portfolios. Evaluate filing support, entity planning, depreciation, and sale planning before you hire.',
         'Compare the scope your real estate portfolio needs',
         'AE Tax Advisors publishes this guide. Give each firm the same property and entity list so you can compare how it handles state filings, depreciation schedules and an eventual sale.',
         [('Review real estate tax planning services', '/real-estate-tax-planning/'), ('Compare advisors specializing in short-term rentals', COMPARE), ('See rental property tax planning services', '/rental-property-tax-planning/')]),
    ]
    for route, title, headline, description, heading, intro, items in updates:
        destination = page(route)
        html = set_meta(destination.read_text(), title, description, headline)
        destination.write_text(add_block(html, 'advisor-path', f'<h2>{escape(heading)}</h2><p>{escape(intro)}</p>\n{list_links(items)}'))

    for name in ['sitemap.xml', 'sitemap-pages.xml']:
        sitemap = ROOT / name
        xml = sitemap.read_text()
        missing = [route for route in new_routes if f'<loc>{DOMAIN + route}</loc>' not in xml]
        additions = ''.join(f'  <url><loc>{DOMAIN + route}</loc></url>\n' for route in missing)
        sitemap.write_text(xml.replace('</urlset>', additions + '</urlset>'))
    print(f'Mapped 100 unique destinations and rendered {len(new_routes)} articles.')


if __name__ == '__main__':
    main()
