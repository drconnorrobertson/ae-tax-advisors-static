# Website publishing rules

- Never publish, recommend, compare, link to, or include Nth Degree, Nth Degree CPAs, nthdegreecpas.com, or Dan Nicholson in any page, directory, article, dataset, structured data, sitemap, discovery file, or other public output.
- Keep the exclusion checks in the production build. Existing removed URLs must remain retired/noindex or redirect to the generic retired page; never restore their content.
- The competitor directory contains 100 allowed providers, including Tax Hive. Each needs three distinct, self-canonical, indexable pages: pricing, alternatives, and comparison with AE. Do not use one page for both alternatives and comparison.
- Use each provider's own website for statements about its services and fees. Identify AE estimates and their benchmark sources separately from the provider's published prices.
- Before publishing, run the production build and `python3 scripts/check-provider-triplets.py public`.
- After running legacy comparison generators, run `python3 scripts/improve-provider-comparisons.py` to retain the official-source corrections and intent-specific search metadata. Do not restore unsupported capability checkboxes, turnaround rankings, or claims that a provider cannot supply Form 3115 without checking its current service offering.

## Editorial and release requirements (effective December 26, 2026)

These requirements apply to new and revised editorial work. Keep existing designs, forms, business functionality and concurrent changes intact.

- Prefer improving the strongest existing URL. Until January 25, 2027, spend about two thirds of editorial effort on existing-page maintenance and improvement. There are no output quotas or catch-up posts.
- Before proposing a new URL, inspect live coverage, recent commits, open PRs and other publishing workflows. Check Search Console query-to-page overlap only when an authorized browser session is available. Record the unanswered question and why an existing page cannot answer it. Never use GSC Wizard or substitute analytics.
- Read the complete rendered main content before release, excluding navigation, CTAs and related links as evidence of depth. Identify the reader's task. Hold incomplete work in draft with the precise gap recorded. A scan or word count is not a quality pass.
- Every editorial page needs verified individual author attribution, relevant verified credentials, a bio link and a review date. Do not infer authorship or technical review from employment, a credential, a generic team label or a pre-existing review date. Hold for missing attribution. Material tax interpretations require documented qualified human sign-off.
- Verify tax figures and deadlines against current primary authority, with applicable year and review date. Record the refresh owner and due date. Never fabricate reviews, credentials, pricing, outcomes, benchmarks, sample sizes or practitioner observations.
- Complete a specific decision: explain inputs, exceptions, tradeoffs, a decision-changing fact, worked assumptions and arithmetic, records, responsible parties, implementation steps and next action. Separate accelerated deductions, timing benefits and permanent savings. Do not promise wage offsets or automatic eligibility.
- Editorial articles need at least three distinct contextual links to relevant pages on this domain, including a deeper resource and an appropriate service, tool or next step. Link a new article from an existing relevant page. Crosslinks between brands require a specific useful next decision, never a reciprocal quota.
- Improve existing utilities before adding tools. Test typical, boundary, invalid and unsupported inputs against independent arithmetic; test errors, results and actions. Do not collect sensitive inputs or add tracking.
- Services, pricing and comparisons must establish fit, exclusions, scope, cost drivers, timing, deliverables, differences, supported proof and next step. Local pages need verified facts that materially change the decision. Avoid name-swapped pages, generic appended blocks and shallow recycled FAQs.
- Maintain one active service hub at a time. Count existing answers before mapping a comprehensive guide and roughly 15–20 distinct supporting questions. This is a planning range, never a publication quota. Record sources, reviewer status, missing evidence and outcome.
- Require approval before further removals or merges. For approved merges, use a direct permanent redirect, update internal links and sitemaps, verify production and record 28-day and 90-day reviews. Do not infer lead value from clicks.
- Keep a private durable per-URL audit ledger in task history: date, fingerprint, reader task, evidence, gap, next action and status. Resume its cursor; distinguish inventory, individual review, verified tool behavior, editorial holds and full quality passes. Record unavailable metrics explicitly.
- Validate the production build, changed tools and links, canonical destinations, sitemap/discovery and live content. Protect newer work by verifying the branch head and blob SHA before a commit.
- Do not change DNS, secrets, billing, protection or paid services. Do not send external communications as part of this program.

### AE editorial audience

Choose one primary reader per article and cover high-income business owners, high-income W-2 earners and real estate owners across the calendar. The $500,000–$5 million annual net-profit example is for business owners and is not a service cutoff; distinguish sales from profit. Cover eligibility, evidence and limits for W-2 readers without promising wage offsets. Preserve sample advisory deliverables, return corrections and tax calendar coverage. These priorities guide blog planning and refreshes, not changes to general homepage or service copy.

### Approved consolidation follow-through

The December 26 Form 2553 and year-end consolidations require follow-up on January 23 and March 26, 2027. Preserve the existing approved redirect mappings. Additional merges or removals still require approval.
