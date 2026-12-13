"""Registration continuity and content-free activation events."""
from __future__ import annotations
from copy import deepcopy
import json
import os
import uuid
import logging
import streamlit as st
from site_cms import _request_json, _rest_url
from work_value_followthrough import validate_guided, new_plan
from work_value_progressive import QUICK, recommended_depth, to_enterprise

PREFIX="wvl_progress_join_"
JOURNEY="wvl_progress_journey"
STAGES=("visit","assessment_started","assessment_completed","example_explored",
        "join_clicked","join_viewed","registration_email_sent","signin_email_sent","access_verified",
        "draft_resumed","plan_saved","first_action_saved","return_to_plan","progress_saved")
LOG=logging.getLogger(__name__)

def ready(d):
    return isinstance(d,dict) and d.get("example") is False and bool(str(d.get("project") or "").strip() and str(d.get("outcome") or "").strip())

def validate_transfer(d,detailed):
    if not ready(d) or type(detailed) is not bool:raise ValueError("Complete a personal assessment first.")
    d=validate_guided(d)
    if len(json.dumps(d,ensure_ascii=False,allow_nan=False).encode())>18000:raise ValueError("Draft too large for temporary transfer.")
    return {"draft":d,"detailed":detailed or recommended_depth(d)!=QUICK}

def journey():
    value=st.session_state.get(JOURNEY)
    if not value:
        value=str(uuid.uuid4());st.session_state[JOURNEY]=value
    return value

def mark(stage,ident=None):
    """Fixed labels only. No account identifiers, assessment fields, or credentials."""
    if stage not in STAGES:raise ValueError("Unknown funnel stage")
    if os.getenv("CAREERSITE_STUDIO_FUNNEL_DISABLED")=="1":return
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    ctx=get_script_run_ctx(suppress_warning=True)
    if ctx is None or ctx.session_id=="test session id":return
    if st.query_params.get("source")=="application" and st.query_params.get("role")=="test":
        st.session_state[PREFIX+"test_traffic"]=True
    if st.session_state.get(PREFIX+"test_traffic"):return
    ident=str(uuid.UUID(str(ident or journey())))
    seen=st.session_state.setdefault(PREFIX+"events",set())
    key=(ident,stage)
    if key in seen:return
    seen.add(key)
    try:
        _request_json("POST",_rest_url("careersite_analytics_events"),payload={
          "event_name":"cta_click","page":"studio-funnel","source":"streamlit","session_id":ident,
          "element_kind":"cta","element_key":"studio_funnel_"+stage,
          "element_label":stage,"element_placement":"studio-funnel"},prefer="return=minimal",timeout=2)
    except (RuntimeError,ValueError,TimeoutError,OSError):LOG.debug("Studio milestone not recorded: %s",stage)

def prepare_workspace_navigation(route, current):
    """Prepare a local draft only, without sending inputs or saving anything online."""
    if current.get("page") == "readers" and current.get("methodology") == "work-value-loop":
        return
    if st.session_state.get(PREFIX+"local"):
        return
    # Public drafts are local to the current session. Never stage a member's
    # draft on a generic link or change an existing draft's email binding.
    if not st.session_state.get("wvl_progress_member_identity"):
        from page_work_value_progressive import DRAFT, KEY, has_personal_draft
        draft = st.session_state.get(DRAFT)
        if ready(draft):
            try:
                payload = validate_transfer(draft, bool(st.session_state.get(KEY+"detailed", st.session_state.get(KEY+"ui_compare", False))))
            except (ValueError, TypeError, KeyError):
                return
            payload["journey"] = journey()
            st.session_state[PREFIX+"local"] = payload
            st.session_state.pop(PREFIX+"resumed", None)
            st.session_state.pop(PREFIX+"start_new", None)
            mark("join_clicked")
            return
        if has_personal_draft(draft):
            # Incomplete inputs cannot be transferred via the existing RPC.
            # Keep them local; the signup screen offers export and return.
            st.session_state["wvl_member_view"] = "Guided assessment"
            return
    if (st.session_state.get("wvl_progress_member_identity") and current.get("page") == "work-value-demo"
            and current.get("view") == "assess" and st.session_state.get("wvl_progress_draft")):
        st.session_state["wvl_member_view"] = "Guided assessment"
    else:
        st.session_state["wvl_member_view"] = "Overview"


def begin_join(d=None,detailed=False,*,returning=False):
    if d is not None:
        st.session_state.pop(PREFIX+"resumed",None)
        st.session_state.pop(PREFIX+"pending",None)
        st.session_state.pop(PREFIX+"lookup_failed",None)
        st.session_state.pop(PREFIX+"staged",None)
        try:p=validate_transfer(d,detailed)
        except (ValueError,TypeError,KeyError):
            st.warning("Your assessment is not ready to transfer yet. Review your answers, or export a copy to keep your work.");return
        p["journey"]=journey()
        st.session_state[PREFIX+"local"]=p
        st.session_state.pop(PREFIX+"start_new",None)
    else:
        # Do not silently discard a personal assessment on a generic join CTA.
        prepare_workspace_navigation({"page":"readers","methodology":"work-value-loop"}, dict(st.query_params))
        if not st.session_state.get(PREFIX+"local"):
            st.session_state[PREFIX+"start_new"]=True
    mark("join_clicked")
    route={"page":"readers","methodology":"work-value-loop"}
    if returning:route["signin"]="1"
    st.query_params.from_dict(route)

def preview(d,detailed):
    payload=validate_transfer(d,detailed)
    draft=payload["draft"]
    return new_plan(to_enterprise(draft),draft,include_estimates=payload["detailed"])

