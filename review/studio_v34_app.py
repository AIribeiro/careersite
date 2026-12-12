import sys
from pathlib import Path
from unittest.mock import patch
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from work_value_progressive import DEFAULT,SCOPES,CONSTRAINTS,RISKS,to_enterprise
from work_value_followthrough import new_plan
from page_work_value_progressive import render_progressive
from page_work_value_member import render_workspace
import page_reader_native as reader
import page_work_value_followthrough as follow
import work_value_registration as reg
from site_native_shell import native_header
st.set_page_config(layout="wide")
d={**DEFAULT,"project":"Accounts payable processing","outcome":"Reduce waiting time and handoffs","scope":SCOPES[1],"constraint":CONSTRAINTS[2],"risk":RISKS[1],"owner":"Operations manager"}
ident="a1111111-1111-4111-8111-111111111111"
state=to_enterprise(d)
item={"id":ident,"title":d["project"],"revision":1,"updated_at":"2026-12-11T00:00:00Z"}
if "review_plan" not in st.session_state:
    st.session_state.review_plan={"assessment_id":ident,"source_revision":1,"revision":1,"plan":new_plan(state,d),"updated_at":item["updated_at"]}
def perform(token,event):
    if event["action"]=="list":return {"items":[item]}
    if event["action"]=="load":return {"item":item,"state":state}
    if event["action"]=="result_history":return {"results":[]}
    raise ValueError("Unexpected synthetic action")
def drafts(token,action="list",ident=None):
    if action=="list":
        return [{"journey":"a1111111-1111-4111-8111-111111111111","project":d["project"],"created_at":"2026-12-11T00:00:00Z","flow":"register"}]
    if action=="load":return {"draft":d,"detailed":True,"journey":ident,"flow":"register"}
    if action=="discard":return True
    raise ValueError("Unexpected synthetic transfer")
def staged(email,returning):
    assert email=="studio-example@example.invalid" and not returning
    st.session_state["synthetic_transfer_confirmed"]=True
    return True
def email(*args,**kwargs):
    assert st.session_state.get("synthetic_transfer_confirmed")
    st.success("Synthetic transfer confirmed; no email sent.")
mode=st.query_params.get("review","")
if "review_started" not in st.session_state:
    st.session_state.review_started=True
    if mode=="action":st.session_state["wvl_member_view"]="My improvements"
    if st.query_params.get("page")!="readers":st.session_state["wvl_progress_draft"]=d
st.caption("Isolated browser test fixture — no real account, email or database writes")
if mode in ("resume","action","overview") or st.session_state.get("review_authenticated"):
    st.session_state.review_authenticated=True
    st.html(reader.reader_header(methodology=True))
    with patch.object(reg,"my_drafts",drafts if mode=="resume" else lambda *a,**k:[]),patch.object(follow,"perform",perform),patch.object(follow,"list_plans",lambda t:[st.session_state.review_plan]),patch.object(follow,"load_plan",lambda t,a:st.session_state.review_plan):
        render_workspace({"access_token":"synthetic-only"},{"id":"synthetic-only","email":"studio-example@example.invalid","email_confirmed_at":"test-fixture"})
elif st.query_params.get("page")=="readers":
    st.html(reader.reader_header(methodology=True))
    with st.container(key="reader_flow"):
        with patch.object(reg,"stage_for_email",staged),patch.object(reader,"_request_email",email):
            reader._login()
else:
    st.html(native_header("work-value-demo",service="assess"))
    render_progressive()
