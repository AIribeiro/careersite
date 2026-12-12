"""Voluntary, context-only product feedback; no account or assessment identifiers."""
from datetime import datetime, timezone
from collections import Counter
import uuid
import streamlit as st
from site_cms import _request_json, _rest_url

QUESTIONS={
 "advisory":"Is it clear where AI Decision Studio fits?",
 "overview":"Is it clear how the Studio could help your work?",
 "assessment":"Did the assessment give you a useful next step?",
 "case":"Did the example help you understand the method?",
 "handbook":"Did this guidance help you understand what to do?",
 "access":"Is it clear how to access your workspace?",
 "workspace":"Is it easy to find and continue your work?",
 "guidance":"Is the suggested next activity useful?",
 "evidence":"Does this help you investigate the process?",
 "design":"Does this help you design a better workflow?",
 "tests":"Does this help you prepare a useful comparison?",
 "results":"Does this help you understand your results?",
 "value":"Does this help you assess the value created?",
 "documents":"Are the working documents useful?",
 "workbench":"Does the full Workbench support your decision?"
}
TOPICS=("Clarity of guidance","Navigation / finding my way","Registration / access","Relevance to my business","Process redesign","Testing / evidence","Value measurement","Missing capability","Technical issue","Other")
RATINGS=("Yes","Partly","No")
STATUSES=("new","reviewed","planned","resolved","not pursuing")
CONTEXTS=("public","member")
TABLE="portfolio_studio_feedback"
PREFIX="studio_feedback_"

def payload(point,context,rating,topic,comment,submission):
    if point not in QUESTIONS or context not in CONTEXTS or rating not in RATINGS or (topic and topic not in TOPICS):
        raise ValueError("Invalid feedback choice.")
    if not isinstance(comment,str) or len(comment)>500:raise ValueError("Keep feedback within 500 characters.")
    return {"id":str(uuid.UUID(str(submission))),"touchpoint":point,"audience":context,"rating":rating,"topic":topic or "","comment":comment.strip()}

def send_feedback(record):
    # Anonymous write-only endpoint deliberately does not receive a Reader JWT.
    _request_json("POST",_rest_url(TABLE),payload=record,prefer="return=minimal",timeout=8)

def render_feedback(point,*,member=False,key=None):
    if point not in QUESTIONS:raise ValueError("Unknown feedback placement.")
    context="member" if member else "public"
    day=datetime.now(timezone.utc).date().isoformat()
    ident=PREFIX+context+"_"+point
    done=st.session_state.setdefault(PREFIX+"done",{})
    if done.get(ident)==day:return
    widget=ident+"_"+(key or point)
    with st.container(key=widget+"_wrap"):
        st.html("""<style>
        [class*="st-key-studio_feedback_"][class$="_wrap"]{min-width:0;margin:8px 0 12px;color:#173149}
        [class*="st-key-studio_feedback_"][class$="_wrap"] [data-testid="stExpander"]{border:1px solid #ded7cb;border-radius:5px}
        [class*="st-key-studio_feedback_"][class$="_wrap"] [data-testid="stExpander"] summary{font-size:14px}
        [class*="st-key-studio_feedback_"][class$="_wrap"] [data-testid="stCaptionContainer"]{color:#536779}
        </style>""")
        with st.expander(QUESTIONS[point]+" · Optional feedback",expanded=False):
            st.caption("Help improve the Studio. No registration required for feedback. Do not include names, contact details or confidential business information.")
            with st.form(widget+"_form",clear_on_submit=False):
                rating=st.radio("Your experience",RATINGS,index=None,horizontal=True,key=widget+"_rating")
                topic=st.selectbox("What could we improve? (optional)",("",*TOPICS),format_func=lambda x:x or "Choose a topic",key=widget+"_topic")
                comment=st.text_area("Anything else? (optional)",max_chars=500,key=widget+"_comment",placeholder="What helped, or what was missing?")
                submitted=st.form_submit_button("Send feedback")
            st.caption("Feedback is used for product improvement, not marketing. [Privacy & data](?page=privacy)")
            if submitted:
                if rating is None:
                    st.caption("Choose Yes, Partly or No to send your feedback.")
                    return
                # Stable for an interrupted retry; not shared across touchpoints.
                ids=st.session_state.setdefault(PREFIX+"ids",{})
                submission=ids.setdefault(ident+"_"+day,str(uuid.uuid4()))
                try:send_feedback(payload(point,context,rating,topic,comment,submission))
                except (RuntimeError,ValueError,TimeoutError,OSError):
                    st.caption("Feedback could not be confirmed. Your work is unaffected; you may retry.")
                else:
                    done[ident]=day
                    st.success("Thank you. Your feedback has been recorded.")

def summarize(rows):
    groups={}
    for r in rows:
        k=r["touchpoint"]
        g=groups.setdefault(k,{"responses":0,"Yes":0,"Partly":0,"No":0,"new":0})
        g["responses"]+=1;g[r["rating"]]+=1;g["new"]+=r["owner_status"]=="new"
    for g in groups.values():
        g["useful_pct"]=round(100*g["Yes"]/g["responses"],1)
    return {"total":len(rows),"ratings":dict(Counter(r["rating"] for r in rows)),
            "topics":dict(Counter(r["topic"] for r in rows if r["topic"] and r["rating"]!="Yes")),
            "new":sum(r["owner_status"]=="new" for r in rows),"by_touchpoint":groups}
