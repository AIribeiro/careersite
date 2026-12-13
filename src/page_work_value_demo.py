"""Native public guided simulation of the reviewed synthetic multi-brand rental vehicle turnaround assessment."""
from __future__ import annotations

import math
import json
from pathlib import Path
import re
import streamlit as st

FIXTURE = Path(__file__).with_name("work_value_public_example.json")
EXAMPLE = json.loads(FIXTURE.read_text(encoding="utf-8"))
SEED = EXAMPLE["seed"]
CALC = SEED["calc"]
DECISION_INPUTS = SEED["decision_inputs"]
CASE_VERSION = EXAMPLE["case_version"]
MODES = ("Human-led", "Rules-based workflow", "Predictive AI", "AI-assisted", "Supervised agent", "Bounded autonomous execution", "Eliminate")
STAGES = ("Frame the outcome", "Diagnose the system", "Reconstruct the work", "Prove the operation", "Realize the value")
DEFAULTS = {
    "wvl_volume": CALC["volume"], "wvl_baseline": float(CALC["original"]),
    "wvl_redesign": float(CALC["redesign"]), "wvl_ai": float(CALC["ai"]),
    "wvl_demo_hour": float(CALC["value"]), "wvl_demo_capture": int(CALC["capture"]),
    "wvl_demo_run": float(CALC["run"]), "wvl_demo_investment": float(CALC["investment"]),
    "wvl_demo_months": CALC["months"], "wvl_demo_quality": float(DECISION_INPUTS["quality_observed"]),
    "wvl_demo_target": float(DECISION_INPUTS["quality_required"]), "wvl_demo_exceptions": DECISION_INPUTS["unowned_exceptions"],
    "wvl_demo_subgroup": float(DECISION_INPUTS["subgroup_observed"]), "wvl_demo_subgroup_target": float(DECISION_INPUTS["subgroup_required"]),
    "wvl_demo_assurance": False, "wvl_demo_critical": DECISION_INPUTS["critical_misses"],
    "wvl_demo_costs_known": True, "wvl_demo_red_run": float(DECISION_INPUTS["redesign_run"]),
    "wvl_demo_red_invest": float(DECISION_INPUTS["redesign_investment"]), "wvl_demo_finance_verified": False,
    "wvl_demo_workshop": "Hold",
    **{f"wvl_demo_mode_{i}": w["mode"] for i, w in enumerate(SEED["work"])},
    **{f"wvl_demo_evidence_{i}": True for i in range(3)},
}



ARTICLE_SLUG = "redesigning-work-before-investing-in-enterprise-ai"


def split_article_at_hero(document: str) -> tuple[str, str] | None:
    """Place a native action immediately after the article hero, in both editions."""
    main = re.search(r"<main(?:\s[^>]*)?>", document, re.I)
    if main is None:
        return None
    section_end = document.find("</section>", main.end())
    if section_end < 0:
        return None
    cut = section_end + len("</section>")
    if document.find("</main>", main.end()) < cut:
        return None
    return document[:cut] + "</main>", main.group(0) + document[cut:]


def open_public_demo() -> None:
    # Native widget callback runs before the next script execution.
    # No external navigation, frame reload or authentication required.
    st.query_params.from_dict({"page": "work-value-demo"})


def render_article_demo_action() -> None:
    st.html("""<style>
    .st-key-wvl_article_action{width:min(1050px,calc(100% - 44px));margin:16px auto 8px;padding:8px 0}
    .st-key-wvl_article_action button{min-height:48px;background:#17354d!important;color:#fff!important;border:1px solid #17354d!important;font-weight:700}
    .st-key-wvl_article_action button:hover{background:#254c61!important}
    </style>""")
    with st.container(key="wvl_article_action"):
        st.button("Try the public demonstration", key="wvl_article_demo_open",
                  on_click=open_public_demo, use_container_width=True)
        st.caption("Interactive automotive rental fleet assessment · Public access · No registration required")
        st.html('<a href="?page=work-value-loop" target="_self">Explore AI Decision Studio overview →</a>')


