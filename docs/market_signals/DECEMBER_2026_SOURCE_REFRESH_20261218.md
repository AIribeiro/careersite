# Market Signals source checkpoint — 18 December 2026

**Status:** Source-verified upstream refresh / **not customer-approved**.  
**Time basis:** Sweden (Europe/Stockholm), 18 December 2026 approximately 11:15 CET.  
**Applies to:** December Executive Edition and December Jobseeker Edition. **Final scheduled input remains the KI Business Tendency Survey due 22 December at 08:00 CET.**

## Completed upstream updates in Supabase

Project: **rnqweoxtynelfirffmlr**.

| Registered source family | Publisher and release | New records | Types | Upstream verification |
|---|---|---:|---|---|
| \`af_labour_market_outlook\` | Arbetsförmedlingen, 16 Dec | 7 | 6 annual forecast observations; 1 regional structural signal | Exact original publisher text checked; distinct AF registered-population definitions |
| \`ki_economic_forecast\` | Konjunkturinstitutet, 17 Dec | 8 | GDP, AKU/LFS unemployment and employment annual forecast measures | Original KI report page and key-data table checked |

The 15 new records have deterministic \`source_key\` identifiers prefixed \`verified_20261218_\`, a \`source_registry_key\`, observation/source publication date, target-year \`period_start\` / \`period_end\`, \`record_type\`, \`metric_unit\`, source link, methodology and \`candidate_unapproved\` provenance. **Their values are forecasts or regional signals, not measured 2027/2028 outcomes or AI/Data-sector labour demand.** Neither release has been added to the customer-approved \`portfolio_market_signal_points\` dataset.

### AF Autumn 2026 Labour Market Outlook — 16 December

Publisher: https://arbetsformedlingen.se/statistik/analyser-och-prognoser/arbetsmarknadsprognoser/arbetsmarknadsutsikterna-hosten-2026

Verified annual-average *registered unemployment* projections:
- **2027:** 322,000 people; **6.0%** registered unemployment.
- **2028:** 309,000 people; **5.7%** registered unemployment.
- Long-term registered unemployment projections: **141,000** in 2027 and **137,000** in 2028.
- During the preceding year, the number of people registered as unemployed for at least 24 months rose in **6 of 21 counties**, especially Stockholm and Västra Götaland (regional source statement, not an AI/Data hiring measure).

The narrative also reports cautious employer hiring intentions despite economic growth, persistent qualification matching difficulties, and elevated long-term unemployment. Do **not** substitute these administrative forecasts for SCB AKU unemployment and do **not** equate a declined unemployment stock with individual job placement probability.

### KI Economic Outlook — 17 December

Publisher: https://www.konj.se/publikationer/konjunkturlaget/2026-12-17-lagkonjunkturen-ar-over/

Verified KI *forecast* values, in the publisher's 2026–2028 table:

| Indicator | 2026 | 2027 | 2028 |
|---|---:|---:|---:|
| Annual GDP change, market prices (%) | 3.0 | 2.9 | 1.9 |
| AKU/LFS unemployment, % of labour force | 8.7 | 8.1 | 7.4 |
| Annual employment change (%) | 0.8 | 0.8 | 0.8 |

The DB stores KI GDP for 2026–2028; unemployment 2026–2028; and employment growth for 2027–2028. The 2026 employment row is not newly stored. KI considers the broader economic downturn over, while explicitly noting that the **labour market still has slack**. Distinguish the forecast of 8.1% AKU unemployment in 2027 from AF's **6.0% registered** unemployment projection; they have different methodologies and populations. These are not competing estimates of the same statistic.

## Checks completed but awaiting extraction

**SCB AKU November 2026 (18 December, 08:00).** SCB official publication calendar confirms the release. A secondary article reports 8.5% seasonally adjusted/smoothed unemployment versus 8.6% in October, but the original SCB November release page/tabular series was not retrievable at this verification checkpoint. **No 8.5% SCB observation was imported.** Upstream \`scb_labour_market.last_checked_at\` was advanced, \`last_success_at\` and October \`last_observation_date\` were deliberately preserved, and \`next_expected_release_at\` records the release due date for follow-up. Acquire original SCB table, population (15–74), seasonal adjustment, full table vintage and any revisions before updating metrics. This must not be confused with AF administrative counts.

Publisher catalogue: https://www.scb.se/AM0401  
Official calendar: https://www.scb.se/hitta-statistik/publiceringskalendern/

**Arbetsförmedlingen Yrkesbarometer — December 2026 workbook and JSON.** The original publisher's page now lists the **December 2026 workbook**, and the official open-data catalog provides \`yrkesbarometer.json\`. Its distribution index carries a December 7 file date. Occupational rows, SSYK taxonomy and the **2026-2** changed occupation coverage were not programmatically downloaded/validated during this checkpoint. The dataset remains due; \`last_checked_at\` was advanced without changing \`last_success_at\` or the previously extracted June occupation vintage. Do not claim a current AI/Data profession shortage/surplus, local shortage map or occupation-specific five-year forecast before actual row extraction, definition reconciliation and independent source approval.

Publisher: https://arbetsformedlingen.se/statistik/yrkes--och-kompetensanalyser/yrkesbarometer  
Open data: https://data.arbetsformedlingen.se/dataset/yrkesbarometer/  
Published file listing: https://data.arbetsformedlingen.se/prognoser/index.html  
Dataset changes: https://data.arbetsformedlingen.se/information/yrkesbarometer_261013/

## Editorial consequences — preliminary, not release claims

**Executive Edition:** Economic output growth and falling unemployment forecasts can coexist with slow permanent recruitment, poor skills matching and persistent long-term exclusion. Business confidence in December is **not yet known**; do not conclude that it has improved before 22 December. Compare hiring, build, contract, simplify and defer without assuming high macro growth produces AI leadership vacancies.

**Jobseeker Edition:** An aggregate national forecast is not a forecast of the individual's job chances. The new regional long-term-unemployment signal makes matching/qualification and occupational specificity important; it does not rank cities by AI opportunities. Occupational pathways should rely on actual validated job postings/yrkesbarometer rows, not an AI buzzword taxonomy.

**Still quarantined:** JobTech small senior-title basket (22 November vs 29 October, conflicting extraction/vintage) and TechSverige broad tech-sector inference pending publication controls. Neither was modified here.

## Remaining owner release checks

1. Retrieve the SCB original November AKU results, if verifiable, with survey caveats and version.
2. Parse the AF December Yrkesbarometer workbook/JSON (not just the publisher listing); check the taxonomy and selected role coverage. May omit rather than fabricate an occupation analysis.
3. **22 December, 08:00 CET:** read the actual KI December Business Tendency Survey, not a calendar placeholder; inspect revised November/October comparative indicators and employment plans. This is the **last scheduled new-source intake** for the December edition.
4. Sign off on one immutable December source register, with unique source codes, publisher, observed period/forecast target, denominator, unit, vintage, limitations and counterevidence.
5. Update **both** independent reader manuscripts from that single approved evidence base. Complete separate premium PDFs and verify original source links, registered-member access, archive navigation and real PDF preview pages.
6. Publish only after all hard checks pass; target **23 December 2026**, not an automatic release. November history and customer records remain unchanged.

**Important:** Updating \`job_market_insights\` or source registry is an upstream source refresh, never customer-publication approval. None of these 15 new observations is publicly released as December Market Signals content.
