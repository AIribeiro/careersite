"""Concise, employer-neutral operating evidence shared by Home and AI Leadership.

Lead with what was delivered and what changed. Describe scope with precision, without
turning every example into a list of things not claimed. Never invent ROI or rollout.
"""
from __future__ import annotations


def home_evidence() -> str:
    """Four equal, compact Home case links to the corresponding Impact anchors."""
    return '''<section class="section white" id="leadership-in-practice" data-analytics-section="home-operating-evidence"><div class="container">
<div class="head"><div><p class="eyebrow">Leadership in practice</p><h2>What I delivered across AI and Data.</h2></div><p>Four examples of practical leadership: building a working prototype, structuring investment choices, developing people and managing shared analytics resources.</p></div>
<div class="home-evidence-grid">
<article class="card"><a class="home-evidence-card-link" href="?page=impact#customer-interview-analyzer" target="_self" data-hq-event="home_evidence_customer_interviews"><span class="org">01 · GenAI product development</span><h3>Customer Interview Analyzer</h3><p>Led a working multilingual GenAI prototype that turned recorded interviews into structured themes and feedback for product-owner review.</p><span class="home-evidence-card-cta">Read example →</span></a></article>
<article class="card"><a class="home-evidence-card-link" href="?page=impact#ai-portfolio-decisions" target="_self" data-hq-event="home_evidence_portfolio"><span class="org">02 · Portfolio decisions</span><h3>Dozens of AI opportunities</h3><p>Consolidated dozens of AI opportunities and personally led assessment, design and development of leadership-sponsored initiatives, with clear investment and ownership criteria.</p><span class="home-evidence-card-cta">Read example →</span></a></article>
<article class="card"><a class="home-evidence-card-link" href="?page=impact#ai-adoption-learning" target="_self" data-hq-event="home_evidence_learning"><span class="org">03 · Workforce enablement</span><h3>Practical AI learning</h3><p>Delivered over a hundred practical AI learning sessions at Volvo and reusable prompt-engineering guidance tied to everyday business work.</p><span class="home-evidence-card-cta">Read example →</span></a></article>
<article class="card"><a class="home-evidence-card-link" href="?page=impact#operational-governance" target="_self" data-hq-event="home_evidence_operations"><span class="org">04 · Operating accountability</span><h3>Analytics capacity governance</h3><p>Owned technical and business-side responsibilities for Volvo Trucks Power BI Premium capacity serving more than 4,000 users.</p><span class="home-evidence-card-cta">Read example →</span></a></article>
</div></div></section>'''


def impact_evidence() -> str:
    """Render five selected cases with optional, bounded operating detail.

    The deep dives clarify how work was approached. Reconstructed decisions
    must be explicitly identified as illustrative, not past employer outcomes.
    Browser-native <details> works without extra scripts, sign-in or reruns.
    """
    cases = case_cards()
    return f'''<section class="section paper" id="operating-evidence" data-analytics-section="leadership-operating-evidence"><div class="container">
<div class="head" style="display:block;max-width:940px;margin-bottom:32px"><p class="eyebrow">Selected work</p><h2>What I led and what changed.</h2><p style="margin:17px 0 0;max-width:890px">These five cases show how I connect business commitments with delivery: a tested AI product concept, a portfolio of investment options, practical AI learning, controls for shared analytics and client-facing technology engagements. Each explains the problem, my contribution and what the work delivered. Some employer details are intentionally kept confidential.</p>
<div class="evidence-context-links" role="navigation" aria-label="Find operating evidence by mandate"><span>Evidence by mandate</span><a href="#customer-interview-analyzer" data-hq-event="impact_evidence_nav_product">AI product delivery</a><a href="#ai-portfolio-decisions" data-hq-event="impact_evidence_nav_portfolio">Portfolio decisions</a><a href="#ai-adoption-learning" target="_self">Practical AI learning</a><a href="#operational-governance" data-hq-event="impact_evidence_nav_operations">Operating accountability</a><a href="#client-engagement-delivery" target="_self" data-hq-event="impact_evidence_nav_client_delivery">Client delivery</a></div></div>
{cases['customer-interview-analyzer']}
<div class="grid3 evidence-cards-grid">
{cases['ai-portfolio-decisions']}
{cases['ai-adoption-learning']}
{cases['operational-governance']}
</div>
{cases['client-engagement-delivery']}
<section class="additional-usecases" id="additional-ai-data-usecases" aria-labelledby="additional-usecases-title" data-analytics-section="additional-ai-data-usecases">
<header class="additional-usecases-intro">
<p class="eyebrow">A broader body of work</p>
<h2 id="additional-usecases-title">The list goes well beyond these examples.</h2>
<p>Across the years, the AI and analytics use cases I have worked with have been both numerous and diverse. Some I led directly; others I helped shape through business requirements, portfolio decisions, technical collaboration or adoption planning. These are more of the areas I have contributed to across industries and at different stages of maturity.</p>
</header>
<div class="additional-usecases-grid">
<div class="additional-usecases-group">
<h3>Automotive, service &amp; aftermarket</h3>
<ul>
<li>Warranty-claim trends and recurring-failure analysis</li>
<li>Service and repair process analytics</li>
<li>Dealer and service-network performance reporting</li>
<li>Aftermarket parts demand and availability analysis</li>
<li>Customer and fleet service insights</li>
<li>Sales and commercial opportunity analytics</li>
</ul>
</div>
<div class="additional-usecases-group">
<h3>Manufacturing &amp; supply chain</h3>
<ul>
<li>Manufacturing quality and process-performance analytics</li>
<li>Demand forecasting and supply planning</li>
<li>Sales and operations planning (S&amp;OP) scenarios</li>
<li>Inventory and replenishment analytics</li>
<li>Logistics performance and delivery reliability</li>
<li>Supply-chain risks and exception monitoring</li>
</ul>
</div>
<div class="additional-usecases-group">
<h3>Enterprise AI &amp; knowledge</h3>
<ul>
<li>Enterprise knowledge search and retrieval assistants</li>
<li>Copilot use cases for commercial and support teams</li>
<li>AI-assisted document analysis and summarization</li>
<li>Multilingual business-content processing</li>
<li>AI support for repetitive business workflows</li>
<li>Agent-based process support and autonomy assessments</li>
</ul>
</div>
<div class="additional-usecases-group">
<h3>Data, insight &amp; decisions</h3>
<ul>
<li>Customer segmentation and marketing-performance analytics</li>
<li>Executive KPI and business-performance dashboards</li>
<li>Self-service analytics for business teams</li>
<li>Data-quality assessment for operational reporting</li>
<li>Workforce data ownership and stewardship</li>
<li>AI-assisted insight discovery from enterprise data</li>
</ul>
</div>
</div>
</section>
</div></section>'''


