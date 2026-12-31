from __future__ import annotations

import html

from site_components import nav, footer, opportunity
from site_media import (
    eitca_eu_banner,
    openai_ai_leadership,
    databricks_genai_fundamentals_badge,
    hbr_business_savvy_diploma,
    microsoft_leadership_innovation_diploma,
    credly_cognitive_practitioner,
    credly_ai_agents_rag_langchain,
    credly_genai_product_managers,
    credly_genai_foundation_models,
    credly_data_privacy,
    credly_design_thinking_cocreator,
    credly_azure_ai,
    credly_azure_data,
)

HBR_BUSINESS_SAVVY_URL = "https://www.coursera.org/specializations/strengthen-your-business-savvy"
HBR_CERTIFICATE_VERIFY_URL = "https://www.coursera.org/verify/specialization/QUZPN3MKKUAY"
HBR_CERTIFICATE_ID = "QUZPN3MKKUAY"
LINKEDIN_CERTIFICATIONS = "https://www.linkedin.com/in/jairribeiro/details/certifications/"
OPENAI_AI_LEADERSHIP_URL = (
    "https://oaiacademy.credential.net/855a1e37-b0d2-4e7d-aed6-ae9a839c6de0?"
    "key=9532428a326b32d3b088f47b34479eac"
    "60493830b1f3ce502097c2a10e237c2c"
)

EU_ROUND_EMBLEM = """<svg class="eu-round-emblem" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
<circle cx="32" cy="32" r="31" fill="#003399"/>
<g fill="#ffcc00" font-size="8" font-family="Arial, sans-serif" text-anchor="middle" dominant-baseline="middle">
<text x="32" y="9">★</text><text x="43.5" y="12">★</text><text x="52" y="20">★</text><text x="55" y="32">★</text>
<text x="52" y="44">★</text><text x="43.5" y="52">★</text><text x="32" y="55">★</text><text x="20.5" y="52">★</text>
<text x="12" y="44">★</text><text x="9" y="32">★</text><text x="12" y="20">★</text><text x="20.5" y="12">★</text>
</g></svg>"""

FLAGSHIP = [
    {
        "signal": "AI strategy",
        "title": "Generative AI for Executives and Business Leaders Specialization",
        "issuer": "IBM",
        "date": "Oct 2025",
        "credential": "X5XFLRL8YQ9K",
        "verify_url": "https://www.coursera.org/account/accomplishments/specialization/X5XFLRL8YQ9K",
        "program_url": "https://www.coursera.org/specializations/generative-ai-for-executives-and-business-leaders",
        "copy": "Connects GenAI use cases with business strategy, governance, compliance, feasibility and value at executive level.",
    },
    {
        "signal": "Responsible AI",
        "title": "Responsible Generative AI",
        "issuer": "University of Michigan",
        "date": "May 2025",
        "credential": "G7A2NUZLL0YJ",
        "verify_url": "https://www.coursera.org/account/accomplishments/specialization/G7A2NUZLL0YJ",
        "program_url": "https://www.coursera.org/specializations/responsible-generative-ai",
        "copy": "Covers responsible development, assessment, adoption and governance of generative AI, including policy, regulation, trust and organizational accountability.",
    },
    {
        "signal": "Explainability & trust",
        "title": "Explainable AI (XAI)",
        "issuer": "Duke University",
        "date": "May 2025",
        "credential": "Y6M3FVJWGQ9R",
        "verify_url": "https://www.coursera.org/account/accomplishments/records/Y6M3FVJWGQ9R",
        "program_url": "",
        "copy": "Adds formal grounding in explainability, transparency and evidence—important when AI decisions need to be understood, challenged and governed.",
    },
    {
        "signal": "AI leadership & adoption",
        "title": "AI for Organizational Leaders",
        "issuer": "Microsoft + LinkedIn",
        "date": "Mar 2025",
        "credential": "",
        "verify_url": "https://www.linkedin.com/learning/certificates/94a24a7c132173b60320b2283bd9ac8a3aa66e4218af40c4d2bb2d4ad4df3e43",
        "program_url": "https://www.linkedin.com/learning/paths/ai-for-organizational-leaders-by-microsoft-and-linkedin",
        "copy": "Reinforces the leadership choices behind AI adoption: business strategy, Responsible AI, organization-wide capability and long-term value.",
    },
    {
        "signal": "Executive AI leadership",
        "title": "Generative AI for Leaders",
        "grid_hidden": True,
        "issuer": "Vanderbilt University",
        "date": "May 2025",
        "credential": "EDHXM2H7DJP5",
        "verify_url": "https://www.coursera.org/account/accomplishments/records/EDHXM2H7DJP5",
        "program_url": "",
        "copy": "Focuses on leadership choices around generative AI, helping connect emerging capabilities with business priorities, organizational readiness and responsible adoption.",
    },
    {
        "signal": "Agentic AI leadership",
        "title": "Agentic AI and AI Agents: A Primer for Leaders",
        "issuer": "Vanderbilt University",
        "date": "May 2025",
        "credential": "YAMOO2UIDDPN",
        "verify_url": "https://www.coursera.org/account/accomplishments/records/YAMOO2UIDDPN",
        "program_url": "https://www.coursera.org/learn/agentic-ai",
        "copy": "Builds leadership-level understanding of how AI agents work and where agentic patterns can support decisions, automation and human-in-the-loop workflows.",
    },
    {
        "signal": "Current technical fluency",
        "title": "Fundamentals of Building AI Agents",
        "issuer": "IBM",
        "date": "May 2026",
        "credential": "VXKY3NPDNMW6",
        "verify_url": "https://www.coursera.org/account/accomplishments/records/VXKY3NPDNMW6",
        "program_url": "https://www.coursera.org/learn/fundamentals-of-building-ai-agents",
        "copy": "Adds practical fluency in agent reasoning and task execution, supporting informed discussion of agent architectures and delivery choices.",
    },
    {
        "signal": "AI product judgment",
        "title": "Generative AI for Product Managers",
        "issuer": "SkillUp EdTech",
        "date": "May 2025",
        "credential": "G2UB5ZRCAEBU",
        "verify_url": "https://www.coursera.org/account/accomplishments/records/G2UB5ZRCAEBU",
        "program_url": "",
        "copy": "Strengthens product-level judgment around where generative AI creates value, how use cases are framed and how AI capabilities translate into usable products and services.",
    },
    {
        "signal": "Data platforms",
        "title": "Azure Databricks Platform Architect · Academy Accreditation",
        "issuer": "Databricks",
        "date": "Apr 2025",
        "credential": "141535340",
        "verify_url": "https://credentials.databricks.com/d1419d4d-9224-4749-81f7-948aee58d4c5",
        "program_url": "",
        "copy": "Strengthens architecture-level understanding of enterprise data platforms, including platform administration, networking, security and cloud integrations.",
    },
    {
        "signal": "Leadership highlight · Microsoft",
        "title": "Microsoft Leadership and Innovation Professional Certificate",
        "issuer": "Microsoft",
        "date": "Oct 2026",
        "credential": "49J7ASIMWWFA",
        "verify_url": "https://www.coursera.org/account/accomplishments/professional-cert/49J7ASIMWWFA",
        "alternate_verify_url": "https://www.coursera.org/account/accomplishments/specialization/49J7ASIMWWFA",
        "program_url": "https://www.coursera.org/professional-certificates/microsoft-leadership-and-innovation",
        "copy": "Strengthens disciplined leadership judgment, responsible AI-supported decision-making, execution, influence and the ability to translate innovation into measurable results.",
        "featured": True,
    },
]

