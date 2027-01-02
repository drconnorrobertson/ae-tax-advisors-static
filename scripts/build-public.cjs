'use strict';
// Stage committed public content and the reviewed, data-driven profile references.
require('node:child_process').execFileSync('python3', [require('node:path').join(__dirname, 'build-profile-references.py')], {stdio:'inherit'});
require('node:child_process').execFileSync(process.execPath, [require('node:path').join(__dirname, 'search-intent.mjs'), '--write'], {stdio:'inherit'});
const fs = require('node:fs');
const {ensureSharedUx} = require('./ensure-shared-ux.cjs');
const {polish} = require('./ensure-sitewide-polish.cjs');
const {normalizeSharedDiscoveryCta} = require('./normalize-shared-discovery-cta.cjs');
let discoveryCtaPages = 0, discoveryCtaParagraphs = 0;
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'public');
const forbidden = new Set(['public', 'scripts', 'research', 'node_modules', 'blog-staging']);
// Public ownership-verification file downloaded from the existing FreeListingUSA claim.
const rootNames = new Set(['robots.txt', 'llms.txt', 'llms-full.txt', 'llms.md', 'feed.xml', 'FreeListingUSA2132950783a30f5899b7c3c4b25520cf.txt']);
const reviewHolds = new Set(Object.keys(JSON.parse(fs.readFileSync(path.join(root, 'discovery_review_holds.json'), 'utf8'))));
const jsonNames = new Set(['assets/blog-search-index.json', 'assets/ad-booking-config.json', 'compare/tax-advisory-firm-comparison.json', 'compare/competitor-pricing/prices.json']);
const toolScripts = new Set(['tools/property-review-prep/intake.js']);
// Approved public worksheets only, not arbitrary source/research CSVs.
const publicCsv = new Set(JSON.parse(fs.readFileSync(path.join(root, 'public-downloads.json'), 'utf8')));
for (const relative of publicCsv) {
  if (!/^(assets|downloads)\/[a-z0-9-]+\.csv$/.test(relative)) {
    throw new Error('Invalid public CSV download path: ' + relative);
  }
}
// Already-published report and exports derived from public case studies.
// Other research and source datasets remain outside the public build.
const publicResearch = new Set(['research/index.html', 'research/tax-planning-case-study-outcomes/index.html', 'research/tax-planning-case-study-outcomes.json', 'research/tax-planning-case-study-outcomes.csv']);
const assetTypes = new Set(['.css', '.js', '.png', '.jpg', '.jpeg', '.svg', '.gif', '.webp', '.avif', '.ico', '.woff', '.woff2', '.ttf', '.otf', '.mp4', '.vtt', '.webm', '.pdf']);
function allowed(relative) {
  const parts = relative.split('/');
  if (relative === '.well-known/llms.txt') return true;
  if (publicResearch.has(relative)) return true;
  if (parts.some(p => p.startsWith('.') || p.startsWith('_') || p.startsWith('test-') || forbidden.has(p))) return false;
  const ext = path.extname(relative).toLowerCase();
  if (ext === '.html') return true;
  if (jsonNames.has(relative) || toolScripts.has(relative) || publicCsv.has(relative)) return true;
  if (['assets', 'css', 'images'].includes(parts[0]) && assetTypes.has(ext)) return true;
  if (parts.length === 1 && (rootNames.has(relative) || /^sitemap.*\.xml$/.test(relative))) return true;
  // Existing public IndexNow verification files; do not admit arbitrary txt.
  return parts.length === 1 && /^[a-f0-9]{30,64}\.txt$/.test(relative) && fs.existsSync(path.join(root, relative)) &&
    fs.readFileSync(path.join(root, relative), 'utf8').trim() === relative.slice(0, -4);
}
function walk(dir) {
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const source = path.join(dir, entry.name);
    const relative = path.relative(root, source).split(path.sep).join('/');
    if (entry.isSymbolicLink()) continue;
    if (entry.isDirectory()) {
      if (relative === '.well-known') { walk(source); continue; }
      if (relative === 'research' || relative === 'research/tax-planning-case-study-outcomes') { walk(source); continue; }
      if (entry.name.startsWith('.') || entry.name.startsWith('_') || entry.name.startsWith('test-') || forbidden.has(entry.name)) continue;
      walk(source);
    } else if (entry.isFile() && allowed(relative)) {
      const target = path.join(out, relative);
      fs.mkdirSync(path.dirname(target), {recursive: true});
      if (path.extname(relative).toLowerCase() === '.html') {
        stageHtml(source, target);
      } else if (/^sitemap.*\.xml$/.test(relative)) {
        // Content generators must not silently promote pages awaiting review.
        const xml = fs.readFileSync(source, 'utf8').replace(/<url>[^]*?<\/url>/g, entry => {
          const loc = entry.match(/<loc>([^<]+)<\/loc>/);
          if (!loc) return entry;
          return reviewHolds.has(new URL(loc[1]).pathname) ? '' : entry;
        });
        fs.writeFileSync(target, xml);
      } else {
        fs.copyFileSync(source, target);
      }
    }
  }
}
function stageHtml(source, target) {
  const html = fs.readFileSync(source, 'utf8').replace(/https:\/\/www\.facebook\.com\/aetaxadvisors\/?(?=[\"'\s<])/g, 'https://www.facebook.com/profile.php?id=61587391173090').replace(/<footer\b[^>]*>[\s\S]*?<\/footer>/gi, footer => {
    if (!footer.includes('>Upload My Documents</a>')) {
      const upload = '<a href="https://aetaxadvisors.taxdome.com/">Upload My Documents</a>';
      if (footer.includes('<a href="https://aetaxadvisors.taxdome.com/">Client Portal</a>')) footer = footer.replace('<a href="https://aetaxadvisors.taxdome.com/">Client Portal</a>', '<a href="https://aetaxadvisors.taxdome.com/">Client Portal</a>\n' + upload);
      else footer = footer.replace('</footer>', '<p class="footer-legal-links">' + upload + '</p></footer>');
    }
    footer = footer.replace(/<span class="trust-badge">[^<]*SOC 2 Compliant<\/span>/g, '');
    if (!footer.includes('href="/data-security-policy/"')) footer = footer.replace(/(<a href="\/terms-of-service\/">Terms of Service<\/a>)/, '$1 &middot; <a href="/data-security-policy/">Data Security Policy</a>');
    if (footer.includes('href="/ai-disclosure/"')) return footer;
    const disclosure = '<a href="/ai-disclosure/">AI Disclosure</a>';
    if (footer.includes('<a href="/disclaimer/">')) return footer.replace('<a href="/disclaimer/">', disclosure + ' &middot; <a href="/disclaimer/">');
    return footer.replace('</footer>', '<p class="footer-legal-links">' + disclosure + '</p></footer>');
  });
  const fitCta = normalizeSharedDiscoveryCta(html);
  if (fitCta.count) { discoveryCtaPages++; discoveryCtaParagraphs += fitCta.count; }
  fs.writeFileSync(target, polish(ensureSharedUx(fitCta.html)));
}
function build() {
  fs.rmSync(out, {recursive: true, force: true});
  fs.mkdirSync(out);
  discoveryCtaPages = 0; discoveryCtaParagraphs = 0;
  walk(root);
  require('node:child_process').execFileSync('python3', [path.join(__dirname, 'build-business-tax-questions.py'), out], {stdio: 'inherit'});
  const questionPages = path.join(out, 'business-tax-questions');
  for (const entry of fs.readdirSync(questionPages, {recursive: true})) {
    if (path.basename(entry) !== 'index.html') continue;
    const page = path.join(questionPages, entry);
    stageHtml(page, page);
  }
  console.log(`Shared discovery fit copy: normalized ${discoveryCtaParagraphs} paragraphs across ${discoveryCtaPages} staged pages.`);
  console.log('Staged public HTML, assets, discovery files and verification keys in public/.');
}
if (require.main === module) build();
module.exports = {allowed, build, root, out};

require('../cost-seg-routing.cjs')(out, false);
