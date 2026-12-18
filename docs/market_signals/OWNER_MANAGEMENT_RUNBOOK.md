# AI & Data Market Signals — Owner Operations Runbook


## Market Signals Advisory 2.0 — November 2026 research release

- The original Edition 01 and the June–October retrospective archives remain immutable.
- Version 2 uses a new edition slug and a separate `portfolio_market_signal_editorial_v2` record, keyed by `edition_slug` and `analysis_version`. It does not change previously published figures.
- Five executive decision perspectives each contain a thesis, cited evidence, interpretation, competing explanation, business implication, recommended decision, and observable review condition.
- The complete Executive Market Review and the decision-specific PDFs are generated from the same verified, published JSON manuscript and approved edition evidence. No separate hardcoded conclusions may bypass editorial approval.
- The new evidence families are SCB Recruitment Needs and Vacancies (LOR), Konjunkturinstitutet Business Tendency Survey, and European Commission Sweden Digital Decade. All remain subject to evidence verification; survey figures use their own reporting populations and Digital Decade budgets are not AI-specific company expenditure.
- A new PDF or website claims only the research scope actually present in its edition. Any newly observed data must be staged and reviewed before being published into a successor release.
- The V2 editorial row is visible to an active verified Advisory member only when `is_published=true` and the service is enabled; admins retain existing test privileges. Public visitors and unauthenticated users have no editorial SQL access.
- CI must pass the focused `test_market_intelligence_v2.py`, existing Market Signals suite, report rendering and Source/Edition release checks. Wider portfolio test failures unrelated to this feature must be evaluated before production deployment.
- The source refresh is a reachability/replay and audit, not an automatic verification of new statistical values. New publisher families can appear in the owner source list before their figures are included in a published edition.

## Entry point
Open the private owner workspace: Advisory Operations → Service management → Market Signals management.
Seven workspaces: Executive overview, Source assurance, Evidence catalogue, Executive interpretations, Editorial editions, Audience & downloads, Editorial audit.

## Source governance
- The source register initially contains only the three curated AI/Data source families: SCB enterprise AI adoption, JobTech v1 AI/Data leadership demand, and Brainville consulting context. The wider internal 28-source job-market registry is not public data.
- The Upstream check, upstream success and observed period describe data ingestion, not editorial sign-off.
- Every source starts `needs_review`. Open the original publisher and verify measured values, denominator, geography, licensing, methodology, revision history, publication date and source URL.
- Record an explicit verification reason (minimum 12 characters), check the confirmation and mark `approved` only after actual review. Use `blocked` when the source is unreliable or publication rights are unclear.
- An upstream refresh does not automatically change editorial review state or a member-facing figure.

## Evidence and corrections
- Evidence points have unique immutable codes, a series key, full dates, a complete/incomplete period flag, population, source URL, evidence grade, method and limitations.
- Create unpublished points as drafts; amend draft fields freely with recorded reason. Published observations cannot be overwritten. For revised figures, create a new unique code; publish it only after a source check.
- Withdrawal is logged and will be refused when an approved interpretation or released edition still depends on the observation. Withdraw dependencies in the proper order.
- A partially observed month must not be plotted as a complete month. The original JobTech title basket v1 must retain its classifier, exclusions and deduplication definition.

## Executive interpretations
- Every analysis has a thesis, interpretation, decision question, practical first step, counterevidence, limitations, evidence-code manifest and support level.
- `independent_sources` requires two different publisher families; it does not prove that two independent publishers measured the same fact.
- Approve from draft only after inspecting every citation and confirming that all cited evidence is published and its sources approved.
- No editing of published analyses. Create a new slug/version and withdraw an old edition or interpretation through the audited workflow.