CREDLY_PROFILE = "https://www.credly.com/users/jair-pinto-ribeiro/"
ACCREDIBLE_WALLET = "https://www.credential.net/profile/jairribeiro188506/wallet"

CREDLY_BADGES = [
    {
        "signal": "AI continuity",
        "title": "Cognitive Practitioner",
        "issuer": "IBM",
        "date": "Sep 2017",
        "image": credly_cognitive_practitioner,
        "url": "https://www.credly.com/badges/72167c2a-2db9-4c64-a3a8-b574b5236126/public_url",
        "copy": "Evidence of applied AI capability from the IBM Watson and cognitive-computing era, adding continuity between earlier enterprise AI work and today’s generative and agentic AI landscape.",
    },
    {
        "signal": "RAG & orchestration",
        "title": "AI Agents Using RAG and LangChain",
        "issuer": "Coursera · authorized by IBM",
        "date": "Jun 2025",
        "image": credly_ai_agents_rag_langchain,
        "url": "https://www.credly.com/badges/064f7390-5871-43c5-9886-99e7ec3faf24/public_url",
        "copy": "Working context around RAG, retrieval, LangChain and agent workflows for stronger architecture and delivery conversations.",
    },
    {
        "signal": "AI product & value",
        "title": "Generative AI for Product Managers Specialization",
        "issuer": "Coursera · authorized by IBM",
        "date": "Jun 2025",
        "image": credly_genai_product_managers,
        "url": "https://www.credly.com/badges/942f3f3d-bdb2-4efa-8076-3a05f9f7ffd2/public_url",
        "copy": "Connects generative AI with product concepts, roadmaps and lifecycle decisions, linking capability with usable business value.",
    },
    {
        "signal": "Foundation models",
        "title": "Generative AI: Foundation Models and Platforms",
        "issuer": "Coursera · authorized by IBM",
        "date": "Jun 2025",
        "image": credly_genai_foundation_models,
        "url": "https://www.credly.com/badges/b352e372-743f-409a-93ff-b9b5c9d470ff/public_url",
        "copy": "Model- and platform-level context for decisions involving foundation models, pretrained capabilities and enterprise GenAI platforms.",
    },
    {
        "signal": "Privacy & trust",
        "title": "Data Privacy Fundamentals",
        "issuer": "IBM",
        "date": "Dec 2017",
        "image": credly_data_privacy,
        "url": "https://www.credly.com/badges/795e1e65-e8af-44c8-9ed6-2f285e81e7e8/public_url",
        "copy": "An established privacy and ethics foundation behind later Responsible AI work, including the implications of collecting, using and sharing data.",
    },
    {
        "signal": "Human-centered adoption",
        "title": "Enterprise Design Thinking Co-Creator",
        "issuer": "IBM",
        "date": "Nov 2017",
        "image": credly_design_thinking_cocreator,
        "url": "https://www.credly.com/badges/0c166467-7348-42e0-a377-a00f46f0998c/public_url",
        "copy": "Supports co-creation, facilitation and user-centered problem framing—useful when new AI capability must translate into adopted ways of working.",
    },
    {
        "signal": "Cloud AI",
        "title": "Microsoft Certified: Azure AI Fundamentals",
        "issuer": "Microsoft",
        "date": "Jun 2021",
        "image": credly_azure_ai,
        "url": "https://www.credly.com/badges/7d987d1e-e06f-4248-91a4-9544c8549c11/public_url",
        "copy": "Verified foundational knowledge of AI, machine learning and related Azure services for cloud-platform discussions.",
    },
    {
        "signal": "Cloud data",
        "title": "Microsoft Certified: Azure Data Fundamentals",
        "grid_hidden": True,
        "issuer": "Microsoft",
        "date": "Jul 2021",
        "image": credly_azure_data,
        "url": "https://www.credly.com/badges/7b796e8b-50a1-4602-abde-73f9b5752ac8/public_url",
        "copy": "Verified grounding in core data concepts and Azure data services, complementing broader data-platform and analytics leadership.",
    },
]

