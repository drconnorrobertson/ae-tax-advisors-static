"""Regression test for linking new content and preserving exclusion rules."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('auto-internal-links.py')
DOMAIN = 'www.example.com'
BASE = 'https://' + DOMAIN

class InternalLinkTest(unittest.TestCase):
    def test_new_page_and_stable_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'robots.txt').write_text('Sitemap: ' + BASE + '/sitemap.xml\n')
            urls = []

            def page(path, title, noindex=False):
                url = BASE + path
                urls.append(url)
                file = root / path.strip('/') / 'index.html'
                file.parent.mkdir(parents=True, exist_ok=True)
                robots = '<meta name="robots" content="noindex">' if noindex else ''
                file.write_text(f'<html><head><title>{title}</title><link rel="canonical" href="{url}">'
                                f'{robots}</head><body><main><h1>{title}</h1><p>Original body</p></main></body></html>')
                return file

            def sitemap():
                (root / 'sitemap.xml').write_text('<urlset>' + ''.join(
                    '<url><loc>' + url + '</loc></url>' for url in urls) + '</urlset>')

            def link(*flags):
                subprocess.run([sys.executable, str(SCRIPT), str(root), DOMAIN, *flags], check=True)

            home = page('/', 'Rental finance')
            old = page('/rental-finance/', 'Rental finance planning')
            excluded = page('/private/', 'Rental finance files', noindex=True)
            flat = page('/rental-finance-cost/', 'Rental finance cost')
            flat = flat.rename(root / 'rental-finance-cost.html')
            sitemap()
            link()
            self.assertIn('auto-related:start', flat.read_text())
            self.assertIn('href="/rental-finance-cost/"', home.read_text() + old.read_text())
            self.assertNotIn('href="/rental-finance-cost.html"', home.read_text() + old.read_text())
            new = page('/rental-finance-loan/', 'Rental finance loan')
            sitemap()
            link()
            link('--check')
            self.assertIn('/rental-finance-loan/', home.read_text() + old.read_text())
            self.assertIn('Original body', new.read_text())
            self.assertNotIn('auto-related:start', excluded.read_text())
            self.assertNotIn('href="/private/"', home.read_text() + old.read_text() + new.read_text())

            # Similar titles should not crowd the decision tool out of the related block.
            question = page('/business-tax-questions/should-food-truck-owners-elect-s-corp-status/', 'Compare owner decisions')
            for n in range(7):
                page(f'/compare-owner-decisions-{n}/', f'Compare owner decisions {n}')
            tool = page('/s-corp-tax-savings-calculator/', 'Illustrative worksheet')
            sitemap()
            link()
            link('--check')
            self.assertEqual(question.read_text().count('href="/s-corp-tax-savings-calculator/"'), 1)
            tool.write_text(tool.read_text().replace('<head>', '<head><meta name="robots" content="noindex">'))
            link()
            self.assertNotIn('href="/s-corp-tax-savings-calculator/"', question.read_text())

            # Keep article recommendations separate from orphaned calendars.
            directory = page('/sitemap/', 'Site map')
            booking = page('/book-advisor/', 'Book a rental finance call')
            old.write_text(old.read_text().replace('</main>', '<ul class="related-articles">'
                           '<li><a href="/rental-finance-loan/">Hand-picked guide</a></li></ul></main>'))
            home.write_text(home.read_text().replace('</main>', '<a href="/sitemap/">Site map</a></main>'))
            sitemap()
            link()
            link('--check')
            self.assertIn('href="/book-advisor/"', directory.read_text())
            self.assertNotIn('href="/book-advisor/"', old.read_text() + home.read_text())
            self.assertNotIn('Related resources', old.read_text())
            self.assertIn('auto-related:start', old.read_text())
            self.assertEqual(old.read_text().count('href="/rental-finance-loan/"'), 1)
            self.assertNotIn('auto-related:start', booking.read_text())

if __name__ == '__main__':
    unittest.main()
