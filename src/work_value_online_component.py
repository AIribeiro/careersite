"""Streamlit server bridge: explicit component commands, verified reader token only."""
from __future__ import annotations

import hashlib
import secrets
from pathlib import Path
import streamlit as st
from streamlit.components.v1 import declare_component
from work_value_online import perform
from work_value_online_document import online_document

COMPONENT = declare_component("wvl_reader_online", path=str(Path(__file__).with_name("work_value_component")))


def clear_workspace():
    for key in list(st.session_state):
        if str(key).startswith("wvl_online_"):
            del st.session_state[key]


def render_online_workspace(session, user, workbench, example, view):
    token = str(session.get("access_token") or "")
    uid = str(user.get("id") or "")
    if not token or not uid or not user.get("email_confirmed_at"):
        st.info("Verify your Reader account before saving online.")
        return
    identity = hashlib.sha256(uid.encode()).hexdigest()[:24]
    identity_key = "wvl_online_identity"
    if st.session_state.get(identity_key) != identity:
        clear_workspace()
        st.session_state[identity_key] = identity
    ctx_key = "wvl_online_context"
    ctx = st.session_state.get(ctx_key)
    entry = st.session_state.pop("wvl_member_workbench_entry", None)
    if not isinstance(ctx, dict) or ctx.get("view") != "Workbench":
        ctx = {"view": "Workbench", "initial": entry or view, "channel": secrets.token_hex(16), "reply": None, "seen": []}
        st.session_state[ctx_key] = ctx
    seed=st.session_state.pop("wvl_progress_enterprise_seed",None)
    if isinstance(seed,dict) and seed.get("user")==uid and view in ("Workbench", "Assessment"):
        from work_value_online import validate_assessment
        ctx={"view":"Workbench","initial":"Assessment","channel":secrets.token_hex(16),"reply":None,"seen":[],"draft":validate_assessment(seed["state"])}
        st.session_state[ctx_key]=ctx
    saved=st.session_state.pop("wvl_follow_formal_id",None)
    if isinstance(saved,dict) and saved.get("user")==uid and view in ("Workbench", "Assessment"):
        try:loaded=perform(token,{"action":"load","id":saved["id"]})
        except (ValueError,RuntimeError,TimeoutError,OSError,KeyError,TypeError):
            st.error("Could not reopen the saved assessment. Return to My improvements and retry.");return
        ctx={"view":"Workbench","initial":"Assessment","channel":secrets.token_hex(16),"reply":None,"seen":[],"draft":loaded["state"],"saved_item":loaded["item"]}
        st.session_state[ctx_key]=ctx
    document = online_document(workbench, example, ctx["channel"], ctx.get("initial", "Workbench"), draft=ctx.get("draft"), saved_item=ctx.get("saved_item"))
    event = COMPONENT(document=document, channel=ctx["channel"], reply=ctx["reply"],
                      key="wvl_online_component_" + identity + "_" + ctx["channel"], default=None)
    if not isinstance(event, dict):
        return
    ident = event.get("request_id")
    if not isinstance(ident, str) or not ident.startswith(ctx["channel"] + "-") or len(ident) > 80:
        return
    if ident in ctx["seen"]:
        return
    ctx["seen"] = (ctx["seen"] + [ident])[-100:]
    try:
        result = perform(token, event)
        ctx["reply"] = {"request_id": ident, "ok": True, **result}
    except ValueError as exc:
        # Only application validation messages, never SQL or user data.
        ctx["reply"] = {"request_id": ident, "ok": False, "message": str(exc)}
    except (RuntimeError, TimeoutError, OSError, KeyError, TypeError):
        ctx["reply"] = {"request_id": ident, "ok": False, "message": "Online storage could not confirm the action. Your workspace is unchanged. Refresh saved assessments before retrying."}
    st.session_state[ctx_key] = ctx
    st.rerun()
