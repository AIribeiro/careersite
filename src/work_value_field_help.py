"""Shared guided assessment help: concise tooltips plus handbook field reference."""
FIELD_HELP = {
    "project": [
        "What task or process would you like to improve?",
        "Pick a recurring piece of work with a clear start and finish. Search for the activity, not the AI tool. If it is not listed, use Other — specify.",
        "Complaint resolution: from receipt of an eligible complaint to recorded resolution, excluding unrelated sales work."
    ],
    "outcome": [
        "What should improve?",
        "Choose the business result you want to improve. Think about time, quality, service, cost or risk; avoid choosing 'use AI' as an outcome. Identify a measure and an acceptable quality or control threshold.",
        "Reduce active handling time from 25 to 14 minutes per complaint, without increasing reopened complaints or missed escalations."
    ],
    "constraint": [
        "What is the main difficulty?",
        "Select the most important observed symptom, not an unproven root cause. Ask staff or check records. If you have not investigated, choose Not yet known.",
        "Errors / rework: incomplete complaint files repeatedly return to staff for correction."
    ],
    "scope": [
        "How much of the operation is affected?",
        "One task = a bounded activity; one business process = several linked steps; multiple teams or systems = cross-team or cross-system change. Choose the widest affected scope, not the size of your department.",
        "Drafting a reply is one task; intake through resolution is one process; replacing routing across service, legal and CRM teams is cross-functional."
    ],
    "intent": [
        "What decision comes next?",
        "Choose the next actual commitment: understand the problem; compare alternatives or run an authorized offline test; commit investment; or release/expand production. Do not select a smaller commitment just to get a shorter assessment.",
        "If management is being asked to approve funding, choose Commit investment, even if the change affects one task."
    ],
    "risk": [
        "Could the change materially affect safety, rights, privacy, financial decisions or critical operations?",
        "Consider personal or sensitive data, access, eligibility, financial approvals, safety, service disruption and human review. Check with the appropriate owner. Select Not established if unsure; No material consequence identified is not legal or compliance clearance.",
        "Complaint handling may contain personal data or affect refund rights. Select Material consequences or sensitive data if relevant."
    ],
    "materiality": [
        "What investment or commitment is involved?",
        "Check delegated spending limits, budget, affected teams and ongoing contractual obligations with the sponsor or Finance. A routine delegated budget is an authorized local commitment; material/cross-functional includes significant funding or dependencies. Unknown = Not established.",
        "A new organization-wide CRM contract is material even if the first use case is small."
    ],
    "owner": [
        "Who owns the process or decision?",
        "Choose the role accountable for the business outcome and permission to change the process, not merely the person who builds the technology. Confirm who accepts the responsibility; if nobody has been assigned, select Not yet assigned.",
        "Customer service manager or business process owner; Finance separately confirms economic capture."
    ],
    "evidence": [
        "What evidence do you have? (optional)",
        "Select only evidence you actually have access to. Use observations, representative samples, logs, quality records and verified costs. Select No evidence collected yet only when nothing exists; distinguish vendor estimates and assumptions from observed or Finance-validated evidence.",
        "Measured active handling time, frontline staff interviews and work queue records. Record the period, sample and source separately; selection does not verify them."
    ],
    "alternatives": [
        "What could change without AI, and what could AI add? (optional)",
        "Choose realistic candidates for B (improve work without AI) and C (what AI adds on top of B). Start with unnecessary steps, clear ownership, templates, deterministic rules or existing systems. Add AI only for a defined contribution; preserve approvals and review. Choose Alternatives not yet established if unsure.",
        "B: standardized complaint intake and clear escalation rules. C: AI-assisted classification with human review for ambiguous cases."
    ],
    "volume": [
        "Cases per month",
        "Count eligible completed or arriving cases per representative month from workflow, CRM, ERP or queue records. Use the same case population and counting basis for A, B and C; account for seasonality and exclusions.",
        "If logs show 10,000 eligible complaints in a typical month, enter 10000. Weekly counts × 52 ÷ 12 can estimate monthly volume. Leave blank if not established."
    ],
    "original": [
        "Current minutes per case",
        "Measure average active human handling effort per eligible case, not elapsed waiting time. Include all relevant roles, review, rework and exceptions; use a representative sample and sum effort across people.",
        "If 40 sampled complaints required 1,000 active staff minutes, enter 25. A complaint waiting overnight does not mean 24 hours of labor."
    ],
    "redesign": [
        "Redesigned without AI: minutes per case",
        "Estimate or measure active minutes for the same cases after process simplification, templates, rules or existing technology, without AI. Include remaining checks and exception work. Use a small authorized comparison or time study.",
        "After standardizing intake and clarifying approvals, a representative trial uses 14 active minutes per case. Enter 14; if not tested, treat it as an assumption."
    ],
    "ai": [
        "Redesigned with AI: minutes per case",
        "Estimate or measure active human effort for the same redesigned workflow plus AI. Include prompting, checking output, correcting errors, oversight, escalations and fallback; do not enter model response time alone.",
        "AI-assisted classification reduces the 14-minute redesigned workflow to 12 active minutes including reviewer effort. Enter 12. AI adds two minutes of released capacity per case, not 13."
    ],
    "currency": [
        "Assessment currency",
        "Select the currency used for your business case and Finance records. All monetary values must use the same currency. Convert foreign amounts externally on a documented basis if needed; the Studio does not convert them. Existing amounts must be cleared before changing an unsaved assessment; saved assessment currency is fixed.",
        "Choose EUR for a euro-denominated business case. Enter hourly values, recurring costs and investments in EUR; hours and percentages do not change."
    ],
    "value": [
        "Value per released hour",
        "Ask Finance for the economic value of a released hour before applying the capture percentage, using a justified labor-cost, avoided expenditure or contribution basis. For a cost basis, calculate relevant fully loaded labor cost divided by productive hours; avoid using billable rates or revenue unless the capture mechanism supports them.",
        "EUR 72,000 relevant annual labor cost ÷ 1,600 productive hours = EUR 45 per hour. This is potential value, not automatic cash savings. Use your selected currency."
    ],
    "capture": [
        "Estimated economic capture (%)",
        "Estimate the share of released capacity that can produce a separately evidenced economic benefit, such as approved avoided overtime, contractor spend or additional contribution. Divide economically captured hours by total hours released and multiply by 100. Ask the benefits owner and Finance. Do not use the automation rate or adoption percentage.",
        "If 40 of 100 released hours can credibly avoid approved contractor work, enter 40. If capacity will only reduce workload without monetizable benefit, record that separately; zero only if no economic capture is established as expected, otherwise leave blank."
    ],
    "red_run": [
        "Redesign recurring cost per month",
        "Add incremental ongoing costs of B compared with A: process support, additional licenses, maintenance, controls and other relevant monthly costs. Do not include existing unchanged costs or AI-specific expenses. Check supplier contracts and the operating budget.",
        "EUR 600 monthly workflow subscription plus EUR 400 extra support = EUR 1,000/month. Enter 0 only if no additional recurring cost is known to apply."
    ],
    "run": [
        "Incremental AI recurring cost per month",
        "Add only recurring costs of C beyond B: AI licenses, usage, hosting, monitoring, support and additional control costs. Avoid double-counting human effort already included in handling time or costs included in B. Estimate realistic usage and ask technology/Finance owners.",
        "EUR 500 licenses + EUR 250 usage + EUR 250 monitoring = EUR 1,000/month, additional to the redesign cost."
    ],
    "red_inv": [
        "Redesign one-time investment",
        "Estimate one-time costs needed to move from A to B: process design, configuration, migration, training, testing and change work. Include only incremental expenditure or agreed economic costs on a consistent basis. Get estimates from the delivery owner and Finance.",
        "EUR 6,000 configuration + EUR 4,000 training and process design = EUR 10,000. Do not add monthly support here."
    ],
    "ai_inv": [
        "Incremental AI one-time investment",
        "Estimate additional one-time costs for C beyond B: AI setup, integration, approved evaluation, security and assurance, deployment preparation and training specific to AI. Exclude costs already in the redesign investment.",
        "EUR 5,000 integration + EUR 3,000 evaluation + EUR 2,000 AI-specific training = EUR 10,000, in addition to redesign investment."
    ],
    "months": [
        "Steady-state months in first year",
        "Estimate how many of the first 12 months operate at the full modeled monthly benefit and recurring cost rate. Use the delivery plan; exclude ramp-up months from this simplified net calculation. One-time investment is still deducted. Model actual ramp costs separately for a formal business case.",
        "If full operation starts after four months of preparation, enter 8. Enter 12 only if the modeled steady state applies all year; 0 means no steady-state months, not unknown."
    ],
    "compare": [
        "Compare estimated time and costs (optional)",
        "Enable if you want to compare operational effort or economics. You do not need a financial business case to explore a simple problem; unknown values may remain blank.",
        "For a weekly report, compare minutes with a reusable template and AI-assisted drafting; add financial assumptions only if needed."
    ],
    "other": [
        "Other — specify",
        "Describe only what is not covered by the list. Keep the entry specific and de-identified; don't include names, account numbers or confidential records.",
        "Use a short label such as 'Dealer escalation review' or a brief evidence reference."
    ],
    "import": [
        "Guided draft JSON",
        "Choose a previously exported personal guided draft (.json). This replaces the temporary draft; save/export current work first. A full Workbench JSON is a different file.",
        "Use AI_Decision_Studio_Guided_Draft.json, not a fictional example."
    ],
    "consent": [
        "Storage confirmation",
        "Confirm only if you are authorized to store the assessment and improvement plan in your verified account. Use fictional or de-identified information; do not include confidential or personal records without authorization.",
        "If you are unsure about permission, keep working with de-identified information and do not confirm yet."
    ]
}
def field_help(key):
    _, guidance, example = FIELD_HELP[key]
    return guidance+"\n\nExample: "+example

def handbook_reference(keys):
    return "\n\n".join("## "+FIELD_HELP[k][0]+"\n"+FIELD_HELP[k][1]+"\nExample: "+FIELD_HELP[k][2] for k in keys)