## Edition release
1. In Source assurance, approve each included source after manual publisher verification.
2. In Evidence catalogue, publish reviewed draft observations. Confirm verified date and original publication.
3. In Executive interpretations, publish reviewed and source-linked analyses.
4. In Editorial editions, create a draft with selected published observations and analyses. An edition is a versioned manifest, not a silent overwrite.
5. Run the preflight gate. It rejects stale verification, blocked/unreviewed publishers, missing/duplicate references, unsupported analysis, unpublished content or fewer than two independent source families.
6. Verify source links, download byte integrity, report page layout, mobile view and member access before ticking the publication checklist.
7. Publish the edition with a specific editorial rationale. The member dashboard and downloads then read the published edition manifest. A successor release requires withdrawal of the previous edition; the audit survives.

## Public visibility
The owner-managed `market-signals` service toggle controls public discovery independently of editions. Do not confuse an enabled service with an editorially approved release. With no published edition, the member experience is labelled a pre-release exploratory preview.
Do not change the public toggle merely to update datasets. Treat an error or absent evidence as a blocking condition and preserve known-good history.

## Audience and privacy
- The member app records whitelisted opens, lens selections, analysis selections, CSV exports and two types of PDF downloads through an authenticated backend function.
- Only owner users can read event logs; activity contains no executive questionnaire text, private career forecast, individual applications or document content.
- Reporting shows distinct active users and volume in the last 30 days. Before instrumentation launched, events were not collected; empty event tables do not imply zero historical readership.

## Audit and recovery
- All owner source, evidence, analysis and edition mutations require an explanation, are enforced by password-backed verified ownership, and are checked by a fresh database read after saving.
- Audit entries include previous and new structured records, actor and timestamp. No edit/delete interface exists for the audit.
- For a source discrepancy, mark the source blocked, investigate the publisher, prepare a corrected evidence code and revised interpretation; do not revise published values in place.
- If the full Market Signals CI fails or public mobile/auth tests do not pass, do not claim production readiness. The global Streamlit CI has some separate legacy test failures and should be interpreted by failed-test names rather than pass/fail alone.

## Security controls
Source controls, edition records, audit and member usage are owner-only RLS tables. Normal authenticated users cannot read these management records or directly insert/update/delete them. Owner actions use scoped, auditable RPCs and confirm the authenticated owner's email plus an active password-backed admin session.
## Independent research editorial standard and COS handoff (12 December 2026)

The binding standalone editorial review is [INDEPENDENT_RESEARCH_EDITORIAL_STANDARD.md](INDEPENDENT_RESEARCH_EDITORIAL_STANDARD.md). For new customer editions, it adds six hard gates: source-to-claim provenance; bias/counterevidence review; original management usefulness; readable publication format; privacy separation from COS career operations; and owner release/readback. It supplements, never replaces, the existing owner evidence approval, immutable editions, RLS or PDF QA. A failed gate holds the release.

Market Signal Intelligence v1.1 owns public-data interpretation in two independent modes. PUBLIC_ADVISORY offers research to the Market Signals owner; COS_PRIVATE is a personal career-market interpretation only. COS uses Content Strategy Stack and Humanizer 2.1 to review audience, argument, readability, differentiation and original design, and then factual QA must run again; **COS does not select source conclusions, insert private job-search data, control customer evidence or own member publication**. Sweden Market Refresh remains the upstream collection owner.

December 2026 editorial working draft: [DECEMBER_2026_EXECUTIVE_DRAFT.md](DECEMBER_2026_EXECUTIVE_DRAFT.md). It is **not published** and must not be loaded as a current member edition. The previous 18 December target is superseded by the owner's 13 December decision to await the **22 December 2026 KI Business Tendency Survey (08:00 CET)** as the last scheduled statistical input. The revised conditional publication target is **23 December 2026, 09:00 CET** for **both** Executive and Jobseeker editions, only after official release retrieval, December/November KI vintage comparison, the 16–18 December AF/SCB/KI evidence, JobTech reconciliation (or explicit omission), source approval, independent editorial review, two complete PDF builds, both edition landing pages and member/anonymous QA. If any gate fails, defer the launch; do not treat 23 December as a forced publication deadline. The 22 December barometer is now **mandatory** for the December evidence freeze, not subsequent context. Release hold takes precedence over calendar.