ACCREDIBLE_BADGES = [
    {
        "signal": "GenAI platform fluency",
        "title": "Academy Accreditation - Generative AI Fundamentals",
        "issuer": "Databricks Academy",
        "date": "Apr 2025",
        "image": databricks_genai_fundamentals_badge,
        "url": "https://www.credential.net/debbdbb9-df3f-46d8-a218-4f5f73288dae",
        "verify_label": "Verify on Accredible ↗",
        "copy": "Adds Databricks-specific grounding in generative AI concepts, complementing broader foundation-model knowledge with platform context relevant to enterprise data and AI decisions.",
    },
]

EITCA_COMPONENTS = [
    "Google Vision API",
    "Google Cloud Machine Learning",
    "TensorFlow Fundamentals",
    "Machine Learning with Python",
    "Deep Learning with TensorFlow",
    "Deep Learning with Python, TensorFlow and Keras",
    "Deep Learning with Python and PyTorch",
    "Advanced Deep Learning",
    "Advanced Reinforcement Learning",
    "Google Cloud Platform",
    "Python Programming Fundamentals",
    "TensorFlow Quantum Machine Learning",
]

PATHWAYS = [
    (
        "Enterprise AI leadership",
        "Strategy, adoption and organizational judgment.",
        [
            "Strengthen Your Business Savvy Specialization · Harvard Business Review · 2026",
            "Microsoft Leadership and Innovation Professional Certificate · Microsoft · 2026",
            "Generative AI for Executives & Business Leaders · IBM · 2025",
            "AI for Organizational Leaders · Microsoft + LinkedIn · 2025",
            "Generative AI for Leaders · Vanderbilt University · 2025",
            "GenAI for Executives & Business Leaders: An Introduction · IBM · 2024",
            "AI For Everyone · DeepLearning.AI · 2019",
        ],
    ),
    (
        "Responsible AI & trust",
        "Governance, explainability and ethics as operating questions.",
        [
            "Responsible Generative AI · University of Michigan · 2025",
            "Explainable AI (XAI) · Duke University · 2025",
            "Data Science Ethics · University of Michigan · 2020",
            "Ethics in AI and Big Data · The Linux Foundation · 2020",
        ],
    ),
    (
        "Technical & platform fluency",
        "Technical depth for stronger architecture and engineering conversations.",
        [
            "EITCA/AI Artificial Intelligence Academy · 24 ECTS · 12 component certifications · 2025",
            "Azure Databricks Platform Architect · Databricks · 2025",
            "Fundamentals of Building AI Agents · IBM · 2026",
            "Microsoft Certified: Azure AI Fundamentals · 2021",
            "Microsoft Certified: Azure Data Fundamentals · 2021",
            "Introduction to Machine Learning · Duke University · 2021",
        ],
    ),
    (
        "Product, data & execution",
        "Product judgment, data management and translating AI into usable capability.",
        [
            "Data Integration, Data Storage, & Data Migration · SkillUp · 2026",
            "Generative AI for Product Managers · IBM / SkillUp · 2025",
            "IBM Product Management pathway · 4-course sequence · 2025",
            "Executive Data Science Specialization · Johns Hopkins University · 2020",
            "IBM Design Thinking Co-Creator · IBM · 2017",
        ],
    ),
]

FOUNDATION_TIMELINE = [
    (
        "2024–2026",
        "Agentic and generative AI",
        "AI agents, GenAI strategy, Responsible GenAI, product applications and data-management refreshers keep the learning record close to current enterprise AI practice.",
    ),
    (
        "2020–2023",
        "Governance, data and cloud",
        "AI ethics, executive data science, Azure AI/Data/Cloud fundamentals, predictive analytics and digital leadership strengthened the bridge between technology choices and enterprise accountability.",
    ),
    (
        "2017–2019",
        "AI delivery foundations",
        "IBM Watson, data platforms, chatbots, design thinking, machine-learning project structure and business-facing AI study supported the move from enterprise technology into AI roles.",
    ),
    (
        "2016",
        "Leadership foundation",
        "International Leadership and Organizational Behavior at Università Bocconi added formal study of leadership and organizational behavior to an already international technology career.",
    ),
]



