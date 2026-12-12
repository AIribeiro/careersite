"""One canonical user handbook, shared by public and member workspaces."""
from __future__ import annotations

import json
from html import escape
from pathlib import Path
import streamlit as st
from work_value_handbook_images import STYLE, chapter_parts, screenshot_html, screenshot, illustrated_pdf

HANDBOOK = json.loads(Path(__file__).with_name("work_value_handbook.json").read_text(encoding="utf-8"))
CHAPTERS = HANDBOOK["chapters"]
INTRODUCTION = HANDBOOK["introduction"]
READING_ORDER = [INTRODUCTION, *CHAPTERS]
GUIDE_URL = "?page=work-value-demo&view=guide"


def search_chapters(query):
    words = query.casefold().split()
    return [c for c in CHAPTERS if all(w in (c["title"] + " " + c["body"]).casefold() for w in words)]


def chapter_html(body):
    """Render the deliberately small handbook Markdown subset without external packages."""
    output = []
    in_list = False
    for part in body.splitlines():
        line = part.strip()
        if line.startswith("- "):
            if not in_list:
                output.append("<ul>")
                in_list = True
            output.append("<li>" + escape(line[2:]) + "</li>")
            continue
        if in_list:
            output.append("</ul>")
            in_list = False
        if line.startswith("## "):
            output.append("<h3>" + escape(line[3:]) + "</h3>")
        elif line:
            output.append("<p>" + escape(line) + "</p>")
    if in_list:
        output.append("</ul>")
    return "\n".join(output)


def illustrated_chapter_html(chapter):
    return "\n".join(chapter_html(value) if kind == "text" else screenshot_html(value, screen=True) for kind, value in chapter_parts(chapter))


