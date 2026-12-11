import sys
from pathlib import Path
from unittest.mock import patch
import streamlit as st
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from work_value_progressive import EXAMPLES,to_enterprise
from work_value_followthrough import new_plan,record,DIRECTIONS
from page_work_value_member import render_workspace
import page_work_value_followthrough as page
d={**EXAMPLES["invoice"],"example":False}
state=to_enterprise(d)
item={"id":"a1111111-1111-4111-8111-111111111111","title":state["project"],"revision":1,"updated_at":"2026-12-11T00:00:00Z"}
if "review_fixture" not in st.session_state:
    p=new_plan(state,d)
    p["measures"]=[record(name="Invoice active handling time",unit="minutes/case",direction=DIRECTIONS[0],baseline=12,target=8,actual=9,baseline_window="Fictional baseline sample",baseline_source="Synthetic case assumption",period="Fictional comparison sample",source="Synthetic illustrative observation",owner="Accounts payable process owner")]
    st.session_state.review_fixture={"assessment_id":item["id"],"source_revision":1,"revision":1,"plan":p,"updated_at":item["updated_at"]}
def perform(token,event):
    if event["action"]=="list":return {"items":[item]}
    if event["action"]=="load":return {"item":item,"state":state}
    if event["action"]=="result_history":return {"results":[]}
    raise ValueError("Unexpected test action")
def save_plan(token,item,p,previous):
    from work_value_followthrough import validate_plan
    row={**previous,"plan":validate_plan(p),"revision":previous["revision"]+1}
    st.session_state.review_fixture=row
    return row
st.set_page_config(layout="wide")
st.caption("Synthetic test fixture — no real account or database data")
with patch.object(page,"perform",perform),patch.object(page,"list_plans",lambda token:[st.session_state.review_fixture]),patch.object(page,"load_plan",lambda token,aid:st.session_state.review_fixture),patch.object(page,"save_plan",save_plan):
    render_workspace({"access_token":"synthetic-only"},{"id":"synthetic-only","email_confirmed_at":"test-fixture"})