def _latest_hbr_achievement() -> str:
    """Verified HBR specialization, presented with its issued certificate when available."""
    courses = (
        ("01", "Think Like a Leader", "Business models, financial health and sound decisions"),
        ("02", "Act Strategically", "Strategic plans and disciplined execution"),
        ("03", "Master Financial Fundamentals", "Budgeting, investment decisions and financial analysis"),
        ("04", "Lead with Technology and AI", "Responsible generative AI, data and digital leadership"),
    )
    course_cards = "".join(
        '<div class="hbr-course">'
        f'<span>{html.escape(number)}</span>'
        f'<strong>{html.escape(title)}</strong>'
        f'<p>{html.escape(summary)}</p>'
        '</div>'
        for number, title, summary in courses
    )
    certificate_art = (
        '<a class="hbr-issued-certificate-image" href="'
        f'{html.escape(HBR_CERTIFICATE_VERIFY_URL, quote=True)}" '
        'target="_blank" rel="noopener" data-hq-event="hbr_certificate_image_verify" '
        'aria-label="View and verify the Harvard Business Review specialization certificate">'
        f'<img src="{hbr_business_savvy_diploma}" '
        'alt="Coursera Specialization Certificate issued by Harvard Business Review to '
        'Jair Pinto Ribeiro on October 28, 2026, for completing Strengthen Your Business Savvy" '
        'width="2400" height="1855" loading="lazy" decoding="async">'
        '</a>'
        if hbr_business_savvy_diploma else
        '<a class="hbr-issued-certificate-pending" href="'
        f'{html.escape(HBR_CERTIFICATE_VERIFY_URL, quote=True)}" '
        'target="_blank" rel="noopener" data-hq-event="hbr_certificate_verify_fallback">'
        '<strong>Issued specialization certificate</strong>'
        '<span>Harvard Business Review · October 28, 2026 · View verified certificate ↗</span></a>'
    )
    return (
        '<section class="section hbr-latest-section" id="latest-credential" '
        'data-analytics-section="certifications-latest-hbr">'
        '<div class="container">'
        '<div class="hbr-latest-overline">'
        '<span>Latest verified achievement</span><span>October 28, 2026 · Four-course specialization</span>'
        '</div>'
        '<article class="hbr-latest">'
        '<div class="hbr-latest-main">'
        '<span class="hbr-latest-issuer">Harvard Business Review <i aria-hidden="true"></i> Coursera</span>'
        '<h2>Strengthen Your Business Savvy <em>Specialization</em></h2>'
        '<p class="hbr-latest-lead">Business leadership requires more than knowing what technology can do. '
        'It calls for clear decisions about strategy, financial trade-offs, investment and where AI can create real value.</p>'
        '<p class="hbr-latest-context">This completed specialization brings together business strategy, '
        'financial fundamentals, critical decision-making and responsible use of generative AI. '
        'It builds on my enterprise AI and Data experience with greater focus on business outcomes.</p>'
        '<div class="hbr-verified-details">'
        '<div><span>Completed by</span><strong>Jair Pinto Ribeiro</strong></div>'
        '<div><span>Completion date</span><strong>October 28, 2026</strong></div>'
        '<div><span>Indicative study workload</span><strong>~1 month · 10 hours/week</strong></div>'
        '<div><span>Verified credential</span><strong>Coursera · QUZPN3MKKUAY</strong></div>'
        '</div>'
        '<p class="hbr-verified-note">Coursera confirms successful completion of this '
        'Harvard Business Review specialization on a verified learner account. '
        'All four constituent course certificates were completed. '
        'The study workload is the program estimate, not a record of hours personally logged.</p>'
        '<div class="hbr-latest-actions">'
        f'<a class="btn dark" href="{html.escape(HBR_CERTIFICATE_VERIFY_URL, quote=True)}" '
        'target="_blank" rel="noopener" data-hq-event="hbr_latest_verify">Verify issued certificate ↗</a>'
        f'<a class="btn ghost" href="{html.escape(HBR_BUSINESS_SAVVY_URL, quote=True)}" '
        'target="_blank" rel="noopener" data-hq-event="hbr_latest_program">Explore the four-course program ↗</a>'
        '</div>'
        '</div>'
        '<div class="hbr-latest-side">'
        '<p class="hbr-latest-side-label">Issued certificate · Click to verify</p>'
        f'{certificate_art}'
        '<p class="hbr-certificate-caption">Certificate awarded October 28, 2026 '
        'by Harvard Business Review through Coursera. '
        'The image is displayed at its original aspect ratio without cropping.</p>'
        '</div>'
        '<div class="hbr-latest-courses">'
        '<p class="hbr-latest-side-label">Course certificates completed · Four of four</p>'
        f'<div class="hbr-course-grid">{course_cards}</div>'
        '</div>'
        '</article>'
        '</div></section>'
    )


def _credential_card(item: dict[str, str]) -> str:
    program_link = (
        f'<a href="{html.escape(item["program_url"], quote=True)}" target="_blank" rel="noopener">Program scope ↗</a>'
        if item.get("program_url")
        else ""
    )
    details = (
        f'<details class="cert-details"><summary>Credential ID</summary>'
        f'<span>{html.escape(item["credential"])}</span></details>'
        if item.get("credential")
        else ""
    )
    return (
        '<article class="cert-card">'
        '<div class="cert-card-head">'
        f'<span class="cert-kicker">{html.escape(item["signal"])}</span>'
        f'<span class="cert-date">{html.escape(item["date"])}</span>'
        "</div>"
        f'<h3>{html.escape(item["title"])}</h3>'
        f'<div class="cert-issuer">{html.escape(item["issuer"])}</div>'
        f'<p>{html.escape(item["copy"])}</p>'
        '<div class="cert-links">'
        f'<a class="cert-verify" href="{html.escape(item["verify_url"], quote=True)}" target="_blank" rel="noopener">Verify credential ↗</a>'
        f'{program_link}'
        "</div>"
        f'{details}'
        "</article>"
    )


