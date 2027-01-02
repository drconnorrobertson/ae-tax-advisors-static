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

// Older article exports append a second article inside the closing HTML tag.
// Only discard that malformed suffix after a complete article, footer and body.
function repairArticle(html) {
  const boundary = html.indexOf('</html    <article class="blog-post">');
  if (boundary < 0) return html;
  const page = html.slice(0, boundary);
  if (!/<article class="blog-post">[\s\S]*?<\/article>[\s\S]*?<footer\b[\s\S]*?<\/body>\s*$/.test(page)) {
    throw new Error('Review incomplete article before repairing its document boundary');
  }
  // Keep the FAQ in the main landmark on templates that close it early.
  return page.replace(/<\/main>\s*(?=<section class="content-section fade-in-section" id="faq">)/, '') + '</html>\n';
}

const supportStyles = `<style>
.ae-assistance {box-sizing:border-box;max-width:48rem;margin:16px auto;padding:14px 18px;border-left:4px solid #886522;background:#fbf8ef;color:#182944;font:normal 16px/1.6 system-ui,sans-serif;text-align:left;overflow-wrap:anywhere}
.ae-assistance a {display:inline-block;padding-block:4px;color:#153c63!important;text-decoration:underline!important;text-underline-offset:3px}
.ae-assistance a:focus-visible {outline:3px solid #153c63;outline-offset:2px}
</style>`;

// Keep help outside the cross-origin frame and ahead of its keyboard controls.
function addWidgetHelp(html) {
  if (!html.includes('leadconnectorhq.com/widget/') || html.includes('class="ae-assistance"')) return html;
  const frame = html.match(/<iframe\b[^>]*\bsrc="(https:\/\/api\.leadconnectorhq\.com\/widget\/(booking|form|survey)\/[a-zA-Z0-9_-]+)"[^>]*>/i);
  if (!frame) return html;
  const [, url, kind] = frame;
  // Omit the contact panel on both steps of the R&D credit funnel.
  if (url === 'https://api.leadconnectorhq.com/widget/form/E7QhoyczAMGZbPQ0pJ4l' ||
      url === 'https://api.leadconnectorhq.com/widget/booking/dRw9VIIjcHkTiHmsK5Zm') return html;
  const calendar = kind === 'booking';
  const heading = calendar ? 'Schedule by phone or email' : 'Get help with this form';
  const direct = html.replace(/<noscript>[\s\S]*?<\/noscript>/gi, '').includes(`href="${url}"`) ? '' :
    ` <a href="${url}">Open the ${calendar ? 'calendar' : 'form'} on its own page</a>.`;
  const help = `<div class="ae-assistance">
    <strong>${heading}</strong><br>
    Call <a href="tel:+16316145762">(631) 614-5762</a> or <a href="mailto:team@aetaxadvisors.com">email AE Tax Advisors</a>.${direct}
    <br>Keep tax documents and account numbers out of email.
  </div>`;
  // Calendar wrappers have fixed heights or clip overflow.
  const before = html.slice(0, frame.index);
  const wrapper = before.match(/<div\b[^>]*>\s*$/i);
  const position = wrapper ? wrapper.index : frame.index;
  return (before.slice(0, position) + help + '\n' + html.slice(position))
    .replace('</head>', supportStyles + '</head>');
}

// Keep the text alternative and native captions synchronized without client JS.
function addTranscript(html, root) {
  return html.replace(/<!-- ae-transcript:([a-z0-9-]+) -->/g, (_, name) => {
    const src = '/assets/captions/' + name + '.vtt';
    if (!html.includes(`<track kind="captions" label="English" srclang="en" src="${src}">`)) {
      throw new Error('Missing caption track for ' + name);
    }
    const vtt = fs.readFileSync(path.join(root, src), 'utf8');
    const paragraphs = [];
    for (const cue of vtt.trim().split(/\r?\n\r?\n/).slice(1)) {
      const [timing, ...lines] = cue.split(/\r?\n/);
      const [start, end] = timing.split(' --> ');
      const text = lines.join(' ');
      if (!end || !text || /[<>]/.test(text)) throw new Error('Invalid plain text cue in ' + src);
      const previous = paragraphs.at(-1);
      if (!previous || (previous.text.length >= 270 && /[.?!]$/.test(previous.text))) {
        paragraphs.push({ time: start.slice(0, 8), text });
      } else {
        previous.text += ' ' + text;
      }
    }
    if (!paragraphs.length) throw new Error('Empty captions for ' + src);
    return paragraphs.map(({time, text}) =>
      `<p><time datetime="${time}">${time.slice(3)}</time> ${text}</p>`
    ).join('\n');
  });
}

const transcriptStyle = `<style>
.ae-transcript {display:block;margin:1rem auto;max-width:48rem;padding:12px 16px;color:#182944;background:white;text-align:left;border:1px solid #687993;font:16px/1.6 system-ui,sans-serif;overflow-wrap:anywhere}
.ae-transcript summary {cursor:pointer;min-height:32px;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.ae-transcript summary:focus-visible {outline:3px solid #153c63;outline-offset:3px}
.ae-transcript p {color:#182944!important;font:inherit;margin:1em 0}
.ae-transcript time {font-weight:700;margin-right:6px}
</style>`;

function enhancePages(root) {
  for (const name of fs.readdirSync(root, { recursive: true })) {
    if (!name.endsWith('.html')) continue;
    const file = path.join(root, name);
    const html = fs.readFileSync(file, 'utf8');
    const media = html.includes('<!-- ae-transcript:') ?
      addTranscript(html, root).replace('</head>', transcriptStyle + '</head>') : html;
    // A subset of the case study exports closes the body twice.
    const article = repairArticle(media).replace(/<\/body>\s*<\/body>\s*<\/html>\s*$/i, '</body>\n</html>\n');
    const updated = addWidgetHelp(addSkipLink(article)).replace(
      '<section class="sticky-cta">', '<section class="sticky-cta" aria-label="Schedule a consultation">');
    if (updated !== html) fs.writeFileSync(file, updated);
  }
}

module.exports = { addSkipLink, addWidgetHelp, repairArticle, enhancePages };
