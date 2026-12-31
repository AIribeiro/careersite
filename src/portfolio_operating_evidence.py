"""Selected delivery and leadership examples shared by Home and AI Leadership.

Lead with what was delivered and what changed. Describe scope with precision, without
turning every example into a list of things not claimed. Never invent ROI or rollout.
"""
from __future__ import annotations


def colleague_quotes(*, roles_only: bool = False) -> str:
    """Verbatim excerpts from the published recommendations, shared with Welcome."""
    people = ("<strong>Former Chief People Officer</strong>" if roles_only else
              "<strong>Marco Autorino</strong>Former Chief People Officer, MSX International")
    manager = ("<strong>My former direct manager</strong>" if roles_only else
               "<strong>Claes Sandros</strong>My former direct manager at Volvo Trucks")
    return f"""<figure><blockquote>“He listened, built trust and turned possible resistance into engagement.”</blockquote>
<figcaption>{people}</figcaption></figure>
<figure><blockquote>“Beyond his technical skills, Jair is an inspiring leader who fosters teamwork, encourages curiosity, and empowers those around him to grow.”</blockquote>
<figcaption>{manager}</figcaption></figure>"""


def home_evidence() -> str:
    """Four compact case links to the corresponding leadership chapters."""
    return '''<section class="section white" id="leadership-in-practice" data-analytics-section="home-operating-evidence"><div class="container">
<div class="head"><div><p class="eyebrow">Leadership in practice</p><h2>Decisions we made together</h2></div></div>
<div class="home-evidence-grid">
<article class="card"><a class="home-evidence-card-link" href="?page=impact&amp;chapter=customer-interview-analyzer" target="_self" data-hq-event="home_evidence_customer_interviews"><span class="org">01 · GenAI product development</span><h3>What can a product owner trust?</h3><p>I led a prototype that translated and summarised customer interviews. We tested the results across languages to see where product owners still needed to check the original recording.</p><span class="home-evidence-card-cta">How we tested the prototype →</span></a></article>
<article class="card"><a class="home-evidence-card-link" href="?page=impact&amp;chapter=ai-portfolio-decisions" target="_self" data-hq-event="home_evidence_portfolio"><span class="org">02 · Portfolio decisions</span><h3>Who owns delivery?</h3><p>My colleagues wanted to know which decisions would stay local. I set common criteria for comparing AI proposals, while business teams kept responsibility for delivery.</p><span class="home-evidence-card-cta">How we shared responsibility →</span></a></article>
<article class="card"><a class="home-evidence-card-link" href="?page=impact&amp;chapter=ai-adoption-learning" target="_self" data-hq-event="home_evidence_learning"><span class="org">03 · Workforce enablement</span><h3>How do teams learn to use AI?</h3><p>Across 100+ practical sessions, colleagues tried AI on familiar tasks and checked what it missed. Their own experience gave them a way to judge the result.</p><span class="home-evidence-card-cta">Inside the workshops →</span></a></article>
<article class="card"><a class="home-evidence-card-link" href="?page=impact&amp;chapter=operational-governance" target="_self" data-hq-event="home_evidence_operations"><span class="org">04 · Operating accountability</span><h3>How much can the service take on?</h3><p>I worked with platform specialists to weigh new requests against cost, available capacity and the needs of 4,000+ existing users.</p><span class="home-evidence-card-cta">How we weighed requests →</span></a></article>
</div></div></section>'''