def _leadership_credential(item: dict[str, str]) -> str:
    return (
        '<article class="leadership-cert-highlight">'
        '<div class="leadership-cert-main">'
        f'<span class="leadership-cert-kicker">{html.escape(item["signal"])}</span>'
        f'<h3>{html.escape(item["title"])}</h3>'
        f'<div class="leadership-cert-issuer">{html.escape(item["issuer"])} · 4-course Professional Certificate · Intermediate · Updated Jun 2026 · completed {html.escape(item["date"])}</div>'
        '<p class="leadership-cert-lead">This credential is particularly aligned with my leadership profile because it sits at the intersection of judgment, AI-supported decision-making, execution and influence. The programme treats Microsoft Copilot as decision support—not a substitute for accountability—and connects prioritization, Responsible AI, change adoption and stakeholder leadership to measurable outcomes.</p>'
        '<div class="actions">'
        f'<a class="btn ghost" href="{html.escape(item["verify_url"], quote=True)}" target="_blank" rel="noopener">Verify Professional Certificate ↗</a>'
        f'<a class="btn ghost" href="{html.escape(item["alternate_verify_url"], quote=True)}" target="_blank" rel="noopener">View Specialization Diploma ↗</a>'
        f'<a class="btn ghost" href="{html.escape(item["program_url"], quote=True)}" target="_blank" rel="noopener">Programme scope ↗</a>'
        '</div>'
        f'<p class="leadership-cert-meta">Professional Certificate + Specialization diploma · Credential {html.escape(item["credential"])} · Microsoft · Coursera</p>'
        '</div>'
        '<div class="leadership-cert-side">'
        f'<a class="leadership-cert-diploma" href="{html.escape(item["alternate_verify_url"], quote=True)}" target="_blank" rel="noopener">'
        f'<img src="{microsoft_leadership_innovation_diploma}" alt="Microsoft Leadership and Innovation Specialization diploma" loading="lazy" decoding="async">'
        '<span><strong>Issued specialization diploma</strong>Microsoft Leadership and Innovation · 4 courses · Oct 2026</span>'
        '</a>'
        '<div class="leadership-cert-facts">'
        '<div><strong>Judgment</strong><span>Defensible decisions under ambiguity</span></div>'
        '<div><strong>AI-supported leadership</strong><span>Responsible Copilot use and critical interpretation</span></div>'
        '<div><strong>Execution</strong><span>Strategy and innovation into measurable results</span></div>'
        '<div><strong>Influence</strong><span>Feedback, negotiation and high-stakes communication</span></div>'
        '</div>'
        '</div>'
        '<div class="leadership-cert-depth">'
        '<section><span class="leadership-cert-section-label">4-course scope</span><h4>Leadership from judgment to execution</h4><ul>'
        '<li>Leading with Foresight &amp; Impact</li>'
        '<li>Practical AI Use in Leadership</li>'
        '<li>Turning Ideas into Sustainable Results</li>'
        '<li>Influential Leadership</li>'
        '</ul></section>'
        '<section><span class="leadership-cert-section-label">Applied leadership work</span><h4>Practice, not only theory</h4><p><strong>Copilot-Supported Leadership Decision Review</strong> — frame an ambiguous challenge, evaluate AI-generated insight, apply Responsible AI principles and document defensible leadership rationale.</p><p><strong>Leadership Conversation Playbook</strong> — structure a performance or conflict conversation using feedback, negotiation and emotional intelligence.</p></section>'
        '<section><span class="leadership-cert-section-label">Leadership outcomes</span><h4>What this strengthens in real work</h4><ul>'
        '<li><strong>Prioritize under ambiguity</strong> — separate signal from noise and make defensible trade-offs.</li>'
        '<li><strong>Use AI without outsourcing judgment</strong> — challenge Copilot output while retaining human accountability.</li>'
        '<li><strong>Turn ideas into outcomes</strong> — connect innovation, execution, change adoption and measurable results.</li>'
        '<li><strong>Lead through influence</strong> — align stakeholders through feedback, negotiation and evidence-based communication.</li>'
        '</ul></section>'
        '<section><span class="leadership-cert-section-label">Selected skills</span><h4>Relevant to enterprise AI leadership</h4><div class="leadership-cert-skills">'
        '<span>Strategic leadership</span><span>Decision making</span><span>Responsible AI</span><span>Microsoft Copilot</span><span>Strategic prioritization</span><span>Plan execution</span><span>Cross-functional collaboration</span><span>Organizational change</span><span>Accountability</span><span>Conflict management</span>'
        '</div></section>'
        '<div class="leadership-cert-relevance"><strong>Leadership relevance</strong><p>This complements the technical and governance credentials elsewhere in the portfolio with evidence of the human operating layer required to scale AI: judgment, accountability, cross-functional execution, change adoption and influence.</p></div>'
        '</div>'
        '</article>'
    )