def capacity_result(volume: int, baseline: float, redesign: float, ai: float) -> dict:
    """Signed changes, including cases where redesign or AI increases effort."""
    values = (volume, baseline, redesign, ai)
    if not all(math.isfinite(x) for x in values):
        raise ValueError("Enter finite values.")
    if not 1 <= volume <= 1_000_000 or int(volume) != volume:
        raise ValueError("Monthly cases must be a whole number between 1 and 1,000,000.")
    if not 0 < baseline <= 1440 or not 0 <= redesign <= 1440 or not 0 <= ai <= 1440:
        raise ValueError("Enter valid handling times. Original time must be greater than zero.")
    return {
        "original": volume * baseline / 60,
        "redesigned": volume * redesign / 60,
        "ai_enabled": volume * ai / 60,
        "redesign_gain": volume * (baseline - redesign) / 60,
        "ai_gain": volume * (redesign - ai) / 60,
        "total_gain": volume * (baseline - ai) / 60,
        "percent": (baseline - ai) / baseline * 100,
    }



def _reset():
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


def preview_result(v: dict) -> dict:
    """Bounded public what-if rules. Never release or authorize production."""
    cap = capacity_result(v["wvl_volume"], v["wvl_baseline"], v["wvl_redesign"], v["wvl_ai"])
    hourly = v["wvl_demo_hour"] * v["wvl_demo_capture"] / 100
    red_gross = cap["redesign_gain"] * hourly
    ai_gross = cap["ai_gain"] * hourly
    ai_net = ai_gross - v["wvl_demo_run"]
    full = red_gross + ai_net - v["wvl_demo_red_run"] if v["wvl_demo_costs_known"] else None
    inv_ok = v["wvl_demo_costs_known"] and v["wvl_demo_red_invest"] <= v["wvl_demo_investment"]
    year = full * v["wvl_demo_months"] - v["wvl_demo_investment"] if full is not None and inv_ok else None
    ai_year = ai_net * v["wvl_demo_months"] - (v["wvl_demo_investment"] - v["wvl_demo_red_invest"]) if inv_ok else None
    findings, actions = [], []
    def block(priority, title, action):
        findings.append((priority, title))
        actions.append((priority, action))
    for j in range(3):
        if not v[f"wvl_demo_evidence_{j}"]:
            block("P0", f"{STAGES[j]}: evidence unresolved", "Restore accountable evidence before advancing this stage.")
    for j, w in enumerate(SEED["work"]):
        mode = v[f"wvl_demo_mode_{j}"]
        if j in (5, 6) and mode != "Human-led":
            block("P0", f"Human decision boundary: {w['task']}", "Retain qualified human vehicle readiness approval and defect escalation.")
        elif mode == "Eliminate" and w["necessary"] != "Unnecessary – validated":
            block("P0", f"Unvalidated removal: {w['task']}", "Keep required work and review dependencies.")
        elif mode in ("Supervised agent", "Bounded autonomous execution"):
            block("P0", f"Delegation not proven: {w['task']}", "Establish permission limits, recovery and release evidence before delegation.")
        elif mode != w["mode"]:
            block("P1", f"Changed execution mode: {w['task']}", "Evaluate the changed mode against a simpler alternative using representative cases.")
    if v["wvl_demo_target"] < DECISION_INPUTS["quality_required"]:
        block("P0", "Entered threshold is below recorded 98% guardrail", "Reconcile the approved threshold; do not lower it to obtain a pass.")
    if v["wvl_demo_quality"] < max(DECISION_INPUTS["quality_required"], v["wvl_demo_target"]):
        block("P0", "AI accuracy below required quality", "Investigate errors and repeat matched offline evaluation.")
    if v["wvl_demo_subgroup_target"] < DECISION_INPUTS["subgroup_required"] or v["wvl_demo_subgroup"] < max(DECISION_INPUTS["subgroup_required"], v["wvl_demo_subgroup_target"]):
        block("P0", "Electric/adapted-vehicle cohort is below required quality", "Verify representative cohort results and retain required inspections and accessible handover.")
    if v["wvl_demo_exceptions"] > 0:
        block("P0", f"{v['wvl_demo_exceptions']} exceptions without fallback owner", "Assign fallback owners and retest exception routing.")
    if v["wvl_demo_critical"] > 0:
        block("P0", "Critical missed events recorded", "Resolve critical events and retest before release.")
    if not v["wvl_demo_assurance"]:
        block("P0", "Operational safeguards not confirmed", "Complete the assurance case with accountable control owners.")
    if not inv_ok or not v["wvl_demo_finance_verified"]:
        block("P1", "Full comparative cost or Finance verification unresolved", "Separate redesign and AI costs and validate the capture mechanism.")
    if ai_net <= 0:
        block("P1", "Incremental AI recurring benefit does not cover cost", "Rework incremental AI scope, cost or verified value capture.")
    if ai_year is not None and ai_year < 0:
        block("P1", "Incremental AI first-year net is negative", "Review the investment horizon and confirm whether the initial cost is justified.")
    if year is not None and year < 0:
        block("P1", "Combined first-year net is negative", "Compare full investment costs with the redesign-only alternative.")
    if v["wvl_demo_workshop"] == "Stop":
        decision = "STOP"
    elif any(p == "P0" for p, _ in findings) or not inv_ok or not v["wvl_demo_finance_verified"] or v["wvl_demo_workshop"] == "Hold":
        decision = "HOLD"
    elif ai_net <= 0 or v["wvl_demo_workshop"] == "Redesign":
        decision = "REDESIGN"
    elif any(p == "P1" and t.startswith("Changed execution mode") for p,t in findings):
        decision = "HOLD"
    else:
        decision = "PROCEED TO REVIEW"
    return {**cap, "red_gross":red_gross,"ai_gross":ai_gross,"ai_net":ai_net,
            "full_net":full,"full_year":year,"ai_year":ai_year,"decision":decision,
            "break_even": v["wvl_demo_run"]/(cap["ai_gain"]*v["wvl_demo_hour"])*100 if cap["ai_gain"]*v["wvl_demo_hour"]>0 else None,
            "findings":findings,"actions":list(dict.fromkeys(actions))}