def impact_evidence() -> str:
    """Render five selected cases with optional, bounded operating detail.

    The deep dives clarify how work was approached. Reconstructed decisions
    must be explicitly identified as illustrative, not past employer outcomes.
    Browser-native <details> works without extra scripts, sign-in or reruns.
    """
    cases = case_cards()
    return f'''<section class="section paper" id="operating-evidence" data-analytics-section="leadership-operating-evidence"><div class="container">
<div class="head" style="display:block;max-width:940px;margin-bottom:32px"><p class="eyebrow">Selected work</p><h2>Five examples of leadership in practice</h2><p style="margin:17px 0 0;max-width:890px">Each example explains what the team needed, which decisions I took responsibility for and what we learned together. I’ve kept some client and project details confidential.</p>
<div class="evidence-context-links" role="navigation" aria-label="Find operating evidence by mandate"><span>Choose an example</span><a href="#customer-interview-analyzer" data-hq-event="impact_evidence_nav_product">AI product delivery</a><a href="#ai-portfolio-decisions" data-hq-event="impact_evidence_nav_portfolio">Portfolio decisions</a><a href="#ai-adoption-learning" target="_self">Practical AI learning</a><a href="#operational-governance" data-hq-event="impact_evidence_nav_operations">Analytics leadership</a><a href="#client-engagement-delivery" target="_self" data-hq-event="impact_evidence_nav_client_delivery">Client delivery</a></div></div>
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
<h2 id="additional-usecases-title">Other questions teams have brought to me.</h2>
<p>My role varied by project. Sometimes I led delivery. In other cases I helped colleagues define requirements, choose priorities or plan how a team would use the result.</p></p>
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
<p><strong>The problem.</strong> Product teams spent up to two hours interviewing a customer and could spend as long again reviewing the recording. They needed a quicker way to find the comments that mattered for a product decision.</p>
<p><strong>What we tested.</strong> I led a working GenAI prototype with business and technical colleagues. It transcribed and translated interviews, grouped feedback by theme and drafted a summary. We tested the workflow across languages and checked the quality of the summaries.</p>
<p><strong>The decision.</strong> We kept human review in the process. The prototype could organise the material, but the product owner still needed to check the customer’s meaning before using a finding.</p>
<details class="evidence-deep-dive" data-evidence-case="customer-interview-analyzer"><summary data-hq-event="impact_case_analyzer_toggle">How the prototype was evaluated</summary><div class="evidence-deep-dive-body">
<p><strong>What I measured.</strong> I compared how long it took to produce a draft summary after an interview with the time needed for manual transcription and summarising. The prototype produced a draft faster. A person still had to check it against the recording.</p>
<p><strong>What the team checked.</strong> Developers and IT colleagues worked with me on transcription, translation, cost and technical dependencies. Product teams helped define what they needed to see in the output.</p>
<p><strong>What we handed over.</strong> We demonstrated the workflow from recording to reviewed feedback. I handed the tested prototype to the delivery team. We identified what wider use would require, including an owner, a review process and ongoing support.</p>
</div></details>{case_related('customer-interview-analyzer', 'people', 'ai-data-governance')}</article>''',
        'ai-portfolio-decisions': f'''<article class="card" id="ai-portfolio-decisions"><span class="org">02 · AI portfolio management</span><h3>Which decisions belong to the business?</h3>
<p>At MSX, I brought 80+ AI opportunities into one portfolio. Some colleagues were concerned about losing control of local priorities. I consulted leaders across regions and functions and set common review criteria. Business teams kept responsibility for delivery.</p>
<details class="evidence-deep-dive" data-evidence-case="ai-portfolio-decisions"><summary data-hq-event="impact_case_portfolio_toggle">The decision behind the portfolio approach</summary><div class="evidence-deep-dive-body">
<p><strong>My decision.</strong> I separated how we assessed an idea from who would deliver it. I was accountable for the portfolio assessment and led requirements, design and development for selected initiatives.</p>
<p><strong>What we checked.</strong> Alongside expected value, we examined feasibility, data readiness, risk, reuse, delivery dependencies and the people available. An idea could look valuable while the team still lacked the data or resources to test it.</p>
<p><strong>What changed.</strong> Leaders could compare proposals using the same questions and decide whether to test, pause or expand them. I adapted the roadmap as local needs changed.</p>
</div></details>{case_related('ai-portfolio-decisions', 'msx', 'ai-data-governance')}</article>''',
        'ai-adoption-learning': f'''<article class="card" id="ai-adoption-learning"><span class="org">03 · AI literacy and adoption</span><h3>How do colleagues learn to judge an AI answer?</h3>
<p>At Volvo, I led 100+ practical AI learning sessions. Colleagues worked on tasks they knew well enough to question an answer. I developed prompt engineering materials so they could continue practising after the sessions.</p>
<details class="evidence-deep-dive" data-evidence-case="ai-adoption-learning"><summary data-hq-event="impact_case_learning_toggle">How we practised and what I measured</summary><div class="evidence-deep-dive-body">
<p><strong>In the room.</strong> I worked with international teams on exercises drawn from everyday tasks. People could explain what a useful result looked like and where they would need to check the output themselves.</p>
<p><strong>What I learned.</strong> The person who knows the task can often spot a missing detail that a convincing answer hides. That’s why I make room for colleagues to challenge the output.</p>
<p><strong>Measurement.</strong> I tracked sessions delivered. To assess a lasting change in practice, I would follow up with teams on how they use and check the results in their own work.</p>
</div></details>{case_related('ai-adoption-learning', 'volvo-group', 'people')}</article>''',
        'operational-governance': f'''<article class="card" id="operational-governance"><span class="org">04 · Volvo Trucks</span><h3>Could we take on another analytics request?</h3>
<p>At Volvo Trucks, I managed Power BI Premium capacity serving more than 4,000 people. Business teams wanted new analysis across warranty, sales and aftermarket. I had to weigh each request against the needs of people already relying on the service.</p>
<details class="evidence-deep-dive" data-evidence-case="operational-governance"><summary data-hq-event="impact_case_operations_toggle">How I set priorities and led delivery</summary><div class="evidence-deep-dive-body">
<p><strong>Start with the decision.</strong> In warranty, business managers needed to identify recurring failures. In aftermarket, they needed to understand dealer performance and demand for service. I worked with them to define the question before agreeing on the data we needed.</p>
<p><strong>Check the cost to existing users.</strong> I decided to assess new workloads against available capacity, cost and the effect on current users. Platform specialists helped me judge what the service could support. I was accountable for both the business and technical sides of that decision.</p>
<p><strong>Check the answer.</strong> With engineering leads and Digital &amp; IT colleagues, I led analytics work using Databricks and Power BI. We tested the analysis with the business teams against the question they had raised. That gave us a practical way to judge whether the work was useful.</p>
</div></details>{case_related('operational-governance', 'volvo', 'volvo-manager', 'ai-data-governance')}</article>''',
        'client-engagement-delivery': f'''<article class="card evidence-featured-case" id="client-engagement-delivery" style="margin-top:18px"><span class="org">05 · Client engagement &amp; delivery accountability · IBM</span><h3>What could we commit to a client?</h3>
<p>At IBM, I was responsible for scope, costs, schedules and contractual deliverables. When a migration involved several teams, I had to make sure each team had the people it needed and that the client knew which dependencies could affect delivery.</p>
<details class="evidence-deep-dive" data-evidence-case="client-engagement-delivery"><summary data-hq-event="impact_case_client_delivery_toggle">How I managed delivery</summary><div class="evidence-deep-dive-body">
<p><strong>Planning a migration.</strong> As a data centre migration wave manager, I allocated resources and kept a record of risks, assumptions, issues and dependencies. I coordinated technical teams and subcontractors against the agreed schedule.</p>
<p><strong>Keeping the client informed.</strong> I reviewed delivery risks, managed changes to scope and reported progress directly to the client. I carried those habits into IBM Cloud and Watson engagements.</p>
</div></details>{case_related('client-engagement-delivery', 'ibm', 'people')}</article>''',
    }
