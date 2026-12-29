'use strict';
const assert = require('node:assert/strict');
const { addSkipLink } = require('./accessibility.cjs');

const fixture = '<html><head></head><body><header>Site</header><main>Article</main></body></html>';
const enhanced = addSkipLink(fixture);
assert.match(enhanced, /<body>\s*<a class="skip-link" href="#main-content">/);
assert.match(enhanced, /<main id="main-content" tabindex="-1">/);
assert.match(enhanced, /\.skip-link:focus/);
assert.equal(addSkipLink(enhanced), enhanced);

const shared = fixture.replace('</head>', '<link rel="stylesheet" href="/assets/style.css"></head>')
  .replace('<main>', '<main id="guide" tabindex="-1">');
assert.match(addSkipLink(shared), /href="#guide"/);
assert.doesNotMatch(addSkipLink(shared), /<style>|main-content/);
const existing = addSkipLink(shared).replace(' tabindex="-1"', '');
assert.equal(addSkipLink(existing), addSkipLink(shared));
assert.equal(addSkipLink(fixture.replace('<header>Site</header>', '')), fixture.replace('<header>Site</header>', ''));
console.log('Skip link and focus target fixtures passed');

const { addWidgetHelp, repairArticle } = require('./accessibility.cjs');
const url = 'https://api.leadconnectorhq.com/widget/booking/Example123';
const frame = `<iframe src="${url}" title="Book a time"></iframe>`;
const calendar = fixture.replace('Article', `<div class="cal-frame">${frame}</div>`);
const help = addWidgetHelp(calendar);
assert.ok(help.indexOf('href="tel:') < help.indexOf('<div class="cal-frame">'));
assert.match(help, /href="mailto:/);
assert.ok(help.includes(frame));
assert.ok(help.includes(`href="${url}"`));
assert.equal(addWidgetHelp(help), help);
const fallback = calendar.replace('</main>', `<a href="${url}">Calendar</a></main>`);
assert.equal(addWidgetHelp(fallback).split(`href="${url}"`).length, 2);
assert.equal(addWidgetHelp(fixture), fixture);

const article = '<main><article class="blog-post">Guide</article></main><footer>Contact</footer></body>';
const broken = article + '</html    <article class="blog-post">Old export</article></body></html>';
assert.equal(repairArticle(broken).trim(), article + '</html>');
assert.equal(repairArticle(fixture), fixture);
assert.throws(() => repairArticle(broken.replace('</article>', '')), /incomplete article/);
console.log('Widget alternatives and article boundaries passed');
