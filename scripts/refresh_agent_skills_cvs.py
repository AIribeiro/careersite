#!/usr/bin/env python3
"""Owner-approved 20 Dec 2026 complementary AI-agent skills PDF refresh.

Keep the existing public CV filenames and page counts. Make no changes to
employment, degrees, employers, dates, quantified results or underlying masters.
Idempotent: the agent capability text acts as the version marker.
"""
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LEAD = STATIC / "Jair_Ribeiro_CV.pdf"
PERSPECTIVE = STATIC / "Jair_Ribeiro_CV_Leadership_Perspective.pdf"


def replace_text_block(page, region, text, fontsize, fill=(1, 1, 1), lineheight=1.28):
    page.add_redact_annot(fitz.Rect(region), fill=fill)
    page.apply_redactions(images=0, graphics=0, text=0)
    remaining = page.insert_textbox(
        fitz.Rect(region), text, fontsize=fontsize, fontfile=FONT,
        fontname="AgentSkillsDejaVu", lineheight=lineheight, color=(.10, .12, .17),
        align=0,
    )
    if remaining < 0:
        raise ValueError(f"Complementary skills overflow region: {remaining}")


def update_leadership():
    doc = fitz.open(LEAD)
    existing = "\n".join(p.get_text() for p in doc)
    if "Agent Building & Multi-Agent Orchestration (Abacus.ai, Lovable)" in existing:
        return
    if len(doc) != 2 or not doc[0].search_for("CORE COMPETENCIES"):
        raise ValueError("Unrecognized approved Leadership CV source")
    new_text = (
        "AI Adoption & Workflow Change | Data & Analytics Leadership | "
        "Generative & Agentic AI | Agent Building & Multi-Agent Orchestration "
        "(Abacus.ai, Lovable) | Product & Portfolio Leadership | "
        "Executive Stakeholder Management"
    )
    replace_text_block(doc[0], (48, 260.1, 547.4, 286.1), new_text, 7.23)
    doc.set_metadata({**doc.metadata, "keywords":
        "Enterprise AI leadership; AI agent development; orchestration; Abacus.ai; Lovable"})
    target = LEAD.with_suffix(".update.pdf")
    doc.save(target, garbage=4, deflate=True, clean=True)
    doc.close()
    target.replace(LEAD)


def update_perspective():
    doc = fitz.open(PERSPECTIVE)
    existing = "\n".join(p.get_text() for p in doc)
    if "Abacus.ai" in existing:
        return
    if len(doc) != 5 or not doc[4].search_for("Generative & agentic AI"):
        raise ValueError("Unrecognized approved Perspective CV source")
    page = doc[4]
    pixel = page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).pixel(440,254)
    fill = tuple(v/255 for v in pixel[:3])
    replace_text_block(page, (346.8,247.0,436.5,259.8),
        "AI agent orchestration", 7.4, fill=fill, lineheight=1.0)
    page.insert_text((347,294), "Abacus.ai  |  Lovable  |  Azure OpenAI",
        fontfile=FONT, fontname="AgentSkillsDejaVu", fontsize=6.7,
        color=(.28,.25,.20))
    doc.set_metadata({**doc.metadata, "keywords":
        "Enterprise AI leadership; AI agent development; orchestration; Abacus.ai; Lovable"})
    target = PERSPECTIVE.with_suffix(".update.pdf")
    doc.save(target, garbage=4, deflate=True, clean=True)
    doc.close()
    target.replace(PERSPECTIVE)



def update_employer_leadership_evidence():
    """Complementary employer-leadership revision, distinct from professional hands-on agent development.

    Source: owner 20 Dec 2026 confirmation + previously published role evidence.
    Only these two existing statements change; keep all metrics, chronology
    and the original format. Markers make the operation repeat-safe.
    """
    leadership = fitz.open(LEAD)
    main = leadership[0]
    full_text = main.get_text()
    if "Directed the 80+ AI opportunity portfolio" not in full_text:
        if "Consolidated" not in full_text or "Customer Interview Analyzer" not in full_text:
            raise ValueError("Unexpected Leadership CV role source; manual review required")
        replace_text_block(
            main,
            (52.7,366.9,549.1,389.3),
            "• Directed the 80+ AI opportunity portfolio and led assessment, requirements and development work with business and engineering teams, using value, feasibility, readiness and risk criteria.",
            7.3,
            fill=(1,1,1),
        )
        replace_text_block(
            main,
            (52.7,461.9,549.1,483.6),
            "• Led and managed GenAI prototype requirements, development and testing with IT and developers, including a multilingual Customer Interview Analyzer reviewed by product owners.",
            7.3,
            fill=(1,1,1),
        )
        target=LEAD.with_suffix(".leadership-update.pdf")
        leadership.save(target,garbage=4,deflate=True,clean=True)
        leadership.close()
        target.replace(LEAD)
    else:
        leadership.close()

    perspective=fitz.open(PERSPECTIVE)
    page=perspective[1]
    if "Directed the 80+ AI opportunity portfolio" not in page.get_text():
        if "Consolidated 80+" not in page.get_text() or "Customer Interview Analyzer" not in page.get_text():
            raise ValueError("Unexpected Perspective CV role source; manual review required")
        beige=(245/255,242/255,236/255)
        replace_text_block(
            page,(225.9,184.0,565.0,225.9),
            "Directed the 80+ AI opportunity portfolio, leading assessment and development priorities with business and engineering teams; set criteria for value, feasibility, readiness and risk.",
            8.0,fill=beige,
        )
        replace_text_block(
            page,(225.9,389.7,565.0,418.5),
            "Led GenAI prototype work, managing requirements, development and testing with developers and IT, including a multilingual interview analyzer.",
            8.0,fill=beige,
        )
        target=PERSPECTIVE.with_suffix(".leadership-update.pdf")
        perspective.save(target,garbage=4,deflate=True,clean=True)
        perspective.close()
        target.replace(PERSPECTIVE)
    else:
        perspective.close()

def assert_updated(path, expected_pages):
    doc=fitz.open(path)
    if len(doc)!=expected_pages:
        raise ValueError(f"{path.name}: expected {expected_pages}, got {len(doc)}")
    text=" ".join(p.get_text() for p in doc)
    for term in ("Abacus.ai", "Lovable", "agent"):
        if term.lower() not in text.lower():
            raise ValueError(f"{path.name}: missing {term}")
    print(f"Verified {path.name} ({len(doc)} pages)")


if __name__=="__main__":
    update_leadership()
    update_perspective()
    update_employer_leadership_evidence()
    assert_updated(LEAD,2)
    assert_updated(PERSPECTIVE,5)
    assert_updated(STATIC/"Jair_Ribeiro_CV_ATS.pdf",4)
