# Market Signals | Edition Landing Pages and Publication Library

**Adopted:** 13 December 2026  
**Owner:** Market Signals Advisory; COS supplies editorial QA only.  
**Status:** Public website structure prepared. December editorial content remains unpublished.

## Stable navigation architecture

| Surface | Permanent public route | Intended value |
|---|---|---|
| Advisory service homepage | `?page=advisory-market-signals` | Evergreen service proposition, current two reader perspectives, dated release history and research standard |
| Latest November 2026 / Executive | `?page=advisory-market-signals&edition=2026-11-21&perspective=executive` | Distinct approved Executive 2.1 landing with source counts, decision scope, original PDF preview and verified member CTA |
| Latest November 2026 / Jobseeker | `?page=advisory-market-signals&edition=2026-11-21&perspective=jobseeker` | Distinct Jobseeker 1.2 landing, original PDF preview, career perspective and verified member CTA |
| Original November research / Executive | `?page=advisory-market-signals&edition=2026-11-17&perspective=executive` | Executive 2.0.2 preserved |
| Original November research / Jobseeker | `?page=advisory-market-signals&edition=2026-11-17&perspective=jobseeker` | Jobseeker 1.1 preserved, **issued 18 November 2026** using the shared 17 November approved research evidence |
| Founding research record | `?page=advisory-market-signals&edition=2026-11-16&perspective=executive` | Original 30-observation, 4-analysis executive-only publication—clearly a legacy exception |
| Original 21 November public introduction and video | `?page=advisory-market-signals&edition=2026-11-21&perspective=overview` | Retains the complete earlier public site content and November workforce research video |
| Historical narrow JobTech sample | `?page=advisory-market-demo` | Free, openly downloadable retrospective sample (not a contemporary June–August release) |
| Verified member research reader | `?page=advisory-access&view=market-signals&edition=<EXACT_PUBLISHED_SLUG>&perspective=executive` or `jobseeker` | Existing registered-member path; exact frozen Supabase archive slug selects issue and perspective without bypassing account checks |

Do not publish a public route for a future, withdrawn or draft edition. The catalogue is a **read-only public-safe publication index**, not a new source of truth for market data. The verified Supabase publication and monthly archive tables remain authoritative for signed-off release history. The public site only promotes entries included in `data/market_signals_publication_history.json` after source and owner checks.

## One research release, two independently complete landings

The landing page for **each reader edition** must state:

1. Exact dated issue, version, audience and research status. No generic 'latest' applied to an old article.
2. Reader problem and specific decisions, with at least three substantive original analytic questions; the five-perspective structure remains the standard for full reports.
3. Measured evidence summary using the original publisher populations; avoid inventing AI job vacancies from broader data, and mark the coverage limit prominently.
4. Context from the other reader edition and a direct link to it for that *same* dated release.
5. The complete downloadable PDF's contents, one or more genuine signed-off unaltered page previews, original source register and transparent registration/access.
6. A route back to the full publication history and a clear separation between earlier research and current evidence.

Both new editions must share identical source codes, publisher, value, observation date, denominator, methodology and revisions, while maintaining separate narratives and complete PDFs. This does not imply the earliest founding 16 November issue retroactively had a jobseeker PDF.

## Release history and withdrawn revisions

The verified Supabase publication register was read on 13 December:

- **21 Nov 2026:** Published; Unionen workforce research; 53 approved observations, Executive 2.1 and Jobseeker 1.2.
- **17 Nov 2026:** Published; original research revision, Executive 2.0.2 and Jobseeker 1.1; 43 observations.
- **16 Nov 2026:** Published original 30-observation Market Review, without a standalone candidate edition.
- **17 Nov 2026:** Executive 2.0 and 2.0.1 are withdrawn and remain in the protected historical archive. They are disclosed in the public timeline as superseded technical revisions, not promoted as new/current reader editions.
- June–August 2026 selected JobTech sample was retrospectively prepared in November, not published in the summer.

December 2026 has an executive and jobseeker editorial draft in source control. Both are **internal HOLD** and MUST NOT be displayed publicly as available until the entire shared evidence and publication gate passes. No December PDF or reader landing may be advertised as published by schedule alone.

## Publication process for subsequent releases

1. **Approve one immutable edition** through Market Signals owner-controlled source and publication procedures. Record exact issue date, slug, release title, evidence counts, source families and revision status.
2. **Approve each perspective separately:** complete Executive and Jobseeker manuscripts, two member readers and two PDFs with identical source IDs. Neither edition can release alone.
3. **Render and verify preview assets from actual signed-off A4 PDFs**, store verified source paths and original-page captions; do not generate fake screenshots or reuse prior-month pages.
4. **Append the new published issue to the public catalogue**, with each edition's original title, reader problem, contents, source limits and preview paths. Only owner-verified, published Supabase slugs are eligible; do not add DRAFT or withdrawn slugs.
5. **Run targeted CI:** Python syntax, publication catalogue schema, distinct URLs/SEO, exposed links, mobile responsiveness, actual preview assets, preserved November historical pages, correct member deep link selection, and full editorial/PDF/registered-member RLS checks.
6. **Release the site:** confirm the current two editions appear first, earlier dates remain chronologically ordered, the new PDFs download through verified member access, and visitor cards and links open on desktop, tablet and phone. Confirm old November publications were not overwritten.
7. Only then link the new release from newsletters or socials through each channel's separate authorisation.

## URL stability, SEO and privacy

- Keep `page=advisory-market-signals` permanent for the service and issue-specific routes based on stable ISO publication date + reader perspective.
- `site_meta.py` emits distinct browser title, canonical URL, summary description and CreativeWork JSON-LD only for exact published edition/perspective matches. Invalid or draft edition parameters never become indexed publication entities.
- No anonymous Supabase member query is introduced. Member links identify the exact immutable edition but depend on the existing verified Advisory account and protected Supabase monthly archive.
- Cross-edition navigation never replaces the reader's audience choice with a default, nor does the user's private COS career information enter any publication.
- The catalogue update is part of the future publication checklist. There is deliberately **no automatic public promotion** from the upstream job-market ingestion tables.

## Acceptance checks

- Generic service page is evergreen; older November facts are dated and moved to edition pages or retained original overview.
- Latest current Executive and Jobseeker landings are discoverable from the service page with equal visual weight.
- Each historical published edition with its approved persona has a stable address; Nov 16 remains clearly executive-only.
- Published/withdrawn/unpublished records never share the same public status.
- A member arriving from an older edition opens the exact frozen archive if the account is authorised; a nonexistent edition returns an error/selection without leaking draft records.
- A failed future publication gate does not alter current site links or November full PDFs and history.
