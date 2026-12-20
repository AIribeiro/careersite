#!/usr/bin/env python3
"""Owner-approved supplemental AI-agent skills for existing 3 public CV PDFs.

Keep the rev10 source PDFs unchanged in Git history. Patch only the named,
previously reviewed binary versions, with personal hands-on skills from
20 Dec 2026. Preserve chronology, multi-employer leadership, links, fonts,
layout and PDF page counts. Idempotent on repeated CI runs.
"""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"
SOURCE_SHA256 = {
    "Jair_Ribeiro_CV.pdf": "34d8dac0f5b25b4144b8d343d3ed7693448c47ef4711f839a8255da5c3a2132a",
    "Jair_Ribeiro_CV_ATS.pdf": "49e9a7896d0bb291a789438c3e738c2e523f13125d1f78f50c48e820146bc136",
    "Jair_Ribeiro_CV_Leadership_Perspective.pdf": "98d1eb5f0dfd6197802cd58a85970ab813fc5078471cd7c7f1faf6e338985b2a",
}
PAGES = {"Jair_Ribeiro_CV.pdf":2,"Jair_Ribeiro_CV_ATS.pdf":4,"Jair_Ribeiro_CV_Leadership_Perspective.pdf":5}
MARKER = "Abacus.ai"

def _text(doc):
    return " ".join(page.get_text() for page in doc)

def update(path: Path):
    original = path.read_bytes()
    doc = fitz.open(stream=original, filetype="pdf")
    if len(doc) != PAGES[path.name]:
        raise RuntimeError(f"Unexpected page count for {path.name}")
    if MARKER in _text(doc) and "Lovable" in _text(doc):
        doc.close()
        print(f"Already current: {path.name}")
        return False
    if hashlib.sha256(original).hexdigest() != SOURCE_SHA256[path.name]:
        raise RuntimeError(f"Unreviewed source PDF; refusing to alter {path.name}")
    if path.name == "Jair_Ribeiro_CV.pdf":
        page = doc[1]
        blue = (.08,.29,.39)
        page.insert_text((48.2,524.8),"APPLIED AI & AGENT DEVELOPMENT",fontname="hebo",fontsize=8.15,color=blue)
        page.draw_line((48.2,529.9),(547.1,529.9),color=(.76,.83,.86),width=.48)
        lines = [
            "Independent development of AI agents and multi-agent orchestration prototypes,",
            "using Azure OpenAI / Streamlit and agent-development platforms including Abacus.ai and Lovable.",
            "Practical technical fluency complements my enterprise AI governance, adoption and delivery leadership.",
        ]
        for i,line in enumerate(lines):
            page.insert_text((48.2,543+11.5*i),line,fontname="helv",fontsize=7.65,color=(.15,.19,.23))
    elif path.name == "Jair_Ribeiro_CV_ATS.pdf":
        page = doc[0]
        page.add_redact_annot(fitz.Rect(50,311.0,546,339.0),fill=(1,1,1))
        page.apply_redactions(images=0,graphics=0,text=0)
        lines = [
            "AI adoption & workflow change; Data & Analytics leadership; independent AI agent development;",
            "Multi-agent orchestration; Abacus.ai; Lovable; Azure OpenAI / Streamlit; stakeholder delivery",
        ]
        for i,line in enumerate(lines):
            size=9.0
            if fitz.get_text_length(line,fontname="helv",fontsize=size)>488:
                size=8.7
            page.insert_text((52,321.8+12.6*i),line,fontname="helv",fontsize=size,color=(.13,.16,.19))
    else:
        page=doc[4]
        label="Independent agents · orchestration · Abacus.ai · Lovable"
        page.draw_rect(fitz.Rect(340.2,288.4,560.6,303.4),color=(.81,.78,.73),fill=(.94,.92,.89),width=.35)
        page.insert_text((347,298.6),label,fontname="helv",fontsize=7.1,color=(.21,.19,.17))
    if MARKER not in _text(doc) or "Lovable" not in _text(doc):
        raise RuntimeError(f"Updated skills not in extracted PDF text: {path.name}")
    tmp = path.with_suffix(".updated.pdf")
    doc.save(tmp,garbage=4,deflate=True)
    doc.close()
    os.replace(tmp,path)
    verify = fitz.open(path)
    if len(verify)!=PAGES[path.name] or not all(q in _text(verify) for q in ["Abacus.ai","Lovable"]):
        raise RuntimeError(f"Post-write validation failed: {path.name}")
    print(f"Updated {path.name}: {len(verify)} pages, {path.stat().st_size} bytes, sha256={hashlib.sha256(path.read_bytes()).hexdigest()}")
    verify.close()
    return True

if __name__=="__main__":
    for filename in SOURCE_SHA256:
        update(STATIC/filename)
