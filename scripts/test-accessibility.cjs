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