def bind_local_email(email):
    if st.session_state.get(PREFIX+"local"):
        st.session_state[PREFIX+"local"]["email"]=email.strip().lower()

def stage_for_email(email,returning):
    p=st.session_state.get(PREFIX+"local")
    if not p:return True
    payload=validate_transfer(p["draft"],p["detailed"])
    return _request_json("POST",_rest_url("rpc/studio_stage_draft_v1"),payload={
        "p_email":email,"p_journey":p["journey"],"p_draft":payload["draft"],
        "p_detailed":payload["detailed"],"p_flow":"signin" if returning else "register"},timeout=8) is True

def my_drafts(token,action="list",ident=None):
    args={"p_action":action}
    if ident is not None:args["p_journey"]=str(uuid.UUID(str(ident)))
    return _request_json("POST",_rest_url("rpc/studio_my_drafts_v1"),token=token,payload=args,timeout=8)

def restore(payload,*,temporary=False):
    p=validate_transfer(payload["draft"],payload["detailed"])
    ident=str(uuid.UUID(str(payload["journey"])))
    from page_work_value_progressive import reset_progress,DRAFT,KEY
    reset_progress()
    st.session_state[DRAFT]=deepcopy(p["draft"])
    st.session_state[KEY+"ui_compare"]=p["detailed"]
    st.session_state[KEY+"detailed"]=p["detailed"]
    st.session_state[JOURNEY]=ident
    st.session_state.pop(PREFIX+"local",None)
    st.session_state.pop(PREFIX+"verified_now",None)
    st.session_state[PREFIX+"resumed"]=True
    if temporary:st.session_state[PREFIX+"staged_id"]=ident
    mark("draft_resumed",ident)
    mark("access_verified",ident)
    st.session_state["wvl_member_view"]="Guided assessment"

def resume_panel(token,user):
    """Run after identity guard, before workspace widgets. No auto-save."""
    local=st.session_state.get(PREFIX+"local")
    email=str(user.get("email") or "").strip().lower()
    if local and local.get("email") and local["email"]!=email:
        st.session_state.pop(PREFIX+"local",None)
        from page_work_value_progressive import reset_progress
        reset_progress()
        local=None
    if local and ready(local.get("draft")):
        st.info("Your assessment is ready to continue. Review it before saving your improvement plan.")
        if st.button("Resume my assessment",type="primary",key=PREFIX+"resume_local"):
            try:restore(local,temporary=bool(st.session_state.get(PREFIX+"staged")))
            except (ValueError,KeyError,TypeError):st.warning("This draft could not be restored.")
            else:st.rerun()
        return
    if st.session_state.get(PREFIX+"resumed"):return
    if PREFIX+"pending" not in st.session_state:
        try:
            rows=my_drafts(token)
            st.session_state[PREFIX+"pending"]=rows if isinstance(rows,list) else []
        except (RuntimeError,ValueError,TimeoutError,OSError):
            st.session_state[PREFIX+"pending"]=[]
            st.session_state[PREFIX+"lookup_failed"]=True
    if st.session_state.get(PREFIX+"lookup_failed"):
        st.caption("We could not retrieve your temporary draft. You can still use the workspace or try again.")
        if st.button("Retry draft lookup",key=PREFIX+"retry"):
            st.session_state.pop(PREFIX+"lookup_failed",None)
            st.session_state.pop(PREFIX+"pending",None);st.rerun()
    rows=st.session_state[PREFIX+"pending"]
    if rows:
        with st.container(border=True,key="wvl_progress_join_resume_panel"):
            st.subheader("Continue the assessment you started")
            st.caption("Temporary drafts are available only to your verified email account and expire after 24 hours. Resume only a draft you recognize; discard others. Nothing is saved to your account until you confirm.")
            for row in rows:
                ident=str(row.get("journey",""))
                with st.container(border=True):
                    st.text(str(row.get("project","Temporary assessment")))
                    st.caption("Prepared "+str(row.get("created_at",""))[:16].replace("T"," ")+" UTC")
                    a,b=st.columns(2)
                    with a:
                        if st.button("Resume assessment",key=PREFIX+"resume_"+ident,type="primary"):
                            try:
                                payload=my_drafts(token,"load",ident)
                                if not isinstance(payload,dict):raise ValueError("Expired")
                                restore(payload,temporary=True)
                            except (RuntimeError,ValueError,TimeoutError,KeyError,TypeError):
                                st.warning("Your temporary draft could not be retrieved or has expired. If you exported a copy, import it to continue; otherwise, start a new assessment.")
                            else:st.rerun()
                    with b:
                        if st.button("Discard temporary draft",key=PREFIX+"discard_"+ident):
                            try:my_drafts(token,"discard",ident)
                            except (RuntimeError,ValueError,TimeoutError):st.warning("Discard could not be confirmed.")
                            else:st.session_state.pop(PREFIX+"pending",None);st.rerun()
    elif st.session_state.pop(PREFIX+"start_new",False):
        st.session_state["wvl_member_view"]="Guided assessment"
    elif st.session_state.pop(PREFIX+"verified_now",False) and "wvl_member_view" not in st.session_state:
        st.session_state["wvl_member_view"]="My improvements"

def finish_transfer(token):
    ident=st.session_state.pop(PREFIX+"staged_id",None)
    if ident:
        try:my_drafts(token,"discard",ident)
        except (RuntimeError,ValueError,TimeoutError,OSError):LOG.warning("Temporary draft cleanup not confirmed; scheduled expiry remains active.")
    st.session_state.pop(PREFIX+"pending",None)
    st.session_state.pop(PREFIX+"staged",None)
    st.session_state[PREFIX+"resumed"]=True
    mark("plan_saved")