def _preset(name):
    _reset()
    if name == "cheaper":
        st.session_state["wvl_demo_run"] = 18000.0
    elif name == "quality":
        st.session_state.update({"wvl_demo_quality":99.0,"wvl_demo_exceptions":0,"wvl_demo_subgroup":98.0,"wvl_demo_critical":0,"wvl_demo_assurance":True})
    elif name == "review":
        st.session_state.update({"wvl_demo_quality":99.0,"wvl_demo_exceptions":0,"wvl_demo_subgroup":98.0,"wvl_demo_critical":0,"wvl_demo_assurance":True,
            "wvl_demo_costs_known":True,"wvl_demo_red_run":14000.0,"wvl_demo_red_invest":125000.0,
            "wvl_demo_finance_verified":True,"wvl_demo_run":18000.0,"wvl_demo_workshop":"Proceed"})


def _money(x):
    return "Not established" if x is None else f"{x:,.0f} SEK"


def render_work_value_demo():
    from work_value_registration import mark
    mark("visit")
    if str(st.query_params.get("view", "")) == "assess":
        from page_work_value_progressive import render_progressive
        render_progressive()
        return
    if str(st.query_params.get("view", "")) == "guide":
        from work_value_handbook import render_handbook
        with st.container(key="wvl_guide_content"):
            render_handbook(key_prefix="wvl_public_handbook")
        return
    if st.session_state.get("wvl_public_case_version") != CASE_VERSION:
        _reset()
        st.session_state["wvl_public_case_version"] = CASE_VERSION
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value
    st.html("""<style>
    .st-key-wvl_demo_content{width:min(1160px,calc(100% - 32px));margin:0 auto;padding:24px 0 42px;color:#173149}
    .st-key-wvl_demo_content .wvl-demo-hero{background:#132d43;color:#fff;padding:clamp(20px,4vw,36px);border-bottom:3px solid #b17b58}
    .st-key-wvl_demo_content .wvl-demo-hero h2{color:#fff;font:500 clamp(26px,4vw,42px)/1.2 Georgia,serif;margin:8px 0}
    .st-key-wvl_demo_content .wvl-demo-hero p{color:#dce7ec;margin:8px 0;line-height:1.55}
    .st-key-wvl_demo_content .wvl-demo-hero small{color:#e2b894;font-weight:700;letter-spacing:.11em}
    .st-key-wvl_demo_content [data-testid="stNumberInput"] input{font-size:16px!important}
    .st-key-wvl_demo_content [data-testid="stText"] pre{white-space:pre-wrap!important;overflow-wrap:anywhere!important;font:inherit!important;line-height:1.55!important}
    .st-key-wvl_demo_content [data-testid="stText"]{white-space:pre-wrap!important;overflow-wrap:anywhere!important}
    .st-key-wvl_demo_content [data-testid="stMetricValue"]{font-size:clamp(20px,3vw,30px)!important}
    .st-key-wvl_demo_content button{min-height:44px}
    .st-key-wvl_demo_content button[kind="primary"]{background:#17354d!important;color:#fff!important}
    .st-key-wvl_demo_content button[kind="primary"] p{color:#fff!important}
    .st-key-wvl_demo_content [data-baseweb="tab-list"]{gap:4px;overflow-x:auto}
    .st-key-wvl_demo_content .wvl-next{background:#fffdf8;border:1px solid #ded7cb;border-left:4px solid #b17b58;padding:22px;margin-top:12px}
    .st-key-wvl_demo_content .wvl-next a{display:inline-block;background:#17354d;color:#fff!important;padding:13px 18px;font-weight:700;text-decoration:none}
    @media(max-width:620px),(max-device-width:620px){
      .st-key-wvl_demo_content{width:calc(100% - 20px)}
      .st-key-wvl_demo_content [data-testid="stHorizontalBlock"]{flex-direction:column!important;gap:8px!important}
      .st-key-wvl_demo_content [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]{width:100%!important;max-width:100%!important;min-width:0!important;flex:0 1 auto!important}
    }</style>""")
    with st.container(key="wvl_demo_content"):
        from work_value_photography import studio_photo
        st.html("""<section class="wvl-demo-hero"><small>AI DECISION STUDIO · INTERACTIVE CASE LAB</small><h2>Would you invest in AI to prepare rental vehicles faster?</h2><p>Explore a fictional rental business that wants to prepare returned vehicles faster. Change the assumptions about the work, costs and safeguards to see how they affect the recommendation.</p><p>Free public simulation · No account required · Changes are not saved</p></section>""")
        photo = studio_photo("alternatives", variant="case")
        if photo:
            st.html(photo)
        st.caption("The starting figures and evidence are fictional, and the same example is available in the Reader Workbench. Changes you make here are hypothetical and last only for this session. This public preview uses a limited set of rules, rather than the full member Decision Engine.")
        st.markdown("[Read the user handbook](?page=work-value-demo&view=guide) · What the tools do, how to use them and how to interpret the results.")
        st.markdown("[Start with a simpler business problem](?page=work-value-demo&view=assess) · Try the reporting or invoice example before this full enterprise case.")
        controls = st.columns(4)
        for col, label, name in zip(controls, ("Original example","Lower AI costs","Improve assurance","Test investment review"), ("original","cheaper","quality","review")):
            with col:
                st.button(label, key="wvl_reset" if name=="original" else "wvl_demo_preset_"+name,
                          on_click=_preset,args=(name,),width="stretch")
        v = {k:st.session_state[k] for k in DEFAULTS}
        result = preview_result(v)
        with st.container(border=True):
            st.caption("LIVE WHAT-IF RECOMMENDATION")
            st.markdown("## " + result["decision"])
            if result["decision"] == "HOLD":
                st.write("Do not authorize AI production release. Resolve the identified conditions and evaluate redesign separately.")
            elif result["decision"] == "STOP":
                st.write("The simulated owner requests stop. No investment or release is recommended.")
            elif result["decision"] == "REDESIGN":
                st.write("Reconsider the operating or economic alternative before investment.")
            else:
                st.write("A hypothetical candidate for accountable investment review only. Not a release authorization.")
            cols = st.columns(3)
            for col, label, value in zip(cols, ("Net hours released","Incremental AI monthly net","AI quality vs requirement"),
                (f"{result['total_gain']:,.1f} h",_money(result["ai_net"]),f"{v['wvl_demo_quality']:g}% / {max(DECISION_INPUTS['quality_required'],v['wvl_demo_target']):g}%")):
                with col:
                    st.metric(label,value)
        tabs = st.tabs(["Case overview","Assessment","Work allocation","Value model","Assurance","Workshop","Results"])
        with tabs[0]:
            st.markdown("### Rental fleet vehicle turnaround · the starting point")
            for k in ("Process and boundary","Customer and outcome","Baseline window and source","Target and guardrails"):
                st.markdown("**"+k+"**")
                st.write(SEED["gates"][0]["fields"][k])
            st.caption("The case runs from returned vehicle to recorded readiness decision. Physical cleaning, charging and repairs are not counted in coordination minutes. Qualified humans retain vehicle release authority.")
            a,b,c = st.columns(3)
            for col,label,time in zip((a,b,c),("A · Existing","B · Redesigned","C · With AI"),(v["wvl_baseline"],v["wvl_redesign"],v["wvl_ai"])):
                with col:
                    st.metric(label,f"{time:g} min/case")
            st.markdown("**Explore the five instruments in Assessment, experiment with execution modes and economics, then examine the Results.**")
        with tabs[1]:
            st.markdown("### Five instruments · original recorded evidence")
            for i, (stage,gate) in enumerate(zip(STAGES,SEED["gates"])):
                with st.expander(f"{i+1:02d} · {stage} — {gate['decision']}",expanded=i==0):
                    st.caption(f"{sum(gate['check'])}/4 evidence checks · {gate['hard']} safeguards · Owner: {gate['decisionOwner']}")
                    for name,value in gate["fields"].items():
                        st.markdown("**"+name+"**")
                        st.write(value)
                    st.write("Recorded next commitment: "+gate["next"])
                    if i<3:
                        st.checkbox("Assume this stage's evidence remains valid in the simulation",key=f"wvl_demo_evidence_{i}")
                    else:
                        st.caption("Experiment with the hypothetical assurance and financial conditions in their dedicated tabs.")
        with tabs[2]:
            st.markdown("### Decide how each activity should be performed")
            st.caption("Change the proposed mode. The preview checks mandatory work, human decisions and unproven delegation. Original evidence and controls remain visible.")
            for i,w in enumerate(SEED["work"]):
                with st.container(border=True):
                    st.markdown(f"**{i+1:02d} · {w['task']}**")
                    st.caption("Original allocation: "+w["mode"]+" · "+w["necessary"])
                    st.selectbox("Simulated execution mode",MODES,key=f"wvl_demo_mode_{i}")
                    with st.expander("Original rationale and controls"):
                        for label,k in (("Alternative","alternative"),("Risk","risk"),("Data owner","data"),("Authority","authority"),("Recovery","recovery"),("Evidence","evidence")):
                            st.write(f"**{label}:** {w[k]}")
        with tabs[3]:
            st.markdown("### Compare three operating alternatives")
            st.number_input("Monthly eligible vehicle returns",min_value=1,max_value=1000000,step=100,key="wvl_volume")
            cols=st.columns(3)
            for col,label,key,minimum in zip(cols,("A · Original (minutes)","B · Redesigned without AI (minutes)","C · Redesigned with AI (minutes)"),("wvl_baseline","wvl_redesign","wvl_ai"),(0.1,0.0,0.0)):
                with col:
                    st.number_input(label,min_value=minimum,max_value=1440.0,step=1.0,key=key,format="%.1f")
            left,right=st.columns(2)
            with left:
                st.number_input("Value per captured hour (SEK)",min_value=0.0,max_value=1000000.0,step=50.0,key="wvl_demo_hour")
                st.slider("Economic capture (%)",0,100,key="wvl_demo_capture")
                st.number_input("Incremental AI recurring cost (SEK/month)",min_value=0.0,max_value=1000000000.0,step=5000.0,key="wvl_demo_run")
            with right:
                st.number_input("Combined one-time investment (SEK)",min_value=0.0,max_value=1000000000.0,step=10000.0,key="wvl_demo_investment")
                st.slider("First-year steady-state months",0,12,key="wvl_demo_months")
                st.checkbox("Assume separate redesign costs are known",key="wvl_demo_costs_known")
                if v["wvl_demo_costs_known"]:
                    st.number_input("Redesign recurring cost (SEK/month)",min_value=0.0,max_value=1000000000.0,step=1000.0,key="wvl_demo_red_run")
                    st.number_input("Redesign share of one-time investment (SEK)",min_value=0.0,max_value=1000000000.0,step=10000.0,key="wvl_demo_red_invest")
                st.checkbox("Assume Finance has verified cost and capture assumptions",key="wvl_demo_finance_verified")
            st.markdown("**Monthly handling hours**")
            max_hours=max(result["original"],result["redesigned"],result["ai_enabled"],1)
            for label,key in (("A · Existing","original"),("B · Redesign","redesigned"),("C · Redesign + AI","ai_enabled")):
                st.progress(result[key]/max_hours,text=f"{label} · {result[key]:,.1f} h")
            st.write(f"Redesign: {result['redesign_gain']:+,.1f} h/month · Incremental AI: {result['ai_gain']:+,.1f} h/month")
            if result["ai_gain"]<0:
                st.warning("AI adds handling effort relative to redesign alone.")
            st.caption("Time released is not automatically cash saved. The original case includes separate modeled redesign and AI costs. All financial figures require real Finance verification; unknown costs remain unestablished.")
        with tabs[4]:
            st.markdown("### Challenge the release conditions")
            st.write("Original offline test: 500 fictional vehicle returns per alternative, including 50 electric/adapted-vehicle preparation cases, plus 60 exception stress cases. Overall routing accuracy: A 93%, B 98%, C 95%. C cohort: 90% against 95%. Three unowned exceptions and one critical missed defect escalation.")
            left,right=st.columns(2)
            with left:
                st.slider("Hypothetical observed AI accuracy (%)",0.0,100.0,key="wvl_demo_quality",step=0.5)
                st.slider("Entered required accuracy (%)",0.0,100.0,key="wvl_demo_target",step=0.5)
                st.slider("Observed quality: worst relevant cohort (%)",0.0,100.0,key="wvl_demo_subgroup",step=0.5)
                st.slider("Required quality: worst relevant cohort (%)",0.0,100.0,key="wvl_demo_subgroup_target",step=0.5)
            with right:
                st.number_input("Unowned exception scenarios",min_value=0,max_value=60,key="wvl_demo_exceptions")
                st.number_input("Unresolved critical missed events (what-if only)",min_value=0,max_value=500,key="wvl_demo_critical")
                st.checkbox("Assume controls, human oversight and recovery have been retested and verified",key="wvl_demo_assurance")
            st.caption("The recorded 98% overall and 95% cohort minimums are not relaxed by changing sliders. These assumptions do not amend the original test evidence or establish actual production readiness.")
        with tabs[5]:
            st.markdown("### Executive workshop")
            for name in ("participants","owner","action","due"):
                st.markdown("**"+name.title()+"**")
                st.write(SEED["workshop"][name])
            st.selectbox("Hypothetical accountable decision",("Hold","Redesign","Stop","Proceed"),key="wvl_demo_workshop")
            st.caption("A simulated Proceed recommendation does not remove any unresolved safeguard.")
        with tabs[6]:
            st.markdown("### Executive decision preview")
            st.markdown("**"+result["decision"]+"**")
            left,right=st.columns(2)
            with left:
                st.metric("Redesign gross/month",_money(result["red_gross"]))
                st.metric("Incremental AI gross/month",_money(result["ai_gross"]))
                st.metric("Incremental AI net/month",_money(result["ai_net"]))
            with right:
                st.metric("Full combined net/month",_money(result["full_net"]))
                st.metric("Full combined first-year net",_money(result["full_year"]))
                st.metric("Incremental AI first-year net",_money(result["ai_year"]))
            if result["break_even"] is not None:
                st.write(f"Incremental AI recurring break-even capture: {result['break_even']:.2f}%")
            st.markdown("#### Findings and actions")
            for priority,title in sorted(result["findings"]):
                st.write(f"**{priority} ·** {title}")
            for priority,action in sorted(result["actions"]):
                st.write(f"**{priority} ·** {action}")
            if not result["findings"]:
                st.info("No blockers were identified by this limited simulation. Real evidence and approval from the responsible decision-makers are still required.")
            with st.expander("Original example · verified database engine reference"):
                ref=EXAMPLE["reference"]
                st.caption("Reference engine "+ref["engine_version"]+" · Original inputs only")
                st.write(f"{ref['decision']} · {ref['checks']}/20 checks · {ref['proceed_gates']}/5 recorded proceed gates")
                for f in ref["findings"]:
                    st.write(f"**{f['priority']} ·** {f['title']}")
                for a in ref["actions"]:
                    st.write(f"**{a['priority']} · {a['title']}** — {a['action']} · {a['owner']}")
        st.html("""<section class="wvl-next"><small>CONTINUE WITH YOUR OWN PROCESS</small><h3>Apply the methodology to your own process</h3><p>Ready to explore a process of your own? Start a guided assessment. When you want to save it, create a free Reader account to plan actions, collect evidence, compare results and prepare a more detailed decision if needed. The fictional case is kept separate from your own records.</p><a href="?page=work-value-demo&amp;view=assess" target="_self">Assess my own process</a> <a href="?page=readers&amp;methodology=work-value-loop" target="_self">Create my free workspace</a><p style="font-size:12px">Free Reader membership · No separate subscription</p><p><a style="background:transparent;color:#17354d!important;padding:0" href="https://jairribeiro.com/?page=work-value-loop" target="_self">Return to AI Decision Studio overview</a> · <a style="background:transparent;color:#17354d!important;padding:0" href="https://jairribeiro.com/?page=work-value-demo&amp;view=guide" target="_self">Read the user handbook</a></p></section>""")
        from studio_feedback import render_feedback
        render_feedback("case",key="lab")
