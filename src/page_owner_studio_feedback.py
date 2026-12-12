"""Owner-only feedback analysis, separate from customer records and Advisory."""
from datetime import datetime, timezone, timedelta
from collections import Counter
from urllib.parse import urlencode
import csv
from io import StringIO
import streamlit as st
from page_owner_reader_management import _verify_owner
from site_cms import _request_json, _rest_url
from studio_feedback import TABLE,QUESTIONS,TOPICS,RATINGS,STATUSES,summarize

def fetch_feedback(token,days):
    since=(datetime.now(timezone.utc)-timedelta(days=days)).isoformat()
    rows=[]
    for offset in range(0,10000,500):
        q=urlencode({"select":"id,touchpoint,audience,rating,topic,comment,owner_status,owner_note,created_at,reviewed_at","created_at":"gte."+since,"order":"created_at.desc,id.desc","limit":500,"offset":offset})
        batch=_request_json("GET",_rest_url(TABLE+"?"+q),token=token,timeout=12)
        if not isinstance(batch,list):raise RuntimeError("Feedback source unavailable.")
        rows.extend(batch)
        if len(batch)<500:break
    return rows

def save_review(token,row,status,note):
    if status not in STATUSES or len(note)>500:raise ValueError("Invalid review.")
    q=urlencode({"id":"eq."+row["id"],"owner_status":"eq."+row["owner_status"],"reviewed_at":"is.null" if not row.get("reviewed_at") else "eq."+row["reviewed_at"]})
    r=_request_json("PATCH",_rest_url(TABLE+"?"+q),token=token,payload={"owner_status":status,"owner_note":note},prefer="return=representation",timeout=10)
    if not isinstance(r,list) or len(r)!=1:raise RuntimeError("Review was not confirmed. Reload before retrying.")

def csv_export(rows):
    buf=StringIO()
    columns=("created_at","touchpoint","audience","rating","topic","comment","owner_status","owner_note")
    w=csv.writer(buf);w.writerow(columns)
    def safe(v):
        s=str(v or "")
        return "'"+s if s.lstrip().startswith(("=","+","-","@","\t","\r")) else s
    for r in rows:w.writerow([safe(r.get(k)) for k in columns])
    return buf.getvalue().encode("utf-8-sig")

def render_owner_studio_feedback(owner):
    st.header("AI Decision Studio · Customer feedback")
    st.caption("Voluntary responses from public and member touchpoints. Feedback is not linked to account or assessment records. No response-rate or customer-satisfaction claim can be inferred from this self-selected sample.")
    try:token=_verify_owner(owner)
    except (PermissionError,RuntimeError,ValueError,TimeoutError):st.error("Verified owner access is required.");return
    days=st.selectbox("Reporting window (days)",[7,30,90,180],index=1,key="studio_admin_window")
    try:rows=fetch_feedback(token,days)
    except (RuntimeError,ValueError,TimeoutError,OSError):st.error("Feedback is temporarily unavailable.");return
    if len(rows)>=10000:st.warning("The 10,000-response safety limit was reached.")
    point=st.selectbox("Journey touchpoint",["All",*QUESTIONS],key="studio_admin_point")
    audience=st.selectbox("Audience",["All","public","member"],key="studio_admin_audience")
    rows=[r for r in rows if (point=="All" or r["touchpoint"]==point) and (audience=="All" or r["audience"]==audience)]
    s=summarize(rows)
    a,b,c,d=st.columns(4)
    a.metric("Responses",s["total"]);b.metric("Useful (Yes)",f'{100*s["ratings"].get("Yes",0)/s["total"]:.1f}%' if s["total"] else "—")
    c.metric("Partly / No",sum(s["ratings"].get(x,0) for x in ("Partly","No")));d.metric("Awaiting review",s["new"])
    if not rows:st.info("No feedback in this selection. Metrics will appear when customers submit responses.");return
    st.subheader("Where customers need help")
    by=s["by_touchpoint"]
    st.dataframe([{"Touchpoint":k,"Responses":g["responses"],"Yes":g["Yes"],"Partly":g["Partly"],"No":g["No"],"Useful (%)":g["useful_pct"],"New":g["new"]} for k,g in sorted(by.items(),key=lambda x:-(x[1]["No"]+x[1]["Partly"]))],hide_index=True,width="stretch")
    st.caption("Ordered by number of Partly / No responses; compare counts as well as percentages. Small samples are not representative.")
    if s["topics"]:
        st.subheader("Recurring improvement topics")
        st.dataframe([{"Topic":k,"Partly / No responses":v} for k,v in sorted(s["topics"].items(),key=lambda x:-x[1])],hide_index=True,width="stretch")
    weekly={}
    for r in rows:
        day=datetime.fromisoformat(r["created_at"].replace("Z","+00:00")).date()
        week=(day-timedelta(days=day.weekday())).isoformat()
        g=weekly.setdefault(week,dict.fromkeys(RATINGS,0));g[r["rating"]]+=1
    st.subheader("Weekly feedback trend")
    st.dataframe([{"Week starting":k,**v} for k,v in sorted(weekly.items())],hide_index=True,width="stretch")
    st.subheader("Review and prioritize")
    status=st.selectbox("Review status",["All",*STATUSES],index=1,key="studio_admin_status")
    rating=st.selectbox("Response",["All",*RATINGS],key="studio_admin_rating")
    inbox=[r for r in rows if (status=="All" or r["owner_status"]==status) and (rating=="All" or r["rating"]==rating)]
    inbox.sort(key=lambda r:(RATINGS.index(r["rating"])*-1,-datetime.fromisoformat(r["created_at"].replace("Z","+00:00")).timestamp()))
    st.caption(str(len(inbox))+" matching responses. No and Partly first. Review comments before setting development priorities.")
    st.download_button("Export filtered feedback (CSV)",csv_export(inbox),"studio-feedback.csv","text/csv",on_click="ignore")
    if not inbox:return
    selected=st.selectbox("Select a response",[r["id"] for r in inbox],format_func=lambda id:next(r["created_at"][:10]+" · "+r["touchpoint"]+" · "+r["rating"]+" · "+(r["topic"] or "No topic")+" · "+id[:8] for r in inbox if r["id"]==id),key="studio_admin_selected")
    row=next(r for r in inbox if r["id"]==selected)
    st.text(row["comment"] or "No additional comment.")
    st.caption("Reference: "+selected+" · "+row["audience"])
    with st.form("studio_admin_review_"+selected+"_"+str(row.get("reviewed_at"))):
        status=st.selectbox("Disposition",STATUSES,index=STATUSES.index(row["owner_status"]))
        note=st.text_area("Internal action / rationale",row["owner_note"],max_chars=500)
        if st.form_submit_button("Save review"):
            try:save_review(token,row,status,note)
            except (RuntimeError,ValueError,TimeoutError,OSError):st.error("Could not confirm review. Reload and retry.")
            else:st.rerun()