def _credly_badge(item: dict[str, str]) -> str:
    verify_label = item.get("verify_label", "Verify on Credly ↗")
    return (
        '<article class="credly-card">'
        f'<a class="credly-art" href="{html.escape(item["url"], quote=True)}" target="_blank" rel="noopener">'
        f'<img src="{item["image"]}" alt="{html.escape(item["title"])} digital badge" loading="lazy" decoding="async"></a>'
        f'<span class="credly-signal">{html.escape(item["signal"])}</span>'
        f'<h3>{html.escape(item["title"])}</h3>'
        f'<div class="credly-meta"><strong>{html.escape(item["issuer"])}</strong><span>{html.escape(item["date"])}</span></div>'
        f'<p>{html.escape(item["copy"])}</p>'
        f'<a class="credly-verify" href="{html.escape(item["url"], quote=True)}" target="_blank" rel="noopener">{html.escape(verify_label)}</a>'
        '</article>'
    )


def _pathway(title: str, copy: str, items: list[str]) -> str:
    rows = "".join(f"<li>{html.escape(item)}</li>" for item in items)
    return (
        '<article class="cert-path">'
        f'<h3>{html.escape(title)}</h3><p>{html.escape(copy)}</p>'
        f'<ul>{rows}</ul>'
        "</article>"
    )


def _future_preparation() -> str:
    """Personal learning priorities supported by the credential record below."""
    return '''<section class="section white" id="preparing-for-the-future" aria-labelledby="future-preparation-title" data-analytics-section="certifications-future-preparation"><div class="container">
<div class="head"><div><p class="eyebrow">Continuous learning · Future skills</p><h2 id="future-preparation-title">How I’m preparing for the future.</h2></div><p>Keeping my experience relevant means developing the skills that help companies and their people adapt, make better decisions and perform in changing environments.</p></div>
<div class="twocol" style="margin-bottom:2rem"><div><p>Over two decades in technology have taught me that tools change faster than the responsibilities of leadership. From IBM Watson to enterprise AI and Data work at Volvo and MSX, I have had to keep learning while helping others make sense of new capabilities and apply them to real business problems.</p></div><div><p>My recent learning combines AI and technical fluency with business judgment, collaboration and the ability to lead through uncertainty. The aim is not to collect certificates, but to bring better questions, sounder decisions and more useful practices into the teams I work with.</p></div></div>
<div class="grid3 cert-signal-grid">
<article class="card"><span class="org">01 · AI literacy, automation &amp; data application</span><h3>Understand what the technology can do.</h3><p>I continue to study AI agents, generative AI and data platforms so I can work with technical teams, assess feasibility and help business teams use AI responsibly.</p><p class="muted"><strong>Learning:</strong> IBM AI agents, EITCA/AI and Databricks.</p></article>
<article class="card"><span class="org">02 · Analytical, systems &amp; creative thinking</span><h3>Work on the right problem.</h3><p>I want to get better at questioning assumptions, seeing dependencies and testing alternative approaches. My portfolio and prototype work has shown me why the problem and its operating context matter as much as the solution.</p><p class="muted"><strong>Learning:</strong> Executive Data Science, design thinking and AI product management.</p></article>
<article class="card"><span class="org">03 · Economic &amp; financial literacy</span><h3>Connect technology to business performance.</h3><p>I am deepening my understanding of financial trade-offs, investment choices and execution so AI decisions can be assessed against business priorities, costs and expected value.</p><p class="muted"><strong>Learning:</strong> Harvard Business Review — Strengthen Your Business Savvy.</p></article>
<article class="card"><span class="org">04 · Leadership, collaboration &amp; mentoring</span><h3>Help people work better together.</h3><p>I am developing how I listen, give feedback and lead through influence. My experience with AI literacy and Champions programmes informs my approach to helping colleagues build confidence and exercise their own judgment.</p><p class="muted"><strong>Learning:</strong> Microsoft Leadership and Innovation; International Leadership and Organizational Behavior at Bocconi.</p></article>
<article class="card"><span class="org">05 · Agility, resilience &amp; lifelong learning</span><h3>Keep learning as conditions change.</h3><p>New tools, unfamiliar industries and changing business needs require me to revisit what I know, experiment within clear boundaries and learn from feedback. I want to help teams develop that same ability rather than rely on a fixed playbook.</p><p class="muted"><strong>Learning:</strong> Ongoing technical study, practical experimentation and leadership development.</p></article>
<article class="card"><span class="org">06 · Business ethics, governance &amp; risk</span><h3>Protect trust as capability grows.</h3><p>I continue to develop my understanding of responsible AI, explainability, privacy and risk. My goal is to help organizations make progress while keeping ownership, quality and human accountability clear.</p><p class="muted"><strong>Learning:</strong> Responsible Generative AI, Explainable AI and Data Privacy Fundamentals.</p></article>
</div>
<div class="actions"><a class="btn dark" href="?page=impact#operating-evidence" target="_self" data-hq-event="future_skills_operating_evidence">Explore my practical work →</a></div>
</div></section>'''


def _selected_learning() -> str:
    """A short route to verification and the relevant example of work."""
    focus = (
        ("49J7ASIMWWFA", "Leadership", "How do teams share decisions across regions?", "people", "How I lead"),
        ("G7A2NUZLL0YJ", "Responsible AI", "Where does a generated summary need human review?", "customer-interview-analyzer", "Customer interview prototype"),
        ("141535340", "Data platforms", "What does a new workload mean for existing users?", "operational-governance", "Analytics at Volvo Trucks"),
    )
    by_id = {item["credential"]: item for item in FLAGSHIP if item.get("credential")}
    cards = []
    for key, label, question, chapter, link in focus:
        item = by_id.get(key)
        if not item:
            continue
        cards.append(
            f'<article class="card"><span class="org">{label}</span><h3>{question}</h3>'
            f'<p>{html.escape(item["title"])} · {html.escape(item["issuer"])} · {item["date"]}</p>'
            f'<a href="?page=impact&amp;chapter={chapter}" target="_self" data-hq-event="impact_learning_{chapter}">{link} →</a>'
            f'<a href="{html.escape(item["verify_url"], quote=True)}" target="_blank" rel="noopener">Verify credential ↗</a></article>'
        )
    return '<section class="section white learning-focus" data-analytics-section="learning-focus"><div class="container grid3">' + "".join(cards) + '</div></section>'


