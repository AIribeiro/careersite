"""A4 decision documents built from saved records, not simulated approvals."""
from io import BytesIO
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.enums import TA_LEFT
from work_value_followthrough import measurement,NOTICE

from work_value_currency import currency_of, amount_unit

def decision_pdf(kind,item,row,formal=None,*,state=None):
    p=row["plan"];c=p["context"];b=BytesIO();styles=getSampleStyleSheet()
    styles["Title"].textColor=colors.HexColor("#173149");styles["Heading2"].textColor=colors.HexColor("#173149")
    styles.add(ParagraphStyle(name="Note",fontName="Helvetica",fontSize=9,leading=13,textColor=colors.HexColor("#536779"),spaceAfter=8))
    def para(text,style="BodyText"):
        return Paragraph(escape(str(text)).replace("\n","<br/>"),styles[style])
    story=[para("AI DECISION STUDIO  /  WORK–VALUE LOOP","Note"),para(kind,"Title"),para(item["title"],"Heading2"),para("Assessment revision "+str(item["revision"])+" · Plan source revision "+str(row["source_revision"])+" · Plan revision "+str(row["revision"]),"Note"),para(NOTICE,"Note")]
    if row["source_revision"]!=item["revision"]:story.append(para("CAUTION: plan based on an older assessment revision.","Heading2"))
    def heading(t):story.append(para(t,"Heading2"))
    def line(t):story.append(para(t));story.append(Spacer(1,5))
    heading("Objective and recommendation")
    for k in ("objective","recommendation","basis","measure","decision"):line(k.capitalize()+": "+(c[k] or "Not established"))
    code=currency_of(c)
    line("Reporting currency: "+code+" · No currency conversion.")
    if c["estimates"]:
        heading("Modeled estimates — not actual benefits")
        for k,v in c["estimates"].items():line(k.replace("_"," ").capitalize()+": "+("Not established" if v is None else f"{v:,.2f} {amount_unit(k,code)}"))
    if kind=="Business case" and state is not None:
        heading("Recorded financial and operational assumptions")
        for k,v in state["calc"].items():line(k.capitalize()+": "+("Not established" if v=="" else str(v)))
        heading("Recorded operating alternatives and controls")
        for k,v in state["gates"][2]["fields"].items():
            if v:line(k+": "+v)
        line("Assumptions are self-reported. Compare the same eligible workload; verify realized benefits with Finance.")
    if kind=="Advisory discussion brief":
        heading("Questions for independent review");line("What remains uncertain in the comparison? Which assumptions and safeguards require independent evidence? What is the next authorized commitment?")
    if formal:
        heading("Retained formal recommendation")
        line("Formal result currency: "+currency_of(formal["outcome"]))
        o=formal["outcome"];line(str(o.get("decision","Unknown"))+" · Engine "+str(formal["engine_version"])+" · Assessment revision "+str(formal["input_revision"]));line("Formal result is advisory, not authorization.")
    if kind in ("Action and evidence plan","Full improvement record","Decision summary","Advisory discussion brief"):
        heading("Action plan")
        for t in p["tasks"]:line(t["stage"]+" | "+t["title"]+" | "+t["status"]);line(t["action"]);line("Owner: "+t["owner"]+" | Due: "+(t["due"] or "Not set")+" | Evidence: "+(t["evidence"] or "Not recorded"))
    if kind in ("Action and evidence plan","Full improvement record"):
        heading("Evidence register")
        for e in p["evidence"]:line(e["stage"]+" | "+e["source"]+" | "+e["date"]+" | "+e["owner"]+" | "+e["observation"])
        if not p["evidence"]:line("No observations recorded.")
    if kind in ("Test and review pack","Full improvement record","Advisory discussion brief"):
        heading("Comparative test plans")
        for t in p["tests"]:
            for k,v in t.items():
                if k!="id":line(k.capitalize()+": "+v)
        if not p["tests"]:line("No tests recorded.")
    if p.get("design"):
        heading("Candidate workflow redesign — not approved")
        for d in p["design"]:
            line(d["activity"]+" | "+d["strategy"]+" | A: "+(d["current"] or "Not established")+" | B: "+d["without_ai"]+" | C: "+d["with_ai"])
            line("Owner: "+d["owner"]+" | Controls: "+d["control"]+" | Evidence: "+d["evidence"])
    if p.get("value_records"):
        from work_value_improvement import value_comparison
        heading("Recorded monthly value comparison — self-reported")
        for v in p["value_records"]:
            line(v["period"]+" | "+v["scope"]+" | Evidence: "+v["source"]+" | Owner: "+v["owner"])
            for k,x in value_comparison(v).items():
                estimate=c["estimates"].get(k)
                line(k.replace("_"," ")+": estimate "+("Unknown" if estimate is None else f"{estimate:,.2f}")+" / recorded "+("Unknown" if x is None else f"{x:,.2f}")+" "+amount_unit(k,code))
        line("Capacity is not cash. Monthly net excludes one-time investment. Records do not validate benefits or authorize release.")
    heading("Actual measures and review")
    for m in p["measures"]:
        line(m["name"]+" ("+m["unit"]+") — "+measurement(m)[0]);line("Baseline / target / actual: "+" / ".join("Unknown" if m[k] is None else str(m[k]) for k in ("baseline","target","actual")));line("Baseline window: "+m["baseline_window"]+" | Source: "+m["baseline_source"]);line("Actual window: "+m["period"]+" | Source: "+m["source"]+" | Owner: "+m["owner"])
    for r in p["reviews"]:line(r["date"]+" | "+r["decision"]+" | "+r["reason"]+" | Owner: "+r["owner"]+" | Next review: "+r["next_review"])
    if not p["measures"] and not p["reviews"]:line("Actual outcomes and next review not yet recorded.")
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor("#a36b48"));canvas.line(42,40,A4[0]-42,40);canvas.setFont("Helvetica",8);canvas.setFillColor(colors.HexColor("#536779"));canvas.drawString(42,27,"Jair Ribeiro | AI Decision Studio | Private working document");canvas.drawRightString(A4[0]-42,27,str(doc.page))
    SimpleDocTemplate(b,pagesize=A4,leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=54).build(story,onFirstPage=footer,onLaterPages=footer)
    return b.getvalue()
