'use strict';
// Preserve the validated release stages within Vercel's command-length limit.
const {execSync} = require('node:child_process');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
for (const command of [
  "node scripts/test-pricing-directory.cjs assets/competitor-pricing.js compare/competitor-pricing/index.html",
  "node scripts/test-document-tracker-focus.cjs assets/owner-workbooks.js",
  "node scripts/build-public.cjs",
  "python3 scripts/build-property-records.py public",
  "python3 scripts/build-return-correction-questions.py public",
  "node scripts/brand-check.mjs public",
  "node scripts/consolidate-content.cjs",
  "node scripts/check-nth-degree.cjs",
  "python3 scripts/improve-editorial-discovery.py public",
  "python3 scripts/enforce-provider-exclusion.py public",
  "node scripts/check-nth-degree.cjs",
  "python3 scripts/check-provider-triplets.py public",
  "python3 scripts/check-provider-content.py public",
  "node scripts/install-speed-insights.cjs public",
  "node scripts/apply-reviewed-lastmod.cjs public",
  "python3 scripts/sync-reviewed-page-metadata.py public",
  "python3 scripts/sync-supported-article-dates.py public",
  "node scripts/reconcile-sitemap-indexes.cjs public",
  "node scripts/check-indexing-inventory.cjs public",
  "node scripts/apply-memo-v1.cjs public",
  "python3 scripts/check-comparison-editorial.py public",
  "node scripts/check-jsonld.cjs public",
  "node scripts/check-video-metadata.cjs public",
  "python3 scripts/check-faq-parity.py public",
  "python3 scripts/check-reviewed-tax-claims.py public",
  "node scripts/check-production-seo.cjs public",
  "python3 scripts/check-profile-references.py public",
  "python3 scripts/check-blog-archive.py public",
  "python3 scripts/check-blog-publication-policy.py public",
  "node scripts/check-shared-discovery-cta.cjs public",
  "node scripts/check-sitewide-polish.cjs public",
  "python3 scripts/test-macrs-reference.py public",
  "python3 scripts/check-table-cells.py public",
  "python3 scripts/repair-source-links.py public",
  "node scripts/test-amendment-followup.cjs public",
  "node -e \"require('./scripts/publish-working-copy.cjs')('public')\"",
  "node scripts/check-sitewide-links.cjs public"
]) execSync(command, {cwd:root,stdio:'inherit'});
