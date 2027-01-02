"""Use existing sections and links on published buying guides."""
from html import escape, unescape
import re
from urllib.parse import urlsplit

HEADING = re.compile(r'<h2\b([^>]*)>(.*?)</h2>', re.S)
ID = re.compile(r'''\bid=["']([^"']+)["']''')
READING = re.compile(
    r'<section class="content-section fade-in-section">\s*<div class="container narrow">\s*'
    r'<h2>(Related Reading|Compare other firms on your shortlist)</h2>\s*'
    r'<ul class="related-links">(.*?)</ul>\s*</div>\s*</section>', re.S)
ITEM = re.compile(r'<li>\s*<a href="([^"]+)">[^<]+</a>\s*</li>')

# Short labels for long or recurring headings. Other links use the page's own wording.
LABELS = {
    'At a glance: what to put in the two proposals': 'Proposal comparison',
    'How these two options change your shortlist': 'Shortlist criteria',
    'Two questions that make the comparison concrete': 'Two questions to ask',
    'Questions for the actual engagement': 'Engagement questions',
    'Compare the documented scope': 'Compare scope',
    'The decision to make': 'Key decision',
    'A quote request tailored to this decision': 'Request a quote',
    'Current personal-filing displays': 'Filing prices',
    'Check Free Edition eligibility separately': 'Free Edition eligibility',
    'Confirm the complete checkout amount': 'Checkout total',
    'Choose how the return will be prepared': 'Filing options',
    'Choose an advisor who can connect all the relevant returns': 'Coordinating returns',
    'Compare the scope your real estate portfolio needs': 'Portfolio scope',
    'Compare total annual scope without assuming a renewal term': 'Annual scope',
    'Compare written proposals on the same facts': 'Written proposals',
    'Estimate Your Complete Tax Engagement Cost': 'Engagement estimator',
    'Our Services': 'Service fees',
    'Specialized Services': 'Specialized services',
    'A La Carte Add-Ons': 'Add-on fees',
    'Estimate the standard study fee by square footage': 'Study fee estimator',
    'Compare proposals using the same facts': 'Compare proposals',
    'What should the proposal include?': 'Proposal checklist',
    'Five-Question Fit Assessment': 'Start the assessment',
    'Compare the Full Shortlist': 'Full shortlist',
    'Find the comparison that answers your decision': 'Choose a comparison',
    'Proactive Tax Advisory Firms': 'Tax advisors',
    'National Accounting Firms': 'National firms',
    'Real Estate Tax Firms': 'Real estate firms',
    'Software and Retail Preparers': 'Software and retail',
    'Side-by-Side Comparison': 'Side-by-side comparison',
    'Separate the services in your quote': 'Quote breakdown',
    'A fee comparison using your records': 'Fee example',
    'A situation worth comparing': 'Example',
    'Compare total cost before switching': 'Switching costs',
    'Ask for a proposal you can compare': 'Proposal checklist',
    'Compare the engagement': 'Compare scope',
    'Frequently Asked Questions': 'FAQs',
    'Official sources and research date': 'Sources and date',
    'Official sources': 'Sources',
}
PRIORITY = {
    '/pricing/': ['Engagement estimator', 'Service fees', 'Specialized services', 'Add-on fees'],
    '/cost-segregation-study-cost-pricing/': ['Proposal checklist', 'Study fee estimator', 'Compare proposals', 'FAQs'],
    '/compare/': ['Tax advisors', 'National firms', 'Real estate firms', 'Software and retail'],
    '/compare/tax-advisor-fit-assessment/': ['Start the assessment', 'Full shortlist', 'How to Use the Result', 'FAQs'],
}


def is_guide(path):
    return path.startswith('/compare/') or path in PRIORITY


