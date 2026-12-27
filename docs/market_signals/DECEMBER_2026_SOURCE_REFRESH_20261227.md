# December Market Signals | 27 December 2026

**Internal source review · 13:48:37 CET · Sweden**  
All three open source checks from [18 December](DECEMBER_2026_SOURCE_REFRESH_20261218.md) are complete. This update covers the scheduled releases through 22 December. It adds 27 candidate observations to the research database. The [shared draft register](DECEMBER_2026_DRAFT_MANIFEST.json) contains the underlying series and links. The 23 December target passed without publication.

## What changed

Swedish households and businesses moved in different directions. The headline indicator rose half a point while business confidence slipped. Employers still expected modest growth in staffing, but services firms reported a decline over the previous three months. The national survey of individuals shows a slight improvement in unemployment. These surveys cover different people, periods and questions. None measures openings for AI leaders.

## KI | December Economic Tendency Survey

[KI published the survey on 22 December](https://www.konj.se/publikationer/konjunkturbarometern/2026-12-22-hoga-elpriser-oroar-hushallen/). Companies responded from 30 November to 16 December and households from 1 to 15 December. Use the first three numeric columns together. The final column records the [previous November release](https://www.konj.se/publikationer/konjunkturbarometern/2026-11-27-ytterligare-forsamring-av-konsumentfortroendet/) for comparison only. Indices average 100. Staffing balances are seasonally adjusted percentage-point differences between responses indicating increases and decreases.

| Sweden | Oct revised | Nov revised | Dec | Nov as first recorded |
|---|---:|---:|---:|---:|
| Business confidence | 109.4 | 107.4 | 106.9 | 108.0 |
| Economic Tendency Indicator | 107.3 | 104.3 | 104.8 | 104.7 |
| Manufacturing confidence | 110.5 | 107.6 | 109.1 | 107.7 |
| Services confidence | 107.3 | 106.3 | 105.2 | 106.9 |
| Household confidence | 94.3 | 90.1 | 91.2 | 90.3 |
| Business staffing, past three months | 2 | 2 | -3 | 3 |
| Business staffing, next three months | 7 | 7 | 4 | 7 |
| Manufacturing staffing, next three months | 8 | 6 | 4 | 6 |
| Services staffing, next three months | 4 | 4 | 1 | 5 |
| Services staffing, past three months | 2 | 3 | -8 | 3 |

Within services, information and communication sentiment fell to a normal level, while finance and real estate strengthened. Manufacturing confidence rose as staffing plans weakened. A higher confidence reading alone gives little basis for authorising a permanent role.

## SCB | November Labour Force Survey

[SCB published the tables on 18 December](https://www.scb.se/hitta-statistik/statistik-efter-amne/arbetsmarknad/utbud-av-arbetskraft/arbetskraftsundersokningarna-aku/pong/statistiknyhet/arbetskraftsundersokningarna-aku-november-2026/). The survey covers people aged 15–74 living in private households. Employment rates use the population and unemployment rates use the labour force. AF’s administrative register covers a different population.

| Measure | Unadjusted Nov 2025 | Unadjusted Nov 2026 | Smoothed Oct 2026 | Smoothed Nov 2026 |
|---|---:|---:|---:|---:|
| Employed | 5,275,000 | 5,315,000 | 5,316,000 | 5,320,000 |
| Employment rate | 69.0% | 69.4% | 69.5% | 69.5% |
| Unemployed | 470,000 | 454,000 | 498,000 | 496,000 |
| Unemployment rate | 8.2% | 7.9% | 8.6% | 8.5% |

SCB’s minimum significant annual changes were 68,000 employed and 53,000 unemployed. The observed changes of +40,000 and −16,000 fall below those thresholds. The two right columns are seasonally adjusted and smoothed. SCB can revise these estimates each month.

## Arbetsförmedlingen | National Data/IT groups

The [December dataset](https://data.arbetsformedlingen.se/prognoser/yrkesbarometer.json) contained 10,010 rows, with 455 distinct national groups under county code 00. The [method](https://arbetsformedlingen.se/download/18.2a41ff5018dcf02917129cd/1796797499906/metodbeskrivning-yrkesbarometern.pdf) is dated 7 December. The national Data/IT subset has 14 groups. We matched all 14 to the [title list](https://data.arbetsformedlingen.se/prognoser/yrkesbarometer_relationer.json) for round 2026-2, taxonomy 29, using `yb_id`. [The classification changed this round](https://data.arbetsformedlingen.se/information/yrkesbarometer_261013/). The SSYK code alone can join unrelated rows, particularly 2519. The files are rolling links, so check the round before reproducing this table.

| National group | SSYK | Titles | Current opportunities | Recruitment | Five-year demand |
|---|---|---:|---|---|---|
| Agila coacher, datalingvister med flera | 2519 | 6 | — | — | — |
| Drifttekniker inom IT | 3511 | 2 | Low | Surplus | Unchanged |
| IT-strateger | 2519 | 1 | Medium | Balance | Unchanged |
| IT-säkerhetsspecialister | 2516 | 7 | High | Shortage | Unchanged |
| Mjukvaru- och systemutvecklare | 2512 | 15 | Medium | Balance | Unchanged |
| Nätverks- och systemtekniker | 3514 | 2 | Medium | Balance | Unchanged |
| Supporttekniker inom IT | 3512 | 1 | Low | Surplus | Unchanged |
| Systemadministratörer | 3513 | 2 | Low | Surplus | Unchanged |
| Systemanalytiker och IT-arkitekter | 2511 | 15 | High | Shortage | Unchanged |
| Systemförvaltare | 2515 | 4 | Medium | Balance | Unchanged |
| Systemtestare och testledare | 2514 | 5 | — | — | — |
| UX-designers | 2519 | 3 | — | — | — |
| Utvecklare inom spel och digitala medier | 2513 | 4 | — | — | — |
| Webbmaster och webbadministratörer | 3515 | 1 | — | — | — |

Dashes indicate missing assessments. The database holds only the nine assessed groups. Two report shortages, four balance and three surpluses. These counts give each group equal weight. They describe neither the share of workers affected nor the number of job openings.

The title *Data scientist* maps to SSYK 2511, one of 15 titles in the systems analyst and IT architect group. *Dataanalytiker* maps to 2431 in marketing, outside this subset. A group shortage cannot establish demand for either individual title. The five-year outlook describes expected demand, a separate question from current recruitment difficulty.

## Editorial decision

Keep both drafts on hold. Resolve or omit the conflicting JobTech periods. Exclude TechSverige figures until reviewed. The new data do not establish representative employer requirements or a national AI hiring trend. Independent source and editorial approval, both complete PDFs and reader access checks remain open. No changes to November releases or reader permissions.