def certifications() -> str:
    leadership_credential = next(item for item in FLAGSHIP if item.get("featured"))
    flagship = "".join(_credential_card(item) for item in FLAGSHIP if not item.get("featured") and not item.get("grid_hidden"))
    digital_badges = "".join(_credly_badge(item) for item in [*ACCREDIBLE_BADGES, *CREDLY_BADGES] if not item.get("grid_hidden"))
    pathways = "".join(_pathway(title, copy, items) for title, copy, items in PATHWAYS)
    eitca = "".join(f"<li>{html.escape(item)}</li>" for item in EITCA_COMPONENTS)
    timeline = "".join(
        f'<div class="trow"><b>{html.escape(years)}</b><div><strong>{html.escape(title)}</strong>'
        f'<span>{html.escape(copy)}</span></div></div>'
        for years, title, copy in FOUNDATION_TIMELINE
    )

    return f'''{nav("certifications")}<main>
<section class="pagehero"><div class="container"><p class="eyebrow">About · Credentials</p><h1>Selected AI, data and leadership credentials.</h1><p>Three areas I keep studying, each paired with a question from my work. You can read the example or check the qualification directly.</p><div class="actions"><a class="btn ghost" href="{LINKEDIN_CERTIFICATIONS}" target="_blank" rel="noopener" data-hq-event="linkedin_certifications">LinkedIn credentials ↗</a></div></div></section>

<style>
.site .learning-focus{{padding-block:36px}}
.site .learning-focus .card{{display:flex;flex-direction:column;min-width:0}}
.site .learning-focus p{{flex:1;margin-bottom:16px;line-height:1.55}}
.site .learning-focus a,.site .learning-group>summary{{color:#88360f;font-weight:650;font-size:16px;line-height:1.45}}
.site .learning-focus a{{display:flex;align-items:center;min-height:44px;text-decoration:underline;text-underline-offset:4px}}
.site .learning-group{{background:#f6f1e9;border-block-start:1px solid #d5c6b5}}
.site .learning-group>summary{{cursor:pointer;padding:22px 0}}
.site .learning-group>summary:focus-visible,.site .learning-focus a:focus-visible{{outline:2px solid #943b11}}
</style>
{_selected_learning()}
<details class="learning-group"><summary class="container">Business and technical programmes, including HBR, Microsoft and EITCA</summary>
{_latest_hbr_achievement()}

<section class="section white"><div class="container"><div class="head"><div><p class="eyebrow">Coverage</p><h2>What the credential record covers.</h2></div><p>The selected record spans strategy and value, Responsible AI, adoption and operating models, and technical and data foundations.</p></div><div class="grid3 cert-signal-grid"><article class="card"><span class="org">01 · Strategy &amp; value</span><h3>From AI ambition to business priorities</h3><p>Executive AI study covers use-case selection, feasibility, investment choices, business value and the decisions needed to move from experimentation to scale.</p></article><article class="card"><span class="org">02 · Governance &amp; trust</span><h3>Responsible AI as an operating discipline</h3><p>Responsible AI, explainability and ethics credentials add depth in accountability, policy, risk, transparency and responsible deployment.</p></article><article class="card"><span class="org">03 · Adoption &amp; operating model</span><h3>AI embedded into how work gets done</h3><p>Leadership and agentic-AI learning supports capability building, human–AI collaboration, organizational adoption and the operating choices required for sustainable use.</p></article><article class="card"><span class="org">04 · Technical &amp; data fluency</span><h3>Architecture-level judgment without engineering positioning</h3><p>EITCA/AI, Databricks, Microsoft and agent-building credentials provide context for discussions on data, cloud, models, platforms, dependencies and technical trade-offs.</p></article></div></div></section>

<section class="section navy eitca-feature"><div class="container"><div class="eitca-banner"><img src="{eitca_eu_banner}" alt="European Union flags outside a modern institutional building" loading="lazy" decoding="async"></div><div class="eitca-top"><div><p class="eyebrow">Featured technical foundation</p><h2>EITCA/AI Artificial Intelligence Academy</h2><p class="eitca-lead">A <strong>24 ECTS</strong> European AI certification programme spanning <strong>12 component certifications</strong> across machine learning, deep learning, Python, cloud platforms and applied AI technologies.</p></div><div class="eitca-facts"><div><strong>24 ECTS</strong><span>Structured AI curriculum</span></div><div><strong>12</strong><span>Component certifications</span></div><div><strong>2025</strong><span>Credential awarded</span></div></div></div><div class="eitca-body"><div><h3>Scope and relevance</h3><p>EITCA/AI adds structured technical breadth across machine learning, deep learning, Python and cloud platforms. That background is useful when discussing model and data dependencies, architecture assumptions, platform choices, governance, scalability and cost with specialist teams.</p><p class="eitca-secondary">The credential supports business-facing work by providing technical context for decisions on platforms, delivery approaches, Responsible AI and adoption without positioning the role as specialist engineering.</p><div class="eitca-value-grid"><div><strong>Technical breadth</strong><span>AI, machine learning, deep learning, Python and cloud foundations.</span></div><div><strong>Decision quality</strong><span>Context for architecture, data, model and platform trade-offs.</span></div><div><strong>Leadership bridge</strong><span>Connects strategy, governance and adoption with technical delivery.</span></div></div><div class="actions"><a class="btn ghost" href="https://www.eitci.org/val.php?id=EITCA/AI/SLJ25004525&t=j5xq3TMD6GcHgrj9" target="_blank" rel="noopener">Verify credential ↗</a><a class="btn ghost" href="https://eitca.org/eitca-ai-artificial-intelligence-academy/" target="_blank" rel="noopener">Programme scope ↗</a></div><div class="eitca-meta-row">{EU_ROUND_EMBLEM}<div><span class="eitca-meta-label">European credential context</span><p class="eitca-id">Credential ID · EITCA/AI/SLJ25004525 · EITCA Academy</p></div></div></div><details class="cert-archive"><summary>View 12 component certifications</summary><ul>{eitca}</ul></details></div></div></section>

<section class="section soft"><div class="container"><div class="head"><div><p class="eyebrow">Recent credentials</p><h2>Current credentials across enterprise AI and leadership priorities.</h2></div><p>The Microsoft programme covers how leaders work with uncertainty and take responsibility for decisions supported by AI.</p></div>{_leadership_credential(leadership_credential)}<div class="cert-grid">{flagship}</div></div></section>



</details>
<details class="learning-group"><summary class="container">Verified digital badges and earlier qualifications</summary>
<section class="section credly-section"><div class="container"><div class="head"><div><p class="eyebrow">Verified digital badges</p><h2>Specific capability evidence, independently verifiable.</h2></div><div><p>I use these badges as supporting evidence beneath my broader AI &amp; Data leadership work. The OpenAI Academy AI Leadership badge is highlighted because its scope closely matches how I work across enterprise AI strategy, governance, roadmap and adoption.</p></div></div>

<article class="openai-badge-highlight"><div class="openai-badge-art"><a href="{OPENAI_AI_LEADERSHIP_URL}" target="_blank" rel="noopener" data-hq-event="openai_ai_leadership_badge"><img src="{openai_ai_leadership}" alt="OpenAI Academy AI Leadership artwork" loading="lazy" decoding="async"></a></div><div class="openai-badge-copy"><span class="openai-badge-kicker">Highlighted badge · OpenAI Academy</span><h3>AI Leadership</h3><p class="openai-badge-lead">This badge is especially aligned with how I lead enterprise AI: connecting initiatives to business priorities, establishing ownership and governance, shaping a roadmap, and planning for adoption. It reinforces the operating discipline behind my work—turning AI strategy into accountable decisions, coordinated execution and measurable business value.</p><div class="openai-badge-facts"><div><strong>Strategy</strong><span>Business priorities</span></div><div><strong>Governance</strong><span>Ownership &amp; accountability</span></div><div><strong>Roadmap</strong><span>From initiative to action</span></div><div><strong>Adoption</strong><span>Organizational execution</span></div></div><div class="actions"><a class="btn ghost" href="{OPENAI_AI_LEADERSHIP_URL}" target="_blank" rel="noopener" data-hq-event="openai_ai_leadership_verify">Verify issued badge ↗</a></div><p class="openai-badge-meta">OpenAI Academy badge · course completion and passing assessment · issued via Accredible</p></div></article>

<div class="credly-subhead"><div><span class="credly-subtitle">Additional selected badges</span><p>Curated across Credly and Accredible: agentic AI, GenAI product and platform judgment, privacy, human-centered adoption, and cloud/data foundations.</p></div><div class="actions"><a class="btn dark" href="{CREDLY_PROFILE}" target="_blank" rel="noopener" data-hq-event="credly_profile">Credly profile ↗</a><a class="btn dark" href="{ACCREDIBLE_WALLET}" target="_blank" rel="noopener" data-hq-event="accredible_wallet">Accredible wallet ↗</a></div></div><div class="credly-grid">{digital_badges}</div></div></section>

<section class="section white"><div class="container"><div class="head"><div><p class="eyebrow">Earlier and specialist credentials</p><h2>Broader learning across AI, data and leadership.</h2></div><p>Earlier and specialist credentials provide context behind the headline selections, spanning enterprise AI leadership, Responsible AI, data and cloud foundations, product thinking and analytics.</p></div><div class="cert-path-grid">{pathways}</div></div></section>

<section class="section soft"><div class="container twocol"><div><p class="eyebrow">Earlier learning</p><h2>A record that predates the current AI cycle.</h2><p class="muted">The sequence reflects a long progression from enterprise technology and data foundations through IBM Watson, AI ethics and cloud, to generative and agentic AI.</p><div class="actions"><a class="btn dark" href="?page=about" target="_self">Back to About →</a><a class="btn dark" href="{LINKEDIN_CERTIFICATIONS}" target="_blank" rel="noopener" data-hq-event="linkedin_certifications_bottom">Full credential record ↗</a></div></div><div class="timeline">{timeline}</div></div></section>

</details>
<details class="learning-group"><summary class="container">What I’m learning now</summary>
{_future_preparation()}
</details>
</main>{footer()}'''