def tidy_reading(html, path):
    """Keep every distinct destination in plain reading lists, in editorial order."""
    seen = {path}
    lists = {}
    for match in READING.finditer(html):
        title, body = match.groups()
        if ITEM.sub('', body).strip():
            continue
        items = lists.setdefault(title, {})
        for item in ITEM.finditer(body):
            if item[1] not in seen:
                seen.add(item[1])
                items[item[1]] = item[0]

    def replace(match):
        title, body = match.groups()
        if ITEM.sub('', body).strip():
            return match[0]
        items = lists.pop(title, {})
        if not items:
            return ''
        return match[0][:match.start(2) - match.start()] + '\n'.join(items.values()) + '</ul></div></section>'

    html = READING.sub(replace, html)
    # Some legacy templates put lists inside a longer section.
    def remove_self(match):
        if len(ITEM.findall(match[0])) < 2:
            return match[0]
        return ITEM.sub(lambda item: '' if item[1] == path else item[0], match[0])

    return re.sub(r'<ul class="related-links">(?:(?!</?ul\b).)*</ul>', remove_self, html, flags=re.S)


def jumps(html, path):
    if 'ae-compare-jumps' in html or 'ae-compare-return' in html:
        return html
    if 'class="comparison-toc"' in html:
        # Long-form guides already have a full contents list.
        html = html.replace('class="comparison-toc"', 'class="comparison-toc" id="guide-contents"', 1)
        return html.replace('</main>', '<p class="container narrow ae-compare-return">'
                            '<a href="#guide-contents">Back to page contents</a></p></main>', 1)
    if '</h1>' not in html or '</main>' not in html:
        return html
    start = html.index('</h1>') + len('</h1>')
    end = html.index('</main>', start)
    options = {}
    for heading in HEADING.finditer(html, start, end):
        title = ' '.join(unescape(re.sub('<[^>]+>', '', heading[2])).split())
        title = re.sub(r' \(\d+\)$', '', title)
        label = LABELS.get(title, title)
        if len(label) <= 48 and not re.search(
                r'^Related |^Talk Through|^AE Engagement|^Publisher|^Research customer|^Explore Related', label, re.I):
            options.setdefault(label, heading)
    preferred = ['FAQs', 'Sources and date', 'Sources']
    if path.endswith('-alternatives/'):
        preferred.insert(0, 'Switching costs')
    if path.endswith('-pricing/'):
        preferred[:0] = ['Quote breakdown', 'Fee example']
    # Reserve room for evidence and decision points, then fill in document order.
    labels = [label for label in PRIORITY.get(path, preferred) if label in options]
    for label in options:
        if len(labels) >= 4:
            break
        if label not in labels:
            labels.append(label)
    links = []
    ids = set(ID.findall(html))
    for label in sorted(labels, key=lambda label: options[label].start(), reverse=True):
        heading = options[label]
        existing = ID.search(heading[1])
        if existing:
            anchor = existing[1]
        else:
            anchor = 'guide-' + re.sub('[^a-z0-9]+', '-', label.lower()).strip('-')
            if anchor in ids:
                continue
            ids.add(anchor)
            position = heading.start() + len('<h2')
            html = html[:position] + ' id="' + anchor + '"' + html[position:]
        links.append(f'<a href="#{escape(anchor)}">{escape(label)}</a>')
    if len(links) < 2:
        return html
    first = html.index('<h2', start)
    hero = html.find('</section>', start, first)
    position = first if hero == -1 else hero + len('</section>')
    guides = re.search(r'<nav class="provider-guide-nav[^>]*>.*?</nav>', html[position:first], re.S)
    if guides:
        position += guides.end()
    nav = ('<nav class="compare-jump ae-compare-jumps" aria-label="On this page">'
           '<div class="container narrow compare-jump-inner">' + ''.join(reversed(links)) + '</div></nav>')
    return html[:position] + nav + html[position:]


def enhance(html, url):
    path = urlsplit(url).path
    if not is_guide(path):
        return html
    return jumps(tidy_reading(html, path), path)