def handbook_html():
    toc = "".join(f'<li><a href="#{escape(c["id"])}">{escape(c["title"])}</a></li>' for c in READING_ORDER)
    introduction = f'<section class="handbook-preface" id="introduction"><h2>{escape(INTRODUCTION["title"])}</h2>{chapter_html(INTRODUCTION["body"])}</section>'
    chapters = "".join(f'<section id="{escape(c["id"])}"><h2>{escape(c["title"])}</h2>{illustrated_chapter_html(c)}<p class="back"><a href="#contents">Back to contents</a></p></section>' for c in CHAPTERS)
    sources = "".join(f'<li><a href="{escape(url, quote=True)}">{escape(label)}</a></li>' for label,url in HANDBOOK["sources"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(HANDBOOK['title'])}</title><style>
    *{{box-sizing:border-box}}html{{scroll-behavior:auto}}body{{margin:0;background:#f6f3ed;color:#173149;font:17px/1.68 system-ui,sans-serif}}main{{max-width:860px;margin:auto;padding:clamp(16px,5vw,56px)}}header{{background:#132d43;color:#fff;padding:clamp(20px,5vw,44px);border-bottom:4px solid #b17b58}}header p{{color:#e1ebf2}}h1,h2{{font-family:Georgia,serif;font-weight:500;line-height:1.2}}h1{{font-size:clamp(32px,6vw,48px)}}h2{{font-size:clamp(26px,4vw,36px)}}h3{{font-size:1.15rem;line-height:1.4;margin-top:1.8rem}}section,nav{{background:#fffdf9;border:1px solid #ddd7cb;padding:clamp(18px,4vw,36px);margin:18px 0;overflow-wrap:anywhere}}a{{color:#18536c;text-decoration:underline;text-underline-offset:.18em}}a:focus-visible{{outline:3px solid #a36b48;outline-offset:4px}}li{{margin:.55em 0}}.back{{font-size:.875rem}}small{{font-size:.8rem}}@media print{{body{{background:#fff;color:#111;font-size:11pt}}main{{max-width:none;padding:0}}header{{background:#fff;color:#111;border-bottom:1px solid #555;padding:0}}header p{{color:#111}}section,nav{{background:#fff;border:0;padding:0}}section{{break-before:auto;margin:8mm 0 0}}nav{{break-after:page}}p,li{{orphans:3;widows:3}}section h2{{border-top:1px solid #ddd7cb;padding-top:4mm}}.handbook-preface{{break-after:page;margin:4mm 0 0;font-size:10pt;line-height:1.35}}.handbook-preface h2{{font-size:19pt;margin:0 0 3mm}}.handbook-preface h3{{font-size:12pt;margin:3mm 0 1.5mm}}.handbook-preface p{{margin:1.5mm 0}}.handbook-preface ul{{margin:1.5mm 0;padding-left:5mm}}.handbook-preface li{{margin:1mm 0}}header h1{{font-size:23pt;margin:2mm 0}}header p{{font-size:10pt;margin:1.5mm 0}}h2,h3{{break-after:avoid}}.back{{display:none}}a{{color:#111}}@page{{size:A4;margin:17mm}}}}
    </style>{STYLE}</head><body><main><header><small>JAIR RIBEIRO · WORK–VALUE LOOP METHODOLOGY</small><h1>{escape(HANDBOOK['title'])}</h1><p>Methodology, practical assessment and continuous business improvement.</p><p>Handbook {HANDBOOK['version']} · {HANDBOOK['updated']} · Framework {HANDBOOK['framework_version']} · Engine {HANDBOOK['engine_version']}</p></header>{introduction}<nav id="contents" aria-label="Handbook contents"><h2>Contents</h2><ol>{toc}</ol></nav>{chapters}<section aria-labelledby="sources"><h2 id="sources">Foundations and further reading</h2><ul>{sources}</ul><p>Online product: <a href="https://jairribeiro.com/?page=work-value-demo&amp;view=assess">Start assessment</a> · <a href="https://jairribeiro.com/?page=work-value-demo&amp;view=guide">User handbook</a> · <a href="https://jairribeiro.com/?page=work-value-demo">Interactive case lab</a></p></section></main></body></html>"""


def download_handbook_pdf(key):
    data = illustrated_pdf()
    if data:
        st.download_button("Download the complete handbook (PDF)", data,
                           file_name=f"AI_Decision_Studio_User_Handbook_v{HANDBOOK['version']}.pdf", mime="application/pdf",
                           key=key, on_click="ignore", width="stretch")
        st.caption("Illustrated A4 edition · Same chapters and screenshots as the online handbook.")
    else:
        st.info("The illustrated PDF is temporarily unavailable.")


def render_handbook(*, member=False, key_prefix="wvl_guide"):
    st.html(STYLE + """<style>
    .wvl-handbook-intro{background:#132d43;color:#fff;padding:clamp(18px,4vw,34px);border-bottom:3px solid #b17b58;margin:8px 0 16px}
    .wvl-handbook-intro h2{color:#fff!important;font:500 clamp(26px,4vw,38px)/1.2 Georgia,serif!important}
    .wvl-handbook-intro p{color:#e1ebf2!important;line-height:1.6}
    .wvl-handbook-intro small{color:#efc29c!important;letter-spacing:.08em;font-weight:700}
    .wvl-handbook-nav a{color:#18536c!important;text-decoration:underline}
    .st-key-wvl_guide_content{min-width:0;width:min(900px,calc(100% - 32px));margin:0 auto;padding:24px 0 42px}.st-key-wvl_guide_content [data-testid="stMarkdownContainer"]{overflow-wrap:anywhere;line-height:1.65}.st-key-wvl_guide_content button{min-height:44px}
    </style><section class="wvl-handbook-intro"><small>AI DECISION STUDIO / USER HANDBOOK</small><h2>Understand the method. Put it to work.</h2><p>Begin with the background and reasoning behind the Enterprise AI Work–Value Loop. Then explore the practical chapters at the depth your business decision requires.</p></section>""")
    st.caption("Handbook "+HANDBOOK["version"]+" · "+HANDBOOK["updated"]+" · Framework "+HANDBOOK["framework_version"]+" · Decision engine "+HANDBOOK["engine_version"])
    def go_to(chapter_id):
        st.session_state[key_prefix+"_search"] = ""
        st.session_state[key_prefix+"_chapter"] = chapter_id
    download_handbook_pdf(key_prefix+"_download_top")
    st.caption("Find guidance for the work in front of you.")
    shortcuts=st.columns(3)
    for col,(label,chapter_id) in zip(shortcuts,(("Answer assessment questions","progressive"),("Find financial values","finance"),("Continue my improvement","followthrough"))):
        with col:
            st.button(label,key=key_prefix+"_shortcut_"+chapter_id,width="stretch",on_click=go_to,args=(chapter_id,))
    query = st.text_input("Find a topic in the handbook", placeholder="For example: economic capture, baseline, currency, save online", key=key_prefix+"_search")
    matches = search_chapters(query)
    words = query.casefold().split()
    if all(w in (INTRODUCTION["title"] + " " + INTRODUCTION["body"]).casefold() for w in words):
        matches.insert(0, INTRODUCTION)
    if not matches:
        st.info("No chapter matches. Try a shorter search or clear the search field.")
    else:
        ids = [c["id"] for c in matches]
        selected = st.selectbox("Choose a section or chapter", ids, format_func=lambda i: next(c["title"] for c in READING_ORDER if c["id"] == i), key=key_prefix+"_chapter")
        chapter = next(c for c in matches if c["id"] == selected)
        if selected == INTRODUCTION["id"]:
            st.caption("Methodology introduction · Read before the practical chapters")
        else:
            st.caption(f"Chapter {CHAPTERS.index(chapter)+1} of {len(CHAPTERS)}")
        st.markdown("## " + chapter["title"])
        for kind, value in chapter_parts(chapter):
            if kind == "text":
                st.markdown(value)
            else:
                figure = screenshot_html(value, screen=True)
                if figure:
                    st.html(figure)
                    image = screenshot(value)
                    if image:
                        st.download_button("Download A4 screenshot", image[1], file_name="AI_Decision_Studio_" + value + "_A4.webp",
                                           mime="image/webp", key=key_prefix+"_capture_"+value, on_click="ignore")
        index=READING_ORDER.index(chapter)
        if selected == INTRODUCTION["id"]:
            st.button("Continue to Chapter 1 — Start here", type="primary", key=key_prefix+"_intro_next", on_click=go_to,args=(CHAPTERS[0]["id"],))
        else:
            prev_col,next_col=st.columns(2)
            with prev_col:
                st.button("Previous section",key=key_prefix+"_previous",width="stretch",on_click=go_to,args=(READING_ORDER[index-1]["id"],))
            with next_col:
                if index+1<len(READING_ORDER):
                    st.button("Next chapter",key=key_prefix+"_next",width="stretch",on_click=go_to,args=(READING_ORDER[index+1]["id"],))
        if chapter["id"] == "saving":
            st.caption("The saving-panel illustration is an isolated member-interface test with an empty fixture. It does not show any real account or saved record.")
        if chapter["id"] == "reference":
            for label,url in HANDBOOK["sources"]:
                st.markdown(f"[{label}]({url})")
    if not member:
        from work_value_registration import begin_join
        with st.container(border=True):
            st.subheader("Put this chapter into practice")
            st.write("Use a guided assessment to apply the method to your own process, or open your free private workspace to develop and track your improvement plan.")
            st.link_button("Assess my own process","?page=work-value-demo&view=assess",type="primary")
            st.button("Create my free workspace",key=key_prefix+"_join",on_click=begin_join)
    from studio_feedback import render_feedback
    render_feedback("handbook",member=member,key=key_prefix)
    st.divider()
    download_handbook_pdf(key_prefix+"_download")
    if not member:
        st.html('<p class="wvl-handbook-nav"><a href="?page=work-value-demo&amp;view=assess" target="_self">Start an assessment</a> · <a href="?page=work-value-demo" target="_self">Explore the interactive case</a> · <a href="?page=readers&amp;methodology=work-value-loop" target="_self">Create or open my free workspace</a> · <a href="https://jairribeiro.com/?page=work-value-loop" target="_self">Return to AI Decision Studio overview</a></p>')
