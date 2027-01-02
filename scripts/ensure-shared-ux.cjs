'use strict';
// Only standard AE headers need this enhancement. Preserve source and inline handlers.
function attribute(tag, name) {
  const match = tag.match(new RegExp('\\b' + name + '\\s*=\\s*(["\\\'])(.*?)\\1', 'i'));
  return match ? match[2] : '';
}
function ensureSharedUx(html) {
  const markup = html.replace(/<!--[\s\S]*?-->/g, '');
  const header = markup.match(/<header\b[^>]*>[\s\S]*?<\/header>/i);
  if (!header || !/<\/head\s*>/i.test(markup)) return html;
  const buttons = header[0].match(/<button\b[^>]*>/gi) || [];
  const navs = header[0].match(/<nav\b[^>]*>/gi) || [];
  if (!navs.some(tag => attribute(tag, 'id') === 'primary-nav' && attribute(tag, 'class').split(/\s+/).includes('nav-links'))) return html;
  const canonical = (markup.match(/<link\b[^>]*>/gi) || [])
    .find(tag => attribute(tag, 'rel') === 'canonical');
  const current = attribute(canonical || '', 'href').match(/^https:\/\/www\.aetaxadvisors\.com(\/[^?#]*)$/i)?.[1];
  const updated = html.replace(/<nav\b[^>]*>[\s\S]*?<\/nav>/gi, (nav) => {
    if (attribute(nav.match(/^<nav\b[^>]*>/i)[0], 'id') !== 'primary-nav') return nav;
    // The dropdown has its own button. The text link should open the section.
    // Parent sections can stay highlighted, but "page" is reserved for the actual URL.
    if (current) {
      nav = nav.replace(/<a\b[^>]*\saria-current="page"[^>]*>/gi, tag => {
        const path = attribute(tag, 'href');
        return path.startsWith('/') && path !== current ? tag.replace(/\saria-current="page"/i, '') : tag;
      });
    }
    return nav.replace(/<a\b[^>]*>\s*(Cost Segregation|Resources)\s*<span\b/gi, (link, label) => {
      const tag = link.match(/^<a\b[^>]*>/i)[0];
      if (!attribute(tag, 'class').split(/\s+/).includes('nav-link')) return link;
      const resources = label.toLowerCase() === 'resources';
      const previous = resources ? '#' : '/cost-segregation-airbnb/';
      if (attribute(tag, 'href') !== previous) return link;
      const url = resources ? '/resources/' : '/cost-segregation-study/';
      return link.replace(/(\bhref\s*=\s*)(["'])(.*?)\2/i,
        (_, prefix, quote) => prefix + quote + url + quote);
    });
  });
  if (!buttons.some(tag => attribute(tag, 'class').split(/\s+/).includes('mobile-toggle') && attribute(tag, 'aria-controls') === 'primary-nav')) return updated;
  const scripts = markup.match(/<script\b[^>]*>/gi) || [];
  if (scripts.some(tag => /^\/assets\/site-ux\.js(?:[?#]|$)/.test(attribute(tag, 'src')))) return updated;
  return updated.replace(/<\/head\s*>/i, '<script defer src="/assets/site-ux.js" data-ae-navigation-only="true"></script>\n$&');
}
module.exports = {ensureSharedUx};
