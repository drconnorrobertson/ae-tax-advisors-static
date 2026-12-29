'use strict';
const fs = require('node:fs');
const path = require('node:path');

// Some generated guides and landing pages use their own header and stylesheet.
const standaloneStyles = `<style>
.skip-link {position:fixed;top:8px;left:8px;z-index:10000;padding:12px 18px;background:#1b2a4a;color:white;transform:translateY(-160%)}
.skip-link:focus {transform:none;color:white;outline:3px solid #c4a462}
</style>`;

function addSkipLink(html) {
  if (!/<header\b/i.test(html) || !/<main\b/i.test(html)) return html;
  let target;
  const updated = html.replace(/<main\b[^>]*>/i, tag => {
    target = tag.match(/\sid=["']([^"']+)["']/i)?.[1];
    if (!target) {
      target = 'main-content';
      tag = tag.replace(/>$/, ' id="main-content">');
    }
    return /\stabindex=/i.test(tag) ? tag : tag.replace(/>$/, ' tabindex="-1">');
  });
  if (/class=["']skip-link["']/i.test(updated)) return updated;
  const link = `<a class="skip-link" href="#${target}">Skip to main content</a>`;
  const styled = updated.includes('/assets/style.css') ? updated : updated.replace(/<\/head>/i, standaloneStyles + '$&');
  return styled.replace(/<body\b[^>]*>/i, '$&\n' + link);
}

function enhancePages(root) {
  for (const name of fs.readdirSync(root, { recursive: true })) {
    if (!name.endsWith('.html')) continue;
    const file = path.join(root, name);
    const html = fs.readFileSync(file, 'utf8');
    const updated = addSkipLink(html).replace('<section class="sticky-cta">', '<section class="sticky-cta" aria-label="Schedule a consultation">');
    if (updated !== html) fs.writeFileSync(file, updated);
  }
}

module.exports = { addSkipLink, enhancePages };