def case_cards(*, standalone=False) -> dict[str, str]:
    from site_journey import GUIDE, PARENT, recommendation, related

    def case_related(key, *destinations):
        if standalone:
            destinations = tuple(d for d in destinations if d not in (*GUIDE, PARENT.get(key), recommendation(key)))
        return related(*destinations) if destinations else ""
    return {
        'customer-interview-analyzer': f'''<article class="card evidence-featured-case" id="customer-interview-analyzer" style="margin-bottom:18px"><span class="org">01 · GenAI product development · Global industrial enterprise</span><h3>Turning customer interviews into product insight.</h3>
<p><strong>Problem.</strong> Product teams ran hundreds of customer interviews, sometimes lasting two hours, with comparable time needed to review each recording manually.</p>
<p><strong>My contribution.</strong> I led development of a working GenAI prototype with business and technical colleagues, shaping requirements and testing the solution against product-team needs. It transcribed and translated interviews, generated summaries and organized customer feedback. We tested multilingual performance, output quality, cost and practical requirements for enterprise use.</p>
<p><strong>What we delivered.</strong> A working multilingual prototype and a validated end-to-end workflow from recordings to structured feedback for product owners to review. The tests established technical feasibility and clarified the ownership, review and support needed for wider use. The project delivered a tested prototype and identified what a production rollout would require.</p>
<details class="evidence-deep-dive" data-evidence-case="customer-interview-analyzer"><summary data-hq-event="impact_case_analyzer_toggle">How the prototype was evaluated</summary><div class="evidence-deep-dive-body">
<p><strong>Workflow.</strong> Recorded interview → transcription and translation → generated summary and themes → structured feedback for product owners to review. Human review remained necessary; generated text was not treated as a verified customer finding on its own.</p>
<p><strong>My leadership role.</strong> I led the work from requirements to a tested prototype, setting direction with engineering leaders, developers and IT colleagues. Together we addressed architecture, multilingual output quality, technical dependencies and product-owner expectations. I also assessed the ownership and support needed for a wider rollout.</p>
<p><strong>What the work clarified.</strong> The prototype established technical feasibility. It also clarified the operating conditions for wider use: a product owner, a review process and a place in daily team routines.</p>
</div></details>{case_related('customer-interview-analyzer', 'people', 'ai-data-governance')}</article>''',
        'ai-portfolio-decisions': f'''<article class="card" id="ai-portfolio-decisions"><span class="org">02 · AI portfolio management</span><h3>Making investment choices comparable.</h3><p>At MSX, I consolidated 80+ AI opportunities into a portfolio view, led the assessment, design, requirements and implementation work for leadership-sponsored opportunities, and developed Keep / Kill / Scale criteria, lifecycle stages and ownership guidance. Working through business managers, engineering leaders and initiative owners, I established common criteria for value, feasibility and readiness—giving leaders a basis for deciding where to invest, test or pause.</p>
<details class="evidence-deep-dive" data-evidence-case="ai-portfolio-decisions"><summary data-hq-event="impact_case_portfolio_toggle">The decision behind the portfolio approach</summary><div class="evidence-deep-dive-body">
<p><strong>My decision.</strong> I chose to consolidate 80+ AI opportunities into one portfolio and assess them on common terms, rather than let individually compelling ideas compete without a consistent basis for comparison. The approach brought expected value, feasibility, data readiness, risk, reuse potential, required resources, delivery dependencies and accountable ownership into the same leadership discussion.</p>
<p><strong>The trade-off.</strong> An opportunity could look promising but still lack the data ownership, resources or receiving-team readiness required for the next stage. Making those gaps visible was more useful than presenting a list of attractive projects without a clear route to delivery.</p>
<p><strong>My accountability and the result.</strong> I owned the portfolio assessment and led the design and development of dozens of leadership-sponsored opportunities. I established common criteria and decision responsibilities for prioritization, with delivery ownership assigned to the distributed business teams.</p>
</div></details>{case_related('ai-portfolio-decisions', 'msx', 'ai-data-governance')}</article>''',
        'ai-adoption-learning': f'''<article class="card" id="ai-adoption-learning"><span class="org">03 · AI literacy and adoption</span><h3>Teaching AI through everyday work.</h3><p>I delivered 100+ practical AI learning sessions at Volvo and developed prompt-engineering materials. At MSX, I developed AI literacy and Champions foundations to build local skills and ownership. The sessions helped make AI understandable and usable in the context of real business tasks, with an emphasis on sound judgment as well as capability.</p>
<details class="evidence-deep-dive" data-evidence-case="ai-adoption-learning"><summary data-hq-event="impact_case_learning_toggle">What delivery demonstrated</summary><div class="evidence-deep-dive-body">
<p><strong>Mechanism.</strong> I coordinated learning delivery and stakeholder expectations across international teams. The sessions used practical examples and exercises to connect AI capabilities and limitations with everyday work.</p>
<p><strong>What changed.</strong> Through the learning sessions, people developed a shared vocabulary and practiced assessing where AI could assist their work. Session delivery was the tracked measure; longer-term behavior change is a separate measure.</p>
</div></details>{case_related('ai-adoption-learning', 'volvo-group', 'people')}</article>''',
        'operational-governance': f'''<article class="card" id="operational-governance"><span class="org">04 · Operational data-platform governance</span><h3>Managing shared analytics capacity in practice.</h3><p>At Volvo Trucks, I owned technical and business-side responsibilities for Power BI Premium capacity serving more than 4,000 users, including recurring workspace-request reviews, capacity monitoring and coordination with central Digital &amp; IT specialists. The work brought business purpose, resource demand and support responsibility into day-to-day platform decisions.</p>
<details class="evidence-deep-dive" data-evidence-case="operational-governance"><summary data-hq-event="impact_case_operations_toggle">What the operating controls involved</summary><div class="evidence-deep-dive-body">
<p><strong>Operating mechanism.</strong> Review a workspace's business purpose, capacity implications and support ownership; monitor shared use; coordinate decisions or escalations with the technical specialists responsible for the platform.</p>
<p><strong>My leadership role.</strong> I owned the technical and business responsibilities for shared analytics capacity, making governance decisions with engineering leaders and platform specialists on resource demand, capacity allocation, costs and operational trade-offs.</p>
<p class="evidence-illustration"><strong>Illustrative request example:</strong> Before approving a new workspace, check its purpose, available headroom and who will support it over time.</p>
</div></details>{case_related('operational-governance', 'volvo', 'volvo-manager', 'ai-data-governance')}</article>''',
        'client-engagement-delivery': f'''<article class="card evidence-featured-case" id="client-engagement-delivery" style="margin-top:18px"><span class="org">05 · Client engagement &amp; delivery accountability · IBM</span><h3>Taking responsibility for complex technology engagements.</h3>
<p><strong>The engagement.</strong> At IBM, I led client-facing technology projects against agreed business objectives, project charters and contractual commitments. I was accountable for project performance, scope, costs, schedules and contractual deliverables.</p>
<p><strong>My contribution.</strong> I directed technical teams, managed project resources and subcontractors, and kept clients informed through regular progress reporting. I managed delivery through planning, tracking, change control and risk management. As a data-center migration wave manager, I allocated resources and maintained RAID logs.</p>
<p><strong>How this shaped my AI leadership.</strong> I carried that experience into IBM Cloud and Watson, leading AI and Cloud teams and advising sales on solutions for enterprise customers. The same commercial and delivery discipline has remained central to my AI product, portfolio and operational leadership.</p>
<details class="evidence-deep-dive" data-evidence-case="client-engagement-delivery"><summary data-hq-event="impact_case_client_delivery_toggle">How I managed delivery</summary><div class="evidence-deep-dive-body">
<p><strong>Commercial accountability.</strong> I managed project costs and resources against contractual deliverables and schedules. In infrastructure solution management, I developed cost cases for customer-facing solutions.</p>
<p><strong>Delivery controls and client relationships.</strong> I maintained direct client communication and day-to-day team direction, using risk, issue, dependency and change management to keep delivery focused on agreed commitments.</p>
</div></details>{case_related('client-engagement-delivery', 'ibm', 'people')}</article>''',
    }