## The two-edition customer release rule (confirmed 13 December 2026)

The November 2026 release was deliberately a two-perspective research product: **Executive Edition 2.1** for employers and business leaders, and **Jobseeker Edition 1.2** for people seeking work in Sweden. Each has a separate reader page, content set, complete downloadable PDF and publisher-backed register, offered under the same free verified Advisory account. The customer landing explicitly says: "Two editions. One evidence base."

**For December, produce exactly two companion reader editions from one frozen approved source manifest**: the executive December manuscript at DECEMBER_2026_EXECUTIVE_DRAFT.md and the distinct candidate manuscript at DECEMBER_2026_JOBSEEKER_DRAFT.md. Treat DECEMBER_2026_DRAFT_MANIFEST.json as an internal editorial/preflight manifest only: no automatic public SQL write or publishing authority is implied. Its two perspective entries have separate content and PDF gates, identical source identifiers and dates, and a common issue identity.

The jobseeker PDF must be generated from the same **newly approved December edition evidence**, not from the hard-coded numeric and edition contract that still protects the published November PDF in src/market_jobseeker_edition.py. Preserve November's Jobseeker 1.2 unchanged until a proper successor implementation passes full source, numerical, page rendering, member and landing-route tests. Never modify November's release constants to make December appear published.

**Required launch checks:** two strong landing choices, two distinct member views, two full accessible PDFs, five business analyses plus scenarios and management agenda, five candidate analyses plus a four-week plan and the concise Swedish notice; shared evidence register and source IDs, edition/cutoff dates, private COS data exclusion, free registration, responsive layout and unchanged November archive. A one-edition release is a hard HOLD, even when the executive document is otherwise finished. This is separate from the COS privacy handoff.

## Publication history, dated landings and reader PDFs (13 December 2026)

The Market Signals public service is now a permanent research homepage, not a single November report. Its release index and the separate landing pages for both reader perspectives are governed by [PUBLICATION_LIBRARY_AND_EDITION_PAGES.md](PUBLICATION_LIBRARY_AND_EDITION_PAGES.md). The original Executive 2.0.2 is dated 17 November; its companion Jobseeker 1.1 was issued 18 November using that same approved research snapshot. Keep the two reader-facing dates distinct while retaining the shared 17 November evidence archive route.

Only **approved published** Supabase editions may be added to `data/market_signals_publication_history.json`. Every new dual-audience issue requires two independent editorial analyses, two complete PDFs, evidence-parity and member tests, versioned preview images from the real PDFs, dated landing URLs, and publication readback. The 16 November founding edition is an explicit legacy executive-only exception. Keep superseded 2.0 and 2.0.1 in the member archive but do not market them as current releases. The original November public overview and video remain at the dated `perspective=overview` route.

The planned December 2026 Executive and Jobseeker manuscripts remain **unpublished** until both are validated and released together. Source-registry checks or a scheduled run are not authorisation to change this catalogue or give a draft a public landing page. Preserve November downloads, visitor permissions and private COS data boundaries.


## 18 December source refresh checkpoint (upstream verified; customer release held)

See [DECEMBER_2026_SOURCE_REFRESH_20261218.md](DECEMBER_2026_SOURCE_REFRESH_20261218.md) for verified official AF 16 December and KI 17 December forecasts, exact database source families and upstream record-level evidence (15 new source observations), limitations and unresolved SCB AKU/AF Yrkesbarometer extractions.

Both reader manuscripts have a dated candidate-source note; the **12 December editorial assessment has not yet been replaced by a final 22 December evidence synthesis**. New upstream forecasts are **not** approved customer evidence: the source-to-claim register, counterevidence, all December KI Business Tendency Survey figures due 22 December and both complete premium PDFs remain hard publication gates. Preserve November history, user permissions and the conditional 23 December target. Treat the observed 16–17 December releases as completed source checks, not as permission to publish.
